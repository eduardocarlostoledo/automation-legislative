"""
Padrón de diputados por mandato (desde/hasta): quién estaba en funciones cada día, y cómo
identificar a una persona escrita en un documento ("APELLIDO, Nombres") contra el padrón,
con homónimos, nombres incompletos y erratas.
"""

from __future__ import annotations

import difflib
import json
from dataclasses import dataclass
from pathlib import Path

from .texto import norm

# En la raíz del proyecto, curado a mano (ESTRUCTURA_DIARIO.md §10)
RUTA_PADRON = Path(__file__).resolve().parents[2] / "padron_diputados.json"
UMBRAL_ERRATA = 0.85        # similitud minima para leer "ZALEZAK" como ZALESAK


@dataclass
class Mandato:
    apellido: str
    nombres: str
    desde: str                          # ISO, inclusive
    hasta: str | None                   # ISO, inclusive; None = sigue en funciones

    @property
    def nombre(self):
        return f"{self.apellido}, {self.nombres}"

    def vigente(self, fecha):
        return self.desde <= fecha and (self.hasta is None or fecha <= self.hasta)


def cargar_padron(ruta=None) -> list[Mandato]:
    """Mandatos del padron. [] si el archivo no existe: los controles ASISTENCIA_* no corren."""
    ruta = Path(ruta or RUTA_PADRON)
    if not ruta.exists():
        return []
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    return [Mandato(x["apellido"], x["nombres"], x["desde"], x.get("hasta")) for x in datos["diputados"]]


def en_funciones(padron, fecha) -> list[Mandato]:
    return [m for m in padron if m.vigente(fecha)]


def _identificar(persona, candidatos):
    """
    (mandato, como) para "APELLIDO, Nombres" de la portada. como: "exacto", "nombre" (mismo
    apellido, nombres escritos distinto: "RÍOS, Walter"), "errata" ("ZALEZAK") o None.

    Hay homonimos en funciones al mismo tiempo (tres Nuñez): el apellido solo no alcanza, tiene
    que coincidir al menos un nombre.
    """
    ap, nom = norm(persona.apellido), set(norm(persona.nombres).split())
    mismos = [m for m in candidatos if norm(m.apellido) == ap]
    for m in mismos:
        if norm(m.nombres) == norm(persona.nombres):
            return m, "exacto"
    con_nombre = [m for m in mismos if nom & set(norm(m.nombres).split())]
    if len(con_nombre) == 1:
        return con_nombre[0], "nombre"
    completo = norm(f"{persona.apellido}, {persona.nombres}")
    mejor = max(candidatos, default=None,
                key=lambda m: difflib.SequenceMatcher(None, completo, norm(m.nombre)).ratio())
    if mejor and difflib.SequenceMatcher(None, completo, norm(mejor.nombre)).ratio() >= UMBRAL_ERRATA:
        return mejor, "errata"
    return None, None
