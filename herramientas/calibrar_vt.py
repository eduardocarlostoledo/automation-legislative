#!/usr/bin/env python
"""
Corre el revisor de la versión taquigráfica sobre su corpus y escribe la corrida en CSV. Es la
calibración del revisor de la versión taquigráfica (ESTRUCTURA_VT.md): correrla antes y después de
tocar revisor/documentos/vt.py y comparar con comparar_corridas.py.

Además verifica la detección del tipo sobre los tres corpus: cada versión taquigráfica como "vt",
cada Boletín suelto como "boletin" y cada diario como "diario".

Y cruza cada versión taquigráfica con los diarios de la misma fecha (vt.cruzar_con_diario): esos
hallazgos van con el nombre del diario en la columna "cruce_con" y el párrafo es del diario.

Uso:
    python herramientas/calibrar_vt.py                        # escribe hallazgos_vt.csv
    python herramientas/calibrar_vt.py --csv salida.csv
"""

import argparse
import collections
import csv
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

import revisor  # noqa: E402
from revisor.documentos import diario as ed  # noqa: E402
from revisor.documentos import vt as revisor_vt  # noqa: E402
from revisor.nucleo.lectura import leer_documento  # noqa: E402

DIARIOS = Path(r"C:\Users\PC\Documents\LEGIS-AI\diarios")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vt", type=Path, default=AQUI.parent / "corpus" / "vt")
    ap.add_argument("--bae", type=Path, default=AQUI.parent / "corpus" / "bae")
    ap.add_argument("--diarios", type=Path, default=DIARIOS)
    ap.add_argument("--csv", type=Path, default=AQUI.parent / "hallazgos_vt.csv")
    a = ap.parse_args()

    filas, total, docs, deteccion = [], collections.Counter(), collections.defaultdict(set), []
    diarios = collections.defaultdict(list)
    vts = []
    for esperado, carpeta in (("vt", a.vt), ("boletin", a.bae), ("diario", a.diarios)):
        for f in sorted(carpeta.glob("*.docx")):
            ps = leer_documento(f)
            tipo, puntajes = revisor.detectar(ps)
            if (tipo.clave if tipo else None) != esperado:
                deteccion.append((esperado, f.name, tipo.clave if tipo else None, puntajes))
            if esperado == "diario":
                d = ed.parsear(ps)
                diarios[d.fecha_sesion()].append((f.name, d))
            if esperado == "vt":
                vts.append((f.name, revisor_vt.parsear(ps)))

    def anotar(hs, archivo, cruce_con=""):
        for h in hs:
            total[(h.codigo, h.gravedad)] += 1
            docs[h.codigo].add(f"{archivo}|{cruce_con}")
            filas.append([archivo, cruce_con, h.gravedad, h.codigo, h.parrafo, h.mensaje])

    pares = 0
    for nombre, v in vts:
        hs = revisor_vt.controlar(v)
        c = collections.Counter(h.gravedad for h in hs)
        print(f"{nombre:24} {len(v.puntos):3} puntos {len(v.diario.intervenciones):4} interv "
              f"{len(v.dictamenes):4} dict  E{c['ERROR']} R{c['REVISAR']} A{c['AVISO']}")
        anotar(hs, nombre)
        for diario_nombre, d in diarios.get(v.diario.portada.fecha or v.diario.apertura.fecha, []):
            hc = revisor_vt.cruzar_con_diario(v, d)
            c = collections.Counter(h.gravedad for h in hc)
            print(f"   ↔ {diario_nombre[:44]:44} E{c['ERROR']} R{c['REVISAR']} A{c['AVISO']}")
            anotar(hc, nombre, diario_nombre)
            pares += 1

    with open(a.csv, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["archivo", "cruce_con", "gravedad", "codigo", "parrafo", "mensaje"])
        w.writerows(filas)
    print(f"\n{len(vts)} versiones taquigráficas · {pares} cruces con su diario")
    print(f"\n{len(filas)} hallazgos")
    for (cod, grav), n in sorted(total.items(), key=lambda x: -x[1]):
        print(f"  {cod:22} {grav:8} {n:5} en {len(docs[cod])} documentos")
    print(f"\nDetección del tipo: {len(deteccion)} documento(s) con un tipo distinto del esperado")
    for x in deteccion:
        print("   ", x)
    print(f"-> {a.csv}")


if __name__ == "__main__":
    main()
