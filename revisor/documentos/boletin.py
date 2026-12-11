"""
Boletín de Asuntos Entrados (BAE): estructura y controles, con los proyectos que trae completos.

El Boletín se arma en .docx sobre la misma plantilla del diario y después se copia, tal cual, como
zona del diario (Z5). Este módulo lo revisa suelto o dentro de un diario: busca el título
"BOLETÍN DE ASUNTOS ENTRADOS N° …" y lee hasta "SANCIONES" o el final.

    XV SESIÓN ORDINARIA - LIV PERÍODO LEGISLATIVO - XVII REUNIÓN - DIA: 17-09-2026   (desde 2025)
    BOLETÍN DE ASUNTOS ENTRADOS N° 15
    COMUNICACIONES OFICIALES A SUS ANTECEDENTES / A SECRETARÍA / A COMISIÓN
    DESPACHO DE COMISIÓN ORDEN DEL DIA Nº 15-26/27      I- Dictamen de la Comisión de …
    PROYECTOS DE LEY / DE COMUNICACIÓN / DE DECLARACIÓN (a veces en singular) / INCORPORADOS
        EXPTE. D-71045/26.- PROYECTO DE LEY De la diputada …, proponiendo …     (copete)
        PROYECTO DE LEY                                                          (encabezado)
        LA CÁMARA DE REPRESENTANTES DE LA PROVINCIA / SANCIONA CON FUERZA DE / LEY   (fórmula)
        ARTÍCULO 1.- … ARTÍCULO 7.- Comuníquese al Poder Ejecutivo.
        Dip. Mendez Ason, Maria del Carmen                                       (firma)
        FUNDAMENTOS …

Todo está medido sobre 88 Boletines: 34 .docx sueltos (2025-2026) y la zona del Boletín de 54
diarios (2023-2026). Ver ESTRUCTURA_BOLETIN.md.
"""

from __future__ import annotations

import difflib
import re
from collections import Counter
from dataclasses import dataclass, field

from .. import registro
from ..nucleo.claves import expte
from ..nucleo.hallazgos import Hallazgo
from ..nucleo.lectura import Parrafo
from ..nucleo.texto import norm, romano, romano_a_texto, sin_acentos
from . import dictamen

# ─────────────────────────────────────────────────────────────────────────────────────────
# Patrones
# ─────────────────────────────────────────────────────────────────────────────────────────

RE_TITULO = re.compile(r"^\s*BOLET[IÍ]N\s+DE\s+ASUNTOS\s+ENTRADOS(?:\s*N\s*[°º.]*\s*(?P<num>\d+))?", re.I)
# "XV SESIÓN ORDINARIA - LIV PERÍODO LEGISLATIVO - XVII REUNIÓN - DIA: 17-09-2026" (también pegado
# al título, con "ISESIÓN", con guion largo o sin él, con "DÍA")
RE_SESION = re.compile(
    r"(?:(?<![A-ZÁÉÍÓÚ])(?P<num>[IVXLC]+))?\s*SESI[ÓO]N\s+(?P<clase>ORDINARIA|ESPECIAL|EXTRAORDINARIA|PREPARATORIA)?"
    r"[\s\-–]*(?:(?P<periodo>[IVXLC]+)\s+PER[IÍ]ODO\s+LEGISLATIVO)?[\s\-–]*(?:(?P<reunion>[IVXLC]+)\s+REUNI[ÓO]N)?"
    r"[\s\-–]*D[IÍ]A\s*:?\s*(?P<d>\d{1,2})\s*[-/]\s*(?P<m>\d{1,2})\s*[-/]\s*(?P<a>\d{4})", re.I)
RE_COPETE = re.compile(r"^\s*EXPTES?\s*\.?\s*(?:N\s*[°º.]*\s*)?(?P<letra>[A-Z]{1,2})\s*[-–]?\s*(?P<num>\d{3,6})"
                       r"\s*/\s*(?P<anio>\d{2})(?P<sep>[\s.\-–:,]*)(?P<resto>.*)$", re.I)
