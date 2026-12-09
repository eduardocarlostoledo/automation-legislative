"""
Versión refactorizada de vt.py para comparar título enumerado vs DICTAMEN vs PROYECTO.

Mejoras respecto a la versión inicial:
- Extrae múltiples secciones: título, dictamen, proyecto, sanción.
- Separación de responsabilidades entre parsing, análisis y UI.
- Uso de un modelo de datos para los resultados.
- Validación de patrones de sanción.
- Mejor matching combinando keywords de dictamen y proyecto.
- Exportación a CSV con BOM UTF-8.
"""

from __future__ import annotations

import csv
import io
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import List, Set, Tuple

import pandas as pd
import streamlit as st

try:
    from nltk.stem import SnowballStemmer
    STEMMER = SnowballStemmer('spanish')
except Exception:
    STEMMER = None


STOPWORDS = {
    'de', 'la', 'el', 'y', 'en', 'a', 'los', 'del', 'se', 'al', 'por', 'que', 'con', 'para',
    'su', 'las', 'una', 'un', 'como', 'es', 'lo', 'este', 'esta', 'mas', 'o', 'sus', 'entre',
    'son', 'fue', 'ha', 'han', 'si', 'no', 'desde', 'hasta', 'sobre', 'ante', 'contra',
}

BOILERPLATE_TERMS = {
    'primero', 'segundo', 'tercero', 'cuarto', 'quinto', 'articulo', 'articulos',
    'ley', 'proyecto', 'declaracion', 'comunicacion', 'resolucion', 'dictamen', 'comision',
}

GENERIC_DOCUMENT_TERMS = {'proyecto', 'ley', 'declaracion', 'comunicacion', 'resolucion', 'articulo'}

ENTRY_RE = re.compile(r'(?:\n|\A)\s*(\d{1,5})\s*[-–—]\s*([^\n]{3,200})', re.MULTILINE)
DICTAMEN_RE = re.compile(r'DICTAMEN\s+DE\s+COMISI[OÓ]N(.+?)(?=PROYECTO|PRIMERO|\Z)', re.IGNORECASE | re.DOTALL)
PROYECTO_RE = re.compile(r'PROYECTO\s+DE\s+(?:LEY|DECLARACI[OÓ]N|COMUNICACI[OÓ]N|RESOLUCI[OÓ]N)(.+?)(?=PRIMERO|\Z)', re.IGNORECASE | re.DOTALL)
PRIMERO_RE = re.compile(r'PRIMERO\s*:\s*(.+?)(?=SEGUNDO|$)', re.IGNORECASE | re.DOTALL)

SANCION_PATTERNS = {
    'ley': re.compile(r'LEY\s+(?:VI+|V?IV?|IX|XL|XC|L?X?C?)\s*[-–]\s*N[°º]?\s*(\d+)', re.IGNORECASE),
    'declaracion': re.compile(r'C\.R\./D\.\s+(?:S/T\s+)?([A-Z0-9\-/]+)', re.IGNORECASE),
    'resolucion': re.compile(r'C\.R\./R\.\s+([A-Z0-9\-/]+)', re.IGNORECASE),
}

SANCION_REFERENCE = re.compile(r'\b(?:VER|Ver)\s+(?:LEY|Declaraci[óo]n|Resoluci[óo]n|Comunicaci[óo]n|Benepl[áa]cito).*?(?:AP[ÉE]NDICE|Ap[ée]ndice)', re.IGNORECASE)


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
    toks = tokens(text, min_len)
    if STEMMER:
        return {STEMMER.stem(w) for w in toks}
    return toks


def read_corpus_bytes(b: bytes) -> str:
    for enc in ('utf-8', 'latin-1', 'cp1252'):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            continue
    return b.decode('utf-8', errors='replace')


def split_entries(content: str) -> List[Tuple[str, str, int, int]]:
    """Extract entries as (id, title, start_offset, end_offset)."""
    matches = list(ENTRY_RE.finditer(content))
    entries = []
    for i, m in enumerate(matches):
        num = m.group(1).strip()
        title = m.group(2).strip()
        start = m.start()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(content)
        entries.append((num, title, start, end))
    return entries


