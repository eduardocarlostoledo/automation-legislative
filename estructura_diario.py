#!/usr/bin/env python
"""
Compatibilidad: el revisor del Diario de Sesión vive ahora en el paquete revisor
(revisor/documentos/diario.py, con lo común en revisor/nucleo/).

Este archivo hace que sigan funcionando, sin cambios:

    import estructura_diario as ed                      la web, las herramientas, las pruebas
    python estructura_diario.py DIARIO.docx [--csv …] [--anotar] [--informe N]

`import estructura_diario` devuelve el MISMO módulo del paquete (no una copia): sys.modules apunta
a revisor.documentos.diario, así que también responden los nombres internos (ed._fmt, ed.difflib).

Para documentos de cualquier tipo: python -m revisor --help
"""

import sys

from revisor.documentos import diario as _diario

if __name__ == "__main__":
    sys.exit(_diario.main(sys.argv[1:]))
else:
    sys.modules[__name__] = _diario
