# Estructura lógica del Diario de Sesión

Referencia para revisar la fidelidad de un Diario de Sesión (.docx) antes de pasarlo a la firma
de la Presidencia. Describe **qué partes tiene, cómo se reconocen y qué tiene que coincidir con
qué**.

Todo está **medido sobre 53 diarios reales** (mayo 2023 – septiembre 2026) y, para el cruce
con el Informe de Sesión, sobre **31 informes** de la Dirección de Asuntos Parlamentarios
(septiembre 2024 – septiembre 2026). Cuando algo varía entre épocas, se indica.

| Archivo | Qué hace |
|---|---|
| `estructura_diario.py` | Lee el diario, detecta su estructura y corre los controles |
| `padron_diputados.json` | Quién estaba en funciones cada día (sección 10) |
| `informe_sesion.py` | Lee el Informe de Sesión (PDF) y lo cruza con el diario (sección 6) |
| `revisor_diario.py` | La web: subir el diario y el informe, ver los hallazgos (sección 9) |

```
python estructura_diario.py "DIARIO 25-06-2026 VT COMPLETA.docx"
python estructura_diario.py carpeta/ --csv hallazgos.csv
python estructura_diario.py "DIARIO.docx" --informe 402      # + cruce con el informe de sesión
```

---

## 1. Principio: la estructura se lee del texto, no del estilo

El estilo "Título 1 / Título 2" **no es confiable** para reconocer la estructura:

| Medido en 50 diarios | |
|---|---|
| Diarios con encabezados escritos sin estilo | **34** |
| Encabezados sin estilo en total | **1.406** |
| Diarios sin **ningún** Título 1 | 1 (X Ordinaria, 11-07-2024) |
| Diarios con el Plan de Labor en Título 3 en vez de 2 | varios de ago-2026 |

Por eso cada parte se reconoce **por su forma textual** ("21 -LEY…", "IV - Dictamen…",
"Sr. Castro.-") y el estilo se usa **sólo como control**.

**Lo que decide si algo sale en el índice es el nivel de esquema, no el nombre del estilo.**
Word permite aplicar "nivel 1/2/3" a mano sobre un párrafo "Normal" (`w:outlineLvl`), y así
entra al índice y a los marcadores del PDF igual que un Título. Es muy común:

| Medido | |
|---|---|
| 15-06-2023: puntos en "Normal" con nivel 1 a mano | 18 de 125 |
| 15-06-2023: expedientes del Boletín en "Normal" con nivel 3 a mano | 82 de 83 |
| 13-08-2026: ídem | 112 de 148 |
| Avisos `ESTILO` contando el nombre del estilo → contando el nivel de esquema | 1.406 → **146** |

El módulo lee el nivel efectivo de cada párrafo (el directo; si no hay, el del estilo o sus
estilos base) en `Parrafo.esquema`. Un punto sin nivel de esquema es el que de verdad no
aparece en el índice.

Los índices de párrafo que reporta el módulo cuentan **sólo los párrafos no vacíos**.

---

## 2. Mapa del documento

```
DIARIO
├── Z0  PORTADA ─────────────── identidad de la sesión + autoridades + asistencia
├── Z0' ÍNDICE ──────────────── sólo desde ago-2026 (estilos toc 1/2/3)
├── Z1  APERTURA ────────────── "- En Posadas, a los … días …" + declaración del presidente
├── Z2  ORDEN DEL DÍA (debate en vivo)
│   ├── punto  "N -TÍTULO"                     (nivel 1, numeración arábiga continua)
│   │   └── subpunto  "ROMANO -Título"         (nivel 2, reinicia en I por punto)
│   ├── intervención  "Sr./Sra. Apellido.-"  /  "Sr. Presidente (Apellido).-"
│   ├── acotación     "- Se vota y resulta afirmativa."
│   └── remisión      "*Ver Declaración C.R./D. 257-2026/27, en Apéndice"
├── Z3  CIERRE ──────────────── "se levanta la sesión" + "- Era la hora 21 y 26."
├── Z4  TEXTOS APROBADOS ────── siguen los puntos "N -DECLARACIÓN …" (dictamen + proyecto)
├── Z5  BOLETÍN DE ASUNTOS ENTRADOS N° X
└── Z6  SANCIONES (Apéndice) ── LEYES · RESOLUCIONES · DECLARACIONES
```

Los **puntos continúan su numeración de Z2 a Z4**. El diario del 04-06-2026 va del 1 al 26 en
el debate, cierra con "Era la hora", y sigue con 27 a 59 en los textos aprobados.

---

## 3. Las zonas, una por una

### Z0 · Portada

Desde el primer párrafo hasta la acotación de apertura. El orden es fijo:

```
Diario de la V Sesión Ordinaria            → número de sesión (romano) y clase
VII Reunión                                → número de reunión (romano)
LIV Período Legislativo                    → período (romano)
04 de junio de 2026                        → fecha en cifras
Cámara de Representantes / Provincia de Misiones / República Argentina
Bandera de la Provincia de Misiones … Comandante Andrés Guacurarí y Artigas
Autoridades
Presidencia: Sebastián Horacio Macías.
Vicepresidente Primero: … / Vicepresidente Segundo: …
Secretarios Legislativos     (Área Parlamentaria / Administrativa / … — cambian por año)
Prosecretarios Legislativos
Diputados Presentes
AHUMADA, Juan Alberto; AMARILLA, Ramón Oscar; …        ← un párrafo, separados por ";"
Diputados Ausentes
NÚÑEZ, Rita Vanesa; …                                   ← puede venir vacío
```

- **Formato de persona:** `APELLIDO EN MAYÚSCULAS, Nombres Capitalizados`. Es la única señal
  fiable para saber dónde termina el apellido compuesto ("RATIER BERRONDO, Jorge Ubaldo").
  Hay apellidos con **Ö** (GÖRING): no alcanza con las vocales acentuadas del español.
- **Invariante:** cada diputado **en funciones ese día** figura **una sola vez**, en Presentes
  o en Ausentes. Con 40 bancas ocupadas, 40 nombres distintos. Se controla nombre por nombre
  contra `padron_diputados.json` (sección 10), no sólo contando: "suman 40" no dice a quién
  buscar, y 40 puede salir de 39 más uno repetido.