def extract_section(block: str, pattern: re.Pattern) -> str:
    """Extract a section matching the pattern."""
    m = pattern.search(block)
    if not m:
        return ''
    text = m.group(1).strip() if m.lastindex and m.lastindex >= 1 else m.group(0).strip()
    # limit to first 500 chars or first structural break
    text = re.split(r'\b(?:SEGUNDO|TERCERO|ARTICULO)\b\s*:', text, flags=re.IGNORECASE)[0]
    text = text[:500].strip()
    return text


def detect_sanction_type(block: str) -> str:
    """Detect document type from sanction patterns."""
    if SANCION_PATTERNS['ley'].search(block):
        return 'LEY'
    if SANCION_PATTERNS['resolucion'].search(block):
        return 'RESOLUCION'
    if SANCION_PATTERNS['declaracion'].search(block):
        return 'DECLARACION'
    return 'DESCONOCIDO'


def has_sanction_reference(block: str) -> bool:
    """Check if block contains a sanction reference like 'Ver LEY ... Apéndice'."""
    return bool(SANCION_REFERENCE.search(block))


def assess_match(
    title: str,
    dictamen: str,
    proyecto: str,
    min_ratio: float = 0.4,
    min_count: int = 3,
    borderline: float = 0.55,
) -> Tuple[str, float, Set[str], List[str]]:
    """Assess match between title and combined dictamen+proyecto content."""
    t_stems = token_stems(title)
    t_stems_filtered = {s for s in t_stems if not s.isdigit()}

    combined = dictamen + ' ' + proyecto
    c_stems = token_stems(combined)

    inter = t_stems_filtered & c_stems
    ratio = len(inter) / len(t_stems_filtered) if t_stems_filtered else 1.0

    reasons: List[str] = []
    matched = False

    has_substantive_overlap = len(inter) >= min_count or (len(inter) >= 2 and ratio >= min_ratio)
    if has_substantive_overlap:
        matched = True
        reasons.append(f'stem_overlap={len(inter)}/{len(t_stems_filtered)} ({ratio:.0%})')

    if not matched:
        if combined.strip():
            verdict = 'BORDERLINE'
        else:
            verdict = 'MISMATCH'
    elif len(inter) < min_count and ratio < 0.75:
        verdict = 'BORDERLINE'
    elif ratio < borderline:
        verdict = 'BORDERLINE'
    else:
        verdict = 'MATCH'

    return verdict, ratio, inter, reasons


@dataclass
class AnalysisResult:
    id: str
    title: str
    verdict: str
    ratio: float
    sanction_type: str
    has_sanction_ref: bool
    dictamen_head: str
    proyecto_head: str
    matched_terms: str
    reasons: str


@st.cache_data(show_spinner=False)
def process_content(content: str, min_ratio: float, borderline: float) -> Tuple[List[AnalysisResult], dict]:
    """Process file content and return analysis results."""
    entries = split_entries(content)
    rows: List[AnalysisResult] = []
    counts = {'MATCH': 0, 'BORDERLINE': 0, 'MISMATCH': 0}

    for entry_id, title, start, end in entries:
        block = content[start:end]

        dictamen = extract_section(block, DICTAMEN_RE)
        proyecto = extract_section(block, PROYECTO_RE)
        primero = extract_section(block, PRIMERO_RE)

        content_for_match = dictamen or proyecto or primero
        if not content_for_match:
            content_for_match = block[min(200, len(block)) : min(400, len(block))]

        verdict, ratio, inter, reasons = assess_match(
            title,
            dictamen,
            proyecto,
            min_ratio=min_ratio,
            borderline=borderline,
        )

        sanction_type = detect_sanction_type(block)
        has_sanction_ref = has_sanction_reference(block)

        counts[verdict] += 1

        rows.append(
            AnalysisResult(
                id=entry_id,
                title=title,
                verdict=verdict,
                ratio=ratio,
                sanction_type=sanction_type,
                has_sanction_ref=has_sanction_ref,
                dictamen_head=re.sub(r'\s+', ' ', dictamen)[:150],
                proyecto_head=re.sub(r'\s+', ' ', proyecto)[:150],
                matched_terms=' '.join(sorted(inter)),
                reasons='; '.join(reasons) if reasons else '',
            )
        )

    return rows, counts


