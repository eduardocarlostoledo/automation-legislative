# Informes de Sesión: cruce con los diarios

Generado el 10-12-2026 con `herramientas/reporte_informes.py` a partir de la corrida de `calibrar_informes.py`: `hallazgos_informes_sesion.csv` y su resumen por informe (`hallazgos_informes_sesion.resumen.csv`).

**Cómo leerlo**

- El **Informe de Sesión** de la Dirección de Asuntos Parlamentarios es la lista oficial de lo sancionado. Cada fila se cruza con el diario de la misma fecha: la sanción tiene que estar en el Apéndice, con su "*Ver" en el punto que trata su expediente y con el mismo tema.
- **Observaciones sobre el diario** (🔴 ERROR / 🟡 REVISAR): se corrigen en el diario. También están, junto con el resto de los controles de cada diario, en [errores_diarios.md](errores_diarios.md).
- **Errores del propio informe**: autores mal escritos (`INF_AUTOR`), SOBRE TABLAS contradictorio (`INF_TIPO`) y sanciones que no se pueden leer (`INF_ILEGIBLE`: la celda vino vacía; verificar en el PDF). No son del diario: se informan a la Dirección de Asuntos Parlamentarios.
- "p.N" es un párrafo del diario (sólo cuentan los párrafos con texto); "Informe p.N" es una página del PDF del informe.

<a id="resumen"></a>

## Resumen

| Informes leídos | Cruzados con su diario | Sanciones informadas | Coinciden sin observaciones |
|---:|---:|---:|---:|
| 38 | 31 | 2.672 | 2.591 (97,0 %) |

