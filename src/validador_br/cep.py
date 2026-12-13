"""CEP — Código de Endereçamento Postal.

O CEP não tem dígito verificador. Este módulo confere apenas o formato
(8 dígitos, exibidos como ``00000-000``); ele não garante que o CEP exista.
Para saber se um CEP está em uso é preciso consultar a base dos Correios.
"""

from __future__ import annotations

import re

from validador_br._util import remover_separadores

__all__ = ["TAMANHO", "limpar", "validar", "formatar"]

TAMANHO = 8
_PADRAO = re.compile(r"[0-9]{8}")


def limpar(valor: str) -> str:
    """Remove pontos, hífens, barras e espaços. Não altera outros caracteres."""
    return remover_separadores(valor)


def validar(valor: str) -> bool:
    """Indica se ``valor`` tem o formato de um CEP (8 dígitos, com ou sem hífen).

    >>> validar("01310-100")
    True
    >>> validar("0131-0100x")
    False
    """
    if not isinstance(valor, str):
        return False
    return bool(_PADRAO.fullmatch(limpar(valor)))


def formatar(valor: str) -> str:
    """Formata como ``00000-000``. Levanta ``ValueError`` se não tiver 8 dígitos."""
    numero = limpar(valor)
    if not _PADRAO.fullmatch(numero):
        raise ValueError(f"CEP deve ter 8 dígitos: {valor!r}")
    return f"{numero[:5]}-{numero[5:]}"
