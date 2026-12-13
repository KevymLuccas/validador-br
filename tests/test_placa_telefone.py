import pytest

from validador_br import placa, telefone

# --- Placas ---


@pytest.mark.parametrize("valor", ["ABC1234", "ABC-1234", "abc-1234", " ABC 1234 "])
def test_placa_antiga(valor):
    assert placa.validar(valor)
    assert placa.eh_antiga(valor)
    assert not placa.eh_mercosul(valor)
    assert placa.formatar(valor) == "ABC-1234"


@pytest.mark.parametrize("valor", ["ABC1C34", "abc1c34", "BRA2E19", "ABC-1D23"])
def test_placa_mercosul(valor):
    assert placa.validar(valor)
    assert placa.eh_mercosul(valor)
    assert not placa.eh_antiga(valor)


@pytest.mark.parametrize(
    "valor", ["AB12345", "ABCD123", "ABC12345", "1BC1234", "ABC1C3D", "ABCC234", "AÇC1234", "", None, 1234567]
)
def test_placa_invalida(valor):
    assert not placa.validar(valor)


def test_placa_formatar_mercosul_sem_hifen():
    assert placa.formatar("abc-1d23") == "ABC1D23"


def test_placa_formatar_invalida():
    with pytest.raises(ValueError):
        placa.formatar("AB12345")


@pytest.mark.parametrize(
    ("antiga", "mercosul"),
    [
        ("ABC1034", "ABC1A34"),
        ("ABC1134", "ABC1B34"),
        ("ABC1234", "ABC1C34"),
        ("ABC1334", "ABC1D34"),
        ("ABC1434", "ABC1E34"),
        ("ABC1534", "ABC1F34"),
        ("ABC1634", "ABC1G34"),
        ("ABC1734", "ABC1H34"),
        ("ABC1834", "ABC1I34"),
        ("ABC1934", "ABC1J34"),
    ],
)
def test_tabela_de_conversao(antiga, mercosul):
    assert placa.converter_para_mercosul(antiga) == mercosul
    assert placa.converter_para_antiga(mercosul) == antiga


def test_conversao_aceita_formatacao_e_minusculas():
    assert placa.converter_para_mercosul("abc-1234") == "ABC1C34"


def test_conversao_de_placa_ja_convertida_nao_muda():
    assert placa.converter_para_mercosul("ABC1C34") == "ABC1C34"
    assert placa.converter_para_antiga("ABC-1234") == "ABC1234"


@pytest.mark.parametrize("valor", ["ABC1K34", "ABC1Z34", "XYZ9Z99"])
def test_mercosul_sem_equivalente_antigo(valor):
    with pytest.raises(ValueError):
        placa.converter_para_antiga(valor)


def test_conversao_de_placa_invalida():
    with pytest.raises(ValueError):
        placa.converter_para_mercosul("AB12345")
    with pytest.raises(ValueError):
        placa.converter_para_antiga("AB12345")


def test_ida_e_volta_em_placas_geradas():
    for _ in range(300):
        antiga = placa.gerar(mercosul=False)
        assert placa.eh_antiga(antiga)
        assert placa.converter_para_antiga(placa.converter_para_mercosul(antiga)) == antiga


def test_placas_geradas_sao_validas():
    for _ in range(300):
        assert placa.eh_mercosul(placa.gerar())
    assert placa.gerar(mercosul=False, formatado=True)[3] == "-"


# --- Telefone ---


@pytest.mark.parametrize(
    "valor",
    [
        "(11) 91234-5678",
        "11912345678",
        "+55 11 91234-5678",
        "5511912345678",
        "+55 (21) 98765-4321",
        "61.98123.4567",
        "(31) 7123-45678",  # faixa 7 também é do SMP
    ],
)
def test_celulares_validos(valor):
    assert telefone.validar(valor)
    assert telefone.eh_celular(valor)
    assert not telefone.eh_fixo(valor)


@pytest.mark.parametrize("valor", ["(11) 2345-6789", "1123456789", "+55 51 3456-7890", "(84) 6123-4567", "555123456789"])
def test_fixos_validos(valor):
    assert telefone.validar(valor)
    assert telefone.eh_fixo(valor)
    assert not telefone.eh_celular(valor)


@pytest.mark.parametrize(
    "valor",
    [
        "(20) 91234-5678",  # DDD inexistente
        "(10) 2345-6789",
        "(23) 91234-5678",
        "(11) 61234-5678",  # celular deve começar com 7, 8 ou 9
        "(11) 1234-5678",  # fixo deve começar de 2 a 6
        "(11) 7234-5678",  # 8 dígitos começando com 7 não é fixo
        "912345678",  # sem DDD
        "(11) 91234-567",
        "(11) 91234-56789",
        "(11) 9123A-5678",
        "",
        None,
    ],
)
def test_telefones_invalidos(valor):
    assert not telefone.validar(valor)


def test_ddds():
    assert len(telefone.DDDS) == 67
    assert telefone.ddd_valido("11")
    assert telefone.ddd_valido(99)
    for inexistente in ("10", "20", "23", "25", "26", "29", "30", "36", "39", "40", "50", "52", "56", "57", "58", "59",
                        "60", "70", "72", "76", "78", "80", "90"):
        assert not telefone.ddd_valido(inexistente), inexistente


def test_telefone_formatar():
    assert telefone.formatar("11912345678") == "(11) 91234-5678"
    assert telefone.formatar("1123456789") == "(11) 2345-6789"
    assert telefone.formatar("+55 11 91234-5678", internacional=True) == "+55 11 91234-5678"
    assert telefone.formatar("(11) 2345-6789", internacional=True) == "+55 11 2345-6789"


def test_telefone_formatar_invalido():
    with pytest.raises(ValueError):
        telefone.formatar("(20) 91234-5678")


def test_telefone_limpar_remove_codigo_do_pais():
    assert telefone.limpar("+55 (11) 91234-5678") == "11912345678"
    assert telefone.limpar("55 55 91234-5678") == "55912345678"  # DDD 55 com código do país
