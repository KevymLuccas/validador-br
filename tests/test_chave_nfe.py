from datetime import date

import pytest

from validador_br import chave_nfe, cnpj, cpf


def dv_chave_referencia(base: str) -> str:
    """Implementação independente do DV da chave (NT Conjunta 2025.001)."""
    soma = 0
    peso = 2
    for caractere in reversed(base):
        soma += (ord(caractere) - 48) * peso
        peso = 2 if peso == 9 else peso + 1
    dv = 11 - soma % 11
    return "0" if dv >= 10 else str(dv)


def montar(
    cuf="35", aamm="2607", emitente="12ABC34501DE35", modelo="55", serie="001", numero="000001234", tp="1", cnf="12345678"
):
    base = cuf + aamm + emitente + modelo + serie + numero + tp + cnf
    assert len(base) == 43
    return base + dv_chave_referencia(base)


CHAVE_ALFA = montar()
CHAVE_NUMERICA = montar(cuf="41", aamm="2512", emitente="12345678000195", modelo="65", serie="002", numero="000098765")


def test_chave_com_cnpj_alfanumerico():
    assert len(CHAVE_ALFA) == 44
    assert chave_nfe.validar(CHAVE_ALFA)


def test_chave_com_cnpj_numerico():
    assert chave_nfe.validar(CHAVE_NUMERICA)


def test_chave_em_minusculas_e_formatada():
    assert chave_nfe.validar(CHAVE_ALFA.lower())
    assert chave_nfe.validar(chave_nfe.formatar(CHAVE_ALFA))


def test_calcular_dv_bate_com_referencia():
    assert chave_nfe.calcular_dv(CHAVE_ALFA[:43]) == CHAVE_ALFA[43]
    assert chave_nfe.calcular_dv(CHAVE_NUMERICA[:43]) == CHAVE_NUMERICA[43]


def test_dv_errado():
    errada = CHAVE_ALFA[:43] + str((int(CHAVE_ALFA[43]) + 1) % 10)
    assert not chave_nfe.validar(errada)


@pytest.mark.parametrize("cuf", ["00", "10", "20", "30", "34", "36", "54", "99"])
def test_uf_inexistente(cuf):
    assert not chave_nfe.validar(montar(cuf=cuf))


@pytest.mark.parametrize("aamm", ["2600", "2613", "2699"])
def test_mes_invalido(aamm):
    assert not chave_nfe.validar(montar(aamm=aamm))


@pytest.mark.parametrize(
    "valor",
    [
        CHAVE_ALFA[:43],  # curta
        CHAVE_ALFA + "0",  # longa
        "AB" + CHAVE_ALFA[2:],  # letra na UF
        CHAVE_ALFA[:20] + "5A" + CHAVE_ALFA[22:],  # letra no modelo
        CHAVE_ALFA[:43] + "X",  # letra no DV
        "",
        None,
    ],
)
def test_formato_invalido(valor):
    assert not chave_nfe.validar(valor)


def test_formatar_em_blocos_de_4():
    formatada = chave_nfe.formatar(CHAVE_ALFA)
    blocos = formatada.split(" ")
    assert len(blocos) == 11
    assert all(len(b) == 4 for b in blocos)
    assert chave_nfe.limpar(formatada) == CHAVE_ALFA


def test_formatar_rejeita_formato_invalido():
    with pytest.raises(ValueError):
        chave_nfe.formatar("123")


def test_decompor_cnpj_alfanumerico():
    d = chave_nfe.decompor(chave_nfe.formatar(CHAVE_ALFA))
    assert d.chave == CHAVE_ALFA
    assert (d.codigo_uf, d.uf) == ("35", "SP")
    assert (d.aamm, d.ano, d.mes) == ("2607", 2026, 7)
    assert d.cnpj_cpf_emitente == "12ABC34501DE35"
    assert d.tipo_emitente == "CNPJ"
    assert d.documento_emitente == "12ABC34501DE35"
    assert (d.modelo, d.modelo_descricao) == ("55", "NF-e")
    assert d.serie == "001"
    assert d.numero == "000001234"
    assert d.tipo_emissao == "1"
    assert d.codigo_numerico == "12345678"
    assert d.dv == CHAVE_ALFA[43]


def test_decompor_cnpj_numerico_nfce():
    d = chave_nfe.decompor(CHAVE_NUMERICA)
    assert d.uf == "PR"
    assert (d.ano, d.mes) == (2025, 12)
    assert d.tipo_emitente == "CNPJ"
    assert d.modelo_descricao == "NFC-e"
    assert d.serie == "002"


def test_decompor_emitente_cpf():
    um_cpf = "12345678909"
    assert cpf.validar(um_cpf) and not cnpj.validar("000" + um_cpf)
    chave = montar(emitente="000" + um_cpf)
    d = chave_nfe.decompor(chave)
    assert d.tipo_emitente == "CPF"
    assert d.documento_emitente == um_cpf


def test_decompor_emitente_desconhecido():
    d = chave_nfe.decompor(montar(emitente="12345678000100"))
    assert d.tipo_emitente == "desconhecido"


@pytest.mark.parametrize(("modelo", "nome"), [("55", "NF-e"), ("65", "NFC-e"), ("57", "CT-e"), ("67", "CT-e OS"), ("58", "MDF-e"), ("99", "desconhecido")])
def test_modelos(modelo, nome):
    assert chave_nfe.decompor(montar(modelo=modelo)).modelo_descricao == nome


def test_decompor_chave_invalida():
    with pytest.raises(ValueError):
        chave_nfe.decompor(CHAVE_ALFA[:43] + "X")


def test_gerar_com_parametros():
    chave = chave_nfe.gerar(uf="RJ", emissao=date(2026, 7, 15), cnpj="12.ABC.345/01DE-35", modelo="65", serie=7, numero=42)
    d = chave_nfe.decompor(chave)
    assert d.uf == "RJ"
    assert (d.ano, d.mes) == (2026, 7)
    assert d.documento_emitente == "12ABC34501DE35"
    assert d.modelo == "65"
    assert d.serie == "007"
    assert d.numero == "000000042"
    assert chave[43] == dv_chave_referencia(chave[:43])


def test_gerar_aceita_codigo_ibge():
    assert chave_nfe.decompor(chave_nfe.gerar(uf="53")).uf == "DF"


def test_gerados_sempre_validos():
    for _ in range(300):
        chave = chave_nfe.gerar(cnpj=cnpj.gerar(alfanumerico=True))
        assert chave_nfe.validar(chave)
        assert chave[43] == dv_chave_referencia(chave[:43])
    assert chave_nfe.validar(chave_nfe.gerar(formatado=True))


@pytest.mark.parametrize(
    "kwargs",
    [
        {"uf": "XX"},
        {"cnpj": "12.ABC.345/01DE-00"},
        {"modelo": "5"},
        {"serie": 1000},
        {"numero": 0},
        {"tipo_emissao": 10},
    ],
)
def test_gerar_rejeita_parametros_invalidos(kwargs):
    with pytest.raises(ValueError):
        chave_nfe.gerar(**kwargs)
