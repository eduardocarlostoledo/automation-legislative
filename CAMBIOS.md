# Cambios

## 2026-12-17 — Modo demostración de la web

- **`modo_demo.py`**: con `REVISOR_DEMO=1` la web ofrece para descargar un diario y un informe de muestra
  (25-06-2026), y se los revisa subiéndolos o con un clic. Abierta a quien tenga el enlace: sin campo de
  URL y con límites para los archivos que se suben.
- Web pensada primero para el celular (desde 330 px): métricas de a dos, pestañas en grilla, y en la demo
  los pasos ya hechos se pliegan para que el resultado quede a la vista.
- Pestañas, botones e interruptores más grandes en toda la web. Los análisis quedan en caché hasta 1 hora.
- `Dockerfile` y `.dockerignore` para publicarla. La imagen lleva sólo lo que usa la demo.
- `probar.py`, sección 9 (`python herramientas/probar.py demo`): no necesita el corpus.

## 2026-12-11 — Revisor de documentación legislativa, fase 3: versión taquigráfica y cruce con el diario

- **`revisor/documentos/vt.py`**: la versión taquigráfica.
  - Reutiliza el parser del diario y los controles que aplican al debate: asistencia, quórum, oradores,
    cierre.
  - Suma los suyos: puntos con marca ("- 5 -"), subpuntos y la lista de dictámenes del plan de labor.
  - Se registra como tipo `vt`.
- **Cruce con el diario de la misma sesión** (`cruzar_con_diario`, `python -m revisor DIARIO --vt VT`).
  Compara asistencia, horas, quórum, puntos e intervenciones, y no marca las convenciones de edición
  medidas: "Pasamos a tratar el Punto…", el rótulo que el diario agrega, párrafos unidos y el tipo
  antepuesto al título.
- **Calibrado sobre 25 versiones taquigráficas y 21 cruces**: 76 hallazgos, y **los 7 ERROR son
  reales**. El más importante: el 21-08-2025, el diario pone presentes a Puerta y Rovira, ausentes según
  la versión taquigráfica, y omite a Umfurer. Además, la errata "castro" de la plantilla de Taquigrafía
  se repite en 22 versiones.
- **Detección**: 25/25 versiones taquigráficas, 34/34 Boletines y 56/56 diarios.
- Diario: "Diputado ausente:" en singular. Si todos los "BOLETÍN DE ASUNTOS ENTRADOS…" van seguidos del
  cierre, no hay Boletín: la versión taquigráfica de la Comisión Permanente trae ese punto y no el
  Boletín. Las corridas del diario, del Boletín y de informes siguen idénticas byte a byte.
- `boletin.controlar_dictamenes`: la numeración de dictámenes queda compartida entre el Boletín y la
  versión taquigráfica.
- `herramientas/armar_corpus.py --tipo bae|vt` reemplaza a `armar_corpus_bae.py` y confirma el tipo por
  el contenido: en Z: había 6 diarios en armado con "VT" en el nombre.
- `herramientas/calibrar_vt.py`, `hallazgos_vt.csv` y `ESTRUCTURA_VT.md`.
- `probar.py`, sección 7: 9 pruebas con casos reales. 49/49 OK.

## 2026-12-11 — Revisor de documentación legislativa, fase 2: Boletín de Asuntos Entrados

- **`revisor/documentos/boletin.py`**: el Boletín suelto o dentro de un diario.
  - Lee título, encabezado de la sesión, secciones (en plural, en singular o "DECLARACIONES"),
    copetes, proyectos (tipo por copete, encabezado y fórmula; articulado; firma; fundamentos) y
    dictámenes del Despacho de Comisión.
  - **13 controles** `BAE_*` (ESTRUCTURA_BOLETIN.md §3) y detección del tipo `boletin`.
- **Calibrado sobre 88 Boletines**: 34 .docx sueltos de Z: y la zona del Boletín de 54 diarios; en
  total, 9.123 proyectos y 5.715 dictámenes.
  - **298 hallazgos**. **Los 42 ERROR, revisados a mano: los 42 son reales.** Entre ellos, copetes con
    el tipo equivocado (29), el D-70216/26 con dos proyectos distintos (28-05-2026), proyectos pegados
    dos veces y dictámenes repetidos o con erratas (XXIV por LXXIV).
  - Seis rondas de calibración, que corrigieron falsos positivos medidos: dictámenes sin guion o
    pegados, artículos citados de otra ley, BIS/TER, la ley transcripta después del "Comuníquese",
    secciones en singular, el título falso de la Comisión Permanente.
  - Se descartó el control del Orden del Día: en octubre de 2024 va corrido en uno, sistemáticamente.