TIPOS = {"LEY": "ley", "RESOLUCION": "resolución", "DECLARACION": "declaración", "COMUNICACION": "comunicación"}
_TIPO = r"(?P<tipo>LEY|RESOLUCION|DECLARACION|COMUNICACION)"
# Sobre el texto normalizado (mayúsculas, sin acentos). "PROYECTO DECLARACION" (sin "DE") es una errata.
RE_TIPO_COPETE = re.compile(rf"^PROYECTOS?\s+(?P<de>DE\s+)?{_TIPO}\b")
RE_ENCABEZADO = re.compile(rf"^PROYECTO\s+DE\s+{_TIPO}\s*:?\s*$")
FORMULAS = {"SANCIONA CON FUERZA DE": "LEY", "SANCIONA CON FUERZA DE LEY": "LEY", "DECLARA": "DECLARACION",
            "DECLARA:": "DECLARACION", "RESUELVE": "RESOLUCION", "RESUELVE:": "RESOLUCION",
            "COMUNICA": "COMUNICACION", "COMUNICA:": "COMUNICACION"}
# Secciones (texto normalizado). Las de proyectos van en plural o en singular, y "DECLARACIONES" sola.
SECCIONES = (
    ("ANTECEDENTES", re.compile(r"^-?\s*COMUNICACION(?:ES)?\s+OFICIAL(?:ES)?\s+A\s+SUS\s+ANTECEDENTES")),
    ("SECRETARIA", re.compile(r"^-?\s*COMUNICACION(?:ES)?\s+OFICIAL(?:ES)?\s+A\s+SECRETARIA")),
    ("A_COMISION", re.compile(r"^-?\s*COMUNICACION(?:ES)?\s+OFICIAL(?:ES)?\s+A\s+COMISION")),
    ("COMUNICACION_OFICIAL", re.compile(r"^-?\s*COMUNICACION(?:ES)?\s+OFICIAL(?:ES)?\s*:?\s*$")),
    ("DESPACHO", re.compile(r"^-?\s*DESPACHOS?\s+DE\s+COMISION")),
    ("PETICIONES", re.compile(r"^-?\s*PETICIONES")),
    ("LEY", re.compile(r"^-?\s*PROYECTOS?\s+DE\s+LEY(?:ES)?\s*:?\s*$")),
    ("RESOLUCION", re.compile(r"^-?\s*PROYECTOS?\s+DE\s+RESOLUCION(?:ES)?\s*:?\s*$")),
    ("DECLARACION", re.compile(r"^-?\s*(?:PROYECTOS?\s+DE\s+)?DECLARACION(?:ES)?\s*:?\s*$")),
    ("COMUNICACION", re.compile(r"^-?\s*PROYECTOS?\s+DE\s+COMUNICACION(?:ES)?\s*:?\s*$")),
    ("INCORPORADOS", re.compile(r"^-?\s*(?:PROYECTOS\s+)?INCORPORA(?:DOS|CIONES)\s*:?\s*$")),
)
SECCIONES_DE_TIPO = {"LEY", "RESOLUCION", "DECLARACION", "COMUNICACION"}
# "PROYECTO DE DECLARACIÓN" en singular es sección (si lo sigue un expediente) o el encabezado de un
# proyecto (si lo sigue "LA CÁMARA DE REPRESENTANTES…"): 1.271 secciones en singular en el corpus.
RE_SINGULAR = re.compile(r"^-?\s*(?:PROYECTO\s+DE\s+\w+|DECLARACION)\s*:?\s*$")
RE_ORDEN_DIA = re.compile(r"ORDEN\s+DEL\s+DIA\s*N\s*[°º.]*\s*(?P<num>\d+)\s*[-–/]\s*(?P<per>\d{2}\s*/\s*\d{2})")
# "XIV- Dictamen de la Comisión…"; también "XLI Dictamen…" (sin guion, 31-10-2024) y
# "XXVIIIDictamen…" (pegado, 14-05-2026)
RE_DICTAMEN = re.compile(r"^\s*(?P<n>[IVXLC]{1,9})(?:\s*(?P<sep>[-–.]+)\s*(?P<t1>\S.*)|\s*(?P<t2>Dictamen\b.*))$")
# Artículo propio del proyecto (no los citados entre comillas en una sustitución). Admite erratas
# para poder nombrarlas: "ARTUCULO 7" (07-09-2023), "ARTÍCULO O1" con la letra O (09-10-2025).
# Lo que puede seguir a "EXPTE. D-66826/25" cuando es la cola de un dictamen: más expedientes, "y otros"
RE_COLA_EXPTE = re.compile(r"^(?:[\s.,;\-–]|\by\b|\botros\b|(?:[A-Z]\.?){1,2}\s*[-–]?\s*\d{3,6}\s*/\s*\d{2})*$", re.I)
RE_ROMANO_SOLO = re.compile(r"^\s*(?P<n>[IVXLC]{1,9})\s*[-–.]?\s*$")
RE_DICTAMEN_SIN_NUMERO = re.compile(r"^\s*Dictamen\s+(?:EN\s+\w+\s+)?de\s+la", re.I)
RE_ARTICULO = re.compile(r"^\s*(?P<palabra>ART[A-ZÁÉÍÓÚ]{3,6}O|ART\.)\s*(?P<n>[\dO]{0,2}\d[\dO]{0,2})\s*[°º]?"
                         r"(?P<sufijo>\s*(?:BIS|TER|QUATER|QUINQUIES|SEXIES|SEPTIES|OCTIES|NONIES|DECIES)\b)?", re.I)
