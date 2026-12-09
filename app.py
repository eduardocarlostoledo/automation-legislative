"""
Streamlit app para comparar "copete" vs "proyecto" en expedientes legislativos.

Dependencias (instalar vía pip):
  pip install streamlit nltk pandas

Ejecutar:
  streamlit run app.py

Esta aplicación permite subir un archivo .txt, ajustar umbrales, revisar
los veredictos ordenados para priorizar revisiones y descargar un CSV
separado por punto y coma compatible con Excel en español.
"""
from pathlib import Path
import re
import unicodedata
import csv
import io
from typing import List, Tuple, Set

import streamlit as st
import pandas as pd
from nltk.stem import SnowballStemmer


# ----------------------- Constantes y configuración -----------------------
DEFAULT_MIN_RATIO = 0.40
DEFAULT_BORDERLINE = 0.55

STOPWORDS = {
    'de','la','el','y','en','a','los','del','se','al','por','que','con','para',
    'su','las','una','un','como','es','lo','este','esta','mas','o','sus','entre',
    'son','fue','ha','han','si','no','desde','hasta','sobre','ante','contra','le',
    'les','sea','ser','tal','tales','mismo','misma','mismos','mismas','otro','otra',
    'otros','otras','ese','esa','eso','esos','esas','aquel','aquella','aquellos',
    'aquellas','muy','dicho','dicha','dichos','dichas','sin','mediante','tras',
    'segun','cuando','donde','cual','cuales','etc','ello','ella','ellos','ellas'
}

STRUCTURAL = {
    'expte','proyecto','ley','declaracion','comunicacion','resolucion',
    'diputado','diputada','diputados','diputadas','comision','comisiones',
    'proponiendo','asuntos','provincia','provincial','articulo','articulos',
    'camara','representantes','sanciona','fuerza','presente','poder','ejecutivo',
    'acompanantes','acompanante','remitir','copia','primero','segundo','tercero',
    'cuarto','quinto','tercera','cuarta','quinta','dip','declarar','declarando',
    'declara','comunica','expresando','beneplacito','interes',
}

BOILERPLATE_PHRASES = {
    'poder ejecutivo', 'poder ejecutivo provincial', 'poder ejecutivo nacional',
    'camara de representantes', 'honorable camara', 'interes provincial',
    'interes provincial la', 'provincia de misiones', 'estado nacional',
    'estado provincial', 'ministerio de', 'consejo general',
    'la camara', 'la provincia', 'cuerpo legislativo',
}

PROJ_TYPE_RE = re.compile(
    r'PROYECTOS? DE (LEY|DECLARAC[IÍ][OÓ]N|COMUNICACI[OÓ]N|RESOLUCI[OÓ]N)',
    re.IGNORECASE,
)
EXPTE_RE = re.compile(
    r'EXPTE\.\s*([A-Z]-\d+/\d+)[.\-–\s]*'
    r'(PROYECTOS? DE (?:LEY|DECLARAC[IÍ][OÓ]N|COMUNICACI[OÓ]N|RESOLUCI[OÓ]N))?',
    re.IGNORECASE,
)
COMMISSION_RE = re.compile(r'[-–]?\s*A LA COMISI[OÓ]N', re.IGNORECASE)


# ----------------------- Inicializaciones globales -----------------------
# SnowballStemmer de NLTK para español (más robusto que el stem casero)
STEMMER = SnowballStemmer('spanish')
# Cálculo una sola vez para optimización CPU
STRUCTURAL_STEMS = {STEMMER.stem(w) for w in STRUCTURAL}


