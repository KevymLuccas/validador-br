"""PIS/PASEP/NIT — Número de Identificação do Trabalhador.

PIS, PASEP, NIT e NIS compartilham a mesma numeração: 11 dígitos, exibidos
como ``000.00000.00-0``. O último é um dígito verificador em módulo 11 com
pesos ``3, 2, 9, 8, 7, 6, 5, 4, 3, 2`` sobre os 10 primeiros dígitos; se o
resto da soma por 11 for 0 ou 1, o dígito é 0, senão ``11 - resto``.
Sequências de um único dígito repetido são rejeitadas.
"""

from __future__ import annotations

import re

from validador_br._util import digitos_aleatorios, dv_modulo11, remover_separadores, todos_iguais

__all__ = ["TAMANHO", "PESOS", "limpar", "calcular_dv", "validar", "formatar", "gerar"]

TAMANHO = 11
PESOS = (3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
_PADRAO = re.compile(r"[0-9]{11}")
_PADRAO_BASE = re.compile(r"[0-9]{10}")


def limpar(valor: str) -> str:
    """Remove pontos, hífens, barras e espaços. Não altera outros caracteres."""
    return remover_separadores(valor)


def calcular_dv(base: str) -> str:
    """Calcula o dígito verificador a partir dos 10 primeiros dígitos."""
    base = limpar(base)
    if not _PADRAO_BASE.fullmatch(base):
        raise ValueError("a base do PIS/PASEP/NIT deve ter exatamente 10 dígitos")
    return str(dv_modulo11([int(c) for c in base], PESOS))


def validar(valor: str) -> bool:
    """Indica se ``valor`` é um PIS/PASEP/NIT válido, com ou sem pontuação."""
    if not isinstance(valor, str):
        return False
    numero = limpar(valor)
    if not _PADRAO.fullmatch(numero) or todos_iguais(numero):
        return False
    return calcular_dv(numero[:10]) == numero[10]


def formatar(valor: str) -> str:
    """Formata como ``000.00000.00-0``. Não confere o dígito verificador.

    Levanta ``ValueError`` se o valor não tiver 11 dígitos.
    """
    numero = limpar(valor)
    if not _PADRAO.fullmatch(numero):
        raise ValueError(f"PIS/PASEP/NIT deve ter 11 dígitos: {valor!r}")
    return f"{numero[:3]}.{numero[3:8]}.{numero[8:10]}-{numero[10]}"


def gerar(formatado: bool = False) -> str:
    """Gera um PIS/PASEP/NIT válido e aleatório, para uso em testes."""
    while True:
        base = digitos_aleatorios(10)
        numero = base + calcular_dv(base)
        if not todos_iguais(numero):
            break
    return formatar(numero) if formatado else numero
