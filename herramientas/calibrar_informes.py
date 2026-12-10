#!/usr/bin/env python
"""
Cruza informes de sesion con sus diarios y escribe la corrida en CSV. Es la calibracion del
cruce (seccion 6 de ESTRUCTURA_DIARIO.md): correrla antes y despues de tocar informe_sesion.py
y comparar con comparar_corridas.py.

Empareja informe y diario POR FECHA (la de "Dada en la Sala" del diario, la del encabezado del
informe). Si hay dos informes de la misma fecha (388 y 390 son ambos del 14-05-2026) usa el
primero.

Uso:
    python herramientas/calibrar_informes.py                           # 365..402, diarios de LEGIS-AI
    python herramientas/calibrar_informes.py --desde 390 --hasta 402
    python herramientas/calibrar_informes.py --diarios OTRA/CARPETA --csv salida.csv

Los PDF se guardan en --cache (por defecto herramientas/informes/) y no se vuelven a bajar.

Además de la corrida, escribe al lado un resumen por informe (<csv>.resumen.csv): sanciones
informadas, cuántas coinciden, y los informes que no se cruzaron y por qué. Lo usa
herramientas/reporte_informes.py.
"""

import argparse
import collections
import csv
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

import estructura_diario as ed          # noqa: E402
import informe_sesion as isn            # noqa: E402

DIARIOS = Path(r"C:\Users\PC\Documents\LEGIS-AI\diarios")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diarios", type=Path, default=DIARIOS)
    ap.add_argument("--cache", type=Path, default=AQUI / "informes")
    ap.add_argument("--desde", type=int, default=365)
    ap.add_argument("--hasta", type=int, default=402)
    ap.add_argument("--csv", type=Path, default=AQUI.parent / "hallazgos_informes_sesion.csv")
    a = ap.parse_args()

    a.cache.mkdir(exist_ok=True)
    for n in range(a.desde, a.hasta + 1):
        destino = a.cache / f"{n}.pdf"
        if not destino.exists():
            try:
                destino.write_bytes(isn.obtener_pdf(str(n))[0])
            except Exception as e:
                print(f"  informe {n}: {e}")

    # Borradores ("FALTA INCORP") comparten fecha con el diario terminado: se saltean
    diarios = {}
    for f in sorted(a.diarios.glob("*.docx")):
        if "FALTA INCORP" in f.name.upper():
            continue
        d = ed.parsear(ed.leer_parrafos(f))
        diarios.setdefault(d.fecha_sesion(), (f, d))

    filas, total, sesiones, n_filas, n_ok, vistas = [], collections.Counter(), collections.defaultdict(set), 0, 0, set()
    resumen, cruzado_en = [], {}             # una fila por informe, se cruce o no
    for pdf in sorted(a.cache.glob("*.pdf"), key=lambda p: int(p.stem) if p.stem.isdigit() else 0):
        try:
            inf = isn.leer_informe(pdf)
        except Exception as e:
            print(f"  {pdf.name}: no se pudo leer ({e})")
            resumen.append([pdf.stem, "", "", "", "", f"no se pudo leer el PDF ({type(e).__name__})", "", "", ""])
            continue
        sesion = f"{ed.romano_a_texto(inf.sesion_num)} Sesión {inf.sesion_clase}".strip() if inf.sesion_num else ""
        if inf.fecha not in diarios or inf.fecha in vistas:
            motivo = (f"fecha repetida: ya se cruzó el informe {cruzado_en[inf.fecha]}" if inf.fecha in vistas
                      else "no se leyó la fecha del encabezado del informe" if not inf.fecha
                      else "no hay un diario de esa fecha en el corpus")
            resumen.append([pdf.stem, inf.fecha, sesion, len(inf.filas), "", motivo, "", "", ""])
            continue
        vistas.add(inf.fecha)
        cruzado_en[inf.fecha] = pdf.stem
        f, d = diarios[inf.fecha]
        hallazgos, cruces = isn.cruzar(d, inf)
        n_filas += len(cruces)
        n_ok += sum(c.estado == "OK" for c in cruces)
        e = collections.Counter(c.estado for c in cruces)
        resumen.append([pdf.stem, inf.fecha, sesion, len(cruces), f.name, "cruzado", e["OK"], e["REVISAR"], e["ERROR"]])
        c = collections.Counter(h.codigo for h in hallazgos)
        print(f"{pdf.stem:>4} {inf.fecha} {f.name[:40]:40} filas={len(cruces):3} ok={sum(x.estado == 'OK' for x in cruces):3} {dict(c)}")
        for h in hallazgos:
            total[(h.codigo, h.gravedad)] += 1
            sesiones[h.codigo].add(inf.fecha)
            filas.append([pdf.stem, inf.fecha, f.name, h.gravedad, h.codigo, h.parrafo, h.mensaje])

    with open(a.csv, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["informe", "fecha", "diario", "gravedad", "codigo", "parrafo", "mensaje"])
        w.writerows(filas)
    with open(a.csv.with_suffix(".resumen.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["informe", "fecha", "sesion", "sanciones", "diario", "estado", "coinciden", "revisar", "error"])
        w.writerows(resumen)
    print(f"\n{len(vistas)} sesiones · {n_filas} sanciones informadas · {n_ok} sin observaciones "
          f"({n_ok / max(n_filas, 1):.1%})")
    for (cod, grav), n in sorted(total.items(), key=lambda x: -x[1]):
        print(f"  {cod:20} {grav:8} {n:4} en {len(sesiones[cod])} sesiones")
    print(f"-> {a.csv}")


if __name__ == "__main__":
    main()
