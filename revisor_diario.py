"""
Revisor del Diario de Sesión — control previo a la firma de la Presidencia.

Sube un Diario (.docx) y, si querés, el Informe de Sesión (PDF, o su número en la intranet).
Corre todos los controles de estructura_diario.py, el checklist de asistencia contra el padrón
y el cruce con el informe (informe_sesion.py). Lista los errores numerados, con el texto del
párrafo donde están, y descarga el informe (CSV) y una copia del diario con cada hallazgo como
comentario de Word al margen.

Ejecutar:
    pip install -r requirements-revisor.txt
    streamlit run revisor_diario.py
"""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd
import streamlit as st

import estructura_diario as ed
import informe_sesion as isn
import modo_demo

ORDEN = {"ERROR": 0, "REVISAR": 1, "AVISO": 2}
ICONO = {"ERROR": "🔴", "REVISAR": "🟡", "AVISO": "⚪"}
ICONO_BANCA = {"PRESENTE": "✅", "AUSENTE": "⬜", "FALTA": "❌", "REPETIDO": "⚠️", "PRESENTE Y AUSENTE": "❌"}
ICONO_CRUCE = {"OK": "✅", "REVISAR": "🟡", "ERROR": "🔴"}
CATALOGO = {**ed.CATALOGO, **isn.CATALOGO}

st.set_page_config(page_title="Revisor del Diario de Sesión", page_icon="📜", layout="wide")

# Estilos: primero el celular (desde 330 px) y después, con @media, lo que cambia en pantallas anchas.
# Los colores salen del texto (currentColor), así sirven igual con el tema claro y el oscuro.
st.html("""<style>
/* ── Celular ── */
[data-testid="stMainBlockContainer"] { padding: 3.5rem .9rem 3rem; }
[data-testid="stMain"] h1 { font-size: 1.6rem; padding: .5rem 0; }
[data-testid="stMain"] h3 { font-size: 1.25rem; }

/* Métricas: de a dos por fila (de a tres si son tres), no una debajo de la otra */
[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) { gap: .75rem; }
[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) > [data-testid="stColumn"] {
    min-width: calc(50% - .375rem); flex: 1 1 calc(50% - .375rem);
}
[data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]):has(> :nth-child(3):last-child) > [data-testid="stColumn"] {
    min-width: calc(33.3% - .5rem); flex: 1 1 calc(33.3% - .5rem);
}
[data-testid="stMetricValue"] { font-size: 1.4rem; }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * { white-space: normal !important; max-width: 100%; min-width: 0; }

/* Pestañas: una grilla de botones parejos; sin la línea que marca la activa, que no sigue a las filas */
[data-testid="stTabs"] [role="tablist"] { display: grid; grid-template-columns: 1fr 1fr; gap: .5rem; height: auto; }
[data-testid="stTabs"] [role="tablist"] > :not([role="tab"]), [data-testid="stTabs"] .react-aria-SelectionIndicator { display: none; }
button[data-testid="stTab"] {
    height: auto; min-height: 3rem; padding: .5rem; margin: 0; justify-content: center; border-radius: .6rem;
    border: 1px solid color-mix(in srgb, currentColor 30%, transparent);
}
button[data-testid="stTab"]:last-of-type:nth-of-type(odd) { grid-column: 1 / -1; }
button[data-testid="stTab"][aria-selected="true"] { background: color-mix(in srgb, currentColor 14%, transparent); }
button[data-testid="stTab"] p { font-size: 1rem; font-weight: 600; white-space: normal; text-align: center; }

[data-testid="stButton"] button, [data-testid="stDownloadButton"] button { min-height: 3.5rem; padding: .6rem .75rem; }
[data-testid="stDownloadButton"], [data-testid="stDownloadButton"] button { width: 100%; }
[data-testid="stButton"] button p, [data-testid="stDownloadButton"] button p { font-size: 1.05rem; font-weight: 600; }
[data-testid="stFileUploader"] button { min-height: 3rem; padding: .5rem 1.25rem; font-size: 1.05rem; }
[data-testid="stCheckbox"] p, [data-testid="stFileUploader"] label p { font-size: 1.05rem; }
/* En pantallas táctiles la barra de cada tabla está siempre visible: lugar para que no tape el texto */
[data-testid="stElementContainer"]:has(> [data-testid="stFullScreenFrame"] [data-testid="stDataFrame"]) { margin-top: 1.75rem; }

/* ── Pantallas anchas ── */
@media (min-width: 768px) {
    [data-testid="stMainBlockContainer"] { padding: 4rem 2.5rem 5rem; }
    [data-testid="stMain"] h1 { font-size: 2.2rem; padding: 1rem 0 .75rem; }
    [data-testid="stMain"] h3 { font-size: 1.5rem; }
    [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) > [data-testid="stColumn"] { min-width: 0; flex: 1 1 0; }
    [data-testid="stMetricValue"] { font-size: 1.6rem; }
    [data-testid="stTabs"] [role="tablist"] { display: flex; flex-wrap: wrap; }
    button[data-testid="stTab"] { padding: .75rem 1.4rem; }
    button[data-testid="stTab"] p { font-size: 1.2rem; }
    [data-testid="stDownloadButton"] button { padding: .75rem 1.5rem; }
    [data-testid="stButton"] button p, [data-testid="stDownloadButton"] button p { font-size: 1.15rem; }
    [data-testid="stCheckbox"] p, [data-testid="stFileUploader"] label p { font-size: 1.1rem; }
}
@media (min-width: 1280px) {
    [data-testid="stMainBlockContainer"] { padding: 5rem 5rem 6rem; }
    [data-testid="stMain"] h1 { font-size: 2.75rem; padding: 1.25rem 0 1rem; }
    [data-testid="stMain"] h3 { font-size: 1.75rem; }
    [data-testid="stMetricValue"] { font-size: 2.25rem; }
}
@media (min-width: 768px) and (hover: hover) {
    [data-testid="stElementContainer"]:has(> [data-testid="stFullScreenFrame"] [data-testid="stDataFrame"]) { margin-top: 0; }
}
</style>""")


