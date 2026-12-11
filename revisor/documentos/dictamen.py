"""
Dictámenes de comisión: la opinión formal de una comisión sobre un expediente, la pieza que habilita
su tratamiento en el recinto (Reglamento, Título V, Capítulo Tercero). Aparecen de dos formas:

1. **La pieza completa**, en el diario (leída en el debate, o en la zona de textos aprobados):

       DICTAMEN DE COMISIÓN
       CÁMARA DE REPRESENTANTES:
       La COMISIÓN de SALUD y SEGURIDAD SOCIAL, ha considerado el Expediente D-68628/25, proyecto de
       declaración presentado por la diputada …, y por las razones que dará su miembro informante
       aconseja la aprobación del siguiente:
       PROYECTO DE DECLARACIÓN                  ← texto ACONSEJADO por la comisión
       …
       Sala de Comisión, Posadas, 18 de septiembre de 2025.
       Dictamen N.º 212-2025/26                 ← numeración por comisión y por período
       PROYECTO DE DECLARACIÓN                  ← texto ORIGINAL del autor
       …
       Dip. Cáceres, Felicia Mabel
       FUNDAMENTOS
       *Ver Declaración C.R./D. 667-2025/26, en Apéndice

2. **Una línea de una lista**: el Despacho de Comisión del Boletín (el orden del día) y el plan de
   labor (versión taquigráfica y diario):

       XIV- Dictamen de la Comisión de Salud y Seguridad Social, en el proyecto de la diputada
       Tartaglino y otras, declarando de Interés Provincial … EXPTE. D-71019/26.

El plan de labor es el Despacho de la misma sesión **reordenado** (mismos expedientes, otro orden),
con los autores con nombre completo y "Expediente" en vez de "EXPTE.". Medido sobre 3.831 piezas de 56
diarios y 3.657 líneas de 34 Boletines y 25 versiones taquigráficas: ESTRUCTURA_DICTAMEN.md.
"""

from __future__ import annotations

import difflib
import re
from collections import defaultdict
from dataclasses import dataclass, field

from .. import registro
from ..nucleo.claves import clave_sancion, expte, texto_clave
from ..nucleo.hallazgos import Hallazgo
from ..nucleo.lectura import Parrafo
from ..nucleo.texto import MESES, norm, sin_acentos

# ─────────────────────────────────────────────────────────────────────────────────────────
# Comisiones (Reglamento, art. 47, modificado por C.R./R. 09-22/23)
# ─────────────────────────────────────────────────────────────────────────────────────────

COMISIONES = (
    "Asuntos Constitucionales, de los Derechos Humanos, Municipales y Juicio Político",
    "Legislación General, Justicia y Comunicaciones",
    "Poderes, Peticiones, Reglamento, Acuerdos y Biblioteca",
    "Presupuesto, Impuestos, Hacienda y Asuntos Económicos",
    "Obras, Transporte y Servicios Públicos",
    "Comercio, Industria, Derechos de Usuarios y Consumidores y Turismo",
    "Salud y Seguridad Social",
    "Educación, Cultura, Innovación Tecnológica y Deporte",
    "Niñez, Género, Familia, Juventud, Discapacidad y Personas Mayores",
    "Trabajo y Régimen del Empleado Público",
    "Desarrollo Forestal, Agropecuario y de Cooperativas",
    "Recursos Naturales, Conservación del Ambiente y Cuidado Animal",
    "Mercado Común del Sur, Integración Regional y Asuntos Internacionales",
)
# Nombres anteriores a la reforma del período 2022/23: válidos en dictámenes firmados antes
HISTORICAS = (
    "Educación, Cultura y Deporte",
    "Recursos Naturales y Conservación del Medio Ambiente",
)
HASTA_HISTORICAS = "2022-05-01"
UMBRAL_NOMBRE = 0.8         # desde acá, un nombre que no está en el catálogo es una errata del vigente
_CONECTORES = {"de", "del", "la", "las", "los", "el", "y", "e", "comision", "comisiones"}


def _plano(t: str) -> list[str]:
    """Palabras sin acentos, mayúsculas ni puntuación: "INNOVACIÓN,TECNOLÓGICA" = "innovacion tecnologica"."""
    return re.sub(r"[^a-z0-9ñ]+", " ", sin_acentos(t).lower()).split()


_CATALOGO_COM = [(c, _plano(c)) for c in COMISIONES]
_CATALOGO_HIST = [(c, _plano(c)) for c in HISTORICAS]


@dataclass
class Comisiones:
    texto: str                          # como está escrito
    nombres: list[str]                  # los del catálogo que se reconocieron
    resto: str = ""                     # lo que no es un nombre del catálogo
    sugerido: str = ""                  # el nombre del catálogo más parecido al resto
    similitud: float = 0.0
    especial: bool = False              # "Comisión Especial …": no tienen catálogo

    @property
    def ok(self):
        return bool(self.nombres or self.especial) and not self.resto


