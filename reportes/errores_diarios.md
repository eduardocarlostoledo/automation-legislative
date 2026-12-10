# Errores en los Diarios de Sesión

Generado el 10-12-2026 con `herramientas/reporte_errores.py` a partir de las corridas de referencia: **56 diarios** (`hallazgos_50_diarios.csv`) y el cruce con los informes de sesión (`hallazgos_informes_sesion.csv`; con observaciones en 28 informes, del N.° 365 al 400).

**Cómo leerlo**

- 🔴 **ERROR**: hay que corregir. 🟡 **REVISAR**: casi siempre es un error, pero tiene excepciones legítimas. ⚪ **AVISO**: formato; acá sólo se cuentan.
- **p.N** es el número de párrafo contando sólo los párrafos con texto (los vacíos no cuentan). Para ubicarlos en Word, subir el diario al revisor (`streamlit run revisor_diario.py`) y descargar "Diario con los hallazgos como comentarios de Word": cada uno queda al margen de su párrafo.
- El **cruce con el informe de sesión** compara el diario con la lista oficial de sanciones de la Dirección de Asuntos Parlamentarios. Los errores **del propio informe** (autores mal escritos, SOBRE TABLAS contradictorio, sanciones ilegibles) no son del diario: se cuentan aparte y se listan en [errores_informes.md](errores_informes.md).
- Algunas sesiones tienen más de un archivo (borrador y versión final): se listan todos; corregir el que va a la firma.
- Las reglas de cada control están en [ESTRUCTURA_DIARIO.md](../ESTRUCTURA_DIARIO.md) §5 y §6.

<a id="resumen"></a>

## Resumen

| | 🔴 ERROR | 🟡 REVISAR | ⚪ AVISO |
|---|---:|---:|---:|
| Controles del diario | 153 | 461 | 215 |
| Cruce con el informe de sesión (sobre el diario) | 31 | 51 | — |

Además, los informes de sesión tienen **38 errores propios**, que no son del diario: ver [errores_informes.md](errores_informes.md).

**40 de 56 diarios tienen al menos un ERROR** en sus controles (41 contando también el cruce con el informe).

### Los controles que más fallan

| Control | Gravedad | Hallazgos | Diarios | Qué significa |
|---|---|---:|---:|---|
| `VER_SIN_SANCION` | 🔴 ERROR | 50 | 14 | Una remisión '*Ver … en Apéndice' apunta a una sanción que no está en el Apéndice. |
| `TEXTO_SANCION` | 🔴 ERROR | 36 | 21 | El texto sancionado en el Apéndice difiere del texto aprobado (dictamen de comisión). |
| `PUNTO_SALTO` | 🔴 ERROR | 25 | 14 | La numeración de los puntos salta un número. |
| `INF_SIN_SANCION` | 🔴 ERROR | 20 | 6 | El informe registra una sanción que el Apéndice del diario no tiene. |
| `INF_EXPTE_CRUZADO` | 🔴 ERROR | 10 | 9 | La remisión '*Ver' a una sanción está en el punto de OTRO expediente que el que dice el informe. |
| `PUNTO_REPETIDO` | 🔴 ERROR | 6 | 6 | Un número de punto está dos veces. |
| `SUBPUNTO_SALTO` | 🔴 ERROR | 5 | 2 | La numeración romana de los subpuntos salta un número. |
| `VER_PERIODO` | 🔴 ERROR | 5 | 5 | Remisiones con el período equivocado (típico: la plantilla del período anterior). |
| `ORADOR_AUSENTE` | 🔴 ERROR | 4 | 3 | Habla un diputado que la portada lista como ausente. |
| `FECHA` | 🔴 ERROR | 3 | 3 | La fecha de la portada, la de la acotación de apertura y la de las sanciones ('Dada en la Sala…') deben coincidir. |
| `QUORUM` | 🔴 ERROR | 3 | 3 | El quórum declarado en la apertura no coincide con la lista de Diputados Presentes. |
| `SANCION_NUMERO` | 🔴 ERROR | 3 | 2 | Una sanción del Apéndice lleva dos números distintos (el del título y el que se repite después de 'DECLARA'/'RESUELVE'). |
| `VER_TIPO` | 🔴 ERROR | 3 | 3 | La remisión dice 'Declaración' y el número es de una Resolución (o al revés). |
| `CIERRE_SIN_HORA` | 🔴 ERROR | 2 | 2 | Se levanta la sesión pero falta la acotación '- Era la hora …'. |
| `NUMERO_SESION` | 🔴 ERROR | 2 | 2 | El número de sesión de la portada ('V Sesión') no coincide con el que declara el presidente ('quinta sesión'). |
| `PERIODO` | 🔴 ERROR | 2 | 2 | El Período Legislativo de la portada ('LIV') no coincide con el de la apertura ('quincuagésimo cuarto'). |
| `ASISTENCIA_FALTA` | 🔴 ERROR | 1 | 1 | Un diputado en funciones (padrón) no figura ni en Presentes ni en Ausentes. |
| `ASISTENCIA_NOMBRE` | 🔴 ERROR | 1 | 1 | Apellido o nombres escritos distinto que en el padrón (ERROR si es errata del apellido). |
| `INF_NATURALEZA` | 🔴 ERROR | 1 | 1 | La declaración sancionada no declara lo mismo que el informe ('Interés Provincial' vs 'beneplácito'). |
| `ORADOR_FORMATO` | 🔴 ERROR | 1 | 1 | Rótulo de intervención mal formado: el apellido de quien preside va entre paréntesis. |
| `ZONA_CIERRE` | 🔴 ERROR | 1 | 1 | No se encontró el cierre de la sesión. |
| `TEXTO_SANCION` | 🟡 REVISAR | 157 | 38 | El texto sancionado en el Apéndice difiere del texto aprobado (dictamen de comisión). |
| `SANCION_HUERFANA` | 🟡 REVISAR | 103 | 29 | Una sanción del Apéndice no tiene ninguna remisión en el cuerpo. |
| `EXPTE_NIVEL` | 🟡 REVISAR | 83 | 32 | Un 'EXPTE. D-…' del Boletín no está en Título 3: no sale en el índice ni en los marcadores del PDF. |
| `VER_DUPLICADO` | 🟡 REVISAR | 37 | 17 | La misma sanción está citada más de una vez. |
| `INF_SIN_REMISION` | 🟡 REVISAR | 23 | 15 | El expediente sancionado según el informe se trata en el diario, pero sin su '*Ver … en Apéndice'. |
| `INF_EXPTE_ANIO` | 🟡 REVISAR | 18 | 6 | El expediente de la remisión y el del informe tienen el mismo número y distinto año: errata en uno de los dos. |
| `QUORUM` | 🟡 REVISAR | 16 | 16 | El quórum declarado en la apertura no coincide con la lista de Diputados Presentes. |
| `VER_ILEGIBLE` | 🟡 REVISAR | 16 | 9 | Remisión incompleta o mal escrita: no se puede leer el número. |
| `ORADOR_DESCONOCIDO` | 🟡 REVISAR | 12 | 4 | El orador no está en la lista de asistencia: errata del apellido o invitado. |
| `SUBPUNTO_CONTINUA` | 🟡 REVISAR | 11 | 9 | Un subpunto continúa la numeración de otro punto (¿quedó mal ubicado?). |
| `CIERRE_MULTIPLE` | 🟡 REVISAR | 8 | 8 | Más de un 'Era la hora' en el debate (¿cuarto intermedio?). |
| `SANCION_SALTO` | 🟡 REVISAR | 8 | 6 | La serie de sanciones del Apéndice salta un número. |
| `INF_EXPTE_AUSENTE` | 🟡 REVISAR | 3 | 3 | El informe dice que el expediente se sancionó en esta sesión y el diario no lo nombra. |
| `INF_EXPTE_DISTINTO` | 🟡 REVISAR | 3 | 3 | La remisión está en un punto que nombra otro expediente, que no figura en el informe: probable errata del número. |
| `INF_SESION` | 🟡 REVISAR | 2 | 2 | El informe de sesión es de otra fecha, número de sesión o período que el diario. |
| `PALABRA_GENERO` | 🟡 REVISAR | 2 | 2 | 'Tiene la palabra la diputada…' seguido de 'Sr.' (o al revés). |
| `PALABRA_OTRO` | 🟡 REVISAR | 2 | 2 | Se da la palabra a un diputado y la intervención siguiente es de otro. |
| `ZONA_BOLETIN` | 🟡 REVISAR | 2 | 2 | El diario no incluye el Boletín de Asuntos Entrados. |
| `ZONA_SANCIONES` | 🟡 REVISAR | 2 | 2 | El diario no incluye el Apéndice de Sanciones. |
| `HORA_CIERRE` | 🟡 REVISAR | 1 | 1 | La hora de cierre no es posterior a la de apertura (¿formato 12 h?). |
| `INF_NO_INFORMADA` | 🟡 REVISAR | 1 | 1 | El Apéndice tiene una sanción que el informe de sesión no registra. |
| `INF_TEMA` | 🟡 REVISAR | 1 | 1 | El texto sancionado no se parece al tema que registra el informe. |
| `PRESIDENTE` | 🟡 REVISAR | 1 | 1 | Preside alguien que no figura entre las autoridades de la portada (suele ser un resto de la plantilla anterior). |

### Por diario