- **Vacantes:** del 26-09-2024 al 07-05-2025 hubo **39** en funciones (la banca de Kiczka).
- **Comisión Legislativa Permanente** (receso: 29-01-2025, 07-01-2026): la portada lista sólo a
  sus 7-10 miembros. Ahí no se exigen los 40; sí que no haya repetidos ni gente de afuera.
- **Homónimos en funciones al mismo tiempo:** tres Núñez (Blanca Raquel, Carlos Adrián, Miguel
  Orlando), dos Duarte en 2023. El apellido solo no identifica: tiene que coincidir un nombre.
- **Dónde termina la lista:** en el primer párrafo que no es una lista de personas. Antes se
  leía hasta la apertura y, con el índice automático delante, entraban "ELA, Esclerosis Lateral
  Amiotrófica" o "FONAVI, Fondo Nacional de Viviendas" del debate: el 03-09-2026 daba 42
  presentes sobre una lista correcta de 40.
- La portada es la parte **menos confiable** del diario: suele copiarse de la sesión anterior.
  Ver la sección 5.

### Z0' · Índice automático (desde agosto 2026)

Los diarios del 13-08, 20-08, 27-08 y 03-09-2026 traen un índice de Word entre la portada y la
apertura:

- Título "INDICE" con estilo `TOC Heading` o `Título TDC`.
- Una línea por encabezado, con estilo `toc 1`, `toc 2` o `toc 3`, y la página después de un tabulador:
  `21 – LEY PROGRAMA PROVINCIAL METALMISIÓN<TAB>52`.

Dos consecuencias:

1. **Hay que excluirlo de toda búsqueda.** Repite "SANCIONES", "BOLETÍN…" y los puntos, así que
   un detector ingenuo encuentra las zonas *dentro del índice*. También empuja la apertura más
   allá del párrafo 370.
2. **Es verificable.** Cada entrada `toc 1` tiene que coincidir con un punto del cuerpo. Un índice
   que no se regeneró después de corregir el cuerpo es un error clásico (control `INDICE_*`).
   El número de página **no** se puede verificar desde el .docx: depende del renderizado.