@st.cache_data(show_spinner=False)
def informe_pdf(origen: str) -> bytes:
    return isn.obtener_pdf(origen)[0]


@st.cache_data(show_spinner=False, ttl="1h", max_entries=10)
def analizar(contenido: bytes, pdf_informe: bytes | None, origen_informe: str):
    d = ed.parsear(ed.leer_parrafos(contenido))
    padron = ed.cargar_padron()
    hallazgos = ed.controlar(d, padron)
    inf = cruces = None
    if pdf_informe:
        inf = isn.leer_informe(pdf_informe)
        inf.origen = origen_informe
        extra, cruces = isn.cruzar(d, inf, padron)
        hallazgos += extra
    hallazgos.sort(key=lambda h: (ORDEN[h.gravedad], h.parrafo if h.parrafo is not None else -1))
    return d, hallazgos, ed.asistencia(d, padron) if padron else None, inf, cruces


@st.cache_data(show_spinner=False, ttl="1h", max_entries=10)
def docx_anotado(contenido: bytes, _hallazgos, clave: str) -> bytes:
    return ed.anotar_docx(contenido, _hallazgos)


def texto(d, i, largo=400):
    if i is None or i >= len(d.parrafos):
        return ""
    t = d.parrafos[i].texto
    return t if len(t) <= largo else t[:largo] + "…"


# ── Barra lateral: catálogo ──────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Controles")
    st.caption("🔴 ERROR: hay que corregir · 🟡 REVISAR: casi siempre es un error, "
               "con excepciones legítimas · ⚪ AVISO: formato")
    for codigo, descripcion in CATALOGO.items():
        with st.expander(codigo):
            st.write(descripcion)
    st.caption("Estructura y reglas: ESTRUCTURA_DIARIO.md")

st.title("📜 Revisor del Diario de Sesión")
st.caption("Control de fidelidad previo a la firma de la Presidencia · Cámara de Representantes de Misiones")

if modo_demo.activo():
    archivo, pdf_informe, origen_informe = modo_demo.elegir()
else:
    c_diario, c_informe = st.columns([3, 2])
    archivo = c_diario.file_uploader("Diario de Sesión (.docx)", type=["docx"])
    with c_informe:
        pdf_subido = st.file_uploader("Informe de Sesión (PDF, opcional)", type=["pdf"])
        ref_informe = st.text_input("…o su número / URL en la intranet", placeholder="402",
                                    help=f"Un número se busca en {isn.URL_INFORMES.format(n='N')}")

    if archivo is None:
        st.info("Subí el .docx del diario. Con el informe de sesión, además se cruza cada sanción con su "
                "expediente. El análisis corre en esta computadora; con un número de informe, sólo se descarga "
                "ese PDF de la intranet.")
        st.stop()

    pdf_informe, origen_informe = None, ""
    if pdf_subido is not None:
        pdf_informe, origen_informe = pdf_subido.getvalue(), pdf_subido.name
    elif ref_informe.strip():
        try:
            pdf_informe, origen_informe = informe_pdf(ref_informe.strip()), ref_informe.strip()
        except Exception as e:
            st.error(f"No se pudo obtener el informe '{ref_informe}': {type(e).__name__}: {e}")

