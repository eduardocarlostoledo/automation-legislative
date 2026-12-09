# Revisor del Diario de Sesión — copia de respaldo

Revisa un Diario de Sesión (.docx) antes de la firma de la Presidencia. Controla la estructura, la
asistencia contra el padrón y las remisiones al Apéndice, y cruza el diario con el Informe de
Sesión (PDF) de la Dirección de Asuntos Parlamentarios.

**Esta carpeta es una copia.** La copia de trabajo, donde se edita y se corre, es:

```
C:\Users\PC\Desktop\automatizacion diario de sesion\automatizacion python\
```

Esa carpeta no es un repositorio git; ésta queda versionada con LEGIS-AI como respaldo.
**Foto tomada el 28-09-2026.** Si se edita allá, volver a copiar acá: los tres `.md` a esta carpeta,
y los `.py`, el padrón, `requirements-revisor.txt`, las dos corridas `.csv` y `herramientas/*.py` a `fuente/`.

| Leer | Para |
|---|---|
| [DESARROLLO.md](DESARROLLO.md) | Retomarlo: arquitectura, decisiones y por qué, cómo probar y calibrar, pendientes |
| [ESTRUCTURA_DIARIO.md](ESTRUCTURA_DIARIO.md) | Las reglas: zonas del diario, cada control, cifras medidas, errores reales encontrados |
| [CAMBIOS.md](CAMBIOS.md) | Qué cambió y cuándo |

Para correrlo desde esta copia (las rutas relativas al corpus de `herramientas/` apuntan a
`LEGIS-AI\diarios\`):

```
cd docs\revisor-diario\fuente
pip install -r requirements-revisor.txt
streamlit run revisor_diario.py
```

No se copiaron los PDF de los informes (`herramientas/informes/`): se vuelven a bajar de
`http://www.parlamentario.crm/expedientes/informe_sesiones/<N>.pdf` con
`herramientas/calibrar_informes.py`.

Relación con LEGIS-AI: `padron_diputados.json` resuelve quién es quién (con períodos reales y
homónimos) mejor que la inferencia de `tools/extraer_padron.py`; ver DESARROLLO.md §8, punto 9.
