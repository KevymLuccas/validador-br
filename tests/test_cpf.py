import pytest

from validador_br import cpf


def cpf_referencia(base: str) -> str:
    """Implementação independente (forma clássica ``soma * 10 % 11``)."""
    d1 = sum(int(base[i]) * (10 - i) for i in range(9)) * 10 % 11 % 10
    d2 = sum(int((base + str(d1))[i]) * (11 - i) for i in range(10)) * 10 % 11 % 10
    return f"{base}{d1}{d2}"


# Números montados a partir de bases fictícias com a implementação de referência.
VALIDOS = [cpf_referencia(b) for b in ("123456789", "000000001", "987654321", "100000000", "246813579")]


@pytest.mark.parametrize("numero", VALIDOS)
def test_validos_sem_pontuacao(numero):
    assert cpf.validar(numero)


@pytest.mark.parametrize("numero", VALIDOS)
def test_validos_formatados(numero):
    assert cpf.validar(cpf.formatar(numero))


def test_dv_do_exemplo_classico():
    assert cpf.calcular_dv("123456789") == "09"
    assert cpf.validar("123.456.789-09")


@pytest.mark.parametrize("digito", "0123456789")
def test_rejeita_digitos_repetidos(digito):
    assert not cpf.validar(digito * 11)


@pytest.mark.parametrize(
    "valor",
    ["123.456.789-00", "12345678908", "1234567890", "123456789091", "", "abc.def.ghi-jk", "123.456.789-0a"],
)
def test_invalidos(valor):
    assert not cpf.validar(valor)


@pytest.mark.parametrize("valor", [None, 12345678909, ["12345678909"]])
def test_tipos_invalidos_devolvem_false(valor):
    assert cpf.validar(valor) is False


def test_limpar():
    assert cpf.limpar(" 123.456.789-09 ") == "12345678909"


def test_formatar_e_limpar_sao_inversos():
    numero = cpf.gerar()
    assert cpf.limpar(cpf.formatar(numero)) == numero
    assert cpf.formatar(cpf.formatar(numero)) == cpf.formatar(numero)


def test_formatar():
    assert cpf.formatar("12345678909") == "123.456.789-09"


def test_formatar_rejeita_tamanho_errado():
    with pytest.raises(ValueError):
        cpf.formatar("1234")


def test_calcular_dv_rejeita_base_invalida():
    with pytest.raises(ValueError):
        cpf.calcular_dv("12345678")


def test_gerados_sempre_validos():
    for _ in range(500):
        numero = cpf.gerar()
        assert len(numero) == 11
        assert cpf.validar(numero)
        assert numero == cpf_referencia(numero[:9])


def test_gerar_formatado():
    numero = cpf.gerar(formatado=True)
    assert len(numero) == 14 and numero[3] == "." and numero[11] == "-"
    assert cpf.validar(numero)


def test_alterar_um_digito_verificador_invalida():
    for _ in range(200):
        numero = cpf.gerar()
        for i in (9, 10):
            trocado = numero[:i] + str((int(numero[i]) + 1) % 10) + numero[i + 1 :]
            assert not cpf.validar(trocado)


def test_colisao_conhecida_do_modulo_11():
    # Restos 0 e 1 geram o mesmo DV, então trocar um dígito nem sempre é detectado.
    assert cpf.validar("12345678909")
    assert cpf.validar("22345678909")