contenido = archivo.getvalue()
with st.spinner("Leyendo el diario y corriendo los controles…"):
    try:
        d, hallazgos, asis, inf, cruces = analizar(contenido, pdf_informe, origen_informe)
    except Exception as e:                                  # docx dañado, no es un diario, etc.
        st.error(f"No se pudo leer el archivo: {type(e).__name__}: {e}")
        st.stop()

n = {g: sum(1 for h in hallazgos if h.gravedad == g) for g in ORDEN}

# ── Veredicto ────────────────────────────────────────────────────────────────────────────
if n["ERROR"]:
    st.error(f"### NO está listo para la firma — {n['ERROR']} error(es) a corregir")
elif n["REVISAR"]:
    st.warning(f"### Sin errores bloqueantes — {n['REVISAR']} punto(s) para revisar antes de la firma")
else:
    st.success("### Sin errores ni observaciones: listo para la firma")
if not pdf_informe:
    st.caption("Sin informe de sesión: no se cruzaron las sanciones con sus expedientes.")

c = st.columns(3)
c[0].metric("🔴 Errores", n["ERROR"])
c[1].metric("🟡 Para revisar", n["REVISAR"])
c[2].metric("⚪ Avisos", n["AVISO"], help="De formato: no cambian el veredicto")

# ── Ficha de la sesión ───────────────────────────────────────────────────────────────────
P, A = d.portada, d.apertura
with st.container(border=True):
    st.subheader("Sesión detectada")
    f = st.columns(4)
    f[0].metric("Sesión", f"{P.sesion_num or '?'}ª {P.sesion_clase}".strip())
    f[1].metric("Fecha (apertura)", A.fecha or P.fecha or "?")
    f[2].metric("Período", P.periodo_num or "?")
    f[3].metric("Presentes / quórum", f"{sum(x.presente for x in P.diputados)} / {A.quorum or '?'}")
    g = st.columns(4)
    g[0].metric("Puntos", len(d.puntos))
    g[1].metric("Intervenciones", len(d.intervenciones))
    g[2].metric("Remisiones 'Ver'", len(d.referencias))
    g[3].metric("Sanciones en Apéndice", len(d.sanciones))
    st.caption(f"Autoridades: {', '.join(f'{k}: {v}' for k, v in P.autoridades.items()) or '—'}")
    if inf:
        ok = sum(1 for x in cruces or [] if x.estado == "OK")
        st.caption(f"Informe de sesión ({inf.origen}): {ed.romano_a_texto(inf.sesion_num or 0)} Sesión "
                   f"{inf.sesion_clase} del {inf.fecha or '?'} · {len(inf.filas)} sanciones informadas · "
                   f"{ok} coinciden sin observaciones con el diario")

tab_errores, tab_asistencia, tab_informe, tab_estructura, tab_descargas = st.tabs(
    ["Hallazgos", "Asistencia", "Informe de sesión", "Estructura detectada", "Descargas"])

# ── Hallazgos numerados ──────────────────────────────────────────────────────────────────
with tab_errores:
    f1, f2, f3 = st.columns(3)
    gravedades = f1.multiselect("Gravedad", list(ORDEN), default=["ERROR", "REVISAR"])
    codigos_presentes = sorted({h.codigo for h in hallazgos})
    codigos = f2.multiselect("Control", codigos_presentes, default=[])
    buscar = f3.text_input("Buscar en el detalle o el párrafo")

    filas = []
    for num, h in enumerate(hallazgos, 1):
        if h.gravedad not in gravedades or (codigos and h.codigo not in codigos):
            continue
        parrafo = texto(d, h.parrafo, 160)
        if buscar and buscar.lower() not in (h.mensaje + " " + parrafo).lower():
            continue
        filas.append({"#": num, "": ICONO[h.gravedad], "Gravedad": h.gravedad, "Control": h.codigo,
                      "Párrafo": h.parrafo, "Detalle": h.mensaje, "Texto del párrafo": parrafo})

    st.caption(f"{len(filas)} de {len(hallazgos)} hallazgos · el número de párrafo cuenta sólo "
               "párrafos con texto (los vacíos no se cuentan)")
    if filas:
        st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch",
                     column_config={"#": st.column_config.NumberColumn(width="small"),
                                    "": st.column_config.TextColumn(width="small"),
                                    "Detalle": st.column_config.TextColumn(width="large"),
                                    "Texto del párrafo": st.column_config.TextColumn(width="large")})

        st.subheader("Detalle con contexto")
        for fila in filas[:60]:
            h = hallazgos[fila["#"] - 1]
            with st.expander(f"{fila['#']}. {ICONO[h.gravedad]} {h.codigo} — {h.mensaje[:110]}"):
                st.write(h.mensaje)
                st.caption(CATALOGO.get(h.codigo, ""))
                if h.parrafo is not None:
                    for i in range(max(0, h.parrafo - 2), min(len(d.parrafos), h.parrafo + 3)):
                        marca = "👉 " if i == h.parrafo else ""
                        estilo = d.parrafos[i].estilo
                        st.markdown(f"{marca}`p.{i}` <small>[{estilo}]</small> {texto(d, i)}",
                                    unsafe_allow_html=True)
        if len(filas) > 60:
            st.caption(f"Se muestran los primeros 60 con contexto; la tabla y el CSV tienen los {len(filas)}.")
    else:
        st.success("Nada con estos filtros.")

