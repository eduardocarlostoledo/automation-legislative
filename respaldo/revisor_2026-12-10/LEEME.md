# Respaldo del revisor — 2026-12-10

Copia exacta del revisor de la versión con etiqueta git `revisor-2026-12-10`: cuatro falsos
positivos corregidos, control `ASISTENCIA_FORMATO` (61 controles en total) y corrida de referencia
con 56 diarios (829 hallazgos, 40 diarios con ERROR). `herramientas/probar.py` dio 20/20 OK.

Es autosuficiente: el revisor busca `estructura_diario.py`, `informe_sesion.py` y
`padron_diputados.json` en su misma carpeta.

| Archivo | Qué es |
|---|---|
| `revisor_diario.py` | La web (Streamlit) |
| `estructura_diario.py` | Motor: parser y controles del diario |
| `informe_sesion.py` | Lectura del Informe de Sesión y cruce |
| `padron_diputados.json` | Padrón al 2026-12-10 |
| `requirements-revisor.txt` | Dependencias con versiones fijas |

Funciona con Python 3.13.1 y las versiones de `requirements-revisor.txt`: streamlit 1.58.0,
python-docx 1.2.0, pandas 3.0.2 y pdfplumber 0.11.10 (con pdfminer.six 20260107).

Para usarla, desde la raíz del proyecto:

```powershell
streamlit run respaldo\revisor_2026-12-10\revisor_diario.py
```

No editar estos archivos: si hace falta volver a esta versión, copiarlos de nuevo a la raíz.

La copia anterior (2026-12-09, antes de fijar versiones y de estas correcciones) no está en esta
carpeta: se recupera de la etiqueta git, sin pisar nada, con

```powershell
git worktree add ..\revisor-2026-12-09 revisor-2026-12-09
```
