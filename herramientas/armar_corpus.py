#!/usr/bin/env python
"""
Arma (o actualiza) un corpus local de documentos de un tipo para calibrar su revisor.

Busca los .docx del tipo en las carpetas de sesión de Z:, descarta los duplicados exactos (SHA-256)
y los copia a corpus/<tipo>/ como "<fecha de sesión> <TIPO>.docx":

- la fecha sale del propio documento (el encabezado de la sesión del Boletín, la fecha de la
  portada de la versión taquigráfica) o, si no está, del nombre del archivo;
- el nombre NO conserva el original: en Z: muchos llevan el nombre de quien los armó, y las corridas
  de referencia van a un repositorio público. La correspondencia queda en corpus/<tipo>/ORIGEN.csv,
  que como todo corpus/ no se versiona.

También escribe corpus/<tipo>/MANIFIESTO.sha256 (verificar con: sha256sum -c MANIFIESTO.sha256).

Uso:
    python herramientas/armar_corpus.py --tipo bae                  # Boletines de Z:\\DIARIOS 2025 y 2026
    python herramientas/armar_corpus.py --tipo vt                   # versiones taquigráficas sueltas
    python herramientas/armar_corpus.py --tipo vt --origen "Z:\\DIARIOS 2027" --destino OTRA/CARPETA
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

from revisor.nucleo.lectura import leer_documento  # noqa: E402
from revisor.nucleo.texto import norm  # noqa: E402

MESES = ("ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic")
RE_NUM = re.compile(r"(\d{1,2})\s*[-.]\s*(\d{1,2})\s*[-.]\s*(\d{2,4})")
RE_MES = re.compile(r"(\d{1,2})\s*([A-Za-z]{3,})\.?\s*(\d{4})")
RE_AAMMDD = re.compile(r"VT\s*(\d{2})(\d{2})(\d{2})", re.I)          # "VT260917.docx"
RE_FECHA_PORTADA = re.compile(r"^\s*(\d{1,2})\s+de\s+([a-záéíóú]+)\s+de\s+(\d{4})\s*$", re.I)


def fecha_del_nombre(nombre):
    if m := RE_AAMMDD.search(nombre):
        return f"20{m[1]}-{m[2]}-{m[3]}"
    if m := RE_NUM.search(nombre):
        a = int(m[3]) + (2000 if len(m[3]) == 2 else 0)
        return f"{a:04d}-{int(m[2]):02d}-{int(m[1]):02d}"
    if (m := RE_MES.search(nombre)) and (mes := m[2][:3].lower().replace("set", "sep")) in MESES:
        return f"{int(m[3]):04d}-{MESES.index(mes) + 1:02d}-{int(m[1]):02d}"
    return "sin-fecha"


def fecha_bae(ps):
    from revisor.documentos import boletin
    b = boletin.parsear(ps)
    return b.sesion.fecha if b.sesion else None


def fecha_vt(ps):
    """La fecha de la portada de la versión taquigráfica ("17 de septiembre de 2026")."""
    for p in ps[:15]:
        if (m := RE_FECHA_PORTADA.match(p.texto)) and (mes := norm(m[2])[:3]) in MESES:
            return f"{int(m[3]):04d}-{MESES.index(mes) + 1:02d}-{int(m[1]):02d}"
    return None


def es_vt(ps):
    """En Z: hay diarios en armado con "VT" en el nombre ("Diario de la XX Sesión Ordinaria"): la
    versión taquigráfica dice "VERSIÓN TAQUIGRÁFICA" en la portada (6 de 31 no lo decían)."""
    return any("TAQUIGR" in p.texto.upper() for p in ps[:12])


# Por tipo: cómo reconocer el archivo en Z: por el nombre, cómo confirmarlo por el contenido, el
# rótulo del nombre nuevo y cómo leer su fecha
TIPOS = {
    "bae": (lambda f: re.search(r"BAE|BOLET", f.name, re.I), lambda ps: True, "BAE", fecha_bae),
    # Versión taquigráfica suelta ("VT260917.docx", "VT 03-07-25.docx"), no el diario que la trae adentro
    "vt": (lambda f: re.search(r"(^|[^A-Z])VT", f.name, re.I) and not re.search(r"DIARIO", f.name, re.I),
           es_vt, "VT", fecha_vt),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tipo", choices=TIPOS, required=True)
    ap.add_argument("--origen", type=Path, nargs="+", default=[Path(r"Z:\DIARIOS 2025"), Path(r"Z:\DIARIOS 2026")])
    ap.add_argument("--destino", type=Path)
    a = ap.parse_args()
    es_del_tipo, confirmar, rotulo, leer_fecha = TIPOS[a.tipo]
    destino = a.destino or AQUI.parent / "corpus" / a.tipo
    destino.mkdir(parents=True, exist_ok=True)

    origen_csv = destino / "ORIGEN.csv"
    ya = {}                                                 # sha -> fila de ORIGEN.csv
    if origen_csv.exists():
        with open(origen_csv, encoding="utf-8-sig") as fh:
            ya = {r["sha256"]: r for r in csv.DictReader(fh, delimiter=";")}
    usados = {r["archivo"] for r in ya.values()}

    candidatos = sorted(f for carpeta in a.origen for f in carpeta.rglob("*.docx")
                        if es_del_tipo(f) and not f.name.startswith("~$"))
    nuevos = 0
    for f in candidatos:
        sha = hashlib.sha256(f.read_bytes()).hexdigest()
        if sha in ya:
            continue
        ps = leer_documento(f)
        if not confirmar(ps):
            print(f"  - {f.name}: por el contenido no es del tipo '{a.tipo}'")
            continue
        fecha = leer_fecha(ps) or fecha_del_nombre(f.name)
        nombre, k = f"{fecha} {rotulo}.docx", 2
        while nombre in usados:
            nombre, k = f"{fecha} {rotulo} ({k}).docx", k + 1
        usados.add(nombre)
        shutil.copy2(f, destino / nombre)
        ya[sha] = {"archivo": nombre, "nombre_original_en_Z": str(f.relative_to(f.anchor)), "sha256": sha}
        nuevos += 1
        print(f"  + {nombre}")

    filas = sorted(ya.values(), key=lambda r: r["archivo"])
    with open(origen_csv, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=["archivo", "nombre_original_en_Z", "sha256"], delimiter=";")
        w.writeheader()
        w.writerows(filas)
    with open(destino / "MANIFIESTO.sha256", "w", encoding="utf-8", newline="\n") as fh:
        for r in filas:
            fh.write(f"{r['sha256']} *{r['archivo']}\n")
    print(f"{nuevos} nuevos · {len(filas)} documentos en {destino}")


if __name__ == "__main__":
    main()
