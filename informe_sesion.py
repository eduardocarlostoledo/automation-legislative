#!/usr/bin/env python
"""
Informe de Sesion de la Direccion de Asuntos Parlamentarios y su cruce con el Diario de Sesion.

El informe es un PDF con una tabla de tres columnas, una fila por cada cosa sancionada:

    EXPEDIENTE(S) + AUTORES [+ SOBRE TABLAS] | TEMA ("Declarando su beneplácito…") | SANCIÓN
    D-71177/26 SCHIERSE, GÖORING, …          | Declarando su beneplácito por …      | C.R./D. S/T. 79-2026/27
    D-59246/22 … D-62241/23 … D-62680/23     | Creando el Programa Provincial …      | LEY XVII - N.° 219
    PUNTOS IV AL VIII DEL PLAN DE LABOR      | Remitiendo al Archivo …               | C.R./R. 30-2026/27

Es la lista OFICIAL de lo que se sancionó, hecha por otra oficina. Por eso sirve de control
externo del Diario: cada fila tiene que estar en el Apendice, con una remision "*Ver …" en el
punto del debate que trata ESE expediente, y con el mismo tema.

Se publica en la intranet: http://www.parlamentario.crm/expedientes/informe_sesiones/<N>.pdf
(402 = XV Ordinaria del 17-09-2026; los numeros son correlativos).

Requiere pdfplumber (pip install pdfplumber).

Uso:
    python informe_sesion.py 402                          # lee y lista el informe
    python informe_sesion.py informe.pdf DIARIO.docx      # cruza informe y diario
    python estructura_diario.py DIARIO.docx --informe 402 # todos los controles + el cruce
"""

from __future__ import annotations

import io
import re
import sys
import urllib.request
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import estructura_diario as ed
from estructura_diario import Hallazgo, norm

URL_INFORMES = "http://www.parlamentario.crm/expedientes/informe_sesiones/{n}.pdf"

# Encabezado: "LIV PERÍODO LEGISLATIVO" / "XV SESIÓN ORDINARIA - DÍA 17 DE SEPTIEMBRE DE 2026"
# (a veces sin espacio: "DÍA 17DE SEPTIEMBRE")
RE_ENC_PERIODO = re.compile(r"(?P<num>[IVXLC]+)\s+PER[ÍI]ODO\s+LEGISLATIVO", re.I)
RE_ENC_SESION = re.compile(
    r"(?P<num>[IVXLC]+)\s+SESI[ÓO]N\s+(?P<clase>[A-ZÁÉÍÓÚ]+(?:\s+[A-ZÁÉÍÓÚ]+)?)\s*[-–]\s*D[ÍI]A\s+(?P<d>\d{1,2})\s*DE\s+"
    r"(?P<m>[A-ZÁÉÍÓÚ]+)\s+DE\s+(?P<a>\d{4})", re.I)
RE_SOBRE_TABLAS = re.compile(r"^\s*SOBRE\s+TABLAS\s*$", re.I)
# "D-70952/26", y tambien "PP 3005/26" (Parlamento de la Mujer, 18-06-2026)
RE_EXPTE_CELDA = re.compile(r"^\s*(?P<letra>[A-Z]{1,3})\s*[-–]?\s*(?P<num>\d{3,6})\s*/\s*(?P<anio>\d{2})\s*$")

# Naturaleza de una declaracion: lo que se declara. Cambiarla ("De Interés Provincial" por
# "Su beneplácito") cambia lo sancionado: 25-09-2025, D. 1061, 1062 y 1069.
NATURALEZAS = [
    ("interés provincial", re.compile(r"inter[eé]s\s+provincial", re.I)),
    ("beneplácito", re.compile(r"benepl[aá]cito", re.I)),
    ("repudio", re.compile(r"repudio", re.I)),
    ("preocupación", re.compile(r"preocupaci[oó]n", re.I)),
    ("reconocimiento", re.compile(r"reconocimiento", re.I)),
    ("homenaje", re.compile(r"homenaje", re.I)),
    ("adhesión", re.compile(r"adhesi[oó]n", re.I)),
]
# El encabezado de lo declarado termina donde empieza el objeto: "Declarando su beneplácito y
# reconocimiento | al doctor…", "Declarando de Interés Provincial | el agasajo y reconocimiento…"
RE_FIN_ENCABEZADO = re.compile(r"\s(?:por|al|a|ante|el|la|las|los|del|con|en|hacia|para)\s", re.I)
RE_ARTICULO_DECLARA = re.compile(r"^\s*(?:PRIMERO|SEGUNDO|TERCERO|CUARTO|QUINTO|SEXTO)\s*[:.\-–]+\s*(?P<resto>.*)", re.I)

