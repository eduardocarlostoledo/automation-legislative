# 📜 Revisor del Diario de Sesión

Herramienta de **control de calidad del Diario de Sesión** (.docx) de la Cámara de Representantes
de Misiones, pensada para correr **antes de pasar el diario a la firma de la Presidencia**.

Se sube el diario y, si se quiere, el **Informe de Sesión** de la Dirección de Asuntos
Parlamentarios (PDF o su número en la intranet). La herramienta:

1. Reconoce la estructura del documento (portada, apertura, puntos, oradores, remisiones
   "*Ver", Boletín, Apéndice de sanciones).
2. Corre **61 controles** de coherencia interna y externa (48 sobre el diario, 13 de cruce con el informe).
3. Da un **veredicto** ("listo / no listo para la firma"), la **lista numerada de hallazgos**
   con el párrafo donde está cada uno, un **CSV para Excel** y una **copia del .docx con cada
   hallazgo como comentario de Word al margen**. El texto del diario no se modifica.

```powershell
pip install -r requirements-revisor.txt
streamlit run revisor_diario.py
```

El motor es un paquete (`revisor/`) preparado para revisar también los demás documentos
legislativos: proyectos, dictámenes, leyes, versiones taquigráficas, planes de labor y Boletines de
Asuntos Entrados. Se suman de a uno, cada uno calibrado con documentos reales. Ver
[§4.1](#41-módulos).

---

## Índice

1. [Inicio rápido](#1-inicio-rápido)
2. [Comandos de uso](#2-comandos-de-uso)
3. [Qué pasa al ejecutar `streamlit run revisor_diario.py`](#3-qué-pasa-al-ejecutar-streamlit-run-revisor_diariopy)
4. [Arquitectura](#4-arquitectura)
5. [Lógica y pensamiento detrás del diseño](#5-lógica-y-pensamiento-detrás-del-diseño)
6. [Catálogo de controles (resumen)](#6-catálogo-de-controles-resumen)
7. [Ejemplo real](#7-ejemplo-real)
8. [Complejidad de la construcción](#8-complejidad-de-la-construcción)
9. [Ventajas](#9-ventajas)
10. [Desventajas y limitaciones](#10-desventajas-y-limitaciones)
11. [Oportunidades de mejora](#11-oportunidades-de-mejora)
12. [Estructura del repositorio](#12-estructura-del-repositorio)
13. [Solución de problemas](#13-solución-de-problemas)
14. [Documentación relacionada](#14-documentación-relacionada)

---

## 1. Inicio rápido

**Requisitos:** Python 3.10 o superior (probado con Python 3.13.1) en Windows. Las versiones de
las dependencias están **fijas** en `requirements-revisor.txt`: son las que pasaron las pruebas.

```powershell
# 1. Entorno virtual (recomendado)
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. Dependencias con versiones fijas: streamlit, python-docx, pandas, pdfplumber
pip install -r requirements-revisor.txt

# 3. Levantar la web
streamlit run revisor_diario.py
```

Se abre el navegador en **http://localhost:8501**. Desde ahí:

1. Subir el **Diario de Sesión (.docx)**.
2. (Opcional) Subir el **Informe de Sesión (PDF)**, o escribir su **número** (ej. `402`) o URL de
   la intranet.
3. Leer el veredicto, recorrer las pestañas y descargar el diario anotado.

> **Privacidad:** el análisis corre en la computadora local. Lo único que sale a la red es la
> descarga del informe desde `parlamentario.crm` cuando se escribe un número o una URL.

---

## 2. Comandos de uso

### 2.1 La web (Streamlit)

| Comando | Para qué |
|---|---|
| `streamlit run revisor_diario.py` | Uso normal. Abre el navegador en el puerto 8501 |
| `streamlit run revisor_diario.py --server.port 8502` | Si el 8501 está ocupado |
| `streamlit run revisor_diario.py --server.address localhost` | Que **sólo** esta PC pueda abrirla (por defecto Streamlit escucha en todas las interfaces y la muestra como "Network URL" a la red local) |
| `streamlit run revisor_diario.py --server.headless true` | No abre el navegador (para dejarla corriendo en un servidor) |
| `streamlit run revisor_diario.py --server.maxUploadSize 500` | Subir archivos de más de 200 MB (el límite por defecto) |

Atajos dentro de la web: **R** vuelve a ejecutar, **C** limpia la caché (útil si se modificó el
código de los controles con la web abierta).

#### Modo demostración (publicado en Railway)

Con `REVISOR_DEMO=1` la web ofrece para descargar un diario y un informe de muestra (25-06-2026), y se
los revisa subiéndolos o con un clic. Queda abierta a quien tenga el enlace: no tiene el campo de URL y
limita los archivos que se suben. Ver `modo_demo.py`. Sin esa variable, nada cambia.

```powershell
# Probarla en esta PC
$env:REVISOR_DEMO="1"; streamlit run revisor_diario.py
python herramientas\probar.py demo

# Publicar (usa el Dockerfile; REVISOR_DEMO ya viene en la imagen)
railway up
```

### 2.2 Línea de comandos (sin web)

> En la consola de Windows, antes de nada: `$env:PYTHONIOENCODING="utf-8"` (PowerShell) o
> `set PYTHONIOENCODING=utf-8` (cmd). Sin eso, los acentos salen mal o el `print` falla.

```powershell
# Un diario: resumen + hallazgos en pantalla
python estructura_diario.py "DIARIO 25-06-2026 VT COMPLETA.docx"

# Todos los .docx de una carpeta, con la corrida en CSV
python estructura_diario.py C:\ruta\diarios --csv hallazgos.csv

# Escribe DIARIO_REVISADO.docx con los hallazgos como comentarios de Word (sin los AVISO)
python estructura_diario.py "DIARIO.docx" --anotar

# Todos los controles + el cruce con el informe de sesión (número, URL o ruta al PDF)
python estructura_diario.py "DIARIO.docx" --informe 402
python estructura_diario.py "DIARIO.docx" --informe herramientas\informes\402.pdf --anotar

# Sólo el informe: lista las filas que leyó del PDF (para verificar la lectura)
python informe_sesion.py 402

# Cruzar un informe y un diario puntual
python informe_sesion.py informe.pdf "DIARIO.docx"
```

**Para cualquier tipo de documento: `python -m revisor`.** Detecta el tipo de cada documento por su
texto, o se indica con `--tipo`. Lee .docx, .txt y .pdf. Hoy reconoce el **diario**, el **Boletín de
Asuntos Entrados** (con los proyectos que trae) y la **versión taquigráfica**; los demás tipos se irán
sumando.

```powershell
python -m revisor --tipos                                    # los tipos de documento que reconoce
python -m revisor "DIARIO.docx"                              # detecta el tipo y revisa
python -m revisor C:\ruta\carpeta --csv hallazgos.csv         # todos los .docx/.txt/.pdf (columna "tipo")
python -m revisor "DIARIO.docx" --tipo diario --anotar --informe 402
python -m revisor "DIARIO.docx" --vt "VT260917.docx"         # + cruce con la versión taquigráfica de la sesión
```

### 2.3 Como librería

```python
import estructura_diario as ed
import informe_sesion as isn

d = ed.parsear(ed.leer_parrafos("DIARIO.docx"))      # acepta ruta, bytes o archivo abierto
hallazgos = ed.controlar(d)                          # lee padron_diputados.json por defecto

inf = isn.leer_informe("402")                        # número, URL, ruta o bytes del PDF
extra, cruces = isn.cruzar(d, inf, ed.cargar_padron())
hallazgos += extra

for h in hallazgos:
    print(h)                                         # [ERROR  ] FECHA  p.28  …

open("DIARIO_REVISADO.docx", "wb").write(ed.anotar_docx("DIARIO.docx", hallazgos))
```

Con el paquete, para cualquier tipo de documento:

```python
import revisor
from revisor.nucleo.lectura import leer_documento

parrafos = leer_documento("DOCUMENTO.docx")          # .docx, .txt o .pdf
tipo, puntajes = revisor.detectar(parrafos)          # o revisor.obtener("diario")
revision = tipo.revisar(parrafos)                    # .documento, .hallazgos, .resumen
```

### 2.4 Herramientas de mantenimiento (`herramientas/`)

```powershell
# Pruebas de humo: asistencia con casos fabricados, lectura del informe 402, web completa (AppTest).
# Tiene que terminar en TODO OK. Necesita el corpus de diarios (variable DIARIOS) y la intranet o el caché de PDFs.
python herramientas\probar.py

# Regresión del parser: correr sobre el corpus y comparar contra la corrida de referencia
python estructura_diario.py C:\Users\PC\Documents\LEGIS-AI\diarios --csv $env:TEMP\nueva.csv
python herramientas\comparar_corridas.py hallazgos_50_diarios.csv $env:TEMP\nueva.csv
python herramientas\comparar_corridas.py hallazgos_50_diarios.csv $env:TEMP\nueva.csv --codigo SUBPUNTO_SALTO

# Calibración del cruce con informes (baja los PDF 365..402 a herramientas\informes\ y los empareja por fecha)
python herramientas\calibrar_informes.py --csv $env:TEMP\inf.csv
python herramientas\calibrar_informes.py --desde 390 --hasta 402
python herramientas\comparar_corridas.py hallazgos_informes_sesion.csv $env:TEMP\inf.csv

# Proponer un padrón desde las portadas (escribe padron_propuesto.json; NO pisa el padrón real)
python herramientas\proponer_padron.py --diarios C:\ruta\diarios

# Reportes en Markdown, desde las corridas de referencia (regenerarlos después de cada corrida)
python herramientas\reporte_errores.py      # reportes\errores_diarios.md: los errores de cada diario
python herramientas\reporte_informes.py     # reportes\errores_informes.md: el cruce de cada informe de sesión
```

---

## 3. Qué pasa al ejecutar `streamlit run revisor_diario.py`

### 3.1 El modelo de ejecución de Streamlit

Streamlit no es una web con rutas y controladores: es **un script que se vuelve a ejecutar
entero, de arriba a abajo, cada vez que el usuario toca algo** (sube un archivo, cambia un filtro,
marca una casilla). Lo que evita que cada clic vuelva a leer el .docx es `@st.cache_data`: las
funciones pesadas guardan su resultado según el **hash de sus argumentos**.

```mermaid
sequenceDiagram
    actor U as Usuario
    participant B as Navegador
    participant S as Servidor Streamlit
    participant R as revisor_diario.py
    participant C as st.cache_data
    participant E as estructura_diario
    participant I as informe_sesion
    participant N as Intranet

    U->>S: streamlit run revisor_diario.py
    S-->>B: abre http://localhost:8501
    B->>S: nueva sesión
    S->>R: ejecuta el script completo
    R-->>B: barra lateral, uploaders y "Subí el .docx" (st.stop)
    U->>B: sube DIARIO.docx y opcionalmente el informe
    B->>S: evento de widget
    S->>R: vuelve a ejecutar el script completo
    opt se escribió un número o URL de informe
        R->>C: informe_pdf("402")
        C->>I: obtener_pdf (sólo si no está en caché)
        I->>N: GET informe_sesiones/402.pdf
        N-->>I: bytes del PDF
    end
    R->>C: analizar(bytes del docx, bytes del PDF, origen)
    alt primera vez con estos bytes
        C->>E: leer_parrafos, parsear, controlar
        C->>I: leer_informe, cruzar
    end
    C-->>R: diario, hallazgos, asistencia, informe, cruces
    R-->>B: veredicto, ficha de la sesión y 5 pestañas
    U->>B: cambia un filtro de gravedad
    B->>S: evento
    S->>R: vuelve a ejecutar, analizar sale de la caché en milisegundos
```

### 3.2 Recorrido del script, bloque por bloque

| Paso | Dónde | Qué hace |
|---|---|---|
| 1 | [revisor_diario.py:32](revisor_diario.py#L32) | `st.set_page_config`: título, ícono y diseño ancho (tiene que ser la primera llamada a `st`) |
| 2 | [revisor_diario.py:35-57](revisor_diario.py#L35-L57) | Define las tres funciones cacheadas: `informe_pdf`, `analizar`, `docx_anotado` |
| 3 | [revisor_diario.py:68](revisor_diario.py#L68) | Barra lateral: el catálogo de los 61 controles, uno por expander |
| 4 | [revisor_diario.py:80-85](revisor_diario.py#L80-L85) | Dos columnas: uploader del .docx · uploader del PDF + campo "número / URL" |
| 5 | [revisor_diario.py:87-91](revisor_diario.py#L87-L91) | Sin diario: mensaje de ayuda y `st.stop()` (el resto del script no corre) |
| 6 | [revisor_diario.py:93-100](revisor_diario.py#L93-L100) | Resuelve el informe: **PDF subido > número/URL**. Si la intranet falla, muestra el error y sigue sin informe |
| 7 | [revisor_diario.py:103-108](revisor_diario.py#L103-L108) | `analizar(...)` con spinner. Si el .docx está dañado o no es un diario, error y `st.stop()` |
| 8 | [revisor_diario.py:110-125](revisor_diario.py#L110-L125) | Cuenta por gravedad, **veredicto** y tres métricas |
| 9 | [revisor_diario.py:128-146](revisor_diario.py#L128-L146) | **Ficha de la sesión detectada**: sesión, fecha, período, presentes/quórum, puntos, intervenciones, remisiones, sanciones |
| 10 | [revisor_diario.py:148](revisor_diario.py#L148) | Cinco pestañas (todas se calculan en cada ejecución: `st.tabs` no es perezoso) |

### 3.3 Qué se cachea y con qué clave

| Función | Clave de la caché | Por qué |
|---|---|---|
| `informe_pdf(origen)` | el texto escrito (`"402"`) | No volver a bajar el PDF en cada clic |
| `analizar(contenido, pdf, origen)` | bytes del .docx + bytes del PDF + origen | Es todo el trabajo pesado (parseo, controles, cruce). Cambiar un filtro no lo repite |
| `docx_anotado(contenido, _hallazgos, clave)` | bytes del .docx + `clave` (avisos sí/no + origen del informe). El `_` inicial excluye los hallazgos del hash | Generar el .docx anotado tarda ~0,7 s y se recalcula en cada ejecución |

### 3.4 Cómo se decide el veredicto

```mermaid
flowchart TD
    S["Hallazgos ordenados por gravedad y párrafo"] --> Q1{"¿Hay algún ERROR?"}
    Q1 -- sí --> R1["🔴 NO está listo para la firma: N errores a corregir"]
    Q1 -- no --> Q2{"¿Hay algún REVISAR?"}
    Q2 -- sí --> R2["🟡 Sin errores bloqueantes: N puntos para revisar"]
    Q2 -- no --> R3["🟢 Listo para la firma"]
```

Los **AVISO** (formato) nunca cambian el veredicto.

### 3.5 Las cinco pestañas

| Pestaña | Contenido |
|---|---|
| **Hallazgos** | Tabla numerada filtrable por gravedad, código de control y texto libre. Debajo, los primeros 60 desplegables con los dos párrafos anteriores y posteriores (👉 marca el del hallazgo) |
| **Asistencia** | Checklist de bancas contra el padrón: ✅ presente, ⬜ ausente, ❌ falta, ⚠️ repetido, ❌ presente y ausente, y cómo figura escrito en la portada. Abajo, quienes figuran y no estaban en funciones ese día |
| **Informe de sesión** | Una fila por sanción informada: expediente, tema, dónde está en el Apéndice, dónde está su remisión, en qué punto del diario, similitud del tema y observaciones |
| **Estructura detectada** | Zonas (párrafos de inicio/fin), árbol de puntos y subpuntos (y si entran al índice), oradores con su cantidad de intervenciones, expedientes del Boletín con su nivel, Apéndice |
| **Descargas** | CSV de hallazgos (`;` + BOM, abre directo en Excel), CSV del cruce, y `DIARIO_REVISADO.docx` con comentarios de Word |

---

## 4. Arquitectura

### 4.1 Módulos

El revisor es un paquete, `revisor/`, pensado para revisar **distintos tipos de documento
legislativo** con un núcleo común. Hoy revisa el Diario de Sesión, el Boletín de Asuntos Entrados (con
los proyectos que trae; [ESTRUCTURA_BOLETIN.md](ESTRUCTURA_BOLETIN.md)) y la versión taquigráfica, que
además se cruza con el diario de la misma sesión ([ESTRUCTURA_VT.md](ESTRUCTURA_VT.md)). Los
siguientes tipos (dictámenes, leyes y planes de labor) se suman de a uno, cada uno calibrado con
documentos reales.

```mermaid
flowchart TB
    subgraph UI["Presentación"]
        R["revisor_diario.py<br/>web Streamlit"]
        C["python -m revisor<br/>línea de comandos para cualquier tipo"]
    end
    subgraph PAQ["Paquete revisor/ (sin dependencia de Streamlit)"]
        REG["registro.py<br/>tipos de documento y detección del tipo"]
        subgraph NUC["nucleo/ (común a todos los tipos)"]
            N1["lectura: .docx, .txt, .pdf"]
            N2["texto y numerales"]
            N3["claves de expediente y sanción"]
            N4["padrón"]
            N5["hallazgos"]
            N6["comentarios de Word"]
        end
        subgraph DOC["documentos/ (uno por tipo)"]
            D1["diario.py<br/>zonas, 48 controles"]
            D2["informe_sesion.py<br/>cruce con el diario"]
            D3["boletin.py<br/>Boletín de Asuntos Entrados, 13 controles"]
            D4["vt.py<br/>versión taquigráfica y su cruce con el diario"]
        end
    end
    subgraph COMPAT["Compatibilidad (alias del paquete)"]
        E["estructura_diario.py"]
        I["informe_sesion.py"]
    end
    R --> E
    R --> I
    C --> REG
    E -.->|"es el mismo módulo"| D1
    I -.->|"es el mismo módulo"| D2
    REG --> D1
    REG --> D3
    D3 --> NUC
    REG --> D4
    D4 --> D1
    D1 --> NUC
    D2 --> D1
```

Dos separaciones clave:

- **El motor no sabe que existe Streamlit.** `revisor_diario.py` es una capa delgada de
  presentación; la misma revisión corre por CLI, desde otro script o desde las pruebas.
- **El núcleo no sabe de ningún tipo de documento.** Lo que es propio del diario (zonas, controles,
  catálogo) vive en `documentos/diario.py`; lo que sirve para cualquier documento (leer, normalizar
  texto, reconocer un expediente o una sanción, identificar a un diputado, anotar el .docx), en
  `nucleo/`.

`estructura_diario.py` e `informe_sesion.py` siguen en la raíz como **alias**: `import
estructura_diario` devuelve el mismo módulo que `revisor.documentos.diario`. Así siguen funcionando
la web, las herramientas, las pruebas y los comandos de siempre. El código se edita en `revisor/`.

**Contrato de un tipo de documento** (`revisor/registro.py`): `reconocer(párrafos) → 0..1` (qué
tanto parece de ese tipo, por señales del texto), `revisar(párrafos) → Revision` (parsea y corre los
controles) y su `catalogo`. Cómo agregar uno: [DESARROLLO.md §5b](DESARROLLO.md).

### 4.2 Flujo de datos

```mermaid
flowchart LR
    A[/"DIARIO.docx"/] --> B["leer_parrafos<br/>párrafos no vacíos,<br/>estilo y nivel de esquema"]
    B --> C["parsear<br/>zonas, puntos, oradores,<br/>remisiones, Apéndice, Boletín"]
    C --> D{{"Diario"}}
    P[("padrón")] --> E
    D --> E["controlar(d, padrón)"]
    E --> H["Hallazgos"]
    F[/"Informe PDF"/] --> G["leer_informe<br/>pdfplumber"]
    G --> J{{"Informe"}}
    D --> K["cruzar(d, inf, padrón)"]
    J --> K
    K --> H
    K --> X["Cruces fila por fila"]
    H --> O1["Veredicto y tablas"]
    X --> O1
    H --> O2["CSV para Excel"]
    H --> O3["anotar_docx<br/>DIARIO_REVISADO.docx"]
```

### 4.3 Modelo de datos

| Clase | Qué representa | Campos principales |
|---|---|---|
| `Parrafo` | Un párrafo **no vacío** del .docx | `i` (índice entre no vacíos), `estilo`, `texto`, `esquema` (nivel de esquema efectivo) |
| `Diario` | El documento entendido | `portada`, `apertura`, `puntos`, `intervenciones`, `referencias`, `sanciones`, `expedientes_bae`, límites de zona |
| `Portada` / `Apertura` | Identidad de la sesión | número, clase, período, fecha, autoridades, presentes/ausentes · fecha, hora, quórum |
| `Punto` | Punto (nivel 1) o subpunto (nivel 2) | número, rótulo, título, si entra al índice, si tiene guion |
| `Referencia` | Remisión `*Ver … en Apéndice` | `clave` canónica de la sanción citada |
| `Sancion` | Entrada del Apéndice | `clave`, sección, fecha de "Dada en la Sala" |
| `Mandato` | Una fila del padrón | apellido, nombres, `desde`, `hasta` |
| `Hallazgo` | Un problema encontrado | `codigo`, `gravedad`, `parrafo`, `mensaje` |
| `Informe` / `FilaInforme` / `Cruce` | El PDF de Asuntos Parlamentarios y su comparación fila a fila | expedientes, autores, tema, sanción, remisiones encontradas, similitud |

**Invariante central:** `Parrafo.i` cuenta **sólo párrafos con texto**. `anotar_docx` recorre el
documento igual (`p.text.strip()` no vacío), así que el comentario de Word cae exactamente en el
párrafo que reportó el control.

---

## 5. Lógica y pensamiento detrás del diseño

Cada decisión salió de **medir un corpus real**: 53 diarios (mayo 2023 – septiembre 2026) y 31
informes de sesión (2.672 sanciones). El detalle con las cifras está en
[ESTRUCTURA_DIARIO.md](ESTRUCTURA_DIARIO.md) y [DESARROLLO.md](DESARROLLO.md) §4.

### 5.1 La estructura se lee del texto, no del estilo de Word

Lo intuitivo sería buscar los "Título 1" para encontrar los puntos. No funciona: **34 de 50
diarios** tienen encabezados escritos a mano sin estilo (1.406 en total) y uno no tiene ningún
Título 1. Por eso cada parte se reconoce **por su forma textual** con expresiones regulares
(`21 -LEY…`, `IV - Dictamen…`, `Sr. Castro.-`, `- En Posadas, a los … días…`) y el estilo se usa
**sólo como control** (¿este punto saldrá en el índice?).

Y lo que decide si algo sale en el índice no es el nombre del estilo sino el **nivel de esquema
efectivo** (`w:outlineLvl` directo → estilo → estilos base). Medirlo así bajó los avisos
`ESTILO` de 1.406 a 146.

### 5.2 El documento es una secuencia de zonas

```
DIARIO
├── Z0  PORTADA ─────────────── identidad de la sesión + autoridades + asistencia
├── Z0' ÍNDICE ──────────────── sólo desde ago-2026 (se EXCLUYE antes de buscar zonas)
├── Z1  APERTURA ────────────── "- En Posadas, a los … días …" + declaración del presidente
├── Z2  ORDEN DEL DÍA (debate)
│   ├── punto  "N -TÍTULO"                     (numeración arábiga continua)
│   │   └── subpunto  "ROMANO -Título"         (reinicia en I por punto)
│   ├── intervención  "Sr./Sra. Apellido.-"
│   └── remisión      "*Ver Declaración C.R./D. 257-2026/27, en Apéndice"
├── Z3  CIERRE ──────────────── "se levanta la sesión" + "- Era la hora 21 y 26."
├── Z4  TEXTOS APROBADOS ────── dictamen + proyecto (los puntos siguen numerando)
├── Z5  BOLETÍN DE ASUNTOS ENTRADOS
└── Z6  SANCIONES (Apéndice) ── LEYES · RESOLUCIONES · DECLARACIONES
```

`parsear()` primero ubica los **anclajes** (apertura, Boletín, Sanciones, último "Era la hora")
y después recorre cada zona con las reglas que le corresponden. El índice automático se quita
antes, porque repite "SANCIONES", "BOLETÍN…" y todos los títulos.

### 5.3 Revisar fidelidad = verificar que lo que debe coincidir, coincida

```
PORTADA ─────────────┬──── fecha ────────── APERTURA ───── fecha ──── "Dada en la Sala" (moda)
                     ├──── N° de sesión ──── declaración del presidente ("quinta sesión")
                     ├──── período ───────── declaración del presidente ("quincuagésimo cuarto")
                     ├──── presentes ─────── quórum declarado
                     ├──── Presidencia ───── "Sr. Presidente (X)" en todo el debate
                     ├──── asistencia ────── padrón (cada banca una vez, nadie de afuera)
                     └──── asistencia ────── cada orador (¿está? ¿está presente?)
"Tiene la palabra la diputada X" ────────── la intervención siguiente es "Sra. X"
puntos 1…N ──────────────────────────────── sin huecos ni repetidos
"*Ver … en Apéndice" ────────────────────── sanción en Z6 con la misma clave
texto aprobado (Z4) ─────────────────────── texto sancionado (Z6)
```

El hallazgo empírico que guió las prioridades: **la plantilla se arrastra de la sesión anterior**
(fecha de portada, período de las remisiones, presidente que cambió). Por eso FECHA, VER_PERIODO
y PRESIDENTE son los controles más rentables.

### 5.4 Comparar por claves canónicas, nunca por texto

Una sanción se identifica por una tupla, no por cómo está escrita:
`("D", "S/T", 79, "2026/27")` o `("LEY", "XVII", 219)`. Un expediente, por su forma canónica
`D-70923/26`. Así "C.R./D. S/T. 79-2026/27", "C. R. /D.S/T 79 - 2026/27" y la celda del PDF
se reconocen como la misma cosa.

### 5.5 Tres gravedades, para que la alerta sea creíble

| Gravedad | Significado | Ejemplo |
|---|---|---|
| 🔴 **ERROR** | Hay que corregir | La portada dice 21 de junio y la sesión fue el 21 de mayo |
| 🟡 **REVISAR** | Casi siempre es error, pero hay excepciones legítimas | El texto sancionado difiere 15% del aprobado: puede ser una modificación en particular |
| ⚪ **AVISO** | Formato, o un error de **otro** documento (el informe) | "2026/2027" en vez de "2026/27" |

Un revisor que grita por todo deja de leerse. Cuando una regla disparaba cientos de alertas en el
corpus, la conclusión fue que **la regla estaba mal**, no los diarios (por ejemplo, `EXPTE_NIVEL`
se agrupa en un solo aviso si el diario no sigue la convención, en vez de 800 iguales).

### 5.6 El padrón es por mandato, con fechas

No es una lista fija de 40 diputados: hubo reemplazos a mitad de período, una vacante (39 bancas
entre sep-2024 y may-2025) y homónimos en funciones a la vez (tres Núñez). Cada fila de
`padron_diputados.json` es un mandato con `desde`/`hasta`, y un diario se controla con **el padrón
del día de su sesión**. Una persona se identifica por apellido + al menos un nombre; si no
coincide exacto, por similitud ≥ 0,85 (errata: "ZALEZAK" → ZALESAK).

### 5.7 Un control externo: el Informe de Sesión

Los controles internos ven contradicciones, pero no pueden decir **cuál de los dos lados está
mal**. El Informe de Sesión lo hace otra oficina, así que sirve de referencia independiente:

```mermaid
flowchart LR
    subgraph INF["Informe de Sesión, otra oficina"]
        F1["Fila: expediente D-70302/26<br/>tema y sanción C.R./D. 344-2026/27"]
    end
    subgraph DIA["Diario"]
        Z2["Punto que nombra D-70302/26"]
        V["*Ver Declaración C.R./D. 344-2026/27"]
        Z6["Apéndice: C.R./D. 344-2026/27"]
    end
    F1 -- "¿existe la sanción?" --> Z6
    F1 -- "¿la remisión está en el punto de SU expediente?" --> V
    Z2 --- V
    F1 -- "¿el tema coincide? palabras y naturaleza" --> Z6
```

Antes de cruzar, se verifica que el informe sea **de la misma fecha**: con el informe equivocado,
todo sería ruido, así que se reporta `INF_SESION` y no se cruza nada más.

### 5.8 No tocar el texto: comentarios de Word

El resultado no corrige el diario: entrega una copia con **un comentario al margen por párrafo**,
como haría un revisor humano. Quien edita mantiene el control y resuelve comentario por comentario
en Word, con su flujo de trabajo habitual. Cuando hay una corrección posible, el mensaje la trae
lista para pegar: `falta '*Ver Comunicación C.R./C. 7-2026/27, en Apéndice'`.

---

## 6. Catálogo de controles (resumen)

El diario tiene 61 controles (48 propios y 13 del cruce con el informe). La tabla completa, con la
regla exacta y cuántas veces disparó en el corpus, está en [ESTRUCTURA_DIARIO.md §5 y §6](ESTRUCTURA_DIARIO.md).
También se ven en la barra lateral de la web. El **Boletín de Asuntos Entrados** suma 13 controles
más (`BAE_*`: tipo del copete contra el cuerpo, expediente repetido, numeración de dictámenes y de
artículos, sección, número de Boletín), detallados en [ESTRUCTURA_BOLETIN.md](ESTRUCTURA_BOLETIN.md).
La **versión taquigráfica** usa los controles del diario que aplican al debate (asistencia, quórum,
oradores, cierre) y suma los suyos (`VT_*`: puntos, subpuntos, dictámenes del plan de labor) y los del
**cruce con el diario** (`VTD_*`: asistencia, hora, quórum, puntos e intervenciones que faltan, sobran
o cambian), en [ESTRUCTURA_VT.md](ESTRUCTURA_VT.md).

| Familia | Códigos | Qué responde |
|---|---|---|
| Identidad de la sesión | `FECHA`, `FECHA_SANCION`, `NUMERO_SESION`, `CLASE_SESION`, `PERIODO` | ¿Portada, apertura y sanciones hablan de la misma sesión? |
| Asistencia y quórum | `QUORUM`, `ASISTENCIA_FALTA`, `ASISTENCIA_AJENO`, `ASISTENCIA_NOMBRE`, `ASISTENCIA_FORMATO`, `ASISTENCIA_TOTAL`, `PRESENTE_Y_AUSENTE`, `DIPUTADO_REPETIDO` | ¿Cada diputado en funciones figura una sola vez y nadie de afuera? |
| Oradores | `PRESIDENTE`, `ORADOR_AUSENTE`, `ORADOR_DESCONOCIDO`, `ORADOR_FORMATO`, `PALABRA_OTRO`, `PALABRA_GENERO` | ¿Quien habla podía hablar, y es a quien se le dio la palabra? |
| Numeración y estructura | `PUNTO_SALTO`, `PUNTO_REPETIDO`, `SUBPUNTO_SALTO`, `SUBPUNTO_CONTINUA`, `SEPARADOR`, `ESTILO`, `ZONA_*`, `CIERRE_*`, `HORA_CIERRE` | ¿El esqueleto del documento está completo y bien numerado? |
| Índice y Boletín | `INDICE_FALTA`, `INDICE_SOBRA`, `INDICE_TITULO`, `EXPTE_NIVEL`, `EXPTE_INDICE` | ¿El índice automático refleja el cuerpo? |
| Remisiones y Apéndice | `VER_SIN_SANCION`, `VER_PERIODO`, `VER_TIPO`, `VER_DUPLICADO`, `VER_ILEGIBLE`, `VER_FORMATO`, `SANCION_HUERFANA`, `SANCION_NUMERO`, `SANCION_REPETIDA`, `SANCION_SALTO` | ¿Cada "*Ver" apunta a algo que existe y cada sanción está citada? |
| Texto sancionado | `TEXTO_SANCION` | ¿Lo que se firma es lo que se aprobó? (similitud < 60% → ERROR, < 90% → REVISAR) |
| Cruce con el informe | `INF_SESION`, `INF_SIN_SANCION`, `INF_NO_INFORMADA`, `INF_EXPTE_CRUZADO`, `INF_EXPTE_DISTINTO`, `INF_EXPTE_ANIO`, `INF_EXPTE_AUSENTE`, `INF_SIN_REMISION`, `INF_NATURALEZA`, `INF_TEMA`, `INF_TIPO`, `INF_AUTOR`, `INF_ILEGIBLE` | ¿El diario coincide con la lista oficial de sanciones? |

Algunos errores reales que encontró en el archivo (verificados en los documentos):

- 21-05-2026: portada con fecha **21 de junio** (era mayo) y **132** remisiones con el período anterior.
- 18-09-2025: se aprobó el "Encuentro Nacional de Renault 12" y la sanción del Apéndice declara el
  "aniversario del Superior Tribunal de Justicia" (similitud 47%: texto de otra declaración).
- 18-06-2026: puntos 44 y 45 copiados de los 34 y 35; según el informe, faltan los textos de dos
  declaraciones distintas.
- 21-08-2025: la asistencia lista 39 personas; falta una diputada en funciones desde mayo de 2025.

**Resultado sobre el corpus: 40 de los 56 diarios archivados tienen al menos un ERROR**; el 97% de
las sanciones informadas coincide con el diario sin observaciones. El detalle diario por diario, para
corregirlos o informarlos, está en [reportes/errores_diarios.md](reportes/errores_diarios.md).

---

## 7. Ejemplo real

Sobre el diario incluido en el repositorio:

```text
> python estructura_diario.py "DIARIO 25-06-2026 VT COMPLETA.docx"

DIARIO 25-06-2026 VT COMPLETA.docx   ERROR 0 · REVISAR 2 · AVISO 2
  portada   : sesión 8 Ordinaria · reunión 10 · período 54 · 2026-06-25 · 39 presentes / 1 ausentes
  apertura  : p.28 · 2026-06-25 18:00 · quórum 39 · sesión 8 · período 54
  zonas     : debate p.28–888 · boletín p.1586 · sanciones p.3043 · de 3385
  contenido : 49 puntos, 55 subpuntos · 185 intervenciones · 36 remisiones 'Ver' · 36 sanciones en Apéndice
    [REVISAR] VER_DUPLICADO         p.869  C.R./R. 20-2026/27 citada 2 veces (párrafos 245, 869)
    [REVISAR] SANCION_HUERFANA     p.3045  Ley VI - N.° 365 está en el Apéndice y nada remite a ella
    [AVISO  ] EXPTE_NIVEL          p.1642  52 expedientes tienen el nivel 3 aplicado a mano sobre 'Normal' (el primero: D-70436/26): entran al índice, pero sin el formato de Título 3
    [AVISO  ] VER_FORMATO           p.273  Período con año completo: '*Ver Declaración C.R./D. S/T. 30-2026/2027, en Apéndice' (la forma es 2026/27)
```

En la web, este diario da **"🟡 Sin errores bloqueantes — 2 puntos para revisar antes de la firma"**.

---

## 8. Complejidad de la construcción

### 8.1 Tamaño

| Componente | Líneas | Contenido |
|---|---:|---|
| `revisor/nucleo/` | 480 | Lectura robusta de .docx, .txt y .pdf; texto y numerales; claves de expediente y sanción; padrón; hallazgos; comentarios de Word |
| `revisor/documentos/diario.py` | 1.099 | Parser de zonas, 12 dataclasses del diario, asistencia, 48 controles, CLI |
| `revisor/documentos/boletin.py` | 444 | Parser del Boletín (secciones, copetes, proyectos, dictámenes), 13 controles |
| `revisor/documentos/vt.py` | 346 | Versión taquigráfica (puntos con marca, dictámenes) y su cruce con el diario, 18 controles propios |
| `revisor/documentos/informe_sesion.py` | 484 | Lectura de tablas PDF con filas partidas, 13 controles de cruce |
| `revisor/registro.py`, `__main__.py`, `__init__.py` | 206 | Tipos de documento, detección del tipo, línea de comandos común |
| `revisor_diario.py` | 319 | Web: veredicto, 5 pestañas, descargas |
| `estructura_diario.py`, `informe_sesion.py` | 46 | Alias del paquete (compatibilidad) |
| `herramientas/*.py` | 1.312 | Pruebas de humo, calibración de cada tipo y del informe, comparación de corridas, corpus, padrón, reportes |
| **Total del revisor** | **≈ 4.750** | 80 expresiones regulares compiladas, 92 códigos de control |
| Documentación | ≈ 1.250 | `ESTRUCTURA_DIARIO.md`, `ESTRUCTURA_BOLETIN.md`, `ESTRUCTURA_VT.md`, `DESARROLLO.md`, `CAMBIOS.md` |

### 8.2 Dónde estuvo lo difícil

La complejidad **no es algorítmica, es de dominio**: el código es lineal y directo; lo costoso
fue descubrir las reglas reales de un documento escrito a mano por distintas personas durante
cuatro años.

| Problema | Por qué es difícil | Cómo se resolvió |
|---|---|---|
| Reconocer la estructura | Los estilos de Word son poco confiables; hay encabezados sin estilo, con estilo equivocado y con nivel aplicado a mano | Patrones de texto + nivel de esquema efectivo; un punto sin estilo además tiene que continuar la numeración |
| Saber dónde termina la lista de asistencia | Con el índice delante, "ELA, Esclerosis Lateral Amiotrófica" parece un diputado | Termina en el primer párrafo que no es ≥ 60% "APELLIDO, Nombres" |
| Identificar personas | Homónimos, apellidos compuestos, "Ö", nombres incompletos, erratas | Apellido + un nombre, similitud ≥ 0,85, padrón por fecha |
| Numerales | Romanos ("LIV"), ordinales en palabras ("quincuagésimo cuarto"), cardinales ("treinta y nueve") | Conversores propios (`romano`, `ordinal`, `cardinal`) |
| Leer el PDF del informe | Filas partidas entre páginas, columnas fantasma, saltos de línea que pegan apellidos | Heurística "una fila nueva empieza con su expediente" + corte de autores contra el padrón |
| .docx dañados | Diarios con el logo corrupto que python-docx no abre | Se reempaqueta el ZIP reemplazando la imagen rota por un PNG de 1×1 |
| Evitar falsos positivos | Un control ruidoso hace que nadie lea los demás | Calibración contra el corpus y corridas de referencia comparables hallazgo por hallazgo |
| Bugs de índices | `Parrafo.i` no es la posición en una lista filtrada (el bug de los "42 presentes") | Invariante documentado: filtrar siempre por `p.i < fin`, nunca cortar listas |

### 8.3 Complejidad computacional y tiempos medidos

Todo el procesamiento es esencialmente **lineal en la cantidad de párrafos** (`O(n)`): varias
pasadas sobre la lista, con los estilos resueltos una sola vez por `styleId`. Las partes no
lineales son acotadas: la identificación de personas (`presentes × padrón` ≈ 40 × 83) y la
comparación de textos con `difflib` (por punto aprobado, sobre textos cortos).

Medido sobre el diario de muestra (3.385 párrafos, 4,3 MB):

| Etapa | Tiempo |
|---|---:|
| `leer_parrafos` (abrir el .docx con python-docx/lxml) | 0,49 s |
| `parsear` | 0,05 s |
| `controlar` (48 controles) | 0,01 s |
| `anotar_docx` (generar la copia con comentarios) | 0,66 s |
| `leer_informe` (PDF del informe 402, 57 filas, pdfplumber) | **11,4 s** |

El cuello de botella es **la lectura del PDF del informe**, no el diario. Gracias a la caché, sólo
se paga la primera vez por cada informe.

---

## 9. Ventajas

- **Detecta errores reales que pasaban a la firma.** 40 de 56 diarios archivados tenían al menos un
  ERROR, varios de ellos de fondo (texto de otra sanción, sanciones faltantes, asistencia incompleta).
- **Calibrado con datos, no con suposiciones.** Cada regla y cada umbral tiene detrás una cifra
  medida sobre el archivo; las corridas de referencia permiten ver el efecto de cualquier cambio.
- **Hallazgos accionables.** Cada uno dice qué, dónde (párrafo) y, si se puede, la corrección exacta.
- **No invasivo.** Comentarios de Word al margen: el texto no se toca y se revisa con la herramienta
  que el equipo ya usa.
- **Control externo.** El cruce con el Informe de Sesión permite decidir qué lado de una
  contradicción está mal.
- **Privado y local.** El diario no sale de la computadora; no hay servicios en la nube ni modelos
  de IA externos.
- **Rápido.** Menos de un segundo para el diario; el veredicto es casi instantáneo.
- **Tres formas de uso** sobre el mismo motor: web, CLI (incluye procesamiento por lotes de
  carpetas) y librería.
- **Pocas dependencias** (4 paquetes) y sin base de datos ni servidor que mantener.
- **Muy bien documentado**: reglas, decisiones, cifras, errores reales y guía de mantenimiento.

## 10. Desventajas y limitaciones

- **Dependiente del formato actual.** Las reglas son heurísticas basadas en regex: un cambio de
  plantilla (nuevo encabezado, otra fórmula de apertura) puede romper la detección de zonas. Los
  controles `ZONA_*`, `ESTILO`, `EXPTE_NIVEL` y `PUNTO_SALTO` suelen ser los primeros en delatarlo.
- **Específico de esta Cámara.** "En Posadas", el formato "APELLIDO, Nombres", la clave
  "C.R./D." y las 40 bancas están en el código: no se traslada a otra legislatura sin trabajo.
- **No verifica lo que no está en el .docx**: que lo transcripto sea lo que se dijo (no hay audio),
  las páginas del índice, las votaciones nominales.
- **El texto de leyes y sobre tablas del debate (Z2)** todavía no se compara con su sanción
  (`TEXTO_SANCION` sólo cubre los dictámenes de Z4).
- **El padrón es una fuente curada a mano** y algunas fechas de reemplazo están inferidas
  "entre dos sesiones". Si no se actualiza, aparecen falsos `ASISTENCIA_*`.
- **La similitud de temas es léxica** (bolsa de palabras): no reconoce sinónimos ni paráfrasis.
- **Las pruebas dependen del corpus real**, que está fuera del repositorio, y de la intranet o del
  caché de PDFs.
- **Leer el informe es lento** (~11 s) y la intranet sólo resuelve dentro de la red de la Cámara.
- **Un solo módulo grande** (`estructura_diario.py`, 1.370 líneas) concentra lectura, parser,
  padrón, controles, anotación y CLI.
- **Sin autenticación**: pensado como herramienta de escritorio de un solo usuario.

---

## 11. Oportunidades de mejora

Ordenadas por relación beneficio / esfuerzo.

### Rápidas (higiene y robustez)

1. ~~Agregar un `.gitignore`~~ **Hecho (2026-12-09).** Ignora `__pycache__/`, comprimidos,
   entornos virtuales, `*_REVISADO.docx`, `padron_propuesto.json` y temporales de Word. Queda por
   decidir si los diarios de muestra (.docx) van con Git LFS.
2. ~~Fijar versiones en `requirements-revisor.txt`~~ **Hecho (2026-12-09).** Antes declaraba
   `streamlit>=1.40`, pero el código usa `st.dataframe(width="stretch")`, que es de versiones
   posteriores. La versión anterior quedó en la etiqueta git `revisor-2026-12-09`.
3. **Actualizar `DESARROLLO.md` §1**, que dice "No es un repositorio git": ahora lo es, y el flujo de
   respaldo puede pasar a ramas y commits.
4. **Clave de caché de `docx_anotado`.** Hoy es `avisos + origen del informe`; si se suben dos PDF
   distintos con el mismo nombre, se descarga el .docx anotado con los hallazgos anteriores. Incluir
   un hash de los hallazgos en la clave.
5. **`ttl` en `informe_pdf`.** Si el informe se republica en la intranet, la web sigue usando el
   viejo hasta reiniciar.
6. **Escuchar sólo en `localhost` por defecto** con un `.streamlit/config.toml`
   (`[server] address = "localhost"`), salvo que se quiera compartir en la red a propósito.
7. **Lanzador para usuarios no técnicos**: un `revisor.bat` que active el entorno y ejecute
   `streamlit run`, en la línea de `reconectar-diarios.bat`.

### De mediano plazo (funcionalidad)

8. **Acelerar la lectura del informe**: guardar el `Informe` ya parseado en disco (además de la
   caché de memoria), ajustar `table_settings` de pdfplumber o probar `pypdfium2` para el texto.
9. **Proponer las correcciones como control de cambios de Word**, no sólo como comentarios: los
   mensajes ya traen el `*Ver` correcto.
10. **Pruebas unitarias con fixtures chicos** (párrafos armados a mano) para correr sin el corpus,
    y CI (GitHub Actions) que las ejecute en cada push.
11. **Comparar el texto de leyes y sobre tablas del debate (Z2)** con su sanción.
12. **Cruzar el Boletín del diario con el PDF del Boletín de Asuntos Entrados** y con el Plan de
    Labor, con el mismo esquema que el informe de sesión.
13. **Controlar el destino de cada expediente del Boletín** ("-A la Comisión de …").
14. **Editor del padrón en la web** (pestaña de administración) con validación de fechas, en vez de
    editar el JSON a mano.
15. **Umbrales configurables** (`UMBRAL_TEXTO`, `UMBRAL_TEMA`, `UMBRAL_ERRATA`) desde un archivo de
    configuración, para calibrar sin tocar código.
16. **Generar el .docx anotado bajo demanda** (botón "Preparar") en lugar de en cada ejecución.

### De largo plazo (arquitectura y producto)

17. **Partir `estructura_diario.py`** en `lectura`, `parser`, `padron`, `controles/` (un módulo por
    familia) y `anotar`, y declarar los controles como un registro (`@control("FECHA", ...)`) para
    que agregar uno no implique tocar la función gigante `controlar()`.
18. **Historial de revisiones**: guardar cada corrida (diario, fecha, hallazgos) para ver la
    evolución de la calidad por sesión y por tipo de error.
19. **Servicio compartido en la intranet** (Docker + autenticación) si lo van a usar varias personas.
20. **Similitud semántica** para `INF_TEMA` y `TEXTO_SANCION` (embeddings locales), manteniendo
    la léxica como base explicable.
21. **Integración con LEGIS-AI**: el padrón por mandato y la clave de sanción pueden reemplazar
    lógica duplicada allí.
22. Renombrar `hallazgos_50_diarios.csv` (hoy son 56).

---

## 12. Estructura del repositorio

| Archivo / carpeta | Qué es |
|---|---|
| `revisor_diario.py` | **La web** (Streamlit). Punto de entrada principal |
| `modo_demo.py`, `Dockerfile`, `.dockerignore` | Modo demostración de la web y su publicación (§2.1) |
| `revisor/` | **El motor**, como paquete: `nucleo/` (lo común a todos los tipos de documento), `documentos/` (uno por tipo: hoy `diario.py` y `boletin.py`, e `informe_sesion.py` para el cruce), `registro.py` (tipos y detección) y `__main__.py` (`python -m revisor`) |
| `estructura_diario.py` | Alias de `revisor/documentos/diario.py`: `import estructura_diario` y `python estructura_diario.py …` siguen funcionando |
| `informe_sesion.py` | Alias de `revisor/documentos/informe_sesion.py` |
| `padron_diputados.json` | Mandatos de diputados con `desde`/`hasta`. **Se edita a mano** |
| `requirements-revisor.txt` | Dependencias del revisor, con versiones fijas |
| `respaldo/revisor_2026-12-10/` | Copia autosuficiente del revisor de la versión `revisor-2026-12-10` (ver su `LEEME.md`). Se corre con `streamlit run respaldo\revisor_2026-12-10\revisor_diario.py`. La versión anterior está en la etiqueta `revisor-2026-12-09` |
| `revisor-diario/` | Copia del revisor del 28-09-2026 traída de LEGIS-AI (`docs\revisor-diario`): los tres `.md` y `fuente/` con el código, las corridas y las herramientas. Es igual a la raíz salvo `requirements-revisor.txt`, que ahí no tiene versiones fijas |
| `fase1-*.txt` | Análisis exploratorio (jul-2026) del diario del 15-06-2023 y su PDF: estilos, macroestructura, segmentos, oradores, mapa de páginas .docx → PDF y fuentes del PDF. Varios están en Windows-1252, no en UTF-8 |
| `respaldo/diarios/` | **Sólo local, no está en git** (el repo es público). Copia de los 56 diarios del corpus (656 MB) con `MANIFIESTO.sha256` para verificarla y un `LEEME.md` que explica cómo usarla en lugar del corpus original (`$env:DIARIOS`) |
| `.gitignore` | Lo que no se versiona: cachés de Python, comprimidos, `respaldo/diarios/`, salidas generadas, temporales de Word |
| `herramientas/` | `probar.py`, `calibrar_informes.py`, `calibrar_boletines.py`, `calibrar_vt.py`, `armar_corpus.py`, `comparar_corridas.py`, `proponer_padron.py`, `reporte_errores.py`, `reporte_informes.py`; `informes/` = caché de PDFs |
| `corpus/` | **Sólo local, no está en git.** `corpus/bae/` (Boletines) y `corpus/vt/` (versiones taquigráficas), copiados de Z: para calibrar: sin duplicados, con nombres neutros; `ORIGEN.csv` dice de qué archivo salió cada uno. Se arman con `armar_corpus.py --tipo bae` o `--tipo vt` |
| `reportes/errores_diarios.md` | **Los errores de cada diario**, por fecha, para corregirlos o informarlos. Se regenera con `reporte_errores.py` |
| `reportes/errores_informes.md` | **El cruce de cada informe de sesión** con su diario, y los errores de los propios informes para informar a Asuntos Parlamentarios. Se regenera con `reporte_informes.py` |
| `hallazgos_50_diarios.csv` | Corrida de referencia sobre los 56 diarios del corpus (regenerada el 10-12-2026) |
| `hallazgos_informes_sesion.csv` | Corrida de referencia del cruce con 31 informes |
| `hallazgos_informes_sesion.resumen.csv` | Resumen por informe de esa corrida: sanciones, coincidencias y los informes que no se cruzaron, con el motivo |
| `hallazgos_boletines.csv` | Corrida de referencia del revisor del Boletín: 34 Boletines sueltos y la zona del Boletín de 54 diarios |
| `hallazgos_vt.csv` | Corrida de referencia de la versión taquigráfica: 25 versiones y su cruce con 21 diarios (columna `cruce_con`) |
| `ESTRUCTURA_DIARIO.md` | **Qué** se controla en el diario: zonas, patrones, catálogo, cifras y errores reales |
| `ESTRUCTURA_BOLETIN.md` | Lo mismo para el Boletín de Asuntos Entrados |
| `ESTRUCTURA_VT.md` | Lo mismo para la versión taquigráfica y su cruce con el diario |
| `DESARROLLO.md` | **Cómo** está hecho: invariantes, decisiones, cómo agregar y verificar un control |
| `CAMBIOS.md` | Historial de cambios fechado |
| `DIARIO 25-06-2026 VT COMPLETA.docx` | Diario de muestra |
| `app.py`, `appV2.py`, `vt.py`, `vtV2.py`, `test_*.py`, `app_description.md` | Herramientas anteriores (copete vs. proyecto, título vs. dictamen) sobre los `.txt` del Boletín. Independientes del revisor |
| `*.txt` | Exportaciones de Boletines y versiones taquigráficas que usan las herramientas anteriores |
| `reconectar-diarios.bat` | Reconecta la unidad de red `Z:` del almacén de diarios |

---

## 13. Solución de problemas

| Síntoma | Causa / solución |
|---|---|
| Acentos como `�` o `UnicodeEncodeError` en la consola | `$env:PYTHONIOENCODING="utf-8"` antes de correr el CLI o las herramientas |
| "No se pudo obtener el informe '402'" | Fuera de la red de la Cámara `parlamentario.crm` no resuelve: subir el PDF, o usar el de `herramientas\informes\` |
| "El informe es de otra sesión: no se cruzó" | El informe no corresponde a la fecha del diario: verificar el número |
| Cambié un control y la web muestra lo mismo | Es la caché: tecla **C** en la web (o menú ⋮ → *Clear cache*), o reiniciar `streamlit run` |
| La pestaña Asistencia dice que no hay padrón | No hay mandatos vigentes para esa fecha en `padron_diputados.json`, o la portada no trae "Diputados Presentes / Ausentes" |
| Aparece `ASISTENCIA_AJENO` / `ASISTENCIA_FALTA` sin motivo | El padrón está desactualizado: cargar el `hasta` de quien salió y la fila de quien entró |
| "No se pudo leer el archivo" | El .docx no es un diario o está dañado más allá de las imágenes (las imágenes rotas ya se reparan solas) |
| `Port 8501 is already in use` | `streamlit run revisor_diario.py --server.port 8502` |
| El diario pesa más de 200 MB | `--server.maxUploadSize 500` |
| Muchos `ZONA_*`, `ESTILO` o `PUNTO_SALTO` de golpe | Probablemente cambió la plantilla del diario: ver [DESARROLLO.md §7](DESARROLLO.md) |

---

## 14. Documentación relacionada

- [ESTRUCTURA_VT.md](ESTRUCTURA_VT.md): la versión taquigráfica, sus controles y el cruce con el
  diario de la misma sesión, con las convenciones de edición medidas.
- [ESTRUCTURA_BOLETIN.md](ESTRUCTURA_BOLETIN.md): estructura del Boletín de Asuntos Entrados, sus
  controles, las cifras medidas en 88 Boletines y los errores reales encontrados.
- [ESTRUCTURA_DIARIO.md](ESTRUCTURA_DIARIO.md): estructura del diario, reglas de cada control,
  cifras medidas y errores reales encontrados.
- [DESARROLLO.md](DESARROLLO.md): guía para mantener y ampliar el revisor (invariantes, decisiones,
  cómo agregar un control, cómo verificar un cambio, mantenimiento periódico).
- [CAMBIOS.md](CAMBIOS.md): historial de versiones.
- [app_description.md](app_description.md): la herramienta anterior de comparación copete vs.
  proyecto (`app.py`).
