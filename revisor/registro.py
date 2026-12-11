"""
Registro de los tipos de documento que sabe revisar el revisor.

Cada tipo (un módulo en revisor/documentos/) se registra con el mismo contrato:

    reconocer(parrafos) -> float     de 0 a 1: qué tanto parece un documento de este tipo. Se mide
                                     con señales del texto, no con el nombre del archivo.
    revisar(parrafos) -> Revision    lo parsea y corre sus controles.
    catalogo                         {código: qué controla}, para la web y los reportes.

Agregar un tipo de documento = escribir ese módulo e importarlo en revisor/documentos/__init__.py.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable

from .nucleo.hallazgos import Hallazgo
from .nucleo.lectura import Parrafo

# Debajo de este puntaje no se adivina el tipo: hay que indicarlo (--tipo en la línea de comandos)
UMBRAL_RECONOCER = 0.6


@dataclass(frozen=True)
class TipoDocumento:
    clave: str                                          # "diario"
    nombre: str                                         # "Diario de Sesión"
    reconocer: Callable[[list[Parrafo]], float]
    revisar: Callable[..., "Revision"]
    catalogo: dict[str, str] = field(default_factory=dict, hash=False, compare=False)


@dataclass
class Revision:
    tipo: TipoDocumento
    documento: Any                                      # lo que entendió el parser (un Diario, …)
    hallazgos: list[Hallazgo]
    resumen: str = ""                                   # qué detectó, en pocas líneas


_TIPOS: dict[str, TipoDocumento] = {}


def registrar(tipo: TipoDocumento) -> TipoDocumento:
    if tipo.clave in _TIPOS and _TIPOS[tipo.clave] is not tipo:
        raise ValueError(f"Ya hay un tipo de documento '{tipo.clave}'")
    _TIPOS[tipo.clave] = tipo
    return tipo


def tipos() -> list[TipoDocumento]:
    return list(_TIPOS.values())


def obtener(clave: str) -> TipoDocumento:
    if clave not in _TIPOS:
        raise KeyError(f"No hay un tipo de documento '{clave}'. Hay: {', '.join(_TIPOS) or 'ninguno'}")
    return _TIPOS[clave]


def detectar(parrafos: list[Parrafo]) -> tuple[TipoDocumento | None, dict[str, float]]:
    """(el tipo más probable o None, puntaje de cada tipo). None si ninguno llega al umbral o si
    dos empatan: mejor preguntar que revisar un documento con las reglas de otro."""
    puntajes = {clave: t.reconocer(parrafos) for clave, t in _TIPOS.items()}
    orden = sorted(puntajes, key=puntajes.get, reverse=True)
    if not orden or puntajes[orden[0]] < UMBRAL_RECONOCER:
        return None, puntajes
    if len(orden) > 1 and puntajes[orden[1]] == puntajes[orden[0]]:
        return None, puntajes
    return _TIPOS[orden[0]], puntajes
