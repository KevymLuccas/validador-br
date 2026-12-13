"""RENAVAM — Registro Nacional de Veículos Automotores.

Desde a Portaria DENATRAN nº 27/2013 o código RENAVAM tem 11 dígitos:
10 de numeração e 1 dígito verificador calculado em "módulo 11, peso 9"
(Portaria DENATRAN nº 3/1986): pesos de 2 a 9 atribuídos da direita para a
esquerda, recomeçando em 2. Se o resto da soma por 11 for 0 ou 1, o dígito é
0; senão, ``11 - resto``. Na prática os pesos, da esquerda para a direita,
são ``3, 2, 9, 8, 7, 6, 5, 4, 3, 2``.

Códigos antigos de 9 dígitos são aceitos e completados com zeros à esquerda,
como na conversão feita pela própria portaria de 2013.
"""

from __future__ import annotations

import re

from validador_br._util import (
    digitos_aleatorios,
    dv_modulo11,
    pesos_ciclicos,
    remover_separadores,
    todos_iguais,
)

__all__ = ["TAMANHO", "limpar", "calcular_dv", "validar", "formatar", "gerar"]

TAMANHO = 11
_PESOS = tuple(pesos_ciclicos(10))
_PADRAO = re.compile(r"[0-9]{9}|[0-9]{11}")
_PADRAO_BASE = re.compile(r"[0-9]{10}")


def limpar(valor: str) -> str:
    """Remove pontos, hífens, barras e espaços e completa 9 dígitos para 11.

    Qualquer outro tamanho é devolvido como está, para que ``validar`` o rejeite.
    """
    numero = remover_separadores(valor)
    if len(numero) == 9 and numero.isdigit():
        numero = numero.zfill(TAMANHO)
    return numero


def calcular_dv(base: str) -> str:
    """Calcula o dígito verificador a partir dos 10 primeiros dígitos."""
    base = remover_separadores(base)
    if not _PADRAO_BASE.fullmatch(base):
        raise ValueError("a base do RENAVAM deve ter exatamente 10 dígitos")
    return str(dv_modulo11([int(c) for c in base], _PESOS))


def validar(valor: str) -> bool:
    """Indica se ``valor`` é um RENAVAM válido (11 dígitos, ou 9 no formato antigo)."""
    if not isinstance(valor, str):
        return False
    if not _PADRAO.fullmatch(remover_separadores(valor)):
        return False
    numero = limpar(valor)
    if todos_iguais(numero):
        return False
    return calcular_dv(numero[:10]) == numero[10]


def formatar(valor: str) -> str:
    """Devolve o RENAVAM com 11 dígitos (o código não tem máscara oficial).

    Levanta ``ValueError`` se o valor não tiver 9 ou 11 dígitos.
    """
    if not _PADRAO.fullmatch(remover_separadores(valor)):
        raise ValueError(f"RENAVAM deve ter 11 dígitos (ou 9 no formato antigo): {valor!r}")
    return limpar(valor)


def gerar() -> str:
    """Gera um RENAVAM válido e aleatório de 11 dígitos, para uso em testes."""
    while True:
        base = digitos_aleatorios(10)
        numero = base + calcular_dv(base)
        if not todos_iguais(numero):
            return numero