# ── Asistencia: checklist de las bancas ──────────────────────────────────────────────────
with tab_asistencia:
    if asis is None:
        st.info("No hay padrón para la fecha de esta sesión (padron_diputados.json), o la portada no trae "
                "la lista de Diputados Presentes / Ausentes.")
    else:
        estados = [fila.estado for fila in asis.filas]
        problemas = sum(1 for e in estados if e not in ("PRESENTE", "AUSENTE")) + len(asis.ajenos)
        a = st.columns(4)
        a[0].metric("En funciones" if not asis.permanente else "Listados (Comisión Permanente)", len(asis.filas))
        a[1].metric("✅ Presentes", estados.count("PRESENTE"))
        a[2].metric("⬜ Ausentes", estados.count("AUSENTE"))
        a[3].metric("❌ Problemas", problemas)
        if asis.permanente:
            st.caption("Sesión de la Comisión Legislativa Permanente: sólo se controla a los listados.")
        elif not problemas:
            st.success(f"Los {len(asis.filas)} diputados en funciones el {asis.fecha} figuran una sola vez, "
                       "presentes o ausentes.")
        banca = []
        for k, fila in enumerate(asis.filas, 1):
            como = [f"{x.apellido}, {x.nombres}" for x in fila.presentes + fila.ausentes]
            banca.append({"#": k, "": ICONO_BANCA[fila.estado], "Diputado (padrón)": fila.mandato.nombre,
                          "Estado": fila.estado, "Cómo figura en la portada": " · ".join(como) or "—"})
        solo_mal = st.checkbox("Mostrar sólo las bancas con problemas", value=bool(problemas))
        tabla = [b for b in banca if not solo_mal or b["Estado"] not in ("PRESENTE", "AUSENTE")]
        if tabla:
            st.dataframe(pd.DataFrame(tabla), hide_index=True, width="stretch", height=min(40 * 36, 38 + 35 * len(tabla)))
        if asis.ajenos:
            st.write("**Figuran en la asistencia y no están en funciones ese día**")
            st.dataframe(pd.DataFrame([{"Lista": "Presentes" if x.presente else "Ausentes",
                                        "Como figura": f"{x.apellido}, {x.nombres}", "Párrafo": x.i}
                                       for x in asis.ajenos]), hide_index=True, width="stretch")
        st.caption(f"Padrón: padron_diputados.json · en funciones el {asis.fecha}")

# ── Informe de sesión: cruce fila por fila ───────────────────────────────────────────────
with tab_informe:
    if not inf:
        st.info("Subí el PDF del informe de sesión, o escribí su número (por ejemplo 402), para cruzar cada "
                "sanción con su expediente, su remisión en el diario y su texto en el Apéndice.")
    elif not cruces:
        st.error("El informe es de otra sesión: no se cruzó. Ver el hallazgo INF_SESION.")
    else:
        est = [x.estado for x in cruces]
        k = st.columns(4)
        k[0].metric("Sanciones informadas", len(cruces))
        k[1].metric("✅ Coinciden", est.count("OK"))
        k[2].metric("🟡 Para revisar", est.count("REVISAR"))
        k[3].metric("🔴 Con error", est.count("ERROR"))
        filas_cruce = []
        for x in cruces:
            r = x.remisiones[0] if x.remisiones else None
            filas_cruce.append({
                "": ICONO_CRUCE[x.estado],
                "Expediente(s)": ", ".join(x.fila.expedientes) or x.fila.referencia[:40],
                "Sanción (informe)": ed._fmt(x.fila.clave) if x.fila.clave else x.fila.sancion,
                "Tema (informe)": x.fila.tema[:140],
                "Apéndice": f"p.{x.sancion.i}" if x.sancion else "—",
                "Remisión": ", ".join(f"p.{y[0].i}" for y in x.remisiones) or "—",
                "Punto del diario": isn._titulo(r[1]) if r else "—",
                "Tema ≈ sanción": f"{x.similitud:.0%}" if x.similitud is not None else "—",
                "Observaciones": ", ".join(sorted({cod for _, cod in x.problemas})),
            })
        solo_obs = st.checkbox("Mostrar sólo las filas con observaciones", value=est.count("OK") < len(est))
        tabla = [f for f in filas_cruce if not solo_obs or f[""] != "✅"]
        if tabla:
            st.dataframe(pd.DataFrame(tabla), hide_index=True, width="stretch",
                         column_config={"Tema (informe)": st.column_config.TextColumn(width="large")})
        else:
            st.success("Todas las sanciones del informe coinciden con el diario.")
        st.caption("Tema ≈ sanción: proporción de las palabras del tema del informe que están en el texto "
                   f"sancionado; debajo de {isn.UMBRAL_TEMA:.0%} se marca INF_TEMA.")

