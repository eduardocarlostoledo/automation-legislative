# Comparador Copete vs Proyecto — Explicación de `app.py`

## Resumen

`app.py` es una aplicación Streamlit diseñada para comparar el "copete" (encabezado/descripción) de un expediente legislativo contra el cuerpo del "proyecto" asociado, con el objetivo de detectar si el copete coincide con el proyecto, si está en una zona ambigua (borderline) o si no coincide (mismatch).

## Dependencias

- Python 3.8+
- Streamlit
- pandas
- nltk (utiliza `SnowballStemmer` para español)

Instalación mínima:

```bash
pip install streamlit nltk pandas
```

## Ejecución

```bash
streamlit run app.py
```

Se abre una interfaz web donde se sube un archivo `.txt` que contiene múltiples expedientes.

## Flujo general

- El usuario sube un archivo `.txt` desde la UI de Streamlit.
- El programa intenta decodificar el archivo probando varias codificaciones (`utf-8`, `latin-1`, `cp1252`).
- Se extraen bloques correspondientes a expedientes usando expresiones regulares que detectan identificadores tipo `EXPTE.` y el tipo de proyecto (ley, declaración, comunicación, resolución).
- Cada bloque se divide en `copete` y `proyecto` mediante reglas heurísticas (búsqueda de frases tipo "A LA COMISIÓN" o del segundo encabezado de tipo de proyecto).
- Para cada par `copete`/`proyecto` se calcula una comparación basada en stems (raíces) de palabras relevantes, descartando palabras estructurales y stopwords.
- Se consideran también coincidencias por frases entrecomilladas y frases capitalizadas para captar coincidencias textuales significativas.
- Se asigna un veredicto: `MATCH`, `BORDERLINE` o `MISMATCH`, junto con un ratio de solapamiento y razones que motivan la decisión.

## Componentes clave (funciones)

- `read_corpus_bytes(b: bytes) -> str`:
  Prueba distintas codificaciones y devuelve el texto decodificado.

- `split_expedientes(content: str) -> List[Tuple[str, str, str]]`:
  Usa `EXPTE_RE` para localizar cada expediente y devuelve tuplas `(id, tipo_proyecto, bloque_texto)`.

- `split_copete_proyecto(block: str) -> Tuple[str, str]`:
  Separa el bloque en `copete` y `proyecto` buscando marcas estructurales (`A LA COMISIÓN`) o múltiples ocurrencias del patrón de tipo de proyecto.

- `token_stems(text: str) -> Set[str]` y utilidades relacionadas:
  Normalizan texto, quitan acentos, filtran stopwords y generan stems con `SnowballStemmer`.

- `assess_match(copete: str, proyecto: str, ...)`:
  Calcula: conjunto de stems comunes, stems faltantes, ratio de solapamiento, y decide `MATCH`/`BORDERLINE`/`MISMATCH` usando umbrales (`min_ratio`, `borderline`) y heurísticas adicionales (frases entrecomilladas, frases capitalizadas). Devuelve además motivos legibles.

- `process_content(content: str, min_ratio: float, borderline: float)`:
  Orquesta el procesamiento de todos los expedientes y prepara filas (rows) con campos útiles para la presentación y exportación.

- `make_csv_bytes(rows: List[dict]) -> bytes`:
  Genera un CSV separado por `;` (punto y coma) con BOM UTF-8 para compatibilidad con Excel en español.

## Interfaz y opciones

- Panel lateral con sliders para ajustar `min_ratio` y `borderline`. Estos controles cambian la sensibilidad del detector de coincidencias.
- Botón `Procesar` que lanza el análisis y muestra una tabla con resultados ordenados por prioridad (primero `MISMATCH`, luego `BORDERLINE`, luego `MATCH`) y por ratio.
- Botón de descarga para obtener los resultados en formato CSV (`comparador_resultados.csv`).

## Salida

El CSV contiene columnas: `expte`, `tipo`, `veredicto`, `overlap_ratio`, `matched_tokens`, `missing_tokens`, `razones`, `copete`.

La tabla en la UI muestra también un resumen de totales por veredicto.

## Notas y consideraciones

- El algoritmo es heurístico: combina análisis morfológico (stems) con detección de frases literales. No es una verificación semántica profunda.
- El set `STRUCTURAL` y `BOILERPLATE_PHRASES` ayudan a ignorar palabras y frases que no aportan significado a la comparación.
- Los umbrales `DEFAULT_MIN_RATIO` y `DEFAULT_BORDERLINE` pueden ajustarse según el corpus para reducir falsos positivos/negativos.
- Para mejorar: se podría añadir lematización más precisa, embeddings semánticos o un paso de preprocesado configurable por usuario.

---

Archivo generado automáticamente: explicación breve de `app.py` para facilitar su mantenimiento y uso.
