"""validador-br: valida, formata, limpa e gera documentos brasileiros.

Cada documento fica em um módulo próprio com a mesma interface básica
(``limpar``, ``validar``, ``formatar`` e, quando faz sentido, ``gerar``)::

    from validador_br import cnpj, cpf

    cnpj.validar("12.ABC.345/01DE-35")  # True — CNPJ alfanumérico
    cpf.formatar("12345678909")         # '123.456.789-09'
"""

from validador_br import cep, chave_nfe, cnpj, cpf, pis, placa, renavam, telefone

__all__ = ["cep", "chave_nfe", "cnpj", "cpf", "pis", "placa", "renavam", "telefone"]

__version__ = "0.1.0"
