"""vt.py
Script ligero para comparar el "copete" enumerado (p. ej. "170 - DECLARACION ...")
con el primer artículo `PRIMERO:` del bloque siguiente y devolver
veredicto: MATCH | BORDERLINE | MISMATCH.

Uso:
  python vt.py archivo.txt

Salida: lista en consola con id, título y veredicto.
"""
from pathlib import Path
import re
import unicodedata
from typing import List, Tuple, Set

import streamlit as st
import pandas as pd

try:
    from nltk.stem import SnowballStemmer
except Exception:
    SnowballStemmer = None


def strip_accents(s: str) -> str:
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')


def normalize(s: str) -> str:
    s = strip_accents(s.lower())
    s = re.sub(r'[^a-z0-9\s]', ' ', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


STOPWORDS = {
    'de','la','el','y','en','a','los','del','se','al','por','que','con','para',
    'su','las','una','un','como','es','lo','este','esta','mas','o','sus','entre',
}


def tokens(text: str, min_len: int = 4) -> Set[str]:
    return {w for w in normalize(text).split() if len(w) >= min_len and w not in STOPWORDS}


def token_stems(text: str, min_len: int = 4) -> Set[str]:
    toks = tokens(text, min_len)
    if SnowballStemmer:
        stemmer = SnowballStemmer('spanish')
        return {stemmer.stem(w) for w in toks}
    # fallback: use tokens as pseudo-stems
    return toks


ENTRY_RE = re.compile(r'(?:\n|\A)\s*(\d{1,5})\s*[-–—]\s*([^\n]{3,200})', re.MULTILINE)
FIRST_ART_RE = re.compile(r'PRIMERO\s*:\s*(.+)', re.IGNORECASE | re.DOTALL)


def read_file_bytes(p: Path) -> str:
    b = p.read_bytes()
    for enc in ('utf-8', 'latin-1', 'cp1252'):
        try:
            return b.decode(enc)
        except Exception:
            continue
    return b.decode('utf-8', errors='replace')


def split_entries(content: str) -> List[Tuple[str, str, int, int]]:
    # returns list of (id, title, start, end)
    matches = list(ENTRY_RE.finditer(content))
    entries = []
    for i, m in enumerate(matches):
        num = m.group(1).strip()
        title = m.group(2).strip()
        start = m.start()
        end = matches[i+1].start() if i+1 < len(matches) else len(content)
        entries.append((num, title, start, end))
    return entries


def find_primero(block: str) -> str:
    m = FIRST_ART_RE.search(block)
    if not m:
        return ''
    s = m.group(1).strip()
    # limit to next sentence/paragraph (until blank line or next ALL-CAPS header)
    # stop at two newlines
    s = re.split(r'\n\s*\n', s)[0]
    # if there are other tag markers like SEGUNDO: trim
    s = re.split(r'\bSEGUNDO\b\s*:', s, flags=re.IGNORECASE)[0]
    return s.strip()


def assess_match_short(title: str, primero: str, min_ratio: float = 0.4, min_count: int = 3, borderline: float = 0.55):
    t_stems = token_stems(title)
    t_stems = {s for s in t_stems if not s.isdigit()}
    p_stems = token_stems(primero)
    inter = t_stems & p_stems
    ratio = len(inter) / len(t_stems) if t_stems else 0.0
    if ratio >= min_ratio or len(inter) >= min_count:
        if ratio < borderline:
            return 'BORDERLINE', ratio, inter
        return 'MATCH', ratio, inter
    return 'MISMATCH', ratio, inter


def process(content: str):
    entries = split_entries(content)
    results = []
    for num, title, start, end in entries:
        block = content[start:end]
        primero = find_primero(block)
        verdict, ratio, inter = assess_match_short(title, primero)
        results.append({'id': num, 'title': title, 'verdict': verdict, 'ratio': ratio, 'primero': primero})
    return results


def main():
    st.title('VT — Comparador Copete Enumerado vs PRIMERO')

    st.sidebar.header('Configuración')
    min_ratio = st.sidebar.slider('min_ratio', 0.0, 1.0, 0.40, 0.01)
    borderline = st.sidebar.slider('borderline', 0.0, 1.0, 0.55, 0.01)

    uploaded = st.file_uploader('Sube el archivo .txt (arrastrar y soltar)', type=['txt'])

    if not uploaded:
        st.info('Sube un archivo .txt para empezar.')
        return

    b = uploaded.read()
    content = read_file_bytes(Path('.')) if False else None
    # decode bytes similarly to read_file_bytes
    for enc in ('utf-8', 'latin-1', 'cp1252'):
        try:
            content = b.decode(enc)
            break
        except Exception:
            continue
    if content is None:
        content = b.decode('utf-8', errors='replace')

    if st.button('Procesar'):
        with st.spinner('Procesando...'):
            results = process(content)

        if not results:
            st.warning('No se detectaron entradas numeradas en el archivo.')
            return

        counts = {'MATCH': 0, 'BORDERLINE': 0, 'MISMATCH': 0}
        for r in results:
            counts[r['verdict']] = counts.get(r['verdict'], 0) + 1

        st.write(f"Total: {len(results)} — Match: {counts['MATCH']} | Borderline: {counts['BORDERLINE']} | Mismatch: {counts['MISMATCH']}")

        df = pd.DataFrame(results)
        df_display = df.rename(columns={
            'id': 'ID', 'title': 'Título', 'verdict': 'Veredicto', 'ratio': 'Ratio', 'primero': 'PRIMERO'
        })
        df_display['Ratio'] = df_display['Ratio'].map(lambda x: f"{x:.2f}")

        st.dataframe(df_display[['ID', 'Veredicto', 'Ratio', 'Título', 'PRIMERO']])


if __name__ == '__main__':
    main()