3. **El nivel 3 (`toc 3`) lista los expedientes del Boletín** ("EXPTE. D-70611/26 PROYECTO DE
   LEY…") junto con las comunicaciones y los dictámenes del Orden del Día. Un expediente del
   Boletín que no está en el índice se marca `EXPTE_INDICE` (ver Z5).

### Z1 · Apertura

Dos párrafos seguidos:

```
- En Posadas, a los cuatro días del mes de junio del año dos mil veintiséis, siendo la hora 18, dice el:
Sr. Presidente (Macías).- Con la presencia de cuarenta diputados, se declara abierta la quinta
sesión ordinaria del quincuagésimo cuarto Período Legislativo, año 2026/27. …
```

De acá salen **cuatro datos que se cruzan con la portada**: la fecha (en palabras), la hora, el
quórum (cardinal en palabras), la sesión (ordinal) y el período (ordinal compuesto:
"quincuagésimo cuarto" = 54).

- **Variante:** "En Posadas" sin el guion inicial (26-06-2025).
- **Variante:** "a treinta y un días" sin "los".

### Z2 · Orden del día

**Puntos (nivel 1):** `N -TÍTULO EN MAYÚSCULAS`, numerados de corrido desde 1. Secuencia típica:

```
1 -APERTURA DE LA SESIÓN
2 -IZAMIENTO DE LOS PABELLONES NACIONAL Y PROVINCIAL
3 -VERSIÓN TAQUIGRÁFICA
4 -INCORPORACIONES AL BOLETÍN DE ASUNTOS ENTRADOS        (2023: MOCIÓN OMISIÓN DE LECTURA…)
      I -INCORPORACIÓN AL BOLETÍN DE ASUNTOS ENTRADOS DE LOS EXPEDIENTES D-70280/26, …
      II - …
5 -ASUNTOS A CONSIDERARSE DENTRO DE LOS TREINTA MINUTOS
6… -MOCIÓN DE SOBRE TABLAS / DE PREFERENCIA DEL EXPEDIENTE D-…
   -REFERENCIA A VOTACIÓN EN SOBRE TABLAS
   -PLAN DE LABOR
      I - Dictamen de la Comisión de …, en el proyecto de …     ← un subpunto por dictamen
   -LEY … / -DECLARACIÓN …                                      ← tratamiento de cada punto
   -SENTIDO DE LA VOTACIÓN EN DICTÁMENES AL ARCHIVO …
   -VOTACIÓN CONJUNTA Y SIMULTÁNEA, EN GENERAL Y EN PARTICULAR …
   -REFERENCIA A DICTÁMENES
   -HOMENAJES
```

**Separador después del número**, con todas las variantes reales:

| Forma | Dónde |
|---|---|
| `21 -LEY…`, `21 – LEY…` | habitual |
| `26.- DECLARACIÓN…` | 2023 |
| `70 -.DECLARACIÓN…` | 05-10-2023 |
| `15 LEY - …` **sin guion** | 14-09-2023: error de formato (control `SEPARADOR`) |

**Subpuntos (nivel 2):** `ROMANO -Título`. Reinician en I por punto. Hay tres trampas:

- Los romanos llegan a **LXXXVIII (88) y CXXXVIII (138)**, de 8 letras. Un patrón `{1,7}`
  los pierde y fabrica saltos falsos.
- Los ítems del Plan de Labor son **largos** (nombran a todos los autores), así que no se puede
  filtrar por longitud.
- Las Incorporaciones al BAE a veces **siguen después de una moción intercalada**: el 21-05-26
  tiene "8 -MOCIÓN DE SOBRE TABLAS" y debajo "XVIII -INCORPORACIÓN…". El control
  `SUBPUNTO_CONTINUA` lo marca para revisar.

**Intervenciones:**

```
Sr. Lemes.- Señor presidente: …              diputado
Sra. Méndez Asón.- …                          apellido compuesto
Sr. Adrián Nuñez.- …                          nombre + apellido para distinguir homónimos
Sr. Presidente (Macías).- …                   cargo + apellido entre paréntesis
Sr. Secretario (Manitto).- Leyendo: "…"       lectura por Secretaría
```

- Hay **dos convenciones** de cierre del rótulo, y **nunca se mezclan dentro de un diario**:
  - `.-`: la habitual, en 49 de 50 diarios.
  - `.` solo: VT 08-06-2023.

  Hay que elegir la convención por documento, no aflojar el patrón global.
- `Sr. Presidente Macias.-` **sin paréntesis** es un error de formato (27-08-2026).
- Cada "Tiene la palabra **la diputada** Flores" va seguido de una intervención `Sra. Flores.-`.
  El artículo tiene que coincidir con Sr/Sra, y el apellido con el orador.

**Acotaciones:** son párrafos que empiezan con guion.

```
- Así se hace.            - Aplausos.            - Aprobada.
- Se vota y resulta afirmativa.
- En particular, sin observaciones, se votan y aprueban los Capítulos I, II y III.
- Se proyecta video.
- Los presentes, puestos de pie, guardan un respetuoso minuto de silencio.
```

**Tratamiento de una ley en el debate:**

```
21 – LEY PROGRAMA PROVINCIAL METALMISIÓN
Sr. Presidente (Macías).- Por Secretaría se dará lectura para su tratamiento en general.
Sr. Secretario (Manitto).- Leyendo: "Dictamen de la Comisión de …"
DICTAMEN DE COMISIÓN / CÁMARA DE REPRESENTANTES: / … / PROYECTO DE LEY …
… intervenciones …
Sr. Presidente (Macías).- En consideración en general. / Se va a votar.
- Se vota y resulta afirmativa.
- En particular, sin observaciones, se votan y aprueban los Capítulos I, II y III.
Sr. Presidente (Macías).- Queda aprobado el proyecto de ley.
*Ver Ley NºVIII-121, en Apéndice
```

**Remisiones al Apéndice.** Es el hilo que une el debate con Z6. Formas reales:

```
*Ver Declaración C.R./D. 257-2026/27, en Apéndice          habitual
*Ver C.R./D S/T. 117-2024/25, en Apéndice.                  sin el tipo en palabras
*Ver en Apéndice C.R./D. S/T. 121-2024/25                   orden invertido
*Ver LEY VII - N.° 104, en Apéndice.                        ley
*Ver Ley NºVIII-121, en Apéndice                            ley, el N° adelante
*Ver Ley N° XXIV N° 87, en apéndice.                        ley, N° dos veces
*Ver Declaración C.R./D-256-2023/24,en Apéndice             guion en vez de punto
*Ver Declaración C.R./D 197/2023/24, en Apéndice            barra en vez de guion
*Ver Declaración C.R./D. S/T. 37-2026/2027, en Apéndice     período con año completo
VER RESOLUCÍON C.R./R. 08-2026/27, en apéndice              mayúsculas y errata
```

La **clave normalizada** de una sanción es:

- `(tipo, S/T, número, período)` para las C.R.: `D` declaración, `R` resolución, `C` comunicación; `S/T` = sobre tablas.
- `("LEY", rama, número)` para las leyes: `LEY VIII - N.° 121` → `("LEY", "VIII", 121)`.

### Z3 · Cierre

```
Sr. Presidente (Macías).- No habiendo más temas que tratar, se da por levantada la sesión. …
- Era la hora 21 y 26.
```

- El cierre es el **último** "Era la hora" antes del Boletín. Puede haber otro antes, en un cuarto intermedio (7 diarios).
- La hora va en **24 h** ("21 y 26"). "Era la hora 8 y 54" en una sesión que abrió a las 18 es un error (20-08-2026).
- **Variante con falta:** ULTIMA Ordinaria 31-10-2024 y XIX Ordinaria 24-10-2024 cierran con "se levanta la sesión" pero **sin** la acotación de hora. El 26-06-2025 no tiene ninguna de las dos.

### Z4 · Textos aprobados

Después del cierre siguen los puntos numerados, uno por cada declaración o proyecto aprobado,
con la misma estructura interna:

```
27 -DECLARACIÓN DÍA DE SAN ANTONIO DE PADUA, SANTO PATRONO DE LA CIUDAD DE OBERÁ
DICTAMEN DE COMISIÓN
CÁMARA DE REPRESENTANTES:
La COMISIÓN de ASUNTOS CONSTITUCIONALES, … ha considerado el Expediente D-69377/25, proyecto de …
PROYECTO DE DECLARACIÓN                          ← texto ACONSEJADO por la comisión
LA CÁMARA DE REPRESENTANTES DE LA PROVINCIA
DECLARA
PRIMERO: …
SEGUNDO: Remitir copia …
Sala de Comisión, Posadas, 2 de junio de 2026.
Dictamen N.° 40-2026/27
PROYECTO DE DECLARACIÓN                          ← texto ORIGINAL del autor
LA CÁMARA DE REPRESENTANTES DE LA PROVINCIA
DECLARA
PRIMERO: … / SEGUNDO: …
Dip. Pereyra Pigerl, Héctor Rafael               ← autor
FUNDAMENTOS
…
Acompañantes: Dip. Arnhold, Alejandro Fabian     ← coautores (opcional)
*Ver Declaración C.R./D. 257-2026/27, en Apéndice
```

Dentro de los fundamentos puede haber **listas numeradas en mayúsculas**: "2.- MODELO NOTA DE
APOYO INSTITUCIONAL" (04-06-2026). No son puntos. El módulo sólo acepta un punto sin estilo si
continúa la numeración.

### Z5 · Boletín de Asuntos Entrados

```
BOLETIN DE ASUNTOS ENTRADOS N°5
COMUNICACIONES OFICIALES A SUS ANTECEDENTES
COMUNICACIONES OFICIALES A COMISIÓN
DESPACHO DE COMISIÓN ORDEN DEL DIA Nº 5-26/27
   I-Dictamen de la Comisión de …                ← romanos pegados al guion
PETICIONES Y ASUNTOS PARTICULARES
PROYECTOS INGRESADOS
PROYECTOS DE LEY
   PROYECTO DE LEY / LA CAMARA … SANCIONA CON FUERZA DE / LEY / (título) / articulado / FUNDAMENTOS
PROYECTOS DE DECLARACIÓN
INCORPORADOS                                      ← los incorporados en la sesión (Z2 punto 4)
PROYECTOS DE COMUNICACIÓN / DE RESOLUCIÓN
```

**No está en 1 de los 53 diarios.** (Antes daba 5: desde agosto de 2026 el título trae la sesión,
"BOLETÍN DE ASUNTOS ENTRADOS N° 10 X SESIÓN ORDINARIA - LIV PERÍODO LEGISLATIVO - XII REUNIÓN",
unos 95 caracteres, y el detector cortaba en 80.) Dentro de los proyectos de ley hay TÍTULO I,
CAPÍTULO II y otros títulos en mayúsculas: son del articulado, no del Boletín.

**Cada expediente es un encabezado de nivel 3.** La entrada tiene esta forma:

```
EXPTE. D-62383/23. PROYECTOS DE DECLARACIÓN de la diputada Centeno, declarando de Interés
Provincial el Curso "Lenguaje corporal y oratoria…", que se realiza en la ciudad de Posadas,
de junio a septiembre de 2023. -A la Comisión de Educación, Cultura, Innovación Tecnológica y Deporte.
```

y tiene que estar en **nivel 3** (Título 3, o nivel 3 aplicado a mano) para salir en el índice y
en los marcadores del PDF. Medido:

| Diario | Expedientes en nivel 3 |
|---|---|
| 2023 – mayo 2026 | casi todos con nivel 3 **a mano** sobre "Normal" (15-06-2023: 82 de 83), o ninguno |
| 11-06-2026 | 60 de 60, ya en Título 3 |
| 03-09-2026 | 84 de 91: los **7 que faltan** no salen en el índice |

Control `EXPTE_NIVEL`: si el diario sigue la convención (la mayoría en nivel 3, o tiene índice
automático), **cada** expediente que no está en nivel 3 es una alerta con su número; si no la
sigue, una sola alerta para todo el Boletín. Los que tienen el nivel a mano, sin el estilo, van
en un aviso agrupado: entran al índice pero sin el formato de Título 3. Con índice automático,
`EXPTE_INDICE` avisa además si un expediente en nivel 3 no figura en él (índice sin actualizar)
o si el índice lista uno que el Boletín no tiene.

### Z6 · Sanciones (Apéndice)

```
SANCIONES                          (a veces "SANCIONES DE LA CÁMARA DE REPRESENTANTES DE …")
LEYES
LEY VIII - N.° 121
LA CÁMARA DE REPRESENTANTES DE LA PROVINCIA DE MISIONES SANCIONA CON FUERZA DE
LEY
PROGRAMA PROVINCIAL METALMISIÓN / CAPÍTULO I / …
Dada en la Sala de Sesiones de la Cámara de Representantes, en Posadas, a los cuatro días …
RESOLUCIONES
C.R./R. 08-2026/27
…
DECLARACIONES
C.R./D. S/T 18-2026/27             ← primero la serie "sobre tablas", correlativa aparte
…
C.R./D. 257-2026/27                ← después la serie común, correlativa
…
```

- Cada sanción **cierra con "Dada en la Sala de Sesiones … a los X días …"**. Es la tercera fuente de la fecha, y la más confiable: se repite decenas de veces.
- **En algunos diarios el número se escribe dos veces por sanción**, antes y después de "RESUELVE" o al principio y al final (05-10-2023, 31-08-2023, 2024). Dos iguales seguidos son **la misma** sanción. Si el segundo **difiere** (a pocos párrafos, antes del "PRIMERO:" y del "Dada en la Sala"), no es otra sanción: es un error (`SANCION_NUMERO`). El 17-10-2024 la D. 1053 dice "1054" adentro; leerlo como una sanción nueva corría todo el Apéndice un lugar.
- Las series D, D S/T y R son **correlativas dentro del período**. Un salto se marca para revisar, porque puede ser legítimo si la sanción salió en otra sesión.

---

## 4. Qué tiene que coincidir con qué

Esta es la parte útil para revisar fidelidad. Cada flecha es un control del módulo.

```
PORTADA ─────────────┬──── fecha ────────── APERTURA (acotación) ───── fecha ──── "Dada en la Sala" (moda)
                     ├──── N° de sesión ──── declaración del presidente (ordinal)
                     ├──── período ───────── declaración del presidente (ordinal)
                     ├──── presentes ─────── quórum declarado ("con la presencia de …")
                     ├──── Presidencia ───── "Sr. Presidente (X)" en todo el debate
                     ├──── asistencia ────── padron_diputados.json (cada banca una vez, nadie de afuera)
                     └──── asistencia ────── cada orador "Sr./Sra. X" (¿está? ¿está presente?)

"Tiene la palabra la diputada X" ────────── la intervención siguiente es "Sra. X"
ÍNDICE (toc 1) ──────────────────────────── puntos del cuerpo
ÍNDICE (toc 3) ──────────────────────────── "EXPTE. D-…" del Boletín, en nivel 3
puntos 1…N ──────────────────────────────── sin huecos ni repetidos, Z2 y Z4 de corrido
"*Ver … en Apéndice" ────────────────────── sanción en Z6 con la misma clave (tipo, número, período)
sanción en Z6 ───────────────────────────── al menos una remisión que la cite
apertura (hora) ─────────────────────────── cierre "Era la hora" (posterior)

INFORME DE SESIÓN (PDF, otra oficina) ─┬─── fila ─── sanción en Z6 (existe, y nada sobra)
                                       ├─── fila ─── "*Ver" en el punto que nombra SU expediente
                                       └─── tema ─── texto sancionado (palabras y naturaleza)
```

---

## 5. Catálogo de controles, con lo que encontraron en el archivo

Gravedad:

- **ERROR**: hay que corregir.
- **REVISAR**: casi siempre es un error, pero tiene excepciones legítimas.
- **AVISO**: problema de formato.

| Código | Gravedad | Regla | En 53 diarios |
|---|---|---|---|
| `FECHA` | ERROR | portada = apertura = "Dada en la Sala" | 3 diarios |
| `NUMERO_SESION` | ERROR | "V Sesión" de la portada = "quinta sesión" de la apertura | 2 |
| `PERIODO` | ERROR | "LIV Período" = "quincuagésimo cuarto" | 2 |
| `QUORUM` | ERROR / REVISAR | quórum > presentes listados → ERROR; quórum < presentes → REVISAR (pueden haber llegado después) | 3 / 15 |
| `ASISTENCIA_FALTA` | ERROR | un diputado en funciones (padrón) no figura ni en Presentes ni en Ausentes | 1 (21-08-2025: UMFURER) |
| `PRESENTE_Y_AUSENTE` | ERROR | nadie figura en las dos listas | 0 (probado con casos fabricados) |
| `DIPUTADO_REPETIDO` | ERROR | nadie figura dos veces en la misma lista (identificado contra el padrón, no por el texto exacto) | 0 |
| `ASISTENCIA_AJENO` | ERROR | todos los listados están en funciones ese día; si el mandato ya venció, lo dice (plantilla vieja) | 0 |
| `ASISTENCIA_NOMBRE` | ERROR / AVISO | apellido mal escrito ("ZALEZAK") → ERROR; nombres incompletos ("RÍOS, Walter") → AVISO | 1 / 1 |
| `ASISTENCIA_FORMATO` | AVISO | en una lista de un nombre por párrafo, el apellido no está en mayúsculas ("petersen, Jorge Rubén"): se lee igual y se avisa | 0 (2 en el diario del 07-12-2016, sumado después) |
| `ASISTENCIA_TOTAL` | AVISO (REVISAR sin padrón) | hay bancas vacantes ese día según el padrón; sin padrón, presentes + ausentes ≠ 40 | 5 (la vacante de 2024) |
| `PRESIDENTE` | REVISAR | quien preside figura entre las autoridades de la portada | 1 |
| `ORADOR_AUSENTE` | ERROR | habla alguien listado como ausente | 4 en 3 diarios |
| `ORADOR_DESCONOCIDO` | REVISAR | el orador no está en la lista (errata o invitado) | 3 |
| `ORADOR_FORMATO` | ERROR | "Sr. Presidente Macias" sin paréntesis | 1 |
| `PALABRA_OTRO` / `_GENERO` | REVISAR | se da la palabra a X y habla Y, o "la diputada" → "Sr." | 2 / 2 |
| `PUNTO_SALTO` / `_REPETIDO` | ERROR | numeración 1…N continua | 25 / 6 |
| `SUBPUNTO_SALTO` | ERROR | I, II, III… sin huecos dentro del punto | 5 (antes 7: dos eran dictámenes del Boletín no detectado) |
| `SUBPUNTO_CONTINUA` | REVISAR | subpunto que sigue la numeración de otro punto | 11 |
| `SEPARADOR` | AVISO | "15 LEY -" / "VI Dictamen" sin guion | 8 |
| `ESTILO` | AVISO | punto o subpunto sin nivel de esquema 1/2: no sale en el índice | 146 en 16 diarios (antes 1.406: contaba el nombre del estilo) |
| `INDICE_FALTA` / `_SOBRA` / `_TITULO` | ERROR | índice automático = encabezados reales | 0 (los 4 con índice están bien) |
| `EXPTE_NIVEL` | REVISAR / AVISO | cada "EXPTE. D-…" del Boletín en nivel 3; AVISO si el nivel está aplicado a mano | 79 en 30 / 42 |
| `EXPTE_INDICE` | REVISAR | expediente en nivel 3 que no está en el índice, o índice que lista uno que no está | 0 |
| `ZONA_CIERRE` / `CIERRE_SIN_HORA` | ERROR | existe "- Era la hora …" | 1 / 2 |
| `HORA_CIERRE` | REVISAR | cierre posterior a la apertura, en formato 24 h | 1 |
| `CIERRE_MULTIPLE` | REVISAR | más de un "Era la hora" (¿cuarto intermedio?) | 7 |
| `VER_SIN_SANCION` | ERROR | la remisión apunta a algo que no está en el Apéndice | 50 en 14 diarios |
| `VER_PERIODO` | ERROR | mismo número, período equivocado (se agrupa) | 5 diarios |
| `VER_TIPO` | ERROR | "Ver Declaración" con un número C.R./R. | 3 |
| `VER_DUPLICADO` | REVISAR | la misma sanción citada dos veces | 37 |
| `VER_ILEGIBLE` | REVISAR | remisión incompleta ("C.R./.22", "26-2026") | 17 |
| `VER_FORMATO` | AVISO | período "2026/2027" en vez de "2026/27" | 11 |
| `SANCION_HUERFANA` | REVISAR | sanción del Apéndice sin ninguna remisión | 103 en 29 diarios |
| `SANCION_NUMERO` | ERROR | los dos números de una misma sanción coinciden | 3 en 2 (11-07-2024, 17-10-2024) |
| `SANCION_REPETIDA` / `_SALTO` | ERROR / REVISAR | series correlativas en el Apéndice | 0 / 8 (la repetida era un `SANCION_NUMERO`) |
| `TEXTO_SANCION` | ERROR / REVISAR | el texto sancionado en Z6 = el texto aconsejado en Z4 (de "PRIMERO:" a "Sala de Comisión"). Similitud menor a 60% → ERROR (es el texto de otra sanción); menor a 90% → REVISAR (puede ser una modificación en particular) | 36 en 21 diarios / 157 en 38 |
| `ZONA_BOLETIN` / `ZONA_SANCIONES` | REVISAR | el diario incluye Boletín y Apéndice | 1 / 2 |

**40 de los 53 diarios archivados tienen al menos un ERROR.** Los controles `INF_*` del cruce
con el Informe de Sesión están en la sección 6.

Las cifras de esta tabla son de la calibración sobre 53 diarios (28-09-2026). El 10-12-2026 se
sumaron 3 diarios (56) y se corrigió el parser para sus formatos (DESARROLLO.md §4): siguen siendo
40 con ERROR. El detalle diario por diario está en
[reportes/errores_diarios.md](reportes/errores_diarios.md).

### Errores reales encontrados (verificados en el documento)

| Diario | Qué dice | Qué debería decir |
|---|---|---|
| 15-06-2023 | Portada: "II Sesión Ordinaria · 01 de junio de 2023" | Sesión del 15 de junio; el presidente abre la **cuarta** |
| 22-06-2023 | Portada: fecha **09-06-2022**, sesión VI | 22-06-2023; el presidente abre la **quinta** |
| 21-05-2026 | Portada: **21 de junio** | 21 de **mayo** (la apertura y las sanciones lo confirman) |
| 21-05-2026 | **132** remisiones "…-2025/26" | El Apéndice numera 2026/27 |
| 28-05-2026 / 14-05-2026 | 31 y 40 remisiones "…-2025/26" | 2026/27: el cambio de período no se actualizó en la plantilla |
| 04-06-2026 | p.977 "Sr. Presidente (**Herrera Ahuad**).- Aprobados." | Preside Macías: resto de la plantilla anterior |
| 27-08-2026 | p.1024 "Sr. Presidente Macias.-" | "Sr. Presidente (Macías).-" |
| 20-08-2026 | "- Era la hora **8** y 54." | 20 y 54 |
| 05-10-2023 | Remite a C.R./D. 891 a 897 | No están en el Apéndice |
| 03-10-2024 | S/T 101 citada en los párrafos 313 **y** 384; "Ley VI – N° 344" y "Ley XVII – N° 344" | Verificar cuál de cada par corresponde |
| 18-09-2025 | Se aprobó el "12.° Encuentro Nacional de **Renault 12**"; la D. 997-2025/26 del Apéndice sanciona el "68.° aniversario del **Superior Tribunal de Justicia**" (similitud 47%) | El texto de la sanción es de otra declaración |
| 25-09-2025 | Varias declaraciones aprobadas "**De Interés Provincial**" figuran en el Apéndice como "**Su beneplácito**" (D. 1061, 1062, 1069) | Cambia la naturaleza de lo sancionado |
| 04-06-2026 | La D. 271-2026/27 sancionada omite "realizado en el Colegio de Abogados de la Provincia de Misiones el 15…" | El texto aprobado |
| 21-09-2023 | "Sra. Fiege **Wuztke**" | FIEGE **WUTZKE** (padrón) |
| 18-06-2026 | Quórum "cuarenta"; la portada lista 38 | Uno de los dos está mal |
| 25-06-2026 (tu VT COMPLETA) | Ley VI-365 en el Apéndice sin ningún "Ver" en el cuerpo; R. 20 citada dos veces (p.245 y p.869) | Revisar el tratamiento de esa ley |
| 21-08-2025 | La asistencia lista 39 | Falta **UMFURER, Nancy Karina**, en funciones desde mayo 2025 |
| 31-10-2024 | "ZALEZAK, Alicia Beatriz" en Presentes | ZALESAK |
| 11-07-2024 | La S/T 56 lleva adentro el número **55** y el texto de la 55 (San José) | El número y el texto de la 56 |
| 17-10-2024 | La D. 1053 se renumera "1054" después de DECLARA | Un solo número por sanción |
| 18-06-2026 | Puntos 44 y 45 = copias de los puntos 34 y 35 (Taekwondo, Juegos Deportivos), con remisión a las D. 344 y 345 | Según el informe de sesión, la 344 es el D-70302/26 (femicidios) y la 345 el D-70276/26 (Educación Vial): faltan esos dos textos aprobados |
| 21-05-2026 | La moción sobre tablas del D-70141/26 remite a la S/T **09** | Según el informe es la S/T **10**; la 09 es el D-70198/26 |
| 15-05-2025 | La D. 143 del Apéndice declara el reconocimiento a la Escuela Especial N.° 52 | Según el informe, la 143 es el D-66695/24 (ex Soldados Bajo Bandera) |
| 04-09-2025 | El Apéndice no trae **ninguna** sobre tablas | El informe registra las S/T 47 a 55 |
| 25-06-2026 / 13-08-2026 | Faltan en el Apéndice la C.R./C. 7 / la C.R./R. 23 | Las registra el informe de sesión |

**El patrón dominante: la plantilla se arrastra de la sesión anterior.** Fecha de portada,
período de las remisiones y presidente que cambió. Por eso los tres controles más rentables son
FECHA, VER_PERIODO y PRESIDENTE.

---

## 6. El Informe de Sesión y el cruce

La Dirección de Asuntos Parlamentarios publica después de cada sesión un **Informe de Sesión**:
un PDF con una tabla, una fila por cada cosa sancionada. Es la lista oficial, hecha por otra
oficina, y por eso sirve de **control externo** del diario.

```
http://www.parlamentario.crm/expedientes/informe_sesiones/402.pdf     (intranet; correlativos)
402 = XV Ordinaria 17-09-2026 · 400 = XIII Ordinaria 03-09-2026 · 380 = X Ordinaria 18-09-2025
```

```
LIV PERÍODO LEGISLATIVO
XV SESIÓN ORDINARIA - DÍA 17 DE SEPTIEMBRE DE 2026
┌──────────────────────────────┬──────────────────────────────────────┬─────────────────────────┐
│ D-71177/26                   │ Declarando su beneplácito por el acto│ C.R./D. S/T. 79-2026/27 │
│ SCHIERSE, GÖORING, NUÑEZ     │ conmemorativo: "Mujeres que hacen    │                         │
│ BLANCA y SOLER               │ historia" …                          │                         │
│ SOBRE TABLAS                 │                                      │                         │
├──────────────────────────────┼──────────────────────────────────────┼─────────────────────────┤
│ D-59246/22 CESINO(MC), …     │ Creando el Programa Provincial de    │ LEY XVII - N.° 219      │
│ D-62241/23 … D-62680/23 …    │ Atención Integral …                  │                         │
├──────────────────────────────┼──────────────────────────────────────┼─────────────────────────┤
│ PUNTOS IV AL VIII DEL PLAN   │ Remitiendo al Archivo …              │ C.R./R. 30-2026/27      │
│ DE LABOR                     │                                      │                         │
└──────────────────────────────┴──────────────────────────────────────┴─────────────────────────┘
```

**Lectura** (`informe_sesion.leer_informe`, con pdfplumber). Trampas medidas:

- **Filas partidas por el salto de página.** La sanción sólo está en la primera parte, y una fila
  nueva empieza siempre con su expediente: lo que empieza con un autor ("FONSECA", "ARNHOLD /
  D-69639/26 …") o no trae tema es continuación de la anterior. Una ley del 18-06-2026 trae 12
  expedientes repartidos en dos páginas.
- **Una cuarta columna vacía** en algunas páginas (04-06-2026): la sanción es la última celda.
- **Expedientes que no son "D-"**: `PE-11282/26` (Poder Ejecutivo), `PP 3005/26` (Parlamento de la
  Mujer), `CO-6470/25`.
- **Autores con saltos de línea** que se pierden al unir: "MÉNDEZ ASÓN / VAIDER" llega como
  "MÉNDEZ ASÓN VAIDER"; "FIEGE / WUTZKE" es un solo apellido. Un segmento que se puede cortar en
  nombres del padrón está bien.
- **La etiqueta SOBRE TABLAS** no aparece nunca en los informes de mayo-junio 2026: su falta sólo
  se marca si el mismo informe la usa en otras filas.

**Cruce** (`informe_sesion.cruzar`). Para cada fila del informe:

1. **La sanción está en el Apéndice**, y al revés: nada del Apéndice falta en el informe.
2. **La remisión "*Ver …" está en el punto que trata ESE expediente.** El bloque de una remisión
   es el último punto o subpunto antes de ella; los expedientes del bloque son los que nombra
   ("MOCIÓN DE SOBRE TABLAS DEL EXPEDIENTE D-70952/26", "ha considerado el Expediente
   D-70350/26"). Es el control más fuerte: detecta textos aprobados pegados en el lugar de otros,
   que `TEXTO_SANCION` ve como "no coinciden" sin poder decir **cuál de los dos lados está mal**.
3. **El tema del informe es lo que dice la sanción**: proporción de sus palabras (sin las vacías)
   que están en el texto sancionado, y la naturaleza de lo declarado (Interés Provincial,
   beneplácito, repudio, reconocimiento, homenaje…). Medido: en las sanciones correctas la
   similitud nunca baja de 82%; el umbral de alerta es 45%.

Cuando falta una remisión, el mensaje trae **el texto exacto a pegar** en el diario:
`falta '*Ver Comunicación C.R./C. 7-2026/27, en Apéndice'`.

| Código | Gravedad | Regla | En 31 sesiones (2.672 sanciones) |
|---|---|---|---|
| `INF_SESION` | ERROR / REVISAR | informe de otra fecha → ERROR y no se cruza nada; otro número o clase de sesión → REVISAR (el día de apertura del período hay Especial e I Ordinaria) | 0 / 2 |
| `INF_SIN_SANCION` | ERROR | el informe registra una sanción que el Apéndice no tiene | 20 en 6 |
| `INF_EXPTE_CRUZADO` | ERROR | la remisión está en el punto de un expediente que **según el informe es de otra sanción**; dice cuál es la remisión correcta | 10 en 9 |
| `INF_NATURALEZA` | ERROR | la declaración sancionada no declara lo mismo que el informe (ninguna naturaleza en común) | 1 |
| `INF_SIN_REMISION` | REVISAR | el expediente se trata en el diario, pero sin su "*Ver" | 23 en 15 |
| `INF_EXPTE_ANIO` | REVISAR | mismo número de expediente, distinto año (D-66325/24 / D-66325/21): errata de uno de los dos | 18 en 6 |
| `INF_EXPTE_DISTINTO` | REVISAR | el punto nombra un expediente que no está en el informe: probable errata del número | 3 |
| `INF_EXPTE_AUSENTE` | REVISAR | el diario remite a la sanción pero nunca nombra su expediente | 3 |
| `INF_TEMA` | REVISAR | el texto sancionado no se parece al tema del informe | 1 |
| `INF_NO_INFORMADA` | REVISAR | sanción del Apéndice que el informe no registra | 1 |
| `INF_ILEGIBLE` | REVISAR | no se pudo leer la sanción de una fila del informe | 3 |
| `INF_TIPO` / `INF_AUTOR` | AVISO | errores **del informe**: SOBRE TABLAS contradictorio; autor mal escrito ("GÖORING", "SOBOCZINKI", "ZALEZAK", "TARTALINO") | 2 / 33 |

El 97% de las sanciones informadas (2.591 de 2.672) coinciden con el diario sin ninguna observación.
`hallazgos_informes_sesion.csv` tiene la corrida completa.

---

## 7. Dónde encajan appV2 y vtV2

| Script | Zona que analiza | Qué compara |
|---|---|---|
| `appV2.py` | **Z5** Boletín (EXPTE. …) | copete vs. proyecto |
| `vtV2.py` | **Z2/Z4** puntos numerados | título del punto vs. dictamen vs. proyecto; tipo de sanción |

Hoy los dos reciben el `.txt` completo y encuentran las entradas con una regex sobre todo el
texto. Con la estructura de arriba se les puede pasar **sólo su zona**:

```python
from estructura_diario import leer_parrafos, parsear

d = parsear(leer_parrafos("DIARIO.docx"))
texto = lambda a, b: "\n".join(p.texto for p in d.parrafos[a:b])

boletin = texto(d.inicio_boletin, d.inicio_sanciones)     # → appV2.process_content
cuerpo  = texto(d.apertura.i, d.inicio_boletin)           # → vtV2.process_content
for p in d.puntos:                                        # o directamente punto por punto
    ...
```

Lo que eso resuelve en `vtV2`, medido sobre el archivo:

- `ENTRY_RE` (`\d{1,5} - …`) exige el guion pegado al número, así que **no ve los puntos "26.- DECLARACIÓN"** de 2023.
  - En el diario del 05-10-2023 encuentra **36 de 164 puntos**.
  - En el del 14-09-2023, 59 de 101, con 5 entradas que no son puntos.
  - En los de 2026 los ve todos.
- `SANCION_PATTERNS['declaracion']` exige `C.R./D.` con punto y un espacio. En el diario del 14-09-2023 **no reconoce 53 de 91 remisiones** ("C.R./D S/T.", "C.R./D.365", "C.R./D-256"). La clave normalizada de la sección 3 (`_clave()`) cubre todas las variantes medidas.
- `has_sanction_reference` dice *si* hay remisión. El control `VER_SIN_SANCION` dice además **si la sanción existe** en el Apéndice.

---

## 8. Lo que el .docx no permite verificar

- **Las páginas del índice**, porque la paginación depende del renderizado de Word.
- **Que lo transcripto sea lo que se dijo**, porque sin el audio no hay contra qué comparar. Sí
  se verifica la coherencia interna: quién tenía la palabra, quién habló y quién estaba presente.
- **Votaciones nominales**, porque el diario sólo registra "resulta afirmativa".
- **El texto de las leyes y los sobre tablas tratados en el debate (Z2).** `TEXTO_SANCION`
  compara sólo lo que tiene dictamen en Z4. El texto de una ley leído por Secretaría en el
  debate y modificado en particular todavía no se cruza con su sanción. Con el informe de sesión
  sí se controla **qué** sanción corresponde a cada sobre tablas y a cada ley (sección 6), y que
  su tema coincida.
- **Que el padrón esté al día.** Las fechas de los reemplazos a mitad de período están inferidas
  de los diarios (sección 10).

---

## 9. El revisor web

`revisor_diario.py` es una app Streamlit que pone todo esto detrás de un botón de subir archivo:

```
pip install -r requirements-revisor.txt       (streamlit, python-docx, pandas, pdfplumber)
streamlit run revisor_diario.py
```

Se sube el diario (.docx) y, opcional, el **informe de sesión**: el PDF, o su número (402) o URL
en la intranet, que se descarga de `parlamentario.crm`. Es lo único que sale de la computadora.

1. **Veredicto**:
   - "NO está listo para la firma — N errores" si hay algún ERROR.
   - "Sin errores bloqueantes — N para revisar" si sólo hay puntos para revisar.
   - "Listo para la firma" si no hay nada.
2. **Ficha de la sesión detectada**: sesión, fecha, período, presentes / quórum, puntos, intervenciones, remisiones y sanciones. Si algún dato no coincide con lo que esperabas, el diario tiene un problema de identidad antes que de contenido.
3. **Hallazgos numerados**, filtrables por gravedad, control y texto. Cada uno trae el párrafo donde está y, desplegado, los dos párrafos de antes y de después.
4. **Asistencia**: el checklist de las bancas. Una fila por diputado en funciones ese día, con ✅ presente, ⬜ ausente, ❌ falta, ⚠️ repetido o ❌ presente y ausente, y cómo figura escrito en la portada. Abajo, los que figuran y no están en funciones.
5. **Informe de sesión**: una fila por sanción informada, con su expediente, su tema, dónde está en el Apéndice, dónde está su remisión, en qué punto del diario, la similitud del tema y las observaciones.
6. **Estructura detectada**: el árbol de puntos y subpuntos (y si entran al índice), los oradores, los expedientes del Boletín con su nivel, y el Apéndice.
7. **Descargas**:
   - Los hallazgos en CSV, con `;` y BOM para Excel. Con informe, también el cruce fila por fila.
   - **El mismo diario con cada hallazgo como comentario de Word** en el párrafo correspondiente, incluidos los del cruce con el informe. El texto no se toca; se abre en Word y se resuelve comentario por comentario.

El diario no sale de la computadora.

La misma revisión sin la web:

```
python estructura_diario.py "DIARIO.docx" --anotar      # escribe DIARIO_REVISADO.docx
```

`hallazgos_50_diarios.csv` tiene la corrida sobre el archivo (desde el 10-12-2026, 56 diarios; el
nombre quedó) y `hallazgos_informes_sesion.csv` la del cruce con 31 informes: útiles para calibrar
umbrales o para ver ejemplos reales de cada control.

---

## 10. El padrón (`padron_diputados.json`)

Una fila por **mandato**, no por persona ni por período:

```json
{"apellido": "TARTAGLINO", "nombres": "Lilian Catalina", "desde": "2024-08-29", "hasta": null}
{"apellido": "ROJAS",      "nombres": "Silvia Araceli",  "desde": "2021-12-10", "hasta": "2024-08-28"}
```

`desde` y `hasta` son inclusivos; `hasta: null` = sigue en funciones. El control toma a quienes
estaban en funciones **el día de la sesión** (la fecha de "Dada en la Sala", o la de la apertura),
así que un diario viejo se controla con el padrón de su época y una plantilla arrastrada de otro
período salta como `ASISTENCIA_AJENO` con la fecha de fin del mandato.

Se armó el 28-09-2026 con las portadas de los 53 diarios: 83 mandatos, 40 en funciones hoy.
La Cámara renueva la mitad el 10 de diciembre de los años impares. **Las fechas de los reemplazos
a mitad de período están inferidas entre dos sesiones** y conviene corregirlas con la resolución
de incorporación:

| Sale | Entra | Inferido entre |
|---|---|---|
| ROJAS, Silvia Araceli | TARTAGLINO, Lilian Catalina | 22-08-2024 y 29-08-2024 |
| KICZKA, Germán | (vacante) → UMFURER, Nancy Karina | 12-09-2024 y 26-09-2024 / 29-01-2025 y 08-05-2025 |
| FIEGE WUTZKE, Karen Victoria | MELA, Paulino Javier | 29-01-2025 y 08-05-2025 |
| PUERTA, Pedro Ramón | AHUMADA, Juan Alberto | 28-08-2025 y 04-09-2025 |

Los `desde` de 2021-12-10 son una suposición: el archivo empieza en mayo de 2023.

**Cuando cambie la composición:** poner `hasta` al que sale y agregar una fila al que entra. Si
el archivo no está, los controles `ASISTENCIA_*` no corren y queda sólo la suma de 40.
