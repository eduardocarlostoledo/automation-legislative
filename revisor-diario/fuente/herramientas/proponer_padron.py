#!/usr/bin/env python
"""
Propone un padron a partir de las portadas de los diarios y lo compara con padron_diputados.json.

NO sobrescribe el padron: escribe padron_propuesto.json para revisarlo a mano. El padron es una
fuente curada; regenerarlo a ciegas desde los diarios mete sus errores adentro (asi aparecio
"ZALEZAK" como persona, por una errata del 31-10-2024).

Como infiere:
- Una persona se identifica por (apellido, primer nombre), sin acentos.
- Se ignoran las portadas con menos de 30 nombres (Comision Legislativa Permanente).
- desde: el 10-dic del periodo en que aparece por primera vez, salvo que entre a mitad de
  periodo (no esta en el primer diario del periodo): entonces, la fecha de ese diario.
- hasta: null si esta en el ultimo diario; si sale a mitad de periodo, el dia anterior al
  primer diario donde ya no esta; si sale con la renovacion, el 9-dic.
Las fechas de reemplazo quedan con la precision de "entre dos sesiones".

Uso:
    python herramientas/proponer_padron.py [--diarios CARPETA]
"""

import argparse
import collections
import datetime as dt
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

import estructura_diario as ed          # noqa: E402


def inicio_periodo(fecha):
    """La Camara renueva la mitad el 10 de diciembre de los años impares."""
    y = int(fecha[:4]) if fecha[5:] >= "12-10" else int(fecha[:4]) - 1
    y = y if y % 2 == 1 else y - 1
    return f"{y}-12-10"


def fin_periodo(fecha):
    return f"{int(inicio_periodo(fecha)[:4]) + 2}-12-09"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--diarios", type=Path, default=Path(r"C:\Users\PC\Documents\LEGIS-AI\diarios"))
    a = ap.parse_args()

    portadas = []
    for f in sorted(a.diarios.glob("*.docx")):
        d = ed.parsear(ed.leer_parrafos(f))
        if len(d.portada.diputados) >= 30:
            portadas.append((d.fecha_sesion(), d.portada.diputados))
    fechas = sorted({f for f, _ in portadas})
    visto, formas = collections.defaultdict(set), collections.defaultdict(collections.Counter)
    for fecha, personas in portadas:
        for x in personas:
            k = (ed.norm(x.apellido), ed.norm(x.nombres).split()[0])
            visto[k].add(fecha)
            formas[k][(x.apellido, x.nombres)] += 1

    propuesto = []
    for k, fs in visto.items():
        primera, ultima = min(fs), max(fs)
        del_periodo = [f for f in fechas if inicio_periodo(f) == inicio_periodo(primera)]
        desde = inicio_periodo(primera) if primera == del_periodo[0] else primera
        if ultima == fechas[-1]:
            hasta = None
        else:
            siguiente = next(f for f in fechas if f > ultima)
            hasta = (fin_periodo(ultima) if inicio_periodo(siguiente) != inicio_periodo(ultima)
                     else (dt.date.fromisoformat(siguiente) - dt.timedelta(days=1)).isoformat())
        apellido, nombres = max(formas[k].items(), key=lambda kv: (kv[1], len(kv[0][1])))[0]
        propuesto.append({"apellido": apellido, "nombres": nombres, "desde": desde, "hasta": hasta,
                          "_visto_en": len(fs)})
    propuesto.sort(key=lambda m: (ed.norm(m["apellido"]), ed.norm(m["nombres"])))
    (AQUI.parent / "padron_propuesto.json").write_text(
        json.dumps({"diputados": propuesto}, ensure_ascii=False, indent=1), encoding="utf-8")

    actual = {(ed.norm(m.apellido), ed.norm(m.nombres).split()[0]): m for m in ed.cargar_padron()}
    print(f"{len(portadas)} portadas · {len(propuesto)} personas propuestas · {len(actual)} en el padrón actual\n")
    for m in propuesto:
        k = (ed.norm(m["apellido"]), ed.norm(m["nombres"]).split()[0])
        cur = actual.pop(k, None)
        if cur is None:
            print(f"  NUEVO     {m['apellido']}, {m['nombres']} ({m['desde']} a {m['hasta']}; visto en {m['_visto_en']})"
                  + ("   <- visto una sola vez: ¿errata?" if m["_visto_en"] == 1 else ""))
        elif (cur.desde, cur.hasta) != (m["desde"], m["hasta"]):
            print(f"  FECHAS    {cur.nombre}: padrón {cur.desde} a {cur.hasta} · propuesto {m['desde']} a {m['hasta']}")
    for m in actual.values():
        print(f"  SÓLO EN EL PADRÓN  {m.nombre} ({m.desde} a {m.hasta})")
    print("\n-> padron_propuesto.json (revisar y pasar a mano a padron_diputados.json)")


if __name__ == "__main__":
    main()