def comisiones(texto: str, fecha: str = "") -> Comisiones:
    """
    Qué comisiones nombra el texto ("de Salud y Seguridad Social; de Educación, … y de Legislación
    General, …"). Se compara sin puntuación: una coma de menos no es un error; una palabra distinta
    ("ECNOLÓGICA", "Medio Ambiente") sí. Los nombres anteriores a 2022/23 valen en dictámenes de esa
    fecha.
    """
    toks = _plano(texto)
    if toks[:1] == ["especial"] or toks[:2] in (["de", "especial"], ["la", "especial"]):
        return Comisiones(texto, [], especial=True)
    catalogo = _CATALOGO_COM + (_CATALOGO_HIST if fecha and fecha < HASTA_HISTORICAS else [])
    usado = [False] * len(toks)
    nombres = []
    for nombre, nt in sorted(catalogo, key=lambda x: -len(x[1])):
        for k in range(len(toks) - len(nt) + 1):
            if toks[k:k + len(nt)] == nt and not any(usado[k:k + len(nt)]):
                usado[k:k + len(nt)] = [True] * len(nt)
                nombres.append((k, nombre))
    resto = [t for t, u in zip(toks, usado) if not u and t not in _CONECTORES]
    c = Comisiones(texto, [n for _, n in sorted(nombres)], " ".join(resto))
    if resto:
        # El tramo sin reconocer, con sus conectores, contra cada nombre del catálogo
        tramo = " ".join(t for t, u in zip(toks, usado) if not u).strip()
        tramo = re.sub(r"^(?:(?:de|del|la|las|los|y)\s+)+", "", tramo)
        c.sugerido, c.similitud = max(((n, difflib.SequenceMatcher(None, tramo, " ".join(nt)).ratio())
                                       for n, nt in _CATALOGO_COM), key=lambda x: x[1])
    return c


def _hallazgo_comision(c: Comisiones, codigo: str, i: int | None, donde: str) -> Hallazgo | None:
    if c.ok:
        return None
    if not c.nombres and not c.resto:
        return Hallazgo(codigo, "REVISAR", i, f"{donde}: no se lee qué comisión dictamina")
    if c.similitud >= UMBRAL_NOMBRE:
        return Hallazgo(codigo, "AVISO", i, f"{donde}: «{c.texto.strip(' ,')}» no es el nombre de la comisión: "
                        f"es «{c.sugerido}» (art. 47 del Reglamento)")
    return Hallazgo(codigo, "REVISAR", i, f"{donde}: comisión desconocida «{c.texto.strip(' ,')}»"
                    + (f" (¿{c.sugerido}?)" if c.similitud >= 0.5 else ""))


# ─────────────────────────────────────────────────────────────────────────────────────────
# Expedientes y tipos
# ─────────────────────────────────────────────────────────────────────────────────────────

# "D-70705/26", "EXPTE. C.O. 6526/26", "Expediente PE-11334/26", "ExpedienteD-63103/23", "EXPTE.D-70770/26"
RE_EXPEDIENTE = re.compile(r"(?<![A-Z0-9/])(?P<letra>C\.?\s?O\.?|P\.?\s?E\.?|P\.?\s?P\.?|[DEP])\s*[-–]?\s*"
                           r"(?P<num>\d{3,6})\s*/\s*(?P<anio>\d{2})(?!\d)")
TIPOS = {"ley": "LEY", "resolucion": "RESOLUCION", "declaracion": "DECLARACION", "comunicacion": "COMUNICACION"}
TIPO_DE_CLAVE = {"D": "DECLARACION", "R": "RESOLUCION", "C": "COMUNICACION", "LEY": "LEY"}
NOMBRE_TIPO = {"LEY": "ley", "RESOLUCION": "resolución", "DECLARACION": "declaración", "COMUNICACION": "comunicación"}


def expedientes(texto: str) -> list[str]:
    vistos = []
    for m in RE_EXPEDIENTE.finditer(texto):
        e = expte(re.sub(r"[.\s]", "", m["letra"]), m["num"], m["anio"])
        if e not in vistos:
            vistos.append(e)
    return vistos


# ─────────────────────────────────────────────────────────────────────────────────────────
# 1. Una línea de una lista (Despacho de Comisión, plan de labor)
# ─────────────────────────────────────────────────────────────────────────────────────────

RE_INICIO = re.compile(r"^\s*Dictamen\s+(?:EN\s+(?:MAYOR|MINOR)[IÍ]A\s+)?de\s+(?:la|las)\s+Comisi[oó]n(?:es)?\s", re.I)
# La comisión termina donde empieza lo dictaminado ("en el proyecto", "resolviendo remitir…")
RE_COMISION_LISTA = re.compile(
    r"Comisi[oó]n(?:es)?\s+(?P<c>.+?)\s*,?\s+(?=en\s+(?:el|los|la|las)\s+(?:proyectos?|mensajes?|expedientes?|notas?)\b"
    r"|resolviendo|remitiendo|aconsejando|(?:del?|de\s+la|de\s+los|de\s+las)\s+diputad)", re.I)
NUMEROS = {"un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7, "ocho": 8,
           "nueve": 9, "diez": 10, "once": 11, "doce": 12, "trece": 13, "catorce": 14, "quince": 15}
RE_CANTIDAD = re.compile(r"\b(?P<n>[a-zñ]+)\s+expedientes?\b", re.I)
RE_COLA = re.compile(r"\b(?:EXPTES?\.?|Expedientes?)\s*(?=[A-Z]{1,2}\.?\s?[A-Z]?\.?\s*[-–]?\s*\d)", re.I)
# El autor: de "del diputado" a la coma que abre lo dictaminado ("declarando", "para que", …)
RE_AUTORES = re.compile(r"\b(?:del|de\s+la|de\s+las|de\s+los)\s+(?:se[ñn]or(?:a|es|as)?\s+)?diputad[oa]s?\s+.*?"
                        r"(?=,\s*(?:[a-záéíóú]+(?:ando|endo|iendo)\b|para\s+que|que\s|a\s+fin|sobre|por\s+el|por\s+la))", re.I)