- **Detección**: los 34 Boletines sueltos se reconocen como Boletín y los 56 diarios como diario. La
  detección del diario ahora exige la apertura **con** su fecha en palabras (`es_apertura`): un
  fundamento que empieza "En Posadas específicamente…" no es la apertura. Las corridas del diario y de
  informes siguen idénticas byte a byte.
- **`corpus/bae/`** (local, ignorado por git) y `herramientas/armar_corpus_bae.py` para armarlo y
  actualizarlo. Los archivos van con nombres neutros (fecha + "BAE"): los de Z: llevan el nombre de
  quien los armó y la corrida de referencia es pública. `ORIGEN.csv` (local) guarda el origen.
- `herramientas/calibrar_boletines.py` y la corrida de referencia `hallazgos_boletines.csv`.
- `herramientas/probar.py`, sección 6: 12 pruebas con casos reales del corpus. 40/40 OK.
- `ESTRUCTURA_BOLETIN.md`: estructura, reglas, cifras, errores reales y lo que falta.

## 2026-12-10 — Revisor de documentación legislativa, fase 1: núcleo común

Primer paso para revisar, además del diario, proyectos, dictámenes, leyes, versiones taquigráficas,
planes de labor y Boletines de Asuntos Entrados, cada uno calibrado como el diario
(DESARROLLO.md §5b).

- **Paquete `revisor/`**:
  - `nucleo/`: lo común a todos los tipos. Lectura de .docx, .txt (UTF-8 o Windows-1252) y .pdf
    (línea a línea, con página), texto y numerales, claves de expediente y sanción, padrón,
    hallazgos y comentarios de Word.
  - `documentos/diario.py` e `informe_sesion.py`: el revisor del diario y el cruce con el informe,
    movidos sin cambiar una línea de su lógica, cortando por líneas exactas.
  - `registro.py`: el contrato de un tipo de documento (`reconocer`, `revisar`, `catalogo`) y la
    detección automática del tipo. El diario es el primer tipo registrado.
  - `python -m revisor`: una línea de comandos para cualquier tipo, que detecta el tipo de cada
    documento.
- `estructura_diario.py` e `informe_sesion.py` quedan como **alias** del paquete: la web, las
  herramientas, las pruebas y los comandos de siempre funcionan igual.
- `Parrafo` suma `pagina` (para los PDF), con valor por defecto.
- **Verificado sin cambios de resultado**: la corrida de los 56 diarios y la de informes (con su
  resumen) salen idénticas byte a byte; `python -m revisor` da las mismas 829 filas y reconoce los 56
  diarios. Un Boletín, una versión taquigráfica y un informe en PDF no se confunden con un diario.
- `herramientas/probar.py`, sección 5: 8 pruebas del núcleo y del registro. 28/28 OK.

## 2026-12-10 — 56 diarios, cuatro falsos positivos corregidos, reporte por diario

### Corrida de referencia

- `hallazgos_50_diarios.csv` regenerada sobre los 56 diarios del corpus (antes 53). Los 3 diarios
  sumados en oct-nov 2026 (III Sesión Especial del 07-12-2016; Comisión Legislativa Permanente del
  14-11-2024 y del 29-01-2025) mostraron falsos positivos del parser con formatos poco comunes. Con
  las correcciones de abajo, la corrida queda en **829 hallazgos y 40 diarios con ERROR**: los mismos
  40 de la calibración. En los 53 diarios anteriores sólo desapareció un `VER_ILEGIBLE` falso.
- `hallazgos_informes_sesion.csv`: recalibrada; idéntica, sin ningún cambio.

### Corregido

- **Asistencia de un nombre por párrafo** (07-12-2016): la errata `petersen, Jorge Rubén` cortaba la
  lista (se leían 26 de 40) y daba un `QUORUM` ERROR falso, un `ASISTENCIA_TOTAL` y 15
  `ORADOR_DESCONOCIDO` de más. Ahora se lee y se avisa con el control nuevo `ASISTENCIA_FORMATO`.
- **Un punto del debate tomado como el Boletín** (14-11-2024): "BOLETÍN DE ASUNTOS ENTRADOS Y
  CUMPLIMIENTO DEL OBJETIVO DE LA SESIÓN" dejaba el cierre afuera y daba un `ZONA_CIERRE` falso.
- **`C.R./C.L.P.R.`** (resolución de la Comisión Permanente) no se leía ni en el Apéndice ni en su
  remisión: `VER_ILEGIBLE` falso en las dos versiones del diario del 29-01-2025.
- **Sumario que nombra a la Comisión Permanente** (07-12-2016): la sesión se tomaba como de la Comisión.

