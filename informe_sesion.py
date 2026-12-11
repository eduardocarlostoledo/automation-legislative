#!/usr/bin/env python
"""
Compatibilidad: la lectura del Informe de Sesión y su cruce con el diario viven ahora en
revisor/documentos/informe_sesion.py.

Este archivo hace que sigan funcionando, sin cambios:

    import informe_sesion as isn                        la web, las herramientas, las pruebas
    python informe_sesion.py 402                        lee y lista el informe
    python informe_sesion.py informe.pdf DIARIO.docx    cruza informe y diario

`import informe_sesion` devuelve el MISMO módulo del paquete (no una copia).
"""

import sys

from revisor.documentos import informe_sesion as _informe

if __name__ == "__main__":
    sys.exit(_informe.main(sys.argv[1:]))
else:
    sys.modules[__name__] = _informe
