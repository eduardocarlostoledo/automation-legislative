#!/usr/bin/env python
"""
Pruebas de humo del revisor. Correr despues de cualquier cambio:

    python herramientas/probar.py

1. Asistencia con casos fabricados (los que el archivo real no trae): presente y ausente a la
   vez, repetido, mandato vencido, errata, faltante. Sobre un diario de 2026 sin errores de
   asistencia, se mete cada caso y se exige su hallazgo.
2. Lectura del informe 402 (17-09-2026): 57 filas, con la fila KURTZ/FONSECA partida entre
   paginas unida en una sola.
3. La web completa (streamlit AppTest) con el diario del 18-06-2026 y el informe 394: sin
   excepciones, 3 errores sin informe y 5 con informe (los dos INF_EXPTE_CRUZADO de los
   puntos 44 y 45).
4. Formatos poco comunes que daban falsos positivos: asistencia de un nombre por párrafo con un
   apellido en minúsculas (07-12-2016), un punto del debate que empieza como el Boletín y la
   numeración C.R./C.L.P.R. de la Comisión Legislativa Permanente (14-11-2024, 29-01-2025).
5. Núcleo y registro: estructura_diario/informe_sesion son el mismo módulo que el paquete
   revisor; el diario se registra y se detecta; un Boletín o una versión taquigráfica no se
   confunden con un diario; se leen .txt (UTF-8 y Windows-1252) y .pdf.
6. Boletín de Asuntos Entrados: detección, lectura de un Boletín completo, errores reales del
   corpus (tipo de copete, expediente con dos proyectos, dictamen fuera de serie) y las trampas
   medidas (dictamen pegado, artículo BIS, ley transcripta, Incorporados, Comisión Permanente).
   Necesita corpus/bae/ (local, ver ESTRUCTURA_BOLETIN.md); sin él, se saltea.
7. Versión taquigráfica: detección, lectura (asistencia en singular, puntos, dictámenes), la
   Comisión Permanente sin Boletín, y el cruce con el diario (asistencia contradictoria, palabra
   agregada, puntos agregados, convenciones de edición que no son errores). Necesita corpus/vt/.

AppTest no simula file_uploader: se reemplaza por uno que entrega el diario de prueba.
Las pruebas 2 y 3 necesitan la intranet (parlamentario.crm) o el PDF en herramientas/informes/.
"""

import os
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(RAIZ))

import estructura_diario as ed          # noqa: E402
import informe_sesion as isn            # noqa: E402

DIARIOS = Path(os.environ.get("DIARIOS", r"C:\Users\PC\Documents\LEGIS-AI\diarios"))
fallas = []


def chequear(condicion, que):
    print(("  ok    " if condicion else "  FALLA ") + que)
    if not condicion:
        fallas.append(que)


def informe(n):
    local = AQUI / "informes" / f"{n}.pdf"
    return isn.leer_informe(local if local.exists() else str(n))


def asistencia():
    print("1. Asistencia con casos fabricados")
    d = ed.parsear(ed.leer_parrafos(DIARIOS / "XIII ORDINARIA 03 09 2026.docx"))
    codigos = lambda: {h.codigo for h in ed.controlar(d) if h.codigo.startswith(("ASIST", "PRESENTE_Y", "DIPUTADO_REP"))}
    chequear(not codigos(), "03-09-2026 sin hallazgos de asistencia (antes daba 42 presentes)")
    base = d.portada.diputados
    d.portada.diputados = [x for x in base if x.apellido not in ("SOBOCZINSKI", "FONSECA")] + [
        ed.Persona("KICZKA", "Germán", True, 25),
        ed.Persona("LEMES", "Waldovino Enio", True, 25),
        ed.Persona("CASTRO", "Cristian Gabriel", False, 27),
        ed.Persona("SOBOCZINKI", "Roque", True, 25),
    ]
    hs = {h.codigo: h.mensaje for h in ed.controlar(d)}
    chequear("FONSECA" in hs.get("ASISTENCIA_FALTA", ""), "falta FONSECA -> ASISTENCIA_FALTA")
    chequear("LEMES" in hs.get("DIPUTADO_REPETIDO", ""), "LEMES dos veces -> DIPUTADO_REPETIDO")
    chequear("CASTRO" in hs.get("PRESENTE_Y_AUSENTE", ""), "CASTRO en las dos listas -> PRESENTE_Y_AUSENTE")
    chequear("2024-09-25" in hs.get("ASISTENCIA_AJENO", ""), "KICZKA (mandato vencido) -> ASISTENCIA_AJENO con la fecha")
    chequear("SOBOCZINSKI" in hs.get("ASISTENCIA_NOMBRE", ""), "SOBOCZINKI -> ASISTENCIA_NOMBRE con la forma correcta")