UMBRAL_TEMA = 0.45          # debajo: el tema del informe no se reconoce en la sancion (REVISAR)

_VACIAS = set("""de del la las el los y o en por para con a al que se su sus un una uno este esta
    estos estas dicho dicha como sobre desde hasta entre ante cada ser sera fue sido marco
    declarando creando instituyendo aprobando remitiendo provincia provincial ciudad localidad
    misiones realizara realizo realizado realizada celebrarse celebrado celebrada
    conmemora conmemoro septiembre octubre agosto noviembre diciembre enero febrero marzo abril
    mayo junio julio anos ano dias dia""".split())


# ─────────────────────────────────────────────────────────────────────────────────────────
# Lectura
# ─────────────────────────────────────────────────────────────────────────────────────────

@dataclass
class FilaInforme:
    pagina: int
    expedientes: list[str]              # ["D-70870/26", "D-70969/26"]
    autores: str                        # "BENÍTEZ y PASTORI / LEMES, BENÍTEZ, …" tal como viene
    sobre_tablas: bool
    tema: str
    sancion: str                        # "C.R./D. S/T. 79-2026/27" tal como viene
    clave: tuple | None                 # la misma clave que el Apendice del Diario
    referencia: str = ""                # filas sin expediente: "PUNTOS IV AL VIII DEL PLAN DE LABOR"


@dataclass
class Informe:
    periodo_num: int | None = None
    sesion_num: int | None = None
    sesion_clase: str = ""
    fecha: str = ""                     # ISO
    filas: list[FilaInforme] = field(default_factory=list)
    origen: str = ""


def obtener_pdf(origen) -> tuple[bytes, str]:
    """Bytes del PDF desde bytes, ruta, URL o numero de informe ('402'). Devuelve (pdf, origen)."""
    if isinstance(origen, (bytes, bytearray)):
        return bytes(origen), "archivo subido"
    s = str(origen).strip()
    if s.isdigit():
        s = URL_INFORMES.format(n=s)
    if re.match(r"^https?://", s, re.I):
        with urllib.request.urlopen(s, timeout=30) as r:
            datos = r.read()
    else:
        datos = Path(s).read_bytes()
    if not datos.startswith(b"%PDF"):
        raise ValueError(f"{s} no es un PDF (¿número de informe inexistente?)")
    return datos, s


def _unir(lineas):
    """Lineas de una celda -> texto corrido. 'Mis-' + 'iones' se une sin espacio."""
    t = ""
    for ln in (x.strip() for x in lineas):
        if not ln:
            continue
        if t.endswith("-") and ln[:1].islower():
            t = t[:-1] + ln
        else:
            t = f"{t} {ln}" if t else ln
    return t


