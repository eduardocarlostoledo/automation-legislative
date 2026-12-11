# Estructura lógica de la versión taquigráfica y su cruce con el diario

Referencia del revisor de la **versión taquigráfica**, la transcripción de la sesión que entrega la
Dirección de Taquigrafía, y de su **cruce con el diario** de la misma sesión: el debate del diario
(Z1 a Z3) se arma desde la versión taquigráfica y tiene que reproducirla. Es el tercer tipo de
documento del revisor (DESARROLLO.md §5b).

Medido sobre **25 versiones taquigráficas** de Z: (octubre de 2024 a octubre de 2026), con 636 puntos,
4.641 intervenciones y 1.423 dictámenes, y **21 cruces** con su diario.

| Archivo | Qué hace |
|---|---|
| `revisor/documentos/vt.py` | Lee la versión taquigráfica, corre sus controles y la cruza con el diario |
| `herramientas/calibrar_vt.py` | Corrida de calibración (versión y cruce) → `hallazgos_vt.csv`, y detección del tipo en los tres corpus |
| `herramientas/armar_corpus.py --tipo vt` | Arma o actualiza `corpus/vt/` desde Z: |

```
python -m revisor "VT260917.docx"                       # detecta que es una versión taquigráfica y la revisa
python -m revisor "DIARIO.docx" --vt "VT260917.docx"     # el diario, más su cruce con la versión taquigráfica
python herramientas/calibrar_vt.py                       # corrida de calibración
```

---

## 1. Mapa del documento

```
REPÚBLICA ARGENTINA / CÁMARA DE REPRESENTANTES / PROVINCIA DE MISIONES
VERSIÓN TAQUIGRÁFICA                                    lo que la distingue del diario
17 de septiembre de 2026 · 17.ma Reunión
Presidencia: del diputado … · Secretarios · Prosecretarios
Diputados presentes:    AHUMADA, Juan Alberto           un nombre por párrafo
Diputados ausentes:     (o "Diputado ausente:", en singular, cuando hay uno solo)
- En Posadas, a los diecisiete días del mes de septiembre …, dice el:        apertura
- 1 -                                                   marca del punto, en su propio párrafo
Apertura de la sesión                                   título, en 1 a 3 párrafos cortos
Sr. Presidente (Macías).- …
- I -  · - ii -                                         subpuntos en romanos (mayúscula o minúscula)
- 15 -  plan de labor
I - Dictamen de la Comisión de …                        lista de dictámenes
- Era la hora 21 y 20.
```

Lo que comparte con el diario (portada, asistencia, apertura, oradores y cierre) lo lee **el parser del
diario**. Lo propio son los puntos con su marca y la lista de dictámenes. **No trae** los puntos con el
formato del diario ("1 -APERTURA…"), ni el Boletín ni el Apéndice: eso se agrega al armar el diario.

- **Marcas**: "- 5 -" (1.085 veces) y también "- 5 –" con guion largo (25). La numeración de los puntos
  es correlativa en las 25 versiones.
- **Subpuntos**: empiezan en I en 23 series. En 6 casos no: continúan la serie de otro punto ("- xviii -"
  después del punto 8) o empiezan en "ii".
- **Dictámenes**: la lista del plan de labor, con la misma numeración que el Despacho de Comisión del
  Boletín (el 17-09-2026, 59 en los dos). Ninguna serie tiene erratas en el corpus.
- **Detección**: "VERSIÓN TAQUIGRÁFICA" en la portada pesa 0,5, y suman la apertura, los oradores y el
  cierre. Si el documento trae el Boletín con su número o el Apéndice, es un diario. En Z: había **6
  diarios en armado con "VT" en el nombre**: la herramienta del corpus confirma el tipo por el contenido
  y los descarta.

---

## 2. Controles de la versión taquigráfica

Corre **los controles del diario que aplican al debate**: fecha, quórum, asistencia contra el padrón,
quién preside, oradores, "tiene la palabra" y cierre. No corre los de Boletín, Apéndice, remisiones,
índice ni el formato de los puntos del diario. A esos les suma los propios:

| Código | Gravedad | Regla | En 25 versiones |
|---|---|---|---|
| `VT_PUNTO_SALTO` / `_REPETIDO` | ERROR | puntos 1, 2, 3… | 0 |
| `VT_SUBPUNTO_INICIO` | REVISAR | los subpuntos de un punto empiezan en I (no continúan la serie de otro punto) | 6 en 5 |
| `VT_SUBPUNTO_SALTO` | ERROR | I, II, III… dentro del punto | 0 |
| `VT_DICTAMEN_*` | ERROR / AVISO | la lista de dictámenes del plan de labor (la misma regla que en el Boletín) | 1 aviso |

Lo que encontró en las propias versiones taquigráficas:

| Versión | Qué |
|---|---|
| **Todas desde mayo de 2025** (22) | "castro, Cristian Gabriel" en minúscula: una **errata de la plantilla de Taquigrafía** que se arrastra en cada sesión (`ASISTENCIA_FORMATO`) |
| 21-05-2026 | Castro no figura en la lista de presentes ni en la de ausentes |
| 27-08-2026 | "Diputados ausentes:" vacío: Mangone y Ríos no figuran |
| 18-06-2026 | Quórum de 40 con 38 presentes (pasó igual al diario) |
| 04-06-2026 | "Sr. Presidente (Herrera Ahuad)" cuando preside Macías (pasó igual al diario) |
| 20-08-2026 | "Era la hora 8 y 54" (pasó igual al diario) |
| 21-08-2025 | El punto 5 no tiene subpunto I y después aparece un "- ii -" |

