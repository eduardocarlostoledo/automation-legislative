#!/usr/bin/env python
"""
Arma (o actualiza) el corpus local de Boletines de Asuntos Entrados para calibrar el revisor.

Busca los .docx de Boletín en las carpetas de sesión de Z: ("BAE …", "BOLETÍN …"), descarta los
duplicados exactos (SHA-256) y los copia a corpus/bae/ como "<fecha de sesión> BAE.docx":

- la fecha sale del encabezado de la sesión ("… - DIA: 17-09-2026") o, si no está, del nombre;
- el nombre NO conserva el original: en Z: muchos llevan el nombre de quien los armó, y la corrida
  de referencia va a un repositorio público. La correspondencia queda en corpus/bae/ORIGEN.csv,
  que como todo corpus/ no se versiona.

También escribe corpus/bae/MANIFIESTO.sha256 (verificar con: sha256sum -c MANIFIESTO.sha256).

Uso:
    python herramientas/armar_corpus_bae.py                         # Z:\\DIARIOS 2025 y 2026
    python herramientas/armar_corpus_bae.py --origen "Z:\\DIARIOS 2027" --destino corpus/bae
"""

import argparse
import csv
import hashlib
import re
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent))

from revisor.documentos import boletin  # noqa: E402
from revisor.nucleo.lectura import leer_documento  # noqa: E402

MESES = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
RE_NUM = re.compile(r"(\d{1,2})\s*[-.]\s*(\d{1,2})\s*[-.]\s*(\d{2,4})")
RE_MES = re.compile(r"(\d{1,2})\s*([A-Za-z]{3,})\.?\s*(\d{4})")
RE_ES_BAE = re.compile(r"BAE|BOLET", re.I)


def fecha_del_nombre(nombre):
    if m := RE_NUM.search(nombre):
        a = int(m[3]) + (2000 if len(m[3]) == 2 else 0)
        return f"{a:04d}-{int(m[2]):02d}-{int(m[1]):02d}"
    if (m := RE_MES.search(nombre)) and (mes := m[2][:3].lower().replace("set", "sep")) in MESES:
        return f"{int(m[3]):04d}-{MESES.index(mes) + 1:02d}-{int(m[1]):02d}"
    return "sin-fecha"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--origen", type=Path, nargs="+", default=[Path(r"Z:\DIARIOS 2025"), Path(r"Z:\DIARIOS 2026")])
    ap.add_argument("--destino", type=Path, default=AQUI.parent / "corpus" / "bae")
    a = ap.parse_args()
    a.destino.mkdir(parents=True, exist_ok=True)

    origen_csv = a.destino / "ORIGEN.csv"
    ya = {}                                                 # sha -> fila de ORIGEN.csv
    if origen_csv.exists():
        with open(origen_csv, encoding="utf-8-sig") as fh:
            ya = {r["sha256"]: r for r in csv.DictReader(fh, delimiter=";")}
    usados = {r["archivo"] for r in ya.values()}

    candidatos = sorted(f for carpeta in a.origen for f in carpeta.rglob("*.docx")
                        if RE_ES_BAE.search(f.name) and not f.name.startswith("~$"))
    nuevos = 0
    for f in candidatos:
        sha = hashlib.sha256(f.read_bytes()).hexdigest()
        if sha in ya:
            continue
        b = boletin.parsear(leer_documento(f))
        fecha = b.sesion.fecha if b.sesion else fecha_del_nombre(f.name)
        nombre, k = f"{fecha} BAE.docx", 2
        while nombre in usados:
            nombre, k = f"{fecha} BAE ({k}).docx", k + 1
        usados.add(nombre)
        shutil.copy2(f, a.destino / nombre)
        ya[sha] = {"archivo": nombre, "nombre_original_en_Z": str(f.relative_to(f.anchor)), "sha256": sha}
        nuevos += 1
        print(f"  + {nombre:26} N° {b.numero or '?':>3} · {len(b.proyectos):3} proyectos")

    filas = sorted(ya.values(), key=lambda r: r["archivo"])
    with open(origen_csv, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=["archivo", "nombre_original_en_Z", "sha256"], delimiter=";")
        w.writeheader()
        w.writerows(filas)
    with open(a.destino / "MANIFIESTO.sha256", "w", encoding="utf-8", newline="\n") as fh:
        for r in filas:
            fh.write(f"{r['sha256']} *{r['archivo']}\n")
    print(f"{nuevos} nuevos · {len(filas)} Boletines en {a.destino}")


if __name__ == "__main__":
    main()