def leer_informe(origen) -> Informe:
    import pdfplumber                   # solo lo necesita el informe, no el resto del revisor

    datos, desde = obtener_pdf(origen)
    inf = Informe(origen=desde)
    with pdfplumber.open(io.BytesIO(datos)) as pdf:
        texto = pdf.pages[0].extract_text() or ""
        if m := RE_ENC_PERIODO.search(texto):
            inf.periodo_num = ed.romano(m["num"])
        if m := RE_ENC_SESION.search(texto):
            inf.sesion_num, inf.sesion_clase = ed.romano(m["num"]), m["clase"].capitalize()
            if mes := ed._mes(m["m"]):
                inf.fecha = f"{int(m['a']):04d}-{mes:02d}-{int(m['d']):02d}"

        for n_pag, pagina in enumerate(pdf.pages, 1):
            for tabla in pagina.extract_tables():
                for fila in tabla:
                    # Hay paginas con una cuarta columna vacia (04-06-2026): la sancion es la
                    # ultima celda, el tema lo que queda en el medio.
                    celdas = [(c or "") for c in fila]
                    celdas += [""] * (3 - len(celdas))
                    izq, sancion = celdas[0], celdas[-1].strip()
                    tema = "\n".join(c for c in celdas[1:-1] if c.strip())
                    if not (izq.strip() or tema.strip() or sancion):
                        continue                    # fila separadora vacia
                    lineas = [x.strip() for x in izq.split("\n") if x.strip()]
                    exps = [ed.expte(m["letra"], m["num"], m["anio"]) for x in lineas if (m := RE_EXPTE_CELDA.match(x))]
                    otras = [x for x in lineas if not RE_EXPTE_CELDA.match(x)]
                    st = any(RE_SOBRE_TABLAS.match(x) for x in otras)
                    otras = [x for x in otras if not RE_SOBRE_TABLAS.match(x)]
                    # Fila partida por el salto de pagina: la sancion solo esta en la primera
                    # parte, y una fila nueva empieza siempre con su expediente. Sin sancion y
                    # empezando con un autor (KURTZ, KOCH y / FONSECA; ARNHOLD / D-69639/26 …) o
                    # sin tema (una ley con 12 expedientes, 18-06-2026), continua la anterior.
                    empieza_expte = bool(lineas) and bool(RE_EXPTE_CELDA.match(lineas[0]))
                    if not sancion and (not empieza_expte or not tema.strip()) and inf.filas:
                        prev = inf.filas[-1]
                        prev.expedientes += [e for e in exps if e not in prev.expedientes]
                        prev.autores = _unir([prev.autores] + otras)
                        prev.tema = _unir([prev.tema] + tema.split("\n"))
                        prev.sobre_tablas |= st
                        continue
                    inf.filas.append(FilaInforme(
                        n_pag, exps, _unir(otras) if exps else "", st, _unir(tema.split("\n")),
                        " ".join(sancion.split()), ed._clave(sancion), "" if exps else _unir(otras)))
    return inf


# ─────────────────────────────────────────────────────────────────────────────────────────
# Cruce con el Diario
# ─────────────────────────────────────────────────────────────────────────────────────────

def remision(clave):
    """Texto de la remision que corresponde a una sancion, para pegar en el Diario."""
    if not clave:
        return ""
    if clave[0] == "LEY":
        return f"*Ver Ley {clave[1]} - N.° {clave[2]}, en Apéndice"
    tipo = {"D": "Declaración", "R": "Resolución", "C": "Comunicación",
            "C.L.P.R": "Resolución"}[clave[0]]
    st = " S/T." if clave[1] else ""
    return f"*Ver {tipo} C.R./{clave[0]}.{st} {clave[2]}-{clave[3]}, en Apéndice"


def _palabras(texto):
    return {w for w in re.sub(r"[^a-z0-9 ]", " ", norm(texto)).split() if len(w) > 2 and w not in _VACIAS}


def _naturalezas(texto):
    """Lo que se declara, del encabezado de la frase: {'beneplácito', 'reconocimiento'}."""
    t = re.sub(r"^\s*declarando\s+", "", texto, flags=re.I)
    t = re.sub(r"^(?:de|su|sus)\s+", "", t, flags=re.I)
    m = RE_FIN_ENCABEZADO.search(t, 1)
    cabeza = t[:m.start()] if m else t[:60]
    return {nombre for nombre, rx in NATURALEZAS if rx.search(cabeza)}