# La versión taquigráfica escribe completo lo que el Boletín abrevia: no es un cambio del texto
ABREVIATURAS = {"dr": "doctor", "dra": "doctora", "sr": "senor", "sra": "senora", "lic": "licenciado", "lic.": "licenciado"}
RE_ORDINAL = re.compile(r"(\d)\s*\.?\s*(er|ra|ro|do|da|to|ta|vo|va|mo|ma|no|na|a|o|°|º)\b")
COLA = {"expte", "exptes", "pte", "expediente", "expedientes", "y", "otros"}
RE_PREFERENCIA = re.compile(r"\(\s*Preferencia\s*\)", re.I)


@dataclass
class Ficha:
    """Lo que dice una línea "XIV- Dictamen de la Comisión de …" de una lista."""
    i: int
    numero: int
    rotulo: str
    texto: str
    inicio_ok: bool
    comisiones: Comisiones
    expedientes: list[str]
    archivo: bool                       # "resolviendo remitir al Archivo"
    cantidad: int | None                # "tres expedientes"
    abreviada: bool                     # "D-64198/24, D-64273/24 y otros."
    objeto: list[str] = field(default_factory=list)     # el texto sin autores ni expedientes, para comparar
    preferencia: bool = False           # "(Preferencia)": viene de otra sesión, no del Despacho del día


def ficha(d) -> Ficha:
    """d: un dictamen de una lista (boletin.Dictamen: .i, .numero, .rotulo, .texto)."""
    t = d.texto
    mc = RE_COMISION_LISTA.search(t[:1200])         # las trece comisiones juntas pasan los 900 caracteres
    com = comisiones(mc["c"] if mc else "")
    cola = list(RE_COLA.finditer(t))
    cuerpo = t[:cola[-1].start()] if cola else t
    cuerpo = RE_AUTORES.sub(" del diputado ", cuerpo)
    cuerpo = RE_EXPEDIENTE.sub(" ", cuerpo)
    cuerpo = re.sub(r"\(?\bM\.?\s?C\.?\)?(?=\s|,)", " ", cuerpo)
    if mc:
        cuerpo = cuerpo[:mc.start("c")] + cuerpo[mc.end("c"):]
    n = next((NUMEROS[m["n"].lower()] for m in RE_CANTIDAD.finditer(t) if m["n"].lower() in NUMEROS), None)
    objeto = [ABREVIATURAS.get(w, w) for w in _plano(RE_ORDINAL.sub(r"\1\2", cuerpo))]
    while objeto and objeto[-1] in COLA:
        objeto.pop()
    return Ficha(d.i, d.numero, d.rotulo, t, bool(RE_INICIO.match(t)), com, expedientes(t),
                 "archivo" in norm(t), n, bool(re.search(r"\by\s+otros\.?\s*$", t.strip())), objeto,
                 bool(RE_PREFERENCIA.search(t)))


def controlar_lista(D: list, prefijo: str, lista: str) -> list[Hallazgo]:
    """
    Cada dictamen de una lista: que empiece "Dictamen de la Comisión de …", que la comisión sea una del
    Reglamento, que diga su expediente y, en los de archivo, que la cantidad que anuncia ("tres
    expedientes") sea la que lista. La numeración romana la controla boletin.controlar_dictamenes.
    """
    H = []
    for f in map(ficha, D):
        donde = f"{lista}, dictamen {f.rotulo or 's/n'}"
        if not f.inicio_ok:
            H.append(Hallazgo(f"{prefijo}_DICTAMEN_INICIO", "AVISO", f.i,
                              f"{donde}: empieza «{f.texto[:40]}…», no «Dictamen de la Comisión de …»"))
        if h := _hallazgo_comision(f.comisiones, f"{prefijo}_DICTAMEN_COMISION", f.i, donde):
            H.append(h)
        if not f.expedientes:
            H.append(Hallazgo(f"{prefijo}_DICTAMEN_EXPEDIENTE", "REVISAR", f.i, f"{donde}: no dice su expediente"))
        elif f.cantidad and not f.abreviada and f.cantidad != len(f.expedientes):
            H.append(Hallazgo(f"{prefijo}_DICTAMEN_CANTIDAD", "ERROR", f.i,
                              f"{donde}: dice {f.cantidad} expediente(s) y lista {len(f.expedientes)} "
                              f"({', '.join(f.expedientes)})"))
    return H


@dataclass
class Linea:
    """Un subpunto del plan de labor del diario, visto como un dictamen de una lista."""
    i: int
    numero: int
    rotulo: str
    texto: str


def plan_del_diario(d) -> list[Linea]:
    """Los dictámenes del plan de labor del debate del diario (los subpuntos que empiezan "Dictamen")."""
    fin = d.fin_debate if d.fin_debate is not None else float("inf")
    for p in d.puntos:
        if p.i < fin and "plan de labor" in norm(p.titulo):
            return [Linea(s.i, s.numero, s.rotulo, s.titulo) for s in p.subpuntos if norm(s.titulo).startswith("dictamen")]
    return []


# ─────────────────────────────────────────────────────────────────────────────────────────
# 2. El cruce del Despacho de Comisión con el plan de labor
# ─────────────────────────────────────────────────────────────────────────────────────────

UMBRAL_MISMO_TEXTO = 0.85   # sin expediente en común: desde acá es el mismo dictamen con otro expediente
UMBRAL_ERRATA = 0.9         # textos que difieren menos que esto: una errata (AVISO); más, otro texto (REVISAR)


