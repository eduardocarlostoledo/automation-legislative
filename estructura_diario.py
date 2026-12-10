#!/usr/bin/env python
"""
Estructura logica del Diario de Sesion de la Camara de Representantes de Misiones (.docx)
y controles de fidelidad para revisarlo antes de pasarlo a la firma de la Presidencia.

Acompaña a ESTRUCTURA_DIARIO.md, que explica cada zona y cada control. Todo lo que este
modulo asume esta medido sobre 50 diarios reales (mayo 2023 a septiembre 2026).

Solo necesita python-docx (pip install python-docx). La asistencia se controla contra
padron_diputados.json, en esta misma carpeta. El cruce con el Informe de Sesion (PDF) esta en
informe_sesion.py y ademas necesita pdfplumber.

Uso:
    python estructura_diario.py "DIARIO 25-06-2026 VT COMPLETA.docx"
    python estructura_diario.py carpeta_con_diarios/          # todos los .docx
    python estructura_diario.py archivo.docx --csv hallazgos.csv
    python estructura_diario.py archivo.docx --anotar         # archivo_REVISADO.docx con comentarios
    python estructura_diario.py archivo.docx --informe 402    # + cruce con el informe de sesion
                                                              #   (numero, URL o ruta al PDF)

La version web (subir el .docx y ver los errores numerados) es revisor_diario.py:
    streamlit run revisor_diario.py

Desde otro script:
    from estructura_diario import leer_parrafos, parsear, controlar
    diario = parsear(leer_parrafos("archivo.docx"))
    for h in controlar(diario):
        print(h)
"""

from __future__ import annotations

import base64
import csv
import difflib
import io
import json
import re
import sys
import unicodedata
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import docx
from docx.oxml.ns import qn

# ─────────────────────────────────────────────────────────────────────────────────────────
# Lectura
# ─────────────────────────────────────────────────────────────────────────────────────────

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


# ─────────────────────────────────────────────────────────────────────────────────────────
# Numerales: romanos, cardinales y ordinales en palabras
# ─────────────────────────────────────────────────────────────────────────────────────────

