import string

import pytest

from validador_br import cnpj

PESOS_DV1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
PESOS_DV2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]


def cnpj_referencia(base: str) -> str:
    """Implementação independente, com as tabelas de pesos escritas por extenso."""
    valores = [ord(c) - 48 for c in base]
    resto = sum(v * p for v, p in zip(valores, PESOS_DV1)) % 11
    dv1 = 0 if resto < 2 else 11 - resto
    resto = sum(v * p for v, p in zip(valores + [dv1], PESOS_DV2)) % 11
    dv2 = 0 if resto < 2 else 11 - resto
    return f"{base}{dv1}{dv2}"


# --- Exemplos oficiais da Receita Federal (Perguntas e Respostas do CNPJ alfanumérico) ---

OFICIAIS = [
    "12.ABC.345/01DE-35",  # exemplo resolvido da pergunta 14
    "AA345678/000A-29",  # pergunta 23, Ex2
    "12.345.678/000A-08",  # pergunta 23, Ex3
    "12.345.678/0001-95",  # pergunta 17
]


@pytest.mark.parametrize("valor", OFICIAIS)
def test_exemplos_oficiais(valor):
    assert cnpj.validar(valor)


def test_exemplo_resolvido_passo_a_passo():
    # Valores da pergunta 14: soma 459 -> DV1 = 3; soma 424 -> DV2 = 5.
    valores = [ord(c) - 48 for c in "12ABC34501DE"]
    assert valores == [1, 2, 17, 18, 19, 3, 4, 5, 0, 1, 20, 21]
    assert sum(v * p for v, p in zip(valores, PESOS_DV1)) == 459
    assert sum(v * p for v, p in zip(valores + [3], PESOS_DV2)) == 424
    assert cnpj.calcular_dv("12ABC34501DE") == "35"


def test_exemplo_inconsistente_da_receita():
    # "AA345678/0003-29" aparece na pergunta 23, mas não confere com o algoritmo
    # oficial: os DVs corretos para essa base são 86.
    assert not cnpj.validar("AA345678/0003-29")
    assert cnpj.calcular_dv("AA3456780003") == "86"
    assert cnpj.validar("AA345678/0003-86")


# --- Normalização e caracteres ---


@pytest.mark.parametrize("valor", ["12abc34501de35", "12.abc.345/01de-35", " 12 ABC 345 01DE 35 ", "12AbC34501dE35"])
def test_minusculas_e_espacos_sao_normalizados(valor):
    assert cnpj.validar(valor)
    assert cnpj.formatar(valor) == "12.ABC.345/01DE-35"


@pytest.mark.parametrize(
    "valor",
    [
        "12ÁBC34501DE35",  # letra acentuada
        "12ABC34501DÉ35",
        "12ABC34501D_35",  # caractere especial
        "12ABC34501DE3A",  # DV com letra
        "12ABC34501DEA5",
        "12ABC34501DE3",  # curto
        "12ABC34501DE355",  # longo
        "12ABC*4501DE35",
    ],
)
def test_caracteres_invalidos_sao_rejeitados(valor):
    assert not cnpj.validar(valor)


def test_aceita_todas_as_letras_de_a_a_z():
    for letra in string.ascii_uppercase:
        numero = cnpj_referencia(letra * 2 + "345678" + "0001")
        assert cnpj.validar(numero), letra


@pytest.mark.parametrize("caractere", string.digits)
def test_rejeita_caracteres_repetidos(caractere):
    assert not cnpj.validar(caractere * 14)


def test_rejeita_dv_errado():
    assert not cnpj.validar("12.ABC.345/01DE-36")
    assert not cnpj.validar("12.ABC.345/01DE-53")
    assert not cnpj.validar("12.345.678/0001-96")


@pytest.mark.parametrize("valor", [None, 12345678000195, b"12345678000195"])
def test_tipos_invalidos_devolvem_false(valor):
    assert cnpj.validar(valor) is False


# --- Alfanumérico x numérico ---


def test_eh_alfanumerico():
    assert cnpj.eh_alfanumerico("12.ABC.345/01DE-35")
    assert not cnpj.eh_alfanumerico("12.345.678/0001-95")
    assert not cnpj.eh_alfanumerico("12.ABC.345/01DE-00")  # inválido


def test_raiz():
    assert cnpj.raiz("12.ABC.345/01DE-35") == "12ABC345"
    assert cnpj.raiz("12.345.678/0001-95") == "12345678"
    with pytest.raises(ValueError):
        cnpj.raiz("12.345.678/0001-00")


def test_mesma_raiz_matriz_e_filial_alfanumerica():
    matriz = cnpj_referencia("123456780001")
    filial = cnpj_referencia("12345678000A")
    assert cnpj.raiz(matriz) == cnpj.raiz(filial)


# --- Formatação ---


def test_formatar_numerico():
    assert cnpj.formatar("12345678000195") == "12.345.678/0001-95"


def test_formatar_e_limpar_sao_inversos():
    for alfanumerico in (False, True):
        numero = cnpj.gerar(alfanumerico=alfanumerico)
        assert cnpj.limpar(cnpj.formatar(numero)) == numero
        assert cnpj.formatar(cnpj.formatar(numero)) == cnpj.formatar(numero)


@pytest.mark.parametrize("valor", ["123", "12ABC34501DEXX", "12ABC34501DE3%"])
def test_formatar_rejeita_estrutura_invalida(valor):
    with pytest.raises(ValueError):
        cnpj.formatar(valor)


def test_calcular_dv_rejeita_base_invalida():
    with pytest.raises(ValueError):
        cnpj.calcular_dv("12ABC34501D")
    with pytest.raises(ValueError):
        cnpj.calcular_dv("12ABC34501D!")


# --- Geração ---


def test_gerados_numericos_sempre_validos():
    for _ in range(500):
        numero = cnpj.gerar()
        assert numero.isdigit() and len(numero) == 14
        assert numero[8:12] == "0001"
        assert cnpj.validar(numero)
        assert numero == cnpj_referencia(numero[:12])


def test_gerados_alfanumericos_sempre_validos():
    for _ in range(500):
        numero = cnpj.gerar(alfanumerico=True)
        assert len(numero) == 14
        assert numero[12:].isdigit()
        assert cnpj.eh_alfanumerico(numero)
        assert numero == cnpj_referencia(numero[:12])


def test_gerar_formatado():
    numero = cnpj.gerar(alfanumerico=True, formatado=True)
    assert len(numero) == 18
    assert cnpj.validar(numero)