RE_CITA = re.compile(r"^\s*[\"“«'‘]")
# Artículo de forma: cierra el articulado propio. Lo que sigue es texto transcripto (la ley nacional a
# la que se adhiere, un anexo): 15-06-2023, una adhesión con el articulado de la ley nacional detrás.
# Tiene que EMPEZAR así: un artículo que menciona "Regístrese" en el medio no es el de forma (D-68217/25).
RE_DE_FORMA = re.compile(r"(?:Comun[íi]quese|De\s+forma|Reg[íi]strese)\b", re.I)
RE_FUNDAMENTOS = re.compile(r"^\s*FUNDAMENTOS?\s*:?\s*$", re.I)
RE_FIRMA = re.compile(r"^\s*Dip(?:\.|utad[oa])\s+(?P<quien>\S.*)$")


def _seccion(n):
    return next((clave for clave, rx in SECCIONES if rx.match(n)), None)


# Dos copetes del mismo expediente: debajo de esta similitud son proyectos distintos
UMBRAL_MISMO_COPETE = 0.6


def _sin_expediente(copete):
    """El copete sin "EXPTE. D-…/26" ni "PROYECTO DE …": autores y objeto, para comparar dos copetes."""
    m = RE_COPETE.match(copete)
    resto = sin_acentos(m["resto"] if m else copete).upper()
    return re.sub(r"^\W*PROYECTOS?\s+(?:DE\s+)?\w+\W*", "", resto).strip()


# ─────────────────────────────────────────────────────────────────────────────────────────
# Modelo
# ─────────────────────────────────────────────────────────────────────────────────────────

@dataclass
class Sesion:
    i: int
    num: int | None
    clase: str
    periodo: int | None
    reunion: int | None
    fecha: str                          # ISO


@dataclass
class Seccion:
    i: int
    clave: str                          # "LEY", "DESPACHO", "INCORPORADOS"…
    texto: str


@dataclass
class Dictamen:                         # "XIV- Dictamen de la Comisión de …" del Despacho de Comisión
    i: int
    numero: int
    rotulo: str
    texto: str
    con_guion: bool = True              # False: "XLI Dictamen…"


@dataclass
class Proyecto:
    i: int                              # párrafo del copete
    expediente: str                     # "D-71045/26"
    copete: str
    tipo_copete: str                    # LEY / RESOLUCION / DECLARACION / COMUNICACION / ""
    copete_con_de: bool                 # False: "PROYECTO DECLARACIÓN" (errata)
    seccion: str | None
    esquema: int | None
    fin: int = 0                        # último párrafo del bloque
    tipo_encabezado: str = ""           # "PROYECTO DE LEY" del cuerpo
    tipo_formula: str = ""              # "SANCIONA CON FUERZA DE LEY" / "DECLARA" / …
    articulos: list[tuple[int, int]] = field(default_factory=list)      # (párrafo, número)
    articulos_mal_escritos: list[tuple[int, str]] = field(default_factory=list)   # ("ARTUCULO 7")
    de_forma: int | None = None         # párrafo del "Comuníquese al Poder Ejecutivo"
    fundamentos: int | None = None
    firmas: list[str] = field(default_factory=list)

    @property
    def tipo_cuerpo(self):
        """El tipo que dicen el encabezado y la fórmula, si coinciden (o el que haya)."""
        if self.tipo_encabezado and self.tipo_formula:
            return self.tipo_encabezado if self.tipo_encabezado == self.tipo_formula else ""
        return self.tipo_encabezado or self.tipo_formula


