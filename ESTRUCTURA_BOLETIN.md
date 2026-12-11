# Estructura lógica del Boletín de Asuntos Entrados

Referencia del revisor del Boletín de Asuntos Entrados (BAE): **qué partes tiene, cómo se reconocen
y qué se controla**. Es el segundo tipo de documento del revisor de documentación legislativa
(DESARROLLO.md §5b), después del diario.

Todo está **medido sobre 88 Boletines**:
- 34 .docx sueltos de 2025-2026, tomados de Z:, sin duplicados;
- la zona del Boletín de 54 diarios de 2023-2026: el diario trae el Boletín adentro como zona Z5.

En total son 9.123 proyectos y 5.715 dictámenes.

| Archivo | Qué hace |
|---|---|
| `revisor/documentos/boletin.py` | Lee el Boletín (suelto o dentro de un diario), lo parsea y corre los controles |
| `herramientas/calibrar_boletines.py` | Corrida de calibración sobre todo el corpus → `hallazgos_boletines.csv` |
| `herramientas/armar_corpus.py --tipo bae` | Arma o actualiza `corpus/bae/` desde Z: (sin duplicados, con nombres neutros) |

```
python -m revisor "BAE 17-09-26.docx"                   # detecta que es un Boletín y lo revisa
python -m revisor "DIARIO.docx" --tipo boletin          # el Boletín que trae adentro un diario
python herramientas/calibrar_boletines.py               # corrida de calibración
```

---

## 1. Mapa del documento

El Boletín se arma en .docx **sobre la misma plantilla del diario** (arriba queda una portada de
relleno, "Diario de la -- Sesión Ordinaria", que no se revisa) y después se copia tal cual como zona
Z5 del diario.

```
XV SESIÓN ORDINARIA - LIV PERÍODO LEGISLATIVO - XVII REUNIÓN - DIA: 17-09-2026     (nivel 1, desde 2025)
BOLETÍN DE ASUNTOS ENTRADOS N° 15                                                  (nivel 1 o 2)
├── COMUNICACIONES OFICIALES A SUS ANTECEDENTES / A SECRETARÍA / A COMISIÓN        (secciones, nivel 2)
├── DESPACHO DE COMISIÓN ORDEN DEL DIA Nº 15-26/27
│     I- Dictamen de la Comisión de …, en el proyecto del diputado …               (nivel 3)
├── PROYECTOS DE LEY · PROYECTOS DE COMUNICACIÓN · PROYECTOS DE DECLARACIÓN · (DE RESOLUCIÓN)
│     EXPTE. D-71045/26.- PROYECTO DE LEY De la diputada …, proponiendo …          copete (nivel 3)
│     PROYECTO DE LEY                                                              encabezado
│     LA CÁMARA DE REPRESENTANTES DE LA PROVINCIA / SANCIONA CON FUERZA DE / LEY   fórmula
│     ARTÍCULO 1.- … ARTÍCULO 7.- Comuníquese al Poder Ejecutivo.                  articulado
│     Dip. Mendez Ason, Maria del Carmen                                           firma
│     FUNDAMENTOS …  Acompañantes: Dip. …
└── INCORPORADOS                                                                   (cualquier tipo)
```

**El número del Boletín es el de la sesión ordinaria**: la I Ordinaria lleva el N° 1 y la XV, el
N° 15. En los 36 Boletines que traen el encabezado de la sesión no hay ninguna excepción.

---

## 2. Cómo se reconoce cada parte

Como en el diario, **la estructura se lee del texto**. Los niveles de encabezado ayudan a medir, pero
no se exigen.