@dataclass
class Cruce:                            # una fila del informe frente al Diario
    fila: FilaInforme
    sancion: ed.Sancion | None = None   # en el Apendice
    remisiones: list = field(default_factory=list)   # [(Referencia, encabezado Punto, {expedientes del bloque})]
    menciones: dict = field(default_factory=dict)    # expediente -> primer parrafo del cuerpo que lo nombra
    similitud: float | None = None      # tema del informe vs texto sancionado
    naturalezas_informe: set = field(default_factory=set)
    naturalezas_sancion: set = field(default_factory=set)
    problemas: list = field(default_factory=list)    # codigos INF_* de esta fila

    @property
    def estado(self):
        if not self.problemas:
            return "OK"
        return "ERROR" if any(g == "ERROR" for g, _ in self.problemas) else "REVISAR"


def _encabezados(d):
    """Puntos y subpuntos ordenados por parrafo: el bloque de una remision es el ultimo."""
    return sorted([p for p in d.puntos] + [s for p in d.puntos for s in p.subpuntos], key=lambda x: x.i)


def _bloque(d, encabezados, i):
    enc = None
    for e in encabezados:
        if e.i > i:
            break
        enc = e
    ini = enc.i if enc else (d.apertura.i or 0)
    exps = set()
    for p in d.parrafos[ini:i + 1]:
        exps |= {ed.expte(m["letra"], m["num"], m["anio"]) for m in ed.RE_EXPEDIENTE.finditer(p.texto)}
    return enc, exps


def _texto_sancion(d, s):
    """Parrafos de una sancion del Apendice, hasta 'Dada en la Sala' o la siguiente."""
    siguientes = [x.i for x in d.sanciones if x.i > s.i]
    fin = min(siguientes) if siguientes else len(d.parrafos)
    cuerpo = []
    for p in d.parrafos[s.i + 1:fin]:
        if ed.RE_DADA_EN_LA_SALA.match(p.texto):
            break
        cuerpo.append(p.texto)
    return cuerpo


def cruzar_filas(d: ed.Diario, inf: Informe) -> list[Cruce]:
    en_apendice = {s.clave: s for s in d.sanciones}
    por_clave = defaultdict(list)
    for r in d.referencias:
        if r.clave:
            por_clave[r.clave].append(r)
            if r.clave[0] != "LEY":     # VER_PERIODO ya reporta el periodo mal escrito
                por_clave[r.clave[:3]].append(r)
    encabezados = _encabezados(d)

    # Donde nombra el cuerpo (debate + textos aprobados) cada expediente
    fin_cuerpo = d.inicio_boletin or d.inicio_sanciones or len(d.parrafos)
    menciones = {}
    for p in d.parrafos[(d.apertura.i or 0):fin_cuerpo]:
        for m in ed.RE_EXPEDIENTE.finditer(p.texto):
            menciones.setdefault(ed.expte(m["letra"], m["num"], m["anio"]), p.i)

    cruces = []
    for f in inf.filas:
        c = Cruce(f)
        k = f.clave
        c.sancion = en_apendice.get(k) if k else None
        refs = (por_clave.get(k) or (por_clave.get(k[:3]) if k and k[0] != "LEY" else None) or []) if k else []
        vistos = set()
        for r in refs:
            if r.i not in vistos:
                vistos.add(r.i)
                c.remisiones.append((r, *_bloque(d, encabezados, r.i)))
        c.menciones = {e: menciones[e] for e in f.expedientes if e in menciones}
        c.naturalezas_informe = _naturalezas(f.tema)
        if c.sancion:
            cuerpo = _texto_sancion(d, c.sancion)
            tema = _palabras(f.tema)
            if tema:
                c.similitud = len(tema & _palabras(" ".join(cuerpo))) / len(tema)
            for t in cuerpo:
                if m := RE_ARTICULO_DECLARA.match(t):
                    c.naturalezas_sancion |= _naturalezas(m["resto"])
        cruces.append(c)
    return cruces