def _diferencia(a: list[str], b: list[str]) -> tuple[str, str]:
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            return " ".join(a[max(0, i1 - 3):i2 + 3][:14]), " ".join(b[max(0, j1 - 3):j2 + 3][:14])
    return "", ""


def cruzar_listas(despacho: list, plan: list, en_el_plan=True) -> list[Hallazgo]:
    """
    El plan de labor contra el Despacho de Comisión (orden del día) de la misma sesión: el plan los
    reordena, así que se emparejan por expediente; un dictamen sin expediente en común pero con el
    mismo texto es el mismo con el expediente cambiado.

    Los hallazgos van sobre el plan de labor (el documento que se revisa); lo que sólo está en el
    Despacho se informa sin párrafo. en_el_plan=False: el documento revisado es el Boletín.
    """
    H = []
    A, B = [ficha(x) for x in despacho], [ficha(x) for x in plan]
    sitio = (lambda b, a: b.i) if en_el_plan else (lambda b, a: a.i)
    libres = set(range(len(A)))
    pares, sueltos = [], []
    for b in B:
        cand = [(len(set(b.expedientes) & set(A[k].expedientes)), k) for k in libres]
        cand = [x for x in cand if x[0]]
        if cand:
            k = max(cand, key=lambda x: (x[0], difflib.SequenceMatcher(None, b.objeto, A[x[1]].objeto).ratio()))[1]
            libres.discard(k)
            pares.append((A[k], b))
        else:
            sueltos.append(b)
    for b in sueltos:
        cand = [(difflib.SequenceMatcher(None, b.objeto, A[k].objeto, autojunk=False).ratio(), k) for k in libres]
        r, k = max(cand, default=(0, None))
        if k is not None and r >= UMBRAL_MISMO_TEXTO:
            a = A[k]
            libres.discard(k)
            H.append(Hallazgo("DPL_EXPEDIENTE", "ERROR", sitio(b, a),
                              f"Plan de labor {b.rotulo} y Despacho {a.rotulo}: el mismo dictamen con otro expediente "
                              f"({', '.join(b.expedientes) or 'sin expediente'} / {', '.join(a.expedientes) or 'sin expediente'})"))
            pares.append((a, b))
        elif not b.preferencia:         # "(Preferencia)": tratado con preferencia, de otra orden del día
            H.append(Hallazgo("DPL_AGREGADO", "REVISAR", b.i if en_el_plan else None,
                              f"Plan de labor {b.rotulo} ({', '.join(b.expedientes) or 'sin expediente'}): no está en el "
                              "Despacho de Comisión del Boletín"))
    for k in sorted(libres):
        a = A[k]
        H.append(Hallazgo("DPL_FALTA", "REVISAR", None if en_el_plan else a.i,
                          f"Despacho de Comisión {a.rotulo} ({', '.join(a.expedientes) or 'sin expediente'}): no está en "
                          "el plan de labor"))
    for a, b in pares:
        if a.comisiones.nombres and b.comisiones.nombres and set(a.comisiones.nombres) != set(b.comisiones.nombres):
            H.append(Hallazgo("DPL_COMISION", "ERROR", sitio(b, a),
                              f"Plan de labor {b.rotulo}: «{'; '.join(b.comisiones.nombres)}»; el Despacho {a.rotulo} dice "
                              f"«{'; '.join(a.comisiones.nombres)}»"))
        if a.objeto != b.objeto:
            r = difflib.SequenceMatcher(None, a.objeto, b.objeto, autojunk=False).ratio()
            da, db = _diferencia(a.objeto, b.objeto)
            H.append(Hallazgo("DPL_TEXTO", "AVISO" if r >= UMBRAL_ERRATA else "REVISAR", sitio(b, a),
                              f"Plan de labor {b.rotulo} y Despacho {a.rotulo} ({', '.join(b.expedientes)}): "
                              f"«…{db}…» / «…{da}…»"))
    return H


# ─────────────────────────────────────────────────────────────────────────────────────────
# 3. La pieza completa
# ─────────────────────────────────────────────────────────────────────────────────────────

RE_CABECERA = re.compile(r"^\s*DICTAMEN\s+DE\s+(?:LA\s+)?COMISI[OÓ]N\b", re.I)
RE_CAMARA = re.compile(r"^\s*C[AÁ]MARA\s+DE\s+REPRESENTANTES\s*:?", re.I)
# "La COMISIÓN de … ha considerado" (también "a considerado", "ha consederado", "ha con Expediente")
RE_COMISION_PIEZA = re.compile(r"COMISI[OÓ]N(?:ES)?\s+(?P<c>.+?)\s*,?\s+(?:ha|han|a)\s", re.I)
RE_TIPO_CUERPO = re.compile(r"proyectos?\s+de\s+(?P<t>ley|resoluci[oó]n|declaraci[oó]n|comunicaci[oó]n)\b", re.I)
RE_PRESENTADO = re.compile(r"presentados?\s+por\s+(?:el|la|los|las)\s+(?:se[ñn]or(?:a|es|as)?\s+)?diputad[oa]s?\s+"
                           r"(?P<a>.+?)(?=,?\s+y\s*,?\s+por\s+las|,?\s+y\s+atento|,?\s+aconseja|,\s*(?:[a-záéíóú]+(?:ando|endo|iendo)"
                           r"|para\s+que|por\s+el\s+cual|por\s+la\s+cual)\b|$)", re.I)
