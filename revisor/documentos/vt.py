"""
Versión taquigráfica: la transcripción de la sesión que entrega la Dirección de Taquigrafía, con la
que después se arma el debate del diario (Z1 a Z3).

    REPÚBLICA ARGENTINA / CÁMARA DE REPRESENTANTES / PROVINCIA DE MISIONES
    VERSIÓN TAQUIGRÁFICA
    17 de septiembre de 2026 · 17.ma Reunión
    Presidencia: del diputado … · Secretarios … · Prosecretarios …
    Diputados presentes:        AHUMADA, Juan Alberto       (uno por párrafo)
    Diputados ausentes:         (o "Diputado ausente:")
    - En Posadas, a los diecisiete días del mes de septiembre …, dice el:      apertura
    - 1 -                       marca del punto, en su propio párrafo ("- 5 –" con guion largo también)
    Apertura de la sesión       título del punto, en 1 a 3 párrafos centrados
    Sr. Presidente (Macías).- …
    - I -  / - ii -             subpuntos en romanos, en mayúscula o minúscula
    I - Dictamen de la Comisión de …     lista de dictámenes del plan de labor
    - Era la hora 21 y 20.

Lo que comparte con el diario (portada, asistencia, apertura, oradores, cierre) lo lee el parser
del diario, y se corren los controles del diario que aplican al debate. Lo propio son los puntos con
su marca y la lista de dictámenes. Medido sobre 25 versiones taquigráficas (oct-2024 a oct-2026):
ESTRUCTURA_VT.md.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field

from .. import registro
from ..nucleo.hallazgos import Hallazgo
from ..nucleo.lectura import Parrafo
from ..nucleo.texto import norm, romano, romano_a_texto
from . import boletin
from . import diario as ed
from . import dictamen

RE_TITULO_VT = re.compile(r"VERSI[ÓO]N\s+TAQUIGR[ÁA]FICA", re.I)
# "- 1 -", "- 5 –" (25 de 1.110 marcas cierran con guion largo), "-5-", "- ii -"
RE_MARCA = re.compile(r"^\s*[-–—]\s*(?P<n>\d{1,3}|[IVXLC]{1,9})\s*[-–—]\s*$", re.I)

# Controles del diario que aplican al debate de la versión taquigráfica (no: Boletín, Apéndice,
# remisiones, índice, puntos con formato de diario)
CONTROLES_DEL_DIARIO = {
    "FECHA", "QUORUM", "ASISTENCIA_TOTAL", "ASISTENCIA_FALTA", "ASISTENCIA_AJENO", "ASISTENCIA_NOMBRE",
    "ASISTENCIA_FORMATO", "PRESENTE_Y_AUSENTE", "DIPUTADO_REPETIDO", "PRESIDENTE", "ORADOR_AUSENTE",
    "ORADOR_DESCONOCIDO", "ORADOR_FORMATO", "PALABRA_OTRO", "PALABRA_GENERO", "ZONA_APERTURA", "ZONA_CIERRE",
    "CIERRE_SIN_HORA", "HORA_CIERRE", "CIERRE_MULTIPLE",
}


@dataclass
class PuntoVT:
    i: int                              # párrafo de la marca "- 5 -"
    numero: int
    rotulo: str                         # "5", "ii"
    titulo: str                         # los párrafos que siguen a la marca, unidos
    subpuntos: list["PuntoVT"] = field(default_factory=list)


@dataclass
class VersionTaquigrafica:
    parrafos: list[Parrafo]
    diario: ed.Diario                   # lo que lee el parser del diario: portada, apertura, oradores…
    titulo: int | None                  # párrafo de "VERSIÓN TAQUIGRÁFICA"
    puntos: list[PuntoVT]
    dictamenes: list[boletin.Dictamen]


def _titulo(ps: list[Parrafo], k: int) -> str:
    """Los párrafos del título que siguen a la marca: hasta el primer orador, acotación, marca,
    dictamen ("plan de labor" sigue con la lista de dictámenes) o párrafo largo (los títulos son cortos)."""
    partes = []
    for p in ps[k + 1:k + 5]:
        if (ed.RE_ORADOR.match(p.texto) or ed.RE_ACOTACION.match(p.texto) or RE_MARCA.match(p.texto)
                or boletin.RE_DICTAMEN.match(p.texto) or len(p.texto) > 150):
            break
        partes.append(p.texto.strip())
    return " ".join(partes)


def parsear(ps: list[Parrafo]) -> VersionTaquigrafica:
    d = ed.parsear(ps)
    titulo = next((p.i for p in ps[:12] if RE_TITULO_VT.search(p.texto)), None)
    puntos, actual, dictamenes = [], None, []
    for k, p in enumerate(ps):
        if m := RE_MARCA.match(p.texto):
            n = m["n"]
            if n.isdigit():
                actual = PuntoVT(p.i, int(n), n, _titulo(ps, k))
                puntos.append(actual)
            elif romano(n.upper()) and actual:
                actual.subpuntos.append(PuntoVT(p.i, romano(n.upper()), n, _titulo(ps, k)))
        elif (md := boletin.RE_DICTAMEN.match(p.texto)) and romano(md["n"].upper()) \
                and (md["t1"] or md["t2"] or "").startswith("Dictamen"):
            dictamenes.append(boletin.Dictamen(p.i, romano(md["n"].upper()), md["n"], md["t1"] or md["t2"],
                                               bool(md["sep"])))
    return VersionTaquigrafica(ps, d, titulo, puntos, dictamenes)


def controlar(vt: VersionTaquigrafica, padron=None) -> list[Hallazgo]:
    H = [h for h in ed.controlar(vt.diario, padron) if h.codigo in CONTROLES_DEL_DIARIO]
    add = lambda *a: H.append(Hallazgo(*a))

    # Puntos: 1, 2, 3… sin huecos ni repetidos
    ultimo = 0
    for x in vt.puntos:
        if x.numero == ultimo:
            add("VT_PUNTO_REPETIDO", "ERROR", x.i, f"El punto '- {x.rotulo} -' está dos veces")
        elif x.numero != ultimo + 1:
            add("VT_PUNTO_SALTO", "ERROR", x.i, f"Después del punto {ultimo or '(inicio)'} viene el {x.numero}")
        ultimo = x.numero

    # Subpuntos: empiezan en I en cada punto y siguen I, II, III…
    fin_anterior = None                 # (punto, último romano) de la serie anterior
    for x in vt.puntos:
        ant = 0
        for s in x.subpuntos:
            if ant == 0 and s.numero != 1:
                if fin_anterior and s.numero == fin_anterior[1] + 1:
                    add("VT_SUBPUNTO_INICIO", "REVISAR", s.i,
                        f"Punto {x.numero}: su primer subpunto es '- {s.rotulo} -' y continúa la numeración del punto "
                        f"{fin_anterior[0]} (que terminó en el {romano_a_texto(fin_anterior[1])}); empieza en I")
                else:
                    add("VT_SUBPUNTO_INICIO", "REVISAR", s.i,
                        f"Punto {x.numero}: su primer subpunto es '- {s.rotulo} -': ¿falta el I?")
            elif ant and s.numero != ant + 1:
                add("VT_SUBPUNTO_SALTO", "ERROR", s.i,
                    f"Punto {x.numero}: después del subpunto {romano_a_texto(ant)} viene el '- {s.rotulo} -'")
            ant = s.numero
        if x.subpuntos:
            fin_anterior = (x.numero, x.subpuntos[-1].numero)

    # Lista de dictámenes del plan de labor (cada "I - Dictamen…" empieza una lista nueva)
    H += boletin.controlar_dictamenes(vt.dictamenes, "VT", "plan de labor", nueva_lista_en_i=True)
    H += dictamen.controlar_lista(vt.dictamenes, "VT", "plan de labor")
    return H


# ─────────────────────────────────────────────────────────────────────────────────────────
# Cruce con el diario de la misma sesión: el diario tiene que reproducir la versión taquigráfica
# ─────────────────────────────────────────────────────────────────────────────────────────
# Medido en 19 sesiones: 3.165 intervenciones idénticas (sin contar la puntuación). Las diferencias
# legítimas son convenciones de edición del diario, que no se marcan:
#   - "Sr. Presidente (X).- Pasamos a tratar el Punto I, del plan de labor." (lo agrega el diario);
#   - el presidente sigue hablando en un párrafo sin rótulo en la VT y el diario se lo pone
#     ("Recalco que estamos pasados 13 minutos…" -> "Sr. Presidente (Macías).- Recalco…");
#   - dos párrafos de la VT unidos en uno en el diario.
RE_PASAMOS = re.compile(r"Pasamos\s+a\s+(?:tratar|considerar)\s+(?:el\s+)?Punto", re.I)
UMBRAL_EDITADA = 0.6        # debajo: no es la misma intervención editada, es otra


def _plano(t):
    """Texto para comparar: sin acentos, minúsculas, sin puntuación."""
    return " ".join(re.sub(r"[^a-z0-9ñ]+", " ", norm(t)).split())


def _sin_rotulo(t):
    m = ed.RE_ORADOR.match(t) or ed.RE_ORADOR_SIN_GUION.match(t)
    return t[m.end():] if m else t


def _es_convencion(t):
    return bool(RE_PASAMOS.search(t)) and len(_plano(t)) < 90


def _persona(x):
    return f"{norm(x.apellido)}|{(norm(x.nombres).split() or [''])[0]}"


# El diario antepone el tipo al título del punto ("LEY PROGRAMA …", "COMUNICACIÓN TRANSFERENCIA …");
# la versión taquigráfica no. Se saca antes de comparar los títulos.
RE_TIPO_TITULO = re.compile(r"^(?:ley|resolucion|declaracion|comunicacion)\b\s*-?\s*")


def _titulo_plano(t):
    return RE_TIPO_TITULO.sub("", _plano(t))


def cruzar_con_diario(v: VersionTaquigrafica, d: ed.Diario) -> list[Hallazgo]:
    """Hallazgos sobre el DIARIO (sus párrafos), contra la versión taquigráfica de la misma sesión."""
    H = []
    add = lambda *a: H.append(Hallazgo(*a))
    V, Pv, Pd = v.diario, v.diario.portada, d.portada
    fv, fd = Pv.fecha or V.apertura.fecha, d.fecha_sesion()
    if fv and fd and fv != fd:
        return [Hallazgo("VTD_SESION", "ERROR", d.apertura.i,
                         f"La versión taquigráfica es de la sesión del {fv} y el diario, del {fd}: no se cruzan")]

    # Asistencia: cada diputado, en la misma lista en los dos
    estado = lambda P: {_persona(x): ("presente" if x.presente else "ausente", x) for x in P.diputados}
    ev, edi = estado(Pv), estado(Pd)
    lista = next((x.i for x in Pd.diputados), None)
    for k in sorted(set(ev) | set(edi)):
        a, b = ev.get(k, ("no figura", None)), edi.get(k, ("no figura", None))
        if a[0] != b[0]:
            x = a[1] or b[1]
            # Si sólo la VT no lo nombra (la lista de ausentes vacía, 27-08-2026), el diario puede
            # estar bien: se revisa. Presente contra ausente, o el diario que omite a alguien, es error.
            grav = "REVISAR" if a[0] == "no figura" else "ERROR"
            add("VTD_ASISTENCIA", grav, b[1].i if b[1] else lista,
                f"{x.apellido.upper()}, {x.nombres}: {a[0]} según la versión taquigráfica, {b[0]} en el diario")

    # Apertura, quórum y cierre
    A, B = V.apertura, d.apertura
    if A.hora and B.hora and A.hora != B.hora:
        add("VTD_HORA", "ERROR", B.i, f"Apertura: hora {A.hora} en la versión taquigráfica, {B.hora} en el diario")
    if A.quorum and B.quorum and A.quorum != B.quorum:
        add("VTD_QUORUM", "ERROR", B.i, f"Quórum de {A.quorum} en la versión taquigráfica, {B.quorum} en el diario")
    if V.cierre_con_hora and d.cierre_con_hora:
        cv, cd = V.parrafos[V.fin_debate].texto.strip(), d.parrafos[d.fin_debate].texto.strip()
        if _plano(cv) != _plano(cd):
            add("VTD_HORA", "ERROR", d.fin_debate, f"Cierre: «{cv}» en la versión taquigráfica, «{cd}» en el diario")

    # Puntos del debate: alineados por título
    pv = v.puntos
    pd_ = [p for p in d.puntos if d.fin_debate is None or p.i <= d.fin_debate]
    if not pd_:
        # El diario no tiene puntos "N -TÍTULO" en el debate (la reunión de la Comisión Permanente del
        # 14-11-2024 los numera como la VT, "- 2 -"): no hay con qué comparar
        pv = []
    sm = difflib.SequenceMatcher(None, [_titulo_plano(p.titulo) for p in pv], [_titulo_plano(p.titulo) for p in pd_],
                                 autojunk=False)
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == "equal":
            continue
        pares, sueltos_a = {}, []
        for a in range(a1, a2):
            # Un título vacío en la VT se empareja por el número
            cand = [(1.0 if not pv[a].titulo and pd_[b].numero == pv[a].numero
                     else difflib.SequenceMatcher(None, _titulo_plano(pv[a].titulo), _titulo_plano(pd_[b].titulo)).ratio(), b)
                    for b in range(b1, b2) if b not in pares.values()]
            r, b = max(cand, default=(0, None))
            if r >= UMBRAL_EDITADA:
                pares[a] = b
            else:
                sueltos_a.append(a)
        # Lo que queda sin emparejar con el mismo número es el mismo punto con el título reescrito
        # ("gestión para aprobación y remisión de los recursos…" -> "APROBACIÓN Y REMISIÓN… DEL FET")
        for a in list(sueltos_a):
            b = next((b for b in range(b1, b2) if b not in pares.values() and pd_[b].numero == pv[a].numero), None)
            if b is not None:
                pares[a] = b
                sueltos_a.remove(a)
        for a, b in pares.items():
            if pv[a].titulo and _titulo_plano(pv[a].titulo) != _titulo_plano(pd_[b].titulo):
                add("VTD_PUNTO_TITULO", "AVISO", pd_[b].i, f"Punto {pd_[b].numero}: «{pd_[b].titulo[:80]}» en el diario, "
                    f"«{pv[a].titulo[:80]}» en la versión taquigráfica")
        for a in sueltos_a:
            donde = pd_[b1].i if b1 < len(pd_) else (pd_[-1].i if pd_ else None)
            add("VTD_PUNTO_FALTA", "ERROR", donde, f"El punto {pv[a].numero} de la versión taquigráfica "
                f"(«{pv[a].titulo[:80]}», p.{pv[a].i}) no está en el diario")
        for b in range(b1, b2):
            if b not in pares.values():
                add("VTD_PUNTO_AGREGADO", "REVISAR", pd_[b].i,
                    f"El punto {pd_[b].numero} del diario («{pd_[b].titulo[:80]}») no está en la versión taquigráfica")

    # Intervenciones: el primer párrafo de cada una, sin puntuación
    iv = [x for x in V.intervenciones if not _es_convencion(V.parrafos[x.i].texto)]
    idd = [x for x in d.intervenciones if (d.fin_debate is None or x.i <= d.fin_debate)
           and not _es_convencion(d.parrafos[x.i].texto)]
    tv = [_plano(V.parrafos[x.i].texto) for x in iv]
    td = [_plano(d.parrafos[x.i].texto) for x in idd]
    sueltos_v = {_plano(p.texto) for p in V.parrafos}          # párrafos de la VT, con o sin rótulo
    sueltos_d = {_plano(p.texto) for p in d.parrafos}
    sm = difflib.SequenceMatcher(None, tv, td, autojunk=False)
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == "equal":
            continue
        usados = set()
        for a in range(a1, a2):
            cand = [((1.0, b) if td[b].startswith(tv[a]) or tv[a].startswith(td[b])     # párrafos unidos
                     else (difflib.SequenceMatcher(None, tv[a], td[b]).ratio(), b)) for b in range(b1, b2) if b not in usados]
            r, b = max(cand, default=(0, None))
            if r >= UMBRAL_EDITADA:
                usados.add(b)
                if r < 1:
                    da, db = ed._primera_diferencia(tv[a].split(), td[b].split())
                    add("VTD_INTERVENCION_EDITADA", "REVISAR", idd[b].i,
                        f"La intervención no es igual a la de la versión taquigráfica (p.{iv[a].i}, similitud {r:.0%}): "
                        f"«…{da}…» / diario «…{db}…»")
            elif _plano(_sin_rotulo(V.parrafos[iv[a].i].texto)) not in sueltos_d:
                donde = idd[b1].i if b1 < len(idd) else (idd[-1].i if idd else None)
                add("VTD_INTERVENCION_FALTA", "ERROR", donde,
                    f"Falta la intervención de la versión taquigráfica p.{iv[a].i}: «{V.parrafos[iv[a].i].texto[:100]}»")
        for b in range(b1, b2):
            if b not in usados and _plano(_sin_rotulo(d.parrafos[idd[b].i].texto)) not in sueltos_v:
                add("VTD_INTERVENCION_AGREGADA", "REVISAR", idd[b].i,
                    f"Esta intervención no está en la versión taquigráfica: «{d.parrafos[idd[b].i].texto[:100]}»")
    return H


CATALOGO = {
    "VTD_SESION": "La versión taquigráfica y el diario son de sesiones distintas: no se cruzan.",
    "VTD_ASISTENCIA": "Un diputado está presente en uno y ausente (o no figura) en el otro.",
    "VTD_HORA": "La hora de apertura o el cierre ('Era la hora …') no coinciden.",
    "VTD_QUORUM": "El quórum de la apertura no coincide.",
    "VTD_PUNTO_FALTA": "Un punto de la versión taquigráfica no está en el debate del diario.",
    "VTD_PUNTO_AGREGADO": "El diario tiene un punto en el debate que la versión taquigráfica no tiene.",
    "VTD_PUNTO_TITULO": "El título de un punto cambió entre la versión taquigráfica y el diario.",
    "VTD_INTERVENCION_FALTA": "Una intervención de la versión taquigráfica no está en el diario.",
    "VTD_INTERVENCION_AGREGADA": "El diario tiene una intervención que la versión taquigráfica no tiene.",
    "VTD_INTERVENCION_EDITADA": "Una intervención del diario no es igual a la de la versión taquigráfica (sin contar puntuación).",
    "VT_PUNTO_SALTO": "La numeración de los puntos ('- 5 -') salta un número.",
    "VT_PUNTO_REPETIDO": "Un número de punto está dos veces.",
    "VT_SUBPUNTO_INICIO": "Los subpuntos de un punto no empiezan en I (continúan la numeración de otro punto, o falta el I).",
    "VT_SUBPUNTO_SALTO": "La numeración romana de los subpuntos de un punto salta un número.",
    "VT_DICTAMEN_NUMERO": "Un dictamen del plan de labor lleva un número fuera de la serie (errata o repetido): el mensaje dice cuál va.",
    "VT_DICTAMEN_REPETIDO": "Un número de dictamen del plan de labor está dos veces.",
    "VT_DICTAMEN_SALTO": "La numeración de los dictámenes del plan de labor salta un número.",
    "VT_DICTAMEN_FORMATO": "Falta el guion entre el número del dictamen y el texto.",
    **{k: v for k, v in ed.CATALOGO.items() if k in CONTROLES_DEL_DIARIO},
    **dictamen.catalogo_lista("VT", "plan de labor"),
}


def resumen(vt: VersionTaquigrafica) -> str:
    P, A, d = vt.diario.portada, vt.diario.apertura, vt.diario
    n_sub = sum(len(x.subpuntos) for x in vt.puntos)
    return (f"  portada   : {P.fecha or '?'} · {sum(x.presente for x in P.diputados)} presentes / "
            f"{sum(not x.presente for x in P.diputados)} ausentes\n"
            f"  apertura  : p.{A.i} · {A.fecha} {A.hora} · quórum {A.quorum} · cierre p.{d.fin_debate}\n"
            f"  contenido : {len(vt.puntos)} puntos, {n_sub} subpuntos · {len(d.intervenciones)} intervenciones · "
            f"{len(vt.dictamenes)} dictámenes en el plan de labor")


def reconocer(ps: list[Parrafo]) -> float:
    """
    Qué tanto parece una versión taquigráfica: "VERSIÓN TAQUIGRÁFICA" en la portada (lo que la
    distingue del diario), la apertura, los oradores y el cierre. Si trae el Boletín con su número o el
    Apéndice, es un diario (que tiene el debate adentro).
    """
    textos = [p.texto for p in ps if not p.es_indice]
    puntaje = (0.5 * any(RE_TITULO_VT.search(t) for t in textos[:12])
               + 0.2 * any(ed.es_apertura(t) for t in textos)
               + 0.2 * (sum(1 for t in textos if ed.RE_ORADOR.match(t)) >= 5)
               + 0.1 * any(ed.RE_ERA_LA_HORA.match(t) for t in textos))
    es_diario = any((ed.RE_SANCIONES.match(t) and len(t) < 90) or ((m := boletin.RE_TITULO.match(t)) and m["num"])
                    for t in textos)
    return round(min(puntaje, 0.4) if es_diario else puntaje, 2)


def revisar(ps: list[Parrafo], padron=None) -> registro.Revision:
    vt = parsear(ps)
    return registro.Revision(TIPO, vt, controlar(vt, padron), resumen(vt))


TIPO = registro.registrar(registro.TipoDocumento("vt", "Versión taquigráfica", reconocer, revisar, CATALOGO))
