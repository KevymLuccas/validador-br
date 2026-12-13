"""CNPJ — Cadastro Nacional da Pessoa Jurídica, numérico e alfanumérico.

A partir de julho de 2026 a Receita Federal passa a atribuir CNPJs
alfanuméricos (IN RFB nº 2.229/2024). O formato continua com 14 posições
(``SS.SSS.SSS/SSSS-NN``): as 12 primeiras podem ter letras de A a Z ou
dígitos, e as 2 últimas (dígitos verificadores) são sempre numéricas. Os CNPJs
numéricos já existentes continuam válidos e seguem a mesma regra.

Cálculo dos dígitos verificadores (módulo 11):

1. cada caractere vale ``código ASCII - 48`` (``"0"``–``"9"`` → 0–9,
   ``"A"`` → 17 ... ``"Z"`` → 42);
2. pesos de 2 a 9 atribuídos da direita para a esquerda, recomeçando em 2
   depois do 9;
3. resto da soma por 11: se for 0 ou 1, o dígito é 0; senão, ``11 - resto``.

O primeiro dígito é calculado sobre as 12 primeiras posições e o segundo sobre
as 12 posições mais o primeiro dígito. Letras minúsculas são aceitas e
convertidas para maiúsculas.
"""

from __future__ import annotations

import re
import string

from validador_br._util import (
    digitos_aleatorios,
    dv_modulo11,
    escolher,
    pesos_ciclicos,
    remover_separadores,
    todos_iguais,
    valor_caractere,
)

__all__ = [
    "TAMANHO",
    "limpar",
    "calcular_dv",
    "validar",
    "eh_alfanumerico",
    "formatar",
    "raiz",
    "gerar",
]

TAMANHO = 14
_PADRAO = re.compile(r"[A-Z0-9]{12}[0-9]{2}")
_PADRAO_BASE = re.compile(r"[A-Z0-9]{12}")
_ALFABETO = string.ascii_uppercase + string.digits


def limpar(valor: str) -> str:
    """Remove pontos, barras, hífens e espaços e converte letras para maiúsculas."""
    return remover_separadores(valor).upper()


def calcular_dv(base: str) -> str:
    """Calcula os dois dígitos verificadores a partir das 12 primeiras posições.

    >>> calcular_dv("12ABC34501DE")
    '35'
    """
    base = limpar(base)
    if not _PADRAO_BASE.fullmatch(base):
        raise ValueError("a base do CNPJ deve ter 12 caracteres entre A-Z e 0-9")
    valores = [valor_caractere(c) for c in base]
    dv1 = dv_modulo11(valores, pesos_ciclicos(12))
    dv2 = dv_modulo11(valores + [dv1], pesos_ciclicos(13))
    return f"{dv1}{dv2}"


def validar(valor: str) -> bool:
    """Indica se ``valor`` é um CNPJ válido (numérico ou alfanumérico).

    >>> validar("12.ABC.345/01DE-35")
    True
    >>> validar("12.abc.345/01de-35")
    True
    >>> validar("00.000.000/0000-00")
    False
    """
    if not isinstance(valor, str):
        return False
    numero = limpar(valor)
    if not _PADRAO.fullmatch(numero) or todos_iguais(numero):
        return False
    return calcular_dv(numero[:12]) == numero[12:]


def eh_alfanumerico(valor: str) -> bool:
    """Indica se ``valor`` é um CNPJ válido que contém ao menos uma letra."""
    return validar(valor) and not limpar(valor).isdigit()


def formatar(valor: str) -> str:
    """Formata como ``00.000.000/0000-00``. Não confere os dígitos verificadores.

    Levanta ``ValueError`` se o valor não tiver a estrutura de um CNPJ.
    """
    numero = limpar(valor)
    if not _PADRAO.fullmatch(numero):
        raise ValueError(f"CNPJ deve ter 12 caracteres alfanuméricos e 2 dígitos: {valor!r}")
    return f"{numero[:2]}.{numero[2:5]}.{numero[5:8]}/{numero[8:12]}-{numero[12:]}"


def raiz(valor: str) -> str:
    """Devolve a raiz do CNPJ (8 primeiras posições), que identifica a empresa.

    Levanta ``ValueError`` se o CNPJ for inválido.
    """
    if not validar(valor):
        raise ValueError(f"CNPJ inválido: {valor!r}")
    return limpar(valor)[:8]


def gerar(alfanumerico: bool = False, formatado: bool = False) -> str:
    """Gera um CNPJ válido e aleatório, para uso em testes.

    Com ``alfanumerico=True`` as 12 primeiras posições podem ter letras e há
    sempre pelo menos uma letra. Sem ele, gera um CNPJ numérico de matriz
    (ordem ``0001``).
    """
    while True:
        if alfanumerico:
            base = "".join(escolher(_ALFABETO) for _ in range(12))
            if base.isdigit():
                continue
        else:
            base = digitos_aleatorios(8) + "0001"
        numero = base + calcular_dv(base)
        if not todos_iguais(numero):
            break
    return formatar(numero) if formatado else numero