RE_PROYECTO = re.compile(r"^\s*PROYECTO\s+DE\s+(?P<t>\S.*?)\s*:?\s*$", re.I)
RE_SALA = re.compile(r"^\s*Sala\s+de\s+(?:la\s+)?Comisi[oó]n", re.I)
RE_SALA_FECHA = re.compile(r"Posadas\W*(?P<d>\d{1,2})\s*[.°º]*\s*(?:de\s+)?(?P<m>[a-záéíóú]+)\s*(?:de\s*)?\.?\s*(?P<a>\d{4})\b", re.I)
RE_NUMERO = re.compile(r"^\s*Dictamen\s+N\s*[.°º]", re.I)
RE_NUMERO_COMPLETO = re.compile(r"^\s*Dictamen\s+N\s*\.?\s*[°º]?\s*\.?\s*(?P<n>\d{1,4})\s*(?:[-–]\s*)?"
                                r"(?:(?P<a1>\d{4}|\d{2})\s*/\s*(?P<a2>\d{4}|\d{2}))?\s*\.?\s*$", re.I)
RE_FIRMA = re.compile(r"^\s*Dip(?:\.|utad[oa])\s*(?P<ap>[^,]+)", re.I)
RE_FUNDAMENTOS = re.compile(r"^\s*FUNDAMENTOS?\b", re.I)
RE_VER = re.compile(r"^\s*\*\s*Ver\b", re.I)
UMBRAL_APELLIDO = 0.8       # "Passalaqua" / "Passalacqua": el mismo apellido mal escrito
RE_SIN_ESPACIOS = re.compile(r"[\s°º.]")


@dataclass
class Pieza:
    i: int                              # "DICTAMEN DE COMISIÓN"
    fin: int                            # primer párrafo que ya no es de la pieza
    cuerpo_i: int | None
    cuerpo: str
    comisiones: Comisiones
    expedientes: list[str]
    tipo_cuerpo: str                    # "proyecto de declaración presentado por …"
    autores: str
    aconsejado: tuple[int, str] | None  # ("PROYECTO DE …" del texto aconsejado: párrafo, lo que sigue a "DE")
    sala: tuple[int, str] | None        # (párrafo, fecha ISO o "")
    numero: tuple[int, str] | None      # (párrafo, texto)
    original: tuple[int, str] | None    # "PROYECTO DE …" del texto original
    firmas: list[tuple[int, str]]       # (párrafo, apellido) de "Dip. Apellido, Nombre"
    remision: tuple[int, tuple | None] | None
    en_debate: bool = False             # leída en el recinto (antes del cierre de la sesión)

    @property
    def leida(self):
        """Leída en el recinto sin la sala ni el número: es la lectura del texto, no la pieza."""
        return self.en_debate and self.sala is None and self.numero is None

    @property
    def tipo_aconsejado(self):
        return _tipo(self.aconsejado[1]) if self.aconsejado else ""

    @property
    def tipo_original(self):
        return _tipo(self.original[1]) if self.original else ""


def _tipo(t: str) -> str:
    return TIPOS.get(norm(t).split(" ")[0].strip(":.") if t.strip() else "", "")


def _fecha(t: str) -> str:
    m = RE_SALA_FECHA.search(t)
    if not m:
        return ""
    mes = sin_acentos(m["m"]).lower()
    if mes not in MESES or not 1 <= int(m["d"]) <= 31:
        return ""
    return f"{int(m['a']):04d}-{MESES.index(mes) + 1:02d}-{int(m['d']):02d}"


def periodo(fecha: str) -> str:
    """Período legislativo de una fecha ISO: empieza el 1 de mayo ("2025-09-30" → "2025/26")."""
    a, m = int(fecha[:4]), int(fecha[5:7])
    a = a if m >= 5 else a - 1
    return f"{a}/{(a + 1) % 100:02d}"


