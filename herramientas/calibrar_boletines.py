#!/usr/bin/env python
"""
Corre el revisor del Boletín de Asuntos Entrados sobre todo el corpus y escribe la corrida en CSV.
Es la calibración del revisor del Boletín (ESTRUCTURA_BOLETIN.md): correrla antes y después de
tocar revisor/documentos/boletin.py y comparar con comparar_corridas.py.

Dos corpus:
- los Boletines .docx sueltos de corpus/bae/ (copiados de Z:, sin duplicados);
- la zona del Boletín de cada diario del corpus de diarios: el diario trae el Boletín adentro.

Además verifica la detección del tipo: cada Boletín suelto se tiene que reconocer como "boletin"
(o no reconocerse, si es un fragmento sin título) y ningún diario como "boletin".

Uso:
    python herramientas/calibrar_boletines.py                      # escribe hallazgos_boletines.csv
    python herramientas/calibrar_boletines.py --csv salida.csv
    python herramientas/calibrar_boletines.py --bae OTRA/CARPETA --diarios OTRA/CARPETA
"""

import argparse
import collections
import csv
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

import revisor  # noqa: E402
from revisor.documentos import boletin  # noqa: E402
from revisor.nucleo.lectura import leer_documento  # noqa: E402

DIARIOS = Path(r"C:\Users\PC\Documents\LEGIS-AI\diarios")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bae", type=Path, default=AQUI.parent / "corpus" / "bae")
    ap.add_argument("--diarios", type=Path, default=DIARIOS)
    ap.add_argument("--csv", type=Path, default=AQUI.parent / "hallazgos_boletines.csv")
    a = ap.parse_args()

    filas, total, docs, deteccion = [], collections.Counter(), collections.defaultdict(set), []
    for origen, carpeta in (("suelto", a.bae), ("diario", a.diarios)):
        for f in sorted(carpeta.glob("*.docx")):
            ps = leer_documento(f)
            tipo, puntajes = revisor.detectar(ps)
            esperado = "boletin" if origen == "suelto" else "diario"
            if (tipo.clave if tipo else None) != esperado:
                deteccion.append((origen, f.name, tipo.clave if tipo else None, puntajes))
            b = boletin.parsear(ps)
            if b.titulo is None and origen == "diario":
                continue                    # diario sin Boletín: ya lo reporta ZONA_BOLETIN
            hs = boletin.controlar(b)
            c = collections.Counter(h.gravedad for h in hs)
            print(f"{origen:6} {f.name[:52]:52} N°{b.numero or '?':>3} {len(b.proyectos):4} proy "
                  f"{len(b.dictamenes):3} dict  E{c['ERROR']} R{c['REVISAR']} A{c['AVISO']}")
            for h in hs:
                total[(h.codigo, h.gravedad)] += 1
                docs[h.codigo].add(f.name)
                filas.append([f.name, origen, h.gravedad, h.codigo, h.parrafo, h.mensaje])

    with open(a.csv, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["archivo", "origen", "gravedad", "codigo", "parrafo", "mensaje"])
        w.writerows(filas)
    print(f"\n{len(filas)} hallazgos")
    for (cod, grav), n in sorted(total.items(), key=lambda x: -x[1]):
        print(f"  {cod:22} {grav:8} {n:5} en {len(docs[cod])} documentos")
    print(f"\nDetección del tipo: {len(deteccion)} documento(s) con un tipo distinto del esperado")
    for x in deteccion:
        print("   ", x)
    print(f"-> {a.csv}")


if __name__ == "__main__":
    main()
