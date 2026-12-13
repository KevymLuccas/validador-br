"""Placas de veículos: padrão antigo e padrão Mercosul.

* Antigo: três letras e quatro dígitos (``ABC1234``, exibida como ``ABC-1234``).
* Mercosul: três letras, um dígito, uma letra e dois dígitos (``ABC1D23``).

Na conversão do padrão antigo para o Mercosul (Resolução CONTRAN nº 969/2022,
que substituiu a nº 780/2019), apenas o segundo dígito (5ª posição) muda: ele
é trocado por uma letra segundo a tabela ``0=A, 1=B, 2=C, ..., 9=J``.
Exemplo: ``ABC-1234`` passa a ser ``ABC1C34``. A conversão inversa só é
possível quando a letra da 5ª posição está entre A e J.

Placas não têm dígito verificador: o módulo confere apenas o formato.
"""

from __future__ import annotations

import re
import string

from validador_br._util import digitos_aleatorios, escolher, remover_separadores

__all__ = [
    "TABELA_CONVERSAO",
    "limpar",
    "validar",
    "eh_antiga",
    "eh_mercosul",
    "formatar",
    "converter_para_mercosul",
    "converter_para_antiga",
    "gerar",
]

#: Dígito da 5ª posição da placa antiga → letra da placa Mercosul.
TABELA_CONVERSAO: dict[str, str] = {str(d): "ABCDEFGHIJ"[d] for d in range(10)}
_TABELA_INVERSA = {letra: digito for digito, letra in TABELA_CONVERSAO.items()}

_ANTIGA = re.compile(r"[A-Z]{3}[0-9]{4}")
_MERCOSUL = re.compile(r"[A-Z]{3}[0-9][A-Z][0-9]{2}")


def limpar(valor: str) -> str:
    """Remove hífens, pontos e espaços e converte letras para maiúsculas."""
    return remover_separadores(valor).upper()


def eh_antiga(valor: str) -> bool:
    """Indica se ``valor`` está no padrão antigo (``LLLNNNN``)."""
    return isinstance(valor, str) and bool(_ANTIGA.fullmatch(limpar(valor)))


def eh_mercosul(valor: str) -> bool:
    """Indica se ``valor`` está no padrão Mercosul (``LLLNLNN``)."""
    return isinstance(valor, str) and bool(_MERCOSUL.fullmatch(limpar(valor)))


def validar(valor: str) -> bool:
    """Indica se ``valor`` é uma placa no padrão antigo ou Mercosul.

    >>> validar("ABC-1234"), validar("abc1c34"), validar("AB12345")
    (True, True, False)
    """
    return eh_antiga(valor) or eh_mercosul(valor)


def formatar(valor: str) -> str:
    """Formata a placa: ``ABC-1234`` no padrão antigo e ``ABC1D23`` no Mercosul.

    Levanta ``ValueError`` se o valor não for uma placa válida.
    """
    placa = limpar(valor)
    if _ANTIGA.fullmatch(placa):
        return f"{placa[:3]}-{placa[3:]}"
    if _MERCOSUL.fullmatch(placa):
        return placa
    raise ValueError(f"placa inválida: {valor!r}")


def converter_para_mercosul(valor: str) -> str:
    """Converte uma placa antiga para o padrão Mercosul.

    Placas que já estão no padrão Mercosul são devolvidas sem alteração.

    >>> converter_para_mercosul("ABC-1234")
    'ABC1C34'
    """
    placa = limpar(valor)
    if _MERCOSUL.fullmatch(placa):
        return placa
    if not _ANTIGA.fullmatch(placa):
        raise ValueError(f"placa inválida: {valor!r}")
    return placa[:4] + TABELA_CONVERSAO[placa[4]] + placa[5:]


def converter_para_antiga(valor: str) -> str:
    """Converte uma placa Mercosul de volta para o padrão antigo (sem hífen).

    Só funciona quando a 5ª posição tem uma letra de A a J; placas emitidas
    diretamente no padrão Mercosul com outras letras não têm equivalente
    antigo e levantam ``ValueError``.

    >>> converter_para_antiga("ABC1C34")
    'ABC1234'
    """
    placa = limpar(valor)
    if _ANTIGA.fullmatch(placa):
        return placa
    if not _MERCOSUL.fullmatch(placa):
        raise ValueError(f"placa inválida: {valor!r}")
    letra = placa[4]
    if letra not in _TABELA_INVERSA:
        raise ValueError(f"placa {placa} não tem equivalente no padrão antigo (letra {letra} fora de A-J)")
    return placa[:4] + _TABELA_INVERSA[letra] + placa[5:]


def gerar(mercosul: bool = True, formatado: bool = False) -> str:
    """Gera uma placa aleatória com formato válido, para uso em testes."""
    letras = "".join(escolher(string.ascii_uppercase) for _ in range(3))
    if mercosul:
        placa = letras + digitos_aleatorios(1) + escolher(string.ascii_uppercase) + digitos_aleatorios(2)
    else:
        placa = letras + digitos_aleatorios(4)
    return formatar(placa) if formatado else placa