def lectura_informe():
    print("2. Lectura del informe 402")
    try:
        inf = informe(402)
    except Exception as e:
        chequear(False, f"no se pudo obtener el informe 402: {e}")
        return
    chequear(inf.fecha == "2026-09-17" and inf.sesion_num == 15, f"encabezado: {inf.fecha}, sesión {inf.sesion_num}")
    chequear(len(inf.filas) == 57, f"57 filas (leídas {len(inf.filas)})")
    kurtz = next((f for f in inf.filas if "D-71009/26" in f.expedientes), None)
    chequear(kurtz is not None and "FONSECA" in kurtz.autores and "funcionamiento" in kurtz.tema,
             "fila partida KURTZ/FONSECA unida")


def formatos_poco_comunes():
    """Falsos positivos corregidos el 10-12-2026 (DESARROLLO.md §8, punto 11)."""
    print("4. Formatos poco comunes")

    def correr(nombre):
        d = ed.parsear(ed.leer_parrafos(DIARIOS / nombre))
        return d, ed.controlar(d)

    d, hs = correr("DIARIO 07-12-2016 III SESION ESPECIAL (intranet 249).docx")
    chequear(sum(x.presente for x in d.portada.diputados) == 40,
             "07-12-2016: 40 presentes de a uno por párrafo, aunque 'petersen' esté en minúsculas")
    chequear(sum(h.codigo == "ASISTENCIA_FORMATO" for h in hs) == 2,
             "07-12-2016: 'petersen' y 'CHAS ROuBINEAU' -> ASISTENCIA_FORMATO")
    chequear(not any(h.codigo == "QUORUM" and h.gravedad == "ERROR" for h in hs),
             "07-12-2016: quórum 37 con 40 listados es REVISAR, no ERROR")
    chequear(not d.portada.comision_permanente,
             "07-12-2016: nombrar a la Comisión Permanente en el sumario no la vuelve sesión de la Comisión")
    d, _ = correr("CLP II REUNION II SESION 29-01-2025.docx")
    chequear(d.portada.comision_permanente, "29-01-2025: la reunión de la Comisión Permanente se sigue reconociendo")
    d, hs = correr("CLP 1 SESION 1 REUNION 14 NOV 2024.docx")
    chequear(d.fin_debate == 39 and d.inicio_boletin == 40 and not any(h.codigo == "ZONA_CIERRE" for h in hs),
             "14-11-2024: 'BOLETÍN … Y CUMPLIMIENTO DEL OBJETIVO' es un punto del debate, no el Boletín")
    d, hs = correr("CLP II REUNION II SESION 29-01-2025.docx")
    chequear([s.clave for s in d.sanciones] == [("C.L.P.R", "", 1, "2024/25")]
             and not any(h.codigo == "VER_ILEGIBLE" for h in hs),
             "29-01-2025: la resolución C.R./C.L.P.R. 01-2024/25 se lee en el Apéndice y en su remisión")