def cruzar(d: ed.Diario, inf: Informe, padron=None) -> tuple[list[Hallazgo], list[Cruce]]:
    """Hallazgos INF_* y el detalle fila por fila (para la tabla del revisor)."""
    H = []
    fecha = d.fecha_sesion()
    if inf.fecha and fecha and inf.fecha != fecha:
        # Con el informe de otra sesion todo lo demas seria ruido
        return [Hallazgo("INF_SESION", "ERROR", d.apertura.i,
                         f"El informe es de la sesión del {inf.fecha} ({inf.origen}) y el diario es del {fecha}")], []
    P = d.portada
    # El dia de apertura del periodo hay Sesion Especial y I Ordinaria: fecha igual, clase no
    if inf.sesion_num and P.sesion_num and (inf.sesion_num != P.sesion_num
                                             or norm(inf.sesion_clase) != norm(P.sesion_clase)):
        H.append(Hallazgo("INF_SESION", "REVISAR", d.apertura.i,
                          f"Informe: {ed.romano_a_texto(inf.sesion_num)} Sesión {inf.sesion_clase}; portada del diario: "
                          f"{ed.romano_a_texto(P.sesion_num)} Sesión {P.sesion_clase}"))
    if inf.periodo_num and P.periodo_num and inf.periodo_num != P.periodo_num:
        H.append(Hallazgo("INF_SESION", "REVISAR", d.apertura.i,
                          f"Informe: período {inf.periodo_num}; portada del diario: período {P.periodo_num}"))

    cruces = cruzar_filas(d, inf)
    usa_etiqueta = any(c.fila.sobre_tablas for c in cruces)
    exp_a_fila = {e: c for c in cruces for e in c.fila.expedientes}
    fmt = ed._fmt

    for c in cruces:
        f, k = c.fila, c.fila.clave
        quien = ", ".join(f.expedientes) or f.referencia[:50] or "fila sin expediente"
        add = lambda cod, grav, i, msg: (H.append(Hallazgo(cod, grav, i, msg)), c.problemas.append((grav, cod)))
        if k is None:
            add("INF_ILEGIBLE", "REVISAR", None, f"Informe p.{f.pagina}: la sanción de {quien} no se puede leer ('{f.sancion}')")
            continue
        # Hay informes que no ponen nunca la etiqueta (mayo-junio 2026): que falte solo es un
        # error si el mismo informe la usa en otras filas.
        if k[0] != "LEY" and f.sobre_tablas != bool(k[1]) and (f.sobre_tablas or usa_etiqueta):
            add("INF_TIPO", "AVISO", None, f"Informe p.{f.pagina}: {quien} {'dice' if f.sobre_tablas else 'no dice'} "
                f"SOBRE TABLAS y la sanción es {fmt(k)} (error del informe)")

        # 1. La sancion informada esta en el Apendice
        if d.sanciones and c.sancion is None:
            add("INF_SIN_SANCION", "ERROR", d.inicio_sanciones,
                f"El informe registra {fmt(k)} ({quien}) y el Apéndice no la tiene")

        # 2. La remision "*Ver" esta en el punto que trata ESE expediente
        if f.expedientes:
            buenas = [x for x in c.remisiones if x[2] & set(f.expedientes)]
            cruzadas = [x for x in c.remisiones if x[2] and not x[2] & set(f.expedientes)]
            # Mismo numero, otro año (D-66325/24 en el diario, D-66325/21 en el informe): es una
            # errata de uno de los dos, no una remision cruzada.
            numero = lambda e: e.split("/")[0]
            nums = {numero(e) for e in f.expedientes}
            anio = [x for x in cruzadas if {numero(e) for e in x[2]} & nums]
            for r, enc, exps in anio:
                cual = next(e for e in sorted(exps) if numero(e) in nums)
                add("INF_EXPTE_ANIO", "REVISAR", r.i, f"{fmt(k)}: el diario dice {cual} y el informe "
                    f"{', '.join(f.expedientes)} (mismo número, otro año: errata en uno de los dos)")
            cruzadas = [x for x in cruzadas if not {numero(e) for e in x[2]} & nums]
            for r, enc, exps in cruzadas:
                otros = sorted(exps)
                # ERROR solo con prueba: el expediente del punto es de OTRA fila del informe. Si
                # no es de ninguna, puede ser una errata del numero (D-64186/24 por D-67186/25).
                dueño = next((exp_a_fila[e] for e in otros if e in exp_a_fila and exp_a_fila[e] is not c), None)
                if dueño:
                    add("INF_EXPTE_CRUZADO", "ERROR", r.i,
                        f"La remisión a {fmt(k)} está en '{_titulo(enc)}' ({', '.join(otros[:3])}), pero el informe "
                        f"asigna {fmt(k)} a {quien}; según el informe, {otros[0]} corresponde a "
                        f"{fmt(dueño.fila.clave)} — debería decir '{remision(dueño.fila.clave)}'")
                else:
                    add("INF_EXPTE_DISTINTO", "REVISAR", r.i,
                        f"La remisión a {fmt(k)} está en '{_titulo(enc)}', que nombra {', '.join(otros[:3])}; el informe "
                        f"asigna {fmt(k)} a {quien} (¿errata en el número de expediente?)")
            if not c.remisiones:
                if c.menciones:
                    e, i = min(c.menciones.items(), key=lambda x: x[1])
                    add("INF_SIN_REMISION", "REVISAR", i,
                        f"{e} se trata en el cuerpo (p.{i}) y no tiene remisión a {fmt(k)}: falta '{remision(k)}'")
                else:
                    add("INF_EXPTE_AUSENTE", "REVISAR", None,
                        f"El informe sanciona {quien} ({fmt(k)}) y el diario no nombra ese expediente ni remite a la sanción")
            elif not buenas and not cruzadas and not anio and not c.menciones:
                add("INF_EXPTE_AUSENTE", "REVISAR", c.remisiones[0][0].i,
                    f"El diario remite a {fmt(k)} pero nunca nombra {quien}, que es el expediente según el informe")
        elif not c.remisiones and d.referencias:
            add("INF_SIN_REMISION", "REVISAR", None, f"{fmt(k)} ({quien}): no hay remisión '{remision(k)}' en el diario")

        # 3. El tema del informe es lo que dice la sancion
        # Solo si no comparten NINGUNA: "beneplácito y reconocimiento" frente a "reconocimiento" esta bien
        if c.sancion and c.naturalezas_informe and c.naturalezas_sancion and k[0] == "D" \
                and not c.naturalezas_informe & c.naturalezas_sancion:
            add("INF_NATURALEZA", "ERROR", c.sancion.i,
                f"{fmt(k)}: el informe dice '{', '.join(sorted(c.naturalezas_informe))}' y la sanción declara "
                f"'{', '.join(sorted(c.naturalezas_sancion))}' — cambia lo sancionado")
        if c.similitud is not None and c.similitud < UMBRAL_TEMA:
            add("INF_TEMA", "REVISAR", c.sancion.i,
                f"{fmt(k)}: el texto sancionado no se parece al tema del informe (coinciden {c.similitud:.0%} de las "
                f"palabras): «{f.tema[:110]}…»")

    # 4. Lo que esta en el Apendice y el informe no registra
    informadas = {c.fila.clave for c in cruces if c.fila.clave}
    informadas3 = {k[:3] for k in informadas if k[0] != "LEY"}
    for s in d.sanciones:
        if s.clave not in informadas and not (s.clave[0] != "LEY" and s.clave[:3] in informadas3):
            H.append(Hallazgo("INF_NO_INFORMADA", "REVISAR", s.i,
                              f"{fmt(s.clave)} está en el Apéndice y el informe de sesión no la registra"))

    # 5. Autores del informe contra el padron (errores del informe, no del diario)
    padron = ed.cargar_padron() if padron is None else padron
    if padron:
        H += _controlar_autores(inf, padron)
    return H, cruces