def piezas(ps: list[Parrafo], fin_debate: int | None = None, limite: int | None = None,
           cortes: list[int] | None = None) -> list[Pieza]:
    """
    Las piezas "DICTAMEN DE COMISIÓN" de un documento. Cada una termina en la siguiente, en un corte
    (los encabezados de los puntos del diario) o en el límite (el Boletín o el Apéndice del diario).
    """
    ps = [p for p in ps if not p.es_indice and (limite is None or p.i < limite)]
    cab = [k for k, p in enumerate(ps) if RE_CABECERA.match(p.texto) and len(p.texto) < 60]
    cortes = sorted(cortes or [])
    P = []
    for j, k in enumerate(cab):
        fin_k = cab[j + 1] if j + 1 < len(cab) else len(ps)
        corte = next((c for c in cortes if c > ps[k].i), None)
        seg = [p for p in ps[k:fin_k] if corte is None or p.i < corte]
        # El cuerpo: lo que sigue a "CÁMARA DE REPRESENTANTES:" hasta el primer "PROYECTO DE"
        cuerpo_ps = []
        for p in seg[1:6]:
            if RE_PROYECTO.match(p.texto) or norm(p.texto).startswith("la camara de representantes de la provincia"):
                break
            cuerpo_ps.append(p)
        cuerpo = " ".join(RE_CAMARA.sub("", p.texto, count=1) if q == 0 else p.texto for q, p in enumerate(cuerpo_ps)).strip()
        cuerpo_i = next((p.i for p in cuerpo_ps if not RE_CAMARA.fullmatch(p.texto.strip())), cuerpo_ps[0].i if cuerpo_ps else None)
        mc = RE_COMISION_PIEZA.search(cuerpo)
        resto = cuerpo[mc.end():] if mc else cuerpo
        mt, ma = RE_TIPO_CUERPO.search(resto), RE_PRESENTADO.search(resto)
        sala_k = next((q for q, p in enumerate(seg) if RE_SALA.match(p.texto)), None)
        num_k = next((q for q, p in enumerate(seg) if RE_NUMERO.match(p.texto) and (sala_k is None or q > sala_k)), None)
        tope = sala_k if sala_k is not None else (num_k if num_k is not None else len(seg))
        acons = next(((p.i, RE_PROYECTO.match(p.texto)["t"]) for p in seg[1:tope] if RE_PROYECTO.match(p.texto)), None)
        desde = max(x for x in (sala_k, num_k, 0) if x is not None)
        orig = next(((p.i, RE_PROYECTO.match(p.texto)["t"]) for p in seg[desde + 1:] if RE_PROYECTO.match(p.texto)), None) if desde else None
        fund = next((q for q, p in enumerate(seg) if q > desde and RE_FUNDAMENTOS.match(p.texto)), len(seg))
        firmas = [(p.i, RE_FIRMA.match(p.texto)["ap"].strip(" .")) for p in seg[desde + 1:fund] if desde and RE_FIRMA.match(p.texto)]
        ver = next(((p.i, clave_sancion(p.texto)) for p in seg if RE_VER.match(p.texto)), None)
        P.append(Pieza(
            ps[k].i, seg[-1].i + 1, cuerpo_i, cuerpo, comisiones(mc["c"] if mc else "", ""),
            expedientes(resto.split("presentado")[0]), TIPOS.get(norm(mt["t"]), "") if mt else "",
            ma["a"].strip(" ,.") if ma else "", acons,
            (seg[sala_k].i, _fecha(seg[sala_k].texto)) if sala_k is not None else None,
            (seg[num_k].i, seg[num_k].texto.strip()) if num_k is not None else None,
            orig, firmas, ver, fin_debate is not None and ps[k].i < fin_debate))
        # Con la fecha de la sala, la comisión se vuelve a leer: los nombres viejos valen antes de 2022/23
        if P[-1].sala and P[-1].sala[1] and mc:
            P[-1].comisiones = comisiones(mc["c"], P[-1].sala[1])
    return P


def _clave_comision(x: Pieza) -> str:
    return "; ".join(x.comisiones.nombres) or norm(x.comisiones.texto)