def nucleo_y_registro():
    """El revisor de documentación legislativa: paquete revisor/, registro de tipos y lectura."""
    print("5. Núcleo y registro de tipos de documento")
    import revisor
    from revisor.documentos import diario, informe_sesion
    from revisor.nucleo.lectura import leer_documento

    chequear(ed is diario and isn is informe_sesion,
             "estructura_diario e informe_sesion son el mismo módulo que el paquete, no copias")
    chequear("diario" in [t.clave for t in revisor.tipos()], "el diario está registrado")
    ps = leer_documento(RAIZ / "DIARIO 25-06-2026 VT COMPLETA.docx")
    tipo, puntajes = revisor.detectar(ps)
    chequear(tipo is not None and tipo.clave == "diario" and puntajes["diario"] == 1.0,
             f"un diario se reconoce como diario {puntajes}")
    rev = tipo.revisar(ps) if tipo else None
    chequear(rev is not None and len(rev.hallazgos) == 4, "revisar() da los 4 hallazgos del diario de muestra")
    ps = leer_documento(RAIZ / "BAE 27 08 26.txt")
    tipo, puntajes = revisor.detectar(ps)
    chequear(len(ps) > 500 and tipo is not None and tipo.clave == "boletin",
             f"un Boletín exportado a .txt se lee y se reconoce como Boletín, no como diario {puntajes}")
    ps = leer_documento(RAIZ / "vt 18-06.txt")
    tipo, puntajes = revisor.detectar(ps)
    chequear(len(ps) > 500 and tipo is None,
             f"una versión taquigráfica (.txt) no se confunde con un diario ni con un Boletín {puntajes}")
    ps = leer_documento(AQUI / "informes" / "402.pdf")
    chequear(any("PERÍODO LEGISLATIVO" in p.texto for p in ps) and ps[-1].pagina > 1,
             "un PDF se lee línea por línea, con su página")
    ps = leer_documento(RAIZ / "fase1-oradores.txt")
    chequear(any("ñ" in p.texto or "á" in p.texto for p in ps), "un .txt en Windows-1252 se lee con sus acentos")


def boletin():
    """Revisor del Boletín de Asuntos Entrados: casos reales del corpus (ESTRUCTURA_BOLETIN.md)."""
    print("6. Boletín de Asuntos Entrados")
    import revisor
    from revisor.documentos import boletin as bo
    from revisor.nucleo.lectura import leer_documento

    bae = RAIZ / "corpus" / "bae"
    if not bae.exists():
        print("  (sin corpus/bae: se saltea; ver ESTRUCTURA_BOLETIN.md para armarlo)")
        return

    def revisar(ruta):
        ps = leer_documento(ruta)
        b = bo.parsear(ps)
        return ps, b, bo.controlar(b)

    ps, b, hs = revisar(bae / "2026-09-17 BAE.docx")
    tipo, puntajes = revisor.detectar(ps)
    chequear(tipo is not None and tipo.clave == "boletin", f"un Boletín suelto se reconoce como Boletín {puntajes}")
    chequear(b.numero == 15 and b.sesion and b.sesion.num == 15 and b.sesion.fecha == "2026-09-17"
             and len(b.proyectos) == 44 and len(b.dictamenes) == 59,
             "17-09-2026: Boletín N° 15, XV Sesión Ordinaria, 44 proyectos y 59 dictámenes")
    chequear(not [h for h in hs if h.gravedad == "ERROR"], "17-09-2026: sin errores")
    ps, b, hs = revisar(bae / "2025-08-21 BAE.docx")
    tipo, puntajes = revisor.detectar(ps)
    chequear(tipo is not None and tipo.clave == "boletin",
             f"21-08-2025: un fundamento 'En Posadas específicamente…' no lo vuelve diario {puntajes}")
    ps, b, hs = revisar(bae / "2026-08-27 BAE.docx")
    chequear(any(h.codigo == "BAE_TIPO_COPETE" and "D-70893/26" in h.mensaje for h in hs),
             "27-08-2026: D-70893/26 dice 'PROYECTO DE DECLARACIÓN' y es una ley -> BAE_TIPO_COPETE")

    def en_diario(nombre):
        return revisar(DIARIOS / nombre)

    ps, b, hs = en_diario("Diario 28-05-2026 TERMINADO.docx")
    chequear(any(h.codigo == "BAE_EXPTE_REPETIDO" and "dos proyectos distintos" in h.mensaje for h in hs),
             "28-05-2026: D-70216/26 en una declaración y en una ley -> dos proyectos con el mismo número")
    ps, b, hs = en_diario("Diario  251002 COMPLETO TERMINADO.docx")
    chequear(any(h.codigo == "BAE_DICTAMEN_NUMERO" and "LXXIV" in h.mensaje for h in hs),
             "02-10-2025: dictamen 'XXIV' entre el LXXIII y el LXXV -> va el LXXIV")
    ps, b, hs = en_diario("IV ORDINARIA 14 MAY 2026.docx")
    chequear(not any(h.codigo == "BAE_DICTAMEN_SALTO" for h in hs), "14-05-2026: 'XXVIIIDictamen' pegado se lee")
    ps, b, hs = en_diario("DIARIO VT 18-06-2026.docx")
    chequear(not any(h.codigo == "BAE_ARTICULO_SALTO" and "D-70430/26" in h.mensaje for h in hs),
             "18-06-2026: 'ARTÍCULO 19 BIS / TER' no son repeticiones")
    ps, b, hs = en_diario("DIARIO 15-06-2023 COMPLETO.docx")
    chequear(not any(h.codigo == "BAE_ARTICULO_SALTO" and "D-62465/23" in h.mensaje for h in hs),
             "15-06-2023: la ley nacional transcripta después del 'Comuníquese' no es articulado propio")
    ps, b, hs = en_diario("Diario VT- 21-08-2025  COMPLETO.docx")
    chequear(not any(h.codigo == "BAE_SECCION" for h in hs), "21-08-2025: una ley en INCORPORADOS está bien ubicada")
    ps, b, hs = en_diario("CLP 1 SESION 1 REUNION 14 NOV 2024.docx")
    tipo, puntajes = revisor.detectar(ps)
    chequear(tipo is not None and tipo.clave == "diario" and b.numero == 1,
             f"14-11-2024 (Comisión Permanente): es un diario, y su Boletín es el N° 1 {puntajes}")


