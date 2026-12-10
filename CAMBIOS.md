# Cambios

## 2026-12-10 — Corrida de referencia con 56 diarios

- `hallazgos_50_diarios.csv` regenerada sobre los 56 diarios del corpus (antes 53): 846 hallazgos
  (antes 812) y 42 diarios con ERROR (antes 40). En los 53 de antes no cambió ningún hallazgo; los
  34 nuevos son de los 3 diarios sumados en oct-nov 2026: la III Sesión Especial del 07-12-2016 y
  las reuniones de la Comisión Legislativa Permanente del 14-11-2024 y del 29-01-2025.
- Los dos ERROR nuevos son falsos positivos del parser, documentados en DESARROLLO.md §8 (punto 11).
  No se tocó el código.
- La corrida de informes (`hallazgos_informes_sesion.csv`) no se regeneró.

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
