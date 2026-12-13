import io
import subprocess
import sys

import pytest

from validador_br import cnpj, cpf, pis
from validador_br._util import dv_modulo11, pesos_ciclicos, todos_iguais, valor_caractere
from validador_br.cli import main


def test_cnpj_alfanumerico_valido(capsys):
    assert main(["cnpj", "12abc34501de35"]) == 0
    saida = capsys.readouterr().out
    assert "válido    12.ABC.345/01DE-35" in saida
    assert "alfanumérico" in saida


def test_valor_invalido_retorna_1(capsys):
    assert main(["cpf", "123.456.789-00"]) == 1
    assert "inválido  123.456.789-00" in capsys.readouterr().out


def test_varios_valores(capsys):
    assert main(["placa", "ABC-1234", "AB12345"]) == 1
    saida = capsys.readouterr().out
    assert "Mercosul: ABC1C34" in saida
    assert "inválido  AB12345" in saida


def test_modo_quieto(capsys):
    assert main(["-q", "cnpj", "12.ABC.345/01DE-35"]) == 0
    assert capsys.readouterr().out.strip() == "válido    12.ABC.345/01DE-35"


def test_apelido_chave(capsys):
    from validador_br import chave_nfe

    chave = chave_nfe.gerar(uf="MG")
    assert main(["chave", chave]) == 0
    saida = capsys.readouterr().out
    assert "UF: MG (31)" in saida
    assert "modelo: 55 (NF-e)" in saida


def test_telefone(capsys):
    assert main(["telefone", "11912345678"]) == 0
    saida = capsys.readouterr().out
    assert "(11) 91234-5678" in saida
    assert "celular" in saida


@pytest.mark.parametrize(("tipo", "validar"), [("cpf", cpf.validar), ("pis", pis.validar), ("cnpj", cnpj.validar)])
def test_gerar(capsys, tipo, validar):
    assert main([tipo, "--gerar", "5"]) == 0
    linhas = capsys.readouterr().out.split()
    assert len(linhas) == 5
    assert all(validar(linha) for linha in linhas)


def test_gerar_cnpj_alfanumerico(capsys):
    assert main(["cnpj", "-g", "5", "-a"]) == 0
    linhas = capsys.readouterr().out.split()
    assert all(cnpj.eh_alfanumerico(linha) for linha in linhas)


def test_gerar_nao_suportado():
    with pytest.raises(SystemExit) as erro:
        main(["cep", "--gerar", "1"])
    assert erro.value.code == 2


def test_tipo_desconhecido():
    with pytest.raises(SystemExit) as erro:
        main(["rg", "123"])
    assert erro.value.code == 2


def test_le_da_entrada_padrao(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("01310-100\n\n123\n"))
    assert main(["cep"]) == 1
    saida = capsys.readouterr().out
    assert "válido    01310-100" in saida
    assert "inválido  123" in saida


def test_python_m_validador_br():
    resultado = subprocess.run(
        [sys.executable, "-m", "validador_br", "cnpj", "12.ABC.345/01DE-35"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"},
        check=False,
    )
    assert resultado.returncode == 0
    assert "12.ABC.345/01DE-35" in resultado.stdout


# --- Funções auxiliares ---


def test_valor_caractere():
    assert [valor_caractere(c) for c in "09AZ"] == [0, 9, 17, 42]


def test_pesos_ciclicos():
    assert pesos_ciclicos(12) == [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    assert pesos_ciclicos(13) == [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]


def test_dv_modulo11_restos_0_e_1_viram_zero():
    assert dv_modulo11([11], [1]) == 0
    assert dv_modulo11([12], [1]) == 0
    assert dv_modulo11([13], [1]) == 9
    with pytest.raises(ValueError):
        dv_modulo11([1, 2], [1])


def test_todos_iguais():
    assert todos_iguais("1111")
    assert not todos_iguais("1112")
