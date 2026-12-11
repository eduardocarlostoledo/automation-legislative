"""
Lectura de documentos como una lista de párrafos con texto: .docx (reparando imágenes dañadas),
.txt (UTF-8 o Windows-1252) y .pdf (una línea = un párrafo, con su página).

Parrafo.i cuenta SÓLO los párrafos con texto: es el número que reportan los hallazgos y el que usa
nucleo.word.anotar_docx para ubicar cada comentario de Word.
"""

from __future__ import annotations

import base64
import io
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path

import docx
from docx.oxml.ns import qn

# PNG de 1x1: reemplaza imagenes dañadas. Hay diarios con el logo corrupto (CRC roto) que
# python-docx no abre, aunque el texto este intacto.
_PNG_VACIO = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


@dataclass
class Parrafo:
    i: int          # indice entre los parrafos NO vacios (es el que se reporta)
    estilo: str     # "Heading 1", "Título 2", "Normal"...
    texto: str
    # Nivel de esquema efectivo (1-9): el que usa Word para el indice y los marcadores del PDF.
    # Puede venir del estilo o estar aplicado a mano sobre un "Normal" (13-08-2026: 112 EXPTE).
    esquema: int | None = None
    pagina: int | None = None       # página del PDF (sólo al leer un .pdf)

    @property
    def nivel(self):
        """1 / 2 / 3 si el estilo es de encabezado, None si no."""
        m = re.match(r"^\s*(?:Heading|T[íi]tulo)\s+([1-9])\s*$", self.estilo or "", re.I)
        return int(m.group(1)) if m else None

    @property
    def es_indice(self):
        """Parrafo del INDICE automatico de Word: 'toc 1', 'TOC Heading', 'Título TDC'."""
        e = (self.estilo or "").lower()
        return e.startswith("toc") or "tdc" in e

    @property
    def nivel_indice(self):
        m = re.match(r"^\s*toc\s+([1-9])\s*$", self.estilo or "", re.I)
        return int(m.group(1)) if m else None


def _fuente(origen):
    """Ruta, bytes o archivo abierto -> algo que docx/zipfile puedan leer (se puede releer)."""
    if isinstance(origen, (bytes, bytearray)):
        return io.BytesIO(origen)
    if hasattr(origen, "read"):
        origen.seek(0)
        return origen
    return str(origen)


def _abrir(origen):
    try:
        return docx.Document(_fuente(origen))
    except zipfile.BadZipFile:
        pass
    entrada = zipfile.ZipFile(_fuente(origen))
    partes = {}
    for item in entrada.infolist():
        try:
            partes[item.filename] = entrada.read(item.filename)
        except Exception:
            if item.filename == "word/document.xml":
                raise
            partes[item.filename] = _PNG_VACIO
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as salida:
        for item in entrada.infolist():
            salida.writestr(item, partes[item.filename])
    buf.seek(0)
    return docx.Document(buf)


def _outline(ppr):
    """w:outlineLvl de un pPr como nivel 1-9; 0 = texto independiente; None = no lo define."""
    ol = ppr.find(qn("w:outlineLvl")) if ppr is not None else None
    if ol is None:
        return None
    v = int(ol.get(qn("w:val")))
    return v + 1 if v < 9 else 0


def _esquema_estilo(estilo):
    """Nivel de esquema que define el estilo o alguno de sus estilos base."""
    s, vistos = estilo, set()
    while s is not None and s.style_id not in vistos:
        vistos.add(s.style_id)
        if (v := _outline(s.element.pPr)) is not None:
            return v or None
        s = s.base_style
    m = re.match(r"^\s*(?:Heading|T[íi]tulo)\s+([1-9])\s*$", estilo.name if estilo else "", re.I)
    return int(m.group(1)) if m else None


def leer_parrafos(ruta) -> list[Parrafo]:
    """Parrafos no vacios con su estilo. El estilo se resuelve una vez por styleId (rapido)."""
    cache, salida = {}, []
    for p in _abrir(ruta).paragraphs:
        texto = p.text.strip()
        if not texto:
            continue
        clave = getattr(p._p, "style", None)     # None = estilo por defecto (Normal)
        if clave not in cache:
            cache[clave] = (p.style.name if p.style else "Normal", _esquema_estilo(p.style))
        nombre, esquema = cache[clave]
        directo = _outline(p._p.pPr)             # aplicado a mano: gana sobre el del estilo
        if directo is not None:
            esquema = directo or None
        salida.append(Parrafo(len(salida), nombre, texto, esquema))
    return salida


# Las exportaciones .txt de la Cámara vienen en UTF-8 o en Windows-1252; latin-1 nunca falla.
CODIFICACIONES = ("utf-8-sig", "cp1252", "latin-1")


def _bytes(origen):
    if isinstance(origen, (bytes, bytearray)):
        return bytes(origen)
    if hasattr(origen, "read"):
        origen.seek(0)
        return origen.read()
    return Path(origen).read_bytes()


def leer_txt(origen) -> list[Parrafo]:
    """Una línea con texto = un párrafo."""
    datos = _bytes(origen)
    for codificacion in CODIFICACIONES:
        try:
            texto = datos.decode(codificacion)
            break
        except UnicodeDecodeError:
            continue
    salida = []
    for linea in texto.splitlines():
        if t := linea.strip():
            salida.append(Parrafo(len(salida), "Texto", t))
    return salida


def leer_pdf(origen) -> list[Parrafo]:
    """Una línea con texto = un párrafo, con su página. Necesita pdfplumber."""
    import pdfplumber                   # sólo para PDF: el resto del revisor no lo necesita

    salida = []
    with pdfplumber.open(io.BytesIO(_bytes(origen))) as pdf:
        for n, pagina in enumerate(pdf.pages, 1):
            for linea in (pagina.extract_text() or "").splitlines():
                if t := linea.strip():
                    salida.append(Parrafo(len(salida), "PDF", t, pagina=n))
    return salida


LECTORES = {".docx": leer_parrafos, ".txt": leer_txt, ".pdf": leer_pdf}


def leer_documento(origen, nombre=None) -> list[Parrafo]:
    """Ruta, bytes o archivo abierto -> párrafos con texto. Con bytes, `nombre` dice el formato."""
    ext = Path(nombre or ("" if isinstance(origen, (bytes, bytearray)) else getattr(origen, "name", origen))).suffix.lower()
    if ext not in LECTORES:
        raise ValueError(f"Formato no soportado: '{ext or '?'}'. Se leen: {', '.join(LECTORES)}")
    return LECTORES[ext](origen)