# ── Estructura detectada ─────────────────────────────────────────────────────────────────
with tab_estructura:
    st.write(f"**Zonas** — debate: p.{A.i}–{d.fin_debate} · Boletín: p.{d.inicio_boletin} · "
             f"Sanciones: p.{d.inicio_sanciones} · total {len(d.parrafos)} párrafos"
             + (f" · índice automático con {len(d.indice)} entradas" if d.indice else ""))
    arbol = []
    for p in d.puntos:
        arbol.append({"Nivel": "punto", "Rótulo": p.rotulo, "Título": p.titulo[:120], "Párrafo": p.i,
                      "En el índice": "sí" if p.con_estilo else "NO"})
        for s in p.subpuntos:
            arbol.append({"Nivel": "   subpunto", "Rótulo": s.rotulo, "Título": s.titulo[:120],
                          "Párrafo": s.i, "En el índice": "sí" if s.con_estilo else "NO"})
    st.dataframe(pd.DataFrame(arbol), hide_index=True, width="stretch", height=420)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.write("**Oradores**")
        oradores = pd.Series([x.orador for x in d.intervenciones if not x.cargo]).value_counts()
        st.dataframe(oradores.rename("intervenciones"), width="stretch", height=300)
    with c2:
        st.write("**Expedientes del Boletín**")
        st.dataframe(pd.DataFrame([{"Expediente": e.expediente, "Nivel": e.nivel or "—", "Estilo": e.estilo,
                                    "Párrafo": e.i} for e in d.expedientes_bae]),
                     hide_index=True, width="stretch", height=300)
    with c3:
        st.write("**Apéndice**")
        st.dataframe(pd.DataFrame([{"Sección": s.seccion, "Sanción": ed._fmt(s.clave), "Dada": s.fecha_dada,
                                    "Párrafo": s.i} for s in d.sanciones]),
                     hide_index=True, width="stretch", height=300)

# ── Descargas ────────────────────────────────────────────────────────────────────────────
with tab_descargas:
    base = Path(archivo.name).stem
    csv = io.StringIO()
    pd.DataFrame([{"#": i, "gravedad": h.gravedad, "control": h.codigo, "parrafo": h.parrafo,
                   "detalle": h.mensaje, "texto_parrafo": texto(d, h.parrafo, 300)}
                  for i, h in enumerate(hallazgos, 1)]).to_csv(csv, sep=";", index=False)
    st.download_button("⬇️ Informe de hallazgos (CSV para Excel)", csv.getvalue().encode("utf-8-sig"),
                       file_name=f"{base}_hallazgos.csv", mime="text/csv")
    if cruces:
        csv_cruce = io.StringIO()
        pd.DataFrame(filas_cruce).rename(columns={"": "estado"}).to_csv(csv_cruce, sep=";", index=False)
        st.download_button("⬇️ Cruce con el informe de sesión (CSV)", csv_cruce.getvalue().encode("utf-8-sig"),
                           file_name=f"{base}_cruce_informe.csv", mime="text/csv")

    incluir_avisos = st.checkbox("Incluir los avisos de formato en el .docx", value=False)
    para_anotar = [h for h in hallazgos if incluir_avisos or h.gravedad != "AVISO"]
    st.download_button("⬇️ Diario con los hallazgos como comentarios de Word",
                       docx_anotado(contenido, para_anotar, f"{incluir_avisos}{origen_informe}"),
                       file_name=f"{base}_REVISADO.docx",
                       mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    st.caption("El texto del diario no se modifica: cada hallazgo va como comentario al margen, "
               "en el párrafo donde está. Se abre en Word y se resuelve comentario por comentario.")
