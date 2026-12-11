# Revisor del Diario de Sesión — guía para quien lo retome

Para revisar, mantener o ampliar el revisor. **Qué** controla y **con qué reglas** está en
[ESTRUCTURA_DIARIO.md](ESTRUCTURA_DIARIO.md); acá está **cómo está hecho, por qué así, cómo
se prueba y qué falta**. Los cambios, fechados, en [CAMBIOS.md](CAMBIOS.md).

---

## 1. Dónde vive

| Copia | Ruta | Para qué |
|---|---|---|
| **De trabajo** | `C:\Users\PC\Desktop\automatizacion diario de sesion\automatizacion python\` | Acá se edita y se corre. **No es un repositorio git.** |
| Respaldo en LEGIS-AI | `LEGIS-AI\docs\revisor-diario\` | Documentación y una foto del código fuente. Ver su `LEEME.md`. |

Sin git, la única protección contra un cambio que rompe algo es `herramientas/probar.py` más la
comparación de corridas (sección 6). Antes de un cambio grande, copiar los `.py` aparte.

El corpus con que se calibró:

| Qué | Dónde |
|---|---|
| 56 diarios (.docx): los 53 de la calibración (may-2023 a sep-2026) y 3 sumados en oct-nov 2026 (§6) | `C:\Users\PC\Documents\LEGIS-AI\diarios\` · copia verificada en `respaldo\diarios\` (fuera de git) |
| 38 informes de sesión (PDF, n.° 365 a 402) | `herramientas\informes\` (caché; se rebajan de la intranet) |

---

## 2. Mapa de archivos

| Archivo | Qué es | Depende de |
|---|---|---|
| `revisor/nucleo/lectura.py` | `Parrafo`; lectura de .docx (con reparación de imágenes dañadas y nivel de esquema efectivo), .txt (UTF-8 o Windows-1252) y .pdf (línea a línea, con página); `leer_documento` elige por extensión | python-docx, pdfplumber (sólo PDF) |
| `revisor/nucleo/texto.py` | `norm`, `sin_acentos`, romanos, cardinales y ordinales en palabras, meses | — |
| `revisor/nucleo/claves.py` | Expediente canónico (`expte`, `RE_EXPEDIENTE`) y clave de sanción (`_clave`/`clave_sancion`, `_fmt`/`texto_clave`) | — |
| `revisor/nucleo/padron.py` | `Mandato`, `cargar_padron`, `en_funciones`, `_identificar` (homónimos, nombres incompletos, erratas) | `padron_diputados.json` |
| `revisor/nucleo/hallazgos.py` | `Hallazgo`, gravedades, orden e íconos | — |
| `revisor/nucleo/word.py` | `anotar_docx`: copia del .docx con un comentario por párrafo con hallazgo | python-docx |
| `revisor/registro.py` | `TipoDocumento` (contrato de un tipo), `Revision`, `registrar`, `tipos`, `obtener`, `detectar` | — |
| `revisor/documentos/diario.py` | Parser de zonas del diario, asistencia, sus 48 controles, catálogo, CLI; se registra como tipo `diario` | núcleo |
| `revisor/documentos/informe_sesion.py` | Lectura del Informe de Sesión (PDF) y cruce con el diario | diario, pdfplumber (sólo al leer un PDF) |
| `revisor/documentos/boletin.py` | Boletín de Asuntos Entrados, suelto o dentro de un diario: secciones, copetes, proyectos, dictámenes, 13 controles; se registra como tipo `boletin`. Reglas en ESTRUCTURA_BOLETIN.md | núcleo, diario (patrones de apertura y Apéndice) |
| `herramientas/calibrar_boletines.py` | Corrida del revisor del Boletín sobre `corpus/bae/` y la zona del Boletín de los diarios, y verificación de la detección del tipo → `hallazgos_boletines.csv` | corpus |
| `herramientas/armar_corpus.py` | Arma o actualiza `corpus/<tipo>/` (`--tipo bae` o `vt`) desde Z:, sin duplicados, confirmando el tipo por el contenido y con nombres neutros (`ORIGEN.csv` local) | Z: |
| `hallazgos_boletines.csv` | Corrida de referencia del Boletín | — |
| `revisor/documentos/vt.py` | Versión taquigráfica: reusa el parser y los controles del diario que aplican al debate, suma puntos con marca y dictámenes, y `cruzar_con_diario`. Se registra como tipo `vt`. Reglas en ESTRUCTURA_VT.md | diario, boletin (dictámenes) |
| `herramientas/calibrar_vt.py` | Corrida de la versión taquigráfica y de su cruce con los diarios de la misma fecha, y verificación de la detección en los tres corpus → `hallazgos_vt.csv` | corpus |
| `hallazgos_vt.csv` | Corrida de referencia de la versión taquigráfica (columna `cruce_con`: el diario cruzado) | — |
| `revisor/__main__.py` | `python -m revisor`: detecta el tipo de cada documento y lo revisa | registro |
| `estructura_diario.py`, `informe_sesion.py` | **Alias** de los dos módulos de arriba (vía `sys.modules`), para que la web, las herramientas, las pruebas y los comandos de siempre sigan funcionando | revisor |
| `revisor_diario.py` | La web (Streamlit) | los dos alias, pandas |
| `padron_diputados.json` | Mandatos de los diputados (desde/hasta). **Fuente curada a mano** | — |
| `requirements-revisor.txt` | streamlit, python-docx, pandas, pdfplumber | — |
| `ESTRUCTURA_DIARIO.md` | Reglas: zonas, patrones, controles, cifras medidas, errores reales | — |
| `hallazgos_50_diarios.csv` | Corrida de referencia sobre los 56 diarios del corpus (el nombre quedó de cuando eran 50) | — |
| `hallazgos_informes_sesion.csv` | Corrida de referencia del cruce con 31 informes | — |
| `hallazgos_informes_sesion.resumen.csv` | Resumen por informe de esa corrida (lo escribe `calibrar_informes.py`): sanciones, coincidencias, informes sin cruzar y por qué | — |
| `herramientas/probar.py` | Pruebas de humo (asistencia fabricada, lectura del informe 402, web completa) | corpus + intranet o caché |
| `herramientas/calibrar_informes.py` | Baja informes, los cruza con sus diarios por fecha, escribe la corrida | corpus |
| `herramientas/comparar_corridas.py` | Diferencias entre dos corridas CSV, hallazgo por hallazgo | — |
| `herramientas/reporte_errores.py` | Escribe `reportes/errores_diarios.md`: los errores de cada diario, por fecha, desde las dos corridas de referencia. Define `DEL_INFORME`: los hallazgos del cruce que son errores del propio informe, no del diario | corpus (fecha y nombre de cada sesión) |
| `herramientas/reporte_informes.py` | Escribe `reportes/errores_informes.md`: el cruce de cada informe, los informes sin cruzar y la lista de errores de los informes para Asuntos Parlamentarios | las dos corridas de informes |
| `herramientas/proponer_padron.py` | Propone el padrón desde las portadas y lo compara con el actual (no lo sobrescribe) | corpus |
| `app.py`, `appV2.py`, `vt.py`, `vtV2.py` | Scripts anteriores (copete vs proyecto, título vs dictamen). No se tocaron. Ver ESTRUCTURA_DIARIO.md §7 | — |

---

## 3. Cómo fluye

```
.docx ──leer_parrafos──▶ [Parrafo(i, estilo, texto, esquema)]      sólo párrafos NO vacíos
          │
          └──parsear──▶ Diario
                         ├─ indice            (toc 1/2/3; se EXCLUYE del resto del parseo)
                         ├─ apertura          ("- En Posadas, a los … días …")
                         ├─ portada           (hasta la apertura; lista de asistencia)
                         ├─ inicio_boletin / inicio_sanciones / fin_debate
                         ├─ puntos → subpuntos, intervenciones   (apertura → Boletín)
                         ├─ referencias "*Ver"                    (apertura → Sanciones)
                         ├─ sanciones                             (Sanciones → fin)
                         └─ expedientes_bae                       (Boletín → Sanciones)