| Fecha | Diario | Sesión | 🔴 | 🟡 | ⚪ | Cruce 🔴 / 🟡 |
|---|---|---|---:|---:|---:|---|
| 07-12-2016 | [DIARIO 07-12-2016 III SESION ESPECIAL (intranet 249).docx](#d01) |  |  | 12 | 2 |  |
| 24-05-2023 | [diario 24-05-2023.docx](#d02) | I Sesión Ordinaria | 1 | 12 | 6 |  |
| 01-06-2023 | [Diario completo 01-06-2023.docx](#d03) | II Sesión Ordinaria |  | 15 | 89 |  |
| 08-06-2023 | [VT 08-06-2023 COMPLETO.docx](#d04) | III Sesión Ordinaria | 2 | 7 | 1 |  |
| 15-06-2023 | [DIARIO 15-06-2023 COMPLETO.docx](#d05) | II Sesión Ordinaria | 8 | 16 | 7 |  |
| 22-06-2023 | [DIARIO 230622 COMPLETO.docx](#d06) | VI Sesión Ordinaria | 5 | 7 | 11 |  |
| 29-06-2023 | [DIARIO VT 29-06-2023 COMPLETO.docx](#d07) | VI Sesión Ordinaria | 1 | 10 | 3 |  |
| 06-07-2023 | [Diario completo 06-07-2023.docx](#d08) | VII Sesión Ordinaria | 4 | 18 | 1 |  |
| 31-08-2023 | [DIARIO 31-08-2023 COMPLETO.docx](#d09) | VIII Sesión Ordinaria | 10 | 19 | 2 |  |
| 07-09-2023 | [DIARIO VT 07-09-2023 COMPLETO.docx](#d10) | IX Sesión Ordinaria | 6 | 11 | 1 |  |
| 14-09-2023 | [DIARIO 14-09-2023 - COMPLETO.docx](#d11) |  | 4 | 37 | 5 |  |
| 21-09-2023 | [Diario VT 21-09-2023 COMPLETO.docx](#d12) | XI Sesión Ordinaria |  | 14 | 1 |  |
| 05-10-2023 | [DIARIO 05-10-2023.docx](#d13) |  | 11 | 11 | 20 |  |
| 04-07-2024 | [IX ORDINARIA 4 DE JULIO DE 2024.docx](#d14) | IX Sesión Ordinaria |  | 5 | 1 |  |
| 11-07-2024 | [X ORDINARIA 11 DE JULIO DE 2024.docx](#d15) | X Sesión Ordinaria | 3 | 7 | 1 |  |
| 22-08-2024 | [XI ORDINARIA 22 DE AGOSTO 2024.docx](#d16) | XI Sesión Ordinaria | 2 | 7 | 1 |  |
| 29-08-2024 | [XII ORDINARIA 29 DE AGOSTO 2024.docx](#d17) | XII Sesión Ordinaria | 4 | 4 |  |  |
| 05-09-2024 | [XIII ORDINARIA 5 DE SEPTIEMBRE 2024.docx](#d18) | XIII Sesión Ordinaria | 1 | 23 |  |  |
| 12-09-2024 | [XIV ORDINARIA 12 DE SEPTIEMBRE 2024.docx](#d19) | XIV Sesión Ordinaria |  | 4 |  |  |
| 26-09-2024 | [XV ORDINARIA 26 DE SEPTIEMBRE DE 2024.docx](#d20) | XV Sesión Ordinaria | 5 | 9 | 5 | 1 / 1 |
| 03-10-2024 | [XVI ORDINARIA 3 DE OCTUBRE DE 2024.docx](#d21) | XVI Sesión Ordinaria | 6 | 4 | 2 |  |
| 10-10-2024 | [XVII ORDINARIA 10 DE OCTUBRE DE 2024.docx](#d22) | XVII Sesión Ordinaria | 1 | 8 | 2 | 0 / 2 |
| 17-10-2024 | [XVIII ORDINARIA 17 DE OCTUBRE DE 2024.docx](#d23) | XVIII Sesión Ordinaria | 3 | 7 | 2 | 1 / 1 |
| 24-10-2024 | [XIX ORDINARIA 24 DE OCTUBRE DE 2024 latest.docx](#d24) | XIX Sesión Ordinaria | 1 | 6 | 1 |  |
| 31-10-2024 | [ULTIMA ORDINARIA 31-10-2024.docx](#d25) | XX Sesión Ordinaria | 6 | 11 | 1 | 0 / 2 |
| 14-11-2024 | [CLP 1 SESION 1 REUNION 14 NOV 2024.docx](#d26) | Comisión Legislativa Permanente |  | 1 |  |  |
| 29-01-2025 | [CLP II REUNION II SESION 29-01-2025.docx](#d27) | Comisión Legislativa Permanente |  | 3 |  |  |
| 29-01-2025 | [Diario 29-01-2025 completo con resolución.docx](#d28) | Comisión Legislativa Permanente |  | 3 |  |  |
| 08-05-2025 | [I ORDINARIA 08-05-2025 FINAL.docx](#d29) | I Sesión Ordinaria | 2 | 14 | 1 | 3 / 3 |
| 15-05-2025 | [II ORDINARIA 15 MAYO 2025.docx](#d30) | II Sesión Ordinaria | 4 | 8 | 3 | 2 / 10 |
| 26-06-2025 | [Diario D 250626 final.docx](#d31) | III Sesión Ordinaria | 10 | 3 | 2 | 6 / 5 |
| 03-07-2025 | [VI ORDINARIA VI REUNION 03 07 2025.docx](#d32) | IV Sesión Ordinaria | 4 | 8 | 1 | 1 / 5 |
| 10-07-2025 | [V ORDINARIA VII REUNION 10 JUL 2025.docx](#d33) | V Sesión Ordinaria | 8 | 9 | 2 | 0 / 3 |
| 21-08-2025 | [Diario VT- 21-08-2025 COMPLETO.docx](#d34) |  | 6 | 16 | 1 | 0 / 5 |
| 28-08-2025 | [VII ORDINARIA 28 08 25.docx](#d35) | VII Sesión Ordinaria | 1 | 5 | 2 |  |
| 04-09-2025 | [VIII ORDINARIA 04 09 25.docx](#d36) | VIII Sesión Ordinaria | 11 | 10 | 3 | 10 / 0 |
| 11-09-2025 | [Diario D 250911 COMPLETO TERMINADO.docx](#d37) | IX Sesión Ordinaria | 1 | 4 | 1 | 1 / 0 |
| 18-09-2025 | [D 250918 COMPLETO TERMINADO.docx](#d38) | X Sesión Ordinaria | 1 | 11 |  | 0 / 2 |
| 25-09-2025 | [D 250925 COMPLETO TERMINADO.docx](#d39) | XI Sesión Ordinaria |  | 12 | 1 |  |
| 02-10-2025 | [Diario 251002 COMPLETO TERMINADO.docx](#d40) | XII Sesión Ordinaria | 1 | 3 | 1 |  |
| 09-10-2025 | [DIARIO 251009 COMPLETO TERMINADO.docx](#d41) | XIII Sesión Ordinaria | 2 | 10 | 2 | 1 / 2 |
| 07-01-2026 | [Sesion 07-01-26(1).docx](#d42) | I Sesión Comisión · Comisión Legislativa Permanente |  | 3 | 1 |  |
| 07-05-2026 | [07 MAY 2026 ORDINARIA.docx](#d43) | I Sesión Ordinaria |  | 4 | 1 | 0 / 3 |
| 14-05-2026 | [IV ORDINARIA 14 MAY 2026.docx](#d44) | II Sesión Ordinaria | 1 | 1 | 1 | 0 / 1 |
| 21-05-2026 | [Diario 21-05-26 TERMINADO.docx](#d45) | III Sesión Ordinaria | 4 | 4 | 1 | 1 / 2 |
| 28-05-2026 | [DIARIO 28-05-2026 FALTA INCORP.docx](#d46) | IV Sesión Ordinaria | 5 | 1 | 1 |  |
| 28-05-2026 | [Diario 28-05-2026 TERMINADO.docx](#d47) | IV Sesión Ordinaria | 1 | 1 | 1 |  |
| 04-06-2026 | [Diario 04-06-2026 TERMINADO.docx](#d48) | V Sesión Ordinaria |  | 4 | 5 |  |
| 11-06-2026 | [Diario 110626 TERMINADO EDUARDO.docx](#d49) | VI Sesión Ordinaria | 2 | 3 |  |  |
| 18-06-2026 | [DIARIO VT 18-06-2026.docx](#d50) | VII Sesión Ordinaria | 3 | 3 | 1 | 2 / 0 |
| 25-06-2026 | [DIARIO 25-06-2026 PARA SUBIR SISTEMA.docx](#d51) | VIII Sesión Ordinaria |  |  | 2 | 1 / 2 |
| 02-07-2026 | [DIARIO 02-07-2026.docx](#d52) | IX Sesión Ordinaria |  | 3 | 11 |  |
| 13-08-2026 | [DIARIO 13 08 26 VT.docx](#d53) | X Sesión Ordinaria | 1 | 6 | 1 | 1 / 0 |
| 20-08-2026 | [DIARIO 20 08 26 VT.docx](#d54) | XI Sesión Ordinaria |  | 4 | 2 |  |
| 27-08-2026 | [DIARIO 27 08 26 VT BAE LISTO.docx](#d55) | XII Sesión Ordinaria | 1 | 9 | 1 | 0 / 1 |
| 03-09-2026 | [XIII ORDINARIA 03 09 2026.docx](#d56) | XIII Sesión Ordinaria |  | 11 | 1 | 0 / 1 |

Cruce vacío: el diario no tiene observaciones en el cruce, o no hay un informe de sesión de esa fecha.

## Detalle por diario

<a id="d01"></a>

### 07-12-2016 · DIARIO 07-12-2016 III SESION ESPECIAL (intranet 249).docx

🔴 0 · 🟡 12 · ⚪ 2 · [↑ resumen](#resumen)

**🟡 Para revisar (12)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | todo el diario | `ZONA_BOLETIN` | El diario no incluye 'BOLETÍN DE ASUNTOS ENTRADOS' |
| 2 | p.70 | `QUORUM` | Quórum de apertura 37, la portada lista 40 (¿llegaron 3 después?) |
| 3 | p.144 | `CIERRE_MULTIPLE` | 3 acotaciones 'Era la hora' en el debate (¿cuarto intermedio?) |
| 4 | p.438 | `ORADOR_DESCONOCIDO` | 'Sr. Manitto' no está en la lista de asistencia (¿errata o invitado?) |
| 5 | p.442 | `ORADOR_DESCONOCIDO` | 'Sr. Cáceres' no está en la lista de asistencia (¿errata o invitado?) |
| 6 | p.446 | `ORADOR_DESCONOCIDO` | 'Sra. López' no está en la lista de asistencia (¿errata o invitado?) |
| 7 | p.450 | `ORADOR_DESCONOCIDO` | 'Sr. Iturrieta' no está en la lista de asistencia (¿errata o invitado?) |
| 8 | p.454 | `ORADOR_DESCONOCIDO` | 'Sra. Morales' no está en la lista de asistencia (¿errata o invitado?) |
| 9 | p.459 | `ORADOR_DESCONOCIDO` | 'Sra. Le Gentil' no está en la lista de asistencia (¿errata o invitado?) |
| 10 | p.463 | `ORADOR_DESCONOCIDO` | 'Sr. Peroni' no está en la lista de asistencia (¿errata o invitado?) |
| 11 | p.467 | `ORADOR_DESCONOCIDO` | 'Sra. Pérez' no está en la lista de asistencia (¿errata o invitado?) |
| 12 | p.471 | `ORADOR_DESCONOCIDO` | 'Sr. Marinoni' no está en la lista de asistencia (¿errata o invitado?) |

**⚪ Avisos de formato**: `ASISTENCIA_FORMATO` ×2

<a id="d02"></a>

### 24-05-2023 · diario 24-05-2023.docx

I Sesión Ordinaria · 🔴 1 · 🟡 12 · ⚪ 6 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.590 | `PUNTO_SALTO` | Del punto 14 se pasa al 10 |

**🟡 Para revisar (12)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.26 | `QUORUM` | Quórum de apertura 36, la portada lista 37 (¿llegaron 1 después?) |
| 3 | p.99 | `CIERRE_MULTIPLE` | 2 acotaciones 'Era la hora' en el debate (¿cuarto intermedio?) |
| 4 | p.110 | `VER_DUPLICADO` | C.R./R. 5-2023/24 citada 2 veces (párrafos 103, 110) |
| 5 | p.15017 | `EXPTE_NIVEL` | D-61566/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 6 | p.15359 | `EXPTE_NIVEL` | D-61962/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 7 | p.15377 | `EXPTE_NIVEL` | D-61963/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 8 | p.15440 | `EXPTE_NIVEL` | D-62010/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 9 | p.15462 | `EXPTE_NIVEL` | D-62019/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 10 | p.16298 | `EXPTE_NIVEL` | D-62074/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 11 | p.16309 | `EXPTE_NIVEL` | D-61294/22 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 12 | p.16606 | `EXPTE_NIVEL` | D-61961/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 13 | p.17415 | `SANCION_HUERFANA` | C.R./R. 1-2023/24 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `ESTILO` ×5 · `EXPTE_NIVEL` ×1

<a id="d03"></a>

### 01-06-2023 · Diario completo 01-06-2023.docx

II Sesión Ordinaria · 🔴 0 · 🟡 15 · ⚪ 89 · [↑ resumen](#resumen)

**🟡 Para revisar (15)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.25 | `QUORUM` | Quórum de apertura 35, la portada lista 40 (¿llegaron 5 después?) |
| 2 | p.373 | `VER_DUPLICADO` | C.R./D. S/T 2-2023/24 citada 2 veces (párrafos 148, 373) |
| 3 | p.381 | `VER_DUPLICADO` | C.R./D. S/T 3-2023/24 citada 2 veces (párrafos 155, 381) |
| 4 | p.389 | `VER_DUPLICADO` | C.R./D. S/T 4-2023/24 citada 2 veces (párrafos 161, 389) |
| 5 | p.397 | `VER_DUPLICADO` | C.R./D. S/T 5-2023/24 citada 2 veces (párrafos 167, 397) |
| 6 | p.405 | `VER_DUPLICADO` | C.R./D. S/T 6-2023/24 citada 2 veces (párrafos 186, 405) |
| 7 | p.413 | `VER_DUPLICADO` | C.R./D. S/T 7-2023/24 citada 2 veces (párrafos 201, 413) |
| 8 | p.421 | `VER_DUPLICADO` | C.R./D. S/T 8-2023/24 citada 2 veces (párrafos 221, 421) |
| 9 | p.429 | `VER_DUPLICADO` | C.R./D. S/T 9-2023/24 citada 2 veces (párrafos 262, 429) |
| 10 | p.6551 | `SANCION_HUERFANA` | C.R./R. 7-2023/24 está en el Apéndice y nada remite a ella |
| 11 | p.6558 | `SANCION_HUERFANA` | C.R./R. 8-2023/24 está en el Apéndice y nada remite a ella |
| 12 | p.6565 | `SANCION_HUERFANA` | C.R./R. 9-2023/24 está en el Apéndice y nada remite a ella |
| 13 | p.6778 | `TEXTO_SANCION` | C.R./D. 26-2023/24 difiere del texto aprobado en el punto 56 (similitud 84%): aprobado «…poder ejecutivo provincial escuela n 660…» / sancionado «…poder ejecutivo provincial supervision zona 2 de obera y a la escuela n 660…» |
| 14 | p.6820 | `TEXTO_SANCION` | C.R./D. 33-2023/24 difiere del texto aprobado en el punto 63 (similitud 90%): aprobado «…del fallecimiento del ex presidente nestor carlos kirchner…» / sancionado «…del fallecimiento del expresidente de la nacion doctor nestor carlos kirchner…» |
| 15 | p.6838 | `TEXTO_SANCION` | C.R./D. 36-2023/24 difiere del texto aprobado en el punto 66 (similitud 84%): aprobado «…que se realizo el dias 13…» / sancionado «…que se realizo en la ciudad de posadas el 13 de…» |

**⚪ Avisos de formato**: `ESTILO` ×88 · `EXPTE_NIVEL` ×1

<a id="d04"></a>

### 08-06-2023 · VT 08-06-2023 COMPLETO.docx

III Sesión Ordinaria · 🔴 2 · 🟡 7 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (2)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.320 | `SUBPUNTO_SALTO` | Punto 13: de L se pasa a LII |
| 2 | p.9620 | `TEXTO_SANCION` | C.R./D. 94-2023/24 difiere del texto aprobado en el punto 64 (similitud 52%): aprobado «…por el remate de ganaderia menor…» / sancionado «…por el remate aniversario de la asociacion…» |

**🟡 Para revisar (7)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 3 | p.8222 | `EXPTE_NIVEL` | D-62315/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 4 | p.8253 | `EXPTE_NIVEL` | D-62347/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 5 | p.9515 | `TEXTO_SANCION` | C.R./D. 79-2023/24 difiere del texto aprobado en el punto 49 (similitud 79%): aprobado «…beneplacito por el 84 aniversario de la…» / sancionado «…beneplacito por el 81 er aniversario de la…» |
| 6 | p.9641 | `TEXTO_SANCION` | C.R./D. 97-2023/24 difiere del texto aprobado en el punto 67 (similitud 88%): aprobado «…provincial del anana realizado en la localidad…» / sancionado «…provincial del anana realizada en la localidad…» |
| 7 | p.9690 | `TEXTO_SANCION` | C.R./D. 104-2023/24 difiere del texto aprobado en el punto 74 (similitud 88%): aprobado «…se dictara en parque rural de…» / sancionado «…se dictara en el parque rural de…» |
| 8 | p.9858 | `TEXTO_SANCION` | C.R./D. 128-2023/24 difiere del texto aprobado en el punto 98 (similitud 89%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 9 | p.9977 | `TEXTO_SANCION` | C.R./D. 145-2023/24 difiere del texto aprobado en el punto 115 (similitud 88%): aprobado «…por la 1 era edicion de los…» / sancionado «…por la 1 a edicion de los…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

<a id="d05"></a>

### 15-06-2023 · DIARIO 15-06-2023 COMPLETO.docx

II Sesión Ordinaria · 🔴 8 · 🟡 16 · ⚪ 7 · [↑ resumen](#resumen)

**🔴 Errores (8)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.27 | `FECHA` | Fechas que no coinciden: portada=2023-06-01, apertura=2023-06-15, sanciones=2023-06-15 |
| 2 | p.27 | `NUMERO_SESION` | Portada: sesión 2; el presidente declara abierta la sesión 4 |
| 3 | p.27 | `QUORUM` | El presidente declara 38 presentes; la portada lista sólo 37 |
| 4 | p.66 | `ORADOR_AUSENTE` | 'Sra. Torres' habla, pero la portada lo/la lista como ausente |
| 5 | p.6669 | `TEXTO_SANCION` | C.R./D. 218-2023/24 difiere del texto aprobado en el punto 47 (similitud 60%): aprobado «…provincial el proyecto arte hombre y…» / sancionado «…provincial el proyecto para fortalecer la profesion de la lutheria arte hombre y…» |
| 6 | p.6970 | `TEXTO_SANCION` | C.R./D. 261-2023/24 difiere del texto aprobado en el punto 96 (similitud 54%): aprobado «…su beneplacito por la inauguracion del…» / sancionado «…su beneplacito por el evento misiones corre por el autismo que en el marco del dia…» |
| 7 | p.7068 | `TEXTO_SANCION` | C.R./D. 275-2023/24 difiere del texto aprobado en el punto 104 (similitud 51%): aprobado «…primero su beneplacito por el dia…» / sancionado «…primero su homenaje por el 55…» |
| 8 | p.7075 | `TEXTO_SANCION` | C.R./D. 276-2023/24 difiere del texto aprobado en el punto 105 (similitud 45%): aprobado «…primero su homenaje por el 55…» / sancionado «…primero su beneplacito por el dia…» |

**🟡 Para revisar (16)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 9 | p.2546 | `VER_DUPLICADO` | C.R./D. 233-2023/24 citada 2 veces (párrafos 2250, 2546) |
| 10 | p.2573 | `VER_DUPLICADO` | C.R./D. 234-2023/24 citada 2 veces (párrafos 2277, 2573) |
| 11 | p.2598 | `VER_DUPLICADO` | C.R./D. 235-2023/24 citada 2 veces (párrafos 2302, 2598) |
| 12 | p.2632 | `VER_DUPLICADO` | C.R./D. 236-2023/24 citada 2 veces (párrafos 2336, 2632) |
| 13 | p.2662 | `VER_DUPLICADO` | C.R./D. 237-2023/24 citada 2 veces (párrafos 2366, 2662) |
| 14 | p.2687 | `VER_DUPLICADO` | C.R./D. 238-2023/24 citada 2 veces (párrafos 2391, 2687) |
| 15 | p.2736 | `VER_DUPLICADO` | C.R./D. 239-2023/24 citada 2 veces (párrafos 2440, 2736) |
| 16 | p.2761 | `VER_DUPLICADO` | C.R./D. 240-2023/24 citada 2 veces (párrafos 2465, 2761) |
| 17 | p.2784 | `VER_DUPLICADO` | C.R./D. 241-2023/24 citada 2 veces (párrafos 2488, 2784) |
| 18 | p.2817 | `VER_DUPLICADO` | C.R./D. 242-2023/24 citada 2 veces (párrafos 2521, 2817) |
| 19 | p.3599 | `VER_DUPLICADO` | C.R./D. 261-2023/24 citada 2 veces (párrafos 3382, 3599) |
| 20 | p.6145 | `EXPTE_NIVEL` | D-62504/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 21 | p.6606 | `TEXTO_SANCION` | C.R./D. 209-2023/24 difiere del texto aprobado en el punto 38 (similitud 85%): aprobado «…primero de interes provincial el 9 congreso…» / sancionado «…primero su beneplacito por el 9 congreso…» |
| 22 | p.6823 | `TEXTO_SANCION` | C.R./D. 240-2023/24 difiere del texto aprobado en el punto 69 (similitud 85%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 23 | p.7012 | `SANCION_HUERFANA` | C.R./D. 267-2023/24 está en el Apéndice y nada remite a ella |
| 24 | p.7159 | `TEXTO_SANCION` | C.R./D. 288-2023/24 difiere del texto aprobado en el punto 117 (similitud 90%): aprobado «…del colegio de profesionales de enfermeria…» / sancionado «…del colegio de los profesionales de enfermeria…» |

**⚪ Avisos de formato**: `ESTILO` ×6 · `EXPTE_NIVEL` ×1

<a id="d06"></a>

### 22-06-2023 · DIARIO 230622 COMPLETO.docx

VI Sesión Ordinaria · 🔴 5 · 🟡 7 · ⚪ 11 · [↑ resumen](#resumen)

**🔴 Errores (5)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.26 | `FECHA` | Fechas que no coinciden: portada=2022-06-09, apertura=2023-06-22, sanciones=2023-06-22 |
| 2 | p.26 | `NUMERO_SESION` | Portada: sesión 6; el presidente declara abierta la sesión 5 |
| 3 | p.26 | `PERIODO` | Portada: período 50; apertura: período 51 |
| 4 | p.896 | `VER_SIN_SANCION` | Remite a Ley XVI - N.° 184, que no está en el Apéndice |
| 5 | p.4048 | `TEXTO_SANCION` | C.R./D. 306-2023/24 difiere del texto aprobado en el punto 38 (similitud 33%): aprobado «…su beneplacito por la exportacion de…» / sancionado «…su beneplacito por el aniversario del servicio penitenciario provincial que se celebra el 17 de abril…» |

**🟡 Para revisar (7)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 6 | p.279 | `CIERRE_MULTIPLE` | 2 acotaciones 'Era la hora' en el debate (¿cuarto intermedio?) |
| 7 | p.965 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Resolución,' |
| 8 | p.3901 | `SANCION_HUERFANA` | Ley XVII - N.° 184 está en el Apéndice y nada remite a ella |
| 9 | p.3920 | `SANCION_HUERFANA` | C.R./R. 13-2023/24 está en el Apéndice y nada remite a ella |
| 10 | p.4005 | `TEXTO_SANCION` | C.R./D. 300-2023/24 difiere del texto aprobado en el punto 32 (similitud 88%): aprobado «…de posadas el dia 4 de junio…» / sancionado «…de posadas el 4 de junio…» |
| 11 | p.4055 | `TEXTO_SANCION` | C.R./D. 307-2023/24 difiere del texto aprobado en el punto 39 (similitud 88%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 12 | p.4062 | `TEXTO_SANCION` | C.R./D. 308-2023/24 difiere del texto aprobado en el punto 40 (similitud 85%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |

**⚪ Avisos de formato**: `ESTILO` ×10 · `EXPTE_NIVEL` ×1

<a id="d07"></a>

### 29-06-2023 · DIARIO VT 29-06-2023 COMPLETO.docx

VI Sesión Ordinaria · 🔴 1 · 🟡 10 · ⚪ 3 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.463 | `PUNTO_SALTO` | Del punto 19 se pasa al 21 |

**🟡 Para revisar (10)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.3733 | `EXPTE_NIVEL` | D-62561/23 está en 'Heading 2' (nivel 2), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 3 | p.5829 | `SANCION_HUERFANA` | C.R./R. 14-2023/24 está en el Apéndice y nada remite a ella |
| 4 | p.5835 | `SANCION_HUERFANA` | C.R./R. 15-2023/24 está en el Apéndice y nada remite a ella |
| 5 | p.6031 | `TEXTO_SANCION` | C.R./D. 361-2023/24 difiere del texto aprobado en el punto 45 (similitud 87%): aprobado «…la academia genesis segundo remitir copia…» / sancionado «…la academia genesis instituto de arte de la ciudad de jardin america segundo remitir copia…» |
| 6 | p.6073 | `TEXTO_SANCION` | C.R./D. 367-2023/24 difiere del texto aprobado en el punto 51 (similitud 83%): aprobado «…martin de moussy a celebrarse el 29 de…» / sancionado «…martin de moussy y por las actividades conmemorativas que se realizan el 29 de…» |
| 7 | p.6094 | `TEXTO_SANCION` | C.R./D. 370-2023/24 difiere del texto aprobado en el punto 54 (similitud 83%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 8 | p.6101 | `TEXTO_SANCION` | C.R./D. 371-2023/24 difiere del texto aprobado en el punto 55 (similitud 85%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 9 | p.6115 | `TEXTO_SANCION` | C.R./D. 373-2023/24 difiere del texto aprobado en el punto 57 (similitud 90%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 10 | p.6122 | `TEXTO_SANCION` | C.R./D. 374-2023/24 difiere del texto aprobado en el punto 58 (similitud 89%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 11 | p.6242 | `TEXTO_SANCION` | C.R./D. 391-2023/24 difiere del texto aprobado en el punto 75 (similitud 82%): aprobado «…la bandera nacional del liceo naval militar…» / sancionado «…la bandera nacional y las actividades conmemorativas realizadas en el liceo naval militar…» |

**⚪ Avisos de formato**: `ESTILO` ×2 · `EXPTE_NIVEL` ×1

<a id="d08"></a>

### 06-07-2023 · Diario completo  06-07-2023.docx

VII Sesión Ordinaria · 🔴 4 · 🟡 18 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1825 | `VER_SIN_SANCION` | Remite a C.R./D. 429-2023/24, que no está en el Apéndice |
| 2 | p.2266 | `PUNTO_SALTO` | Del punto 66 se pasa al 68 |
| 3 | p.3670 | `VER_SIN_SANCION` | Remite a C.R./D. 48-2023/24, que no está en el Apéndice |
| 4 | p.7143 | `TEXTO_SANCION` | C.R./D. 444-2023/24 difiere del texto aprobado en el punto 66 (similitud 32%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |

**🟡 Para revisar (18)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 5 | todo el diario | `SANCION_SALTO` | C.R./D. salta de 428 a 430-2023/24 |
| 6 | p.27 | `QUORUM` | Quórum de apertura 38, la portada lista 39 (¿llegaron 1 después?) |
| 7 | p.673 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Ley, IX- Nº 12, en Apéndice' |
| 8 | p.1037 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Declaración C.R./D. 405-2023/2, en Apéndice.' |
| 9 | p.4841 | `EXPTE_NIVEL` | D-62683/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 10 | p.5127 | `EXPTE_NIVEL` | D-62670/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 11 | p.5292 | `EXPTE_NIVEL` | D-62641/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 12 | p.6748 | `SANCION_HUERFANA` | Ley IX - N.° 13 está en el Apéndice y nada remite a ella |
| 13 | p.6768 | `SANCION_HUERFANA` | Ley XVII - N.° 187 está en el Apéndice y nada remite a ella |
| 14 | p.6877 | `SANCION_HUERFANA` | C.R./D. 405-2023/24 está en el Apéndice y nada remite a ella |
| 15 | p.7024 | `TEXTO_SANCION` | C.R./D. 426-2023/24 difiere del texto aprobado en el punto 49 (similitud 87%): aprobado «…de la provincia instituto nacional de tecnologia agropecuaria…» / sancionado «…de la provincia municipalidad de el soberbio…» |
| 16 | p.7073 | `TEXTO_SANCION` | C.R./D. 434-2023/24 difiere del texto aprobado en el punto 57 (similitud 82%): aprobado «…el acto departamental del dia internacional de…» / sancionado «…el acto departamental por el dia internacional de…» |
| 17 | p.7087 | `TEXTO_SANCION` | C.R./D. 436-2023/24 difiere del texto aprobado en el punto 59 (similitud 86%): aprobado «…meses de junio a agosto de 2023…» / sancionado «…meses de junio y agosto de 2023…» |
| 18 | p.7157 | `TEXTO_SANCION` | C.R./D. 446-2023/24 difiere del texto aprobado en el punto 69 (similitud 89%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 19 | p.7164 | `TEXTO_SANCION` | C.R./D. 447-2023/24 difiere del texto aprobado en el punto 70 (similitud 86%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 20 | p.7178 | `TEXTO_SANCION` | C.R./D. 449-2023/24 difiere del texto aprobado en el punto 72 (similitud 83%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 21 | p.7185 | `TEXTO_SANCION` | C.R./D. 450-2023/24 difiere del texto aprobado en el punto 73 (similitud 83%): aprobado «…poder ejecutivo provincial consejo profesional de…» / sancionado «…poder ejecutivo provincial municipalidad de obera federacion veterinaria argentina y al consejo profesional de…» |
| 22 | p.7444 | `SANCION_HUERFANA` | C.R./D. 487-2023/24 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

<a id="d09"></a>

### 31-08-2023 · DIARIO 31-08-2023 COMPLETO.docx

VIII Sesión Ordinaria · 🔴 10 · 🟡 19 · ⚪ 2 · [↑ resumen](#resumen)

**🔴 Errores (10)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.26 | `PERIODO` | Portada: período 50; apertura: período 51 |
| 2 | p.380 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 57-2023/24, que no está en el Apéndice |
| 3 | p.403 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 60-2023/24, que no está en el Apéndice |
| 4 | p.1025 | `VER_SIN_SANCION` | Remite a C.R./D. 501-2023/24, que no está en el Apéndice |
| 5 | p.1026 | `PUNTO_SALTO` | Del punto 36 se pasa al 38 |
| 6 | p.1058 | `VER_SIN_SANCION` | Remite a C.R./D. 502-2023/24, que no está en el Apéndice |
| 7 | p.1100 | `VER_SIN_SANCION` | Remite a C.R./D. 503-2023/24, que no está en el Apéndice |
| 8 | p.1126 | `VER_SIN_SANCION` | Remite a C.R./D. 504-2023/24, que no está en el Apéndice |
| 9 | p.1127 | `PUNTO_SALTO` | Del punto 40 se pasa al 43 |
| 10 | p.1175 | `VER_SIN_SANCION` | Remite a C.R./D. 505-2023/24, que no está en el Apéndice |

**🟡 Para revisar (19)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 11 | todo el diario | `SANCION_SALTO` | C.R./D. S/T salta de 56 a 58-2023/24 |
| 12 | todo el diario | `SANCION_SALTO` | C.R./D. S/T salta de 59 a 61-2023/24 |
| 13 | p.26 | `QUORUM` | Quórum de apertura 37, la portada lista 39 (¿llegaron 2 después?) |
| 14 | p.559 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Resolución C.R./.22-2023/24, en Apéndice.' |
| 15 | p.560 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Resolución C.R./.23-2023/24, en Apéndice.' |
| 16 | p.561 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Resolución C.R./.24-2023/24, en Apéndice.' |
| 17 | p.562 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Resolución C.R./.25-2023/24, en Apéndice.' |
| 18 | p.563 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Resolución C.R./.26-2023/24, en Apéndice.' |
| 19 | p.564 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Resolución C.R./.27-2023/24, en Apéndice.' |
| 20 | p.565 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Resolución C.R./.28-2023/24, en Apéndice.' |
| 21 | p.986 | `CIERRE_MULTIPLE` | 2 acotaciones 'Era la hora' en el debate (¿cuarto intermedio?) |
| 22 | p.10284 | `SANCION_HUERFANA` | C.R./R. 21-2023/24 está en el Apéndice y nada remite a ella |
| 23 | p.10290 | `SANCION_HUERFANA` | C.R./R. 22-2023/24 está en el Apéndice y nada remite a ella |
| 24 | p.10297 | `SANCION_HUERFANA` | C.R./R. 23-2023/24 está en el Apéndice y nada remite a ella |
| 25 | p.10304 | `SANCION_HUERFANA` | C.R./R. 24-2023/24 está en el Apéndice y nada remite a ella |
| 26 | p.10311 | `SANCION_HUERFANA` | C.R./R. 25-2023/24 está en el Apéndice y nada remite a ella |
| 27 | p.10318 | `SANCION_HUERFANA` | C.R./R. 26-2023/24 está en el Apéndice y nada remite a ella |
| 28 | p.10325 | `SANCION_HUERFANA` | C.R./R. 27-2023/24 está en el Apéndice y nada remite a ella |
| 29 | p.10332 | `SANCION_HUERFANA` | C.R./R. 28-2023/24 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `ESTILO` ×1 · `EXPTE_NIVEL` ×1

<a id="d10"></a>

### 07-09-2023 · DIARIO VT 07-09-2023 COMPLETO.docx

IX Sesión Ordinaria · 🔴 6 · 🟡 11 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (6)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.48 | `ORADOR_AUSENTE` | 'Sra. Núñez' habla, pero la portada lo/la lista como ausente |
| 2 | p.2033 | `PUNTO_SALTO` | Del punto 47 se pasa al 49 |
| 3 | p.3165 | `PUNTO_SALTO` | Del punto 80 se pasa al 82 |
| 4 | p.6387 | `TEXTO_SANCION` | C.R./D. 538-2023/24 difiere del texto aprobado en el punto 25 (similitud 53%): aprobado «…beneplacito por el 90 aniversario de la…» / sancionado «…beneplacito por el 5 aniversario de la…» |
| 5 | p.6571 | `TEXTO_SANCION` | C.R./D. 561-2023/24 difiere del texto aprobado en el punto 47 (similitud 38%): aprobado «…de interes provincial la 8 a edicion de…» / sancionado «…de interes provincial el 60 aniversario del instituto madre teresa michel a celebrarse el…» |
| 6 | p.6813 | `TEXTO_SANCION` | C.R./D. 594-2023/24 difiere del texto aprobado en el punto 80 (similitud 32%): aprobado «…de interes provincial la campana yagua…» / sancionado «…de interes provincial el xxi congreso nacional de la federacion argentina…» |

**🟡 Para revisar (11)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 7 | p.6267 | `SANCION_HUERFANA` | C.R./D. S/T 63-2023/24 está en el Apéndice y nada remite a ella |
| 8 | p.6275 | `SANCION_HUERFANA` | C.R./D. S/T 64-2023/24 está en el Apéndice y nada remite a ella |
| 9 | p.6283 | `SANCION_HUERFANA` | C.R./D. S/T 65-2023/24 está en el Apéndice y nada remite a ella |
| 10 | p.6291 | `SANCION_HUERFANA` | C.R./D. S/T 66-2023/24 está en el Apéndice y nada remite a ella |
| 11 | p.6299 | `SANCION_HUERFANA` | C.R./D. S/T 67-2023/24 está en el Apéndice y nada remite a ella |
| 12 | p.6307 | `SANCION_HUERFANA` | C.R./D. S/T 68-2023/24 está en el Apéndice y nada remite a ella |
| 13 | p.6315 | `SANCION_HUERFANA` | C.R./D. S/T 69-2023/24 está en el Apéndice y nada remite a ella |
| 14 | p.6323 | `SANCION_HUERFANA` | C.R./D. S/T 70-2023/24 está en el Apéndice y nada remite a ella |
| 15 | p.6331 | `SANCION_HUERFANA` | C.R./D. S/T 71-2023/24 está en el Apéndice y nada remite a ella |
| 16 | p.6694 | `TEXTO_SANCION` | C.R./D. 577-2023/24 difiere del texto aprobado en el punto 64 (similitud 89%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 17 | p.6778 | `TEXTO_SANCION` | C.R./D. 589-2023/24 difiere del texto aprobado en el punto 76 (similitud 90%): aprobado «…de gestion publica en la escuela de…» / sancionado «…de gestion publica de la escuela de…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

<a id="d11"></a>

### 14-09-2023 · DIARIO 14-09-2023 - COMPLETO.docx

🔴 4 · 🟡 37 · ⚪ 5 · [↑ resumen](#resumen)

**🔴 Errores (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.2196 | `PUNTO_SALTO` | Del punto 36 se pasa al 38 |
| 2 | p.2362 | `VER_SIN_SANCION` | Remite a C.R./D. 626-2023/24, que no está en el Apéndice |
| 3 | p.7483 | `TEXTO_SANCION` | C.R./D. 616-2023/24 difiere del texto aprobado en el punto 33 (similitud 57%): aprobado «…beneplacito por el evento comercial black friday realizado en la ciudad de…» / sancionado «…beneplacito por el 7 aniversario de la camara de…» |
| 4 | p.7511 | `TEXTO_SANCION` | C.R./D. 620-2023/24 difiere del texto aprobado en el punto 36 (similitud 36%): aprobado «…su beneplacito por el dia provincial de las ferias…» / sancionado «…su beneplacito por la premiacion a ejemplares ovinos de cabana la…» |

**🟡 Para revisar (37)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 5 | todo el diario | `SANCION_SALTO` | C.R./D. salta de 625 a 627-2023/24 |
| 6 | p.7391 | `SANCION_HUERFANA` | C.R./D. S/T 81-2023/24 está en el Apéndice y nada remite a ella |
| 7 | p.7539 | `TEXTO_SANCION` | C.R./D. 624-2023/24 difiere del texto aprobado en el punto 41 (similitud 89%): aprobado «…primero su beneplacito por el 70…» / sancionado «…primero de interes provincial por el 70…» |
| 8 | p.7705 | `TEXTO_SANCION` | C.R./D. 648-2023/24 difiere del texto aprobado en el punto 65 (similitud 86%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 9 | p.8010 | `SANCION_HUERFANA` | C.R./D. 686-2023/24 está en el Apéndice y nada remite a ella |
| 10 | p.8018 | `SANCION_HUERFANA` | C.R./D. 687-2023/24 está en el Apéndice y nada remite a ella |
| 11 | p.8026 | `SANCION_HUERFANA` | C.R./D. 688-2023/24 está en el Apéndice y nada remite a ella |
| 12 | p.8034 | `SANCION_HUERFANA` | C.R./D. 689-2023/24 está en el Apéndice y nada remite a ella |
| 13 | p.8042 | `SANCION_HUERFANA` | C.R./D. 690-2023/24 está en el Apéndice y nada remite a ella |
| 14 | p.8050 | `SANCION_HUERFANA` | C.R./D. 691-2023/24 está en el Apéndice y nada remite a ella |
| 15 | p.8058 | `SANCION_HUERFANA` | C.R./D. 692-2023/24 está en el Apéndice y nada remite a ella |
| 16 | p.8066 | `SANCION_HUERFANA` | C.R./D. 693-2023/24 está en el Apéndice y nada remite a ella |
| 17 | p.8074 | `SANCION_HUERFANA` | C.R./D. 694-2023/24 está en el Apéndice y nada remite a ella |
| 18 | p.8082 | `SANCION_HUERFANA` | C.R./D. 695-2023/24 está en el Apéndice y nada remite a ella |
| 19 | p.8090 | `SANCION_HUERFANA` | C.R./D. 696-2023/24 está en el Apéndice y nada remite a ella |
| 20 | p.8099 | `SANCION_HUERFANA` | C.R./D. 697-2023/24 está en el Apéndice y nada remite a ella |
| 21 | p.8107 | `SANCION_HUERFANA` | C.R./D. 698-2023/24 está en el Apéndice y nada remite a ella |
| 22 | p.8115 | `SANCION_HUERFANA` | C.R./D. 699-2023/24 está en el Apéndice y nada remite a ella |
| 23 | p.8123 | `SANCION_HUERFANA` | C.R./D. 700-2023/24 está en el Apéndice y nada remite a ella |
| 24 | p.8131 | `SANCION_HUERFANA` | C.R./D. 701-2023/24 está en el Apéndice y nada remite a ella |
| 25 | p.8139 | `SANCION_HUERFANA` | C.R./D. 702-2023/24 está en el Apéndice y nada remite a ella |
| 26 | p.8147 | `SANCION_HUERFANA` | C.R./D. 703-2023/24 está en el Apéndice y nada remite a ella |
| 27 | p.8155 | `SANCION_HUERFANA` | C.R./D. 704-2023/24 está en el Apéndice y nada remite a ella |
| 28 | p.8163 | `SANCION_HUERFANA` | C.R./D. 705-2023/24 está en el Apéndice y nada remite a ella |
| 29 | p.8171 | `SANCION_HUERFANA` | C.R./D. 706-2023/24 está en el Apéndice y nada remite a ella |
| 30 | p.8179 | `SANCION_HUERFANA` | C.R./D. 707-2023/24 está en el Apéndice y nada remite a ella |
| 31 | p.8187 | `SANCION_HUERFANA` | C.R./D. 708-2023/24 está en el Apéndice y nada remite a ella |
| 32 | p.8195 | `SANCION_HUERFANA` | C.R./D. 709-2023/24 está en el Apéndice y nada remite a ella |
| 33 | p.8203 | `SANCION_HUERFANA` | C.R./D. 710-2023/24 está en el Apéndice y nada remite a ella |
| 34 | p.8211 | `SANCION_HUERFANA` | C.R./D. 711-2023/24 está en el Apéndice y nada remite a ella |
| 35 | p.8219 | `SANCION_HUERFANA` | C.R./D. 712-2023/24 está en el Apéndice y nada remite a ella |
| 36 | p.8227 | `SANCION_HUERFANA` | C.R./D. 713-2023/24 está en el Apéndice y nada remite a ella |
| 37 | p.8235 | `SANCION_HUERFANA` | C.R./D. 714-2023/24 está en el Apéndice y nada remite a ella |
| 38 | p.8243 | `SANCION_HUERFANA` | C.R./D. 715-2023/24 está en el Apéndice y nada remite a ella |
| 39 | p.8251 | `SANCION_HUERFANA` | C.R./D. 716-2023/24 está en el Apéndice y nada remite a ella |
| 40 | p.8259 | `SANCION_HUERFANA` | C.R./D. 717-2023/24 está en el Apéndice y nada remite a ella |
| 41 | p.8267 | `SANCION_HUERFANA` | C.R./D. 718-2023/24 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `SEPARADOR` ×4 · `EXPTE_NIVEL` ×1

<a id="d12"></a>

### 21-09-2023 · Diario VT 21-09-2023  COMPLETO.docx

XI Sesión Ordinaria · 🔴 0 · 🟡 14 · ⚪ 1 · [↑ resumen](#resumen)

**🟡 Para revisar (14)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1299 | `ORADOR_DESCONOCIDO` | 'Sra. Fiege Wuztke' no está en la lista de asistencia (¿errata o invitado?) |
| 2 | p.3596 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Declaración' |
| 3 | p.3917 | `EXPTE_NIVEL` | D-63382/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 4 | p.6186 | `TEXTO_SANCION` | C.R./D. 733-2023/24 difiere del texto aprobado en el punto 40 (similitud 89%): aprobado «…de la provincia que se celebrara el 23 de…» / sancionado «…de la provincia a celebrarse el 23 de…» |
| 5 | p.6315 | `TEXTO_SANCION` | C.R./D. 752-2023/24 difiere del texto aprobado en el punto 59 (similitud 86%): aprobado «…beneplacito por el evento reconstruirse generacion go que…» / sancionado «…beneplacito por el encuentro generacion go que…» |
| 6 | p.6331 | `TEXTO_SANCION` | C.R./D. 754-2023/24 difiere del texto aprobado en el punto 61 (similitud 81%): aprobado «…primero su beneplacito por el 11…» / sancionado «…primero de interes provincial el evento por el 11…» |
| 7 | p.6355 | `TEXTO_SANCION` | C.R./D. 757-2023/24 difiere del texto aprobado en el punto 64 (similitud 89%): aprobado «…articulo 1 su beneplacito por…» / sancionado «…primero su beneplacito por…» |
| 8 | p.6467 | `TEXTO_SANCION` | C.R./D. 771-2023/24 difiere del texto aprobado en el punto 78 (similitud 83%): aprobado «…realizo en la localidad de obera el…» / sancionado «…realizo en la ciudad de obera el…» |
| 9 | p.6483 | `TEXTO_SANCION` | C.R./D. 773-2023/24 difiere del texto aprobado en el punto 80 (similitud 83%): aprobado «…del predio nautico profesor leon sero…» / sancionado «…del predio nautico del liceo naval militar almirante storni profesor leon sero…» |
| 10 | p.6499 | `TEXTO_SANCION` | C.R./D. 775-2023/24 difiere del texto aprobado en el punto 82 (similitud 86%): aprobado «…homenaje a la dra alicia scialabba por…» / sancionado «…homenaje a la doctora alicia scialabba por…» |
| 11 | p.6515 | `TEXTO_SANCION` | C.R./D. 777-2023/24 difiere del texto aprobado en el punto 84 (similitud 84%): aprobado «…al poder ejecutivo a la biblioteca publica thay…» / sancionado «…al poder ejecutivo provincial biblioteca publica thay…» |
| 12 | p.6548 | `TEXTO_SANCION` | C.R./D. 781-2023/24 difiere del texto aprobado en el punto 88 (similitud 88%): aprobado «…poder ejecutivo ministerio del agro y…» / sancionado «…poder ejecutivo ministerio de educacion ciencia y tecnologia ministerio del agro y…» |
| 13 | p.6576 | `TEXTO_SANCION` | C.R./D. 785-2023/24 difiere del texto aprobado en el punto 92 (similitud 88%): aprobado «…ejecutivo ministerio de salud publica y al ministerio de desarrollo social la…» / sancionado «…ejecutivo ministerio de desarrollo social la…» |
| 14 | p.6653 | `SANCION_HUERFANA` | C.R./D. 796-2023/24 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

<a id="d13"></a>

### 05-10-2023 · DIARIO 05-10-2023.docx

🔴 11 · 🟡 11 · ⚪ 20 · [↑ resumen](#resumen)

**🔴 Errores (11)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.4832 | `VER_SIN_SANCION` | Remite a C.R./D. 891-2023/24, que no está en el Apéndice |
| 2 | p.4858 | `VER_SIN_SANCION` | Remite a C.R./D. 892-2023/24, que no está en el Apéndice |
| 3 | p.4903 | `VER_SIN_SANCION` | Remite a C.R./D. 893-2023/24, que no está en el Apéndice |
| 4 | p.4927 | `VER_SIN_SANCION` | Remite a C.R./D. 894-2023/24, que no está en el Apéndice |
| 5 | p.4953 | `VER_SIN_SANCION` | Remite a C.R./D. 895-2023/24, que no está en el Apéndice |
| 6 | p.4977 | `VER_SIN_SANCION` | Remite a C.R./D. 896-2023/24, que no está en el Apéndice |
| 7 | p.5004 | `VER_SIN_SANCION` | Remite a C.R./D. 897-2023/24, que no está en el Apéndice |
| 8 | p.5112 | `VER_SIN_SANCION` | Remite a C.R./D. 898-2023/24, que no está en el Apéndice |
| 9 | p.5137 | `VER_SIN_SANCION` | Remite a C.R./D. 899-2023/24, que no está en el Apéndice |
| 10 | p.5191 | `VER_SIN_SANCION` | Remite a C.R./D. 900-2023/24, que no está en el Apéndice |
| 11 | p.12021 | `TEXTO_SANCION` | C.R./D. 818-2023/24 difiere del texto aprobado en el punto 48 (similitud 51%): aprobado «…beneplacito por el 66 aniversario de la…» / sancionado «…beneplacito por el 134 aniversario de la…» |

**🟡 Para revisar (11)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 12 | todo el diario | `SANCION_SALTO` | C.R./D. salta de 890 a 901-2023/24 |
| 13 | p.155 | `PALABRA_OTRO` | Se da la palabra a 'Rojas Decut' y habla 'Olsson' |
| 14 | p.2698 | `VER_DUPLICADO` | C.R./D. 818-2023/24 citada 2 veces (párrafos 2629, 2698) |
| 15 | p.6395 | `EXPTE_NIVEL` | D-63622/23 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 16 | p.11753 | `SANCION_HUERFANA` | C.R./R. 34-2023/24 está en el Apéndice y nada remite a ella |
| 17 | p.12028 | `SANCION_HUERFANA` | C.R./D. 819-2023/24 está en el Apéndice y nada remite a ella |
| 18 | p.12245 | `TEXTO_SANCION` | C.R./D. 850-2023/24 difiere del texto aprobado en el punto 79 (similitud 68%): aprobado «…la region nea en la iii…» / sancionado «…la region nea que obtuvo el equipo agua es vida de la escuela de la familia…» |
| 19 | p.12534 | `TEXTO_SANCION` | C.R./D. 890-2023/24 difiere del texto aprobado en el punto 119 (similitud 76%): aprobado «…al poder ejecutivo provincial ministerio de gobierno ministerio de hacienda finanzas obras y servicios publicos secretaria…» / sancionado «…al poder ejecutivo secretaria de infraestructura…» |
| 20 | p.12597 | `TEXTO_SANCION` | C.R./D. 909-2023/24 difiere del texto aprobado en el punto 138 (similitud 88%): aprobado «…y al hospital garrahan…» / sancionado «…y al hospital de pediatria samic prof dr juan p garrahan de la…» |
| 21 | p.12730 | `TEXTO_SANCION` | C.R./D. 928-2023/24 difiere del texto aprobado en el punto 157 (similitud 83%): aprobado «…al poder ejecutivo provincial…» / sancionado «…al poder ejecutivo y al colegio de corredores publicos inmobiliarios de la provincia…» |
| 22 | p.12744 | `TEXTO_SANCION` | C.R./D. 930-2023/24 difiere del texto aprobado en el punto 159 (similitud 86%): aprobado «…al poder ejecutivo provincial…» / sancionado «…al poder ejecutivo y al tribunal electoral de la provincia…» |

**⚪ Avisos de formato**: `ESTILO` ×19 · `EXPTE_NIVEL` ×1

<a id="d14"></a>

### 04-07-2024 · IX ORDINARIA 4 DE JULIO DE 2024.docx

IX Sesión Ordinaria · 🔴 0 · 🟡 5 · ⚪ 1 · [↑ resumen](#resumen)

**🟡 Para revisar (5)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.4303 | `EXPTE_NIVEL` | D-65253/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 2 | p.4323 | `EXPTE_NIVEL` | D-65265/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 3 | p.4697 | `TEXTO_SANCION` | C.R./D. 467-2024/25 difiere del texto aprobado en el punto 37 (similitud 88%): aprobado «…ejecutivo provincial confederacion economica de misiones y…» / sancionado «…ejecutivo provincial confederacion argentina de mediana empresa…» |
| 4 | p.4732 | `TEXTO_SANCION` | C.R./D. 472-2024/25 difiere del texto aprobado en el punto 42 (similitud 90%): aprobado «…a 12 anos dictado por el licenciado victor carlos duran en la sede…» / sancionado «…a 12 anos que se realizara en la sede…» |
| 5 | p.4760 | `TEXTO_SANCION` | C.R./D. 476-2024/25 difiere del texto aprobado en el punto 46 (similitud 88%): aprobado «…provincial n 375 a celebrarse el…» / sancionado «…provincial n 375 del paraje granadero chepoya de la localidad de alba posse a celebrarse el…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

<a id="d15"></a>

### 11-07-2024 · X ORDINARIA 11 DE JULIO DE 2024.docx

X Sesión Ordinaria · 🔴 3 · 🟡 7 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1118 | `PUNTO_SALTO` | Del punto 44 se pasa al 46 |
| 2 | p.3356 | `SANCION_NUMERO` | La sanción se titula C.R./D. S/T 56-2024/25 y más abajo se renumera C.R./D. S/T 55-2024/25: ¿cuál es? |
| 3 | p.3523 | `TEXTO_SANCION` | C.R./D. 530-2024/25 difiere del texto aprobado en el punto 44 (similitud 34%): aprobado «…primero de interes provincial…» / sancionado «…primero su beneplacito por el conversatorio toma de conciencia sobre…» |

**🟡 Para revisar (7)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 4 | p.26 | `QUORUM` | Quórum de apertura 32, la portada lista 33 (¿llegaron 1 después?) |
| 5 | p.637 | `VER_DUPLICADO` | C.R./R. 20-2024/25 citada 2 veces (párrafos 568, 637) |
| 6 | p.1680 | `VER_DUPLICADO` | C.R./R. 21-2024/25 citada 2 veces (párrafos 578, 1680) |
| 7 | p.2641 | `EXPTE_NIVEL` | D-65304/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 8 | p.3410 | `SANCION_HUERFANA` | C.R./D. S/T 64-2024/25 está en el Apéndice y nada remite a ella |
| 9 | p.3544 | `TEXTO_SANCION` | C.R./D. 533-2024/25 difiere del texto aprobado en el punto 48 (similitud 88%): aprobado «…de desarrollo habitacional de la provincia de misiones que se celebro…» / sancionado «…de desarrollo habitacional que se celebro…» |
| 10 | p.3600 | `TEXTO_SANCION` | C.R./D. 541-2024/25 difiere del texto aprobado en el punto 56 (similitud 86%): aprobado «…al poder ejecutivo ministerio de gobierno subsecretaria de culto…» / sancionado «…al poder ejecutivo subsecretaria de culto…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

<a id="d16"></a>

### 22-08-2024 · XI ORDINARIA 22 DE AGOSTO 2024.docx

XI Sesión Ordinaria · 🔴 2 · 🟡 7 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (2)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1155 | `VER_SIN_SANCION` | Remite a C.R./D. 65-2024/25, que no está en el Apéndice |
| 2 | p.1697 | `VER_SIN_SANCION` | Remite a C.R./D. 82-2024/25, que no está en el Apéndice |

**🟡 Para revisar (7)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 3 | p.69 | `CIERRE_MULTIPLE` | 2 acotaciones 'Era la hora' en el debate (¿cuarto intermedio?) |
| 4 | p.6096 | `EXPTE_NIVEL` | D-65456/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 5 | p.7431 | `EXPTE_NIVEL` | D-65410/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 6 | p.8982 | `EXPTE_NIVEL` | D-65673/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 7 | p.9457 | `TEXTO_SANCION` | C.R./D. 554-2024/25 difiere del texto aprobado en el punto 28 (similitud 72%): aprobado «…por la reapertura de la garganta del diablo…» / sancionado «…por la reapertura del circuito garganta del diablo…» |
| 8 | p.9534 | `SANCION_HUERFANA` | C.R./D. 565-2024/25 está en el Apéndice y nada remite a ella |
| 9 | p.9654 | `SANCION_HUERFANA` | C.R./D. 582-2024/25 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

<a id="d17"></a>

### 29-08-2024 · XII ORDINARIA 29 DE AGOSTO 2024.docx

XII Sesión Ordinaria · 🔴 4 · 🟡 4 · ⚪ 0 · [↑ resumen](#resumen)

**🔴 Errores (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.4204 | `SUBPUNTO_SALTO` | Punto 110: de XV se pasa a XVII |
| 2 | p.4231 | `SUBPUNTO_SALTO` | Punto 110: de XLII se pasa a XLIV |
| 3 | p.4245 | `SUBPUNTO_SALTO` | Punto 110: de LVI se pasa a LVIII |
| 4 | p.4247 | `SUBPUNTO_SALTO` | Punto 110: de LVIII se pasa a LX |

**🟡 Para revisar (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 5 | todo el diario | `ZONA_BOLETIN` | El diario no incluye 'BOLETÍN DE ASUNTOS ENTRADOS' |
| 6 | todo el diario | `ZONA_SANCIONES` | El diario no incluye el apéndice 'SANCIONES' |
| 7 | p.352 | `VER_DUPLICADO` | C.R./D. S/T 73-2024/25 citada 2 veces (párrafos 329, 352) |
| 8 | p.393 | `VER_DUPLICADO` | C.R./D. S/T 74-2024/25 citada 2 veces (párrafos 340, 393) |

<a id="d18"></a>

### 05-09-2024 · XIII ORDINARIA 5 DE SEPTIEMBRE 2024.docx

XIII Sesión Ordinaria · 🔴 1 · 🟡 23 · ⚪ 0 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.6361 | `TEXTO_SANCION` | C.R./D. 756-2024/25 difiere del texto aprobado en el punto 101 (similitud 34%): aprobado «…interes provincial el primer informe de economia circular…» / sancionado «…interes provincial el valor paisajistico del binomio insular conocido como isla pindo i ubicado en la…» |

**🟡 Para revisar (23)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.2427 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Declaración C.R./D. 741 2024/25, en Apéndice.' |
| 3 | p.4676 | `EXPTE_NIVEL` | D-65809/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 4 | p.4822 | `EXPTE_NIVEL` | D-65780/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 5 | p.5545 | `EXPTE_NIVEL` | D-65831/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 6 | p.5724 | `SANCION_HUERFANA` | C.R./R. 32-2024/25 está en el Apéndice y nada remite a ella |
| 7 | p.5730 | `SANCION_HUERFANA` | C.R./R. 33-2024/25 está en el Apéndice y nada remite a ella |
| 8 | p.5736 | `SANCION_HUERFANA` | C.R./R. 34-2024/25 está en el Apéndice y nada remite a ella |
| 9 | p.5742 | `SANCION_HUERFANA` | C.R./R. 35-2024/25 está en el Apéndice y nada remite a ella |
| 10 | p.5748 | `SANCION_HUERFANA` | C.R./R. 36-2024/25 está en el Apéndice y nada remite a ella |
| 11 | p.5754 | `SANCION_HUERFANA` | C.R./R. 37-2024/25 está en el Apéndice y nada remite a ella |
| 12 | p.5760 | `SANCION_HUERFANA` | C.R./R. 38-2024/25 está en el Apéndice y nada remite a ella |
| 13 | p.5766 | `SANCION_HUERFANA` | C.R./R. 39-2024/25 está en el Apéndice y nada remite a ella |
| 14 | p.5885 | `TEXTO_SANCION` | C.R./D. 688-2024/25 difiere del texto aprobado en el punto 33 (similitud 89%): aprobado «…te visito implementado por el municipio de montecarlo segundo…» / sancionado «…te visito implementado en la ciudad de montecarlo segundo…» |
| 15 | p.5906 | `TEXTO_SANCION` | C.R./D. 691-2024/25 difiere del texto aprobado en el punto 36 (similitud 80%): aprobado «…beneplacito por el 95 de ocupacion los…» / sancionado «…beneplacito por el ochenta y seis por ciento 86 de ocupacion hotelera…» |
| 16 | p.5948 | `TEXTO_SANCION` | C.R./D. 697-2024/25 difiere del texto aprobado en el punto 42 (similitud 82%): aprobado «…su beneplacito por la implementacion en la provincia…» / sancionado «…su beneplacito por el programa ahora nino implementado en la provincia…» |
| 17 | p.6025 | `TEXTO_SANCION` | C.R./D. 708-2024/25 difiere del texto aprobado en el punto 53 (similitud 88%): aprobado «…de educacion fisica a realizarse durante el ciclo…» / sancionado «…de educacion fisica que se realiza durante el ciclo…» |
| 18 | p.6067 | `TEXTO_SANCION` | C.R./D. 714-2024/25 difiere del texto aprobado en el punto 59 (similitud 90%): aprobado «…anos de fieps que se realizara en…» / sancionado «…anos de fieps se realizara en…» |
| 19 | p.6144 | `TEXTO_SANCION` | C.R./D. 725-2024/25 difiere del texto aprobado en el punto 70 (similitud 83%): aprobado «…de voley playa llevado a cabo en la ciudad…» / sancionado «…de voley playa realizado en el balneario…» |
| 20 | p.6151 | `TEXTO_SANCION` | C.R./D. 726-2024/25 difiere del texto aprobado en el punto 71 (similitud 90%): aprobado «…al poder ejecutivo provincial ministerio de ecologia…» / sancionado «…al poder ejecutivo ministerio de ecologia…» |
| 21 | p.6158 | `TEXTO_SANCION` | C.R./D. 727-2024/25 difiere del texto aprobado en el punto 72 (similitud 80%): aprobado «…beneplacito por la 4 a edicion del modelo…» / sancionado «…beneplacito por la cuarta edicion del modelo…» |
| 22 | p.6256 | `SANCION_HUERFANA` | C.R./D. 741-2024/25 está en el Apéndice y nada remite a ella |
| 23 | p.6270 | `TEXTO_SANCION` | C.R./D. 743-2024/25 difiere del texto aprobado en el punto 88 (similitud 89%): aprobado «…transformadora del municipio de comandante andresito el…» / sancionado «…transformadora del municipio comandante andresito realizada…» |
| 24 | p.6340 | `SANCION_HUERFANA` | C.R./D. 753-2024/25 está en el Apéndice y nada remite a ella |

<a id="d19"></a>

### 12-09-2024 · XIV ORDINARIA 12 DE SEPTIEMBRE 2024.docx

XIV Sesión Ordinaria · 🔴 0 · 🟡 4 · ⚪ 0 · [↑ resumen](#resumen)

**🟡 Para revisar (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.4766 | `TEXTO_SANCION` | C.R./D. 783-2024/25 difiere del texto aprobado en el punto 32 (similitud 89%): aprobado «…primero de interes provincial el primer torneo…» / sancionado «…primero su beneplacito por el primer torneo…» |
| 2 | p.4780 | `TEXTO_SANCION` | C.R./D. 785-2024/25 difiere del texto aprobado en el punto 34 (similitud 88%): aprobado «…primero de interes provincial la oda al…» / sancionado «…primero su beneplacito por la oda al…» |
| 3 | p.4815 | `TEXTO_SANCION` | C.R./D. 790-2024/25 difiere del texto aprobado en el punto 39 (similitud 86%): aprobado «…primero de interes provincial la 30 fiesta…» / sancionado «…primero su beneplacito por la 30 a…» |
| 4 | p.4864 | `TEXTO_SANCION` | C.R./D. 797-2024/25 difiere del texto aprobado en el punto 46 (similitud 87%): aprobado «…por la certificacion que otorgo el instituto argentino de…» / sancionado «…por la certificacion del instituto argentino de…» |

<a id="d20"></a>

### 26-09-2024 · XV ORDINARIA 26 DE SEPTIEMBRE DE 2024.docx

XV Sesión Ordinaria · 🔴 5 · 🟡 9 · ⚪ 5 · [↑ resumen](#resumen)

**🔴 Errores (5)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1611 | `PUNTO_SALTO` | Del punto 34 se pasa al 36 |
| 2 | p.2824 | `PUNTO_SALTO` | Del punto 72 se pasa al 74 |
| 3 | p.7158 | `TEXTO_SANCION` | C.R./D. 816-2024/25 difiere del texto aprobado en el punto 34 (similitud 37%): aprobado «…beneplacito por el dia internacional del acceso universal a la informacion…» / sancionado «…beneplacito por el 105 aniversario de la ciudad de eldorado a celebrarse el…» |
| 4 | p.7264 | `TEXTO_SANCION` | C.R./D. 837-2024/25 difiere del texto aprobado en el punto 56 (similitud 31%): aprobado «…primero su beneplacito por la realizacion del…» / sancionado «…primero de interes provincial la 3 a…» |
| 5 | p.7349 | `TEXTO_SANCION` | C.R./D. 854-2024/25 difiere del texto aprobado en el punto 72 (similitud 37%): aprobado «…su beneplacito por la visita a la provincia de la senora…» / sancionado «…su beneplacito por el dia nacional de los derechos politicos de la mujer…» |

**🟡 Para revisar (9)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 6 | p.59 | `SUBPUNTO_CONTINUA` | 'II' quedó bajo el punto 6 (INTEGRACIÓN COMISIÓN PROVINCIAL DE PREVE) continuando la numeración del anterior |
| 7 | p.209 | `SUBPUNTO_CONTINUA` | 'XVIII' quedó bajo el punto 7 (PEDIDO DE RECONSIDERACIÓN) continuando la numeración del anterior |
| 8 | p.3907 | `EXPTE_NIVEL` | D-66056/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 9 | p.4026 | `EXPTE_NIVEL` | D-66063/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 10 | p.4177 | `EXPTE_NIVEL` | D-66055/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 11 | p.4413 | `EXPTE_NIVEL` | D-66038/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 12 | p.7097 | `SANCION_HUERFANA` | C.R./R. 45-2024/25 está en el Apéndice y nada remite a ella |
| 13 | p.7209 | `TEXTO_SANCION` | C.R./D. 826-2024/25 difiere del texto aprobado en el punto 45 (similitud 87%): aprobado «…iguazu triple frontera a realizarse el 11 12 y…» / sancionado «…iguazu triple frontera se realizara del 11 al 13…» |
| 14 | p.7269 | `TEXTO_SANCION` | C.R./D. 838-2024/25 difiere del texto aprobado en el punto 57 (similitud 90%): aprobado «…primero de interes provincial el concierto de…» / sancionado «…primero su beneplacito por el concierto de…» |

**⚪ Avisos de formato**: `SEPARADOR` ×3 · `ASISTENCIA_TOTAL` ×1 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 384**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 15 | 🔴 | p.2309 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 837-2024/25 está en '56 -CIÓN-3a EDICIÓN DE LA FIESTA PROVINCIAL DE LA IDENTIDAD MISI' (D-65757/24), pero el informe asigna C.R./D. 837-2024/25 a D-65747/24, D-65771/24; según el informe, D-65757/24 corresponde a C.R./D. 850-2024/25 — debería decir '*Ver Declaración C.R./D. 850-2024/25, en Apéndice' |
| 16 | 🟡 | p.46 | `INF_SIN_REMISION` | D-66127/24 se trata en el cuerpo (p.46) y no tiene remisión a C.R./R. 45-2024/25: falta '*Ver Resolución C.R./R. 45-2024/25, en Apéndice' |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

<a id="d21"></a>

### 03-10-2024 · XVI ORDINARIA 3 DE OCTUBRE DE 2024.docx

XVI Sesión Ordinaria · 🔴 6 · 🟡 4 · ⚪ 2 · [↑ resumen](#resumen)

**🔴 Errores (6)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.26 | `QUORUM` | El presidente declara 35 presentes; la portada lista sólo 34 |
| 2 | p.197 | `ORADOR_AUSENTE` | 'Sra. Álvez' habla, pero la portada lo/la lista como ausente |
| 3 | p.208 | `ORADOR_AUSENTE` | 'Sra. González Coria' habla, pero la portada lo/la lista como ausente |
| 4 | p.794 | `VER_SIN_SANCION` | Remite a Ley XVII - N.° 344, que no está en el Apéndice |
| 5 | p.5527 | `TEXTO_SANCION` | C.R./D. 893-2024/25 difiere del texto aprobado en el punto 54 (similitud 40%): aprobado «…por la presentacion del libro en el camino reflexiones…» / sancionado «…por la presentacion de la obra de teatro este juan moreira una coproduccion de la secretaria…» |
| 6 | p.5604 | `TEXTO_SANCION` | C.R./D. 904-2024/25 difiere del texto aprobado en el punto 65 (similitud 40%): aprobado «…primero de interes provincial el torneo nacional…» / sancionado «…primero su beneplacito por el dia nacional…» |

**🟡 Para revisar (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 7 | p.384 | `VER_DUPLICADO` | C.R./D. S/T 101-2024/25 citada 2 veces (párrafos 313, 384) |
| 8 | p.3755 | `EXPTE_NIVEL` | D-66155/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 9 | p.4475 | `EXPTE_NIVEL` | D-66104/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 10 | p.5216 | `SANCION_HUERFANA` | Ley XVII - N.° 206 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `ASISTENCIA_TOTAL` ×1 · `EXPTE_NIVEL` ×1

<a id="d22"></a>

### 10-10-2024 · XVII ORDINARIA 10 DE OCTUBRE DE 2024.docx

XVII Sesión Ordinaria · 🔴 1 · 🟡 8 · ⚪ 2 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.6114 | `TEXTO_SANCION` | C.R./D. 984-2024/25 difiere del texto aprobado en el punto 69 (similitud 45%): aprobado «…su beneplacito por el lanzamiento de la revista…» / sancionado «…su beneplacito por la realizacion de la 3…» |

**🟡 Para revisar (8)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.281 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver C.R.Declaración /D S/T.113-2024/25, en Apéndice.' |
| 3 | p.1514 | `VER_DUPLICADO` | C.R./D. 970-2024/25 citada 2 veces (párrafos 258, 1514) |
| 4 | p.5804 | `SANCION_HUERFANA` | C.R./D. S/T 112-2024/25 está en el Apéndice y nada remite a ella |
| 5 | p.5811 | `SANCION_HUERFANA` | C.R./D. S/T 113-2024/25 está en el Apéndice y nada remite a ella |
| 6 | p.5847 | `TEXTO_SANCION` | C.R./D. 946-2024/25 difiere del texto aprobado en el punto 31 (similitud 85%): aprobado «…al poder ejecutivo y al ministerio de derechos humanos de la provincia…» / sancionado «…al poder ejecutivo provincial…» |
| 7 | p.5945 | `TEXTO_SANCION` | C.R./D. 960-2024/25 difiere del texto aprobado en el punto 45 (similitud 89%): aprobado «…primero de interes provincial la 10 a…» / sancionado «…primero su beneplacito por la 10 a…» |
| 8 | p.6257 | `TEXTO_SANCION` | C.R./D. 1004-2024/25 difiere del texto aprobado en el punto 89 (similitud 87%): aprobado «…primero de interes provincial la pre cop29…» / sancionado «…primero su beneplacito por la pre cop29…» |
| 9 | p.6299 | `TEXTO_SANCION` | C.R./D. 1010-2024/25 difiere del texto aprobado en el punto 95 (similitud 89%): aprobado «…provincial la jornada por el dia…» / sancionado «…provincial la jornada que por el dia…» |

**⚪ Avisos de formato**: `ASISTENCIA_TOTAL` ×1 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 365**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 10 | 🟡 | p.142 | `INF_SIN_REMISION` | D-66320/24 se trata en el cuerpo (p.142) y no tiene remisión a C.R./D. S/T 112-2024/25: falta '*Ver Declaración C.R./D. S/T. 112-2024/25, en Apéndice' |
| 11 | 🟡 | p.142 | `INF_SIN_REMISION` | D-66319/24 se trata en el cuerpo (p.142) y no tiene remisión a C.R./D. S/T 113-2024/25: falta '*Ver Declaración C.R./D. S/T. 113-2024/25, en Apéndice' |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×4 · `INF_ILEGIBLE` ×1

<a id="d23"></a>

### 17-10-2024 · XVIII ORDINARIA 17 DE OCTUBRE DE 2024.docx

XVIII Sesión Ordinaria · 🔴 3 · 🟡 7 · ⚪ 2 · [↑ resumen](#resumen)

**🔴 Errores (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.4331 | `TEXTO_SANCION` | C.R./D. 1050-2024/25 difiere del texto aprobado en el punto 58 (similitud 33%): aprobado «…su beneplacito por la destacada trayectoria de la profesora…» / sancionado «…su beneplacito por el 9 aniversario de la sancion…» |
| 2 | p.4353 | `SANCION_NUMERO` | La sanción se titula C.R./D. 1053-2024/25 y más abajo se renumera C.R./D. 1054-2024/25: ¿cuál es? |
| 3 | p.4402 | `SANCION_NUMERO` | La sanción se titula C.R./D. 1060-2024/25 y más abajo se renumera C.R./D. 1061-2024/25: ¿cuál es? |

**🟡 Para revisar (7)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 4 | p.26 | `QUORUM` | Quórum de apertura 36, la portada lista 37 (¿llegaron 1 después?) |
| 5 | p.1591 | `VER_DUPLICADO` | C.R./D. 1050-2024/25 citada 2 veces (párrafos 1551, 1591) |
| 6 | p.4162 | `TEXTO_SANCION` | C.R./D. 1026-2024/25 difiere del texto aprobado en el punto 32 (similitud 88%): aprobado «…estudios superiores manuel giudici de la…» / sancionado «…estudios superiores manuel roberto giudici de la…» |
| 7 | p.4190 | `TEXTO_SANCION` | C.R./D. 1030-2024/25 difiere del texto aprobado en el punto 36 (similitud 90%): aprobado «…empresa don basilio s r l en la north…» / sancionado «…empresa don basilio srl en la north…» |
| 8 | p.4282 | `TEXTO_SANCION` | C.R./D. 1043-2024/25 difiere del texto aprobado en el punto 49 (similitud 85%): aprobado «…ejecutivo provincial y al director de la comision…» / sancionado «…ejecutivo provincial y a la comision del festival de la primavera…» |
| 9 | p.4345 | `SANCION_HUERFANA` | C.R./D. 1052-2024/25 está en el Apéndice y nada remite a ella |
| 10 | p.4367 | `TEXTO_SANCION` | C.R./D. 1055-2024/25 difiere del texto aprobado en el punto 61 (similitud 81%): aprobado «…los municipios de eldorado wanda montecarlo puerto rico obera campo grande aristobulo del valle…» / sancionado «…los municipios de apostoles aristobulo del valle…» |

**⚪ Avisos de formato**: `ASISTENCIA_TOTAL` ×1 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 366**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 11 | 🔴 | p.1591 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 1050-2024/25 está en '58 -DECLARACIÓN- DESTACADA TRAYECTORIA PROFESORA DANZAS MARINA I' (D-66122/24), pero el informe asigna C.R./D. 1050-2024/25 a D-66233/24; según el informe, D-66122/24 corresponde a C.R./D. 1052-2024/25 — debería decir '*Ver Declaración C.R./D. 1052-2024/25, en Apéndice' |
| 12 | 🟡 | p.340 | `INF_SIN_REMISION` | D-66122/24 se trata en el cuerpo (p.340) y no tiene remisión a C.R./D. 1052-2024/25: falta '*Ver Declaración C.R./D. 1052-2024/25, en Apéndice' |

<a id="d24"></a>

### 24-10-2024 · XIX ORDINARIA 24 DE OCTUBRE DE 2024 latest.docx

XIX Sesión Ordinaria · 🔴 1 · 🟡 6 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1161 | `CIERRE_SIN_HORA` | Se levanta la sesión pero falta la acotación '- Era la hora HH y MM.' |

**🟡 Para revisar (6)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.141 | `PALABRA_GENERO` | 'la diputada Arnhold' pero el turno dice 'Sr.' |
| 3 | p.3744 | `EXPTE_NIVEL` | D-66461/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 4 | p.6059 | `TEXTO_SANCION` | C.R./D. 1080-2024/25 difiere del texto aprobado en el punto 43 (similitud 88%): aprobado «…primero de interes provincial la constitucion del…» / sancionado «…primero su beneplacito por la constitucion del…» |
| 5 | p.6256 | `TEXTO_SANCION` | C.R./D. 1108-2024/25 difiere del texto aprobado en el punto 71 (similitud 89%): aprobado «…la comisaria seccional 6a unidad regional 1…» / sancionado «…la comisaria seccional 6 a unidad regional i…» |
| 6 | p.6376 | `TEXTO_SANCION` | C.R./D. 1125-2024/25 difiere del texto aprobado en el punto 88 (similitud 71%): aprobado «…se conmemora en el mes de octubre de cada…» / sancionado «…se conmemora en octubre de cada…» |
| 7 | p.6383 | `TEXTO_SANCION` | C.R./D. 1126-2024/25 difiere del texto aprobado en el punto 89 (similitud 76%): aprobado «…por la exposicion en el 2 simposio de fisiologia del plug del…» / sancionado «…por la exposicion del licenciado en…» |

**⚪ Avisos de formato**: `ASISTENCIA_TOTAL` ×1

**Cruce con el Informe de Sesión N.° 367**

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×2

Sin observaciones sobre el diario.

<a id="d25"></a>

### 31-10-2024 · ULTIMA ORDINARIA 31-10-2024.docx

XX Sesión Ordinaria · 🔴 6 · 🟡 11 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (6)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.23 | `ASISTENCIA_NOMBRE` | 'ZALEZAK, Alicia Beatriz' está mal escrito: el padrón dice 'ZALESAK, Alicia Beatriz' |
| 2 | p.1168 | `CIERRE_SIN_HORA` | Se levanta la sesión pero falta la acotación '- Era la hora HH y MM.' |
| 3 | p.2080 | `PUNTO_REPETIDO` | El punto 71 está dos veces |
| 4 | p.2107 | `PUNTO_SALTO` | Del punto 71 se pasa al 73 |
| 5 | p.3829 | `PUNTO_SALTO` | Del punto 128 se pasa al 121 |
| 6 | p.3855 | `PUNTO_SALTO` | Del punto 121 se pasa al 130 |

**🟡 Para revisar (11)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 7 | p.60 | `SUBPUNTO_CONTINUA` | 'II' quedó bajo el punto 6 (MOCIÓN DE INCORPORACIÓN DE DICTÁMENES) continuando la numeración del anterior |
| 8 | p.69 | `ORADOR_DESCONOCIDO` | 'Sra. Zalesak' no está en la lista de asistencia (¿errata o invitado?) |
| 9 | p.432 | `VER_DUPLICADO` | C.R./D. S/T 145-2024/25 citada 2 veces (párrafos 384, 432) |
| 10 | p.6278 | `EXPTE_NIVEL` | D-66631/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 11 | p.7046 | `SANCION_HUERFANA` | C.R./R. 53-2024/25 está en el Apéndice y nada remite a ella |
| 12 | p.7357 | `TEXTO_SANCION` | C.R./D. 1158-2024/25 difiere del texto aprobado en el punto 66 (similitud 87%): aprobado «…de semana largo del feriado del dia…» / sancionado «…de semana largo por el feriado con fines…» |
| 13 | p.7574 | `TEXTO_SANCION` | C.R./D. 1189-2024/25 difiere del texto aprobado en el punto 97 (similitud 90%): aprobado «…de interes provincial las presentaciones del libro la…» / sancionado «…de interes provincial la presentacion del libro la…» |
| 14 | p.7672 | `TEXTO_SANCION` | C.R./D. 1203-2024/25 difiere del texto aprobado en el punto 111 (similitud 90%): aprobado «…primero de interes provincial la 4 a…» / sancionado «…primero se beneplacito por la 4 a…» |
| 15 | p.7827 | `TEXTO_SANCION` | C.R./D. 1225-2024/25 difiere del texto aprobado en el punto 133 (similitud 86%): aprobado «…y reconocimiento a los misioneros dra liliana emilse zapponi…» / sancionado «…y reconocimiento a la doctora liliana emilse zapponi…» |
| 16 | p.7855 | `TEXTO_SANCION` | C.R./D. 1229-2024/25 difiere del texto aprobado en el punto 137 (similitud 87%): aprobado «…de misiones directora cecilia fernandez diaz…» / sancionado «…de misiones directora y coordinadores de areas del programa de investigacion entomologica de misiones cecilia fernandez…» |
| 17 | p.7981 | `TEXTO_SANCION` | C.R./D. 1247-2024/25 difiere del texto aprobado en el punto 155 (similitud 90%): aprobado «…de la osteoporosis celebrado el 20 de…» / sancionado «…de la osteoporosis que se conmemora el 20 de…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 368**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 18 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 53-2024/25 (D-66589-24 ROVIRA y OTROS MOCIÓN): no hay remisión '*Ver Resolución C.R./R. 53-2024/25, en Apéndice' en el diario |
| 19 | 🟡 | p.3516 | `INF_EXPTE_ANIO` | C.R./D. 1210-2024/25: el diario dice D-63771/23 y el informe D-63771/24 (mismo número, otro año: errata en uno de los dos) |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

<a id="d26"></a>

### 14-11-2024 · CLP 1 SESION 1 REUNION 14 NOV 2024.docx

Comisión Legislativa Permanente · 🔴 0 · 🟡 1 · ⚪ 0 · [↑ resumen](#resumen)

**🟡 Para revisar (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.103 | `EXPTE_NIVEL` | D-66610/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |

<a id="d27"></a>

### 29-01-2025 · CLP II REUNION II SESION 29-01-2025.docx

Comisión Legislativa Permanente · 🔴 0 · 🟡 3 · ⚪ 0 · [↑ resumen](#resumen)

> Otra versión de esta sesión: [Diario 29-01-2025 completo con resolución.docx](#d28).

**🟡 Para revisar (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.620 | `EXPTE_NIVEL` | D-66738/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 2 | p.841 | `EXPTE_NIVEL` | D-66840/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 3 | p.911 | `EXPTE_NIVEL` | D-66756/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |

<a id="d28"></a>

### 29-01-2025 · Diario 29-01-2025 completo con resolución.docx

Comisión Legislativa Permanente · 🔴 0 · 🟡 3 · ⚪ 0 · [↑ resumen](#resumen)

> Otra versión de esta sesión: [CLP II REUNION II SESION 29-01-2025.docx](#d27).

**🟡 Para revisar (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.619 | `EXPTE_NIVEL` | D-66738/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 2 | p.840 | `EXPTE_NIVEL` | D-66840/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 3 | p.910 | `EXPTE_NIVEL` | D-66756/24 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |

<a id="d29"></a>

### 08-05-2025 · I ORDINARIA 08-05-2025 FINAL.docx

I Sesión Ordinaria · 🔴 2 · 🟡 14 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (2)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.187 | `VER_PERIODO` | 1 remisiones dicen período 2025/26 y el Apéndice es 2024/25 (párrafos 187) |
| 2 | p.1204 | `VER_SIN_SANCION` | Remite a C.R./D. 15-2025/26, que no está en el Apéndice |

**🟡 Para revisar (14)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 3 | todo el diario | `SANCION_SALTO` | C.R./R. salta de 5 a 7-2025/26 |
| 4 | todo el diario | `SANCION_SALTO` | C.R./D. salta de 14 a 16-2025/26 |
| 5 | p.310 | `VER_DUPLICADO` | C.R./D. S/T 3-2025/26 citada 2 veces (párrafos 251, 310) |
| 6 | p.3990 | `EXPTE_NIVEL` | D-66963/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 7 | p.8824 | `EXPTE_NIVEL` | D-67526/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 8 | p.11627 | `EXPTE_NIVEL` | D-66885/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 9 | p.11873 | `EXPTE_NIVEL` | D-66881/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 10 | p.12524 | `EXPTE_NIVEL` | D-67299/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 11 | p.12558 | `EXPTE_NIVEL` | D-67316/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 12 | p.12574 | `EXPTE_NIVEL` | D-67329/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 13 | p.12907 | `EXPTE_NIVEL` | D-67045/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 14 | p.13387 | `EXPTE_NIVEL` | D-67325/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 15 | p.13636 | `EXPTE_NIVEL` | D-66951/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 16 | p.14725 | `TEXTO_SANCION` | C.R./D. 17-2025/26 difiere del texto aprobado en el punto 46 (similitud 83%): aprobado «…provincia municipalidad de posadas municipalidad de…» / sancionado «…provincia municipalidad de apostoles municipalidad de concepcion de la sierra municipalidad de posadas municipalidad de…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 371**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 17 | 🔴 | p.14386 | `INF_SIN_SANCION` | El informe registra C.R./R. 1-2025/26 (MOCIÓN) y el Apéndice no la tiene |
| 18 | 🔴 | p.14386 | `INF_SIN_SANCION` | El informe registra C.R./R. 6-2025/26 (MOCIÓN) y el Apéndice no la tiene |
| 19 | 🔴 | p.14386 | `INF_SIN_SANCION` | El informe registra C.R./D. 15-2025/26 (D-66720/24) y el Apéndice no la tiene |
| 20 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 1-2025/26 (MOCIÓN): no hay remisión '*Ver Resolución C.R./R. 1-2025/26, en Apéndice' en el diario |
| 21 | 🟡 | p.27 | `INF_SESION` | Informe: II Sesión Especial; portada del diario: I Sesión Ordinaria |
| 22 | 🟡 | p.251 | `INF_EXPTE_DISTINTO` | La remisión a C.R./D. S/T 3-2025/26 está en '15 -MOCIÓN DE SOBRE TABLAS DE LOS EXPEDIENTES D-67581/25 Y D-673', que nombra D-67336/25, D-67581/25; el informe asigna C.R./D. S/T 3-2025/26 a D-67643/25 (¿errata en el número de expediente?) |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_TIPO` ×1 · `INF_AUTOR` ×1

<a id="d30"></a>

### 15-05-2025 · II ORDINARIA 15 MAYO 2025.docx

II Sesión Ordinaria · 🔴 4 · 🟡 8 · ⚪ 3 · [↑ resumen](#resumen)

**🔴 Errores (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.6678 | `VER_TIPO` | Dice 'declaraci…' pero el número es de C.R./R. 11-2025/26 |
| 2 | p.9387 | `TEXTO_SANCION` | C.R./D. 90-2025/26 difiere del texto aprobado en el punto 94 (similitud 45%): aprobado «…primero su beneplacito por el 83 aniversario…» / sancionado «…primero de interes provincial el 57 aniversario…» |
| 3 | p.9757 | `TEXTO_SANCION` | C.R./D. 143-2025/26 difiere del texto aprobado en el punto 147 (similitud 35%): aprobado «…primero su beneplacito por el reconocimiento a los…» / sancionado «…primero su reconocimiento al plantel…» |
| 4 | p.10030 | `TEXTO_SANCION` | C.R./D. 182-2025/26 difiere del texto aprobado en el punto 186 (similitud 30%): aprobado «…primero de interes provincial…» / sancionado «…primero su beneplacito por el dia del trabajador de prensa que…» |

**🟡 Para revisar (8)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 5 | p.1088 | `CIERRE_MULTIPLE` | 2 acotaciones 'Era la hora' en el debate (¿cuarto intermedio?) |
| 6 | p.9077 | `TEXTO_SANCION` | C.R./D. 45-2025/26 difiere del texto aprobado en el punto 49 (similitud 86%): aprobado «…y desarrollo local realizado desde marzo hasta mayo…» / sancionado «…y desarrollo local que se realiza entre los meses de marzo y mayo…» |
| 7 | p.9276 | `TEXTO_SANCION` | C.R./D. 74-2025/26 difiere del texto aprobado en el punto 78 (similitud 75%): aprobado «…primero su beneplacito al equipo de basquet adaptado del club luz…» / sancionado «…primero su beneplacito por el ascenso del club luz…» |
| 8 | p.9359 | `TEXTO_SANCION` | C.R./D. 86-2025/26 difiere del texto aprobado en el punto 90 (similitud 85%): aprobado «…poder ejecutivo provincial escuela de taekwondo kyorugui de la localidad de jardin america academia internacional pakua…» / sancionado «…poder ejecutivo provincial academia internacional pakua…» |
| 9 | p.9525 | `TEXTO_SANCION` | C.R./D. 110-2025/26 difiere del texto aprobado en el punto 114 (similitud 88%): aprobado «…la participacion de la camara de representantes de la…» / sancionado «…la participacion de representantes de esta…» |
| 10 | p.9560 | `TEXTO_SANCION` | C.R./D. 115-2025/26 difiere del texto aprobado en el punto 119 (similitud 90%): aprobado «…ejecutivo provincial y bripaem…» / sancionado «…ejecutivo provincial y al bloque regional de intendentes prefectos alcaldes y empresarios del mercosur…» |
| 11 | p.9567 | `TEXTO_SANCION` | C.R./D. 116-2025/26 difiere del texto aprobado en el punto 120 (similitud 89%): aprobado «…su beneplacito por la obtencion de las medallas de…» / sancionado «…su beneplacito por las medallas de…» |
| 12 | p.9679 | `TEXTO_SANCION` | C.R./D. 132-2025/26 difiere del texto aprobado en el punto 136 (similitud 80%): aprobado «…por la jornada por el dia…» / sancionado «…por la jornada acceso a derechos de las personas con discapacidad desafios y estrategias que por…» |

**⚪ Avisos de formato**: `ESTILO` ×2 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 372**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 13 | 🔴 | p.3742 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 90-2025/26 está en '94 -DECLARACIÓN 57.°ANIVERSARIO DEL INSTITUTO POLITÉCNICO SAN AR' (D-67400/25), pero el informe asigna C.R./D. 90-2025/26 a D-67387/25; según el informe, D-67400/25 corresponde a C.R./D. 91-2025/26 — debería decir '*Ver Declaración C.R./D. 91-2025/26, en Apéndice' |
| 14 | 🔴 | p.9757 | `INF_NATURALEZA` | C.R./D. 143-2025/26: el informe dice 'beneplácito' y la sanción declara 'reconocimiento' — cambia lo sancionado |
| 15 | 🟡 | p.311 | `INF_EXPTE_ANIO` | C.R./D. S/T 12-2025/26: el diario dice D-66698/24 y el informe D-66698/25 (mismo número, otro año: errata en uno de los dos) |
| 16 | 🟡 | p.2794 | `INF_EXPTE_ANIO` | C.R./D. 60-2025/26: el diario dice D-66681/25 y el informe D-66681/24 (mismo número, otro año: errata en uno de los dos) |
| 17 | 🟡 | p.2848 | `INF_EXPTE_ANIO` | C.R./D. 62-2025/26: el diario dice D-66806/25 y el informe D-66806/24 (mismo número, otro año: errata en uno de los dos) |
| 18 | 🟡 | p.5327 | `INF_EXPTE_ANIO` | C.R./D. 144-2025/26: el diario dice D-66700/23 y el informe D-66700/24 (mismo número, otro año: errata en uno de los dos) |
| 19 | 🟡 | p.5354 | `INF_EXPTE_ANIO` | C.R./D. 145-2025/26: el diario dice D-66729/29 y el informe D-66729/24 (mismo número, otro año: errata en uno de los dos) |
| 20 | 🟡 | p.5444 | `INF_EXPTE_ANIO` | C.R./D. 148-2025/26: el diario dice D-66855/24 y el informe D-66855/25 (mismo número, otro año: errata en uno de los dos) |
| 21 | 🟡 | p.5472 | `INF_EXPTE_ANIO` | C.R./D. 149-2025/26: el diario dice D-66857/24 y el informe D-66857/25 (mismo número, otro año: errata en uno de los dos) |
| 22 | 🟡 | p.6410 | `INF_EXPTE_DISTINTO` | La remisión a C.R./D. 182-2025/26 está en '186 -DECLARACIÓN DÍA DEL TRABAJADOR DE PRENSA', que nombra D-64186/24; el informe asigna C.R./D. 182-2025/26 a D-67186/25 (¿errata en el número de expediente?) |
| 23 | 🟡 | p.6594 | `INF_EXPTE_ANIO` | C.R./D. 188-2025/26: el diario dice D-67473/25 y el informe D-67473/24 (mismo número, otro año: errata en uno de los dos) |
| 24 | 🟡 | p.9757 | `INF_TEMA` | C.R./D. 143-2025/26: el texto sancionado no se parece al tema del informe (coinciden 8% de las palabras): «Declarando su beneplácito por el reconocimiento a los ex Soldados Bajo Bandera Convocados y Movilizados, reali…» |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×2

<a id="d31"></a>

### 26-06-2025 · Diario D 250626 final.docx

III Sesión Ordinaria · 🔴 10 · 🟡 3 · ⚪ 2 · [↑ resumen](#resumen)

**🔴 Errores (10)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | todo el diario | `ZONA_CIERRE` | No se encontró el cierre: ni '- Era la hora ...' ni 'se levanta la sesión' |
| 2 | p.228 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 15-2025/26, que no está en el Apéndice |
| 3 | p.236 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 16-2025/26, que no está en el Apéndice |
| 4 | p.243 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 17-2025/26, que no está en el Apéndice |
| 5 | p.257 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 18-2025/26, que no está en el Apéndice |
| 6 | p.280 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 19-2025/26, que no está en el Apéndice |
| 7 | p.1970 | `VER_TIPO` | Dice 'resoluci…' pero el número es de C.R./D. 216-2025/26 |
| 8 | p.5247 | `PUNTO_REPETIDO` | El punto 155 está dos veces |
| 9 | p.5478 | `PUNTO_SALTO` | Del punto 161 se pasa al 170 |
| 10 | p.5794 | `PUNTO_SALTO` | Del punto 176 se pasa al 178 |

**🟡 Para revisar (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 11 | p.7675 | `VER_DUPLICADO` | C.R./D. 396-2025/26 citada 2 veces (párrafos 7649, 7675) |
| 12 | p.9987 | `EXPTE_NIVEL` | D-67848/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 13 | p.12559 | `EXPTE_NIVEL` | D-67711/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |

**⚪ Avisos de formato**: `ESTILO` ×2

**Cruce con el Informe de Sesión N.° 373**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 14 | 🔴 | p.7649 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 396-2025/26 está en '235 -DECLARACIÓN VI JORNADA DE MEDICINA INTERNA Y V JORNADA DE IN' (D-67364/25), pero el informe asigna C.R./D. 396-2025/26 a D-67365/25; según el informe, D-67364/25 corresponde a C.R./D. 395-2025/26 — debería decir '*Ver Declaración C.R./D. 395-2025/26, en Apéndice' |
| 15 | 🔴 | p.13765 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 15-2025/26 (D-67974/25) y el Apéndice no la tiene |
| 16 | 🔴 | p.13765 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 16-2025/26 (D-67976/25, D-67794/25) y el Apéndice no la tiene |
| 17 | 🔴 | p.13765 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 17-2025/26 (D-67979/25) y el Apéndice no la tiene |
| 18 | 🔴 | p.13765 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 18-2025/26 (D-68017/25) y el Apéndice no la tiene |
| 19 | 🔴 | p.13765 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 19-2025/26 (D-67936/25) y el Apéndice no la tiene |
| 20 | 🟡 | p.1231 | `INF_EXPTE_AUSENTE` | El diario remite a C.R./R. 13-2025/26 pero nunca nombra D-67945/25, que es el expediente según el informe |
| 21 | 🟡 | p.2836 | `INF_EXPTE_ANIO` | C.R./D. 240-2025/26: el diario dice D-67648/25 y el informe D-67648/24 (mismo número, otro año: errata en uno de los dos) |
| 22 | 🟡 | p.2874 | `INF_EXPTE_ANIO` | C.R./D. 241-2025/26: el diario dice D-67664/25 y el informe D-67664/24 (mismo número, otro año: errata en uno de los dos) |
| 23 | 🟡 | p.2937 | `INF_EXPTE_ANIO` | C.R./D. 243-2025/26: el diario dice D-67630/25 y el informe D-67630/24 (mismo número, otro año: errata en uno de los dos) |
| 24 | 🟡 | p.4067 | `INF_EXPTE_ANIO` | C.R./D. 284-2025/26: el diario dice D-67616/25 y el informe D-67616/26 (mismo número, otro año: errata en uno de los dos) |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×2

<a id="d32"></a>

### 03-07-2025 · VI ORDINARIA VI REUNION 03 07 2025.docx

IV Sesión Ordinaria · 🔴 4 · 🟡 8 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.735 | `VER_SIN_SANCION` | Remite a Ley VI - N.° 352, que no está en el Apéndice |
| 2 | p.2112 | `PUNTO_SALTO` | Del punto 64 se pasa al 66 |
| 3 | p.2153 | `PUNTO_REPETIDO` | El punto 66 está dos veces |
| 4 | p.2970 | `PUNTO_SALTO` | Del punto 93 se pasa al 95 |

**🟡 Para revisar (8)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 5 | p.26 | `QUORUM` | Quórum de apertura 36, la portada lista 37 (¿llegaron 1 después?) |
| 6 | p.4482 | `EXPTE_NIVEL` | D-68047/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 7 | p.5630 | `EXPTE_NIVEL` | D-68105/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 8 | p.5875 | `EXPTE_NIVEL` | D-68117/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 9 | p.6098 | `EXPTE_NIVEL` | D-68098/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 10 | p.6353 | `SANCION_HUERFANA` | Ley VII - N.° 352 está en el Apéndice y nada remite a ella |
| 11 | p.6832 | `TEXTO_SANCION` | C.R./D. 450-2025/26 difiere del texto aprobado en el punto 69 (similitud 88%): aprobado «…realizara en las localidades de leandro n…» / sancionado «…realizara en las ciudades de leandro n…» |
| 12 | p.7014 | `TEXTO_SANCION` | C.R./D. 476-2025/26 difiere del texto aprobado en el punto 96 (similitud 89%): aprobado «…entre aerolineas argentinas s a e iberia lineas…» / sancionado «…entre aerolineas argentinas sa e iberia lineas…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 374**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 13 | 🔴 | p.6343 | `INF_SIN_SANCION` | El informe registra Ley VI - N.° 352 (D-63131/23) y el Apéndice no la tiene |
| 14 | 🟡 | p.52 | `INF_EXPTE_AUSENTE` | El diario remite a C.R./R. 14-2025/26 pero nunca nombra PE-11199/25, PE-11200/25, que es el expediente según el informe |
| 15 | 🟡 | p.212 | `INF_EXPTE_ANIO` | C.R./D. S/T 21-2025/26: el diario dice D-68101/25 y el informe D-68101/23 (mismo número, otro año: errata en uno de los dos) |
| 16 | 🟡 | p.234 | `INF_EXPTE_ANIO` | C.R./D. S/T 22-2025/26: el diario dice D-67972/25 y el informe D-67972/23 (mismo número, otro año: errata en uno de los dos) |
| 17 | 🟡 | p.2203 | `INF_EXPTE_ANIO` | C.R./D. 448-2025/26: el diario dice D-66678/25 y el informe D-66678/24 (mismo número, otro año: errata en uno de los dos) |
| 18 | 🟡 | p.6353 | `INF_NO_INFORMADA` | Ley VII - N.° 352 está en el Apéndice y el informe de sesión no la registra |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×2

<a id="d33"></a>

### 10-07-2025 · V ORDINARIA VII REUNION 10 JUL 2025.docx

V Sesión Ordinaria · 🔴 8 · 🟡 9 · ⚪ 2 · [↑ resumen](#resumen)

**🔴 Errores (8)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.975 | `VER_TIPO` | Dice 'declaraci…' pero el número es de C.R./R. 17-2025/26 |
| 2 | p.3470 | `PUNTO_SALTO` | Del punto 111 se pasa al 113 |
| 3 | p.3578 | `PUNTO_SALTO` | Del punto 116 se pasa al 118 |
| 4 | p.4469 | `PUNTO_SALTO` | Del punto 147 se pasa al 150 |
| 5 | p.4594 | `PUNTO_SALTO` | Del punto 152 se pasa al 154 |
| 6 | p.4974 | `PUNTO_REPETIDO` | El punto 167 está dos veces |
| 7 | p.6834 | `TEXTO_SANCION` | C.R./D. 584-2025/26 difiere del texto aprobado en el punto 111 (similitud 43%): aprobado «…su beneplacito por la charla involucrate abordaje de las violencias realizada en la casa de la…» / sancionado «…su beneplacito por el 29 aniversario de la liga…» |
| 8 | p.6876 | `TEXTO_SANCION` | C.R./D. 591-2025/26 difiere del texto aprobado en el punto 120 (similitud 32%): aprobado «…primero su beneplacito por las 19 jornadas…» / sancionado «…primero de interes provincial las jornadas de…» |

**🟡 Para revisar (9)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 9 | p.26 | `QUORUM` | Quórum de apertura 31, la portada lista 34 (¿llegaron 3 después?) |
| 10 | p.6400 | `TEXTO_SANCION` | C.R./D. 512-2025/26 difiere del texto aprobado en el punto 40 (similitud 90%): aprobado «…poder ejecutivo provincial municipalidad de bonpland…» / sancionado «…poder ejecutivo provincial y a la municipalidad de bonpland…» |
| 11 | p.6635 | `TEXTO_SANCION` | C.R./D. 551-2025/26 difiere del texto aprobado en el punto 79 (similitud 88%): aprobado «…ejecutivo provincial y al honorable consejo deliberante de la ciudad de…» / sancionado «…ejecutivo provincial y a la municipalidad de…» |
| 12 | p.6689 | `TEXTO_SANCION` | C.R./D. 560-2025/26 difiere del texto aprobado en el punto 88 (similitud 87%): aprobado «…provincia municipalidad de eldorado municipalidad de…» / sancionado «…provincia municipalidad de colonia wanda municipalidad de eldorado municipalidad de…» |
| 13 | p.6731 | `TEXTO_SANCION` | C.R./D. 567-2025/26 difiere del texto aprobado en el punto 95 (similitud 90%): aprobado «…al poder ejecutivo ministerio de trabajo y empleo de la provincia ministerio de trabajo…» / sancionado «…al poder ejecutivo provincial ministerio de trabajo…» |
| 14 | p.7010 | `TEXTO_SANCION` | C.R./D. 613-2025/26 difiere del texto aprobado en el punto 142 (similitud 87%): aprobado «…presentacion del primer revelamiento de animales de…» / sancionado «…presentacion del primer relevamiento de animales de…» |
| 15 | p.7046 | `SANCION_HUERFANA` | C.R./D. 619-2025/26 está en el Apéndice y nada remite a ella |
| 16 | p.7052 | `SANCION_HUERFANA` | C.R./D. 620-2025/26 está en el Apéndice y nada remite a ella |
| 17 | p.7173 | `TEXTO_SANCION` | C.R./D. 640-2025/26 difiere del texto aprobado en el punto 169 (similitud 79%): aprobado «…convenciones y eventos los dias 27 28 y…» / sancionado «…convenciones y eventos del 27 al 29…» |

**⚪ Avisos de formato**: `ESTILO` ×1 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 375**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 18 | 🟡 | p.559 | `INF_SIN_REMISION` | D-67977/25 se trata en el cuerpo (p.559) y no tiene remisión a C.R./D. 619-2025/26: falta '*Ver Declaración C.R./D. 619-2025/26, en Apéndice' |
| 19 | 🟡 | p.560 | `INF_SIN_REMISION` | D-67845/25 se trata en el cuerpo (p.560) y no tiene remisión a C.R./D. 620-2025/26: falta '*Ver Declaración C.R./D. 620-2025/26, en Apéndice' |
| 20 | 🟡 | p.3655 | `INF_EXPTE_DISTINTO` | La remisión a C.R./D. 591-2025/26 está en '120 -DECLARACIÓN JORNADAS DE HIPOACUSIA PARA FAMILIAS A REALIZARS', que nombra D-60109/22; el informe asigna C.R./D. 591-2025/26 a D-68109/25 (¿errata en el número de expediente?) |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×5 · `INF_ILEGIBLE` ×1

<a id="d34"></a>

### 21-08-2025 · Diario VT- 21-08-2025  COMPLETO.docx

🔴 6 · 🟡 16 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (6)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.23 | `ASISTENCIA_FALTA` | UMFURER, Nancy Karina: en funciones el 2025-08-21 y no figura ni en Presentes ni en Ausentes |
| 2 | p.201 | `VER_SIN_SANCION` | Remite a C.R./D. 35-2025/26, que no está en el Apéndice |
| 3 | p.237 | `VER_SIN_SANCION` | Remite a C.R./D. 36-2025/26, que no está en el Apéndice |
| 4 | p.245 | `VER_SIN_SANCION` | Remite a C.R./D. 37-2025/26, que no está en el Apéndice |
| 5 | p.254 | `VER_SIN_SANCION` | Remite a C.R./D. 39-2025/26, que no está en el Apéndice |
| 6 | p.268 | `VER_SIN_SANCION` | Remite a C.R./D. 39-2025/26, que no está en el Apéndice |

**🟡 Para revisar (16)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 7 | p.25 | `QUORUM` | Quórum de apertura 38, la portada lista 39 (¿llegaron 1 después?) |
| 8 | p.52 | `SUBPUNTO_CONTINUA` | 'II' quedó bajo el punto 5 (APROBACIÓN LICENCIA DIPUTADO) continuando la numeración del anterior |
| 9 | p.82 | `ORADOR_DESCONOCIDO` | 'Sra. Umfurer' no está en la lista de asistencia (¿errata o invitado?) |
| 10 | p.268 | `VER_DUPLICADO` | C.R./D. 39-2025/26 citada 2 veces (párrafos 254, 268) |
| 11 | p.7006 | `EXPTE_NIVEL` | D-68317/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 12 | p.8245 | `EXPTE_NIVEL` | D-68602/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 13 | p.8353 | `EXPTE_NIVEL` | D-68604/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 14 | p.8368 | `EXPTE_NIVEL` | D-68548/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 15 | p.8382 | `EXPTE_NIVEL` | D-68549/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 16 | p.8393 | `EXPTE_NIVEL` | D-68606/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 17 | p.8407 | `EXPTE_NIVEL` | D-68575/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 18 | p.8622 | `SANCION_HUERFANA` | C.R./D. S/T 35-2025/26 está en el Apéndice y nada remite a ella |
| 19 | p.8629 | `SANCION_HUERFANA` | C.R./D. S/T 36-2025/26 está en el Apéndice y nada remite a ella |
| 20 | p.8636 | `SANCION_HUERFANA` | C.R./D. S/T 37-2025/26 está en el Apéndice y nada remite a ella |
| 21 | p.8643 | `SANCION_HUERFANA` | C.R./D. S/T 38-2025/26 está en el Apéndice y nada remite a ella |
| 22 | p.8650 | `SANCION_HUERFANA` | C.R./D. S/T 39-2025/26 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 376**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 23 | 🟡 | p.65 | `INF_SIN_REMISION` | D-68550/25 se trata en el cuerpo (p.65) y no tiene remisión a C.R./D. S/T 39-2025/26: falta '*Ver Declaración C.R./D. S/T. 39-2025/26, en Apéndice' |
| 24 | 🟡 | p.88 | `INF_SIN_REMISION` | D-68602/25 se trata en el cuerpo (p.88) y no tiene remisión a C.R./D. S/T 36-2025/26: falta '*Ver Declaración C.R./D. S/T. 36-2025/26, en Apéndice' |
| 25 | 🟡 | p.106 | `INF_SIN_REMISION` | D-68336/25 se trata en el cuerpo (p.106) y no tiene remisión a C.R./D. S/T 37-2025/26: falta '*Ver Declaración C.R./D. S/T. 37-2025/26, en Apéndice' |
| 26 | 🟡 | p.106 | `INF_SIN_REMISION` | D-68599/25 se trata en el cuerpo (p.106) y no tiene remisión a C.R./D. S/T 38-2025/26: falta '*Ver Declaración C.R./D. S/T. 38-2025/26, en Apéndice' |
| 27 | 🟡 | p.187 | `INF_SIN_REMISION` | D-68514/25 se trata en el cuerpo (p.187) y no tiene remisión a C.R./D. S/T 35-2025/26: falta '*Ver Declaración C.R./D. S/T. 35-2025/26, en Apéndice' |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

<a id="d35"></a>

### 28-08-2025 · VII ORDINARIA 28 08 25.docx

VII Sesión Ordinaria · 🔴 1 · 🟡 5 · ⚪ 2 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.5658 | `TEXTO_SANCION` | C.R./D. 680-2025/26 difiere del texto aprobado en el punto 32 (similitud 41%): aprobado «…beneplacito por el primer jubileo provincial de catequistas que bajo el lema jubileo 2025 peregrinos de…» / sancionado «…beneplacito por el dia mundial de la asistencia…» |

**🟡 Para revisar (5)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.27 | `QUORUM` | Quórum de apertura 36, la portada lista 37 (¿llegaron 1 después?) |
| 3 | p.579 | `PALABRA_OTRO` | Se da la palabra a 'Zawicz' y habla 'Sawicz' |
| 4 | p.5706 | `TEXTO_SANCION` | C.R./D. 688-2025/26 difiere del texto aprobado en el punto 40 (similitud 81%): aprobado «…el encuentro nacional en homenaje al papa francisco que bajo el lema la senda franciscana…» / sancionado «…el encuentro nacional la senda franciscana…» |
| 5 | p.5851 | `TEXTO_SANCION` | C.R./D. 712-2025/26 difiere del texto aprobado en el punto 64 (similitud 87%): aprobado «…poder ejecutivo provincial instituto justo cruz itks y al instructor marcelo rodriguez…» / sancionado «…poder ejecutivo provincial instructor marcelo rodriguez…» |
| 6 | p.5935 | `TEXTO_SANCION` | C.R./D. 726-2025/26 difiere del texto aprobado en el punto 78 (similitud 84%): aprobado «…por la jornada sobre ciberdelitos evidencia…» / sancionado «…por la jornada de actualizacion y capacitacion sobre las recientes…» |

**⚪ Avisos de formato**: `SEPARADOR` ×1 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 377**

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×2

Sin observaciones sobre el diario.

<a id="d36"></a>

### 04-09-2025 · VIII ORDINARIA 04 09 25.docx

VIII Sesión Ordinaria · 🔴 11 · 🟡 10 · ⚪ 3 · [↑ resumen](#resumen)

**🔴 Errores (11)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.211 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 47-2025/26, que no está en el Apéndice |
| 2 | p.218 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 48-2025/26, que no está en el Apéndice |
| 3 | p.280 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 49-2025/26, que no está en el Apéndice |
| 4 | p.287 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 50-2025/26, que no está en el Apéndice |
| 5 | p.294 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 51-2025/26, que no está en el Apéndice |
| 6 | p.319 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 52-2025/26, que no está en el Apéndice |
| 7 | p.326 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 53-2025/26, que no está en el Apéndice |
| 8 | p.337 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 54-2025/26, que no está en el Apéndice |
| 9 | p.344 | `VER_SIN_SANCION` | Remite a C.R./D. S/T 55-2025/26, que no está en el Apéndice |
| 10 | p.7258 | `TEXTO_SANCION` | C.R./D. 804-2025/26 difiere del texto aprobado en el punto 84 (similitud 56%): aprobado «…primero su reconocimiento por consagrarse subcampeona del 1 campeonato argentino olimpiada escolar de ajedrez categoria sub…» / sancionado «…primero su reconocimiento a la ajedrecista…» |
| 11 | p.7385 | `TEXTO_SANCION` | C.R./D. 825-2025/26 difiere del texto aprobado en el punto 106 (similitud 44%): aprobado «…beneplacito por la participacion del equipo de…» / sancionado «…beneplacito por la visita de representantes del consejo de…» |

**🟡 Para revisar (10)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 12 | p.27 | `QUORUM` | Quórum de apertura 37, la portada lista 38 (¿llegaron 1 después?) |
| 13 | p.1648 | `VER_DUPLICADO` | C.R./D. 773-2025/26 citada 2 veces (párrafos 1619, 1648) |
| 14 | p.3163 | `VER_DUPLICADO` | C.R./D. 822-2025/26 citada 2 veces (párrafos 3133, 3163) |
| 15 | p.5387 | `EXPTE_NIVEL` | D-68725/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 16 | p.7034 | `TEXTO_SANCION` | C.R./D. 767-2025/26 difiere del texto aprobado en el punto 47 (similitud 87%): aprobado «…provincial la exportacion de la primera…» / sancionado «…provincial la exportacion a estados unidos de la primera…» |
| 17 | p.7120 | `TEXTO_SANCION` | C.R./D. 781-2025/26 difiere del texto aprobado en el punto 61 (similitud 67%): aprobado «…interes provincial la fabricacion del misionero cristian emanuel steffen de una innovadora podadora hidraulica de…» / sancionado «…interes provincial la podadora hidraulica de…» |
| 18 | p.7252 | `TEXTO_SANCION` | C.R./D. 803-2025/26 difiere del texto aprobado en el punto 83 (similitud 90%): aprobado «…localidad de tobuna que se realizo el 2 de…» / sancionado «…localidad de tobuna celebrado el 8 de…» |
| 19 | p.7403 | `TEXTO_SANCION` | C.R./D. 828-2025/26 difiere del texto aprobado en el punto 109 (similitud 90%): aprobado «…participacion del ministro de educacion de…» / sancionado «…participacion del ministro secretario de educacion ciencia…» |
| 20 | p.7631 | `TEXTO_SANCION` | C.R./D. 866-2025/26 difiere del texto aprobado en el punto 147 (similitud 75%): aprobado «…provincial el trabajo investigacion y capacitacion…» / sancionado «…provincial el trabajo de investigacion de la…» |
| 21 | p.7643 | `TEXTO_SANCION` | C.R./D. 868-2025/26 difiere del texto aprobado en el punto 149 (similitud 84%): aprobado «…su beneplacito por el dia mundial…» / sancionado «…su beneplacito por la semana de lucha contra el cancer de…» |

**⚪ Avisos de formato**: `ESTILO` ×2 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 378**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 22 | 🔴 | p.3243 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 825-2025/26 está en '106 -DECLARACIÓN PARTICIPACIÓN DEL EQUIPO DE FÚTBOL FEMENINO ATLE' (D-68334/25), pero el informe asigna C.R./D. 825-2025/26 a D-68400/25; según el informe, D-68334/25 corresponde a C.R./D. 824-2025/26 — debería decir '*Ver Declaración C.R./D. 824-2025/26, en Apéndice' |
| 23 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 47-2025/26 (D-68643/25) y el Apéndice no la tiene |
| 24 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 48-2025/26 (D-68806/25) y el Apéndice no la tiene |
| 25 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 49-2025/26 (D-68284/25) y el Apéndice no la tiene |
| 26 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 50-2025/26 (D-68813/25) y el Apéndice no la tiene |
| 27 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 51-2025/26 (D-68761/25) y el Apéndice no la tiene |
| 28 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 52-2025/26 (D-68807/25) y el Apéndice no la tiene |
| 29 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 53-2025/26 (D-68782/25) y el Apéndice no la tiene |
| 30 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 54-2025/26 (D-68756/25) y el Apéndice no la tiene |
| 31 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 55-2025/26 (D-68767/25) y el Apéndice no la tiene |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

<a id="d37"></a>

### 11-09-2025 · Diario D 250911 COMPLETO TERMINADO.docx

IX Sesión Ordinaria · 🔴 1 · 🟡 4 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.5797 | `TEXTO_SANCION` | C.R./D. 908-2025/26 difiere del texto aprobado en el punto 45 (similitud 47%): aprobado «…interes provincial la 8 a edicion de…» / sancionado «…interes provincial la 5 a edicion de…» |

**🟡 Para revisar (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.4553 | `EXPTE_NIVEL` | D-68784/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 3 | p.5712 | `TEXTO_SANCION` | C.R./D. 894-2025/26 difiere del texto aprobado en el punto 31 (similitud 86%): aprobado «…poder ejecutivo provincial a la municipalidad…» / sancionado «…poder ejecutivo provincial y a la municipalidad…» |
| 4 | p.5947 | `TEXTO_SANCION` | C.R./D. 933-2025/26 difiere del texto aprobado en el punto 70 (similitud 82%): aprobado «…primero de interes provincial la participacion de…» / sancionado «…primero su beneplacito por la destacada participacion…» |
| 5 | p.5983 | `TEXTO_SANCION` | C.R./D. 939-2025/26 difiere del texto aprobado en el punto 76 (similitud 90%): aprobado «…de interes provincial al hito de demarcacion…» / sancionado «…de interes provincial el hito de demarcacion…» |

**⚪ Avisos de formato**: `ESTILO` ×1

**Cruce con el Informe de Sesión N.° 379**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 6 | 🔴 | p.1522 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 908-2025/26 está en '45 -DECLARACIÓN LA 8.a EDICIÓN DE LA FIESTA PROVINCIAL DE LA YER' (D-68562/25), pero el informe asigna C.R./D. 908-2025/26 a D-68533/25; según el informe, D-68562/25 corresponde a C.R./D. 909-2025/26 — debería decir '*Ver Declaración C.R./D. 909-2025/26, en Apéndice' |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_ILEGIBLE` ×1

<a id="d38"></a>

### 18-09-2025 · D 250918 COMPLETO TERMINADO.docx

X Sesión Ordinaria · 🔴 1 · 🟡 11 · ⚪ 0 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.5043 | `TEXTO_SANCION` | C.R./D. 997-2025/26 difiere del texto aprobado en el punto 55 (similitud 47%): aprobado «…beneplacito por el 12 encuentro nacional de renault 12…» / sancionado «…beneplacito por el 68 aniversario del superior tribunal de justicia de…» |

**🟡 Para revisar (11)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.27 | `QUORUM` | Quórum de apertura 38, la portada lista 40 (¿llegaron 2 después?) |
| 3 | p.2193 | `VER_DUPLICADO` | C.R./D. 1007-2025/26 citada 2 veces (párrafos 2167, 2193) |
| 4 | p.4336 | `EXPTE_NIVEL` | D-69003/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 5 | p.4475 | `EXPTE_NIVEL` | D-68995/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 6 | p.4697 | `SANCION_HUERFANA` | Ley VI - N.° 359 está en el Apéndice y nada remite a ella |
| 7 | p.4904 | `TEXTO_SANCION` | C.R./D. 974-2025/26 difiere del texto aprobado en el punto 33 (similitud 88%): aprobado «…no pudieron callar realizadas en la ciudad…» / sancionado «…no pudieron callar realizado en la ciudad…» |
| 8 | p.4916 | `TEXTO_SANCION` | C.R./D. 976-2025/26 difiere del texto aprobado en el punto 35 (similitud 65%): aprobado «…posse municipalidad de colonia aurora municipalidad de el soberbio municipalidad de san vicente municipalidad de fracran…» / sancionado «…posse municipalidad de aristobulo del valle…» |
| 9 | p.5091 | `TEXTO_SANCION` | C.R./D. 1005-2025/26 difiere del texto aprobado en el punto 63 (similitud 89%): aprobado «…de la provincia en el marco del…» / sancionado «…de la provincia durante el campeonato mundial…» |
| 10 | p.5175 | `TEXTO_SANCION` | C.R./D. 1019-2025/26 difiere del texto aprobado en el punto 78 (similitud 88%): aprobado «…ciudad de posadas los dias 11 12 y…» / sancionado «…ciudad de posadas del 11 al 13…» |
| 11 | p.5229 | `TEXTO_SANCION` | C.R./D. 1028-2025/26 difiere del texto aprobado en el punto 87 (similitud 86%): aprobado «…centro medico schmidt entro unico coordinador de ablaciones e implantes de misiones coordinador de ablacion e…» / sancionado «…centro medico schmidt…» |
| 12 | p.5247 | `TEXTO_SANCION` | C.R./D. 1031-2025/26 difiere del texto aprobado en el punto 90 (similitud 88%): aprobado «…ciencia y tecnologia de la provincia municipalidad de apostoles consejo general de…» / sancionado «…ciencia y tecnologia consejo general de…» |

**Cruce con el Informe de Sesión N.° 380**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 13 | 🟡 | p.334 | `INF_SIN_REMISION` | D-63584/23 se trata en el cuerpo (p.334) y no tiene remisión a Ley VI - N.° 359: falta '*Ver Ley VI - N.° 359, en Apéndice' |
| 14 | 🟡 | p.775 | `INF_EXPTE_ANIO` | Ley XVI - N.° 184: el diario dice D-66325/24 y el informe D-66325/21 (mismo número, otro año: errata en uno de los dos) |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

<a id="d39"></a>

### 25-09-2025 · D 250925 COMPLETO TERMINADO.docx

XI Sesión Ordinaria · 🔴 0 · 🟡 12 · ⚪ 1 · [↑ resumen](#resumen)

**🟡 Para revisar (12)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.4716 | `EXPTE_NIVEL` | D-69052/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 2 | p.5092 | `EXPTE_NIVEL` | D-69067/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 3 | p.5720 | `TEXTO_SANCION` | C.R./D. 1061-2025/26 difiere del texto aprobado en el punto 57 (similitud 88%): aprobado «…primero de interes provincial el congreso de…» / sancionado «…primero su beneplacito por el congreso de…» |
| 4 | p.5726 | `TEXTO_SANCION` | C.R./D. 1062-2025/26 difiere del texto aprobado en el punto 58 (similitud 88%): aprobado «…primero de interes provincial las xxxvii jornadas…» / sancionado «…primero su beneplacito por las xxxvii jornadas…» |
| 5 | p.5738 | `TEXTO_SANCION` | C.R./D. 1064-2025/26 difiere del texto aprobado en el punto 60 (similitud 82%): aprobado «…argentino en el masters hockey panam…» / sancionado «…argentino en el panamericano masters que se…» |
| 6 | p.5756 | `TEXTO_SANCION` | C.R./D. 1067-2025/26 difiere del texto aprobado en el punto 63 (similitud 89%): aprobado «…vl3 en el pan american south american canoe sprint championship realizado en la…» / sancionado «…vl3 en el campeonato sudamericano y panamericano de paracanotaje realizado en la…» |
| 7 | p.5768 | `TEXTO_SANCION` | C.R./D. 1069-2025/26 difiere del texto aprobado en el punto 65 (similitud 87%): aprobado «…primero de interes provincial el encuentro de…» / sancionado «…primero su beneplacito por el encuentro de…» |
| 8 | p.5786 | `TEXTO_SANCION` | C.R./D. 1072-2025/26 difiere del texto aprobado en el punto 68 (similitud 86%): aprobado «…por el dia de los derechos…» / sancionado «…por el dia nacional de los derechos…» |
| 9 | p.5870 | `TEXTO_SANCION` | C.R./D. 1086-2025/26 difiere del texto aprobado en el punto 82 (similitud 87%): aprobado «…reciclar realizado por el municipio de eldorado segundo…» / sancionado «…reciclar realizado por la ciudad de eldorado segundo…» |
| 10 | p.5900 | `TEXTO_SANCION` | C.R./D. 1091-2025/26 difiere del texto aprobado en el punto 87 (similitud 89%): aprobado «…ramon madariaga y alcolegio de profesionales de…» / sancionado «…ramon madariaga y al colegio de profesionales de…» |
| 11 | p.5906 | `TEXTO_SANCION` | C.R./D. 1092-2025/26 difiere del texto aprobado en el punto 88 (similitud 89%): aprobado «…instituto medico de especialista rehabilitacion fundacion nona…» / sancionado «…instituto medico de especialistas rehabilitacion fundacion nona…» |
| 12 | p.5912 | `TEXTO_SANCION` | C.R./D. 1093-2025/26 difiere del texto aprobado en el punto 89 (similitud 90%): aprobado «…de salud publica parque de la…» / sancionado «…de salud publica de la provincia parque de la…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

<a id="d40"></a>

### 02-10-2025 · Diario  251002 COMPLETO TERMINADO.docx

XII Sesión Ordinaria · 🔴 1 · 🟡 3 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.2568 | `PUNTO_REPETIDO` | El punto 74 está dos veces |

**🟡 Para revisar (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.508 | `PALABRA_GENERO` | 'la diputada Vaider' pero el turno dice 'Sr.' |
| 3 | p.6340 | `TEXTO_SANCION` | C.R./D. 1127-2025/26 difiere del texto aprobado en el punto 45 (similitud 77%): aprobado «…oberena que se realizara en el parque…» / sancionado «…oberena que se realiza en el parque…» |
| 4 | p.6460 | `TEXTO_SANCION` | C.R./D. 1147-2025/26 difiere del texto aprobado en el punto 65 (similitud 87%): aprobado «…200 anos de inmigracion alemana en…» / sancionado «…200 anos de la inmigracion alemana en…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 382**

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×2 · `INF_TIPO` ×1

Sin observaciones sobre el diario.

<a id="d41"></a>

### 09-10-2025 · DIARIO 251009 COMPLETO TERMINADO.docx

XIII Sesión Ordinaria · 🔴 2 · 🟡 10 · ⚪ 2 · [↑ resumen](#resumen)

**🔴 Errores (2)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.7702 | `TEXTO_SANCION` | C.R./D. 1200-2025/26 difiere del texto aprobado en el punto 52 (similitud 16%): aprobado «…primero de interes provincial la xxv edicion de la fiesta provincial de la mandioca y la…» / sancionado «…primero su beneplacito por la 11…» |
| 2 | p.8206 | `TEXTO_SANCION` | C.R./D. 1283-2025/26 difiere del texto aprobado en el punto 135 (similitud 48%): aprobado «…su beneplacito por la jornada de…» / sancionado «…su beneplacito por el lanzamiento del mes rosa para la prevencion y…» |

**🟡 Para revisar (10)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 3 | p.26 | `QUORUM` | Quórum de apertura 39, la portada lista 40 (¿llegaron 1 después?) |
| 4 | p.61 | `SUBPUNTO_CONTINUA` | 'II' quedó bajo el punto 6 (MOCIÓN DE DISPOSICIÓN DE INSTALACIONES P) continuando la numeración del anterior |
| 5 | p.679 | `VER_DUPLICADO` | C.R./R. 33-2025/26 citada 2 veces (párrafos 615, 679) |
| 6 | p.5173 | `EXPTE_NIVEL` | D-69143/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 7 | p.7462 | `SANCION_HUERFANA` | C.R./R. 31-2025/26 está en el Apéndice y nada remite a ella |
| 8 | p.7570 | `SANCION_HUERFANA` | C.R./D. S/T 93-2025/26 está en el Apéndice y nada remite a ella |
| 9 | p.8028 | `TEXTO_SANCION` | C.R./D. 1254-2025/26 difiere del texto aprobado en el punto 106 (similitud 86%): aprobado «…primero de interes provincial el acto inaugural…» / sancionado «…primero su beneplacito por el acto inaugural…» |
| 10 | p.8120 | `TEXTO_SANCION` | C.R./D. 1269-2025/26 difiere del texto aprobado en el punto 121 (similitud 89%): aprobado «…la empresa pindo sociedad anonima de la localidad…» / sancionado «…la empresa pindo sa de la ciudad…» |
| 11 | p.8218 | `TEXTO_SANCION` | C.R./D. 1285-2025/26 difiere del texto aprobado en el punto 137 (similitud 89%): aprobado «…por los misioneros dr juan ignacio veller…» / sancionado «…por los misioneros doctor juan ignacio veller…» |
| 12 | p.8242 | `TEXTO_SANCION` | C.R./D. 1289-2025/26 difiere del texto aprobado en el punto 141 (similitud 67%): aprobado «…primero interes provincial el…» / sancionado «…primero de interes provincial el…» |

**⚪ Avisos de formato**: `ESTILO` ×1 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 383**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 13 | 🔴 | p.4413 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 1283-2025/26 está en '135 -DECLARACIÓN LANZAMIENTO DEL MES ROSA PARA LA PREVENCIÓN Y CO' (D-68977/25), pero el informe asigna C.R./D. 1283-2025/26 a D-68967/25; según el informe, D-68977/25 corresponde a C.R./D. 1281-2025/26 — debería decir '*Ver Declaración C.R./D. 1281-2025/26, en Apéndice' |
| 14 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 31-2025/26 (MOCIÓN): no hay remisión '*Ver Resolución C.R./R. 31-2025/26, en Apéndice' en el diario |
| 15 | 🟡 | p.217 | `INF_SIN_REMISION` | D-69300/25 se trata en el cuerpo (p.217) y no tiene remisión a C.R./D. S/T 93-2025/26: falta '*Ver Declaración C.R./D. S/T. 93-2025/26, en Apéndice' |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

<a id="d42"></a>

### 07-01-2026 · Sesion 07-01-26(1).docx

I Sesión Comisión · Comisión Legislativa Permanente · 🔴 0 · 🟡 3 · ⚪ 1 · [↑ resumen](#resumen)

**🟡 Para revisar (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | todo el diario | `ZONA_SANCIONES` | El diario no incluye el apéndice 'SANCIONES' |
| 2 | p.25 | `QUORUM` | Quórum de apertura 7, la portada lista 8 (¿llegaron 1 después?) |
| 3 | p.41 | `VER_ILEGIBLE` | Remisión sin número reconocible: 'Ver Resolución C.L.P./R. 1-2025/26, en Apéndice.' |

**⚪ Avisos de formato**: `ASISTENCIA_NOMBRE` ×1

<a id="d43"></a>

### 07-05-2026 · 07 MAY 2026 ORDINARIA.docx

I Sesión Ordinaria · 🔴 0 · 🟡 4 · ⚪ 1 · [↑ resumen](#resumen)

**🟡 Para revisar (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.175 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Resolución C.R./03 -2026/27, en Apéndice.' |
| 2 | p.20952 | `EXPTE_NIVEL` | D-69343/25 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 3 | p.22581 | `SANCION_HUERFANA` | C.R./R. 1-2026/27 está en el Apéndice y nada remite a ella |
| 4 | p.22591 | `SANCION_HUERFANA` | C.R./R. 3-2026/27 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 387**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 5 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 1-2026/27 (MOCIÓN): no hay remisión '*Ver Resolución C.R./R. 1-2026/27, en Apéndice' en el diario |
| 6 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 3-2026/27 (MOCIÓN): no hay remisión '*Ver Resolución C.R./R. 3-2026/27, en Apéndice' en el diario |
| 7 | 🟡 | p.27 | `INF_SESION` | Informe: II Sesión Especial; portada del diario: I Sesión Ordinaria |

<a id="d44"></a>

### 14-05-2026 · IV ORDINARIA 14 MAY 2026.docx

II Sesión Ordinaria · 🔴 1 · 🟡 1 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1185 | `VER_PERIODO` | 40 remisiones dicen período 2025/26 y el Apéndice es 2026/27 (párrafos 1185, 1209, 1255, 1280, 1323, 1365…) |

**🟡 Para revisar (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.4223 | `SANCION_HUERFANA` | C.R./C. 1-2026/27 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 388**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 3 | 🟡 | p.312 | `INF_SIN_REMISION` | D-69934/26 se trata en el cuerpo (p.312) y no tiene remisión a C.R./C. 1-2026/27: falta '*Ver Comunicación C.R./C. 1-2026/27, en Apéndice' |

<a id="d45"></a>

### 21-05-2026 · Diario  21-05-26 TERMINADO.docx

III Sesión Ordinaria · 🔴 4 · 🟡 4 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.28 | `FECHA` | Fechas que no coinciden: portada=2026-06-21, apertura=2026-05-21, sanciones=2026-05-21 |
| 2 | p.1083 | `VER_PERIODO` | 132 remisiones dicen período 2025/26 y el Apéndice es 2026/27 (párrafos 1083, 1110, 1142, 1168, 1215, 1538…) |
| 3 | p.2673 | `PUNTO_SALTO` | Del punto 77 se pasa al 79 |
| 4 | p.4472 | `PUNTO_SALTO` | Del punto 138 se pasa al 140 |

**🟡 Para revisar (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 5 | p.249 | `VER_DUPLICADO` | C.R./D. S/T 9-2026/27 citada 2 veces (párrafos 225, 249) |
| 6 | p.250 | `SUBPUNTO_CONTINUA` | 'XVIII' quedó bajo el punto 8 (MOCIÓN DE SOBRE TABLAS DEL EXPEDIENTE D-) continuando la numeración del anterior |
| 7 | p.6149 | `EXPTE_NIVEL` | D-70120/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 8 | p.7262 | `SANCION_HUERFANA` | C.R./D. S/T 10-2026/27 está en el Apéndice y nada remite a ella |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 389**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 9 | 🔴 | p.249 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. S/T 9-2026/27 está en '8 -MOCIÓN DE SOBRE TABLAS DEL EXPEDIENTE D-70141/26' (D-70141/26), pero el informe asigna C.R./D. S/T 9-2026/27 a D-70198/26; según el informe, D-70141/26 corresponde a C.R./D. S/T 10-2026/27 — debería decir '*Ver Declaración C.R./D. S/T. 10-2026/27, en Apéndice' |
| 10 | 🟡 | p.239 | `INF_SIN_REMISION` | D-70141/26 se trata en el cuerpo (p.239) y no tiene remisión a C.R./D. S/T 10-2026/27: falta '*Ver Declaración C.R./D. S/T. 10-2026/27, en Apéndice' |
| 11 | 🟡 | p.3871 | `INF_EXPTE_ANIO` | C.R./D. 162-2026/27: el diario dice D-69574/25 y el informe D-69574/26 (mismo número, otro año: errata en uno de los dos) |

<a id="d46"></a>

### 28-05-2026 · DIARIO 28-05-2026 FALTA INCORP.docx

IV Sesión Ordinaria · 🔴 5 · 🟡 1 · ⚪ 1 · [↑ resumen](#resumen)

> Otra versión de esta sesión: [Diario 28-05-2026 TERMINADO.docx](#d47).

**🔴 Errores (5)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1153 | `VER_PERIODO` | 27 remisiones dicen período 2025/26 y el Apéndice es 2026/27 (párrafos 1153, 1185, 1262, 1289, 1321, 1346…) |
| 2 | p.1485 | `VER_SIN_SANCION` | Remite a C.R./D. 236-2025/26, que no está en el Apéndice |
| 3 | p.1513 | `VER_SIN_SANCION` | Remite a C.R./D. 237-2025/26, que no está en el Apéndice |
| 4 | p.1544 | `VER_SIN_SANCION` | Remite a C.R./D. 238-2025/26, que no está en el Apéndice |
| 5 | p.1575 | `VER_SIN_SANCION` | Remite a C.R./D. 239-2025/26, que no está en el Apéndice |

**🟡 Para revisar (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 6 | todo el diario | `SANCION_SALTO` | C.R./D. salta de 235 a 240-2026/27 |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

<a id="d47"></a>

### 28-05-2026 · Diario 28-05-2026 TERMINADO.docx

IV Sesión Ordinaria · 🔴 1 · 🟡 1 · ⚪ 1 · [↑ resumen](#resumen)

> Otra versión de esta sesión: [DIARIO 28-05-2026 FALTA INCORP.docx](#d46).

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1152 | `VER_PERIODO` | 31 remisiones dicen período 2025/26 y el Apéndice es 2026/27 (párrafos 1152, 1184, 1261, 1288, 1320, 1345…) |

**🟡 Para revisar (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.3027 | `EXPTE_NIVEL` | D-70216/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 391**

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

Sin observaciones sobre el diario.

<a id="d48"></a>

### 04-06-2026 · Diario 04-06-2026 TERMINADO.docx

V Sesión Ordinaria · 🔴 0 · 🟡 4 · ⚪ 5 · [↑ resumen](#resumen)

**🟡 Para revisar (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.977 | `PRESIDENTE` | 'Sr. Presidente (Herrera Ahuad)' ×1: no figura entre las autoridades de la portada |
| 2 | p.4182 | `TEXTO_SANCION` | C.R./D. 270-2026/27 difiere del texto aprobado en el punto 40 (similitud 89%): aprobado «…nacional de misiones departamento de educacion…» / sancionado «…nacional de misiones universidad nacional del alto uruguay consejo provincial de discapacidad departamento de educacion…» |
| 3 | p.4188 | `TEXTO_SANCION` | C.R./D. 271-2026/27 difiere del texto aprobado en el punto 41 (similitud 74%): aprobado «…y tecnologia forense realizado en el colegio de abogados de la provincia de misiones el 15…» / sancionado «…y tecnologia forense segundo remitir copia…» |
| 4 | p.4242 | `TEXTO_SANCION` | C.R./D. 280-2026/27 difiere del texto aprobado en el punto 50 (similitud 84%): aprobado «…finales de newcom en las categorias juvenil femenino 50 y master 60 realizadas en el…» / sancionado «…finales de newcom realizadas en el…» |

**⚪ Avisos de formato**: `ESTILO` ×4 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 392**

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

Sin observaciones sobre el diario.

<a id="d49"></a>

### 11-06-2026 · Diario 110626 TERMINADO EDUARDO.docx

VI Sesión Ordinaria · 🔴 2 · 🟡 3 · ⚪ 0 · [↑ resumen](#resumen)

**🔴 Errores (2)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1822 | `PUNTO_SALTO` | Del punto 53 se pasa al 55 |
| 2 | p.1850 | `PUNTO_REPETIDO` | El punto 55 está dos veces |

**🟡 Para revisar (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 3 | p.3988 | `TEXTO_SANCION` | C.R./D. 292-2026/27 difiere del texto aprobado en el punto 29 (similitud 89%): aprobado «…primero de interes provincial la gala de…» / sancionado «…primero su beneplacito por la gala de…» |
| 4 | p.4000 | `TEXTO_SANCION` | C.R./D. 294-2026/27 difiere del texto aprobado en el punto 31 (similitud 90%): aprobado «…realizo en la localidad de san ignacio…» / sancionado «…realizo en la ciudad de san ignacio…» |
| 5 | p.4072 | `TEXTO_SANCION` | C.R./D. 306-2026/27 difiere del texto aprobado en el punto 43 (similitud 90%): aprobado «…primero de interes provincial el iv congreso…» / sancionado «…primero su beneplacito por el iv congreso…» |

<a id="d50"></a>

### 18-06-2026 · DIARIO VT 18-06-2026.docx

VII Sesión Ordinaria · 🔴 3 · 🟡 3 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.27 | `QUORUM` | El presidente declara 40 presentes; la portada lista sólo 38 |
| 2 | p.3980 | `TEXTO_SANCION` | C.R./D. 344-2026/27 difiere del texto aprobado en el punto 44 (similitud 39%): aprobado «…primero su beneplacito por el torneo…» / sancionado «…primero su energico repudio por los femicidios…» |
| 3 | p.3986 | `TEXTO_SANCION` | C.R./D. 345-2026/27 difiere del texto aprobado en el punto 45 (similitud 47%): aprobado «…beneplacito por el lanzamiento de los juegos…» / sancionado «…beneplacito por el mes de la prevencion…» |

**🟡 Para revisar (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 4 | p.301 | `CIERRE_MULTIPLE` | 2 acotaciones 'Era la hora' en el debate (¿cuarto intermedio?) |
| 5 | p.3936 | `TEXTO_SANCION` | C.R./D. 337-2026/27 difiere del texto aprobado en el punto 37 (similitud 89%): aprobado «…la ciudad de la ciudad de posadas los dias…» / sancionado «…la ciudad de posadas del 4…» |
| 6 | p.3942 | `TEXTO_SANCION` | C.R./D. 338-2026/27 difiere del texto aprobado en el punto 38 (similitud 84%): aprobado «…en el centro acuatico kristel kobrich del…» / sancionado «…en el centro de entrenamiento y competencias de deportes acuaticos kristel kobrich schimpl…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 394**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 7 | 🔴 | p.1356 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 344-2026/27 está en '44 -DECLARACIÓN TORNEO NACIONAL DE LA ASOCIACIÓN INTEGRAL DE TAE' (D-70285/26), pero el informe asigna C.R./D. 344-2026/27 a D-70302/26; según el informe, D-70285/26 corresponde a C.R./D. 334-2026/27 — debería decir '*Ver Declaración C.R./D. 334-2026/27, en Apéndice' |
| 8 | 🔴 | p.1387 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 345-2026/27 está en '45 -DECLARACIÓN LANZAMIENTO DE LOS JUEGOS DEPORTIVOS MISIONEROS' (D-70289/26), pero el informe asigna C.R./D. 345-2026/27 a D-70276/26; según el informe, D-70289/26 corresponde a C.R./D. 335-2026/27 — debería decir '*Ver Declaración C.R./D. 335-2026/27, en Apéndice' |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

<a id="d51"></a>

### 25-06-2026 · DIARIO 25-06-2026 PARA SUBIR SISTEMA.docx

VIII Sesión Ordinaria · 🔴 0 · 🟡 0 · ⚪ 2 · [↑ resumen](#resumen)

**⚪ Avisos de formato**: `VER_FORMATO` ×1 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 395**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.3040 | `INF_SIN_SANCION` | El informe registra C.R./C. 7-2026/27 (D-70349/26) y el Apéndice no la tiene |
| 2 | 🟡 | p.243 | `INF_EXPTE_AUSENTE` | El diario remite a C.R./R. 19-2026/27 pero nunca nombra PE-11310/26, PE-11311/26, que es el expediente según el informe |
| 3 | 🟡 | p.417 | `INF_SIN_REMISION` | D-70349/26 se trata en el cuerpo (p.417) y no tiene remisión a C.R./C. 7-2026/27: falta '*Ver Comunicación C.R./C. 7-2026/27, en Apéndice' |

<a id="d52"></a>

### 02-07-2026 · DIARIO 02-07-2026.docx

IX Sesión Ordinaria · 🔴 0 · 🟡 3 · ⚪ 11 · [↑ resumen](#resumen)

**🟡 Para revisar (3)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.27 | `QUORUM` | Quórum de apertura 37, la portada lista 38 (¿llegaron 1 después?) |
| 2 | p.192 | `SUBPUNTO_CONTINUA` | 'XIX' quedó bajo el punto 5 (MOCIÓN DE INCORPORACIÓN DE DICTÁMENES) continuando la numeración del anterior |
| 3 | p.4019 | `TEXTO_SANCION` | C.R./D. 422-2026/27 difiere del texto aprobado en el punto 69 (similitud 82%): aprobado «…beneplacito por el ceremonia de juramento de…» / sancionado «…beneplacito por el acto de jura a…» |

**⚪ Avisos de formato**: `VER_FORMATO` ×10 · `EXPTE_NIVEL` ×1

<a id="d53"></a>

### 13-08-2026 · DIARIO 13 08 26 VT.docx

X Sesión Ordinaria · 🔴 1 · 🟡 6 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1099 | `VER_SIN_SANCION` | Remite a C.R./R. 23-2026/27, que no está en el Apéndice |

**🟡 Para revisar (6)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.6416 | `TEXTO_SANCION` | C.R./D. 436-2026/27 difiere del texto aprobado en el punto 30 (similitud 89%): aprobado «…primero de interes provincial la xv edicion…» / sancionado «…primero su beneplacito por la xv edicion…» |
| 3 | p.6441 | `TEXTO_SANCION` | C.R./D. 440-2026/27 difiere del texto aprobado en el punto 34 (similitud 88%): aprobado «…primero de interes provincial la 11 a…» / sancionado «…primero su beneplacito por la 11 a…» |
| 4 | p.6466 | `TEXTO_SANCION` | C.R./D. 444-2026/27 difiere del texto aprobado en el punto 38 (similitud 88%): aprobado «…primero de interes provincial la 4 a…» / sancionado «…primero su beneplacito por la 4 a…» |
| 5 | p.6491 | `TEXTO_SANCION` | C.R./D. 448-2026/27 difiere del texto aprobado en el punto 42 (similitud 86%): aprobado «…primero de interes provincial la 4 a…» / sancionado «…primero su beneplacito por la 4 a…» |
| 6 | p.6497 | `TEXTO_SANCION` | C.R./D. 449-2026/27 difiere del texto aprobado en el punto 43 (similitud 89%): aprobado «…primero de interes provincial el encuentro internacional…» / sancionado «…primero su beneplacito por el encuentro internacional…» |
| 7 | p.6557 | `TEXTO_SANCION` | C.R./D. 459-2026/27 difiere del texto aprobado en el punto 53 (similitud 79%): aprobado «…primero de interes provincial los actos conmemorativos…» / sancionado «…primero su beneplacito por los actos conmemorativos…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 397**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 8 | 🔴 | p.6315 | `INF_SIN_SANCION` | El informe registra C.R./R. 23-2026/27 (PUNTOS II AL VI DEL PLAN DE LABOR) y el Apéndice no la tiene |

<a id="d54"></a>

### 20-08-2026 · DIARIO 20 08 26 VT.docx

XI Sesión Ordinaria · 🔴 0 · 🟡 4 · ⚪ 2 · [↑ resumen](#resumen)

**🟡 Para revisar (4)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.358 | `SUBPUNTO_CONTINUA` | 'II' quedó bajo el punto 5 (INFORME DE PRESIDENCIA) continuando la numeración del anterior |
| 2 | p.1055 | `HORA_CIERRE` | La sesión cierra a las 08:54 y abrió a las 18:00 (¿'20 y 54'? la convención es de 24 h) |
| 3 | p.1975 | `EXPTE_NIVEL` | D-70649/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 4 | p.2030 | `EXPTE_NIVEL` | D-70646/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |

**⚪ Avisos de formato**: `ESTILO` ×1 · `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 398**

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

Sin observaciones sobre el diario.

<a id="d55"></a>

### 27-08-2026 · DIARIO 27 08 26 VT BAE LISTO.docx

XII Sesión Ordinaria · 🔴 1 · 🟡 9 · ⚪ 1 · [↑ resumen](#resumen)

**🔴 Errores (1)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.1024 | `ORADOR_FORMATO` | 'Sr. Presidente Macias': el apellido va entre paréntesis — 'Presidente (Macias)' |

**🟡 Para revisar (9)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 2 | p.558 | `SUBPUNTO_CONTINUA` | 'II' quedó bajo el punto 6 (CUESTIÓN DE PRIVILEGIO) continuando la numeración del anterior |
| 3 | p.706 | `CIERRE_MULTIPLE` | 2 acotaciones 'Era la hora' en el debate (¿cuarto intermedio?) |
| 4 | p.709 | `SUBPUNTO_CONTINUA` | 'XV' quedó bajo el punto 7 (MOCIÓN) continuando la numeración del anterior |
| 5 | p.1489 | `VER_ILEGIBLE` | Remisión sin número reconocible: '*Ver Resolución C.R./R. 26-2026, en Apéndice.' |
| 6 | p.5706 | `SANCION_HUERFANA` | C.R./R. 26-2026/27 está en el Apéndice y nada remite a ella |
| 7 | p.5873 | `TEXTO_SANCION` | C.R./D. 501-2026/27 difiere del texto aprobado en el punto 49 (similitud 88%): aprobado «…primero de interes provincial el workshop activa…» / sancionado «…primero su beneplacito por el workshop activa…» |
| 8 | p.6025 | `TEXTO_SANCION` | C.R./D. 526-2026/27 difiere del texto aprobado en el punto 74 (similitud 89%): aprobado «…provincial el 4 festival internacional de…» / sancionado «…provincial el 4 o festival internacional de…» |
| 9 | p.6043 | `TEXTO_SANCION` | C.R./D. 529-2026/27 difiere del texto aprobado en el punto 77 (similitud 89%): aprobado «…el salon auditorium instituto montoya de…» / sancionado «…el salon auditorium del instituto superior antonio…» |
| 10 | p.6097 | `TEXTO_SANCION` | C.R./D. 538-2026/27 difiere del texto aprobado en el punto 86 (similitud 79%): aprobado «…primero de interes provincial las jornadas solidarias…» / sancionado «…primero su beneplacito por las jornadas solidarias…» |

**⚪ Avisos de formato**: `EXPTE_NIVEL` ×1

**Cruce con el Informe de Sesión N.° 399**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 11 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 26-2026/27 (PUNTOS VI AL IX DEL PLAN DE LABOR): no hay remisión '*Ver Resolución C.R./R. 26-2026/27, en Apéndice' en el diario |

Errores del propio informe (no del diario; detalle en [errores_informes.md](errores_informes.md)): `INF_AUTOR` ×1

<a id="d56"></a>

### 03-09-2026 · XIII ORDINARIA 03 09 2026.docx

XIII Sesión Ordinaria · 🔴 0 · 🟡 11 · ⚪ 1 · [↑ resumen](#resumen)

**🟡 Para revisar (11)**

| # | Párrafo | Control | Detalle |
|---:|---|---|---|
| 1 | p.544 | `SUBPUNTO_CONTINUA` | 'XX' quedó bajo el punto 7 (MOCIÓN DE PREFERENCIA DEL EXPEDIENTE D-7) continuando la numeración del anterior |
| 2 | p.2344 | `EXPTE_NIVEL` | D-70949/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 3 | p.2494 | `EXPTE_NIVEL` | D-70882/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 4 | p.2583 | `EXPTE_NIVEL` | D-70891/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 5 | p.2598 | `EXPTE_NIVEL` | D-70896/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 6 | p.2614 | `EXPTE_NIVEL` | D-70947/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 7 | p.2645 | `EXPTE_NIVEL` | D-70899/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 8 | p.2699 | `EXPTE_NIVEL` | D-70950/26 está en 'Normal' (texto normal), no en Título 3: no sale en el nivel 3 del índice ni en los marcadores del PDF |
| 9 | p.4552 | `SANCION_HUERFANA` | C.R./R. 27-2026/27 está en el Apéndice y nada remite a ella |
| 10 | p.4599 | `TEXTO_SANCION` | C.R./D. 545-2026/27 difiere del texto aprobado en el punto 23 (similitud 86%): aprobado «…rio uruguay en el municipio de san…» / sancionado «…rio uruguay en la zona de las correderas del cumandai del municipio san javier…» |
| 11 | p.4605 | `TEXTO_SANCION` | C.R./D. 546-2026/27 difiere del texto aprobado en el punto 24 (similitud 63%): aprobado «…su beneplacito por las decisiones del poder ejecutivo provincial de acompanar la economia de las familias…» / sancionado «…su beneplacito por la continuidad de…» |

**⚪ Avisos de formato**: `ESTILO` ×1

**Cruce con el Informe de Sesión N.° 400**

| # | Gravedad | Párrafo | Control | Detalle |
|---:|---|---|---|---|
| 12 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 27-2026/27 (PUNTOS II AL V DEL PLAN DE LABOR): no hay remisión '*Ver Resolución C.R./R. 27-2026/27, en Apéndice' en el diario |

