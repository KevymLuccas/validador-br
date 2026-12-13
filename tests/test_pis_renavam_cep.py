import pytest

from validador_br import cep, pis, renavam


def dv_pis_referencia(base: str) -> str:
    soma = sum(int(d) * p for d, p in zip(base, [3, 2, 9, 8, 7, 6, 5, 4, 3, 2]))
    dv = 11 - soma % 11
    return str(0 if dv >= 10 else dv)


def dv_renavam_referencia(base: str) -> str:
    # Portaria DENATRAN 3/1986: pesos 2..9 da direita para a esquerda, recomeçando.
    soma = 0
    peso = 2
    for digito in reversed(base):
        soma += int(digito) * peso
        peso = 2 if peso == 9 else peso + 1
    resto = soma % 11
    return "0" if resto in (0, 1) else str(11 - resto)


# --- PIS/PASEP/NIT ---


def test_pis_exemplo_calculado():
    # base 120.12345.67: soma = 119, resto 9 -> DV = 11 - 9 = 2
    base = "1201234567"
    assert pis.calcular_dv(base) == dv_pis_referencia(base) == "2"
    assert pis.validar("120.12345.67-2")


@pytest.mark.parametrize("base", ["1000000000", "1234567890", "2000000001", "1701234567", "1111111112"])
def test_pis_validos(base):
    numero = base + dv_pis_referencia(base)
    assert pis.validar(numero)
    assert pis.validar(pis.formatar(numero))


@pytest.mark.parametrize("digito", "0123456789")
def test_pis_rejeita_repetidos(digito):
    assert not pis.validar(digito * 11)


@pytest.mark.parametrize("valor", ["", "1234567890", "123456789012", "1201234567X", None, 12012345672])
def test_pis_invalidos(valor):
    assert not pis.validar(valor)


def test_pis_dv_errado():
    base = "1234567890"
    certo = dv_pis_referencia(base)
    errado = str((int(certo) + 1) % 10)
    assert not pis.validar(base + errado)


def test_pis_formatar():
    assert pis.formatar("12012345672") == "120.12345.67-2"
    with pytest.raises(ValueError):
        pis.formatar("123")


def test_pis_gerados_sempre_validos():
    for _ in range(500):
        numero = pis.gerar()
        assert pis.validar(numero)
        assert numero[10] == dv_pis_referencia(numero[:10])
        assert pis.limpar(pis.formatar(numero)) == numero
    assert pis.validar(pis.gerar(formatado=True))


# --- RENAVAM ---


def test_renavam_pesos_da_esquerda_para_a_direita():
    assert list(renavam._PESOS) == [3, 2, 9, 8, 7, 6, 5, 4, 3, 2]


@pytest.mark.parametrize("base", ["0123456789", "1000000000", "9876543210", "0000000001", "5555555554"])
def test_renavam_validos(base):
    numero = base + dv_renavam_referencia(base)
    assert renavam.validar(numero)


def test_renavam_formato_antigo_de_9_digitos():
    base10 = "0" + "12345678"  # 9 dígitos antigos = 8 de número + DV; completa com zeros
    numero11 = "0" + base10 + dv_renavam_referencia("0" + base10)
    antigo = numero11[2:]
    assert len(antigo) == 9
    assert renavam.validar(antigo)
    assert renavam.formatar(antigo) == numero11
    assert renavam.limpar(antigo) == numero11


@pytest.mark.parametrize("valor", ["", "1234567890", "123456789012", "0123456789X", "00000000000", None])
def test_renavam_invalidos(valor):
    assert not renavam.validar(valor)


def test_renavam_dv_errado():
    base = "0123456789"
    certo = dv_renavam_referencia(base)
    assert not renavam.validar(base + str((int(certo) + 1) % 10))


def test_renavam_gerados_sempre_validos():
    for _ in range(500):
        numero = renavam.gerar()
        assert len(numero) == 11
        assert renavam.validar(numero)
        assert numero[10] == dv_renavam_referencia(numero[:10])


def test_renavam_formatar_rejeita_tamanho_errado():
    with pytest.raises(ValueError):
        renavam.formatar("1234567890")


# --- CEP ---


@pytest.mark.parametrize("valor", ["01310-100", "01310100", "01.310-100", " 70040-010 "])
def test_cep_validos(valor):
    assert cep.validar(valor)


@pytest.mark.parametrize("valor", ["0131-010", "1310100", "013101000", "01310-10A", "", None, 1310100])
def test_cep_invalidos(valor):
    assert not cep.validar(valor)


def test_cep_formatar():
    assert cep.formatar("01310100") == "01310-100"
    assert cep.formatar("01310-100") == "01310-100"
    with pytest.raises(ValueError):
        cep.formatar("123")