Diario ──controlar(d, padron)──▶ [Hallazgo(codigo, gravedad, parrafo, mensaje)]
          ├─ asistencia(d, padron) ──▶ Asistencia(filas por banca, ajenos, erratas)
          ├─ _controlar_expedientes_bae(d)
          └─ _controlar_textos(d)        (Z4 aconsejado vs Z6 sancionado)

PDF/número/URL ──obtener_pdf──▶ bytes ──leer_informe──▶ Informe(filas)
Diario + Informe ──cruzar──▶ ([Hallazgo INF_*], [Cruce por fila])

revisor_diario.py: analizar() = parsear + controlar + cruzar (cacheado por bytes del diario y del PDF)
anotar_docx(origen, hallazgos) ──▶ .docx con un comentario de Word por párrafo con hallazgo
```

### Invariantes que conviene no romper

- **El código se edita en `revisor/`**, no en `estructura_diario.py` ni en `informe_sesion.py` de la
  raíz: esos dos son alias (`sys.modules`) de `revisor/documentos/diario.py` y
  `revisor/documentos/informe_sesion.py`. Lo que sirve para más de un tipo de documento va en
  `revisor/nucleo/`; lo propio de un tipo, en su módulo de `revisor/documentos/`.
- **`Parrafo.i` es el índice entre los párrafos no vacíos**, y es el que se reporta y el que
  usa `anotar_docx` para ubicar el comentario (recorre igual: `p.text.strip()` no vacío).
- **`Parrafo.i` no es la posición en la lista cuando se filtra.** `parsear` trabaja sin el índice
  automático (`ps`), pero `d.parrafos` es la lista completa (`todos`), donde `d.parrafos[i].i == i`.
  Cortar `ps[:fin]` con un `fin` que es un `Parrafo.i` fue el bug de los 42 presentes: siempre
  filtrar por `p.i < fin`.
- **Clave de una sanción**: `("D"|"R"|"C"|"C.L.P.R", "S/T"|"", número, "2026/27")` o `("LEY", "VIII", 121)`.
  `C.L.P.R` es una resolución de la Comisión Legislativa Permanente (`C.R./C.L.P.R. 01-2024/25`).
  Remisiones, Apéndice e informe se comparan por esta clave (`_clave()`), nunca por texto.
- **Expediente canónico**: `"D-70923/26"` (`expte()`), sin ceros a la izquierda en el número.
- **`d.fecha_sesion()`** decide qué padrón aplica y con qué informe se empareja: moda de "Dada en
  la Sala", si no la apertura, si no la portada.
- **Gravedades**: ERROR = hay que corregir; REVISAR = casi siempre error, con excepciones
  legítimas; AVISO = formato, o error de **otro** documento (el informe). El veredicto de la web
  depende sólo de ERROR y REVISAR.

---

## 4. Decisiones y por qué

Cada una salió de medir el corpus. Antes de cambiarlas, volver a medir.

| Decisión | Por qué (evidencia) |
|---|---|
| La estructura se reconoce por la **forma del texto**, no por el estilo | 34 de 50 diarios tienen encabezados escritos sin estilo; uno no tiene ningún Título 1 |
| Lo que decide si algo "sale en el índice" es el **nivel de esquema** (`w:outlineLvl` directo → estilo → estilos base), no el nombre del estilo | 15-06-2023: 82 de 83 expedientes del Boletín en "Normal" con nivel 3 a mano. El aviso `ESTILO` bajó de 1.406 a 146 al medirlo así |
| El índice automático se **excluye** antes de buscar zonas | Repite "SANCIONES", "BOLETÍN…" y todos los puntos |
| La lista de asistencia termina en el **primer párrafo que no es lista de personas** (≥60% cubierto por "APELLIDO, Nombres") | Leer hasta la apertura metía "ELA, Esclerosis Lateral Amiotrófica" del debate |
| El padrón es **por mandato con fechas**, no una lista de 40 | Hubo reemplazos a mitad de período y una vacante (39 bancas, sep-2024 a may-2025). Un diario viejo se controla con el padrón de su día |
| Una persona de la portada se identifica por **apellido + al menos un nombre**; si no, por similitud ≥ 0,85 (errata) | Tres Núñez en funciones a la vez; "RÍOS, Walter" por "Walter Roque"; "ZALEZAK" |
| **Comisión Legislativa Permanente**: no se exigen las 40 bancas | Sesiona en receso con 7-10 miembros (29-01-2025, 07-01-2026) |
| `EXPTE_NIVEL`: una alerta **por expediente** si el diario sigue la convención (mayoría en nivel 3 o con índice); **una sola** si no | Sin eso, un diario de 2023 da 800 alertas iguales |
| Número repetido **distinto** dentro de la misma sanción (≤5 párrafos, antes del "PRIMERO:" y del "Dada") = error, no sanción nueva | 17-10-2024: leerlo como sanción nueva corría todo el Apéndice un lugar y generaba falsos `TEXTO_SANCION` |
| Título del Boletín hasta **160** caracteres | Desde ago-2026 trae la sesión (≈95); con 80 no se detectaba |
| El informe se empareja con el diario **por fecha**; si la fecha no coincide, no se cruza nada | Con el informe equivocado todo sería ruido |
| **Fila nueva del informe = empieza con su expediente** y trae sanción; lo demás continúa la anterior | Filas partidas por página que empiezan con un autor, o con más expedientes y sin tema |
| `INF_EXPTE_CRUZADO` es ERROR **sólo con prueba**: el expediente del punto pertenece a **otra** fila del informe. Si no, `INF_EXPTE_DISTINTO` (REVISAR) | "D-64186/24" frente a "D-67186/25": errata de un dígito, no remisión cruzada |
| Mismo número de expediente y otro año → `INF_EXPTE_ANIO` | Casi siempre errata del informe o del diario |
| La falta de "SOBRE TABLAS" en el informe sólo se marca si el informe usa la etiqueta en otras filas | Los informes de may-jun 2026 no la ponen nunca |
| Naturaleza de la declaración = **conjunto** tomado del encabezado de la frase; alerta sólo si no comparten ninguna | "beneplácito y reconocimiento" frente a "reconocimiento" está bien |
| Umbral de tema `INF_TEMA` = 45% de palabras del informe presentes en la sanción | En las sanciones correctas el mínimo medido es 82% |
| Autores del informe: un segmento que se puede cortar en nombres del padrón está bien | Los saltos de línea se pierden ("MÉNDEZ ASÓN VAIDER"); "FIEGE / WUTZKE" es un apellido |
| En una lista de asistencia de **un nombre por párrafo**, un apellido mal escrito no corta la lista: se lee y se avisa (`ASISTENCIA_FORMATO`). Sólo en ese formato: en el de un párrafo con todos los nombres, el corte sigue igual | 07-12-2016: `petersen, Jorge Rubén` cortaba la lista y se leían 26 de 40; daba un `QUORUM` ERROR falso y 15 `ORADOR_DESCONOCIDO` de más |
| El Boletín empieza **después del cierre**: un encabezado "BOLETÍN DE ASUNTOS ENTRADOS…" seguido de un "Era la hora" es un punto del debate | Comisión Permanente, 14-11-2024: "BOLETÍN DE ASUNTOS ENTRADOS Y CUMPLIMIENTO DEL OBJETIVO DE LA SESIÓN" dejaba el cierre afuera (`ZONA_CIERRE` falso) |
| `C.R./C.L.P.R.` es un tipo de sanción propio (resolución de la Comisión Permanente), no se lee como C.R./R. | 29-01-2025: no se leía la sanción del Apéndice ni su remisión (`VER_ILEGIBLE` falso). Como C.R./R. chocaría con la Resolución 1 de la Cámara del mismo período |
| Nombrar a la Comisión Permanente en un **sumario** ("…Pág. 38") no hace que la sesión sea de la Comisión | 07-12-2016: la "Integración Comisión Legislativa Permanente" del sumario la hacía pasar por sesión de la Comisión |

---

## 5. Cómo agregar un control

1. **Medir primero.** Escribir el chequeo como script suelto sobre el corpus y mirar cuántos
   dispara y en qué diarios. Si da cientos, casi seguro es la regla la que está mal.
2. **Código.** En `controlar()` (o en una función `_controlar_x(d)` que devuelva hallazgos y se
   sume con `H += …`, como `_controlar_expedientes_bae`). Para el informe, en `cruzar()`.
   El mensaje nombra **qué** y **dónde**: "FONSECA, Francisco: en funciones el … y no figura…",
   no "faltan 2". Si hay una corrección posible, el mensaje la trae (ver `remision()`).
3. **Párrafo.** Pasar el `Parrafo.i` donde se corrige: con él se ubica el comentario de Word.
4. **Catálogo.** Agregar el código a `CATALOGO` (en `revisor/documentos/diario.py` o
   `informe_sesion.py`): la web lo muestra en la barra lateral y en el detalle.
5. **Documentar.** Fila en la tabla de ESTRUCTURA_DIARIO.md §5 (o §6), con la cifra medida.
6. **Calibrar y probar** (sección 6). Revisar a mano **todos** los ERROR nuevos en el documento.
7. **Anotar** en CAMBIOS.md.

Si el control depende de un dato nuevo del documento, agregarlo al modelo (`Diario`, `Sancion`…)
con un campo con valor por defecto, para no romper a quien construye esos objetos.

---

## 5b. Cómo agregar un tipo de documento

Los ejemplos hechos son el Boletín (`boletin.py`, ESTRUCTURA_BOLETIN.md, `calibrar_boletines.py`,
sección 6 de `probar.py`) y la versión taquigráfica (`vt.py`, ESTRUCTURA_VT.md, `calibrar_vt.py`,
sección 7), que muestra cómo **reutilizar el parser y los controles de otro tipo** (los del diario que
aplican al debate) y cómo hacer un **cruce entre documentos** (`cruzar_con_diario`). El revisor de
documentación legislativa suma los tipos de a uno, calibrados como el diario: Boletín de Asuntos
Entrados (hecho), versión taquigráfica (hecha), dictámenes, leyes y
plan de labor. Para cada uno:

1. **Juntar el corpus y medir.** Documentos reales del tipo (ver dónde están en
   ESTRUCTURA_DIARIO.md y en la memoria del proyecto). Leerlos con
   `revisor.nucleo.lectura.leer_documento` y medir con scripts sueltos: partes, patrones, qué
   varía entre épocas. Las reglas se escriben con esas cifras, como en ESTRUCTURA_DIARIO.md.
2. **Escribir `revisor/documentos/<tipo>.py`** con:
   - un modelo (dataclasses) y `parsear(parrafos)`;
   - `controlar(documento) -> list[Hallazgo]` y su `CATALOGO`;
   - `reconocer(parrafos) -> float` (0 a 1) con señales del **texto**, nunca del nombre del archivo.
     Tiene que dar puntaje bajo con los otros tipos: probarlo contra el corpus de todos;
   - `revisar(parrafos) -> registro.Revision`, y al final
     `TIPO = registro.registrar(registro.TipoDocumento("<tipo>", "<Nombre>", reconocer, revisar, CATALOGO))`.
3. **Usar el núcleo**, no copiarlo: expedientes y sanciones por sus claves (`nucleo/claves.py`),
   personas contra el padrón (`nucleo/padron.py`), texto normalizado (`nucleo/texto.py`). Si algo
   nuevo sirve para más de un tipo, va al núcleo.
4. **Importarlo** en `revisor/documentos/__init__.py`.
5. **Cruces.** Lo más valioso es comparar documentos entre sí (Boletín ↔ zona del Boletín del
   diario, plan de labor ↔ debate, versión taquigráfica ↔ diario, dictamen ↔ proyecto, ley ↔
   Apéndice ↔ informe). Van en el módulo del tipo nuevo, con el mismo esquema que `informe_sesion.cruzar`.
6. **Calibrar**: corrida de referencia del tipo en CSV, revisión a mano de todos los ERROR, pruebas en
   `herramientas/probar.py` (incluido que `detectar` no lo confunda con otro tipo) y su documento de
   reglas (`ESTRUCTURA_<TIPO>.md`). Anotar en CAMBIOS.md.

Una revisión de un tipo **no puede cambiar las de los otros**: después de cada cambio, las corridas de
referencia de todos los tipos tienen que salir iguales (sección 6).

---

## 6. Cómo verificar un cambio

```
set PYTHONIOENCODING=utf-8                                    (la consola de Windows no es UTF-8)
python herramientas\probar.py                                 pruebas de humo: tiene que decir TODO OK

