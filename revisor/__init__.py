"""
Revisor de documentación legislativa de la Cámara de Representantes de Misiones.

    revisor/nucleo/       lo común: lectura (.docx/.txt/.pdf), texto y numerales, claves de
                          expediente y sanción, padrón, hallazgos, comentarios de Word
    revisor/registro.py   los tipos de documento y la detección automática del tipo
    revisor/documentos/   un módulo por tipo de documento (hoy: diario) y el cruce con el
                          Informe de Sesión

Uso desde la línea de comandos: python -m revisor --help
"""

from .registro import Revision, TipoDocumento, detectar, obtener, registrar, tipos  # noqa: F401
from . import documentos  # noqa: F401,E402  (registra los tipos de documento)
