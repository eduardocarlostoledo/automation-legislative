"""
Formas canónicas para comparar documentos sin depender de cómo está escrito cada uno:

- expediente: "D-70923/26" (expte), en cualquier parte del texto (RE_EXPEDIENTE);
- sanción: ("D"|"R"|"C"|"C.L.P.R", "S/T"|"", número, "2026/27") o ("LEY", "VIII", 121) (_clave),
  y su forma escrita "C.R./D. S/T 79-2026/27" / "Ley VIII - N.° 121" (_fmt).

Remisiones, Apéndice, informe de sesión y Boletín se cruzan por estas claves, nunca por el texto.
"""

from __future__ import annotations

import re

# "C.R./C.L.P.R. 01-2024/25": resolucion de la Comision Legislativa Permanente (29-01-2025)
RE_CLAVE_CR = re.compile(
    r"c\.?\s*r\.?\s*/\s*(?P<tipo>C\.?\s*L\.?\s*P\.?\s*R|[DRC])\s*[.\-]?\s*(?P<st>S\s*/\s*T\.?)?\s*(?P<num>\d{1,4})\s*[-–/]\s*(?P<per>\d{4}\s*/\s*(?:\d{2})?\d{2})", re.I)
# "LEY VII - N.° 104" / "Ley NºVIII-121" / "Ley N° XXIV N° 87" / "LEY VI - N.°358"
RE_CLAVE_LEY = re.compile(
    r"\bley\s+(?:N\s*[.°º]*\s*)?(?P<rama>[IVXLC]{1,6})\s*[-–]?\s*(?:N\s*[.°º]*\s*°?\s*)?(?P<num>\d{1,4})", re.I)
# Numero de expediente en cualquier parte del texto: "D-70923/26", "Expediente D-70923/26",
# "PE-11282/26" (mensajes del Poder Ejecutivo), "CO-6470/25" (comunicaciones oficiales)
RE_EXPEDIENTE = re.compile(r"\b(?P<letra>PE|PP|CO|[DEP])\s*[-–]\s*(?P<num>\d{3,6})\s*/\s*(?P<anio>\d{2})\b")


def expte(letra, num, anio):
    """Forma canonica de un numero de expediente: 'D-70923/26'."""
    return f"{letra.upper()}-{int(num)}/{anio}"


def _periodo(per):
    """'2026/27' -> '2026/27'; '2026/2027' -> '2026/27' (mismo periodo, formato no estandar)."""
    a, _, b = re.sub(r"\s", "", per).partition("/")
    return f"{a}/{b[-2:]}"


def _clave(texto):
    m = RE_CLAVE_CR.search(texto)
    if m:
        tipo = m.group("tipo").upper()
        if len(tipo) > 1:                   # "C.L.P.R" escrito con o sin puntos y espacios
            tipo = "C.L.P.R"
        return (tipo, "S/T" if m.group("st") else "",
                int(m.group("num")), _periodo(m.group("per")))
    m = RE_CLAVE_LEY.search(texto)
    if m:
        return ("LEY", m.group("rama").upper(), int(m.group("num")))
    return None


def _fmt(clave):
    if not clave:
        return "?"
    if clave[0] == "LEY":
        return f"Ley {clave[1]} - N.° {clave[2]}"
    return f"C.R./{clave[0]}. {clave[1] + ' ' if clave[1] else ''}{clave[2]}-{clave[3]}"


# Nombres públicos para los revisores nuevos (los de guion bajo quedan por compatibilidad)
clave_sancion = _clave
texto_clave = _fmt