python estructura_diario.py C:\Users\PC\Documents\LEGIS-AI\diarios --csv %TEMP%\nueva.csv
python herramientas\comparar_corridas.py hallazgos_50_diarios.csv %TEMP%\nueva.csv

python herramientas\calibrar_informes.py --csv %TEMP%\inf.csv
python herramientas\comparar_corridas.py hallazgos_informes_sesion.csv %TEMP%\inf.csv

python herramientas\calibrar_boletines.py --csv %TEMP%\bae.csv
python herramientas\comparar_corridas.py hallazgos_boletines.csv %TEMP%\bae.csv

python herramientas\calibrar_vt.py --csv %TEMP%\vt.csv
python herramientas\comparar_corridas.py hallazgos_vt.csv %TEMP%\vt.csv
```

Cada hallazgo que **desaparece** es un falso positivo corregido o un control roto: hay que saber
cuál. Si el cambio es bueno, reemplazar las corridas de referencia por las nuevas y actualizar las
cifras de ESTRUCTURA_DIARIO.md.

`python -m revisor CARPETA --csv …` sobre el corpus tiene que dar las mismas filas, en el mismo orden,
con la columna `tipo` agregada (y reconocer los 56 como `diario`).

Referencia al 10-12-2026: 56 diarios, 829 hallazgos, 40 diarios con al menos un ERROR · 31 sesiones
cruzadas, 2.672 sanciones informadas, 2.591 (97%) sin observaciones. Después de reemplazar las
corridas de referencia, regenerar los dos reportes: `python herramientas\reporte_errores.py` y
`python herramientas\reporte_informes.py`.

### Trampas del entorno

- **Consola de Windows**: sin `PYTHONIOENCODING=utf-8`, los acentos salen como `�` o el `print`
  falla. Los archivos están bien; es la consola.
- **Streamlit AppTest no simula `file_uploader`**: `probar.py` reemplaza
  `DeltaGenerator.file_uploader` (no `st.file_uploader`: la web sube desde columnas).
- **`st.cache_data`**: `analizar` se cachea por los bytes del diario y del PDF. Si se cambia el
  código de los controles con la web abierta, recargar con "Clear cache" o reiniciar.
- **La intranet** (`parlamentario.crm`) sólo resuelve dentro de la red de la Cámara. Fuera,
  usar el PDF subido o el caché de `herramientas/informes/`.

---

## 7. Mantenimiento periódico

| Cuándo | Qué hacer |
|---|---|
| Cambia la composición (renuncia, licencia larga, reemplazo, 10-dic de años impares) | Poner `hasta` al que sale y agregar la fila del que entra en `padron_diputados.json`. `proponer_padron.py` ayuda a detectarlo, pero **el padrón se edita a mano** |
| Se confirma la fecha real de un reemplazo | Corregirla en el padrón (hoy están inferidas entre dos sesiones: ESTRUCTURA_DIARIO.md §10) |
| Cambia el formato del diario (nuevo estilo, nuevo encabezado) | Correr la corrida completa sobre el diario nuevo y mirar `ZONA_*`, `ESTILO`, `EXPTE_NIVEL`, `PUNTO_SALTO`: son los primeros en delatar un cambio de formato |
| Cambia el formato del informe de sesión | `python informe_sesion.py <N>` lista las filas leídas: comparar con el PDF |
| Cada tanto (Boletín) | `python herramientas\armar_corpus.py --tipo bae` suma los Boletines nuevos de Z: a `corpus/bae/`; después `calibrar_boletines.py` y revisar a mano los ERROR nuevos |
| Cada tanto (versión taquigráfica) | `python herramientas\armar_corpus.py --tipo vt` suma las versiones taquigráficas nuevas a `corpus/vt/`; después `calibrar_vt.py` (también cruza cada una con su diario) y revisar a mano los ERROR nuevos |
| Cada tanto | Sumar los diarios nuevos al corpus, regenerar las corridas de referencia y los dos reportes (`reporte_errores.py`, `reporte_informes.py`). Revisar a mano los ERROR de los diarios nuevos: un formato poco común puede dar falsos positivos (así aparecieron los de §4 del 10-12-2026) |

---

## 8. Pendientes e ideas

Ordenado por lo que más rinde.

1. **Confirmar las fechas de los reemplazos** del padrón con las resoluciones de incorporación.
2. **Resoluciones "PUNTOS IV AL VIII DEL PLAN DE LABOR"** (remitir al archivo): el informe las
   registra y el diario casi nunca trae su "*Ver". Definir con Asuntos Parlamentarios si debe
   llevarlo y dónde; hoy dan `INF_SIN_REMISION` y `SANCION_HUERFANA` en casi todas las sesiones.
3. **Proponer las correcciones, no sólo marcarlas.** Los mensajes ya traen el `*Ver` correcto;
   el paso siguiente es un .docx con las remisiones sugeridas como control de cambios de Word.
4. **Destino de cada expediente del Boletín** ("-A la Comisión de …"): no se controla que exista.
5. **Cruzar el Boletín del diario con el PDF del Boletín de Asuntos Entrados** y con el Plan de
   Labor (hay muestras en la carpeta de arriba: `boletin de asuntos entrados 18 9 2025.pdf`,
   `plan de labor 18 9 2025.pdf`). Mismo esquema que el informe: fuente externa, fila por fila.
6. **Texto de leyes y sobre tablas en el debate (Z2)** contra su sanción (hoy sólo Z4).
7. **Expedientes que el diario escribe distinto** (`PE-11199/25` en jul-2025 sigue saliendo
   `INF_EXPTE_AUSENTE`): mirar cómo lo escribe ese diario.
8. **Pruebas unitarias con fixtures chicos** (párrafos armados a mano) en vez de depender del
   corpus: hoy `probar.py` necesita los diarios reales.
9. **Integración con LEGIS-AI**: `padron_diputados.json` resuelve lo que `tools/extraer_padron.py`
   y `app/legisladores.py` intentan inferir (quién es quién, con períodos reales). El parser de
   zonas y la clave de sanción podrían reemplazar lógica duplicada en `loaders.py` /
   `indexar_diarios.py`.
10. Renombrar `hallazgos_50_diarios.csv` (hoy son 56) cuando no haya referencias al nombre viejo.
11. **Informes de la Comisión Legislativa Permanente** (n.° 370 y 386). Su encabezado ("II SESIÓN DE
    LA COMISIÓN LEGISLATIVA PERMANENTE" y en otra línea "DÍA 7 DE ENERO DE 2026") no lo lee
    `RE_ENC_SESION`, que espera "SESIÓN ORDINARIA - DÍA …": quedan sin fecha y no se cruzan con sus
    diarios (29-01-2025 y 07-01-2026), que sí están en el corpus. Al corregirlo, recalibrar y revisar a
    mano los hallazgos de esas dos sesiones.
12. **Diarios anteriores a 2021.** El padrón empieza el 10-12-2021: en el diario del 07-12-2016 la
    asistencia sólo se controla por cantidad, y su portada ("24ta Reunión · 3ra Sesión Especial") no
    se lee, así que no se controla el número de sesión. Si se suman más diarios viejos, extender el
    padrón y `RE_PORT_SESION`.

---

## 9. Errores reales encontrados

La lista verificada contra los documentos está en ESTRUCTURA_DIARIO.md, §5 ("Errores reales
encontrados"). Sirve de caso de prueba: un cambio que deje de detectar alguno de esos, rompió algo.
