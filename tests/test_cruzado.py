"""Validação cruzada com bibliotecas independentes.

Compara ``validador_br`` com ``validate-docbr``, ``brazilnum`` e
``python-stdnum`` em milhares de números aleatórios: documentos válidos
gerados aqui, os mesmos documentos com uma posição alterada e sequências
totalmente aleatórias. Também confere que os documentos gerados pelas outras
bibliotecas são aceitos aqui.

Essas bibliotecas não são dependências do projeto. Cada teste é ignorado
automaticamente se a biblioteca correspondente não estiver instalada::

    pip install validate-docbr brazilnum python-stdnum

Única divergência conhecida e intencional: ``validador_br`` rejeita sequências
de um único caractere repetido (``111.111.111-11``, ``00000000000`` etc.), que
algumas dessas bibliotecas aceitam. Esses casos são excluídos da comparação e
testados à parte.
"""

from __future__ import annotations

import random
import string
from collections.abc import Callable

import pytest

from validador_br import cnpj, cpf, pis, renavam
from validador_br._util import todos_iguais

AMOSTRAS = 1000  # por categoria: válidos, alterados em uma posição e aleatórios
SEMENTE = 2026
ALFANUMERICO = string.ascii_uppercase + string.digits


def _alterar_uma_posicao(rng: random.Random, valor: str, alfabeto_por_posicao: Callable[[int], str]) -> str:
    i = rng.randrange(len(valor))
    opcoes = alfabeto_por_posicao(i).replace(valor[i], "")
    return valor[:i] + rng.choice(opcoes) + valor[i + 1 :]


def _amostra(
    gerar_valido: Callable[[], str],
    gerar_aleatorio: Callable[[random.Random], str],
    alfabeto_por_posicao: Callable[[int], str],
) -> list[str]:
    rng = random.Random(SEMENTE)
    validos = [gerar_valido() for _ in range(AMOSTRAS)]
    alterados = [_alterar_uma_posicao(rng, v, alfabeto_por_posicao) for v in validos]
    aleatorios = [gerar_aleatorio(rng) for _ in range(AMOSTRAS)]
    return [v for v in validos + alterados + aleatorios if not todos_iguais(v)]


def _comparar(nome: str, nosso: Callable[[str], bool], deles: Callable[[str], bool], valores: list[str]) -> None:
    divergencias = [v for v in valores if bool(nosso(v)) != bool(deles(v))]
    validos = sum(1 for v in valores if nosso(v))
    print(f"\n[{nome}] {len(valores)} comparados, {validos} válidos, {len(divergencias)} divergências")
    assert not divergencias, f"{nome}: {len(divergencias)} divergências, ex.: {divergencias[:5]}"
    assert len(valores) >= 2900
    assert validos >= AMOSTRAS  # a amostra exercita os dois lados


def _digitos(n: int) -> Callable[[random.Random], str]:
    return lambda rng: "".join(rng.choice(string.digits) for _ in range(n))


def _cnpj_alfanumerico_aleatorio(rng: random.Random) -> str:
    return "".join(rng.choice(ALFANUMERICO) for _ in range(12)) + "".join(rng.choice(string.digits) for _ in range(2))


def _so_digitos(_i: int) -> str:
    return string.digits


def _posicao_cnpj_alfa(i: int) -> str:
    return ALFANUMERICO if i < 12 else string.digits


AMOSTRA_CPF = _amostra(cpf.gerar, _digitos(11), _so_digitos)
AMOSTRA_CNPJ = _amostra(cnpj.gerar, _digitos(14), _so_digitos)
AMOSTRA_CNPJ_ALFA = _amostra(lambda: cnpj.gerar(alfanumerico=True), _cnpj_alfanumerico_aleatorio, _posicao_cnpj_alfa)
AMOSTRA_PIS = _amostra(pis.gerar, _digitos(11), _so_digitos)
AMOSTRA_RENAVAM = _amostra(renavam.gerar, _digitos(11), _so_digitos)

# Exemplos oficiais do CNPJ alfanumérico (Receita Federal, Perguntas e Respostas).
CNPJ_OFICIAIS = ["12ABC34501DE35", "AA345678000A29", "12345678000A08", "12345678000195"]


# --- validate-docbr ---------------------------------------------------------


@pytest.fixture(scope="module")
def docbr():
    return pytest.importorskip("validate_docbr")


def test_docbr_cpf(docbr):
    _comparar("validate-docbr CPF", cpf.validar, docbr.CPF().validate, AMOSTRA_CPF)


def test_docbr_cnpj_numerico(docbr):
    _comparar("validate-docbr CNPJ numérico", cnpj.validar, docbr.CNPJ().validate, AMOSTRA_CNPJ)


def test_docbr_cnpj_alfanumerico(docbr):
    _comparar("validate-docbr CNPJ alfanumérico", cnpj.validar, docbr.CNPJ().validate, AMOSTRA_CNPJ_ALFA)


