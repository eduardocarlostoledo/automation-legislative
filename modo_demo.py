"""
Modo demostración de la web, para publicarla fuera de la red de la Cámara.

Se activa con REVISOR_DEMO=1. Queda abierta a quien tenga el enlace. Es la herramienta completa, con
tres diferencias con el uso normal:
    - ofrece para descargar un diario y un informe de sesión de muestra, o probarlos con un clic;
    - no tiene el campo "número / URL": descarga lo que se le escriba, y publicado serviría para
      pedir direcciones de otra red;
    - limita los archivos que se suben (tamaño, contenido descomprimido, páginas del informe).

Sin REVISOR_DEMO la web funciona como siempre.
"""

from __future__ import annotations

import io
import os
import zipfile
from pathlib import Path

import streamlit as st

RAIZ = Path(__file__).resolve().parent
DIARIO = RAIZ / "DIARIO 25-06-2026 VT COMPLETA.docx"
INFORME = RAIZ / "herramientas" / "informes" / "395.pdf"       # VIII Sesión Ordinaria, 25-06-2026
URL_PUBLICADO = ("https://www.diputadosmisiones.gov.ar/nuevo/archivos/publicaciones/vt_is_ds/"
                 "DS_3806_20261013135641.pdf")
MIME_DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"

MAX_MB = 50                             # por archivo
MAX_MB_DESCOMPRIMIDO = 300              # un .docx es un zip: uno chico puede expandirse a varios GB
MAX_PAGINAS_INFORME = 60                # el más largo de los informes 365 a 402 tiene 26


class Muestra:
    """El diario de muestra, con lo que la web usa de un archivo subido."""
    name = DIARIO.name

    def getvalue(self) -> bytes:
        return DIARIO.read_bytes()


def activo() -> bool:
    return os.environ.get("REVISOR_DEMO") == "1"


def problema_docx(datos: bytes) -> str | None:
    """Por qué no se puede revisar este .docx, o None si se puede."""
    try:
        with zipfile.ZipFile(io.BytesIO(datos)) as z:
            if "word/document.xml" not in z.namelist():
                return "El archivo no es un documento de Word (.docx)."
            total = sum(i.file_size for i in z.infolist())
    except zipfile.BadZipFile:
        return "El archivo está dañado o no es un documento de Word (.docx)."
    if total > MAX_MB_DESCOMPRIMIDO * 1024 * 1024:
        return "El documento es demasiado grande para la demostración."
    return None


def problema_informe(datos: bytes) -> str | None:
    """Por qué no se puede usar este PDF como informe de sesión, o None si se puede."""
    import pdfplumber

    try:
        with pdfplumber.open(io.BytesIO(datos)) as pdf:
            paginas = len(pdf.pages)
    except Exception:                                           # pdfminer levanta muchos tipos distintos
        return "El PDF del informe está dañado o no se puede leer."
    if paginas > MAX_PAGINAS_INFORME:
        return (f"El PDF tiene {paginas} páginas: no parece un Informe de Sesión. Si es el Diario de Sesión, "
                "va en el otro campo y en Word (.docx), no en PDF.")
    return None


def _usar_muestra() -> None:
    st.session_state["demo_muestra"] = True


def elegir() -> tuple:
    """(diario, bytes del informe o None, origen del informe). Corta el script si todavía no hay diario."""
    st.info("**Demostración operativa.** Descargá los archivos de muestra y subilos, o probá con tus propios "
            "archivos. Se procesan en un servidor externo a la Cámara y no se archivan: no subas documentos "
            "reservados.")

    # Lo que ya no hace falta se pliega: en el celular, si no, el resultado queda varias pantallas más abajo
    subido = st.session_state.get("demo_diario") is not None
    muestra = not subido and st.session_state.get("demo_muestra", False)

    with st.expander("**1 · Descargá los archivos de muestra**", expanded=not (subido or muestra)):
        st.caption("VIII Sesión Ordinaria, 25 de junio de 2026")
        a, b = st.columns(2)
        a.download_button("⬇️ Diario de Sesión (Word)", DIARIO.read_bytes(), mime=MIME_DOCX, on_click="ignore",
                          file_name="Diario de Sesion 25-06-2026.docx", width="stretch")
        b.download_button("⬇️ Informe de Sesión (PDF)", INFORME.read_bytes(), mime="application/pdf", on_click="ignore",
                          file_name="Informe de Sesion 25-06-2026.pdf", width="stretch")
        st.caption(f"El diario se revisa en Word, antes de la firma. [Ver el PDF publicado]({URL_PUBLICADO})")

    with st.expander("**2 · Subilos para revisarlos**", expanded=not muestra):
        a, b = st.columns(2)
        diario = a.file_uploader("Diario de Sesión (.docx)", type=["docx"], max_upload_size=MAX_MB,
                                 key="demo_diario")
        informe = b.file_uploader("Informe de Sesión (PDF, opcional)", type=["pdf"], max_upload_size=MAX_MB)
        st.button("▶️ Probar con la muestra, sin descargar nada", type="primary", width="stretch",
                  disabled=subido, on_click=_usar_muestra)

    if diario is not None:
        st.session_state["demo_muestra"] = False
        if problema := problema_docx(diario.getvalue()):
            st.error(problema)
            st.stop()
        if informe is None:
            return diario, None, ""
        if problema := problema_informe(informe.getvalue()):
            st.error(f"{problema} Se revisa el diario sin el informe.")
            return diario, None, ""
        return diario, informe.getvalue(), informe.name

    if muestra:
        cruzar = st.toggle("Cruzar con el Informe de Sesión", value=True,
                           help="Apagado: sólo los controles internos del diario. Encendido: además verifica cada "
                                "sanción informada contra el debate y el Apéndice.")
        return Muestra(), INFORME.read_bytes() if cruzar else None, "395" if cruzar else ""

    if informe is not None:
        st.warning("Falta subir el Diario de Sesión (.docx).")
    st.stop()
