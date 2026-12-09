# Respaldo del revisor — 2026-12-09

Copia exacta del revisor tal como funcionaba el 9 de diciembre de 2026, antes de fijar las
versiones de las dependencias y agregar el `.gitignore`. Es autosuficiente: el revisor busca
`estructura_diario.py`, `informe_sesion.py` y `padron_diputados.json` en su misma carpeta.

| Archivo | Qué es |
|---|---|
| `revisor_diario.py` | La web (Streamlit) |
| `estructura_diario.py` | Motor: parser y controles del diario |
| `informe_sesion.py` | Lectura del Informe de Sesión y cruce |
| `padron_diputados.json` | Padrón al 2026-12-09 |
| `requirements-revisor.txt` | Dependencias como estaban (sin versiones fijas) |

Funcionaba con Python 3.13.1, streamlit 1.58.0, python-docx 1.2.0, pandas 3.0.2 y
pdfplumber 0.11.10 (con pdfminer.six 20260107).

Para usarla, desde la raíz del proyecto:

```powershell
streamlit run respaldo\revisor_2026-12-09\revisor_diario.py
```

No editar estos archivos: si hace falta volver a esta versión, copiarlos de nuevo a la raíz.