---

## 3. El cruce con el diario

Alineando las intervenciones por su **texto** (sin acentos, mayúsculas ni puntuación), la versión
taquigráfica y el diario coinciden **palabra por palabra en 3.165 intervenciones** de 19 sesiones. Lo
que no coincide son **convenciones de edición del diario**, que no se marcan:

1. "Sr. Presidente (X).- **Pasamos a tratar el Punto I, del plan de labor.**": el diario lo agrega al
   tratar cada punto del plan de labor (40 veces).
2. El presidente sigue hablando en un **párrafo sin rótulo** en la versión taquigráfica ("Recalco que
   estamos pasados 13 minutos…") y el diario le pone "Sr. Presidente (Macías).-" (39 veces).
3. Dos párrafos de la versión taquigráfica **unidos** en uno en el diario (4).
4. El diario **antepone el tipo** al título del punto ("LEY PROGRAMA…", "COMUNICACIÓN…").
5. Las remisiones "*Ver … en Apéndice", que sólo tiene el diario (no se comparan).

Alinear por **el nombre del orador** no sirve: el presidente habla muchas veces seguidas y una diferencia
corre todo lo que sigue. Comparar **la intervención completa** tampoco: el diario le agrega las
remisiones.

| Código | Gravedad | Regla | En 21 cruces |
|---|---|---|---|
| `VTD_SESION` | ERROR | la versión y el diario son de la misma fecha (si no, no se cruzan) | 0 |
| `VTD_ASISTENCIA` | ERROR / REVISAR | cada diputado, en la misma lista. ERROR si un documento lo pone presente y el otro ausente, o si el diario no lo nombra. REVISAR si sólo la versión taquigráfica no lo nombra (el diario puede estar bien) | 3 / 3 |
| `VTD_HORA` | ERROR | hora de apertura y "Era la hora" del cierre | 0 |
| `VTD_QUORUM` | ERROR | quórum de la apertura | 0 |
| `VTD_PUNTO_FALTA` | ERROR | un punto de la versión taquigráfica no está en el debate del diario | 0 |
| `VTD_PUNTO_AGREGADO` | REVISAR | un punto del debate del diario no está en la versión taquigráfica | 2 en 1 |
| `VTD_PUNTO_TITULO` | AVISO | el título cambió (descontado el tipo que antepone el diario) | 21 en 9 |
| `VTD_INTERVENCION_FALTA` | ERROR | una intervención de la versión taquigráfica no está en el diario | 0 |
| `VTD_INTERVENCION_AGREGADA` | REVISAR | una intervención del diario no está en la versión taquigráfica (fuera de las convenciones) | 0 |
| `VTD_INTERVENCION_EDITADA` | REVISAR | la intervención cambió; el mensaje muestra dónde | 1 |

Un punto que quedó sin emparejar por título pero tiene **el mismo número** en los dos es el mismo punto
con el título reescrito, no un punto que falta (20-08-2026: "gestión para aprobación y remisión de los
recursos…" y "APROBACIÓN Y REMISIÓN DE LOS RECURSOS DEL FET"). Si el diario numera los puntos del debate
como la versión taquigráfica ("- 2 -", Comisión Permanente del 14-11-2024), los puntos no se comparan.

### Lo que encontró

| Sesión | Qué |
|---|---|
| **21-08-2025** | **Puerta y Rovira, ausentes según la versión taquigráfica, figuran presentes en el diario, que además omite a Umfurer.** El control del diario sólo veía "falta Umfurer"; el cruce dice qué está mal |
| 11-06-2026 | El diario tiene dos puntos de comunicaciones ("TRANSFERENCIA A LA PROVINCIA…", "SOLICITUD DE INICIATIVAS…") que la versión taquigráfica no tiene, y corren la numeración |
| 20-08-2026 | El diario agrega una palabra: «se armó todo un **con** el videito» |
| 11-06-2026 | Títulos del diario con erratas que el cruce muestra: "SOBRE TABLASDEL", "PREFERENCIADEL" |

**Los 7 ERROR de la corrida se revisaron a mano: los 7 son reales.**

---

## 4. Lo que todavía no se controla

1. **El texto completo de cada intervención**, no sólo su primer párrafo. Hoy, una diferencia en un
   párrafo de continuación no se ve.
2. **Las acotaciones** ("- Se vota y resulta afirmativa.", "- Aplausos.").
3. **Los dictámenes como documento**: su texto completo está en la zona de textos aprobados del diario
   (Z4), que ya se controla contra el Apéndice (`TEXTO_SANCION`). Falta cruzar la lista de dictámenes
   del plan de labor con el Despacho de Comisión del Boletín (coinciden en número el 17-09-2026) y cada
   dictamen con el proyecto original.
4. **Las versiones taquigráficas en PDF** (343 publicadas, en LEGIS-AI).

---

## 5. Cómo calibrar

```
python herramientas\armar_corpus.py --tipo vt          # suma a corpus/vt/ las versiones nuevas de Z:
python herramientas\calibrar_vt.py --csv %TEMP%\vt.csv
python herramientas\comparar_corridas.py hallazgos_vt.csv %TEMP%\vt.csv
```

`calibrar_vt.py` cruza cada versión con todos los diarios del corpus de la misma fecha y verifica la
detección del tipo en los tres corpus (versiones taquigráficas, Boletines y diarios). Hoy no hay
ninguna confusión. `corpus/` no se versiona.
