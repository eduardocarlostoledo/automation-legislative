"""
Comentarios de Word: una copia del .docx con cada hallazgo al margen de su párrafo. El texto no
se modifica.
"""

from __future__ import annotations

import io
from collections import defaultdict

from .hallazgos import Hallazgo
from .lectura import _abrir

def anotar_docx(origen, hallazgos: list[Hallazgo], autor="Revisor del Diario") -> bytes:
    """
    Devuelve una COPIA del diario con un comentario de Word en cada parrafo con hallazgo.
    El texto no se modifica: los comentarios van al margen, como una revision humana.
    Los hallazgos sin parrafo (de todo el documento) van juntos en el primer parrafo.
    """
    doc = _abrir(origen)
    # Mismo recorrido que leer_parrafos: los indices coinciden
    parrafos = [p for p in doc.paragraphs if p.text.strip()]
    por_parrafo, globales = defaultdict(list), []
    for h in hallazgos:
        (por_parrafo[h.parrafo] if h.parrafo is not None else globales).append(h)
    if globales and parrafos:
        por_parrafo[0] = globales + por_parrafo.get(0, [])
    for i, hs in por_parrafo.items():
        if i is None or i >= len(parrafos) or not parrafos[i].runs:
            continue
        texto = "\n".join(f"[{h.gravedad}] {h.codigo}: {h.mensaje}" for h in hs)
        doc.add_comment(parrafos[i].runs, text=texto, author=autor, initials="RD")
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
