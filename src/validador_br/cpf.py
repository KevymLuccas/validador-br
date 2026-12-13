"""CPF — Cadastro de Pessoas Físicas.

Formato: 11 dígitos (``000.000.000-00``). Os dois últimos são dígitos
verificadores em módulo 11: o primeiro usa pesos de 10 a 2 sobre os nove
primeiros dígitos e o segundo usa pesos de 11 a 2 sobre os dez primeiros.
Sequências de um único dígito repetido (``111.111.111-11``) passam no cálculo,
mas não são CPFs válidos e são rejeitadas.
"""

from __future__ import annotations

import re

from validador_br._util import digitos_aleatorios, dv_modulo11, remover_separadores, todos_iguais

__all__ = ["TAMANHO", "limpar", "calcular_dv", "validar", "formatar", "gerar"]

TAMANHO = 11
_PADRAO = re.compile(r"[0-9]{11}")
_PADRAO_BASE = re.compile(r"[0-9]{9}")


def limpar(valor: str) -> str:
    """Remove pontos, hífens, barras e espaços. Não altera outros caracteres."""
    return remover_separadores(valor)


def calcular_dv(base: str) -> str:
    """Calcula os dois dígitos verificadores a partir dos 9 primeiros dígitos.

    >>> calcular_dv("123456789")
    '09'
    """
    base = limpar(base)
    if not _PADRAO_BASE.fullmatch(base):
        raise ValueError("a base do CPF deve ter exatamente 9 dígitos")
    numeros = [int(c) for c in base]
    dv1 = dv_modulo11(numeros, range(10, 1, -1))
    dv2 = dv_modulo11(numeros + [dv1], range(11, 1, -1))
    return f"{dv1}{dv2}"


def validar(valor: str) -> bool:
    """Indica se ``valor`` é um CPF válido, com ou sem pontuação.

    >>> validar("123.456.789-09")
    True
    >>> validar("111.111.111-11")
    False
    """
    if not isinstance(valor, str):
        return False
    numero = limpar(valor)
    if not _PADRAO.fullmatch(numero) or todos_iguais(numero):
        return False
    return calcular_dv(numero[:9]) == numero[9:]


def formatar(valor: str) -> str:
    """Formata como ``000.000.000-00``. Não confere os dígitos verificadores.

    Levanta ``ValueError`` se o valor não tiver 11 dígitos.
    """
    numero = limpar(valor)
    if not _PADRAO.fullmatch(numero):
        raise ValueError(f"CPF deve ter 11 dígitos: {valor!r}")
    return f"{numero[:3]}.{numero[3:6]}.{numero[6:9]}-{numero[9:]}"


def gerar(formatado: bool = False) -> str:
    """Gera um CPF válido e aleatório, para uso em testes."""
    while True:
        base = digitos_aleatorios(9)
        if not todos_iguais(base):
            break
    numero = base + calcular_dv(base)
    return formatar(numero) if formatado else numero
