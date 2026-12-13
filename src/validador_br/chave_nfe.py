"""Chave de acesso de documentos fiscais eletrônicos (NF-e, NFC-e, CT-e, MDF-e).

A chave tem 44 posições:

========  =======  ==================================================
Posições  Tamanho  Campo
========  =======  ==================================================
1–2       2        cUF — código IBGE da UF do emitente
3–6       4        AAMM — ano e mês de emissão
7–20      14       CNPJ do emitente (ou CPF completado com zeros)
21–22     2        mod — modelo do documento (55 NF-e, 65 NFC-e ...)
23–25     3        série
26–34     9        número do documento
35        1        tpEmis — forma de emissão
36–43     8        cNF — código numérico
44        1        cDV — dígito verificador
========  =======  ==================================================

Com o CNPJ alfanumérico (Nota Técnica Conjunta 2025.001), as posições 7–18
podem conter letras de A a Z. O dígito verificador é calculado em módulo 11
sobre as 43 primeiras posições, cada caractere valendo ``código ASCII - 48``,
com pesos de 2 a 9 da direita para a esquerda; se ``11 - resto`` for 10 ou 11,
o dígito é 0.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from validador_br import cnpj as _cnpj
from validador_br import cpf as _cpf
from validador_br._util import (
    digitos_aleatorios,
    dv_modulo11,
    pesos_ciclicos,
    remover_separadores,
    valor_caractere,
)

__all__ = [
    "TAMANHO",
    "UFS",
    "MODELOS",
    "ChaveAcesso",
    "limpar",
    "calcular_dv",
    "validar",
    "formatar",
    "decompor",
    "gerar",
]

TAMANHO = 44

#: Código IBGE da UF → sigla.
UFS: dict[str, str] = {
    "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA", "16": "AP", "17": "TO",
    "21": "MA", "22": "PI", "23": "CE", "24": "RN", "25": "PB", "26": "PE", "27": "AL",
    "28": "SE", "29": "BA",
    "31": "MG", "32": "ES", "33": "RJ", "35": "SP",
    "41": "PR", "42": "SC", "43": "RS",
    "50": "MS", "51": "MT", "52": "GO", "53": "DF",
}  # fmt: skip
_CODIGO_POR_SIGLA = {sigla: codigo for codigo, sigla in UFS.items()}

#: Modelos de documento fiscal eletrônico mais comuns.
MODELOS: dict[str, str] = {
    "55": "NF-e",
    "57": "CT-e",
    "58": "MDF-e",
    "65": "NFC-e",
    "67": "CT-e OS",
}

_PADRAO = re.compile(r"[0-9]{6}[A-Z0-9]{12}[0-9]{26}")
_PADRAO_BASE = re.compile(r"[0-9]{6}[A-Z0-9]{12}[0-9]{25}")
_PESOS = tuple(pesos_ciclicos(43))


@dataclass(frozen=True)
class ChaveAcesso:
    """Campos de uma chave de acesso, obtidos com :func:`decompor`."""

    chave: str
    codigo_uf: str
    uf: str
    aamm: str
    ano: int
    mes: int
    cnpj_cpf_emitente: str
    tipo_emitente: str
    documento_emitente: str
    modelo: str
    modelo_descricao: str
    serie: str
    numero: str
    tipo_emissao: str
    codigo_numerico: str
    dv: str


def limpar(valor: str) -> str:
    """Remove espaços, pontos, hífens e barras e converte letras para maiúsculas."""
    return remover_separadores(valor).upper()


def calcular_dv(base: str) -> str:
    """Calcula o dígito verificador a partir das 43 primeiras posições."""
    base = limpar(base)
    if not _PADRAO_BASE.fullmatch(base):
        raise ValueError("a base da chave de acesso deve ter 43 posições no formato oficial")
    return str(dv_modulo11([valor_caractere(c) for c in base], _PESOS))


def validar(valor: str) -> bool:
    """Indica se ``valor`` é uma chave de acesso válida.

    Confere o formato, o dígito verificador, o código da UF e o mês (01 a 12).
    """
    if not isinstance(valor, str):
        return False
    chave = limpar(valor)
    if not _PADRAO.fullmatch(chave):
        return False
    if chave[:2] not in UFS or not 1 <= int(chave[4:6]) <= 12:
        return False
    return calcular_dv(chave[:43]) == chave[43]


def formatar(valor: str) -> str:
    """Formata em 11 blocos de 4 posições separados por espaço, como no DANFE.

    Levanta ``ValueError`` se o valor não tiver o formato de uma chave de acesso.
    """
    chave = limpar(valor)
    if not _PADRAO.fullmatch(chave):
        raise ValueError(f"chave de acesso deve ter 44 posições no formato oficial: {valor!r}")
    return " ".join(chave[i : i + 4] for i in range(0, TAMANHO, 4))


def _identificar_emitente(campo: str) -> tuple[str, str]:
    if _cnpj.validar(campo):
        return "CNPJ", campo
    if campo.startswith("000") and _cpf.validar(campo[3:]):
        return "CPF", campo[3:]
    return "desconhecido", campo


def decompor(valor: str) -> ChaveAcesso:
    """Separa a chave de acesso em seus campos.

    ``tipo_emitente`` é ``"CNPJ"`` quando as posições 7–20 formam um CNPJ
    válido, ``"CPF"`` quando formam ``000`` + um CPF válido e ``"desconhecido"``
    nos demais casos. Levanta ``ValueError`` se a chave for inválida.
    """
    if not validar(valor):
        raise ValueError(f"chave de acesso inválida: {valor!r}")
    chave = limpar(valor)
    campo_emitente = chave[6:20]
    tipo_emitente, documento = _identificar_emitente(campo_emitente)
    modelo = chave[20:22]
    return ChaveAcesso(
        chave=chave,
        codigo_uf=chave[:2],
        uf=UFS[chave[:2]],
        aamm=chave[2:6],
        ano=2000 + int(chave[2:4]),
        mes=int(chave[4:6]),
        cnpj_cpf_emitente=campo_emitente,
        tipo_emitente=tipo_emitente,
        documento_emitente=documento,
        modelo=modelo,
        modelo_descricao=MODELOS.get(modelo, "desconhecido"),
        serie=chave[22:25],
        numero=chave[25:34],
        tipo_emissao=chave[34],
        codigo_numerico=chave[35:43],
        dv=chave[43],
    )


def gerar(
    uf: str = "SP",
    emissao: date | None = None,
    cnpj: str | None = None,
    modelo: str = "55",
    serie: int = 1,
    numero: int | None = None,
    tipo_emissao: int = 1,
    formatado: bool = False,
) -> str:
    """Gera uma chave de acesso válida, para uso em testes.

    Sem ``cnpj``, usa um CNPJ gerado aleatoriamente; sem ``emissao``, usa a
    data de hoje; sem ``numero``, sorteia um. ``uf`` aceita a sigla (``"SP"``)
    ou o código IBGE (``"35"``).
    """
    codigo_uf = _CODIGO_POR_SIGLA.get(uf.upper(), uf)
    if codigo_uf not in UFS:
        raise ValueError(f"UF desconhecida: {uf!r}")
    emissao = emissao or date.today()
    emitente = _cnpj.limpar(cnpj) if cnpj is not None else _cnpj.gerar()
    if not _cnpj.validar(emitente):
        raise ValueError(f"CNPJ do emitente inválido: {cnpj!r}")
    if not re.fullmatch(r"[0-9]{2}", modelo):
        raise ValueError("modelo deve ter 2 dígitos")
    if not 0 <= serie <= 999:
        raise ValueError("série deve estar entre 0 e 999")
    if numero is None:
        numero = int(digitos_aleatorios(9)) or 1
    if not 1 <= numero <= 999_999_999:
        raise ValueError("número deve estar entre 1 e 999999999")
    if not 0 <= tipo_emissao <= 9:
        raise ValueError("tipo_emissao deve ter 1 dígito")
    base = (
        f"{codigo_uf}{emissao:%y%m}{emitente}{modelo}{serie:03d}{numero:09d}"
        f"{tipo_emissao}{digitos_aleatorios(8)}"
    )
    chave = base + calcular_dv(base)
    return formatar(chave) if formatado else chave