def controlar_piezas(P: list[Pieza], fecha_sesion: str = "", padron=None) -> list[Hallazgo]:
    H = []
    add = lambda *a: H.append(Hallazgo(*a))
    numerados = defaultdict(list)
    tipo_raro = defaultdict(list)
    for x in P:
        i = x.cuerpo_i if x.cuerpo_i is not None else x.i
        exps = ", ".join(x.expedientes) or "sin expediente"
        donde = f"Dictamen ({exps})"
        if h := _hallazgo_comision(x.comisiones, "DICT_COMISION", i, donde):
            H.append(h)
        if x.leida:
            continue
        # Sala de Comisión: está, tiene fecha, y la fecha no es posterior a la sesión
        if x.sala is None:
            add("DICT_SALA", "REVISAR", i, f"{donde}: falta «Sala de Comisión, Posadas, <fecha>»: el texto aconsejado no tiene cierre")
        elif not x.sala[1]:
            add("DICT_SALA_FECHA", "AVISO", x.sala[0], f"{donde}: no se lee la fecha de la Sala de Comisión")
        elif fecha_sesion and x.sala[1] > fecha_sesion:
            add("DICT_FECHA", "ERROR", x.sala[0], f"{donde}: firmado el {x.sala[1]}, después de la sesión ({fecha_sesion})")
        # Número: "Dictamen N.º 212-2025/26", del período de la fecha de la sala
        if x.numero is None:
            add("DICT_NUMERO", "REVISAR", x.sala[0] if x.sala else i, f"{donde}: falta «Dictamen N.º …» después de la Sala de Comisión")
        else:
            m = RE_NUMERO_COMPLETO.match(x.numero[1])
            if not m or not m["a1"]:
                add("DICT_NUMERO_FORMATO", "AVISO", x.numero[0], f"{donde}: «{x.numero[1]}» no es «Dictamen N.º <número>-<período>» "
                    "(¿número o período incompletos?)")
            else:
                a1, a2 = m["a1"], m["a2"]
                a1 = a1 if len(a1) == 4 else f"20{a1}"
                per = f"{a1}/{a2[-2:]}"
                if (int(a1) + 1) % 100 != int(a2[-2:]):
                    add("DICT_NUMERO_FORMATO", "AVISO", x.numero[0], f"{donde}: «{x.numero[1]}»: el período {m['a1']}/{a2} no existe")
                elif len(m["a1"]) == 2:
                    add("DICT_NUMERO_FORMATO", "AVISO", x.numero[0], f"{donde}: «{x.numero[1]}»: el período va con el año completo ({per})")
                elif x.sala and x.sala[1] and per != periodo(x.sala[1]):
                    add("DICT_PERIODO", "ERROR", x.numero[0], f"{donde}: «{x.numero[1]}» y la Sala de Comisión es del {x.sala[1]} "
                        f"(período {periodo(x.sala[1])})")
                else:
                    numerados[(_clave_comision(x), int(m["n"]), per)].append(x)
        # Tipo: el encabezado del texto aconsejado, el del original, el que dice el cuerpo y la sanción
        if x.aconsejado and not x.tipo_aconsejado:
            tipo_raro[x.aconsejado[1].strip()].append(x)
        if x.tipo_cuerpo and x.tipo_original and x.tipo_cuerpo != x.tipo_original:
            add("DICT_TIPO_ORIGINAL", "REVISAR", x.original[0], f"{donde}: el cuerpo dice «proyecto de {NOMBRE_TIPO[x.tipo_cuerpo]}» "
                f"y el texto original es un PROYECTO DE {x.original[1].upper()}")
        if x.remision and x.remision[1] and x.tipo_aconsejado:
            ts = TIPO_DE_CLAVE.get(x.remision[1][0], "")
            if ts and ts != x.tipo_aconsejado:
                add("DICT_TIPO_SANCION", "REVISAR", x.remision[0], f"{donde}: la comisión aconseja un PROYECTO DE "
                    f"{x.aconsejado[1].upper()} y la remisión es a {texto_clave(x.remision[1])}")
        # Autor: el que nombra el cuerpo firma el texto original
        if x.autores and x.firmas:
            h = _autor(x, donde, padron)
            if h:
                H.append(h)
    for texto, xs in tipo_raro.items():
        if len(xs) >= 5:
            add("DICT_TIPO", "REVISAR", xs[0].aconsejado[0], f"{len(xs)} dictámenes con el texto aconsejado encabezado "
                f"«PROYECTO DE {texto}» (el primero: {', '.join(xs[0].expedientes)})")
        else:
            for x in xs:
                add("DICT_TIPO", "REVISAR", x.aconsejado[0], f"Dictamen ({', '.join(x.expedientes)}): el texto aconsejado "
                    f"dice «PROYECTO DE {texto}»")
    for (com, n, per), xs in numerados.items():
        vistos = [tuple(xs[0].expedientes)]
        for x in xs[1:]:
            if tuple(x.expedientes) not in vistos:
                vistos.append(tuple(x.expedientes))
                add("DICT_NUMERO_REPETIDO", "REVISAR", x.numero[0], f"Dictamen N.º {n}-{per} de {com or 'la comisión'} "
                    f"en dos expedientes distintos: {', '.join(xs[0].expedientes)} y {', '.join(x.expedientes)}")
    # La misma pieza dos veces (15-06-2023: once puntos con la pieza de otros once)
    por_expediente = defaultdict(list)
    for x in P:
        if x.expedientes and not x.leida:
            por_expediente[tuple(x.expedientes)].append(x)
    for exps, xs in por_expediente.items():
        for x in xs[1:]:
            copia = (x.numero and xs[0].numero and RE_SIN_ESPACIOS.sub("", x.numero[1]).rstrip(".")
                     == RE_SIN_ESPACIOS.sub("", xs[0].numero[1]).rstrip(".") and _clave_comision(x) == _clave_comision(xs[0]))
            add("DICT_DUPLICADO", "ERROR" if copia else "REVISAR", x.cuerpo_i if x.cuerpo_i is not None else x.i,
                f"Dictamen ({', '.join(exps)}): la pieza ya está en el p.{xs[0].i}"
                + (" (la misma, con el mismo número)" if copia else
                   f" ({xs[0].numero[1] if xs[0].numero else 'sin número'} / {x.numero[1] if x.numero else 'sin número'})")
                + ": ¿un punto con el dictamen de otro?")
    return H


def _autor(x: Pieza, donde: str, padron) -> Hallazgo | None:
    """El cuerpo dice "presentado por el diputado X" y el original lo firma "Dip. X, Nombre"."""
    autores = " ".join(_plano(x.autores))
    apellidos = [(i, " ".join(_plano(a))) for i, a in x.firmas]
    # "Dip. Cáceres, Felicia Mabel" y también "Dip. Duarte Isidro Javier." (sin coma: nombre y apellido juntos)
    if any(a and (set(a.split()) <= set(autores.split()) or a.split()[0] in autores.split()) for _, a in apellidos):
        return None
    # "Jorge MartínCesino": el apellido está, pegado al nombre
    pegado = next(((i, a) for i, a in apellidos if a and a.replace(" ", "") in autores.replace(" ", "")), None)
    if pegado:
        return Hallazgo("DICT_AUTOR", "AVISO", pegado[0], f"{donde}: en el cuerpo, «{x.autores}»: falta un espacio "
                        f"antes de «{pegado[1]}»")
    palabras = autores.split()
    mejor = (0, "", "", None)
    for i, a in apellidos:
        n = len(a.split())
        for k in range(len(palabras) - n + 1):
            cand = " ".join(palabras[k:k + n])
            r = difflib.SequenceMatcher(None, a, cand).ratio()
            if r > mejor[0]:
                mejor = (r, cand, a, i)
    r, en_cuerpo, firma, i = mejor
    if r >= UMBRAL_APELLIDO:
        cual = ""
        if padron:
            en_padron = {" ".join(_plano(m.apellido)) for m in padron}
            bien = [s for s in (firma, en_cuerpo) if s in en_padron]
            if len(bien) == 1:
                cual = f" (el del padrón es «{bien[0]}»)"
        return Hallazgo("DICT_AUTOR", "AVISO", i, f"{donde}: el apellido del autor está escrito distinto en el cuerpo "
                        f"(«{en_cuerpo}») y en la firma («{firma}»){cual}")
    return Hallazgo("DICT_AUTOR", "REVISAR", x.firmas[0][0], f"{donde}: el cuerpo dice presentado por «{x.autores}» y el "
                    f"texto original lo firma {', '.join('Dip. ' + a for _, a in x.firmas)}")


