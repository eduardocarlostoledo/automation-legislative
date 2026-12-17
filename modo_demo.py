"""
Modo demostración de la web, para publicarla fuera de la red de la Cámara.

Se activa con REVISOR_DEMO=1. Queda abierta a quien tenga el enlace, y por eso no acepta archivos ni
URL: sólo muestra el diario de ejemplo del repositorio y su informe de sesión. Así no suben documentos
internos a un servidor externo, ni se la puede usar para pedir direcciones de otra red (el campo
"número / URL" del uso normal descarga lo que se le escriba).

Sin REVISOR_DEMO la web funciona como siempre.
"""

from __future__ import annotations

import os
from pathlib import Path

import streamlit as st

RAIZ = Path(__file__).resolve().parent
DIARIO = RAIZ / "DIARIO 25-06-2026 VT COMPLETA.docx"
INFORME = RAIZ / "herramientas" / "informes" / "395.pdf"       # VIII Sesión Ordinaria, 25-06-2026


class Muestra:
    """El diario de muestra, con lo que la web usa de un archivo subido."""
    name = DIARIO.name

    def getvalue(self) -> bytes:
        return DIARIO.read_bytes()


def activo() -> bool:
    return os.environ.get("REVISOR_DEMO") == "1"


def elegir() -> tuple[Muestra, bytes | None, str]:
    """(diario, bytes del informe o None, origen del informe)."""
    st.info("**Demostración** con el diario de la VIII Sesión Ordinaria (25-06-2026) y su Informe de Sesión. "
            "En el uso normal, acá se sube el .docx del diario a revisar. La carga de archivos está "
            "deshabilitada en esta versión.")
    cruzar = st.toggle("Cruzar con el Informe de Sesión N.º 395 de Asuntos Parlamentarios", value=True,
                       help="Apagado: sólo los controles internos del diario. Encendido: además verifica cada "
                            "sanción informada contra el debate y el Apéndice.")
    return Muestra(), INFORME.read_bytes() if cruzar else None, "395" if cruzar else ""