### Nuevo

- Control `ASISTENCIA_FORMATO` (AVISO). Son 48 controles del diario y 13 del cruce: 61 en total.
- `herramientas/probar.py`, sección 4: 7 pruebas de los formatos corregidos (fallan con el código
  anterior).
- `herramientas/reporte_errores.py` y `reportes/errores_diarios.md`: los errores de cada diario, por
  fecha y con el nombre del archivo, para corregirlos o informarlos.
- `herramientas/reporte_informes.py` y `reportes/errores_informes.md`: el cruce de cada informe de
  sesión con su diario, los informes sin cruzar (y por qué) y la lista de errores de los propios
  informes para informar a Asuntos Parlamentarios. `calibrar_informes.py` escribe además
  `hallazgos_informes_sesion.resumen.csv`; la corrida de hallazgos no cambia.
- Los dos reportes separan los errores **del propio informe** (`INF_AUTOR`, `INF_TIPO`,
  `INF_ILEGIBLE`) de las observaciones sobre el diario.
- Etiqueta git `revisor-2026-12-10`. El respaldo del revisor pasa a esta versión:
  `respaldo/revisor_2026-12-10/` reemplaza a `respaldo/revisor_2026-12-09/`, que queda en la
  etiqueta `revisor-2026-12-09`.

## 2026-12-09 — Repositorio

- `README.md` general, `.gitignore` y versiones fijas en `requirements-revisor.txt` (streamlit
  1.58.0, python-docx 1.2.0, pandas 3.0.2, pdfplumber 0.11.10), probadas con `probar.py`.
- Copia del revisor que funcionaba en `respaldo/revisor_2026-12-09/` (etiqueta git
  `revisor-2026-12-09`) y respaldo local de los diarios en `respaldo/diarios/`, fuera de git.

## 2026-09-28 — Padrón, expedientes del Boletín, informe de sesión

### Nuevo

- **Asistencia contra el padrón** (`padron_diputados.json`, 83 mandatos con desde/hasta; 40 en
  funciones hoy). Controles `ASISTENCIA_FALTA`, `ASISTENCIA_AJENO`, `ASISTENCIA_NOMBRE`,
  `PRESENTE_Y_AUSENTE`; `DIPUTADO_REPETIDO` identifica por persona, no por texto exacto.
  Contempla vacantes, homónimos y la Comisión Legislativa Permanente. Checklist por banca en la web.
- **Expedientes del Boletín en nivel 3**: `EXPTE_NIVEL` (por expediente o agrupado según la
  convención del diario; aviso si el nivel está a mano) y `EXPTE_INDICE` (contra el `toc 3`).
- **Informe de Sesión** (`informe_sesion.py`): lectura del PDF por archivo, número o URL de la
  intranet, y cruce con el diario. Controles `INF_*` (ESTRUCTURA_DIARIO.md §6).
- **`SANCION_NUMERO`**: los dos números de una misma sanción no coinciden.
- CLI: `--informe N`. Web: carga del informe, pestañas "Asistencia" e "Informe de sesión", CSV del
  cruce, los hallazgos del cruce también como comentarios de Word.
- `herramientas/`: `probar.py`, `calibrar_informes.py`, `comparar_corridas.py`, `proponer_padron.py`.
- `DESARROLLO.md` (esta guía) y este archivo.

### Corregido

- La lista de asistencia se leía hasta cientos de párrafos dentro del debate en los diarios con
  índice automático (`ps[:fin]` con `fin` = índice de párrafo, sobre una lista filtrada): el
  03-09-2026 daba 42 presentes.
- El Boletín no se detectaba cuando su título pasa de 80 caracteres (desde ago-2026): `ZONA_BOLETIN`
  5 → 1, y dos `SUBPUNTO_SALTO` falsos (dictámenes del Boletín leídos como subpuntos).
- `ESTILO` y "entra al índice" se miden por nivel de esquema efectivo: 1.406 → 146 avisos.
- Un número repetido distinto dentro de una sanción ya no abre una sanción nueva (corría el Apéndice).

### Cifras nuevas

53 diarios, 812 hallazgos, 40 con ERROR. 31 sesiones cruzadas con su informe: 2.672 sanciones,
97% sin observaciones. Errores reales nuevos: ESTRUCTURA_DIARIO.md §5.

## 2026-09-21 — Versión inicial

`estructura_diario.py`, `revisor_diario.py` y `ESTRUCTURA_DIARIO.md`: estructura por zonas,
controles de identidad, numeración, remisiones, Apéndice y texto sancionado, medidos sobre 50
diarios. (Fecha según los archivos; no hay historial de versiones.)
