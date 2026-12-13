"""Funções auxiliares compartilhadas pelos módulos de documentos."""

from __future__ import annotations

import random
import re
from collections.abc import Sequence

# Separadores aceitos na entrada e removidos por ``limpar``. Qualquer outro
# caractere é mantido, para que a validação possa rejeitá-lo depois.
_SEPARADORES = re.compile(r"[\s.\-/]")

_rng = random.SystemRandom()


def remover_separadores(valor: str, extras: str = "") -> str:
    """Remove espaços, pontos, hífens, barras e os caracteres de ``extras``."""
    texto = _SEPARADORES.sub("", valor)
    for caractere in extras:
        texto = texto.replace(caractere, "")
    return texto


def todos_iguais(valor: str) -> bool:
    """Indica se todos os caracteres de ``valor`` são iguais (ex.: ``"11111111111"``)."""
    return len(set(valor)) == 1


def valor_caractere(caractere: str) -> int:
    """Converte um caractere em número pela tabela ASCII menos 48.

    Dígitos valem o próprio número (``"0"`` → 0 ... ``"9"`` → 9) e letras
    maiúsculas valem de 17 (``"A"``) a 42 (``"Z"``). É a regra oficial do
    CNPJ alfanumérico e da chave de acesso dos documentos fiscais eletrônicos.
    """
    return ord(caractere) - 48


def pesos_ciclicos(quantidade: int, inicio: int = 2, fim: int = 9) -> list[int]:
    """Gera pesos que vão de ``inicio`` a ``fim`` a partir da direita, reiniciando.

    O resultado vem na ordem da esquerda para a direita, pronto para ser
    multiplicado posição a posição. Ex.: ``pesos_ciclicos(12)`` devolve
    ``[5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]``.
    """
    pesos = [inicio + (i % (fim - inicio + 1)) for i in range(quantidade)]
    return pesos[::-1]


def dv_modulo11(valores: Sequence[int], pesos: Sequence[int]) -> int:
    """Calcula um dígito verificador em módulo 11.

    Soma os produtos ``valor × peso``; se o resto da divisão por 11 for 0 ou 1,
    o dígito é 0; caso contrário, é ``11 - resto``. Essa é a regra comum a CPF,
    CNPJ, PIS/PASEP, RENAVAM e chave de acesso.
    """
    if len(valores) != len(pesos):
        raise ValueError("valores e pesos precisam ter o mesmo tamanho")
    resto = sum(v * p for v, p in zip(valores, pesos)) % 11
    return 0 if resto < 2 else 11 - resto


def digitos_aleatorios(quantidade: int) -> str:
    """Gera uma sequência de ``quantidade`` dígitos aleatórios."""
    return "".join(_rng.choice("0123456789") for _ in range(quantidade))


def escolher(opcoes: Sequence[str]) -> str:
    """Escolhe um item aleatório de ``opcoes``."""
    return _rng.choice(opcoes)