# ----------------------- Utilidades de texto -----------------------
def strip_accents(s: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def normalize(s: str) -> str:
    s = strip_accents(s.lower())
    s = re.sub(r'[^a-z0-9\s]', ' ', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


def tokens(text: str, min_len: int = 4) -> Set[str]:
    return {w for w in normalize(text).split() if len(w) >= min_len and w not in STOPWORDS}


def token_stems(text: str, min_len: int = 4) -> Set[str]:
    return {STEMMER.stem(w) for w in tokens(text, min_len)}


def read_corpus_bytes(b: bytes) -> str:
    for enc in ('utf-8', 'latin-1', 'cp1252'):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode('utf-8', errors='replace')


def normalize_proj_type(raw: str) -> str:
    if not raw:
        return ''
    n = strip_accents(raw.upper())
    if 'LEY' in n:
        return 'LEY'
    if 'DECLARAC' in n:
        return 'DECLARACION'
    if 'COMUNICAC' in n:
        return 'COMUNICACION'
    if 'RESOLUC' in n:
        return 'RESOLUCION'
    return n


def split_expedientes(content: str) -> List[Tuple[str, str, str]]:
    matches = list(EXPTE_RE.finditer(content))
    blocks = []
    for i, m in enumerate(matches):
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        exp_id = m.group(1).upper()
        proj_type = normalize_proj_type(m.group(2))
        blocks.append((exp_id, proj_type, content[start:end]))
    return blocks


def split_copete_proyecto(block: str) -> Tuple[str, str]:
    m = COMMISSION_RE.search(block)
    if m:
        nl = block.find('\n', m.end())
        cut = nl if nl != -1 else len(block)
        return block[:cut].strip(), block[cut:].strip()
    pm = list(PROJ_TYPE_RE.finditer(block))
    if len(pm) >= 2:
        return block[:pm[1].start()].strip(), block[pm[1].start():].strip()
    return block.strip(), ''


def copete_for_comparison(copete: str) -> str:
    m = COMMISSION_RE.search(copete)
    return copete[:m.start()].strip() if m else copete


def quoted_phrases_match(copete: str, proyecto: str) -> Tuple[bool, str]:
    proy_norm = normalize(proyecto)
    for q in re.findall(r'["“”]([^"“”]{3,200})["“”]', copete):
        qn = normalize(q)
        if qn and qn in proy_norm:
            return True, q
    return False, None


def capitalized_phrases_match(copete: str, proyecto: str) -> Tuple[bool, str]:
    """Detecta frases significativas en mayúsculas o Title Case antes de
    normalizar todo el texto a minúsculas. Esto captura casos donde el copete
    completo viene en MAYÚSCULAS.
    """
    proy_norm = normalize(proyecto)
    candidates = set()
    # Secuencias en MAYÚSCULAS (palabras de al menos 2 letras, >=2 palabras)
    upattern = r'([A-ZÁÉÍÓÚÑ]{2,}(?:\s+[A-ZÁÉÍÓÚÑ]{2,}){1,})'
    for m in re.findall(upattern, copete):
        candidates.add(m.strip())
    # Secuencias en Title Case
    tpattern = r'([A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,}(?:\s+[A-ZÁÉÍÓÚÑ][a-záéíóúñ]{2,}){1,})'
    for m in re.findall(tpattern, copete):
        candidates.add(m.strip())

    for cp in candidates:
        cn = normalize(cp)
        if not cn or len(cn.split()) < 2:
            continue
        if cn in BOILERPLATE_PHRASES:
            continue
        if cn in proy_norm:
            return True, cp
    return False, None


def assess_match(copete: str, proyecto: str, min_ratio: float = DEFAULT_MIN_RATIO,
                 min_count: int = 4, borderline: float = DEFAULT_BORDERLINE):
    copete_core = copete_for_comparison(copete)
    c_stems = token_stems(copete_core) - STRUCTURAL_STEMS
    c_stems = {s for s in c_stems if not s.isdigit()}
    p_stems = token_stems(proyecto)
    inter = c_stems & p_stems
    missing = c_stems - p_stems
    ratio = len(inter) / len(c_stems) if c_stems else 1.0

    reasons = []
    matched = False

    if ratio >= min_ratio or len(inter) >= min_count:
        matched = True
        reasons.append(f'stem_overlap={len(inter)}/{len(c_stems)} ({ratio:.0%})')

    ok_q, q = quoted_phrases_match(copete_core, proyecto)
    if ok_q:
        matched = True
        reasons.append(f'quoted={q[:60]!r}')

    ok_cap, cap = capitalized_phrases_match(copete_core, proyecto)
    if ok_cap:
        matched = True
        reasons.append(f'phrase={cap[:60]!r}')

    if not matched:
        verdict = 'MISMATCH'
    elif ratio < borderline and not (ok_q or ok_cap):
        verdict = 'BORDERLINE'
    else:
        verdict = 'MATCH'

    return verdict, ratio, inter, missing, reasons


# ----------------------- Streamlit UI -----------------------
def process_content(content: str, min_ratio: float, borderline: float):
    blocks = split_expedientes(content)
    rows = []
    counts = {'MATCH': 0, 'BORDERLINE': 0, 'MISMATCH': 0}
    for exp_id, proj_type, block in blocks:
        copete, proyecto = split_copete_proyecto(block)
        verdict, ratio, inter, missing, reasons = assess_match(
            copete, proyecto, min_ratio=min_ratio, borderline=borderline
        )
        counts[verdict] += 1
        rows.append({
            'id': exp_id,
            'tipo': proj_type or '?',
            'verdict': verdict,
            'ratio': ratio,
            'matched_tokens': ' '.join(sorted(inter)),
            'missing_tokens': ' '.join(sorted(missing)),
            'reasons': '; '.join(reasons) if reasons else '',
            'copete_head': re.sub(r'\s+', ' ', copete)[:300],
        })
    return rows, counts


def make_csv_bytes(rows: List[dict]) -> bytes:
    sio = io.StringIO()
    w = csv.writer(sio, delimiter=';')
    w.writerow(['expte', 'tipo', 'veredicto', 'overlap_ratio',
                'matched_tokens', 'missing_tokens', 'razones', 'copete'])
    for r in rows:
        w.writerow([
            r['id'], r['tipo'], r['verdict'], f"{r['ratio']:.2f}",
            r['matched_tokens'], r['missing_tokens'], r['reasons'], r['copete_head']
        ])
    # Excel-friendly UTF-8 with BOM
    return sio.getvalue().encode('utf-8-sig')


def main():
    st.title('Comparador Copete vs Proyecto — Provincia de Misiones')

    st.sidebar.header('Configuración')
    min_ratio = st.sidebar.slider('min_ratio', 0.0, 1.0, DEFAULT_MIN_RATIO, 0.01)
    borderline = st.sidebar.slider('borderline', 0.0, 1.0, DEFAULT_BORDERLINE, 0.01)

    uploaded = st.file_uploader('Sube el archivo .txt (arrastrar y soltar)', type=['txt'])

    if uploaded is None:
        st.info('Sube un archivo .txt para empezar.')
        return

    b = uploaded.read()
    content = read_corpus_bytes(b)
    if not content.strip():
        st.error('El archivo está vacío o no pudo decodificarse correctamente.')
        return

    if st.button('Procesar'):
        with st.spinner('Procesando expedientes...'):
            rows, counts = process_content(content, min_ratio, borderline)

        if not rows:
            st.error('No se detectaron expedientes en el archivo.')
            return

        # Ordenar: prioridad por verdict (MISMATCH, BORDERLINE, MATCH), luego ratio ascendente
        priority = {'MISMATCH': 0, 'BORDERLINE': 1, 'MATCH': 2}
        rows_sorted = sorted(rows, key=lambda r: (priority.get(r['verdict'], 3), r['ratio']))

        df = pd.DataFrame(rows_sorted)
        # Presentar columnas con nombres en español y formato
        df_display = df.rename(columns={
            'id': 'ID', 'tipo': 'Tipo', 'verdict': 'Veredicto', 'ratio': 'Overlap Ratio',
            'matched_tokens': 'Matched Tokens', 'missing_tokens': 'Missing Tokens',
            'reasons': 'Razones', 'copete_head': 'Copete'
        })
        df_display['Overlap Ratio'] = df_display['Overlap Ratio'].map(lambda x: f"{x:.2f}")

        st.subheader('Resultados')
        st.write(f"Total: {len(rows)} — Match: {counts['MATCH']} | Borderline: {counts['BORDERLINE']} | Mismatch: {counts['MISMATCH']}")
        st.dataframe(df_display)

        csv_bytes = make_csv_bytes(rows_sorted)
        st.download_button('Descargar CSV (Excel compatible)', data=csv_bytes,
                           file_name='comparador_resultados.csv', mime='text/csv')


if __name__ == '__main__':
    main()
