"""
Corrida de calibración de los dictámenes de comisión (ESTRUCTURA_DICTAMEN.md):

1. las piezas completas "DICTAMEN DE COMISIÓN" de los diarios (DICT_*);
2. los dictámenes de las listas: el Despacho de Comisión de los Boletines (BAE_DICTAMEN_*) y el plan de
   labor de las versiones taquigráficas (VT_DICTAMEN_*);
3. el cruce del plan de labor con el Despacho de Comisión de la misma sesión (DPL_*): el de cada
   versión taquigráfica con su Boletín suelto, y el de cada diario con el Boletín que trae adentro.

    python herramientas/calibrar_dictamenes.py                  # → hallazgos_dictamenes.csv
    python herramientas/calibrar_dictamenes.py --csv %TEMP%\\d.csv
    python herramientas/comparar_corridas.py hallazgos_dictamenes.csv %TEMP%\\d.csv
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from revisor.documentos import boletin, dictamen as dc, vt as revisor_vt  # noqa: E402
from revisor.documentos import diario as ed  # noqa: E402
from revisor.nucleo.lectura import leer_documento  # noqa: E402
from revisor.nucleo.padron import cargar_padron  # noqa: E402

DIARIOS = Path(r"C:\Users\PC\Documents\LEGIS-AI\diarios")
BAE = RAIZ / "corpus" / "bae"
VT = RAIZ / "corpus" / "vt"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--csv", type=Path, default=RAIZ / "hallazgos_dictamenes.csv")
    ap.add_argument("--diarios", type=Path, default=DIARIOS)
    a = ap.parse_args(argv)
    padron = cargar_padron()
    filas, c, cuentas = [], Counter(), Counter()

    def anotar(archivo, origen, hs):
        for h in hs:
            filas.append([archivo, origen, h.gravedad, h.codigo, "" if h.parrafo is None else h.parrafo, h.mensaje])
            c[(h.codigo, h.gravedad)] += 1

    # 2. Despacho de Comisión de los Boletines
    boletines = {}
    for f in sorted(BAE.glob("*.docx")):
        b = boletin.parsear(leer_documento(f))
        boletines[f.name] = b
        cuentas["dictámenes en Boletines"] += len(b.dictamenes)
        anotar(f.name, "boletin", dc.controlar_lista(b.dictamenes, "BAE", "Despacho de Comisión"))

    # 2 y 3. Plan de labor de las versiones taquigráficas, y su cruce con el Boletín de la misma fecha
    for f in sorted(VT.glob("*.docx")):
        v = revisor_vt.parsear(leer_documento(f))
        cuentas["dictámenes en versiones taquigráficas"] += len(v.dictamenes)
        anotar(f.name, "vt", dc.controlar_lista(v.dictamenes, "VT", "plan de labor"))
        if not v.dictamenes:
            continue
        # Si hay dos Boletines de la fecha (una copia), el que comparte más expedientes con el plan
        exps = {e for x in v.dictamenes for e in dc.expedientes(x.texto)}
        cands = [(len(exps & {e for x in b.dictamenes for e in dc.expedientes(x.texto)}), n)
                 for n, b in boletines.items() if n[:10] == f.name[:10] and b.dictamenes]
        if not cands:
            continue
        n = max(cands)[1]
        cuentas["cruces versión taquigráfica ↔ Boletín"] += 1
        anotar(f.name, f"cruce:{n}", dc.cruzar_listas(boletines[n].dictamenes, v.dictamenes))

    # 1 y 3. Piezas de los diarios, y el plan de labor del debate contra el Boletín que trae adentro
    for f in sorted(a.diarios.glob("*.docx")):
        ps = leer_documento(f)
        d = ed.parsear(ps)
        P = dc.piezas(d.parrafos, d.fin_debate, d.inicio_boletin or d.inicio_sanciones, [p.i for p in d.puntos])
        cuentas["piezas en diarios"] += len(P)
        anotar(f.name, "diario", dc.controlar_piezas(P, d.fecha_sesion(), padron))
        plan = dc.plan_del_diario(d)
        despacho = boletin.parsear(ps).dictamenes if d.inicio_boletin is not None else []
        if plan and despacho:
            cuentas["cruces internos de diario"] += 1
            anotar(f.name, "diario:plan-despacho", dc.cruzar_listas(despacho, plan))

    with open(a.csv, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["archivo", "origen", "gravedad", "codigo", "parrafo", "mensaje"])
        w.writerows(filas)
    for k, v in cuentas.items():
        print(f"{k}: {v}")
    print(f"{len(filas)} hallazgos → {a.csv}")
    for (cod, g), n in sorted(c.items()):
        print(f"  {cod:28} {g:8} {n}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
