"""Telefones brasileiros (fixo e celular) com DDD.

Regras do Plano de Numeração (Resolução Anatel nº 749/2022):

* fixo (STFC): 8 dígitos, o primeiro entre 2 e 6;
* celular (SMP): 9 dígitos, o primeiro sendo 7, 8 ou 9;
* DDD (Código Nacional): 2 dígitos, entre os 67 códigos em uso.

São aceitas entradas com ou sem código do país (``+55``), parênteses, hífens,
pontos e espaços. Números especiais (0800, 0300, 4004, 190 etc.) não são
tratados por este módulo.
"""

from __future__ import annotations

import re

from validador_br._util import remover_separadores

__all__ = [
    "DDDS",
    "limpar",
    "ddd_valido",
    "validar",
    "eh_celular",
    "eh_fixo",
    "formatar",
]

#: Os 67 Códigos Nacionais (DDDs) em uso no Brasil.
DDDS: frozenset[str] = frozenset(
    [str(n) for n in range(11, 20)]
    + ["21", "22", "24", "27", "28"]
    + ["31", "32", "33", "34", "35", "37", "38"]
    + [str(n) for n in range(41, 50)]
    + ["51", "53", "54", "55"]
    + [str(n) for n in range(61, 70)]
    + ["71", "73", "74", "75", "77", "79"]
    + [str(n) for n in range(81, 90)]
    + [str(n) for n in range(91, 100)]
)

_FIXO = re.compile(r"[2-6][0-9]{7}")
_CELULAR = re.compile(r"[7-9][0-9]{8}")


def limpar(valor: str) -> str:
    """Remove pontuação e o código do país, devolvendo DDD + número.

    >>> limpar("+55 (11) 91234-5678")
    '11912345678'
    """
    numero = remover_separadores(valor, extras="()+")
    if len(numero) in (12, 13) and numero.startswith("55"):
        numero = numero[2:]
    return numero


def ddd_valido(ddd: str | int) -> bool:
    """Indica se ``ddd`` é um dos 67 DDDs em uso."""
    return str(ddd) in DDDS


def _separar(valor: str) -> tuple[str, str] | None:
    if not isinstance(valor, str):
        return None
    numero = limpar(valor)
    if not numero.isdigit() or len(numero) not in (10, 11):
        return None
    ddd, assinante = numero[:2], numero[2:]
    if not ddd_valido(ddd):
        return None
    return ddd, assinante


def eh_celular(valor: str) -> bool:
    """Indica se ``valor`` é um celular válido (DDD + 9 dígitos começando por 7, 8 ou 9)."""
    partes = _separar(valor)
    return partes is not None and bool(_CELULAR.fullmatch(partes[1]))


def eh_fixo(valor: str) -> bool:
    """Indica se ``valor`` é um fixo válido (DDD + 8 dígitos começando de 2 a 6)."""
    partes = _separar(valor)
    return partes is not None and bool(_FIXO.fullmatch(partes[1]))


def validar(valor: str) -> bool:
    """Indica se ``valor`` é um telefone fixo ou celular válido, com DDD.

    >>> validar("(11) 91234-5678"), validar("(20) 91234-5678")
    (True, False)
    """
    return eh_celular(valor) or eh_fixo(valor)


def formatar(valor: str, internacional: bool = False) -> str:
    """Formata como ``(11) 91234-5678`` ou, com ``internacional=True``, ``+55 11 91234-5678``.

    Levanta ``ValueError`` se o telefone for inválido.
    """
    if not validar(valor):
        raise ValueError(f"telefone inválido: {valor!r}")
    numero = limpar(valor)
    ddd, assinante = numero[:2], numero[2:]
    corpo = f"{assinante[:-4]}-{assinante[-4:]}"
    if internacional:
        return f"+55 {ddd} {corpo}"
    return f"({ddd}) {corpo}"