def _titulo(enc):
    return f"{enc.rotulo} -{enc.titulo[:60]}" if enc else "antes del primer punto"


RE_AUTOR_SEP = re.compile(r"\s*(?:,|\by\b|/|\.\s)\s*", re.I)


def _controlar_autores(inf, padron):
    """'GÖORING', 'SOBOCZINKI', 'ZALEZAK': el informe escribe mal apellidos del padron."""
    apellidos = {norm(m.apellido) for m in padron}
    nombres = {norm(f"{m.apellido} {m.nombres.split()[0]}") for m in padron}
    conocido = lambda n: n in apellidos or n in nombres or n in ("otros", "otras")

    def partible(n):
        # Los saltos de linea de la celda se pierden: "MÉNDEZ ASÓN / VAIDER" llega como
        # "MÉNDEZ ASÓN VAIDER" (y "FIEGE / WUTZKE" es UN apellido partido). Un segmento que se
        # puede cortar en nombres conocidos esta bien.
        w = n.split()
        return any(conocido(" ".join(w[:k])) and (conocido(" ".join(w[k:])) or partible(" ".join(w[k:])))
                   for k in range(1, len(w)))

    H, vistos = [], set()
    for f in inf.filas:
        for a in RE_AUTOR_SEP.split(f.autores):
            a = re.sub(r"\((?:MC|MI|M\.C\.|M\.I\.)\)", "", a, flags=re.I).strip(" .")
            n = norm(a)
            if not n or conocido(n) or n in vistos or partible(n):
                continue
            vistos.add(n)
            cerca = ed.difflib.get_close_matches(n, apellidos | nombres, n=1, cutoff=0.75)
            if cerca:
                H.append(Hallazgo("INF_AUTOR", "AVISO", None, f"Informe p.{f.pagina}: autor '{a}' — en el padrón es "
                                  f"'{cerca[0].upper()}' (error del informe)"))
    return H