def test_docbr_pis(docbr):
    _comparar("validate-docbr PIS", pis.validar, docbr.PIS().validate, AMOSTRA_PIS)


def test_docbr_renavam(docbr):
    _comparar("validate-docbr RENAVAM", renavam.validar, docbr.RENAVAM().validate, AMOSTRA_RENAVAM)


def test_docbr_cnpj_exemplos_oficiais(docbr):
    for valor in CNPJ_OFICIAIS:
        assert cnpj.validar(valor) and docbr.CNPJ().validate(valor), valor


def test_docbr_gerados_por_eles_sao_validos_aqui(docbr):
    geradores = [
        (cpf.validar, docbr.CPF().generate),
        (cnpj.validar, docbr.CNPJ().generate),
        (pis.validar, docbr.PIS().generate),
        (renavam.validar, docbr.RENAVAM().generate),
    ]
    total = 0
    for validar, gerar in geradores:
        for _ in range(AMOSTRAS):
            valor = gerar()
            if todos_iguais(valor):
                continue
            assert validar(valor), valor
            total += 1
    print(f"\n[validate-docbr gerados] {total} documentos gerados por eles aceitos aqui")


def test_docbr_cnpj_alfanumerico_gerado_por_eles(docbr):
    gerador = docbr.CNPJ()
    try:
        gerador.generate(digits_only=False)
    except TypeError:
        pytest.skip("versão do validate-docbr sem geração alfanumérica")
    alfanumericos = 0
    for _ in range(AMOSTRAS):
        valor = gerador.generate(digits_only=False)
        assert cnpj.validar(valor), valor
        alfanumericos += not valor.isdigit()
    print(f"\n[validate-docbr CNPJ alfa gerados] {AMOSTRAS} aceitos aqui ({alfanumericos} com letras)")


# --- brazilnum --------------------------------------------------------------


@pytest.fixture(scope="module")
def brazilnum():
    pytest.importorskip("brazilnum")
    import brazilnum.cnpj
    import brazilnum.cpf
    import brazilnum.pis

    return brazilnum


def test_brazilnum_cpf(brazilnum):
    _comparar("brazilnum CPF", cpf.validar, lambda v: brazilnum.cpf.validate_cpf(v, autopad=False), AMOSTRA_CPF)


def test_brazilnum_cnpj_numerico(brazilnum):
    _comparar(
        "brazilnum CNPJ numérico", cnpj.validar, lambda v: brazilnum.cnpj.validate_cnpj(v, autopad=False), AMOSTRA_CNPJ
    )


def test_brazilnum_cnpj_alfanumerico(brazilnum):
    if not brazilnum.cnpj.validate_cnpj("12ABC34501DE35", autopad=False):
        pytest.skip("versão do brazilnum sem CNPJ alfanumérico")
    _comparar(
        "brazilnum CNPJ alfanumérico",
        cnpj.validar,
        lambda v: brazilnum.cnpj.validate_cnpj(v, autopad=False),
        AMOSTRA_CNPJ_ALFA,
    )


def test_brazilnum_pis(brazilnum):
    _comparar("brazilnum PIS", pis.validar, lambda v: brazilnum.pis.validate_pis(v, autopad=False), AMOSTRA_PIS)


# --- python-stdnum ----------------------------------------------------------


@pytest.fixture(scope="module")
def stdnum_br():
    pytest.importorskip("stdnum")
    from stdnum.br import cnpj as stdnum_cnpj
    from stdnum.br import cpf as stdnum_cpf

    return stdnum_cpf, stdnum_cnpj


def test_stdnum_cpf(stdnum_br):
    _comparar("python-stdnum CPF", cpf.validar, stdnum_br[0].is_valid, AMOSTRA_CPF)


def test_stdnum_cnpj_numerico(stdnum_br):
    _comparar("python-stdnum CNPJ numérico", cnpj.validar, stdnum_br[1].is_valid, AMOSTRA_CNPJ)


def test_stdnum_cnpj_alfanumerico(stdnum_br):
    if not stdnum_br[1].is_valid("12ABC34501DE35"):
        pytest.skip("versão do python-stdnum sem CNPJ alfanumérico")
    _comparar("python-stdnum CNPJ alfanumérico", cnpj.validar, stdnum_br[1].is_valid, AMOSTRA_CNPJ_ALFA)


# --- Divergência intencional ------------------------------------------------


@pytest.mark.parametrize("digito", "0123456789")
def test_repetidos_sao_sempre_rejeitados_aqui(digito):
    # Outras bibliotecas podem aceitar alguns destes; aqui todos são inválidos.
    assert not cpf.validar(digito * 11)
    assert not cnpj.validar(digito * 14)
    assert not pis.validar(digito * 11)
    assert not renavam.validar(digito * 11)
