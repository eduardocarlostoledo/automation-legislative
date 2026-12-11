"""
Revisor de documentación legislativa, por línea de comandos. Detecta el tipo de cada documento
por su texto (o se indica con --tipo) y corre sus controles.

    python -m revisor DOCUMENTO.docx                       # un documento
    python -m revisor CARPETA --csv hallazgos.csv           # todos los .docx/.txt/.pdf de la carpeta
    python -m revisor DIARIO.docx --tipo diario             # sin detectar el tipo
    python -m revisor DIARIO.docx --anotar                  # DIARIO_REVISADO.docx con comentarios de Word
    python -m revisor DIARIO.docx --informe 402             # + cruce con el informe de sesión (diarios)
    python -m revisor DIARIO.docx --vt VT260917.docx        # + cruce con la versión taquigráfica
    python -m revisor VT260917.docx --bae "BAE 17-09-26.docx"   # + plan de labor ↔ Despacho de Comisión
    python -m revisor --tipos                               # los tipos de documento que reconoce

En la consola de Windows, antes: $env:PYTHONIOENCODING="utf-8"
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

from . import registro
from .nucleo.hallazgos import ORDEN
from .nucleo.lectura import LECTORES, leer_documento
from .nucleo.word import anotar_docx


def archivos(rutas: list[Path]) -> list[Path]:
    salida = []
    for r in rutas:
        if r.is_dir():
            # "~$…" son los archivos de bloqueo de Word abierto, no documentos
            salida += sorted(p for p in r.iterdir() if p.suffix.lower() in LECTORES and not p.name.startswith("~$"))
        else:
            salida.append(r)
    return salida


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m revisor", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rutas", nargs="*", type=Path, help="documentos o carpetas")
    ap.add_argument("--tipo", choices=[t.clave for t in registro.tipos()], help="tipo de documento (si no, se detecta)")
    ap.add_argument("--csv", type=Path, help="escribe todos los hallazgos en CSV (; y BOM, para Excel)")
    ap.add_argument("--anotar", action="store_true", help="copia del .docx con los hallazgos como comentarios")
    ap.add_argument("--informe", help="informe de sesión para cruzar con los diarios: número, URL o PDF")
    ap.add_argument("--vt", type=Path, help="versión taquigráfica de la sesión, para cruzar con el diario o el Boletín")
    ap.add_argument("--bae", type=Path, help="Boletín de Asuntos Entrados de la sesión: su Despacho de Comisión se cruza "
                    "con el plan de labor de la versión taquigráfica o del diario")
    ap.add_argument("--tipos", action="store_true", help="lista los tipos de documento que reconoce")
    a = ap.parse_args(argv)

    if a.tipos:
        for t in registro.tipos():
            print(f"{t.clave:12} {t.nombre} · {len(t.catalogo)} controles")
        return 0
    if not a.rutas:
        ap.print_help()
        return 2

    informe = None
    if a.informe:
        from .documentos import informe_sesion
        informe = informe_sesion.leer_informe(a.informe)
    version = None
    if a.vt:
        from .documentos import vt as revisor_vt
        version = revisor_vt.parsear(leer_documento(a.vt))

    despacho = None
    if a.bae:
        from .documentos import boletin as revisor_bae
        despacho = revisor_bae.parsear(leer_documento(a.bae)).dictamenes

    lista = archivos(a.rutas)
    filas = []
    for ruta in lista:
        try:
            ps = leer_documento(ruta)
        except Exception as e:                              # formato no soportado, archivo dañado
            print(f"\n{ruta.name}: no se pudo leer ({type(e).__name__}: {e})")
            continue
        if a.tipo:
            tipo = registro.obtener(a.tipo)
        else:
            tipo, puntajes = registro.detectar(ps)
            if tipo is None:
                detalle = ", ".join(f"{k} {v:.0%}" for k, v in puntajes.items())
                print(f"\n{ruta.name}: no se reconoce el tipo de documento ({detalle}); indicarlo con --tipo")
                continue
        rev = tipo.revisar(ps)
        hallazgos = list(rev.hallazgos)
        if informe is not None and tipo.clave == "diario":
            from .documentos import informe_sesion
            hallazgos += informe_sesion.cruzar(rev.documento, informe)[0]
        if version is not None and tipo.clave == "diario":
            from .documentos import vt as revisor_vt
            hallazgos += revisor_vt.cruzar_con_diario(version, rev.documento)
        # Plan de labor ↔ Despacho de Comisión (dictamen.cruzar_listas)
        from .documentos import dictamen as revisor_dictamen
        if despacho is not None and tipo.clave == "vt":
            hallazgos += revisor_dictamen.cruzar_listas(despacho, rev.documento.dictamenes)
        if despacho is not None and tipo.clave == "diario":
            hallazgos += revisor_dictamen.cruzar_listas(despacho, revisor_dictamen.plan_del_diario(rev.documento))
        if version is not None and tipo.clave == "boletin":
            hallazgos += revisor_dictamen.cruzar_listas(rev.documento.dictamenes, version.dictamenes, en_el_plan=False)

        c = Counter(h.gravedad for h in hallazgos)
        print(f"\n{'═' * 100}\n{ruta.name}   [{tipo.nombre}]   ERROR {c['ERROR']} · REVISAR {c['REVISAR']} · AVISO {c['AVISO']}")
        if rev.resumen:
            print(rev.resumen)
        for h in sorted(hallazgos, key=lambda h: ORDEN[h.gravedad]):
            if h.gravedad != "AVISO" or len(lista) == 1:
                print("   ", h)
        filas += [(ruta.name, tipo.clave, h.gravedad, h.codigo, h.parrafo, h.mensaje) for h in hallazgos]

        if a.anotar:
            if ruta.suffix.lower() != ".docx":
                print("  --anotar: sólo se puede comentar un .docx")
            else:
                destino = ruta.with_name(ruta.stem + "_REVISADO.docx")
                destino.write_bytes(anotar_docx(ruta, [h for h in hallazgos if h.gravedad != "AVISO"]))
                print(f"  anotado -> {destino.name}")

    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["archivo", "tipo", "gravedad", "codigo", "parrafo", "mensaje"])
            w.writerows(filas)
        print(f"\n{len(filas)} hallazgos -> {a.csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
