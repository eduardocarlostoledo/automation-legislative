#!/usr/bin/env python
"""
Reporte en Markdown de los errores de cada Diario de Sesión, para corregirlos o informarlos.

Lee las dos corridas de referencia (hallazgos_50_diarios.csv y hallazgos_informes_sesion.csv) y,
para ordenar por fecha y nombrar cada sesión, la portada de cada diario del corpus. No corre los
controles: el reporte dice exactamente lo mismo que las corridas. Después de corregir diarios,
regenerar primero las corridas (DESARROLLO.md §6) y después este reporte.

Uso:
    python herramientas/reporte_errores.py                       # escribe reportes/errores_diarios.md
    python herramientas/reporte_errores.py --diarios CARPETA --salida otro.md
"""

import argparse
import csv
import datetime as dt
import sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ))

import estructura_diario as ed          # noqa: E402
import informe_sesion as isn            # noqa: E402

DIARIOS = Path(r"C:\Users\PC\Documents\LEGIS-AI\diarios")
ORDEN = {"ERROR": 0, "REVISAR": 1, "AVISO": 2}
ICONO = {"ERROR": "🔴", "REVISAR": "🟡", "AVISO": "⚪"}
CATALOGO = {**ed.CATALOGO, **isn.CATALOGO}
# Errores del PDF del informe, no del diario ("Informe p.N: …"): autor mal escrito, SOBRE TABLAS
# contradictorio, celda de la sanción vacía. Se informan a Asuntos Parlamentarios, no se corrigen
# en el diario.
DEL_INFORME = {"INF_AUTOR", "INF_TIPO", "INF_ILEGIBLE"}