def sin_acentos(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def norm(t):
    return " ".join(sin_acentos(t).lower().split())


def romano(s):
    val = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    s = s.upper().strip()
    if not s or any(c not in val for c in s):
        return None
    total = 0
    for a, b in zip(s, s[1:] + " "):
        total += -val[a] if b in val and val[b] > val[a] else val[a]
    return total


_CARDINALES = {
    "un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6,
    "siete": 7, "ocho": 8, "nueve": 9, "diez": 10, "once": 11, "doce": 12, "trece": 13,
    "catorce": 14, "quince": 15, "dieciseis": 16, "diecisiete": 17, "dieciocho": 18,
    "diecinueve": 19, "veinte": 20, "veintiun": 21, "veintiuno": 21, "veintiuna": 21,
    "veintidos": 22, "veintitres": 23, "veinticuatro": 24, "veinticinco": 25,
    "veintiseis": 26, "veintisiete": 27, "veintiocho": 28, "veintinueve": 29, "treinta": 30,
    "cuarenta": 40, "cincuenta": 50, "sesenta": 60, "setenta": 70, "ochenta": 80,
    "noventa": 90, "cien": 100, "ciento": 100,
}


def cardinal(texto):
    """'treinta y ocho' -> 38, 'dos mil veintiseis' -> 2026. None si no parsea."""
    total = parcial = 0
    toks = [t for t in norm(texto).split() if t != "y"]
    if not toks:
        return None
    for t in toks:
        if t == "mil":
            total += (parcial or 1) * 1000
            parcial = 0
        elif t in _CARDINALES:
            parcial += _CARDINALES[t]
        else:
            return None
    return total + parcial


# Raices de ordinales. Se comparan sin acentos y sin la vocal final (primer/primero/primera).
_ORDINALES = [
    ("undecim", 11), ("duodecim", 12), ("vigesim", 20), ("trigesim", 30),
    ("cuadragesim", 40), ("quincuagesim", 50), ("sexagesim", 60), ("decim", 10),
    ("primer", 1), ("segund", 2), ("tercer", 3), ("cuart", 4), ("quint", 5), ("sext", 6),
    ("septim", 7), ("setim", 7), ("octav", 8), ("noven", 9),
]


def ordinal(texto):
    """'quincuagesimo cuarto' -> 54, 'decimotercera' -> 13, 'quinta' -> 5. None si no parsea."""
    total, hallado = 0, False
    for tok in norm(texto).split():
        resto = tok
        while resto:
            for raiz, v in _ORDINALES:
                if resto.startswith(raiz):
                    total += v
                    hallado = True
                    resto = resto[len(raiz):].lstrip("aoe")   # decimo|tercera, primer|a
                    break
            else:
                if resto not in ("", "o", "a", "er"):
                    return None
                resto = ""
    return total if hallado else None


MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")


def _mes(t):
    t = norm(t)
    t = "septiembre" if t == "setiembre" else t
    return MESES.index(t) + 1 if t in MESES else None


# ─────────────────────────────────────────────────────────────────────────────────────────
# Patrones (todos verificados contra el archivo; ver ESTRUCTURA_DIARIO.md)
# ─────────────────────────────────────────────────────────────────────────────────────────

# Portada
RE_PORT_SESION = re.compile(r"^Diario\s+de\s+la\s+(?P<num>[IVXLC]+)\s+Sesi[oó]n\s+(?P<clase>\w+)", re.I)
RE_PORT_REUNION = re.compile(r"^(?P<num>[IVXLC]+)\s+Reuni[oó]n\b", re.I)
RE_PORT_PERIODO = re.compile(r"^(?P<num>[IVXLC]+)\s+Per[ií]odo\s+Legislativo", re.I)
RE_PORT_FECHA = re.compile(r"^(?P<d>\d{1,2})\s*(?:de)?\s+(?P<m>[a-záéíóú]+)\s+de\s+(?P<a>\d{4})\s*$", re.I)
RE_PORT_CARGO = re.compile(r"^(?P<cargo>Presidencia|Vicepresidente\s+\w+)\s*:\s*(?P<nombre>[^.]+)", re.I)
RE_COMISION_PERMANENTE = re.compile(r"Comisi[oó]n\s+Legislativa\s+Permanente", re.I)
# Entrada de un sumario de portada: "8.- Integración Comisión Legislativa Permanente. ……Pág. 38"
# (07-12-2016). Nombra a la Comision sin que la sesion sea de la Comision.
RE_ENTRADA_SUMARIO = re.compile(r"P[áa]g\s*\.|\.{4,}|…{2,}", re.I)
RE_PRESENTES = re.compile(r"^\s*Diputad[oa]s\s+Presentes\s*:?\s*$", re.I)
RE_AUSENTES = re.compile(r"^\s*Diputad[oa]s\s+Ausentes\s*:?\s*$", re.I)
# "ALVEZ, Blanca Ester" — apellido en mayuscula sostenida, nombres capitalizados
# Clases Latin-1 completas: GÖRING lleva Ö, que no esta entre las vocales acentuadas del español.
RE_PERSONA = re.compile(
    r"(?P<apellido>[A-ZÀ-ÖØ-Þ][A-ZÀ-ÖØ-Þ'\s]{1,40}?)\s*,\s*"
    r"(?P<nombres>[A-ZÀ-ÖØ-Þ][a-zß-öø-ÿ]+(?:\s+(?:del?\s+)?[A-ZÀ-ÖØ-Þ][a-zß-öø-ÿ]+){0,3})")
# Formato viejo, un nombre por parrafo (07-12-2016), con el apellido mal escrito: "petersen, Jorge
# Rubén", "CHAS ROuBINEAU, Roberto Agustín". RE_PERSONA no lo reconoce y la lista se cortaba ahi:
# se leian 26 de 40 presentes. Solo se usa dentro de una lista de un nombre por parrafo.
RE_PERSONA_SOLA = re.compile(
    r"^\s*(?P<apellido>[^\W\d_]+(?:[\s'][^\W\d_]+){0,3})\s*,\s*"
    r"(?P<nombres>[A-ZÀ-ÖØ-Þ][a-zß-öø-ÿ]+(?:\s+(?:del?\s+)?[A-ZÀ-ÖØ-Þ][a-zß-öø-ÿ]+){0,3})\s*[.;]?\s*$")

# Acotacion de apertura: "- En Posadas, a los cuatro días del mes de junio del año dos mil
# veintiséis, siendo la hora 18, dice el:"
RE_ACOT_APERTURA = re.compile(r"^\s*-?\s*En\s+Posadas", re.I)
RE_FECHA_PALABRAS = re.compile(
    r"a\s+(?:los|el|un)?\s*(?P<d>[a-záéíóúñ ]{3,22}?)\s*d[ií]as?\s+del\s+mes\s+de\s+(?P<m>[a-záéíóúñ]+)"
    r"\s+del\s+a[ñn]o\s+(?P<a>[a-záéíóúñ ]{5,40}?)\s*(?:,|\.|$)", re.I)
RE_HORA_APERTURA = re.compile(r"siendo\s+la(?:s)?\s+hora\s+(?P<h>\d{1,2})(?:[.:,y\s]+(?P<m>\d{1,2}))?", re.I)

# Declaracion de apertura del presidente
RE_QUORUM = re.compile(r"presencia\s+de\s+(?P<n>[a-záéíóúñ ]+?)\s+(?:se[ñn]or[ea]s\s+)?diputad", re.I)
RE_DECLARA = re.compile(
    r"se\s+declara\s+abierta\s+la\s+(?P<ord>[a-záéíóúñ]+(?:\s+[a-záéíóúñ]+)?)\s+sesi[óo]n\s+(?P<clase>\w+)"
    r"\s+del\s+(?P<periodo>[a-záéíóúñ ]+?)\s+Per[íi]odo\s+Legislativo", re.I)

# Puntos del orden del dia (nivel 1) y subpuntos (nivel 2)
# Separadores reales: "21 -LEY", "21 – LEY", "26.- DECLARACIÓN" (2023), "70 -.DECLARACIÓN"
RE_PUNTO = re.compile(r"^\s*(?P<n>\d{1,3})\s*\.?\s*[-–—]+\s*\.?\s*(?P<titulo>\S.*)$")
RE_PUNTO_SIN_GUION = re.compile(r"^\s*(?P<n>\d{1,3})\s+(?P<titulo>[A-ZÁÉÍÓÚÑ].*)$")
RE_SUBPUNTO_SIN_GUION = re.compile(r"^\s*(?P<n>[IVXLC]{1,9})\s+(?P<titulo>[A-ZÁÉÍÓÚÑ].*)$")
RE_CARGO_SUELTO = re.compile(r"^(?P<cargo>Presidente|Vicepresidente|Secretario|Secretaria)\b\s*(?P<resto>.*)$", re.I)
# Hasta 9 letras: LXXXVIII (88) y CXXXVIII (138) tienen 8
RE_SUBPUNTO = re.compile(r"^\s*(?P<n>[IVXLC]{1,9})\s*\.?\s*[-–—]+\s*(?P<titulo>\S.*)$")

# Intervenciones. Dos convenciones que NO se mezclan dentro de un diario: ".-" (la habitual)
# y "." solo (visto en VT 08-06-2023). Se elige por documento.
def _re_orador(con_guion):
    cierre = r"\s*\.\s*-\s*" if con_guion else r"\s*\.\s+"
    return re.compile(r"^\s*(?P<tr>Sr|Sra)\.\s*(?P<quien>[^().\-]{2,60}?)"
                      r"(?:\s*\((?P<aclara>[^)]{2,60})\))?" + cierre + r"(?P<resto>.*)$", re.S)


RE_ORADOR = _re_orador(True)
RE_ORADOR_SIN_GUION = _re_orador(False)
RE_PALABRA = re.compile(r"[Tt]iene\s+la\s+palabra\s+(?P<art>el|la)\s+diputad[oa]\s+(?P<ap>[A-ZÁÉÍÓÚÑ][^.,;]{1,40}?)\s*[.,;]")

# Acotaciones taquigraficas: parrafo que empieza con guion ("- Se vota y resulta afirmativa.")
RE_ACOTACION = re.compile(r"^\s*-\s*[A-ZÁÉÍÓÚ¡¿(]")
RE_LEVANTA = re.compile(r"(?:se\s+levanta|levantada)\s+la\s+sesi[oó]n", re.I)
RE_ERA_LA_HORA = re.compile(r"^\s*-?\s*Era\s+la\s+hora\s+(?P<h>\d{1,2})(?:\s*(?:y|:|\.)\s*(?P<m>\d{1,2}))?", re.I)

# Remision al apendice. Variantes reales: "*Ver Declaración C.R./D. 257-2026/27, en Apéndice"
# "*Ver en Apéndice C.R./D. S/T. 121-2024/25" "*Ver LEY VII - N.° 104, en Apéndice."
# "VER RESOLUCÍON C.R./R. 08-2026/27, en apéndice"
RE_VER = re.compile(r"\bver\b.{0,60}?ap[ée]ndice|\bver\b\s+(?:ley|declaraci|resoluci|resoluc|c\.\s*r\.)", re.I)
# "C.R./C.L.P.R. 01-2024/25": resolucion de la Comision Legislativa Permanente (29-01-2025)
RE_CLAVE_CR = re.compile(
    r"c\.?\s*r\.?\s*/\s*(?P<tipo>C\.?\s*L\.?\s*P\.?\s*R|[DRC])\s*[.\-]?\s*(?P<st>S\s*/\s*T\.?)?\s*(?P<num>\d{1,4})\s*[-–/]\s*(?P<per>\d{4}\s*/\s*(?:\d{2})?\d{2})", re.I)
# "LEY VII - N.° 104" / "Ley NºVIII-121" / "Ley N° XXIV N° 87" / "LEY VI - N.°358"
RE_CLAVE_LEY = re.compile(
    r"\bley\s+(?:N\s*[.°º]*\s*)?(?P<rama>[IVXLC]{1,6})\s*[-–]?\s*(?:N\s*[.°º]*\s*°?\s*)?(?P<num>\d{1,4})", re.I)
RE_TIPO_VER = re.compile(r"\bver\b\s+(?:en\s+ap[ée]ndice\s+)?(?P<tipo>ley|declaraci|resoluci|resoluc|comunicaci)", re.I)

# Zonas posteriores al cierre
RE_BOLETIN = re.compile(r"^\s*BOLET[IÍ]N\s+DE\s+ASUNTOS\s+ENTRADOS", re.I)
RE_SANCIONES = re.compile(r"^\s*(?:SANCIONES\b|AP[EÉ]NDICE\s*$)", re.I)
RE_SECCION_SANCION = re.compile(r"^\s*(LEYES|RESOLUCIONES|DECLARACIONES|COMUNICACIONES)\s*$", re.I)
RE_DADA_EN_LA_SALA = re.compile(r"^\s*Dada\s+en\s+la\s+Sala\s+de\s+Sesiones", re.I)

# Entrada del Boletin: "EXPTE. D-62383/23. PROYECTOS DE DECLARACIÓN de la diputada Centeno, …
# -A la Comisión de Educación…". Desde jun-2026 va en Título 3 y entra al indice (toc 3).
RE_EXPTE_BAE = re.compile(r"^\s*EXPTES?\s*\.?\s*(?:N\s*[°º.]*\s*)?(?P<letra>[A-Z])\s*[-–]\s*(?P<num>\d{3,6})"
                          r"\s*/\s*(?P<anio>\d{2})", re.I)
# Numero de expediente en cualquier parte del texto: "D-70923/26", "Expediente D-70923/26",
# "PE-11282/26" (mensajes del Poder Ejecutivo), "CO-6470/25" (comunicaciones oficiales)
RE_EXPEDIENTE = re.compile(r"\b(?P<letra>PE|PP|CO|[DEP])\s*[-–]\s*(?P<num>\d{3,6})\s*/\s*(?P<anio>\d{2})\b")


def expte(letra, num, anio):
    """Forma canonica de un numero de expediente: 'D-70923/26'."""
    return f"{letra.upper()}-{int(num)}/{anio}"

# Secciones del Boletin de Asuntos Entrados
SECCIONES_BAE = (
    "COMUNICACIONES OFICIALES A SUS ANTECEDENTES", "COMUNICACIONES OFICIALES A COMISION",
    "DESPACHO DE COMISION", "PETICIONES Y ASUNTOS PARTICULARES", "PROYECTOS INGRESADOS",
    "PROYECTOS DE LEY", "PROYECTOS DE RESOLUCION", "PROYECTOS DE DECLARACION",
    "PROYECTOS DE COMUNICACION", "INCORPORADOS",
)

TOTAL_BANCAS = 40


def es_mayuscula(t, umbral=0.8):
    letras = [c for c in t if c.isalpha()]
    return bool(letras) and sum(c.isupper() for c in letras) / len(letras) >= umbral


# ─────────────────────────────────────────────────────────────────────────────────────────
# Modelo
# ─────────────────────────────────────────────────────────────────────────────────────────

@dataclass
class Persona:
    apellido: str
    nombres: str
    presente: bool
    i: int | None = None                # parrafo de la lista donde figura
    formato_ok: bool = True             # False: apellido mal escrito ("petersen, Jorge Rubén")


@dataclass
class Portada:
    sesion_num: int | None = None       # "Diario de la V Sesión Ordinaria" -> 5
    sesion_clase: str = ""              # Ordinaria / Especial / Extraordinaria / Informativa
    reunion_num: int | None = None      # "VII Reunión" -> 7
    periodo_num: int | None = None      # "LIV Período Legislativo" -> 54
    fecha: str = ""                     # ISO, desde "04 de junio de 2026"
    autoridades: dict = field(default_factory=dict)   # {"Presidencia": "Sebastián Horacio Macías"}
    diputados: list[Persona] = field(default_factory=list)
    comision_permanente: bool = False   # sesion de receso: solo lista a los miembros de la Comision


@dataclass
class Apertura:
    i: int | None = None                # parrafo de la acotacion "- En Posadas, a los..."
    fecha: str = ""
    hora: str = ""
    quorum: int | None = None           # "Con la presencia de cuarenta diputados" -> 40
    sesion_num: int | None = None       # "se declara abierta la quinta sesión ordinaria" -> 5
    sesion_clase: str = ""
    periodo_num: int | None = None      # "del quincuagésimo cuarto Período Legislativo" -> 54


@dataclass
class Punto:
    i: int
    nivel: int                          # 1 = punto "N -", 2 = subpunto "ROMANO -"
    numero: int
    rotulo: str                         # "21" / "IV" tal como esta escrito
    titulo: str
    con_estilo: bool                    # tiene el estilo Heading/Título correcto
    subpuntos: list["Punto"] = field(default_factory=list)
    separador_ok: bool = True           # False: "15 LEY -..." sin guion despues del numero


@dataclass
class EntradaIndice:                    # linea del INDICE: "21 – LEY PROGRAMA METALMISIÓN<tab>52"
    i: int
    nivel: int
    rotulo: str                         # "21" / "IV"
    titulo: str
    pagina: str


@dataclass
class Intervencion:
    i: int
    tratamiento: str                    # Sr / Sra
    orador: str                         # apellido, o el aclarado entre parentesis
    cargo: str | None                   # Presidente / Secretario / None
    sin_parentesis: bool = False        # "Sr. Presidente Macias.-" en vez de "(Macías)"


@dataclass
class Referencia:                       # "*Ver ... en Apéndice"
    i: int
    clave: tuple | None                 # ("D", "", 257, "2026/27") / ("LEY", "VIII", 121)
    tipo_dicho: str                     # lo que dice el texto: ley / declaraci / resoluci
    texto: str


@dataclass
class Sancion:                          # entrada del Apendice
    i: int
    clave: tuple
    seccion: str                        # LEYES / RESOLUCIONES / DECLARACIONES
    fecha_dada: str = ""                # "Dada en la Sala de Sesiones ... a los X días ..."
    # Formato con el numero repetido despues de "DECLARA" (2024-2025): el segundo, si difiere.
    # 17-10-2024: la D. 1053 dice "C.R./D. 1054" adentro, y sin esto el Apendice se corria.
    clave_interna: tuple | None = None
    con_texto: bool = False             # ya aparecio "PRIMERO:" / "ARTÍCULO 1"
    cerrada: bool = False               # ya aparecio "Dada en la Sala"


@dataclass
class ExpedienteBAE:                    # "EXPTE. D-62383/23. PROYECTO DE …" en el Boletin
    i: int
    expediente: str                     # "D-62383/23"
    nivel: int | None                   # nivel de esquema; 3 = lo correcto desde jun-2026
    estilo: str
    texto: str

    @property
    def a_mano(self):
        """Nivel 3 aplicado a mano sobre otro estilo: entra al indice, pero sin el formato."""
        return self.nivel == 3 and not re.match(r"^\s*(?:Heading|T[íi]tulo)\s+3\s*$", self.estilo, re.I)


@dataclass
class Diario:
    parrafos: list[Parrafo]
    portada: Portada
    apertura: Apertura
    # Limites de zona (indices de parrafo; None si la zona no se encontro)
    fin_debate: int | None              # "- Era la hora ..." (o "se levanta la sesión" si falta)
    cierre_con_hora: bool               # False = falta la acotacion "- Era la hora"
    inicio_boletin: int | None
    inicio_sanciones: int | None
    indice: list["EntradaIndice"]       # vacio si el diario no tiene INDICE automatico
    puntos: list[Punto]
    intervenciones: list[Intervencion]
    referencias: list[Referencia]
    sanciones: list[Sancion]
    horas_cierre: list[int]             # todos los "Era la hora" del debate
    expedientes_bae: list[ExpedienteBAE] = field(default_factory=list)

    def fecha_sesion(self):
        """La fecha mas confiable: la moda de 'Dada en la Sala', despues la apertura, la portada."""
        dadas = Counter(s.fecha_dada for s in self.sanciones if s.fecha_dada)
        return (dadas.most_common(1)[0][0] if dadas else "") or self.apertura.fecha or self.portada.fecha


# ─────────────────────────────────────────────────────────────────────────────────────────
# Parser
# ─────────────────────────────────────────────────────────────────────────────────────────

def _fecha_palabras(texto):
    m = RE_FECHA_PALABRAS.search(texto)
    if not m:
        return ""
    d, mes, a = cardinal(m.group("d")), _mes(m.group("m")), cardinal(m.group("a"))
    return f"{a:04d}-{mes:02d}-{d:02d}" if d and mes and a and 1 <= d <= 31 else ""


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


def _es_lista_personas(t):
    """El parrafo es (casi) todo 'APELLIDO, Nombres; ...'. Corta la lista de asistencia: sin
    esto se leian personas en el debate ('ELA, Esclerosis Lateral Amiotrófica')."""
    cubierto = sum(len(m.group(0)) for m in RE_PERSONA.finditer(t))
    return cubierto >= 0.6 * len(t.strip(" .;"))


def _portada(ps, fin):
    p = Portada()
    estado = None
    ultimo_solo = False                 # el parrafo anterior de la lista era un nombre solo
    # fin es un indice de parrafo (Parrafo.i), no una posicion en ps: ps viene sin el INDICE
    # automatico, y cortar por posicion leia cientos de parrafos del debate.
    for par in [x for x in ps if x.i < fin]:
        t = par.texto
        if estado is None and RE_COMISION_PERMANENTE.search(t) and not RE_ENTRADA_SUMARIO.search(t):
            p.comision_permanente = True
        if m := RE_PORT_SESION.match(t):
            p.sesion_num, p.sesion_clase = romano(m.group("num")), m.group("clase").capitalize()
        elif m := RE_PORT_REUNION.match(t):
            p.reunion_num = romano(m.group("num"))
        elif m := RE_PORT_PERIODO.match(t):
            p.periodo_num = romano(m.group("num"))
        elif (m := RE_PORT_FECHA.match(t)) and _mes(m.group("m")):
            p.fecha = f"{int(m.group('a')):04d}-{_mes(m.group('m')):02d}-{int(m.group('d')):02d}"
        elif (m := RE_PORT_CARGO.match(t)) and not estado:
            p.autoridades[m.group("cargo").strip()] = m.group("nombre").strip()
        elif RE_PRESENTES.match(t):
            estado, ultimo_solo = True, False
        elif RE_AUSENTES.match(t):
            estado, ultimo_solo = False, False
        elif estado is not None:
            # Lista de un nombre por parrafo: un apellido mal escrito no la corta (se avisa)
            if (ultimo_solo and (ms := RE_PERSONA_SOLA.match(t))
                    and not RE_PERSONA.fullmatch(t.strip(" .;"))):
                p.diputados.append(Persona(" ".join(ms.group("apellido").upper().split()),
                                           ms.group("nombres").strip(" ."), estado, par.i,
                                           formato_ok=False))
                continue
            if not _es_lista_personas(t):
                estado = None               # termino la lista
                continue
            ultimo_solo = RE_PERSONA.fullmatch(t.strip(" .;")) is not None
            for m in RE_PERSONA.finditer(t):
                p.diputados.append(Persona(" ".join(m.group("apellido").split()),
                                           m.group("nombres").strip(" ."), estado, par.i))
    return p


def _apertura(ps):
    a = Apertura()
    # Hasta 2500: el INDICE automatico (diarios desde agosto 2026) la empuja muy abajo
    for par in ps[:2500]:
        if RE_ACOT_APERTURA.match(par.texto) and RE_FECHA_PALABRAS.search(par.texto):
            a.i = par.i
            a.fecha = _fecha_palabras(par.texto)
            if m := RE_HORA_APERTURA.search(par.texto):
                a.hora = f"{int(m.group('h')):02d}:{int(m.group('m') or 0):02d}"
            break
    for par in [p for p in ps if p.i > (a.i or 0)][:12]:
        if a.quorum is None and (m := RE_QUORUM.search(par.texto)):
            a.quorum = cardinal(m.group("n"))
        if m := RE_DECLARA.search(par.texto):
            a.sesion_num = ordinal(m.group("ord"))
            a.sesion_clase = m.group("clase").capitalize()
            a.periodo_num = ordinal(m.group("periodo"))
            break
    return a


def _indice(ps):
    """Entradas del INDICE automatico de Word (estilos toc 1/2/3), con la pagina separada."""
    entradas = []
    for p in ps:
        if p.es_indice and p.nivel_indice:
            titulo, _, pagina = p.texto.rpartition("\t")
            if not titulo:
                titulo, pagina = pagina, ""
            m = RE_PUNTO.match(titulo) if p.nivel_indice == 1 else RE_SUBPUNTO.match(titulo)
            entradas.append(EntradaIndice(p.i, p.nivel_indice, m.group("n") if m else "",
                                          (m.group("titulo") if m else titulo).strip(), pagina.strip()))
    return entradas


def parsear(ps: list[Parrafo]) -> Diario:
    indice = _indice(ps)
    # El indice repite los titulos de los puntos, de "SANCIONES" y del Boletin: si no se
    # excluye, las zonas se detectan dentro del indice. Desde aca se trabaja sin el.
    todos, ps = ps, [p for p in ps if not p.es_indice]

    apertura = _apertura(ps)
    ini = apertura.i if apertura.i is not None else 0
    portada = _portada(ps, ini if apertura.i is not None else 60)
    desde = lambda a, b=None: [p for p in ps if p.i >= a and (b is None or p.i < b)]

    # Hasta 160: desde ago-2026 el titulo trae la sesion ("BOLETÍN DE ASUNTOS ENTRADOS N° 10
    # X SESIÓN ORDINARIA - LIV PERÍODO LEGISLATIVO - XII REUNIÓN"), unos 95 caracteres.
    # El Boletin va despues del cierre: un encabezado "BOLETÍN DE ASUNTOS ENTRADOS…" seguido de un
    # "- Era la hora" es un punto del debate ("BOLETÍN DE ASUNTOS ENTRADOS Y CUMPLIMIENTO DEL
    # OBJETIVO DE LA SESIÓN", Comision Legislativa Permanente, 14-11-2024). Si todos lo son, el primero.
    candidatos = [p.i for p in desde(ini) if RE_BOLETIN.match(p.texto) and len(p.texto) < 160]
    inicio_boletin = next(
        (c for k, c in enumerate(candidatos)
         if not any(RE_ERA_LA_HORA.match(p.texto)
                    for p in desde(c, candidatos[k + 1] if k + 1 < len(candidatos) else None))),
        candidatos[0] if candidatos else None)
    inicio_sanciones = next((p.i for p in desde(inicio_boletin or ini)
                             if RE_SANCIONES.match(p.texto) and len(p.texto) < 90), None)
    tope = inicio_boletin or inicio_sanciones or len(todos)

    # El debate termina en el ULTIMO "Era la hora" antes del Boletin: puede haber otro antes
    # (cuarto intermedio) y no es el cierre. Si falta la acotacion, se toma la formula del
    # presidente ("se levanta la sesión") y el control lo reporta.
    horas = [p.i for p in desde(ini, tope) if RE_ERA_LA_HORA.match(p.texto)]
    levanta = [p.i for p in desde(ini, tope) if RE_LEVANTA.search(p.texto)]
    fin_debate = horas[-1] if horas else (levanta[-1] if levanta else None)

    # Convencion de orador del documento
    con = sum(1 for p in desde(ini, tope) if RE_ORADOR.match(p.texto))
    sin = sum(1 for p in desde(ini, tope) if RE_ORADOR_SIN_GUION.match(p.texto))
    re_orador = RE_ORADOR if con >= sin else RE_ORADOR_SIN_GUION

    puntos, intervenciones, actual = [], [], None
    for p in desde(ini, tope):
        t = p.texto
        if re_orador.match(t):
            m = re_orador.match(t)
            quien, aclara = m.group("quien").strip(), m.group("aclara")
            cargo = quien if aclara else None
            sin_parentesis = False
            # "Sr. Presidente Macias.-": el cargo sin el apellido entre parentesis
            if not aclara and (mc := RE_CARGO_SUELTO.match(quien)):
                cargo, aclara, sin_parentesis = mc.group("cargo"), mc.group("resto") or "?", True
            intervenciones.append(Intervencion(p.i, m.group("tr"), (aclara or quien).strip(),
                                               cargo, sin_parentesis))
            continue
        m1, m2 = RE_PUNTO.match(t), RE_SUBPUNTO.match(t)
        ultimo = puntos[-1].numero if puntos else 0
        # Titulo 1 con numero pero sin guion: "15 LEY - UNIDAD DE PATOLOGÍAS..." (14-09-2023)
        if not m1 and p.nivel == 1 and (ms := RE_PUNTO_SIN_GUION.match(t)):
            actual = Punto(p.i, 1, int(ms.group("n")), ms.group("n"), ms.group("titulo").strip(),
                           True, separador_ok=False)
            puntos.append(actual)
        # Un punto es "N -TITULO" en mayusculas y corto. El estilo NO alcanza: medido, hay
        # diarios con 60-120 encabezados escritos a mano sin estilo, y uno sin ninguno. Sin
        # estilo se exige ademas que continue la numeracion (admite un salto): asi una lista
        # "2.- MODELO NOTA" dentro de unos fundamentos no se toma por el punto 2.
        elif m1 and (p.nivel == 1 or (es_mayuscula(m1.group("titulo")) and len(t) < 250
                                      and int(m1.group("n")) in (ultimo + 1, ultimo + 2))):
            # con_estilo = entra al indice: cuenta el nivel de esquema, venga del estilo o a mano
            actual = Punto(p.i, 1, int(m1.group("n")), m1.group("n"), m1.group("titulo").strip(),
                           p.esquema == 1)
            puntos.append(actual)
        # Subpuntos: los items del Plan de Labor son largos (nombran autores) y en algunos
        # diarios van en Título 3, asi que no se los limita por largo si empiezan con "Dictamen".
        elif m2 and actual and romano(m2.group("n")) and (
                p.nivel in (2, 3) or len(t) < 400 or m2.group("titulo").lower().startswith("dictamen")):
            actual.subpuntos.append(Punto(p.i, 2, romano(m2.group("n")), m2.group("n"),
                                          m2.group("titulo").strip(), p.esquema in (2, 3)))
        # Titulo 2 con romano pero sin guion: "VI Dictamen de la Comisión..." (VT 18-06-2026)
        elif actual and p.nivel == 2 and (ms := RE_SUBPUNTO_SIN_GUION.match(t)) and romano(ms.group("n")):
            actual.subpuntos.append(Punto(p.i, 2, romano(ms.group("n")), ms.group("n"),
                                          ms.group("titulo").strip(), True, separador_ok=False))

    referencias = []
    for p in desde(ini, inicio_sanciones):
        if RE_VER.search(p.texto) and len(p.texto) < 250:
            mt = RE_TIPO_VER.search(p.texto)
            referencias.append(Referencia(p.i, _clave(p.texto),
                                          norm(mt.group("tipo")) if mt else "", p.texto))

    sanciones, seccion = [], ""
    if inicio_sanciones is not None:
        for p in desde(inicio_sanciones):
            if m := RE_SECCION_SANCION.match(p.texto):
                seccion = m.group(1).upper()
            elif len(p.texto) < 45 and (k := _clave(p.texto)) and (
                    p.texto.lstrip().upper().startswith(("C.R", "C. R", "LEY"))):
                # Hay diarios que escriben el numero dos veces por sancion (al principio y
                # despues de "RESUELVE", o al principio y al final): dos seguidos son la misma.
                if sanciones and sanciones[-1].clave == k:
                    continue
                # El segundo numero de la MISMA sancion (a pocos parrafos, antes de su texto y
                # de "Dada en la Sala") y distinto del primero: es un error, no otra sancion.
                ult = sanciones[-1] if sanciones else None
                if ult and not ult.con_texto and not ult.cerrada and p.i - ult.i <= 5:
                    ult.clave_interna = k
                    continue
                sanciones.append(Sancion(p.i, k, seccion))
            elif RE_DADA_EN_LA_SALA.match(p.texto) and sanciones and not sanciones[-1].cerrada:
                sanciones[-1].fecha_dada = _fecha_palabras(p.texto)
                sanciones[-1].cerrada = True
            elif sanciones and RE_INICIO_TEXTO.match(p.texto):
                sanciones[-1].con_texto = True

    expedientes_bae = []
    if inicio_boletin is not None:
        for p in desde(inicio_boletin, inicio_sanciones):
            if m := RE_EXPTE_BAE.match(p.texto):
                expedientes_bae.append(ExpedienteBAE(p.i, expte(m["letra"], m["num"], m["anio"]),
                                                     p.esquema, p.estilo, p.texto))

    return Diario(todos, portada, apertura, fin_debate, bool(horas), inicio_boletin,
                  inicio_sanciones, indice, puntos, intervenciones, referencias, sanciones, horas,
                  expedientes_bae)


# ─────────────────────────────────────────────────────────────────────────────────────────
# Padron de diputados en funciones (padron_diputados.json)
# ─────────────────────────────────────────────────────────────────────────────────────────

RUTA_PADRON = Path(__file__).with_name("padron_diputados.json")
UMBRAL_ERRATA = 0.85        # similitud minima para leer "ZALEZAK" como ZALESAK


@dataclass
class Mandato:
    apellido: str
    nombres: str
    desde: str                          # ISO, inclusive
    hasta: str | None                   # ISO, inclusive; None = sigue en funciones

    @property
    def nombre(self):
        return f"{self.apellido}, {self.nombres}"

    def vigente(self, fecha):
        return self.desde <= fecha and (self.hasta is None or fecha <= self.hasta)


def cargar_padron(ruta=None) -> list[Mandato]:
    """Mandatos del padron. [] si el archivo no existe: los controles ASISTENCIA_* no corren."""
    ruta = Path(ruta or RUTA_PADRON)
    if not ruta.exists():
        return []
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    return [Mandato(x["apellido"], x["nombres"], x["desde"], x.get("hasta")) for x in datos["diputados"]]


def en_funciones(padron, fecha) -> list[Mandato]:
    return [m for m in padron if m.vigente(fecha)]


def _identificar(persona, candidatos):
    """
    (mandato, como) para "APELLIDO, Nombres" de la portada. como: "exacto", "nombre" (mismo
    apellido, nombres escritos distinto: "RÍOS, Walter"), "errata" ("ZALEZAK") o None.

    Hay homonimos en funciones al mismo tiempo (tres Nuñez): el apellido solo no alcanza, tiene
    que coincidir al menos un nombre.
    """
    ap, nom = norm(persona.apellido), set(norm(persona.nombres).split())
    mismos = [m for m in candidatos if norm(m.apellido) == ap]
    for m in mismos:
        if norm(m.nombres) == norm(persona.nombres):
            return m, "exacto"
    con_nombre = [m for m in mismos if nom & set(norm(m.nombres).split())]
    if len(con_nombre) == 1:
        return con_nombre[0], "nombre"
    completo = norm(f"{persona.apellido}, {persona.nombres}")
    mejor = max(candidatos, default=None,
                key=lambda m: difflib.SequenceMatcher(None, completo, norm(m.nombre)).ratio())
    if mejor and difflib.SequenceMatcher(None, completo, norm(mejor.nombre)).ratio() >= UMBRAL_ERRATA:
        return mejor, "errata"
    return None, None


@dataclass
class FilaAsistencia:                   # una banca del checklist
    mandato: Mandato
    presentes: list[Persona] = field(default_factory=list)
    ausentes: list[Persona] = field(default_factory=list)

    @property
    def estado(self):
        p, a = len(self.presentes), len(self.ausentes)
        if p and a:
            return "PRESENTE Y AUSENTE"
        if p > 1 or a > 1:
            return "REPETIDO"
        return "PRESENTE" if p else "AUSENTE" if a else "FALTA"


@dataclass
class Asistencia:
    fecha: str
    filas: list[FilaAsistencia]         # una por diputado en funciones, en orden del padron
    ajenos: list[Persona]               # listados que no estan en funciones esa fecha
    erratas: list[tuple]                # (Persona, Mandato, como) con como = "nombre" / "errata"
    permanente: bool = False            # Comision Legislativa Permanente: no se exigen los 40


def asistencia(d: Diario, padron: list[Mandato]) -> Asistencia | None:
    """Checklist de las bancas: cada diputado en funciones, una sola vez, presente o ausente."""
    fecha = d.fecha_sesion()
    vigentes = en_funciones(padron, fecha) if fecha else []
    if not vigentes:
        return None
    filas = {id(m): FilaAsistencia(m) for m in vigentes}
    ajenos, erratas = [], []
    for x in d.portada.diputados:
        m, como = _identificar(x, vigentes)
        if m is None:
            ajenos.append(x)
            continue
        if como != "exacto":
            erratas.append((x, m, como))
        (filas[id(m)].presentes if x.presente else filas[id(m)].ausentes).append(x)
    filas = list(filas.values())
    # En receso sesiona la Comision Legislativa Permanente (7-10 miembros, 29-01-2025 y
    # 07-01-2026): no se puede exigir que figuren los 40, si todo lo demas.
    if d.portada.comision_permanente:
        filas = [f for f in filas if f.presentes or f.ausentes]
    return Asistencia(fecha, filas, ajenos, erratas, d.portada.comision_permanente)


# ─────────────────────────────────────────────────────────────────────────────────────────
# Controles de fidelidad
# ─────────────────────────────────────────────────────────────────────────────────────────

@dataclass
class Hallazgo:
    codigo: str         # ver la tabla de controles en ESTRUCTURA_DIARIO.md
    gravedad: str       # ERROR (hay que corregir) / REVISAR (probable error) / AVISO (formato)
    parrafo: int | None
    mensaje: str

    def __str__(self):
        donde = f"p.{self.parrafo}" if self.parrafo is not None else "—"
        return f"[{self.gravedad:7}] {self.codigo:18} {donde:>8}  {self.mensaje}"


def _fmt(clave):
    if not clave:
        return "?"
    if clave[0] == "LEY":
        return f"Ley {clave[1]} - N.° {clave[2]}"
    return f"C.R./{clave[0]}. {clave[1] + ' ' if clave[1] else ''}{clave[2]}-{clave[3]}"


def controlar(d: Diario, padron: list[Mandato] | None = None) -> list[Hallazgo]:
    """padron: None = se lee padron_diputados.json; [] = sin padron (no corren ASISTENCIA_*)."""
    H, P, A = [], d.portada, d.apertura
    if padron is None:
        padron = cargar_padron()
    add = lambda *a: H.append(Hallazgo(*a))

    # ── Estructura: zonas presentes ──────────────────────────────────────────────────────
    if A.i is None:
        add("ZONA_APERTURA", "ERROR", None, "No se encontró la acotación '- En Posadas, a los ... días del mes de ...'")
    if d.fin_debate is None:
        add("ZONA_CIERRE", "ERROR", None, "No se encontró el cierre: ni '- Era la hora ...' ni 'se levanta la sesión'")
    elif not d.cierre_con_hora:
        add("CIERRE_SIN_HORA", "ERROR", d.fin_debate, "Se levanta la sesión pero falta la acotación '- Era la hora HH y MM.'")
    if d.inicio_boletin is None:
        add("ZONA_BOLETIN", "REVISAR", None, "El diario no incluye 'BOLETÍN DE ASUNTOS ENTRADOS'")
    if d.inicio_sanciones is None:
        add("ZONA_SANCIONES", "REVISAR", None, "El diario no incluye el apéndice 'SANCIONES'")
    if len(d.horas_cierre) > 1:
        add("CIERRE_MULTIPLE", "REVISAR", d.horas_cierre[0],
            f"{len(d.horas_cierre)} acotaciones 'Era la hora' en el debate (¿cuarto intermedio?)")
    if A.i is not None and d.fin_debate is not None and d.horas_cierre and A.hora:
        m = RE_ERA_LA_HORA.match(d.parrafos[d.fin_debate].texto)
        cierre = f"{int(m.group('h')):02d}:{int(m.group('m') or 0):02d}"
        if cierre <= A.hora:
            h12 = f"{int(m.group('h')) + 12:02d}:{int(m.group('m') or 0):02d}"
            pista = f" (¿'{int(m.group('h')) + 12} y {m.group('m') or 0}'? la convención es de 24 h)" if h12 > A.hora else ""
            add("HORA_CIERRE", "REVISAR", d.fin_debate, f"La sesión cierra a las {cierre} y abrió a las {A.hora}{pista}")

    # ── Identidad de la sesion: portada vs apertura vs sanciones ─────────────────────────
    fechas_dada = Counter(s.fecha_dada for s in d.sanciones if s.fecha_dada)
    fecha_dada = fechas_dada.most_common(1)[0][0] if fechas_dada else ""
    fuentes = {"portada": P.fecha, "apertura": A.fecha, "sanciones": fecha_dada}
    presentes = {k: v for k, v in fuentes.items() if v}
    if len(set(presentes.values())) > 1:
        add("FECHA", "ERROR", A.i, "Fechas que no coinciden: " +
            ", ".join(f"{k}={v}" for k, v in presentes.items()))
    sesion = fecha_dada or A.fecha or P.fecha
    for s in d.sanciones:
        if s.fecha_dada and sesion and s.fecha_dada != sesion:
            add("FECHA_SANCION", "ERROR", s.i, f"{_fmt(s.clave)} dice 'Dada ... {s.fecha_dada}', la sesión es {sesion}")

    if P.sesion_num and A.sesion_num and P.sesion_num != A.sesion_num:
        add("NUMERO_SESION", "ERROR", A.i, f"Portada: sesión {P.sesion_num}; el presidente declara abierta la sesión {A.sesion_num}")
    if P.sesion_clase and A.sesion_clase and norm(P.sesion_clase) != norm(A.sesion_clase):
        add("CLASE_SESION", "ERROR", A.i, f"Portada: sesión {P.sesion_clase}; apertura: sesión {A.sesion_clase}")
    if P.periodo_num and A.periodo_num and P.periodo_num != A.periodo_num:
        add("PERIODO", "ERROR", A.i, f"Portada: período {P.periodo_num}; apertura: período {A.periodo_num}")

    # ── Asistencia ───────────────────────────────────────────────────────────────────────
    n_pres = sum(1 for x in P.diputados if x.presente)
    n_aus = sum(1 for x in P.diputados if not x.presente)
    for x in P.diputados:
        if not x.formato_ok:
            add("ASISTENCIA_FORMATO", "AVISO", x.i, f"'{d.parrafos[x.i].texto.strip()}' en "
                f"{'Presentes' if x.presente else 'Ausentes'}: el apellido va en mayúsculas "
                f"('{x.apellido}, {x.nombres}')")
    asis = asistencia(d, padron) if P.diputados and padron else None
    if asis:
        # Checklist contra el padron: cada diputado en funciones figura UNA vez, presente o
        # ausente; nadie figura en las dos listas y nadie de afuera se cuela. Cada error se
        # nombra: "faltan 2" no le dice al revisor a quien buscar.
        lista = next((x.i for x in P.diputados), None)
        for f in asis.filas:
            m = f.mandato
            if f.estado == "FALTA":
                add("ASISTENCIA_FALTA", "ERROR", lista, f"{m.nombre}: en funciones el {asis.fecha} y no figura ni en Presentes ni en Ausentes")
            elif f.estado == "PRESENTE Y AUSENTE":
                add("PRESENTE_Y_AUSENTE", "ERROR", f.ausentes[0].i, f"{m.nombre} figura en Presentes y en Ausentes a la vez")
            elif f.estado == "REPETIDO":
                cual = "Presentes" if len(f.presentes) > 1 else "Ausentes"
                veces = max(len(f.presentes), len(f.ausentes))
                add("DIPUTADO_REPETIDO", "ERROR", (f.presentes or f.ausentes)[0].i, f"{m.nombre} figura {veces} veces en {cual}")
        for x in asis.ajenos:
            fuera = [m for m in padron if _identificar(x, [m])[0]]
            pista = (f" (mandato {fuera[0].desde} a {fuera[0].hasta or 'hoy'}: ¿plantilla de otra sesión?)" if fuera
                     else " (¿errata o persona que no es diputado?)")
            add("ASISTENCIA_AJENO", "ERROR", x.i, f"'{x.apellido}, {x.nombres}' figura en {'Presentes' if x.presente else 'Ausentes'} "
                f"y no está en funciones el {asis.fecha}{pista}")
        for x, m, como in asis.erratas:
            if como == "errata":
                add("ASISTENCIA_NOMBRE", "ERROR", x.i, f"'{x.apellido}, {x.nombres}' está mal escrito: el padrón dice '{m.nombre}'")
            else:
                add("ASISTENCIA_NOMBRE", "AVISO", x.i, f"'{x.apellido}, {x.nombres}': el padrón dice '{m.nombre}'")
        if not asis.permanente and len(asis.filas) != TOTAL_BANCAS and not any(h.codigo.startswith("ASISTENCIA") for h in H):
            add("ASISTENCIA_TOTAL", "AVISO", lista, f"El {asis.fecha} hay {len(asis.filas)} diputados en funciones "
                f"según el padrón ({TOTAL_BANCAS - len(asis.filas)} banca(s) vacante(s))")
    elif P.diputados and n_pres + n_aus != TOTAL_BANCAS:
        add("ASISTENCIA_TOTAL", "REVISAR", None, f"Presentes {n_pres} + ausentes {n_aus} = {n_pres + n_aus}, la Cámara tiene {TOTAL_BANCAS} bancas")
    # La lista de presentes es de TODA la sesion; el quorum se cuenta al abrir. Que lleguen
    # diputados despues es normal; que se declaren mas presentes que los listados, no.
    if A.quorum and n_pres and A.quorum > n_pres:
        add("QUORUM", "ERROR", A.i, f"El presidente declara {A.quorum} presentes; la portada lista sólo {n_pres}")
    elif A.quorum and n_pres and A.quorum < n_pres:
        add("QUORUM", "REVISAR", A.i, f"Quórum de apertura {A.quorum}, la portada lista {n_pres} (¿llegaron {n_pres - A.quorum} después?)")
    if not asis:                        # sin padron: solo se ve la repeticion textual exacta
        dup = [k for k, c in Counter(norm(x.apellido + ", " + x.nombres) for x in P.diputados).items() if c > 1]
        for k in dup:
            add("DIPUTADO_REPETIDO", "ERROR", None, f"'{k}' aparece dos veces en la lista de asistencia")

    # ── Quien preside y quien habla ──────────────────────────────────────────────────────
    autoridades = " ".join(norm(v) for v in P.autoridades.values())
    presiden = Counter(x.orador for x in d.intervenciones if x.cargo and norm(x.cargo).startswith("president"))
    for nombre, veces in presiden.items():
        if autoridades and norm(nombre) not in autoridades:
            primera = next(x.i for x in d.intervenciones if x.orador == nombre and x.cargo)
            add("PRESIDENTE", "REVISAR", primera, f"'Sr. Presidente ({nombre})' ×{veces}: no figura entre las autoridades de la portada")

    # Padron por apellido. Es una LISTA: hay homonimos en funciones al mismo tiempo (dos
    # Núñez, dos Bárbaro), y uno puede estar presente y el otro ausente.
    padron = defaultdict(list)
    for x in P.diputados:
        padron[norm(x.apellido)].append(x)

    def buscar(ap):
        a = norm(ap)
        if a in padron:
            return padron[a]
        # Apellido compuesto abreviado: "Sra. Méndez" por MÉNDEZ ASÓN
        v = [p for k, ps in padron.items() if k.startswith(a + " ") or a.startswith(k + " ") for p in ps]
        if v:
            return v
        # Nombre + apellido para distinguir homonimos: "Sr. Adrián Nuñez" por NUÑEZ, Carlos Adrián
        for k, ps in padron.items():
            if a.endswith(" " + k):
                return [p for p in ps if all(w in norm(p.nombres).split() for w in a[:-len(k)].split())] or None
        return None

    vistos = set()
    for x in d.intervenciones:
        if x.cargo or not padron or x.orador in vistos:
            continue
        personas = buscar(x.orador)
        if personas is None:
            vistos.add(x.orador)
            add("ORADOR_DESCONOCIDO", "REVISAR", x.i, f"'{x.tratamiento}. {x.orador}' no está en la lista de asistencia (¿errata o invitado?)")
        elif not any(p.presente for p in personas):
            vistos.add(x.orador)
            add("ORADOR_AUSENTE", "ERROR", x.i, f"'{x.tratamiento}. {x.orador}' habla, pero la portada lo/la lista como ausente")

    # "Tiene la palabra la diputada X" -> la siguiente intervencion debe ser "Sra. X"
    orden = sorted(d.intervenciones, key=lambda x: x.i)
    for x, prox in zip(orden, orden[1:]):
        m = RE_PALABRA.search(d.parrafos[x.i].texto)
        if not m or prox.cargo:             # si vuelve a hablar el presidente no se puede afirmar
            continue
        # Coinciden si comparten alguna palabra del nombre: "Laura Duarte" / "Duarte",
        # "Nuñez Adrián" / "Adrián Nuñez"
        esperado = {w for w in norm(m.group("ap")).split() if len(w) > 2}
        dicho = {w for w in norm(prox.orador).split() if len(w) > 2}
        if esperado and dicho and not esperado & dicho:
            add("PALABRA_OTRO", "REVISAR", prox.i, f"Se da la palabra a '{m.group('ap')}' y habla '{prox.orador}'")
        elif (m.group("art") == "la") != (prox.tratamiento == "Sra"):
            add("PALABRA_GENERO", "REVISAR", prox.i, f"'{m.group('art')} diputad{'a' if m.group('art') == 'la' else 'o'} {m.group('ap')}' pero el turno dice '{prox.tratamiento}.'")

    # ── Numeracion de puntos y subpuntos ─────────────────────────────────────────────────
    nums = [p.numero for p in d.puntos]
    for a, b, p in zip(nums, nums[1:], d.puntos[1:]):
        if b == a:
            add("PUNTO_REPETIDO", "ERROR", p.i, f"El punto {b} está dos veces")
        elif b != a + 1:
            add("PUNTO_SALTO", "ERROR", p.i, f"Del punto {a} se pasa al {b}")
    if nums and nums[0] != 1:
        add("PUNTO_SALTO", "ERROR", d.puntos[0].i, f"El primer punto es el {nums[0]}")
    ultimo_sub = 0
    for p in d.puntos:
        sub = [s.numero for s in p.subpuntos]
        for a, b, s in zip(sub, sub[1:], p.subpuntos[1:]):
            if b != a + 1:
                add("SUBPUNTO_SALTO", "ERROR", s.i, f"Punto {p.numero}: de {romano_a_texto(a)} se pasa a {s.rotulo}")
        if sub and sub[0] != 1:
            # Las incorporaciones al BAE a veces siguen DESPUES de una mocion intercalada:
            # "8 -MOCIÓN DE SOBRE TABLAS" y debajo "XVIII -INCORPORACIÓN...". Es sospechoso
            # (¿quedo mal ubicado?) pero no necesariamente un error de numeracion.
            if sub[0] == ultimo_sub + 1:
                add("SUBPUNTO_CONTINUA", "REVISAR", p.subpuntos[0].i,
                    f"'{p.subpuntos[0].rotulo}' quedó bajo el punto {p.numero} ({p.titulo[:40]}) continuando la numeración del anterior")
            else:
                add("SUBPUNTO_SALTO", "ERROR", p.subpuntos[0].i, f"Punto {p.numero}: el primer subpunto es {p.subpuntos[0].rotulo}")
        if sub:
            ultimo_sub = sub[-1]
    for p in d.puntos:
        if not p.separador_ok:
            add("SEPARADOR", "AVISO", p.i, f"'{p.rotulo} {p.titulo[:50]}': falta el guion después del número")
    for x in d.intervenciones:
        if x.sin_parentesis:
            add("ORADOR_FORMATO", "ERROR", x.i, f"'{x.tratamiento}. {x.cargo} {x.orador}': el apellido va entre paréntesis — '{x.cargo} ({x.orador})'")

    # Estilo: sin "Título 1/2" el punto no entra al indice automatico del Word/PDF
    sin_estilo = [p for p in d.puntos if not p.con_estilo] + \
                 [s for p in d.puntos for s in p.subpuntos if not s.con_estilo]
    for p in sin_estilo:
        add("ESTILO", "AVISO", p.i, f"'{p.rotulo} -{p.titulo[:50]}' sin estilo Título {p.nivel}: no sale en el índice")

    # ── INDICE automatico vs encabezados reales ──────────────────────────────────────────
    # Un indice que no se actualizo despues de corregir el cuerpo es el error clasico.
    if d.indice:
        clave_t = lambda t: re.sub(r"[^a-z0-9]", "", norm(t))[:70]
        en_doc = {p.numero: p for p in d.puntos}
        en_idx = {}
        for e in d.indice:
            if e.nivel == 1 and e.rotulo.isdigit():
                en_idx[int(e.rotulo)] = e
        for n, e in en_idx.items():
            p = en_doc.get(n)
            if p is None:
                add("INDICE_SOBRA", "ERROR", e.i, f"El índice lista '{n} -{e.titulo[:50]}', que no está en el cuerpo")
            elif clave_t(p.titulo) != clave_t(e.titulo):
                add("INDICE_TITULO", "ERROR", e.i, f"Punto {n}: índice '{e.titulo[:45]}' ≠ cuerpo '{p.titulo[:45]}'")
        for n, p in en_doc.items():
            if n not in en_idx:
                add("INDICE_FALTA", "ERROR", p.i, f"'{n} -{p.titulo[:50]}' está en el cuerpo y no en el índice")

    # ── Expedientes del Boletin: Título 3 y en el indice ─────────────────────────────────
    H += _controlar_expedientes_bae(d)

    # ── Remisiones al Apendice ───────────────────────────────────────────────────────────
    en_apendice = {s.clave: s for s in d.sanciones}
    sin_periodo = {(k[0], k[1], k[2]): k[3] for k in en_apendice if k[0] != "LEY"}
    citadas = defaultdict(list)
    periodo_mal = defaultdict(list)
    for r in d.referencias:
        if r.clave is None:
            add("VER_ILEGIBLE", "REVISAR", r.i, f"Remisión sin número reconocible: '{r.texto[:70]}'")
            continue
        tipo_ok = {"LEY": "ley", "D": "declaraci", "R": "resoluc", "C": "comunicaci",
                   "C.L.P.R": "resoluc"}[r.clave[0]]
        if r.tipo_dicho and not r.tipo_dicho.startswith(tipo_ok):
            add("VER_TIPO", "ERROR", r.i, f"Dice '{r.tipo_dicho}…' pero el número es de {_fmt(r.clave)}")
        if re.search(r"\d{4}\s*/\s*\d{4}", r.texto):
            add("VER_FORMATO", "AVISO", r.i, f"Período con año completo: '{r.texto[:60]}' (la forma es 2026/27)")
        clave = r.clave
        if d.sanciones and clave not in en_apendice:
            # Mismo numero con otro periodo: error de tipeo del periodo, no sancion faltante
            otro = sin_periodo.get(clave[:3]) if clave[0] != "LEY" else None
            if otro:
                periodo_mal[(clave[3], otro)].append(r)
                clave = clave[:3] + (otro,)
            else:
                add("VER_SIN_SANCION", "ERROR", r.i, f"Remite a {_fmt(clave)}, que no está en el Apéndice")
        citadas[clave].append(r)
    for (dice, es), refs in periodo_mal.items():
        add("VER_PERIODO", "ERROR", refs[0].i, f"{len(refs)} remisiones dicen período {dice} y el Apéndice es {es} "
            f"(párrafos {', '.join(str(r.i) for r in refs[:6])}{'…' if len(refs) > 6 else ''})")
    for clave, refs in citadas.items():
        if len(refs) > 1:
            add("VER_DUPLICADO", "REVISAR", refs[1].i, f"{_fmt(clave)} citada {len(refs)} veces (párrafos {', '.join(str(r.i) for r in refs)})")
    for s in d.sanciones:
        if d.referencias and s.clave not in citadas:
            add("SANCION_HUERFANA", "REVISAR", s.i, f"{_fmt(s.clave)} está en el Apéndice y nada remite a ella")

    # ── Texto aprobado vs texto sancionado ───────────────────────────────────────────────
    H += _controlar_textos(d)

    for s in d.sanciones:
        if s.clave_interna:
            add("SANCION_NUMERO", "ERROR", s.i, f"La sanción se titula {_fmt(s.clave)} y más abajo se renumera "
                f"{_fmt(s.clave_interna)}: ¿cuál es?")

    # Correlatividad de las series del Apendice
    series = defaultdict(list)
    for s in d.sanciones:
        if s.clave[0] != "LEY":
            series[(s.clave[0], s.clave[1], s.clave[3])].append(s)
    for (tipo, st, per), lista in series.items():
        numeros = sorted(x.clave[2] for x in lista)
        for a, b in zip(numeros, numeros[1:]):
            if b == a:
                add("SANCION_REPETIDA", "ERROR", None, f"C.R./{tipo}. {st} {b}-{per} está dos veces en el Apéndice")
            elif b != a + 1:
                add("SANCION_SALTO", "REVISAR", None, f"C.R./{tipo}. {st} salta de {a} a {b}-{per}")
    return H


def _controlar_expedientes_bae(d: Diario) -> list[Hallazgo]:
    """
    Cada "EXPTE. D-…" del Boletin va en Título 3 (nivel 3 del indice) y, si el diario tiene
    indice automatico, figura en el (toc 3).

    Medido: desde jun-2026 los diarios usan Título 3 (11-06: 60 de 60; 03-09: 84 de 91), antes
    no (2023: ninguno). Si el diario sigue la convencion, cada expediente que la rompe es una
    alerta; si no la sigue, una sola alerta para todo el Boletin, no 800.

    Lo que cuenta es el NIVEL DE ESQUEMA, no el nombre del estilo: el 13-08-2026 tiene 112
    expedientes en "Normal" con nivel 3 aplicado a mano, y el indice los lista bien.
    """
    H, E = [], d.expedientes_bae
    if not E:
        return H
    fuera = [e for e in E if e.nivel != 3]
    en_convencion = len(fuera) <= len(E) / 2 or bool(d.indice)
    if en_convencion:
        for e in fuera:
            nivel = f"nivel {e.nivel}" if e.nivel else "texto normal"
            H.append(Hallazgo("EXPTE_NIVEL", "REVISAR", e.i, f"{e.expediente} está en '{e.estilo}' ({nivel}), no en Título 3: "
                              "no sale en el nivel 3 del índice ni en los marcadores del PDF"))
    elif fuera:
        H.append(Hallazgo("EXPTE_NIVEL", "REVISAR", fuera[0].i, f"{len(fuera)} de {len(E)} expedientes del Boletín "
                          f"no están en Título 3 (el primero: {fuera[0].expediente}); no salen en el índice"))
    a_mano = [e for e in E if e.a_mano]
    if a_mano:
        H.append(Hallazgo("EXPTE_NIVEL", "AVISO", a_mano[0].i, f"{len(a_mano)} expedientes tienen el nivel 3 aplicado a mano "
                          f"sobre '{a_mano[0].estilo}' (el primero: {a_mano[0].expediente}): entran al índice, pero sin el "
                          "formato de Título 3"))

    if d.indice:
        en_indice = {}
        for e in d.indice:
            if e.nivel == 3 and (m := RE_EXPTE_BAE.match(e.titulo)):
                en_indice.setdefault(expte(m["letra"], m["num"], m["anio"]), e)
        en_cuerpo = {e.expediente for e in E}
        for e in E:
            # Los que no estan en nivel 3 ya se reportaron: Word no los puede indexar
            if e.nivel == 3 and e.expediente not in en_indice:
                H.append(Hallazgo("EXPTE_INDICE", "REVISAR", e.i, f"{e.expediente} está en nivel 3 pero no figura en el índice "
                                  "(¿índice sin actualizar?)"))
        for x, e in en_indice.items():
            if x not in en_cuerpo:
                H.append(Hallazgo("EXPTE_INDICE", "REVISAR", e.i, f"El índice lista {x} y el Boletín no lo tiene"))
    return H


RE_INICIO_TEXTO = re.compile(r"^\s*(PRIMERO\s*[:.\-]|ART[IÍ]CULO\s+1\s*[°º]?\s*[.:\-])", re.I)
RE_SALA_COMISION = re.compile(r"^\s*Sala\s+de\s+Comisi[oó]n", re.I)
UMBRAL_TEXTO = 0.90       # debajo: el texto sancionado difiere del aprobado (REVISAR)
UMBRAL_OTRO_TEXTO = 0.60  # debajo: es el texto de otra sancion (ERROR)


def _texto_normalizado(parrafos):
    t = norm(" ".join(p.texto for p in parrafos))
    return re.sub(r"[^a-z0-9 ]", " ", t).split()


def _primera_diferencia(a, b, ancho=8):
    """Fragmento donde empiezan a diferir dos listas de palabras, para mostrarle al revisor."""
    import difflib
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            return (" ".join(a[max(0, i1 - 3):i2 + 3][:ancho * 2]),
                    " ".join(b[max(0, j1 - 3):j2 + 3][:ancho * 2]))
    return "", ""


def _controlar_textos(d: Diario) -> list[Hallazgo]:
    """
    Para cada punto de Z4 (texto aprobado, despues del cierre) toma el texto ACONSEJADO por
    la comision —de "PRIMERO:" a "Sala de Comisión"— y lo compara con la sancion del Apendice
    a la que remite su "*Ver … en Apéndice" —de "PRIMERO:" a "Dada en la Sala"—.

    Es el control que responde "¿lo que se firma es lo que se aprobó?".
    """
    import difflib
    if d.fin_debate is None or not d.sanciones:
        return []
    H = []
    fin_z4 = d.inicio_boletin or d.inicio_sanciones or len(d.parrafos)
    puntos = [p for p in d.puntos if d.fin_debate < p.i < fin_z4]
    limites = [p.i for p in puntos] + [fin_z4]
    orden_sanciones = sorted(d.sanciones, key=lambda s: s.i) + [None]
    fin_sancion = {s.clave: (nxt.i if nxt else len(d.parrafos)) for s, nxt in zip(orden_sanciones, orden_sanciones[1:])}
    refs = {r.i: r for r in d.referencias}

    for punto, fin in zip(puntos, limites[1:]):
        bloque = d.parrafos[punto.i:fin]
        ref = next((refs[p.i] for p in reversed(bloque) if p.i in refs and refs[p.i].clave), None)
        ini = next((k for k, p in enumerate(bloque) if RE_INICIO_TEXTO.match(p.texto)), None)
        if ref is None or ini is None or ref.clave not in fin_sancion:
            continue
        fin_ac = next((k for k in range(ini, len(bloque)) if RE_SALA_COMISION.match(bloque[k].texto)), None)
        if fin_ac is None:
            continue
        aconsejado = bloque[ini:fin_ac]

        s = next(x for x in d.sanciones if x.clave == ref.clave)
        cuerpo = d.parrafos[s.i:fin_sancion[s.clave]]
        ini_s = next((k for k, p in enumerate(cuerpo) if RE_INICIO_TEXTO.match(p.texto)), None)
        fin_s = next((k for k, p in enumerate(cuerpo) if RE_DADA_EN_LA_SALA.match(p.texto)), len(cuerpo))
        if ini_s is None:
            continue
        sancionado = cuerpo[ini_s:fin_s]

        a, b = _texto_normalizado(aconsejado), _texto_normalizado(sancionado)
        ratio = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
        if ratio < UMBRAL_TEXTO:
            da, db = _primera_diferencia(a, b)
            # Debajo de UMBRAL_OTRO_TEXTO no es una correccion: es el texto de otra sancion
            # (medido: 47% en una D. que aprobo un encuentro y sanciono un aniversario).
            gravedad = "ERROR" if ratio < UMBRAL_OTRO_TEXTO else "REVISAR"
            H.append(Hallazgo("TEXTO_SANCION", gravedad, s.i,
                              f"{_fmt(s.clave)} difiere del texto aprobado en el punto {punto.numero} "
                              f"(similitud {ratio:.0%}): aprobado «…{da}…» / sancionado «…{db}…»"))
    return H


def romano_a_texto(n):
    tabla = [(100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    s = ""
    for v, r in tabla:
        while n >= v:
            s, n = s + r, n - v
    return s


# ─────────────────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────────────────
# Catalogo de controles (lo usa la web y coincide con ESTRUCTURA_DIARIO.md, seccion 5)
# ─────────────────────────────────────────────────────────────────────────────────────────

CATALOGO = {
    "FECHA": "La fecha de la portada, la de la acotación de apertura y la de las sanciones ('Dada en la Sala…') deben coincidir.",
    "FECHA_SANCION": "Una sanción del Apéndice tiene fecha distinta a la de la sesión.",
    "NUMERO_SESION": "El número de sesión de la portada ('V Sesión') no coincide con el que declara el presidente ('quinta sesión').",
    "CLASE_SESION": "La clase de sesión (Ordinaria/Especial…) no coincide entre portada y apertura.",
    "PERIODO": "El Período Legislativo de la portada ('LIV') no coincide con el de la apertura ('quincuagésimo cuarto').",
    "QUORUM": "El quórum declarado en la apertura no coincide con la lista de Diputados Presentes.",
    "ASISTENCIA_TOTAL": "Presentes + ausentes no suman las 40 bancas (sin padrón), o hay bancas vacantes según el padrón (aviso).",
    "ASISTENCIA_FALTA": "Un diputado en funciones (padrón) no figura ni en Presentes ni en Ausentes.",
    "ASISTENCIA_AJENO": "Figura en la asistencia alguien que no está en funciones en la fecha de la sesión (plantilla vieja, errata, persona equivocada).",
    "ASISTENCIA_NOMBRE": "Apellido o nombres escritos distinto que en el padrón (ERROR si es errata del apellido).",
    "ASISTENCIA_FORMATO": "Un nombre de la asistencia no sigue el formato 'APELLIDO, Nombres': el apellido no está en mayúsculas.",
    "PRESENTE_Y_AUSENTE": "Un diputado figura a la vez en Presentes y en Ausentes.",
    "DIPUTADO_REPETIDO": "Un diputado figura dos veces en la misma lista de asistencia.",
    "EXPTE_NIVEL": "Un 'EXPTE. D-…' del Boletín no está en Título 3: no sale en el índice ni en los marcadores del PDF.",
    "EXPTE_INDICE": "Un expediente del Boletín falta en el índice automático, o el índice lista uno que no está (índice sin actualizar).",
    "PRESIDENTE": "Preside alguien que no figura entre las autoridades de la portada (suele ser un resto de la plantilla anterior).",
    "ORADOR_AUSENTE": "Habla un diputado que la portada lista como ausente.",
    "ORADOR_DESCONOCIDO": "El orador no está en la lista de asistencia: errata del apellido o invitado.",
    "ORADOR_FORMATO": "Rótulo de intervención mal formado: el apellido de quien preside va entre paréntesis.",
    "PALABRA_OTRO": "Se da la palabra a un diputado y la intervención siguiente es de otro.",
    "PALABRA_GENERO": "'Tiene la palabra la diputada…' seguido de 'Sr.' (o al revés).",
    "PUNTO_SALTO": "La numeración de los puntos salta un número.",
    "PUNTO_REPETIDO": "Un número de punto está dos veces.",
    "SUBPUNTO_SALTO": "La numeración romana de los subpuntos salta un número.",
    "SUBPUNTO_CONTINUA": "Un subpunto continúa la numeración de otro punto (¿quedó mal ubicado?).",
    "SEPARADOR": "Falta el guion entre el número y el título del punto ('15 LEY -…').",
    "ESTILO": "Encabezado sin estilo Título 1/2: no aparece en el índice ni en los marcadores del PDF.",
    "INDICE_FALTA": "Un punto del cuerpo no está en el índice automático (índice sin actualizar).",
    "INDICE_SOBRA": "El índice lista un punto que no está en el cuerpo (índice sin actualizar).",
    "INDICE_TITULO": "El título de un punto en el índice no coincide con el del cuerpo.",
    "ZONA_APERTURA": "No se encontró la acotación de apertura ('- En Posadas, a los … días …').",
    "ZONA_CIERRE": "No se encontró el cierre de la sesión.",
    "CIERRE_SIN_HORA": "Se levanta la sesión pero falta la acotación '- Era la hora …'.",
    "HORA_CIERRE": "La hora de cierre no es posterior a la de apertura (¿formato 12 h?).",
    "CIERRE_MULTIPLE": "Más de un 'Era la hora' en el debate (¿cuarto intermedio?).",
    "ZONA_BOLETIN": "El diario no incluye el Boletín de Asuntos Entrados.",
    "ZONA_SANCIONES": "El diario no incluye el Apéndice de Sanciones.",
    "VER_SIN_SANCION": "Una remisión '*Ver … en Apéndice' apunta a una sanción que no está en el Apéndice.",
    "VER_PERIODO": "Remisiones con el período equivocado (típico: la plantilla del período anterior).",
    "VER_TIPO": "La remisión dice 'Declaración' y el número es de una Resolución (o al revés).",
    "VER_DUPLICADO": "La misma sanción está citada más de una vez.",
    "VER_ILEGIBLE": "Remisión incompleta o mal escrita: no se puede leer el número.",
    "VER_FORMATO": "Período escrito con el año completo ('2026/2027' en vez de '2026/27').",
    "SANCION_HUERFANA": "Una sanción del Apéndice no tiene ninguna remisión en el cuerpo.",
    "SANCION_NUMERO": "Una sanción del Apéndice lleva dos números distintos (el del título y el que se repite después de 'DECLARA'/'RESUELVE').",
    "SANCION_REPETIDA":"Un número de sanción está dos veces en el Apéndice.",
    "SANCION_SALTO": "La serie de sanciones del Apéndice salta un número.",
    "TEXTO_SANCION": "El texto sancionado en el Apéndice difiere del texto aprobado (dictamen de comisión).",
}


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


def resumen(d: Diario) -> str:
    P, A = d.portada, d.apertura
    n_sub = sum(len(p.subpuntos) for p in d.puntos)
    return (f"  portada   : sesión {P.sesion_num} {P.sesion_clase} · reunión {P.reunion_num} · "
            f"período {P.periodo_num} · {P.fecha} · {sum(x.presente for x in P.diputados)} presentes / "
            f"{sum(not x.presente for x in P.diputados)} ausentes\n"
            f"  apertura  : p.{A.i} · {A.fecha} {A.hora} · quórum {A.quorum} · sesión {A.sesion_num} · período {A.periodo_num}\n"
            f"  zonas     : debate p.{A.i}–{d.fin_debate} · boletín p.{d.inicio_boletin} · sanciones p.{d.inicio_sanciones} · de {len(d.parrafos)}\n"
            f"  contenido : {len(d.puntos)} puntos, {n_sub} subpuntos · {len(d.intervenciones)} intervenciones · "
            f"{len(d.referencias)} remisiones 'Ver' · {len(d.sanciones)} sanciones en Apéndice")


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    salida_csv = anotar = informe = None
    if "--csv" in argv:
        j = argv.index("--csv")
        salida_csv = argv[j + 1]
        argv = argv[:j] + argv[j + 2:]
    if "--informe" in argv:             # numero (402), URL o ruta del PDF del informe de sesion
        j = argv.index("--informe")
        import informe_sesion
        informe = informe_sesion.leer_informe(argv[j + 1])
        argv = argv[:j] + argv[j + 2:]
    if "--anotar" in argv:              # escribe <nombre>_REVISADO.docx con comentarios
        argv.remove("--anotar")
        anotar = True
    rutas = []
    for a in argv:
        p = Path(a)
        rutas += sorted(p.glob("*.docx")) if p.is_dir() else [p]

    filas = []
    for ruta in rutas:
        d = parsear(leer_parrafos(ruta))
        hallazgos = controlar(d)
        if informe:
            hallazgos += informe_sesion.cruzar(d, informe)[0]
        c = Counter(h.gravedad for h in hallazgos)
        print(f"\n{'═' * 100}\n{ruta.name}   ERROR {c['ERROR']} · REVISAR {c['REVISAR']} · AVISO {c['AVISO']}")
        print(resumen(d))
        for h in sorted(hallazgos, key=lambda h: ("ERROR", "REVISAR", "AVISO").index(h.gravedad)):
            if h.gravedad != "AVISO" or len(rutas) == 1:
                print("   ", h)
        filas += [(ruta.name, h.gravedad, h.codigo, h.parrafo, h.mensaje) for h in hallazgos]
        if anotar:
            destino = ruta.with_name(ruta.stem + "_REVISADO.docx")
            destino.write_bytes(anotar_docx(ruta, [h for h in hallazgos if h.gravedad != "AVISO"]))
            print(f"  anotado -> {destino.name}")

    if salida_csv:
        with open(salida_csv, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f, delimiter=";")
            w.writerow(["archivo", "gravedad", "codigo", "parrafo", "mensaje"])
            w.writerows(filas)
        print(f"\n{len(filas)} hallazgos -> {salida_csv}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