def version_taquigrafica():
    """Revisor de la versión taquigráfica y su cruce con el diario: casos reales (ESTRUCTURA_VT.md)."""
    print("7. Versión taquigráfica y cruce con el diario")
    import revisor
    from revisor.documentos import vt as rvt
    from revisor.nucleo.lectura import leer_documento

    carpeta = RAIZ / "corpus" / "vt"
    if not carpeta.exists():
        print("  (sin corpus/vt: se saltea; ver ESTRUCTURA_VT.md para armarlo)")
        return

    def leer(nombre):
        ps = leer_documento(carpeta / nombre)
        return ps, rvt.parsear(ps)

    def cruce(nombre_vt, nombre_diario):
        _, v = leer(nombre_vt)
        return rvt.cruzar_con_diario(v, ed.parsear(ed.leer_parrafos(DIARIOS / nombre_diario)))

    ps, v = leer("2026-09-17 VT.docx")
    tipo, puntajes = revisor.detectar(ps)
    chequear(tipo is not None and tipo.clave == "vt", f"una versión taquigráfica se reconoce como tal {puntajes}")
    P = v.diario.portada
    chequear(sum(x.presente for x in P.diputados) == 39 and sum(not x.presente for x in P.diputados) == 1
             and len(v.puntos) == 22 and len(v.dictamenes) == 59,
             "17-09-2026: 39 presentes y 'Diputado ausente:' (singular), 22 puntos, 59 dictámenes")
    ps, v = leer("2024-11-14 VT.docx")
    chequear(v.diario.cierre_con_hora and v.diario.inicio_boletin is None,
             "14-11-2024 (Comisión Permanente): el punto 'BOLETÍN … y cumplimiento del objetivo' no es el Boletín")
    hs = cruce("2025-08-21 VT.docx", "Diario VT- 21-08-2025  COMPLETO.docx")
    chequear({h.mensaje.split(",")[0] for h in hs if h.codigo == "VTD_ASISTENCIA" and h.gravedad == "ERROR"}
             == {"PUERTA", "ROVIRA", "UMFURER"},
             "21-08-2025: Puerta y Rovira ausentes y Umfurer presente según la VT; el diario dice otra cosa")
    hs = cruce("2026-08-27 VT.docx", "DIARIO 27 08 26 VT BAE LISTO.docx")
    chequear(all(h.gravedad == "REVISAR" for h in hs if h.codigo == "VTD_ASISTENCIA") and
             any("MANGONE" in h.mensaje for h in hs), "27-08-2026: la VT no nombra a Mangone; el diario la pone ausente -> REVISAR")
    hs = cruce("2026-08-20 VT.docx", "DIARIO 20 08 26 VT.docx")
    chequear(any(h.codigo == "VTD_INTERVENCION_EDITADA" and "con el videito" in h.mensaje for h in hs)
             and not any(h.codigo == "VTD_PUNTO_FALTA" for h in hs),
             "20-08-2026: la palabra agregada en el diario ('con'); el punto 25 con el título reescrito no falta")
    hs = cruce("2026-06-11 VT.docx", "Diario 110626 TERMINADO EDUARDO.docx")
    chequear(sum(h.codigo == "VTD_PUNTO_AGREGADO" for h in hs) == 2,
             "11-06-2026: los dos puntos de comunicación que el diario agregó")
    hs = cruce("2026-06-04 VT.docx", "Diario 04-06-2026 TERMINADO.docx")
    chequear(not any(h.codigo.startswith("VTD_INTERVENCION") for h in hs),
             "04-06-2026: 'Pasamos a tratar el Punto…' y el rótulo que el diario agrega son convenciones")
    hs = cruce("2024-11-14 VT.docx", "CLP 1 SESION 1 REUNION 14 NOV 2024.docx")
    chequear(not any(h.codigo == "VTD_PUNTO_FALTA" for h in hs),
             "14-11-2024: el diario numera los puntos como la VT ('- 2 -'): no se comparan")


