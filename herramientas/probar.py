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
    print(f"\n{'TODO OK' if not fallas else f'{len(fallas)} FALLA(S)'}")
    sys.exit(1 if fallas else 0)