@dataclass
class Boletin:
    parrafos: list[Parrafo]
    inicio: int | None                  # párrafo del título (o del encabezado de sesión)
    fin: int
    titulo: int | None
    numero: int | None
    sesion: Sesion | None
    secciones: list[Seccion]
    proyectos: list[Proyecto]
    dictamenes: list[Dictamen]
    orden_dia: tuple[int, int, str] | None      # (párrafo, número, período "26/27")


# ─────────────────────────────────────────────────────────────────────────────────────────
# Parser
# ─────────────────────────────────────────────────────────────────────────────────────────

def _sesion(p: Parrafo) -> Sesion | None:
    m = RE_SESION.search(p.texto)
    if not m:
        return None
    r = lambda g: romano(m.group(g).upper()) if m.group(g) else None
    return Sesion(p.i, r("num"), (m.group("clase") or "").capitalize(), r("periodo"), r("reunion"),
                  f"{int(m['a']):04d}-{int(m['m']):02d}-{int(m['d']):02d}")


def parsear(ps: list[Parrafo]) -> Boletin:
    from .diario import RE_SANCIONES          # el Apéndice que sigue al Boletín dentro de un diario
    ps = [p for p in ps if not p.es_indice]
    # El título es el primero CON número: en las reuniones de la Comisión Permanente hay antes un
    # punto del debate "BOLETÍN DE ASUNTOS ENTRADOS Y CUMPLIMIENTO DEL OBJETIVO DE LA SESIÓN"
    titulos = [p for p in ps if len(p.texto) < 160 and (m := RE_TITULO.match(p.texto))]
    titulo = next((p for p in titulos if RE_TITULO.match(p.texto)["num"]), titulos[0] if titulos else None)
    inicio = titulo.i if titulo else (ps[0].i if ps else None)
    sesion = None
    if titulo:
        sesion = _sesion(titulo)
        antes = [p for p in ps if p.i < titulo.i][-1:]
        if not sesion and antes and (s := _sesion(antes[0])):
            sesion, inicio = s, antes[0].i
    fin = next((p.i for p in ps if inicio is not None and p.i > inicio and RE_SANCIONES.match(p.texto)),
               (ps[-1].i + 1) if ps else 0)
    zona = [p for p in ps if inicio is not None and inicio <= p.i < fin]

    secciones, proyectos, dictamenes, orden_dia = [], [], [], None
    seccion, actual, desde_copete, numero_suelto = None, None, 99, None
    for k, p in enumerate(zona):
        t, n = p.texto, norm(p.texto).upper()
        sigue_copete = k + 1 < len(zona) and bool(RE_COPETE.match(zona[k + 1].texto))
        desde_copete += 1
        en_despacho = seccion == "DESPACHO" and not actual
        # En el Despacho, "EXPTE. D-71019/26." en su propio párrafo es la cola del dictamen anterior,
        # no el copete de un proyecto (24-09-2026: si no, se dejaban de leer 43 dictámenes)
        if en_despacho and dictamenes and (m := RE_COPETE.match(t)) and RE_COLA_EXPTE.match(m["resto"]):
            dictamenes[-1].texto = f"{dictamenes[-1].texto} {t.strip()}"
            continue
        # El número del dictamen en un párrafo aparte ("XI" y abajo "Dictamen de la Comisión…")
        if en_despacho and (mr := RE_ROMANO_SOLO.match(t)) and romano(mr["n"].upper()):
            numero_suelto = (mr["n"].upper(), p.i)
            continue
        if en_despacho and RE_DICTAMEN_SIN_NUMERO.match(t):
            rot, i_num = numero_suelto or ("", p.i)
            dictamenes.append(Dictamen(i_num, romano(rot) if rot else 0, rot, t.strip(), False))
            numero_suelto = None
            continue
        if m := RE_COPETE.match(t):
            if actual:
                actual.fin = p.i - 1
            mt = RE_TIPO_COPETE.match(sin_acentos(m["resto"]).upper().strip())
            actual = Proyecto(p.i, expte(m["letra"], m["num"], m["anio"]), t.strip(), mt["tipo"] if mt else "",
                              bool(mt and mt["de"]), seccion, p.esquema)
            proyectos.append(actual)
            desde_copete = 0
            continue
        # Un encabezado de sección va seguido de un expediente: el singular "PROYECTO DE LEY" que no
        # lo está es el encabezado del proyecto en curso
        if RE_SINGULAR.match(n) and not sigue_copete:
            if actual and (me := RE_ENCABEZADO.match(n)) and not actual.tipo_encabezado:
                actual.tipo_encabezado = me["tipo"]
            continue
        if len(t) < 120 and (clave := _seccion(n)):
            if actual:
                actual.fin = p.i - 1
            actual, seccion = None, clave
            secciones.append(Seccion(p.i, clave, t.strip()))
            if clave == "DESPACHO" and (mo := RE_ORDEN_DIA.search(n)):
                orden_dia = (p.i, int(mo["num"]), re.sub(r"\s", "", mo["per"]))
            continue
        if seccion == "DESPACHO" and not actual and (md := RE_DICTAMEN.match(t)) and romano(md["n"]):
            dictamenes.append(Dictamen(p.i, romano(md["n"]), md["n"], md["t1"] or md["t2"], bool(md["sep"])))
            continue
        if not actual:
            continue
        if desde_copete <= 7 and n in FORMULAS and not actual.tipo_formula:
            actual.tipo_formula = FORMULAS[n]
        elif (not RE_CITA.match(t) and (ma := RE_ARTICULO.match(t)) and actual.fundamentos is None
              and actual.de_forma is None):
            if not ma["sufijo"]:                # "ARTÍCULO 19 BIS" sigue al 19: no es una repetición
                actual.articulos.append((p.i, int(re.sub(r"[Oo]", "0", ma["n"]))))
            if RE_DE_FORMA.match(t[ma.end():].lstrip(" .-–—:°º\t")):
                actual.de_forma = p.i
            if norm(ma["palabra"]) not in ("articulo", "art.") or re.search(r"[Oo]", ma["n"]):
                actual.articulos_mal_escritos.append((p.i, t[:ma.end()].strip()))
        elif RE_FUNDAMENTOS.match(t) and actual.fundamentos is None:
            actual.fundamentos = p.i
        elif (mf := RE_FIRMA.match(t)) and actual.fundamentos is None:
            actual.firmas.append(mf["quien"].strip(" ."))
    if actual:
        actual.fin = (zona[-1].i if zona else actual.i)
    numero = None
    if titulo and (mt := RE_TITULO.match(titulo.texto)) and mt["num"]:
        numero = int(mt["num"])
    return Boletin(ps, inicio, fin, titulo.i if titulo else None, numero, sesion, secciones, proyectos,
                   dictamenes, orden_dia)