def web():
    print("3. Web completa (AppTest)")
    try:
        from streamlit.testing.v1 import AppTest
    except ImportError:
        chequear(False, "streamlit no instalado")
        return
    envoltorio = Path(tempfile.gettempdir()) / "revisor_con_diario_de_prueba.py"
    envoltorio.write_text(f'''
import os, sys
sys.path.insert(0, {str(RAIZ)!r})
import streamlit as st
from streamlit.delta_generator import DeltaGenerator
class Subido:
    def __init__(s, p): s.name = os.path.basename(p); s._b = open(p, "rb").read()
    def getvalue(s): return s._b
def subir(self, label, type=None, **k):
    return Subido(os.environ["DIARIO_PRUEBA"]) if "docx" in (type or []) else None
DeltaGenerator.file_uploader = subir
exec(compile(open({str(RAIZ / "revisor_diario.py")!r}, encoding="utf-8").read(), "revisor_diario.py", "exec"))
''', encoding="utf-8")
    os.environ["DIARIO_PRUEBA"] = str(DIARIOS / "DIARIO VT 18-06-2026.docx")
    at = AppTest.from_file(str(envoltorio), default_timeout=600)
    at.run()
    chequear(not at.exception, f"sin excepciones sin informe {[e.value for e in at.exception]}")
    chequear(any("3 error" in e.value for e in at.error), "veredicto sin informe: 3 errores")
    at.text_input[0].set_value("394").run()        # la web lo baja de la intranet
    chequear(not at.exception, f"sin excepciones con informe {[e.value for e in at.exception]}")
    chequear(any("5 error" in e.value for e in at.error), "veredicto con informe 394: 5 errores")


if __name__ == "__main__":
    asistencia()
    lectura_informe()
    web()
    formatos_poco_comunes()
    nucleo_y_registro()
    boletin()
    version_taquigrafica()
    print(f"\n{'TODO OK' if not fallas else f'{len(fallas)} FALLA(S)'}")
    sys.exit(1 if fallas else 0)
