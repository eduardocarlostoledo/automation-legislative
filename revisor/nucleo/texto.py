"""
Texto y numerales: normalización (sin acentos, minúsculas), números romanos, cardinales y
ordinales en palabras ("treinta y ocho", "quincuagésimo cuarto"), meses.
"""

from __future__ import annotations

import unicodedata

def sin_acentos(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def norm(t):
    return " ".join(sin_acentos(t).lower().split())


def romano(s):
    val = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}
    s = s.upper().strip()
    if not s or any(c not in val for c in s):
        return None
    total = 0
    for a, b in zip(s, s[1:] + " "):
        total += -val[a] if b in val and val[b] > val[a] else val[a]
    return total


_CARDINALES = {
    "un": 1, "uno": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6,
    "siete": 7, "ocho": 8, "nueve": 9, "diez": 10, "once": 11, "doce": 12, "trece": 13,
    "catorce": 14, "quince": 15, "dieciseis": 16, "diecisiete": 17, "dieciocho": 18,
    "diecinueve": 19, "veinte": 20, "veintiun": 21, "veintiuno": 21, "veintiuna": 21,
    "veintidos": 22, "veintitres": 23, "veinticuatro": 24, "veinticinco": 25,
    "veintiseis": 26, "veintisiete": 27, "veintiocho": 28, "veintinueve": 29, "treinta": 30,
    "cuarenta": 40, "cincuenta": 50, "sesenta": 60, "setenta": 70, "ochenta": 80,
    "noventa": 90, "cien": 100, "ciento": 100,
}


def cardinal(texto):
    """'treinta y ocho' -> 38, 'dos mil veintiseis' -> 2026. None si no parsea."""
    total = parcial = 0
    toks = [t for t in norm(texto).split() if t != "y"]
    if not toks:
        return None
    for t in toks:
        if t == "mil":
            total += (parcial or 1) * 1000
            parcial = 0
        elif t in _CARDINALES:
            parcial += _CARDINALES[t]
        else:
            return None
    return total + parcial


# Raices de ordinales. Se comparan sin acentos y sin la vocal final (primer/primero/primera).
_ORDINALES = [
    ("undecim", 11), ("duodecim", 12), ("vigesim", 20), ("trigesim", 30),
    ("cuadragesim", 40), ("quincuagesim", 50), ("sexagesim", 60), ("decim", 10),
    ("primer", 1), ("segund", 2), ("tercer", 3), ("cuart", 4), ("quint", 5), ("sext", 6),
    ("septim", 7), ("setim", 7), ("octav", 8), ("noven", 9),
]


def ordinal(texto):
    """'quincuagesimo cuarto' -> 54, 'decimotercera' -> 13, 'quinta' -> 5. None si no parsea."""
    total, hallado = 0, False
    for tok in norm(texto).split():
        resto = tok
        while resto:
            for raiz, v in _ORDINALES:
                if resto.startswith(raiz):
                    total += v
                    hallado = True
                    resto = resto[len(raiz):].lstrip("aoe")   # decimo|tercera, primer|a
                    break
            else:
                if resto not in ("", "o", "a", "er"):
                    return None
                resto = ""
    return total if hallado else None


MESES = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre")


def _mes(t):
    t = norm(t)
    t = "septiembre" if t == "setiembre" else t
    return MESES.index(t) + 1 if t in MESES else None


def es_mayuscula(t, umbral=0.8):
    letras = [c for c in t if c.isalpha()]
    return bool(letras) and sum(c.isupper() for c in letras) / len(letras) >= umbral


def romano_a_texto(n):
    tabla = [(100, "C"), (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    s = ""
    for v, r in tabla:
        while n >= v:
            s, n = s + r, n - v
    return s