Observaciones sobre los diarios: **🔴 31** y **🟡 51**. Errores de los propios informes: **38** ([lista](#para-asuntos-parlamentarios)).

### Por informe

| N.° | Fecha | Sesión | Diario | Sanciones | ✅ Coinciden | 🟡 Revisar | 🔴 Error | Errores del informe |
|---:|---|---|---|---:|---:|---:|---:|---:|
| [365](#i365) | 10-10-2024 | XVII Sesión Ordinaria | XVII ORDINARIA 10 DE OCTUBRE DE 2024.docx | 91 | 88 | 3 |  | 5 |
| [366](#i366) | 17-10-2024 | XVIII Sesión Ordinaria | XVIII ORDINARIA 17 DE OCTUBRE DE 2024.docx | 64 | 62 | 1 | 1 |  |
| [367](#i367) | 24-10-2024 | XIX Sesión Ordinaria | XIX ORDINARIA 24 DE OCTUBRE DE 2024 latest.docx | 81 | 81 |  |  | 2 |
| [368](#i368) | 31-10-2024 | XX Sesión Ordinaria | ULTIMA ORDINARIA 31-10-2024.docx | 155 | 153 | 2 |  | 1 |
| 369 | 10-12-2024 | III Sesión Especial | _no hay un diario de esa fecha en el corpus_ | 12 | | | | |
| 370 | sin fecha |  | _no se leyó la fecha del encabezado del informe_ | 1 | | | | |
| [371](#i371) | 08-05-2025 | II Sesión Especial | I ORDINARIA 08-05-2025 FINAL.docx | 48 | 43 | 2 | 3 | 2 |
| [372](#i372) | 15-05-2025 | II Sesión Ordinaria | II ORDINARIA 15 MAYO 2025.docx | 178 | 167 | 9 | 2 | 2 |
| [373](#i373) | 26-06-2025 | III Sesión Ordinaria | Diario D 250626 final.docx | 229 | 218 | 5 | 6 | 2 |
| [374](#i374) | 03-07-2025 | IV Sesión Ordinaria | VI ORDINARIA VI REUNION 03 07 2025.docx | 109 | 104 | 4 | 1 | 2 |
| [375](#i375) | 10-07-2025 | V Sesión Ordinaria | V ORDINARIA VII REUNION 10 JUL 2025.docx | 161 | 157 | 4 |  | 6 |
| [376](#i376) | 21-08-2025 | VI Sesión Ordinaria | Diario VT- 21-08-2025 COMPLETO.docx | 35 | 30 | 5 |  | 1 |
| [377](#i377) | 28-08-2025 | VII Sesión Ordinaria | VII ORDINARIA 28 08 25.docx | 89 | 89 |  |  | 2 |
| [378](#i378) | 04-09-2025 | VIII Sesión Ordinaria | VIII ORDINARIA 04 09 25.docx | 158 | 148 |  | 10 | 1 |
| [379](#i379) | 11-09-2025 | IX Sesión Ordinaria | Diario D 250911 COMPLETO TERMINADO.docx | 90 | 88 | 1 | 1 | 1 |
| [380](#i380) | 18-09-2025 | X Sesión Ordinaria | D 250918 COMPLETO TERMINADO.docx | 78 | 76 | 2 |  | 1 |
| [381](#i381) | 25-09-2025 | XI Sesión Ordinaria | D 250925 COMPLETO TERMINADO.docx | 85 | 85 |  |  |  |
| [382](#i382) | 02-10-2025 | XII Sesión Ordinaria | Diario 251002 COMPLETO TERMINADO.docx | 84 | 83 | 1 |  | 3 |
| [383](#i383) | 09-10-2025 | XIII Sesión Ordinaria | DIARIO 251009 COMPLETO TERMINADO.docx | 148 | 145 | 2 | 1 | 1 |
| [384](#i384) | 26-09-2024 | XV Sesión Ordinaria | XV ORDINARIA 26 DE SEPTIEMBRE DE 2024.docx | 71 | 69 | 1 | 1 | 1 |
| 385 | 10-12-2025 | III Sesión Especial | _no hay un diario de esa fecha en el corpus_ | 13 | | | | |
| 386 | sin fecha |  | _no se leyó la fecha del encabezado del informe_ | 1 | | | | |
| [387](#i387) | 07-05-2026 | II Sesión Especial | 07 MAY 2026 ORDINARIA.docx | 15 | 13 | 2 |  |  |
| [388](#i388) | 14-05-2026 | II Sesión Ordinaria | IV ORDINARIA 14 MAY 2026.docx | 78 | 77 | 1 |  |  |
| [389](#i389) | 21-05-2026 | III Sesión Ordinaria | Diario 21-05-26 TERMINADO.docx | 151 | 148 | 2 | 1 |  |
| 390 | 14-05-2026 | II Sesión Ordinaria | _fecha repetida: ya se cruzó el informe 388_ | 78 | | | | |
| [391](#i391) | 28-05-2026 | IV Sesión Ordinaria | Diario 28-05-2026 TERMINADO.docx | 51 | 51 |  |  | 1 |
| [392](#i392) | 04-06-2026 | V Sesión Ordinaria | Diario 04-06-2026 TERMINADO.docx | 41 | 41 |  |  | 1 |
| [393](#i393) | 11-06-2026 | VI Sesión Ordinaria | Diario 110626 TERMINADO EDUARDO.docx | 49 | 49 |  |  |  |
| [394](#i394) | 18-06-2026 | VII Sesión Ordinaria | DIARIO VT 18-06-2026.docx | 41 | 39 |  | 2 | 1 |
| [395](#i395) | 25-06-2026 | VIII Sesión Ordinaria | DIARIO 25-06-2026 PARA SUBIR SISTEMA.docx | 37 | 35 | 1 | 1 |  |
| [396](#i396) | 02-07-2026 | IX Sesión Ordinaria | DIARIO 02-07-2026.docx | 65 | 65 |  |  |  |
| [397](#i397) | 13-08-2026 | X Sesión Ordinaria | DIARIO 13 08 26 VT.docx | 34 | 33 |  | 1 |  |
| [398](#i398) | 20-08-2026 | XI Sesión Ordinaria | DIARIO 20 08 26 VT.docx | 42 | 42 |  |  | 1 |
| [399](#i399) | 27-08-2026 | XII Sesión Ordinaria | DIARIO 27 08 26 VT BAE LISTO.docx | 69 | 68 | 1 |  | 1 |
| [400](#i400) | 03-09-2026 | XIII Sesión Ordinaria | XIII ORDINARIA 03 09 2026.docx | 45 | 44 | 1 |  |  |
| 401 | 10-09-2026 | XIV Sesión Ordinaria | _no hay un diario de esa fecha en el corpus_ | 61 | | | | |
| 402 | 17-09-2026 | XV Sesión Ordinaria | _no hay un diario de esa fecha en el corpus_ | 57 | | | | |

🟡 y 🔴 cuentan filas del informe (sanciones) con observaciones; una fila puede tener más de una.

### Informes sin cruzar

| N.° | Fecha | Sesión | Sanciones | Motivo |
|---:|---|---|---:|---|
| 369 | 10-12-2024 | III Sesión Especial | 12 | no hay un diario de esa fecha en el corpus |
| 370 | sin fecha |  | 1 | no se leyó la fecha del encabezado del informe |
| 385 | 10-12-2025 | III Sesión Especial | 13 | no hay un diario de esa fecha en el corpus |
| 386 | sin fecha |  | 1 | no se leyó la fecha del encabezado del informe |
| 390 | 14-05-2026 | II Sesión Ordinaria | 78 | fecha repetida: ya se cruzó el informe 388 |
| 401 | 10-09-2026 | XIV Sesión Ordinaria | 61 | no hay un diario de esa fecha en el corpus |
| 402 | 17-09-2026 | XV Sesión Ordinaria | 57 | no hay un diario de esa fecha en el corpus |

Para cruzar los que no tienen diario, sumar el diario de esa fecha al corpus y volver a correr `calibrar_informes.py`.

<a id="para-asuntos-parlamentarios"></a>

## Errores de los informes, para Asuntos Parlamentarios

| Informe | Fecha | Control | Detalle |
|---:|---|---|---|
| 365 | 10-10-2024 | `INF_ILEGIBLE` | Informe p.9: la sanción de D-65824/24, D-66066/24 no se puede leer ('') |
| 365 | 10-10-2024 | `INF_AUTOR` | Informe p.1: autor 'VIALEY}' — en el padrón es 'VIALEY' (error del informe) |
| 365 | 10-10-2024 | `INF_AUTOR` | Informe p.3: autor 'VALEY' — en el padrón es 'VIALEY' (error del informe) |
| 365 | 10-10-2024 | `INF_AUTOR` | Informe p.10: autor 'HERRERA HAUAD' — en el padrón es 'HERRERA AHUAD' (error del informe) |
| 365 | 10-10-2024 | `INF_AUTOR` | Informe p.10: autor 'HERRERA AHAUD' — en el padrón es 'HERRERA AHUAD' (error del informe) |
| 367 | 24-10-2024 | `INF_AUTOR` | Informe p.3: autor 'LEZACANO' — en el padrón es 'LEZCANO' (error del informe) |
| 367 | 24-10-2024 | `INF_AUTOR` | Informe p.5: autor 'ZSYCHOWSKI' — en el padrón es 'SZYCHOWSKI' (error del informe) |
| 368 | 31-10-2024 | `INF_AUTOR` | Informe p.9: autor 'FRANCO KORGE' — en el padrón es 'FRANCO JORGE' (error del informe) |
| 371 | 08-05-2025 | `INF_TIPO` | Informe p.3: D-67598/25, D-67586/25 no dice SOBRE TABLAS y la sanción es C.R./D. S/T 8-2025/26 (error del informe) |
| 371 | 08-05-2025 | `INF_AUTOR` | Informe p.6: autor 'BAETKEE' — en el padrón es 'BAETKE' (error del informe) |
| 372 | 15-05-2025 | `INF_AUTOR` | Informe p.7: autor 'SZYCHOWSKY' — en el padrón es 'SZYCHOWSKI' (error del informe) |
| 372 | 15-05-2025 | `INF_AUTOR` | Informe p.18: autor 'HERRERA AHUA' — en el padrón es 'HERRERA AHUAD' (error del informe) |
| 373 | 26-06-2025 | `INF_AUTOR` | Informe p.2: autor 'RODRÍGUEZ JUAN GONZÁLEZ' — en el padrón es 'RODRIGUEZ JUAN' (error del informe) |
| 373 | 26-06-2025 | `INF_AUTOR` | Informe p.6: autor 'HERRERA AHAUD' — en el padrón es 'HERRERA AHUAD' (error del informe) |
| 374 | 03-07-2025 | `INF_AUTOR` | Informe p.1: autor 'LEZCAN' — en el padrón es 'LEZCANO' (error del informe) |
| 374 | 03-07-2025 | `INF_AUTOR` | Informe p.8: autor 'SZYCHWSKI' — en el padrón es 'SZYCHOWSKI' (error del informe) |
| 375 | 10-07-2025 | `INF_ILEGIBLE` | Informe p.11: la sanción de D-67881/25 no se puede leer ('') |
| 375 | 10-07-2025 | `INF_AUTOR` | Informe p.6: autor 'BUTVILOFSKI' — en el padrón es 'BUTVILOFSKY' (error del informe) |
| 375 | 10-07-2025 | `INF_AUTOR` | Informe p.10: autor 'CÁCERS' — en el padrón es 'CACERES' (error del informe) |
| 375 | 10-07-2025 | `INF_AUTOR` | Informe p.12: autor 'ZALEZAK' — en el padrón es 'ZALESAK' (error del informe) |
| 375 | 10-07-2025 | `INF_AUTOR` | Informe p.13: autor 'PARTORI' — en el padrón es 'PASTORI' (error del informe) |
| 375 | 10-07-2025 | `INF_AUTOR` | Informe p.18: autor 'ARNHOL' — en el padrón es 'ARNHOLD' (error del informe) |
| 376 | 21-08-2025 | `INF_AUTOR` | Informe p.1: autor 'VELÁZQUEZ LARRABURU GONZÁLEZ CESINO' — en el padrón es 'VELAZQUEZ LARRABURU ROXANA' (error del informe) |
| 377 | 28-08-2025 | `INF_AUTOR` | Informe p.2: autor 'PÁEZ' — en el padrón es 'BAEZ' (error del informe) |
| 377 | 28-08-2025 | `INF_AUTOR` | Informe p.9: autor 'TARTATGLINO' — en el padrón es 'TARTAGLINO' (error del informe) |
| 378 | 04-09-2025 | `INF_AUTOR` | Informe p.15: autor 'ARNHOL' — en el padrón es 'ARNHOLD' (error del informe) |
| 379 | 11-09-2025 | `INF_ILEGIBLE` | Informe p.11: la sanción de D-68650/25 no se puede leer ('') |
| 380 | 18-09-2025 | `INF_AUTOR` | Informe p.9: autor 'TARTALINO' — en el padrón es 'TARTAGLINO' (error del informe) |
| 382 | 02-10-2025 | `INF_TIPO` | Informe p.1: D-69151/25 no dice SOBRE TABLAS y la sanción es C.R./D. S/T 86-2025/26 (error del informe) |
| 382 | 02-10-2025 | `INF_AUTOR` | Informe p.1: autor 'CÁCEERS' — en el padrón es 'CACERES' (error del informe) |
| 382 | 02-10-2025 | `INF_AUTOR` | Informe p.2: autor 'NILSSON' — en el padrón es 'OLSSON' (error del informe) |
| 383 | 09-10-2025 | `INF_AUTOR` | Informe p.11: autor 'PEREYRA PIGEL' — en el padrón es 'PEREYRA PIGERL' (error del informe) |
| 384 | 26-09-2024 | `INF_AUTOR` | Informe p.7: autor 'BUVILOFSKY' — en el padrón es 'BUTVILOFSKY' (error del informe) |
| 391 | 28-05-2026 | `INF_AUTOR` | Informe p.3: autor 'ZALEZAK' — en el padrón es 'ZALESAK' (error del informe) |
| 392 | 04-06-2026 | `INF_AUTOR` | Informe p.5: autor 'PERYRA PIGERL' — en el padrón es 'PEREYRA PIGERL' (error del informe) |
| 394 | 18-06-2026 | `INF_AUTOR` | Informe p.6: autor 'SOBOCZINKI' — en el padrón es 'SOBOCZINSKI' (error del informe) |
| 398 | 20-08-2026 | `INF_AUTOR` | Informe p.4: autor 'MÉMDEZ ASÓN' — en el padrón es 'MENDEZ ASON' (error del informe) |
| 399 | 27-08-2026 | `INF_AUTOR` | Informe p.2: autor 'ZSYCHOWSKI' — en el padrón es 'SZYCHOWSKI' (error del informe) |

Por tipo: `INF_AUTOR` ×33 (Un autor del informe no coincide con el padrón (errata del informe).) · `INF_ILEGIBLE` ×3 (No se pudo leer la sanción de una fila del informe.) · `INF_TIPO` ×2 (El informe marca SOBRE TABLAS y la sanción no es S/T (o al revés): error del informe.)

## Detalle por informe

<a id="i365"></a>

### Informe N.° 365 · 10-10-2024 · XVII Sesión Ordinaria

Diario `XVII ORDINARIA 10 DE OCTUBRE DE 2024.docx` · 91 sanciones · ✅ 88 coinciden (96,7 %) · 🟡 3 · 🔴 0 · [↑ resumen](#resumen)

**Observaciones sobre el diario (2)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🟡 | p.142 | `INF_SIN_REMISION` | D-66320/24 se trata en el cuerpo (p.142) y no tiene remisión a C.R./D. S/T 112-2024/25: falta '*Ver Declaración C.R./D. S/T. 112-2024/25, en Apéndice' |
| 2 | 🟡 | p.142 | `INF_SIN_REMISION` | D-66319/24 se trata en el cuerpo (p.142) y no tiene remisión a C.R./D. S/T 113-2024/25: falta '*Ver Declaración C.R./D. S/T. 113-2024/25, en Apéndice' |

**Errores del propio informe**: `INF_AUTOR` ×4 · `INF_ILEGIBLE` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i366"></a>

### Informe N.° 366 · 17-10-2024 · XVIII Sesión Ordinaria

Diario `XVIII ORDINARIA 17 DE OCTUBRE DE 2024.docx` · 64 sanciones · ✅ 62 coinciden (96,9 %) · 🟡 1 · 🔴 1 · [↑ resumen](#resumen)

**Observaciones sobre el diario (2)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.1591 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 1050-2024/25 está en '58 -DECLARACIÓN- DESTACADA TRAYECTORIA PROFESORA DANZAS MARINA I' (D-66122/24), pero el informe asigna C.R./D. 1050-2024/25 a D-66233/24; según el informe, D-66122/24 corresponde a C.R./D. 1052-2024/25 — debería decir '*Ver Declaración C.R./D. 1052-2024/25, en Apéndice' |
| 2 | 🟡 | p.340 | `INF_SIN_REMISION` | D-66122/24 se trata en el cuerpo (p.340) y no tiene remisión a C.R./D. 1052-2024/25: falta '*Ver Declaración C.R./D. 1052-2024/25, en Apéndice' |

<a id="i367"></a>

### Informe N.° 367 · 24-10-2024 · XIX Sesión Ordinaria

Diario `XIX ORDINARIA 24 DE OCTUBRE DE 2024 latest.docx` · 81 sanciones · ✅ 81 coinciden (100,0 %) · 🟡 0 · 🔴 0 · [↑ resumen](#resumen)

**Errores del propio informe**: `INF_AUTOR` ×2 ([detalle](#para-asuntos-parlamentarios))

<a id="i368"></a>

### Informe N.° 368 · 31-10-2024 · XX Sesión Ordinaria

Diario `ULTIMA ORDINARIA 31-10-2024.docx` · 155 sanciones · ✅ 153 coinciden (98,7 %) · 🟡 2 · 🔴 0 · [↑ resumen](#resumen)

**Observaciones sobre el diario (2)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 53-2024/25 (D-66589-24 ROVIRA y OTROS MOCIÓN): no hay remisión '*Ver Resolución C.R./R. 53-2024/25, en Apéndice' en el diario |
| 2 | 🟡 | p.3516 | `INF_EXPTE_ANIO` | C.R./D. 1210-2024/25: el diario dice D-63771/23 y el informe D-63771/24 (mismo número, otro año: errata en uno de los dos) |

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i371"></a>

### Informe N.° 371 · 08-05-2025 · II Sesión Especial

Diario `I ORDINARIA 08-05-2025 FINAL.docx` · 48 sanciones · ✅ 43 coinciden (89,6 %) · 🟡 2 · 🔴 3 · [↑ resumen](#resumen)

**Observaciones sobre el diario (6)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.14386 | `INF_SIN_SANCION` | El informe registra C.R./R. 1-2025/26 (MOCIÓN) y el Apéndice no la tiene |
| 2 | 🔴 | p.14386 | `INF_SIN_SANCION` | El informe registra C.R./R. 6-2025/26 (MOCIÓN) y el Apéndice no la tiene |
| 3 | 🔴 | p.14386 | `INF_SIN_SANCION` | El informe registra C.R./D. 15-2025/26 (D-66720/24) y el Apéndice no la tiene |
| 4 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 1-2025/26 (MOCIÓN): no hay remisión '*Ver Resolución C.R./R. 1-2025/26, en Apéndice' en el diario |
| 5 | 🟡 | p.27 | `INF_SESION` | Informe: II Sesión Especial; portada del diario: I Sesión Ordinaria |
| 6 | 🟡 | p.251 | `INF_EXPTE_DISTINTO` | La remisión a C.R./D. S/T 3-2025/26 está en '15 -MOCIÓN DE SOBRE TABLAS DE LOS EXPEDIENTES D-67581/25 Y D-673', que nombra D-67336/25, D-67581/25; el informe asigna C.R./D. S/T 3-2025/26 a D-67643/25 (¿errata en el número de expediente?) |

**Errores del propio informe**: `INF_TIPO` ×1 · `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i372"></a>

### Informe N.° 372 · 15-05-2025 · II Sesión Ordinaria

Diario `II ORDINARIA 15 MAYO 2025.docx` · 178 sanciones · ✅ 167 coinciden (93,8 %) · 🟡 9 · 🔴 2 · [↑ resumen](#resumen)

**Observaciones sobre el diario (12)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.3742 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 90-2025/26 está en '94 -DECLARACIÓN 57.°ANIVERSARIO DEL INSTITUTO POLITÉCNICO SAN AR' (D-67400/25), pero el informe asigna C.R./D. 90-2025/26 a D-67387/25; según el informe, D-67400/25 corresponde a C.R./D. 91-2025/26 — debería decir '*Ver Declaración C.R./D. 91-2025/26, en Apéndice' |
| 2 | 🔴 | p.9757 | `INF_NATURALEZA` | C.R./D. 143-2025/26: el informe dice 'beneplácito' y la sanción declara 'reconocimiento' — cambia lo sancionado |
| 3 | 🟡 | p.311 | `INF_EXPTE_ANIO` | C.R./D. S/T 12-2025/26: el diario dice D-66698/24 y el informe D-66698/25 (mismo número, otro año: errata en uno de los dos) |
| 4 | 🟡 | p.2794 | `INF_EXPTE_ANIO` | C.R./D. 60-2025/26: el diario dice D-66681/25 y el informe D-66681/24 (mismo número, otro año: errata en uno de los dos) |
| 5 | 🟡 | p.2848 | `INF_EXPTE_ANIO` | C.R./D. 62-2025/26: el diario dice D-66806/25 y el informe D-66806/24 (mismo número, otro año: errata en uno de los dos) |
| 6 | 🟡 | p.5327 | `INF_EXPTE_ANIO` | C.R./D. 144-2025/26: el diario dice D-66700/23 y el informe D-66700/24 (mismo número, otro año: errata en uno de los dos) |
| 7 | 🟡 | p.5354 | `INF_EXPTE_ANIO` | C.R./D. 145-2025/26: el diario dice D-66729/29 y el informe D-66729/24 (mismo número, otro año: errata en uno de los dos) |
| 8 | 🟡 | p.5444 | `INF_EXPTE_ANIO` | C.R./D. 148-2025/26: el diario dice D-66855/24 y el informe D-66855/25 (mismo número, otro año: errata en uno de los dos) |
| 9 | 🟡 | p.5472 | `INF_EXPTE_ANIO` | C.R./D. 149-2025/26: el diario dice D-66857/24 y el informe D-66857/25 (mismo número, otro año: errata en uno de los dos) |
| 10 | 🟡 | p.6410 | `INF_EXPTE_DISTINTO` | La remisión a C.R./D. 182-2025/26 está en '186 -DECLARACIÓN DÍA DEL TRABAJADOR DE PRENSA', que nombra D-64186/24; el informe asigna C.R./D. 182-2025/26 a D-67186/25 (¿errata en el número de expediente?) |
| 11 | 🟡 | p.6594 | `INF_EXPTE_ANIO` | C.R./D. 188-2025/26: el diario dice D-67473/25 y el informe D-67473/24 (mismo número, otro año: errata en uno de los dos) |
| 12 | 🟡 | p.9757 | `INF_TEMA` | C.R./D. 143-2025/26: el texto sancionado no se parece al tema del informe (coinciden 8% de las palabras): «Declarando su beneplácito por el reconocimiento a los ex Soldados Bajo Bandera Convocados y Movilizados, reali…» |

**Errores del propio informe**: `INF_AUTOR` ×2 ([detalle](#para-asuntos-parlamentarios))

<a id="i373"></a>

### Informe N.° 373 · 26-06-2025 · III Sesión Ordinaria

Diario `Diario D 250626 final.docx` · 229 sanciones · ✅ 218 coinciden (95,2 %) · 🟡 5 · 🔴 6 · [↑ resumen](#resumen)

**Observaciones sobre el diario (11)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.7649 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 396-2025/26 está en '235 -DECLARACIÓN VI JORNADA DE MEDICINA INTERNA Y V JORNADA DE IN' (D-67364/25), pero el informe asigna C.R./D. 396-2025/26 a D-67365/25; según el informe, D-67364/25 corresponde a C.R./D. 395-2025/26 — debería decir '*Ver Declaración C.R./D. 395-2025/26, en Apéndice' |
| 2 | 🔴 | p.13765 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 15-2025/26 (D-67974/25) y el Apéndice no la tiene |
| 3 | 🔴 | p.13765 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 16-2025/26 (D-67976/25, D-67794/25) y el Apéndice no la tiene |
| 4 | 🔴 | p.13765 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 17-2025/26 (D-67979/25) y el Apéndice no la tiene |
| 5 | 🔴 | p.13765 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 18-2025/26 (D-68017/25) y el Apéndice no la tiene |
| 6 | 🔴 | p.13765 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 19-2025/26 (D-67936/25) y el Apéndice no la tiene |
| 7 | 🟡 | p.1231 | `INF_EXPTE_AUSENTE` | El diario remite a C.R./R. 13-2025/26 pero nunca nombra D-67945/25, que es el expediente según el informe |
| 8 | 🟡 | p.2836 | `INF_EXPTE_ANIO` | C.R./D. 240-2025/26: el diario dice D-67648/25 y el informe D-67648/24 (mismo número, otro año: errata en uno de los dos) |
| 9 | 🟡 | p.2874 | `INF_EXPTE_ANIO` | C.R./D. 241-2025/26: el diario dice D-67664/25 y el informe D-67664/24 (mismo número, otro año: errata en uno de los dos) |
| 10 | 🟡 | p.2937 | `INF_EXPTE_ANIO` | C.R./D. 243-2025/26: el diario dice D-67630/25 y el informe D-67630/24 (mismo número, otro año: errata en uno de los dos) |
| 11 | 🟡 | p.4067 | `INF_EXPTE_ANIO` | C.R./D. 284-2025/26: el diario dice D-67616/25 y el informe D-67616/26 (mismo número, otro año: errata en uno de los dos) |

**Errores del propio informe**: `INF_AUTOR` ×2 ([detalle](#para-asuntos-parlamentarios))

<a id="i374"></a>

### Informe N.° 374 · 03-07-2025 · IV Sesión Ordinaria

Diario `VI ORDINARIA VI REUNION 03 07 2025.docx` · 109 sanciones · ✅ 104 coinciden (95,4 %) · 🟡 4 · 🔴 1 · [↑ resumen](#resumen)

**Observaciones sobre el diario (6)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.6343 | `INF_SIN_SANCION` | El informe registra Ley VI - N.° 352 (D-63131/23) y el Apéndice no la tiene |
| 2 | 🟡 | p.52 | `INF_EXPTE_AUSENTE` | El diario remite a C.R./R. 14-2025/26 pero nunca nombra PE-11199/25, PE-11200/25, que es el expediente según el informe |
| 3 | 🟡 | p.212 | `INF_EXPTE_ANIO` | C.R./D. S/T 21-2025/26: el diario dice D-68101/25 y el informe D-68101/23 (mismo número, otro año: errata en uno de los dos) |
| 4 | 🟡 | p.234 | `INF_EXPTE_ANIO` | C.R./D. S/T 22-2025/26: el diario dice D-67972/25 y el informe D-67972/23 (mismo número, otro año: errata en uno de los dos) |
| 5 | 🟡 | p.2203 | `INF_EXPTE_ANIO` | C.R./D. 448-2025/26: el diario dice D-66678/25 y el informe D-66678/24 (mismo número, otro año: errata en uno de los dos) |
| 6 | 🟡 | p.6353 | `INF_NO_INFORMADA` | Ley VII - N.° 352 está en el Apéndice y el informe de sesión no la registra |

**Errores del propio informe**: `INF_AUTOR` ×2 ([detalle](#para-asuntos-parlamentarios))

<a id="i375"></a>

### Informe N.° 375 · 10-07-2025 · V Sesión Ordinaria

Diario `V ORDINARIA VII REUNION 10 JUL 2025.docx` · 161 sanciones · ✅ 157 coinciden (97,5 %) · 🟡 4 · 🔴 0 · [↑ resumen](#resumen)

**Observaciones sobre el diario (3)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🟡 | p.559 | `INF_SIN_REMISION` | D-67977/25 se trata en el cuerpo (p.559) y no tiene remisión a C.R./D. 619-2025/26: falta '*Ver Declaración C.R./D. 619-2025/26, en Apéndice' |
| 2 | 🟡 | p.560 | `INF_SIN_REMISION` | D-67845/25 se trata en el cuerpo (p.560) y no tiene remisión a C.R./D. 620-2025/26: falta '*Ver Declaración C.R./D. 620-2025/26, en Apéndice' |
| 3 | 🟡 | p.3655 | `INF_EXPTE_DISTINTO` | La remisión a C.R./D. 591-2025/26 está en '120 -DECLARACIÓN JORNADAS DE HIPOACUSIA PARA FAMILIAS A REALIZARS', que nombra D-60109/22; el informe asigna C.R./D. 591-2025/26 a D-68109/25 (¿errata en el número de expediente?) |

**Errores del propio informe**: `INF_AUTOR` ×5 · `INF_ILEGIBLE` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i376"></a>

### Informe N.° 376 · 21-08-2025 · VI Sesión Ordinaria

Diario `Diario VT- 21-08-2025  COMPLETO.docx` · 35 sanciones · ✅ 30 coinciden (85,7 %) · 🟡 5 · 🔴 0 · [↑ resumen](#resumen)

**Observaciones sobre el diario (5)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🟡 | p.65 | `INF_SIN_REMISION` | D-68550/25 se trata en el cuerpo (p.65) y no tiene remisión a C.R./D. S/T 39-2025/26: falta '*Ver Declaración C.R./D. S/T. 39-2025/26, en Apéndice' |
| 2 | 🟡 | p.88 | `INF_SIN_REMISION` | D-68602/25 se trata en el cuerpo (p.88) y no tiene remisión a C.R./D. S/T 36-2025/26: falta '*Ver Declaración C.R./D. S/T. 36-2025/26, en Apéndice' |
| 3 | 🟡 | p.106 | `INF_SIN_REMISION` | D-68336/25 se trata en el cuerpo (p.106) y no tiene remisión a C.R./D. S/T 37-2025/26: falta '*Ver Declaración C.R./D. S/T. 37-2025/26, en Apéndice' |
| 4 | 🟡 | p.106 | `INF_SIN_REMISION` | D-68599/25 se trata en el cuerpo (p.106) y no tiene remisión a C.R./D. S/T 38-2025/26: falta '*Ver Declaración C.R./D. S/T. 38-2025/26, en Apéndice' |
| 5 | 🟡 | p.187 | `INF_SIN_REMISION` | D-68514/25 se trata en el cuerpo (p.187) y no tiene remisión a C.R./D. S/T 35-2025/26: falta '*Ver Declaración C.R./D. S/T. 35-2025/26, en Apéndice' |

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i377"></a>

### Informe N.° 377 · 28-08-2025 · VII Sesión Ordinaria

Diario `VII ORDINARIA 28 08 25.docx` · 89 sanciones · ✅ 89 coinciden (100,0 %) · 🟡 0 · 🔴 0 · [↑ resumen](#resumen)

**Errores del propio informe**: `INF_AUTOR` ×2 ([detalle](#para-asuntos-parlamentarios))

<a id="i378"></a>

### Informe N.° 378 · 04-09-2025 · VIII Sesión Ordinaria

Diario `VIII ORDINARIA 04 09 25.docx` · 158 sanciones · ✅ 148 coinciden (93,7 %) · 🟡 0 · 🔴 10 · [↑ resumen](#resumen)

**Observaciones sobre el diario (10)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.3243 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 825-2025/26 está en '106 -DECLARACIÓN PARTICIPACIÓN DEL EQUIPO DE FÚTBOL FEMENINO ATLE' (D-68334/25), pero el informe asigna C.R./D. 825-2025/26 a D-68400/25; según el informe, D-68334/25 corresponde a C.R./D. 824-2025/26 — debería decir '*Ver Declaración C.R./D. 824-2025/26, en Apéndice' |
| 2 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 47-2025/26 (D-68643/25) y el Apéndice no la tiene |
| 3 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 48-2025/26 (D-68806/25) y el Apéndice no la tiene |
| 4 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 49-2025/26 (D-68284/25) y el Apéndice no la tiene |
| 5 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 50-2025/26 (D-68813/25) y el Apéndice no la tiene |
| 6 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 51-2025/26 (D-68761/25) y el Apéndice no la tiene |
| 7 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 52-2025/26 (D-68807/25) y el Apéndice no la tiene |
| 8 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 53-2025/26 (D-68782/25) y el Apéndice no la tiene |
| 9 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 54-2025/26 (D-68756/25) y el Apéndice no la tiene |
| 10 | 🔴 | p.6857 | `INF_SIN_SANCION` | El informe registra C.R./D. S/T 55-2025/26 (D-68767/25) y el Apéndice no la tiene |

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i379"></a>

### Informe N.° 379 · 11-09-2025 · IX Sesión Ordinaria

Diario `Diario D 250911 COMPLETO TERMINADO.docx` · 90 sanciones · ✅ 88 coinciden (97,8 %) · 🟡 1 · 🔴 1 · [↑ resumen](#resumen)

**Observaciones sobre el diario (1)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.1522 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 908-2025/26 está en '45 -DECLARACIÓN LA 8.a EDICIÓN DE LA FIESTA PROVINCIAL DE LA YER' (D-68562/25), pero el informe asigna C.R./D. 908-2025/26 a D-68533/25; según el informe, D-68562/25 corresponde a C.R./D. 909-2025/26 — debería decir '*Ver Declaración C.R./D. 909-2025/26, en Apéndice' |

**Errores del propio informe**: `INF_ILEGIBLE` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i380"></a>

### Informe N.° 380 · 18-09-2025 · X Sesión Ordinaria

Diario `D 250918 COMPLETO TERMINADO.docx` · 78 sanciones · ✅ 76 coinciden (97,4 %) · 🟡 2 · 🔴 0 · [↑ resumen](#resumen)

**Observaciones sobre el diario (2)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🟡 | p.334 | `INF_SIN_REMISION` | D-63584/23 se trata en el cuerpo (p.334) y no tiene remisión a Ley VI - N.° 359: falta '*Ver Ley VI - N.° 359, en Apéndice' |
| 2 | 🟡 | p.775 | `INF_EXPTE_ANIO` | Ley XVI - N.° 184: el diario dice D-66325/24 y el informe D-66325/21 (mismo número, otro año: errata en uno de los dos) |

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i381"></a>

### Informe N.° 381 · 25-09-2025 · XI Sesión Ordinaria

Diario `D 250925 COMPLETO TERMINADO.docx` · 85 sanciones · ✅ 85 coinciden (100,0 %) · 🟡 0 · 🔴 0 · [↑ resumen](#resumen)

Todas las sanciones coinciden con el diario, sin observaciones.

<a id="i382"></a>

### Informe N.° 382 · 02-10-2025 · XII Sesión Ordinaria

Diario `Diario  251002 COMPLETO TERMINADO.docx` · 84 sanciones · ✅ 83 coinciden (98,8 %) · 🟡 1 · 🔴 0 · [↑ resumen](#resumen)

**Errores del propio informe**: `INF_AUTOR` ×2 · `INF_TIPO` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i383"></a>

### Informe N.° 383 · 09-10-2025 · XIII Sesión Ordinaria

Diario `DIARIO 251009 COMPLETO TERMINADO.docx` · 148 sanciones · ✅ 145 coinciden (98,0 %) · 🟡 2 · 🔴 1 · [↑ resumen](#resumen)

**Observaciones sobre el diario (3)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.4413 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 1283-2025/26 está en '135 -DECLARACIÓN LANZAMIENTO DEL MES ROSA PARA LA PREVENCIÓN Y CO' (D-68977/25), pero el informe asigna C.R./D. 1283-2025/26 a D-68967/25; según el informe, D-68977/25 corresponde a C.R./D. 1281-2025/26 — debería decir '*Ver Declaración C.R./D. 1281-2025/26, en Apéndice' |
| 2 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 31-2025/26 (MOCIÓN): no hay remisión '*Ver Resolución C.R./R. 31-2025/26, en Apéndice' en el diario |
| 3 | 🟡 | p.217 | `INF_SIN_REMISION` | D-69300/25 se trata en el cuerpo (p.217) y no tiene remisión a C.R./D. S/T 93-2025/26: falta '*Ver Declaración C.R./D. S/T. 93-2025/26, en Apéndice' |

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i384"></a>

### Informe N.° 384 · 26-09-2024 · XV Sesión Ordinaria

Diario `XV ORDINARIA 26 DE SEPTIEMBRE DE 2024.docx` · 71 sanciones · ✅ 69 coinciden (97,2 %) · 🟡 1 · 🔴 1 · [↑ resumen](#resumen)

**Observaciones sobre el diario (2)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.2309 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 837-2024/25 está en '56 -CIÓN-3a EDICIÓN DE LA FIESTA PROVINCIAL DE LA IDENTIDAD MISI' (D-65757/24), pero el informe asigna C.R./D. 837-2024/25 a D-65747/24, D-65771/24; según el informe, D-65757/24 corresponde a C.R./D. 850-2024/25 — debería decir '*Ver Declaración C.R./D. 850-2024/25, en Apéndice' |
| 2 | 🟡 | p.46 | `INF_SIN_REMISION` | D-66127/24 se trata en el cuerpo (p.46) y no tiene remisión a C.R./R. 45-2024/25: falta '*Ver Resolución C.R./R. 45-2024/25, en Apéndice' |

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i387"></a>

### Informe N.° 387 · 07-05-2026 · II Sesión Especial

Diario `07 MAY 2026 ORDINARIA.docx` · 15 sanciones · ✅ 13 coinciden (86,7 %) · 🟡 2 · 🔴 0 · [↑ resumen](#resumen)

**Observaciones sobre el diario (3)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 1-2026/27 (MOCIÓN): no hay remisión '*Ver Resolución C.R./R. 1-2026/27, en Apéndice' en el diario |
| 2 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 3-2026/27 (MOCIÓN): no hay remisión '*Ver Resolución C.R./R. 3-2026/27, en Apéndice' en el diario |
| 3 | 🟡 | p.27 | `INF_SESION` | Informe: II Sesión Especial; portada del diario: I Sesión Ordinaria |

<a id="i388"></a>

### Informe N.° 388 · 14-05-2026 · II Sesión Ordinaria

Diario `IV ORDINARIA 14 MAY 2026.docx` · 78 sanciones · ✅ 77 coinciden (98,7 %) · 🟡 1 · 🔴 0 · [↑ resumen](#resumen)

**Observaciones sobre el diario (1)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🟡 | p.312 | `INF_SIN_REMISION` | D-69934/26 se trata en el cuerpo (p.312) y no tiene remisión a C.R./C. 1-2026/27: falta '*Ver Comunicación C.R./C. 1-2026/27, en Apéndice' |

<a id="i389"></a>

### Informe N.° 389 · 21-05-2026 · III Sesión Ordinaria

Diario `Diario  21-05-26 TERMINADO.docx` · 151 sanciones · ✅ 148 coinciden (98,0 %) · 🟡 2 · 🔴 1 · [↑ resumen](#resumen)

**Observaciones sobre el diario (3)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.249 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. S/T 9-2026/27 está en '8 -MOCIÓN DE SOBRE TABLAS DEL EXPEDIENTE D-70141/26' (D-70141/26), pero el informe asigna C.R./D. S/T 9-2026/27 a D-70198/26; según el informe, D-70141/26 corresponde a C.R./D. S/T 10-2026/27 — debería decir '*Ver Declaración C.R./D. S/T. 10-2026/27, en Apéndice' |
| 2 | 🟡 | p.239 | `INF_SIN_REMISION` | D-70141/26 se trata en el cuerpo (p.239) y no tiene remisión a C.R./D. S/T 10-2026/27: falta '*Ver Declaración C.R./D. S/T. 10-2026/27, en Apéndice' |
| 3 | 🟡 | p.3871 | `INF_EXPTE_ANIO` | C.R./D. 162-2026/27: el diario dice D-69574/25 y el informe D-69574/26 (mismo número, otro año: errata en uno de los dos) |

<a id="i391"></a>

### Informe N.° 391 · 28-05-2026 · IV Sesión Ordinaria

Diario `Diario 28-05-2026 TERMINADO.docx` · 51 sanciones · ✅ 51 coinciden (100,0 %) · 🟡 0 · 🔴 0 · [↑ resumen](#resumen)

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i392"></a>

### Informe N.° 392 · 04-06-2026 · V Sesión Ordinaria

Diario `Diario 04-06-2026 TERMINADO.docx` · 41 sanciones · ✅ 41 coinciden (100,0 %) · 🟡 0 · 🔴 0 · [↑ resumen](#resumen)

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i393"></a>

### Informe N.° 393 · 11-06-2026 · VI Sesión Ordinaria

Diario `Diario 110626 TERMINADO EDUARDO.docx` · 49 sanciones · ✅ 49 coinciden (100,0 %) · 🟡 0 · 🔴 0 · [↑ resumen](#resumen)

Todas las sanciones coinciden con el diario, sin observaciones.

<a id="i394"></a>

### Informe N.° 394 · 18-06-2026 · VII Sesión Ordinaria

Diario `DIARIO VT 18-06-2026.docx` · 41 sanciones · ✅ 39 coinciden (95,1 %) · 🟡 0 · 🔴 2 · [↑ resumen](#resumen)

**Observaciones sobre el diario (2)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.1356 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 344-2026/27 está en '44 -DECLARACIÓN TORNEO NACIONAL DE LA ASOCIACIÓN INTEGRAL DE TAE' (D-70285/26), pero el informe asigna C.R./D. 344-2026/27 a D-70302/26; según el informe, D-70285/26 corresponde a C.R./D. 334-2026/27 — debería decir '*Ver Declaración C.R./D. 334-2026/27, en Apéndice' |
| 2 | 🔴 | p.1387 | `INF_EXPTE_CRUZADO` | La remisión a C.R./D. 345-2026/27 está en '45 -DECLARACIÓN LANZAMIENTO DE LOS JUEGOS DEPORTIVOS MISIONEROS' (D-70289/26), pero el informe asigna C.R./D. 345-2026/27 a D-70276/26; según el informe, D-70289/26 corresponde a C.R./D. 335-2026/27 — debería decir '*Ver Declaración C.R./D. 335-2026/27, en Apéndice' |

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i395"></a>

### Informe N.° 395 · 25-06-2026 · VIII Sesión Ordinaria

Diario `DIARIO 25-06-2026 PARA SUBIR SISTEMA.docx` · 37 sanciones · ✅ 35 coinciden (94,6 %) · 🟡 1 · 🔴 1 · [↑ resumen](#resumen)

**Observaciones sobre el diario (3)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.3040 | `INF_SIN_SANCION` | El informe registra C.R./C. 7-2026/27 (D-70349/26) y el Apéndice no la tiene |
| 2 | 🟡 | p.243 | `INF_EXPTE_AUSENTE` | El diario remite a C.R./R. 19-2026/27 pero nunca nombra PE-11310/26, PE-11311/26, que es el expediente según el informe |
| 3 | 🟡 | p.417 | `INF_SIN_REMISION` | D-70349/26 se trata en el cuerpo (p.417) y no tiene remisión a C.R./C. 7-2026/27: falta '*Ver Comunicación C.R./C. 7-2026/27, en Apéndice' |

<a id="i396"></a>

### Informe N.° 396 · 02-07-2026 · IX Sesión Ordinaria

Diario `DIARIO 02-07-2026.docx` · 65 sanciones · ✅ 65 coinciden (100,0 %) · 🟡 0 · 🔴 0 · [↑ resumen](#resumen)

Todas las sanciones coinciden con el diario, sin observaciones.

<a id="i397"></a>

### Informe N.° 397 · 13-08-2026 · X Sesión Ordinaria

Diario `DIARIO 13 08 26 VT.docx` · 34 sanciones · ✅ 33 coinciden (97,1 %) · 🟡 0 · 🔴 1 · [↑ resumen](#resumen)

**Observaciones sobre el diario (1)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🔴 | p.6315 | `INF_SIN_SANCION` | El informe registra C.R./R. 23-2026/27 (PUNTOS II AL VI DEL PLAN DE LABOR) y el Apéndice no la tiene |

<a id="i398"></a>

### Informe N.° 398 · 20-08-2026 · XI Sesión Ordinaria

Diario `DIARIO 20 08 26 VT.docx` · 42 sanciones · ✅ 42 coinciden (100,0 %) · 🟡 0 · 🔴 0 · [↑ resumen](#resumen)

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i399"></a>

### Informe N.° 399 · 27-08-2026 · XII Sesión Ordinaria

Diario `DIARIO 27 08 26 VT BAE LISTO.docx` · 69 sanciones · ✅ 68 coinciden (98,6 %) · 🟡 1 · 🔴 0 · [↑ resumen](#resumen)

**Observaciones sobre el diario (1)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 26-2026/27 (PUNTOS VI AL IX DEL PLAN DE LABOR): no hay remisión '*Ver Resolución C.R./R. 26-2026/27, en Apéndice' en el diario |

**Errores del propio informe**: `INF_AUTOR` ×1 ([detalle](#para-asuntos-parlamentarios))

<a id="i400"></a>

### Informe N.° 400 · 03-09-2026 · XIII Sesión Ordinaria

Diario `XIII ORDINARIA 03 09 2026.docx` · 45 sanciones · ✅ 44 coinciden (97,8 %) · 🟡 1 · 🔴 0 · [↑ resumen](#resumen)

**Observaciones sobre el diario (1)**: se corrigen en el diario.

| # | Gravedad | Párrafo del diario | Control | Detalle |
|---:|---|---|---|---|
| 1 | 🟡 | todo el diario | `INF_SIN_REMISION` | C.R./R. 27-2026/27 (PUNTOS II AL V DEL PLAN DE LABOR): no hay remisión '*Ver Resolución C.R./R. 27-2026/27, en Apéndice' en el diario |

