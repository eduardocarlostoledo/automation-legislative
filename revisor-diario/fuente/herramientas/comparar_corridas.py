#!/usr/bin/env python
"""
Compara dos corridas en CSV (la de estructura_diario.py --csv, o la de calibrar_informes.py) y
muestra qué controles cambiaron y qué hallazgos aparecieron o desaparecieron.

Es la red de seguridad de cualquier cambio al parser: un hallazgo que desaparece puede ser un
falso positivo corregido... o un control que se rompió. Hay que mirar cada uno.

Uso:
    python estructura_diario.py C:/.../diarios --csv nueva.csv
    python herramientas/comparar_corridas.py hallazgos_50_diarios.csv nueva.csv
    python herramientas/comparar_corridas.py vieja.csv nueva.csv --codigo SUBPUNTO_SALTO
"""

import argparse
import collections
import csv


def cargar(ruta):
    with open(ruta, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f, delimiter=";"))


def archivo(r):
    return r.get("archivo") or r.get("diario") or ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vieja")
    ap.add_argument("nueva")
    ap.add_argument("--codigo", help="mostrar el detalle de un solo control")
    ap.add_argument("--ejemplos", type=int, default=6)
    a = ap.parse_args()
    v, n = cargar(a.vieja), cargar(a.nueva)

    print(f"diarios: {len({archivo(r) for r in v})} -> {len({archivo(r) for r in n})} · con ERROR: "
          f"{len({archivo(r) for r in v if r['gravedad'] == 'ERROR'})} -> "
          f"{len({archivo(r) for r in n if r['gravedad'] == 'ERROR'})}")
    cv, cn = collections.Counter(r["codigo"] for r in v), collections.Counter(r["codigo"] for r in n)
    dv, dn = collections.defaultdict(set), collections.defaultdict(set)
    for r in v:
        dv[r["codigo"]].add(archivo(r))
    for r in n:
        dn[r["codigo"]].add(archivo(r))
    codigos = [a.codigo] if a.codigo else sorted(set(cv) | set(cn))
    for cod in codigos:
        if not a.codigo and cv[cod] == cn[cod] and len(dv[cod]) == len(dn[cod]):
            continue
        print(f"\n{cod:22} {cv[cod]:5} en {len(dv[cod]):2} -> {cn[cod]:5} en {len(dn[cod]):2}")
        kv = {(archivo(r), r["mensaje"][:90]) for r in v if r["codigo"] == cod}
        kn = {(archivo(r), r["mensaje"][:90]) for r in n if r["codigo"] == cod}
        for titulo, conj in (("  se fueron:", kv - kn), ("  nuevos:", kn - kv)):
            if conj:
                print(titulo)
                for x in sorted(conj)[:a.ejemplos]:
                    print(f"    {x[0][:40]:40} {x[1]}")
                if len(conj) > a.ejemplos:
                    print(f"    … y {len(conj) - a.ejemplos} más")


if __name__ == "__main__":
    main()
