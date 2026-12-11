"""
Hallazgo: un problema encontrado en un documento, con su código de control, su gravedad y el
párrafo donde está. Es lo que devuelven todos los revisores.

Gravedades: ERROR = hay que corregir · REVISAR = casi siempre es un error, con excepciones
legítimas · AVISO = formato, o error de OTRO documento.
"""

from __future__ import annotations

from dataclasses import dataclass

GRAVEDADES = ("ERROR", "REVISAR", "AVISO")
ORDEN = {g: k for k, g in enumerate(GRAVEDADES)}
ICONO = {"ERROR": "🔴", "REVISAR": "🟡", "AVISO": "⚪"}


@dataclass
class Hallazgo:
    codigo: str         # ver la tabla de controles en ESTRUCTURA_DIARIO.md
    gravedad: str       # ERROR (hay que corregir) / REVISAR (probable error) / AVISO (formato)
    parrafo: int | None
    mensaje: str

    def __str__(self):
        donde = f"p.{self.parrafo}" if self.parrafo is not None else "—"
        return f"[{self.gravedad:7}] {self.codigo:18} {donde:>8}  {self.mensaje}"