# ─────────────────────────────────────────────────────────────────────────────────────────
# Controles
# ─────────────────────────────────────────────────────────────────────────────────────────

def controlar_dictamenes(D: list[Dictamen], prefijo: str, lista: str, nueva_lista_en_i=False) -> list[Hallazgo]:
    """
    Numeración romana de una lista de dictámenes (el Despacho de Comisión del Boletín, el plan de
    labor de la versión taquigráfica): I, II, III… sin huecos ni repetidos. Si un número rompe la
    serie pero el siguiente la continúa ("LXXIII, XXIV, LXXV"; "CCXIV, CCXIV, CCXVI"), es UNA errata
    y se dice cuál va. nueva_lista_en_i: un "I" después de otros empieza otra lista (no es un salto).
    """
    H = []
    add = lambda *a: H.append(Hallazgo(*a))
    ant = 0
    for k, x in enumerate(D):
        sig = D[k + 1].numero if k + 1 < len(D) else None
        if not x.numero:                    # "Dictamen de la Comisión…" sin número adelante
            add(f"{prefijo}_DICTAMEN_SIN_NUMERO", "ERROR", x.i,
                f"{lista}: dictamen sin número después del {romano_a_texto(ant) or '(inicio)'}")
            continue
        if x.numero == ant + 1:
            ant = x.numero
        elif nueva_lista_en_i and x.numero == 1:
            ant = 1
        elif sig == ant + 2:
            que = "repetido" if x.numero == ant else "fuera de la serie"
            add(f"{prefijo}_DICTAMEN_NUMERO", "ERROR", x.i,
                f"Dictamen {x.rotulo} {que}: entre el {romano_a_texto(ant) or '(inicio)'} y el {romano_a_texto(sig)} "
                f"va el {romano_a_texto(ant + 1)}")
            ant += 1
        elif x.numero == ant:
            add(f"{prefijo}_DICTAMEN_REPETIDO", "ERROR", x.i, f"Dictamen {x.rotulo} repetido en el {lista}")
        else:
            add(f"{prefijo}_DICTAMEN_SALTO", "ERROR", x.i,
                f"{lista}: después del {romano_a_texto(ant) or '(inicio)'} viene el {x.rotulo}")
            ant = x.numero
    sin_guion = [x for x in D if not x.con_guion]
    if len(sin_guion) >= 5 and len(sin_guion) > len(D) / 2:
        add(f"{prefijo}_DICTAMEN_FORMATO", "AVISO", sin_guion[0].i,
            f"{len(sin_guion)} de {len(D)} dictámenes sin guion entre el número y el texto (el primero: {sin_guion[0].rotulo})")
    else:
        for x in sin_guion:
            add(f"{prefijo}_DICTAMEN_FORMATO", "AVISO", x.i, f"'{x.rotulo} Dictamen…' sin guion: '{x.rotulo}- Dictamen…'")
    return H