def leer(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def celda(t):
    """Texto apto para una celda de tabla Markdown: una línea, sin '|' sueltos."""
    return " ".join(str(t).split()).replace("|", "\\|")


def por_parrafo(r):
    return int(r["parrafo"]) if r["parrafo"] else -1      # los de todo el documento, primero


def sesion(ruta):
    """(fecha ISO, 'XIII Sesión Ordinaria') leídos del diario; vacíos si no está en la carpeta."""
    if not ruta.exists():
        return "", ""
    d = ed.parsear(ed.leer_parrafos(ruta))
    P = d.portada
    nombre = f"{ed.romano_a_texto(P.sesion_num)} Sesión {P.sesion_clase}".strip() if P.sesion_num else ""
    if P.comision_permanente:
        nombre = f"{nombre} · Comisión Legislativa Permanente" if nombre else "Comisión Legislativa Permanente"
    return d.fecha_sesion() or "", nombre


def fecha_es(iso):
    return f"{iso[8:10]}-{iso[5:7]}-{iso[:4]}" if iso else "sin fecha"


def tabla(w, filas, numero):
    w("| # | Párrafo | Control | Detalle |")
    w("|---:|---|---|---|")
    for r in filas:
        numero += 1
        p = f"p.{r['parrafo']}" if r["parrafo"] else "todo el diario"
        w(f"| {numero} | {p} | `{r['codigo']}` | {celda(r['mensaje'])} |")
    w("")
    return numero


def avisos(w, filas, titulo):
    c = Counter(r["codigo"] for r in filas)
    if c:
        w(f"{titulo}: " + " · ".join(f"`{k}` ×{v}" for k, v in c.most_common()))
        w("")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--diarios", type=Path, default=DIARIOS, help="carpeta con los diarios (.docx)")
    ap.add_argument("--corrida", type=Path, default=RAIZ / "hallazgos_50_diarios.csv")
    ap.add_argument("--informes", type=Path, default=RAIZ / "hallazgos_informes_sesion.csv")
    ap.add_argument("--salida", type=Path, default=RAIZ / "reportes" / "errores_diarios.md")
    a = ap.parse_args()

    hall, cruce = defaultdict(list), defaultdict(list)
    for r in leer(a.corrida):
        hall[r["archivo"]].append(r)
    for r in leer(a.informes) if a.informes.exists() else []:
        cruce[r["diario"]].append(r)

    en_carpeta = {f.name for f in a.diarios.glob("*.docx")}
    sin_corrida = sorted(en_carpeta - set(hall))
    for f in sin_corrida:
        print(f"aviso: {f} no tiene filas en la corrida (sin hallazgos, o la corrida es anterior al diario)",
              file=sys.stderr)
    archivos = sorted(set(hall) | en_carpeta | set(cruce))
    info = {}
    for k, f in enumerate(archivos, 1):
        print(f"  [{k}/{len(archivos)}] {f}", file=sys.stderr)
        info[f] = sesion(a.diarios / f)
    orden = sorted(archivos, key=lambda f: (info[f][0] or "9999", f.lower()))
    ancla = {f: f"d{k:02d}" for k, f in enumerate(orden, 1)}
    misma_fecha = defaultdict(list)
    for f in orden:
        if info[f][0]:
            misma_fecha[info[f][0]].append(f)

    g = {f: Counter(r["gravedad"] for r in hall[f]) for f in archivos}
    gc = {f: Counter(r["gravedad"] for r in cruce[f] if r["codigo"] not in DEL_INFORME) for f in archivos}
    n_del_informe = sum(r["codigo"] in DEL_INFORME for f in archivos for r in cruce[f])
    con_error = [f for f in archivos if g[f]["ERROR"]]
    con_error_total = [f for f in archivos if g[f]["ERROR"] or gc[f]["ERROR"]]
    informes = sorted({int(r["informe"]) for rs in cruce.values() for r in rs})

    L = []
    w = L.append
    w("# Errores en los Diarios de Sesión")
    w("")
    w(f"Generado el {dt.date.today():%d-%m-%Y} con `herramientas/reporte_errores.py` a partir de las corridas de "
      f"referencia: **{len(archivos)} diarios** (`{a.corrida.name}`)"
      + (f" y el cruce con los informes de sesión (`{a.informes.name}`; con observaciones en "
         f"{len(informes)} informes, del N.° {informes[0]} al {informes[-1]})." if informes else "."))
    w("")
    w("**Cómo leerlo**")
    w("")
    w("- 🔴 **ERROR**: hay que corregir. 🟡 **REVISAR**: casi siempre es un error, pero tiene excepciones "
      "legítimas. ⚪ **AVISO**: formato; acá sólo se cuentan.")
    w("- **p.N** es el número de párrafo contando sólo los párrafos con texto (los vacíos no cuentan). Para "
      "ubicarlos en Word, subir el diario al revisor (`streamlit run revisor_diario.py`) y descargar \"Diario "
      "con los hallazgos como comentarios de Word\": cada uno queda al margen de su párrafo.")
    w("- El **cruce con el informe de sesión** compara el diario con la lista oficial de sanciones de la "
      "Dirección de Asuntos Parlamentarios. Los errores **del propio informe** (autores mal escritos, SOBRE "
      "TABLAS contradictorio, sanciones ilegibles) no son del diario: se cuentan aparte y se listan en "
      "[errores_informes.md](errores_informes.md).")
    w("- Algunas sesiones tienen más de un archivo (borrador y versión final): se listan todos; corregir el que "
      "va a la firma.")
    w("- Las reglas de cada control están en [ESTRUCTURA_DIARIO.md](../ESTRUCTURA_DIARIO.md) §5 y §6.")
    w("")

    w('<a id="resumen"></a>')
    w("")
    w("## Resumen")
    w("")
    tot = sum(g.values(), Counter())
    totc = sum(gc.values(), Counter())
    w("| | 🔴 ERROR | 🟡 REVISAR | ⚪ AVISO |")
    w("|---|---:|---:|---:|")
    w(f"| Controles del diario | {tot['ERROR']} | {tot['REVISAR']} | {tot['AVISO']} |")
    if informes:
        w(f"| Cruce con el informe de sesión (sobre el diario) | {totc['ERROR']} | {totc['REVISAR']} | — |")
    w("")
    if n_del_informe:
        w(f"Además, los informes de sesión tienen **{n_del_informe} errores propios**, que no son del diario: ver "
          "[errores_informes.md](errores_informes.md).")
        w("")
    w(f"**{len(con_error)} de {len(archivos)} diarios tienen al menos un ERROR** en sus controles"
      + (f" ({len(con_error_total)} contando también el cruce con el informe)." if informes else "."))
    w("")

    w("### Los controles que más fallan")
    w("")
    w("| Control | Gravedad | Hallazgos | Diarios | Qué significa |")
    w("|---|---|---:|---:|---|")
    grupos = defaultdict(set)
    cuenta = Counter()
    for f in archivos:
        for r in hall[f] + cruce[f]:
            if r["gravedad"] != "AVISO" and r["codigo"] not in DEL_INFORME:
                grupos[(r["codigo"], r["gravedad"])].add(f)
                cuenta[(r["codigo"], r["gravedad"])] += 1
    for (cod, grav), n in sorted(cuenta.items(), key=lambda x: (ORDEN[x[0][1]], -x[1], x[0][0])):
        w(f"| `{cod}` | {ICONO[grav]} {grav} | {n} | {len(grupos[(cod, grav)])} | {celda(CATALOGO.get(cod, ''))} |")
    w("")

    w("### Por diario")
    w("")
    w("| Fecha | Diario | Sesión | 🔴 | 🟡 | ⚪ | Cruce 🔴 / 🟡 |")
    w("|---|---|---|---:|---:|---:|---|")
    for f in orden:
        c, cc = g[f], gc[f]
        cruce_txt = f"{cc['ERROR']} / {cc['REVISAR']}" if cc["ERROR"] or cc["REVISAR"] else ""
        w(f"| {fecha_es(info[f][0])} | [{celda(f)}](#{ancla[f]}) | {celda(info[f][1])} | {c['ERROR'] or ''} | "
          f"{c['REVISAR'] or ''} | {c['AVISO'] or ''} | {cruce_txt} |")
    w("")
    w("Cruce vacío: el diario no tiene observaciones en el cruce, o no hay un informe de sesión de esa fecha.")
    w("")

    w("## Detalle por diario")
    w("")
    for f in orden:
        fecha, nombre = info[f]
        c = g[f]
        w(f'<a id="{ancla[f]}"></a>')
        w("")
        w(f"### {fecha_es(fecha)} · {f}")
        w("")
        resumen = " · ".join(x for x in (nombre, f"🔴 {c['ERROR']}", f"🟡 {c['REVISAR']}", f"⚪ {c['AVISO']}") if x)
        w(f"{resumen} · [↑ resumen](#resumen)")
        w("")
        otros = [x for x in misma_fecha.get(fecha, []) if x != f]
        if otros:
            w("> Otra versión de esta sesión: " + ", ".join(f"[{celda(x)}](#{ancla[x]})" for x in otros) + ".")
            w("")
        if f in sin_corrida:
            w("_Sin filas en la corrida de referencia: no tiene hallazgos, o el diario es posterior a la corrida._")
            w("")
        numero = 0
        filas = sorted(hall[f], key=por_parrafo)
        errores = [r for r in filas if r["gravedad"] == "ERROR"]
        revisar = [r for r in filas if r["gravedad"] == "REVISAR"]
        if errores:
            w(f"**🔴 Errores ({len(errores)})**")
            w("")
            numero = tabla(w, errores, numero)
        if revisar:
            w(f"**🟡 Para revisar ({len(revisar)})**")
            w("")
            numero = tabla(w, revisar, numero)
        avisos(w, [r for r in filas if r["gravedad"] == "AVISO"], "**⚪ Avisos de formato**")
        if not errores and not revisar and not c["AVISO"] and f not in sin_corrida:
            w("Sin errores ni observaciones.")
            w("")
        if cruce[f]:
            nums = sorted({r["informe"] for r in cruce[f]}, key=int)
            fc = sorted(cruce[f], key=lambda r: (ORDEN[r["gravedad"]], por_parrafo(r)))
            importantes = [r for r in fc if r["codigo"] not in DEL_INFORME]
            w(f"**Cruce con el Informe de Sesión N.° {', '.join(nums)}**")
            w("")
            if importantes:
                w("| # | Gravedad | Párrafo | Control | Detalle |")
                w("|---:|---|---|---|---|")
                for r in importantes:
                    numero += 1
                    p = f"p.{r['parrafo']}" if r["parrafo"] else "todo el diario"
                    w(f"| {numero} | {ICONO[r['gravedad']]} | {p} | `{r['codigo']}` | {celda(r['mensaje'])} |")
                w("")
            avisos(w, [r for r in fc if r["codigo"] in DEL_INFORME],
                   "Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md))")
            if not importantes:
                w("Sin observaciones sobre el diario.")
                w("")

    a.salida.parent.mkdir(parents=True, exist_ok=True)
    a.salida.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"{len(archivos)} diarios, {len(con_error)} con ERROR -> {a.salida}", file=sys.stderr)


if __name__ == "__main__":
    main()