def make_csv_bytes(rows: List[AnalysisResult]) -> bytes:
    """Generate CSV export with UTF-8 BOM for Excel compatibility."""
    sio = io.StringIO()
    writer = csv.writer(sio, delimiter=';')
    writer.writerow([
        'id', 'titulo', 'veredicto', 'ratio', 'tipo_sancion', 'tiene_ref_sancion',
        'matched_terms', 'razones', 'dictamen', 'proyecto'
    ])
    for row in rows:
        writer.writerow([
            row.id,
            row.title,
            row.verdict,
            f'{row.ratio:.2f}',
            row.sanction_type,
            'Sí' if row.has_sanction_ref else 'No',
            row.matched_terms,
            row.reasons,
            row.dictamen_head,
            row.proyecto_head,
        ])
    return sio.getvalue().encode('utf-8-sig')


def build_dataframe(rows: List[AnalysisResult]) -> pd.DataFrame:
    """Build display dataframe from results."""
    if not rows:
        return pd.DataFrame(columns=['ID', 'Título', 'Veredicto', 'Ratio', 'Tipo Sanción', 'Ref. Sanción'])

    data = [
        {
            'id': row.id,
            'titulo': row.title,
            'veredicto': row.verdict,
            'ratio': row.ratio,
            'sancion_type': row.sanction_type,
            'has_sanction_ref': row.has_sanction_ref,
            'matched_terms': row.matched_terms,
            'razones': row.reasons,
            'dictamen_head': row.dictamen_head,
            'proyecto_head': row.proyecto_head,
        }
        for row in rows
    ]
    df = pd.DataFrame(data)
    df_display = df.rename(columns={
        'id': 'ID',
        'titulo': 'Título',
        'veredicto': 'Veredicto',
        'ratio': 'Ratio',
        'sancion_type': 'Tipo Sanción',
        'has_sanction_ref': 'Ref. Sanción',
        'matched_terms': 'Términos',
        'razones': 'Razones',
    })
    df_display['Ratio'] = df_display['Ratio'].map(lambda x: f'{x:.2f}')
    df_display['Ref. Sanción'] = df_display['Ref. Sanción'].map(lambda x: 'Sí' if x else 'No')
    return df_display


def render_results(rows: List[AnalysisResult], counts: dict) -> None:
    """Render results in Streamlit UI."""
    if not rows:
        st.error('No se detectaron entradas numeradas en el archivo.')
        return

    priority = {'MISMATCH': 0, 'BORDERLINE': 1, 'MATCH': 2}
    rows_sorted = sorted(rows, key=lambda r: (priority.get(r.verdict, 3), r.ratio))

    df_display = build_dataframe(rows_sorted)

    st.subheader('Resultados')
    st.write(f"Total: {len(rows_sorted)} — Match: {counts['MATCH']} | Borderline: {counts['BORDERLINE']} | Mismatch: {counts['MISMATCH']}")
    st.dataframe(df_display[['ID', 'Veredicto', 'Ratio', 'Tipo Sanción', 'Ref. Sanción', 'Título']])

    csv_bytes = make_csv_bytes(rows_sorted)
    st.download_button(
        'Descargar CSV (Excel compatible)',
        data=csv_bytes,
        file_name='vt_resultados.csv',
        mime='text/csv',
    )


def main() -> None:
    st.title('VT V2 — Comparador Título vs Dictamen vs Proyecto')

    st.sidebar.header('Configuración')
    min_ratio = st.sidebar.slider('min_ratio', 0.0, 1.0, 0.40, 0.01)
    borderline = st.sidebar.slider('borderline', 0.0, 1.0, 0.55, 0.01)

    uploaded = st.file_uploader('Sube el archivo .txt (arrastrar y soltar)', type=['txt'])
    if uploaded is None:
        st.info('Sube un archivo .txt para empezar.')
        return

    content = read_corpus_bytes(uploaded.read())
    if not content.strip():
        st.error('El archivo está vacío o no pudo decodificarse correctamente.')
        return

    if st.button('Procesar'):
        with st.spinner('Procesando...'):
            rows, counts = process_content(content, min_ratio, borderline)

        render_results(rows, counts)


if __name__ == '__main__':
    main()
