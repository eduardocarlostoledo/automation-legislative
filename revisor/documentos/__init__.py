"""
Un módulo por tipo de documento. Importarlo lo registra en revisor.registro.

informe_sesion no es un tipo que se revise solo: es la fuente externa con que se cruza el diario.
"""

from . import boletin, diario, dictamen, vt  # noqa: F401