def controlar(b: Boletin) -> list[Hallazgo]:
    H = []
    add = lambda *a: H.append(Hallazgo(*a))

    if b.titulo is None:
        add("BAE_TITULO", "REVISAR", None, "No se encontró el título 'BOLETÍN DE ASUNTOS ENTRADOS N° …'")
    elif b.numero is None:
        add("BAE_TITULO", "REVISAR", b.titulo, "El título del Boletín no trae su número ('N° …')")

    # Número del Boletín = número de la sesión ordinaria. (El del Orden del Día no: en octubre de
    # 2024 va corrido en uno durante cinco sesiones seguidas, ESTRUCTURA_BOLETIN.md.)
    if b.numero and b.sesion and b.sesion.num and b.sesion.clase == "Ordinaria" and b.numero != b.sesion.num:
        add("BAE_NUMERO_SESION", "REVISAR", b.titulo,
            f"Boletín N° {b.numero} en la {romano_a_texto(b.sesion.num)} Sesión Ordinaria: el número del Boletín "
            f"sigue al de la sesión ordinaria")

    H += controlar_dictamenes(b.dictamenes, "BAE", "Despacho de Comisión")
    H += dictamen.controlar_lista(b.dictamenes, "BAE", "Despacho de Comisión")

    # Formato del copete: si es la forma de todo el Boletín, un solo aviso (no uno por proyecto)
    sin_tipo = [p for p in b.proyectos if not p.tipo_copete]
    sin_de = [p for p in b.proyectos if p.tipo_copete and not p.copete_con_de]
    for grupo, que in ((sin_tipo, "no dice 'PROYECTO DE LEY/DECLARACIÓN/…'"), (sin_de, "dice 'PROYECTO DECLARACIÓN', sin 'DE'")):
        if len(grupo) >= 5 and len(grupo) > len(b.proyectos) / 2:
            add("BAE_COPETE_FORMATO", "AVISO", grupo[0].i,
                f"{len(grupo)} de {len(b.proyectos)} copetes: el copete {que} (el primero: {grupo[0].expediente})")
        else:
            for p in grupo:
                add("BAE_COPETE_FORMATO", "AVISO", p.i, f"{p.expediente}: el copete {que}")

    vistos: dict[str, Proyecto] = {}
    for p in b.proyectos:
        nombre = f"{p.expediente}"
        # Mismo expediente dos veces entre los proyectos del Boletín: el mismo proyecto pegado dos
        # veces, o dos proyectos distintos con el mismo número (28-05-2026: una declaración y una ley)
        if (otro := vistos.get(p.expediente)) is not None:
            a, c = (_sin_expediente(x.copete) for x in (otro, p))
            if a and c and difflib.SequenceMatcher(None, a, c).ratio() < UMBRAL_MISMO_COPETE:
                add("BAE_EXPTE_REPETIDO", "ERROR", p.i,
                    f"{nombre}: dos proyectos distintos con el mismo número (el otro en el párrafo {otro.i}: "
                    f"«{otro.copete[:70]}…»); uno de los dos números está mal")
            else:
                add("BAE_EXPTE_REPETIDO", "ERROR", p.i, f"{nombre}: el mismo proyecto ya está en el párrafo {otro.i}")
        vistos.setdefault(p.expediente, p)

        # El tipo del copete contra el del cuerpo (encabezado y fórmula, que coinciden entre sí)
        cuerpo = p.tipo_cuerpo
        if p.tipo_encabezado and p.tipo_formula and p.tipo_encabezado != p.tipo_formula:
            add("BAE_TIPO_CUERPO", "REVISAR", p.i,
                f"{nombre}: el encabezado dice 'PROYECTO DE {TIPOS[p.tipo_encabezado].upper()}' y la fórmula es de "
                f"{TIPOS[p.tipo_formula]}")
        elif p.tipo_copete and cuerpo and cuerpo != p.tipo_copete:
            add("BAE_TIPO_COPETE", "ERROR", p.i,
                f"{nombre}: el copete dice 'PROYECTO DE {TIPOS[p.tipo_copete].upper()}' y el proyecto es de "
                f"{TIPOS[cuerpo]} (encabezado y fórmula)")
        # Sección del tipo equivocado (INCORPORADOS admite cualquiera)
        tipo = cuerpo or p.tipo_copete
        if p.seccion in SECCIONES_DE_TIPO and tipo and tipo != p.seccion:
            add("BAE_SECCION", "REVISAR", p.i,
                f"{nombre}: proyecto de {TIPOS[tipo]} en la sección de proyectos de {TIPOS[p.seccion]}")

        # Articulado propio: 1, 2, 3… Un número lejano es un artículo citado de otra ley ("Modifícase
        # el artículo 185…" y en el párrafo siguiente "Artículo 185.- …"): no cuenta. Se marca el
        # salto de uno y la repetición.
        for i, como in p.articulos_mal_escritos:
            add("BAE_ARTICULO_FORMATO", "AVISO", i, f"{nombre}: '{como}' mal escrito (ARTÍCULO y el número en cifras)")
        ultimo = 0
        for i, n in p.articulos:
            if n == ultimo + 1:
                ultimo = n
            elif n == ultimo + 2:
                add("BAE_ARTICULO_SALTO", "REVISAR", i, f"{nombre}: el artículo {n} viene después del "
                    f"{ultimo or '(inicio)'}: falta el {ultimo + 1}")
                ultimo = n
            elif n == ultimo and n:
                add("BAE_ARTICULO_SALTO", "REVISAR", i, f"{nombre}: el artículo {n} está dos veces")
    return H