CATALOGO = {
    "INF_SESION": "El informe de sesión es de otra fecha, número de sesión o período que el diario.",
    "INF_SIN_SANCION": "El informe registra una sanción que el Apéndice del diario no tiene.",
    "INF_NO_INFORMADA": "El Apéndice tiene una sanción que el informe de sesión no registra.",
    "INF_EXPTE_DISTINTO": "La remisión está en un punto que nombra otro expediente, que no figura en el informe: probable errata del número.",
    "INF_EXPTE_ANIO":"El expediente de la remisión y el del informe tienen el mismo número y distinto año: errata en uno de los dos.",
    "INF_EXPTE_CRUZADO":"La remisión '*Ver' a una sanción está en el punto de OTRO expediente que el que dice el informe.",
    "INF_SIN_REMISION": "El expediente sancionado según el informe se trata en el diario, pero sin su '*Ver … en Apéndice'.",
    "INF_EXPTE_AUSENTE": "El informe dice que el expediente se sancionó en esta sesión y el diario no lo nombra.",
    "INF_NATURALEZA": "La declaración sancionada no declara lo mismo que el informe ('Interés Provincial' vs 'beneplácito').",
    "INF_TEMA": "El texto sancionado no se parece al tema que registra el informe.",
    "INF_TIPO": "El informe marca SOBRE TABLAS y la sanción no es S/T (o al revés): error del informe.",
    "INF_AUTOR": "Un autor del informe no coincide con el padrón (errata del informe).",
    "INF_ILEGIBLE": "No se pudo leer la sanción de una fila del informe.",
}


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    inf = leer_informe(argv[0])
    print(f"{inf.origen}: {ed.romano_a_texto(inf.sesion_num or 0)} Sesión {inf.sesion_clase} · {inf.fecha} · "
          f"período {inf.periodo_num} · {len(inf.filas)} filas")
    if len(argv) == 1:
        for f in inf.filas:
            print(f"  p.{f.pagina} {', '.join(f.expedientes) or f.referencia[:30]:32} {ed._fmt(f.clave):28} "
                  f"{'S/T ' if f.sobre_tablas else ''}{f.tema[:70]}")
        return 0
    d = ed.parsear(ed.leer_parrafos(argv[1]))
    hallazgos, _ = cruzar(d, inf)
    for h in sorted(hallazgos, key=lambda h: ("ERROR", "REVISAR", "AVISO").index(h.gravedad)):
        print("   ", h)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
