#!/usr/bin/env python
"""
Reporte en Markdown del cruce de cada Informe de Sesión con su diario: qué coincide, qué hay que
corregir en el diario y qué errores tiene el propio informe (para informar a la Dirección de
Asuntos Parlamentarios).

Lee la corrida de calibrar_informes.py (hallazgos_informes_sesion.csv) y su resumen por informe
(hallazgos_informes_sesion.resumen.csv). No lee los PDF ni los diarios: el reporte dice
exactamente lo mismo que la corrida. Regenerar primero la corrida (DESARROLLO.md §6).

Uso:
    python herramientas/reporte_informes.py                     # escribe reportes/errores_informes.md
    python herramientas/reporte_informes.py --corrida otra.csv --salida otro.md
"""

import argparse
import datetime as dt
import sys
from collections import Counter, defaultdict
from pathlib import Path

from reporte_errores import CATALOGO, DEL_INFORME, ICONO, ORDEN, RAIZ, celda, fecha_es, leer, por_parrafo


def miles(n):
    return f"{n:,}".replace(",", ".")


def pct(a, b):
    return f"{a / b:.1%}".replace(".", ",").replace("%", " %") if b else "—"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corrida", type=Path, default=RAIZ / "hallazgos_informes_sesion.csv")
    ap.add_argument("--salida", type=Path, default=RAIZ / "reportes" / "errores_informes.md")
    a = ap.parse_args()

    ruta_resumen = a.corrida.with_suffix(".resumen.csv")
    if not ruta_resumen.exists():
        sys.exit(f"Falta {ruta_resumen.name}: correr antes herramientas/calibrar_informes.py")
    resumen = sorted(leer(ruta_resumen), key=lambda r: int(r["informe"]))
    hall = defaultdict(list)
    for r in leer(a.corrida):
        hall[r["informe"]].append(r)

    cruzados = [r for r in resumen if r["estado"] == "cruzado"]
    sin_cruzar = [r for r in resumen if r["estado"] != "cruzado"]
    n_san = sum(int(r["sanciones"]) for r in cruzados)
    n_ok = sum(int(r["coinciden"]) for r in cruzados)
    sobre_diario = {n: sorted((r for r in rs if r["codigo"] not in DEL_INFORME),
                              key=lambda r: (ORDEN[r["gravedad"]], por_parrafo(r))) for n, rs in hall.items()}
    propios = {n: [r for r in rs if r["codigo"] in DEL_INFORME] for n, rs in hall.items()}
    g = Counter(r["gravedad"] for rs in sobre_diario.values() for r in rs)
    n_propios = sum(len(rs) for rs in propios.values())

    L = []
    w = L.append
    w("# Informes de Sesión: cruce con los diarios")
    w("")
    w(f"Generado el {dt.date.today():%d-%m-%Y} con `herramientas/reporte_informes.py` a partir de la corrida de "
      f"`calibrar_informes.py`: `{a.corrida.name}` y su resumen por informe (`{ruta_resumen.name}`).")
    w("")
    w("**Cómo leerlo**")
    w("")
    w("- El **Informe de Sesión** de la Dirección de Asuntos Parlamentarios es la lista oficial de lo sancionado. "
      "Cada fila se cruza con el diario de la misma fecha: la sanción tiene que estar en el Apéndice, con su "
      "\"*Ver\" en el punto que trata su expediente y con el mismo tema.")
    w("- **Observaciones sobre el diario** (🔴 ERROR / 🟡 REVISAR): se corrigen en el diario. También están, "
      "junto con el resto de los controles de cada diario, en [errores_diarios.md](errores_diarios.md).")
    w("- **Errores del propio informe**: autores mal escritos (`INF_AUTOR`), SOBRE TABLAS contradictorio "
      "(`INF_TIPO`) y sanciones que no se pueden leer (`INF_ILEGIBLE`: la celda vino vacía; verificar en el "
      "PDF). No son del diario: se informan a la Dirección de Asuntos Parlamentarios.")
    w("- \"p.N\" es un párrafo del diario (sólo cuentan los párrafos con texto); \"Informe p.N\" es una página "
      "del PDF del informe.")
    w("")

    w('<a id="resumen"></a>')
    w("")
    w("## Resumen")
    w("")
    w("| Informes leídos | Cruzados con su diario | Sanciones informadas | Coinciden sin observaciones |")
    w("|---:|---:|---:|---:|")
    w(f"| {len(resumen)} | {len(cruzados)} | {miles(n_san)} | {miles(n_ok)} ({pct(n_ok, n_san)}) |")
    w("")
    w(f"Observaciones sobre los diarios: **🔴 {g['ERROR']}** y **🟡 {g['REVISAR']}**. Errores de los propios "
      f"informes: **{n_propios}** ([lista](#para-asuntos-parlamentarios)).")
    w("")

    w("### Por informe")
    w("")
    w("| N.° | Fecha | Sesión | Diario | Sanciones | ✅ Coinciden | 🟡 Revisar | 🔴 Error | Errores del informe |")
    w("|---:|---|---|---|---:|---:|---:|---:|---:|")
    for r in resumen:
        n = r["informe"]
        if r["estado"] == "cruzado":
            w(f"| [{n}](#i{n}) | {fecha_es(r['fecha'])} | {celda(r['sesion'])} | {celda(r['diario'])} | "
              f"{r['sanciones']} | {r['coinciden']} | {r['revisar'] if r['revisar'] != '0' else ''} | "
              f"{r['error'] if r['error'] != '0' else ''} | {len(propios.get(n, [])) or ''} |")
        else:
            w(f"| {n} | {fecha_es(r['fecha'])} | {celda(r['sesion'])} | _{celda(r['estado'])}_ | "
              f"{r['sanciones']} | | | | |")
    w("")
    w("🟡 y 🔴 cuentan filas del informe (sanciones) con observaciones; una fila puede tener más de una.")
    w("")
    if sin_cruzar:
        w("### Informes sin cruzar")
        w("")
        w("| N.° | Fecha | Sesión | Sanciones | Motivo |")
        w("|---:|---|---|---:|---|")
        for r in sin_cruzar:
            w(f"| {r['informe']} | {fecha_es(r['fecha'])} | {celda(r['sesion'])} | {r['sanciones']} | "
              f"{celda(r['estado'])} |")
        w("")
        if any(r["estado"].startswith("no hay un diario") for r in sin_cruzar):
            w("Para cruzar los que no tienen diario, sumar el diario de esa fecha al corpus y volver a correr "
              "`calibrar_informes.py`.")
            w("")

    w('<a id="para-asuntos-parlamentarios"></a>')
    w("")
    w("## Errores de los informes, para Asuntos Parlamentarios")
    w("")
    if n_propios:
        w("| Informe | Fecha | Control | Detalle |")
        w("|---:|---|---|---|")
        for r in resumen:
            for h in propios.get(r["informe"], []):
                w(f"| {r['informe']} | {fecha_es(r['fecha'])} | `{h['codigo']}` | {celda(h['mensaje'])} |")
        w("")
        c = Counter(h["codigo"] for rs in propios.values() for h in rs)
        w("Por tipo: " + " · ".join(f"`{k}` ×{v} ({celda(CATALOGO.get(k, ''))})" for k, v in c.most_common()))
    else:
        w("Ninguno.")
    w("")

    w("## Detalle por informe")
    w("")
    for r in cruzados:
        n = r["informe"]
        w(f'<a id="i{n}"></a>')
        w("")
        w(f"### Informe N.° {n} · {fecha_es(r['fecha'])} · {r['sesion'] or 'sesión sin leer'}")
        w("")
        w(f"Diario `{r['diario']}` · {r['sanciones']} sanciones · ✅ {r['coinciden']} coinciden "
          f"({pct(int(r['coinciden']), int(r['sanciones']))}) · 🟡 {r['revisar']} · 🔴 {r['error']} · "
          "[↑ resumen](#resumen)")
        w("")
        obs = sobre_diario.get(n, [])
        if obs:
            w(f"**Observaciones sobre el diario ({len(obs)})**: se corrigen en el diario.")
            w("")
            w("| # | Gravedad | Párrafo del diario | Control | Detalle |")
            w("|---:|---|---|---|---|")
            for k, h in enumerate(obs, 1):
                p = f"p.{h['parrafo']}" if h["parrafo"] else "todo el diario"
                w(f"| {k} | {ICONO[h['gravedad']]} | {p} | `{h['codigo']}` | {celda(h['mensaje'])} |")
            w("")
        if propios.get(n):
            c = Counter(h["codigo"] for h in propios[n])
            w("**Errores del propio informe**: " + " · ".join(f"`{k}` ×{v}" for k, v in c.most_common())
              + " ([detalle](#para-asuntos-parlamentarios))")
            w("")
        if not obs and not propios.get(n):
            w("Todas las sanciones coinciden con el diario, sin observaciones.")
            w("")

    a.salida.parent.mkdir(parents=True, exist_ok=True)
    a.salida.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(resumen)} informes, {len(cruzados)} cruzados -> {a.salida}", file=sys.stderr)


if __name__ == "__main__":
    main()