- **Título**: "BOLETÍN DE ASUNTOS ENTRADOS N° …". Es el primero **con número**. En las reuniones de
  la Comisión Legislativa Permanente hay antes un punto del debate que empieza igual ("BOLETÍN DE
  ASUNTOS ENTRADOS Y CUMPLIMIENTO DEL OBJETIVO DE LA SESIÓN", 14-11-2024).
- **Encabezado de la sesión**: "XV SESIÓN ORDINARIA - LIV PERÍODO LEGISLATIVO - XVII REUNIÓN - DIA:
  17-09-2026". Tiene variantes: "ISESIÓN" pegado, guion largo, "DÍA", sin número de sesión, pegado
  al título. Los Boletines dentro de los diarios y los de antes de 2025 no lo traen.
- **Secciones**: comunicaciones oficiales (a sus antecedentes, a secretaría, a comisión), despacho de
  comisión, peticiones, proyectos de cada tipo e incorporados. Las de proyectos van en plural, en
  **singular** ("PROYECTO DE DECLARACIÓN": 1.271 veces en el corpus) o como "DECLARACIONES".
  - **Regla:** un encabezado de sección va seguido de un expediente. El singular "PROYECTO DE X" que
    no lo está es el encabezado de un proyecto.
- **Copete**: "EXPTE. D-71045/26.- PROYECTO DE LEY De …". Después del número va "." (6.398 veces),
  ".-" (1.817) o nada (941). En 179 proyectos no se lee el tipo: "PROYECTO DECLARACIÓN" sin "DE", o
  copetes sin "PROYECTO DE".
- **Tipo del proyecto**: lo dicen tres cosas, el copete, el encabezado y la fórmula. Coinciden en
  8.833 de 8.862 proyectos (99,7%).

  | Tipo | Proyectos | Fórmula |
  |---|---:|---|
  | Declaración | 6.907 | "DECLARA" (y PRIMERO:, SEGUNDO:…) |
  | Ley | 1.294 | "SANCIONA CON FUERZA DE / LEY" (y ARTÍCULO 1.-, 2.-…) |
  | Comunicación | 709 | "COMUNICA / QUE VERÍA CON AGRADO:" |
  | Resolución | 34 | "RESUELVE" |

- **Articulado**: "ARTÍCULO N.-" en 1.284 de las 1.294 leyes. Las declaraciones usan PRIMERO/SEGUNDO.
  Trampas medidas:
  - artículos **citados** de otra ley ("Modifícase el artículo 185…" y en el párrafo siguiente
    "Artículo 185.- …"): un número lejano no cuenta;
  - "ARTÍCULO 19 BIS / TER / QUATER": no son repeticiones;
  - **después del artículo de forma** ("ARTÍCULO 3.- Comuníquese al Poder Ejecutivo") puede venir
    transcripta la ley a la que se adhiere, con su propio 1, 2, 3 (15-06-2023). Tiene que **empezar**
    con "Comuníquese / De forma / Regístrese": un artículo que menciona "Regístrese" en el medio no
    cierra el articulado (D-68217/25).
- **Despacho de comisión**: dictámenes en romanos ("XIV- Dictamen…"). También aparecen sin guion
  ("XLI Dictamen", 31-10-2024) y pegados ("XXVIIIDictamen", 14-05-2026). En 2023-2024 la mayoría va
  sin guion: es la forma de esa época.
- **Detección del tipo**:
  - el título pesa 0,4 y las secciones, hasta 0,3; los copetes y la fórmula suman el resto. Así
    también se reconocen los Boletines **parciales** sin proyectos (sólo comunicaciones y despacho),
    que hay en Z:;
  - un Boletín suelto nunca trae la apertura de la sesión con su fecha en palabras, el "Era la hora"
    ni el debate. Si los trae, es un diario (que tiene el Boletín adentro);
  - un fundamento que empieza "En Posadas específicamente, …" no es la apertura (21-08-2025).

---

## 3. Catálogo de controles

| Código | Gravedad | Regla | En 88 Boletines |
|---|---|---|---|
| `BAE_TIPO_COPETE` | ERROR | el copete dice un tipo y el proyecto es de otro (su encabezado y su fórmula coinciden entre sí) | 29 en 14 |
| `BAE_EXPTE_REPETIDO` | ERROR | el mismo expediente dos veces. El mensaje distingue "el mismo proyecto pegado dos veces" de "**dos proyectos distintos con el mismo número**" (similitud de los copetes < 0,6) | 7 en 7 |
| `BAE_DICTAMEN_NUMERO` | ERROR | un dictamen rompe la serie y el siguiente la continúa ("LXXIII, XXIV, LXXV"): es una errata y el mensaje dice cuál va | 3 en 3 |
| `BAE_DICTAMEN_REPETIDO` | ERROR | un número de dictamen dos veces | 3 en 3 |
| `BAE_DICTAMEN_SALTO` | ERROR | la serie de dictámenes salta un número | 0 |
| `BAE_TIPO_CUERPO` | REVISAR | el encabezado ("PROYECTO DE LEY") y la fórmula ("DECLARA") son de tipos distintos | 2 en 2 |
| `BAE_SECCION` | REVISAR | un proyecto en la sección de otro tipo (INCORPORADOS admite cualquiera) | 4 en 4 |
| `BAE_ARTICULO_SALTO` | REVISAR | el articulado salta un número o repite uno | 85 en 39 |
| `BAE_NUMERO_SESION` | REVISAR | el número del Boletín no es el de la sesión ordinaria | 0 |
| `BAE_TITULO` | REVISAR | falta el título o su número | 3 en 3 |
| `BAE_COPETE_FORMATO` | AVISO | copete sin "PROYECTO DE …" o "PROYECTO DECLARACIÓN" sin "DE". Si es la forma de todo el Boletín, un solo aviso | 63 en 16 |
| `BAE_DICTAMEN_FORMATO` | AVISO | dictamen sin guion. Si es la forma de todo el Boletín, un solo aviso | 94 en 45 |
| `BAE_ARTICULO_FORMATO` | AVISO | "ARTUCULO 7", "ARTÍCULO O1" (con la letra O) | 5 en 5 |

**Los 42 ERROR de la corrida se revisaron a mano en los documentos: los 42 son errores reales.**
Algunos se repiten porque el mismo Boletín está suelto y dentro de su diario. Una muestra de los
`BAE_ARTICULO_SALTO` dio 5 reales de 6, y el falso (una adhesión) se corrigió.

Un control que **se descartó** después de medir: el número del Orden del Día igual al del Boletín. En
octubre de 2024 va corrido en uno durante cinco sesiones seguidas: es un desfase de la numeración,
no una errata.

### Errores reales encontrados (verificados en el documento)

| Boletín | Qué dice | Qué es |
|---|---|---|
| 27-08-2026 (suelto y diario) | Ocho copetes "PROYECTO DE DECLARACIÓN", entre ellos el D-70893/26, "…proponiendo sustituir el Artículo 4 de la Ley VIII – N.º 103" | Son proyectos de ley: encabezado, fórmula y articulado de ley |
| 03-09-2026 | D-70956/26, D-71017/26 y D-70976/26 como "PROYECTO DE DECLARACIÓN" | Proyectos de ley ("Créase un Juzgado de Instrucción…") |
| 28-08-2025 | D-68582/25 y D-68583/25 como "PROYECTO DE LEY … para que el Poder Ejecutivo…" | Proyectos de comunicación |
| 28-05-2026 | **D-70216/26** en una declaración de Lemes y en una ley de Ríos | Dos proyectos distintos con el mismo número: uno de los dos está mal |
| 03-07-2025, 08-05-2025, 11-09-2025, 01-06-2023 | El mismo proyecto pegado dos veces | Sobra una copia |
| 04-09-2025 | D-68812/25 en Proyectos de Comunicación y otra vez en Incorporados | Duplicado |
| 26-06-2025 | Dictámenes "CCXIII, CCXIV, CCXIV, CCXVI" | El segundo CCXIV es el CCXV |
| 02-10-2025 | Dictámenes "LXXIII, XXIV, LXXV" | XXIV es LXXIV |
| 07-05-2026, 22-08-2024 | Dictamen VII / LVIII dos veces | Repetido |
| 02-10-2025 | "ARTICULO 7.- Beneficiarios" y "ARTÍCULO 7.- La Casa del Artista…" (D-69134/25) | Dos artículos 7 |
| 07-09-2023 | "ARTUCULO 7" | Errata (además, el revisor viejo lo leía como "falta el 7") |
| 09-10-2025 | "ARTÍCULO O1", con la letra O (D-69200/25) | Errata |

---

## 4. Lo que todavía no se controla

Ordenado por lo que más rinde:

1. **Cruce Boletín suelto ↔ zona del Boletín del diario** de la misma sesión: los mismos expedientes,
   en el mismo orden. Hay pares en el corpus (2025-2026).
2. **Copete ↔ contenido del proyecto**: que el objeto del copete ("proponiendo crear el Programa…")
   sea el del articulado. La herramienta anterior `app.py` lo intentó con raíces de palabras; hay que
   recalibrarlo con este corpus.
3. **Autores**: los del copete ("De la diputada Méndez Asón y otros") contra la firma ("Dip. Mendez
   Ason, Maria del Carmen") y contra el padrón del día. Hay 180 proyectos sin firma "Dip." y 107 sin
   FUNDAMENTOS: hay que medir si son errores o formas legítimas.
4. **Destino de cada comunicación oficial** ("A LA COMISIÓN …"): que la comisión exista.
5. **Año del expediente** contra la fecha de la sesión. Los incorporados pueden ser de años
   anteriores: hay que medirlo antes de controlar.
6. **Boletines en PDF** (138 publicados, en LEGIS-AI): el PDF corta los párrafos por línea, así que
   hay que unir líneas antes de parsear.

---

## 5. Cómo calibrar

```
python herramientas\armar_corpus.py --tipo bae        # suma a corpus/bae/ los Boletines nuevos de Z:
python herramientas\calibrar_boletines.py --csv %TEMP%\bae.csv
python herramientas\comparar_corridas.py hallazgos_boletines.csv %TEMP%\bae.csv
```

`calibrar_boletines.py` también verifica la detección del tipo: cada Boletín suelto como "boletin" y
cada diario como "diario". Hoy no hay ninguna confusión entre los 90 documentos.

`corpus/` no se versiona (son documentos de la Cámara y el repositorio es público).
`corpus/bae/ORIGEN.csv` guarda, sólo en esta computadora, de qué archivo de Z: salió cada Boletín.
Los nombres originales llevan el nombre de quien los armó y no van a la corrida de referencia.