CATALOGO = {
    "BAE_TITULO": "Falta el título 'BOLETÍN DE ASUNTOS ENTRADOS N° …', o no trae el número.",
    "BAE_NUMERO_SESION": "El número del Boletín no es el de la sesión ordinaria (Boletín N° 15 en la XV Sesión Ordinaria).",
    "BAE_DICTAMEN_SALTO": "La numeración romana de los dictámenes del Despacho de Comisión salta un número.",
    "BAE_DICTAMEN_REPETIDO": "Un número de dictamen del Despacho de Comisión está dos veces.",
    "BAE_DICTAMEN_NUMERO": "Un dictamen lleva un número fuera de la serie (errata o repetido): el mensaje dice cuál va.",
    "BAE_DICTAMEN_FORMATO": "Falta el guion entre el número del dictamen y el texto ('XLI Dictamen…', 'XXVIIIDictamen…').",
    "BAE_ARTICULO_FORMATO": "'ARTÍCULO' o su número mal escritos ('ARTUCULO 7', 'ARTÍCULO O1' con la letra O).",
    "BAE_EXPTE_REPETIDO": "El mismo expediente figura dos veces entre los proyectos del Boletín.",
    "BAE_COPETE_FORMATO": "El copete no dice 'PROYECTO DE …' con su tipo ('PROYECTO DECLARACIÓN' sin 'DE', o sin tipo).",
    "BAE_TIPO_COPETE": "El copete dice un tipo de proyecto y el proyecto es de otro (su encabezado y su fórmula coinciden entre sí).",
    "BAE_TIPO_CUERPO": "El encabezado del proyecto ('PROYECTO DE LEY') y su fórmula ('DECLARA') son de tipos distintos.",
    "BAE_SECCION": "Un proyecto está en la sección de otro tipo (una ley entre las declaraciones).",
    "BAE_ARTICULO_SALTO": "El articulado del proyecto salta un número o repite uno (los artículos citados de otra ley no cuentan).",
    **dictamen.catalogo_lista("BAE", "Despacho de Comisión"),
}