# ─────────────────────────────────────────────────────────────────────────────────────────
# Catálogo, documento suelto y registro
# ─────────────────────────────────────────────────────────────────────────────────────────

CATALOGO_PIEZA = {
    "DICT_COMISION": "La comisión que dictamina no tiene el nombre del Reglamento (art. 47), o no se lee.",
    "DICT_SALA": "Falta «Sala de Comisión, Posadas, <fecha>», el cierre del texto aconsejado.",
    "DICT_SALA_FECHA": "No se lee la fecha de la Sala de Comisión.",
    "DICT_FECHA": "El dictamen está firmado después de la sesión.",
    "DICT_NUMERO": "Falta «Dictamen N.º <número>-<período>» después de la Sala de Comisión.",
    "DICT_NUMERO_FORMATO": "El número del dictamen está incompleto o mal escrito (período abreviado, cortado o imposible).",
    "DICT_PERIODO": "El período del número del dictamen no es el de la fecha de la Sala de Comisión.",
    "DICT_NUMERO_REPETIDO": "Dos dictámenes de la misma comisión con el mismo número y período, en expedientes distintos.",
    "DICT_DUPLICADO": "La pieza del mismo dictamen está dos veces en el documento (típico: un punto con el dictamen de otro).",
    "DICT_TIPO": "El texto aconsejado está encabezado con un tipo que no existe («PROYECTO DE CIÓN»).",
    "DICT_TIPO_ORIGINAL": "El cuerpo dice un tipo de proyecto y el texto original del autor es de otro.",
    "DICT_TIPO_SANCION": "La comisión aconseja un tipo de proyecto y la remisión es a una sanción de otro tipo.",
    "DICT_AUTOR": "El autor que nombra el cuerpo no es el que firma el texto original (o su apellido está escrito distinto).",
}


def catalogo_lista(prefijo: str, lista: str) -> dict[str, str]:
    return {
        f"{prefijo}_DICTAMEN_INICIO": f"Un dictamen del {lista} no empieza «Dictamen de la Comisión de …».",
        f"{prefijo}_DICTAMEN_COMISION": f"La comisión de un dictamen del {lista} no tiene el nombre del Reglamento (art. 47).",
        f"{prefijo}_DICTAMEN_EXPEDIENTE": f"Un dictamen del {lista} no dice su expediente.",
        f"{prefijo}_DICTAMEN_CANTIDAD": f"Un dictamen de archivo del {lista} anuncia una cantidad de expedientes y lista otra.",
        f"{prefijo}_DICTAMEN_SIN_NUMERO": f"Un dictamen del {lista} no tiene número.",
    }


CATALOGO_CRUCE = {
    "DPL_FALTA": "Un dictamen del Despacho de Comisión (orden del día) no está en el plan de labor de la sesión.",
    "DPL_AGREGADO": "Un dictamen del plan de labor no está en el Despacho de Comisión del Boletín de la sesión.",
    "DPL_EXPEDIENTE": "El mismo dictamen tiene un expediente en el plan de labor y otro en el Despacho de Comisión.",
    "DPL_COMISION": "El mismo dictamen es de una comisión en el plan de labor y de otra en el Despacho de Comisión.",
    "DPL_TEXTO": "El texto del dictamen cambió entre el Despacho de Comisión y el plan de labor (sin contar autores y expedientes).",
}

CATALOGO = {**CATALOGO_PIEZA}


@dataclass
class Dictamenes:
    parrafos: list[Parrafo]
    piezas: list[Pieza]


def reconocer(ps: list[Parrafo]) -> float:
    """
    Un dictamen suelto: empieza "DICTAMEN DE COMISIÓN" / "CÁMARA DE REPRESENTANTES:" y cierra con la Sala de
    Comisión. Si trae el debate o el Boletín, es un diario (que tiene los dictámenes adentro).
    """
    from . import boletin
    from .diario import RE_ORADOR, es_apertura
    textos = [p.texto for p in ps if not p.es_indice and p.texto.strip()]
    if not textos:
        return 0.0
    puntaje = (0.5 * any(RE_CABECERA.match(t) for t in textos[:3])
               + 0.2 * any(RE_CAMARA.match(t) for t in textos[:4])
               + 0.2 * any(RE_SALA.match(t) for t in textos)
               + 0.1 * any(RE_NUMERO.match(t) for t in textos))
    otro = (any(es_apertura(t) for t in textos) or sum(1 for t in textos if RE_ORADOR.match(t)) >= 5
            or any(boletin.RE_TITULO.match(t) for t in textos))
    return round(min(puntaje, 0.3) if otro else puntaje, 2)


def resumen(d: Dictamenes) -> str:
    P = d.piezas
    exps = sum(len(x.expedientes) for x in P)
    return f"  contenido : {len(P)} dictamen(es) · {exps} expediente(s) · {sum(1 for x in P if x.numero)} con número"


def revisar(ps: list[Parrafo], padron=None) -> registro.Revision:
    d = Dictamenes(ps, piezas(ps))
    return registro.Revision(TIPO, d, controlar_piezas(d.piezas, "", padron), resumen(d))


TIPO = registro.registrar(registro.TipoDocumento("dictamen", "Dictamen de comisión", reconocer, revisar, CATALOGO))