# ─────────────────────────────────────────────────────────────────────────────────────────
# Resumen y registro
# ─────────────────────────────────────────────────────────────────────────────────────────

def resumen(b: Boletin) -> str:
    s = b.sesion
    ses = (f"{romano_a_texto(s.num) if s.num else '?'} Sesión {s.clase} · {s.fecha}" if s else "sesión sin encabezado")
    tipos = Counter(p.tipo_cuerpo or p.tipo_copete or "?" for p in b.proyectos)
    return (f"  boletín   : N° {b.numero or '?'} · {ses} · p.{b.inicio}–{b.fin}\n"
            f"  secciones : {' · '.join(x.clave for x in b.secciones) or '—'}\n"
            f"  contenido : {len(b.dictamenes)} dictámenes · {len(b.proyectos)} proyectos "
            f"({', '.join(f'{TIPOS.get(k, k)} {v}' for k, v in tipos.most_common())})")


def reconocer(ps: list[Parrafo]) -> float:
    """
    Qué tanto parece un Boletín suelto: el título, al menos dos secciones, al menos tres copetes
    "EXPTE. … PROYECTO DE …" y la fórmula "LA CÁMARA DE REPRESENTANTES DE LA PROVINCIA". Un diario
    también trae el Boletín adentro: si además tiene el debate (apertura y oradores), no es un
    Boletín suelto.
    """
    from .diario import RE_ERA_LA_HORA, RE_ORADOR, es_apertura
    textos = [p.texto for p in ps if not p.es_indice]
    secciones = sum(1 for t in textos if len(t) < 120 and _seccion(norm(t).upper()))
    # El título y las secciones bastan: hay Boletines parciales sin proyectos (sólo comunicaciones
    # y despacho), medidos en el corpus
    puntaje = (0.4 * any(RE_TITULO.match(t) for t in textos)
               + (0.3 if secciones >= 2 else 0.2 if secciones else 0)
               + 0.15 * (sum(1 for t in textos if RE_COPETE.match(t)) >= 3)
               + 0.15 * (sum(1 for t in textos if norm(t).upper() == "LA CAMARA DE REPRESENTANTES DE LA PROVINCIA") >= 2))
    # Un Boletín suelto nunca trae la apertura, el cierre ni el debate de la sesión
    debate = (any(es_apertura(t) or RE_ERA_LA_HORA.match(t) for t in textos)
              or sum(1 for t in textos if RE_ORADOR.match(t)) >= 5)
    return round(min(puntaje, 0.4) if debate else puntaje, 2)


def revisar(ps: list[Parrafo]) -> registro.Revision:
    b = parsear(ps)
    return registro.Revision(TIPO, b, controlar(b), resumen(b))


TIPO = registro.registrar(registro.TipoDocumento("boletin", "Boletín de Asuntos Entrados", reconocer, revisar, CATALOGO))
