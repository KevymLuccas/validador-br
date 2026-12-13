"""Interface de linha de comando: ``validador-br <tipo> <valor> [<valor> ...]``."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

from validador_br import __version__, cep, chave_nfe, cnpj, cpf, pis, placa, renavam, telefone


@dataclass(frozen=True)
class _Documento:
    validar: Callable[[str], bool]
    formatar: Callable[[str], str]
    gerar: Callable[..., str] | None = None
    detalhes: Callable[[str], list[str]] = field(default=lambda _valor: [])


def _detalhes_cnpj(valor: str) -> list[str]:
    tipo = "alfanumérico" if cnpj.eh_alfanumerico(valor) else "numérico"
    return [f"tipo: {tipo}", f"raiz: {cnpj.raiz(valor)}"]


def _detalhes_placa(valor: str) -> list[str]:
    if placa.eh_antiga(valor):
        return ["padrão: antigo", f"Mercosul: {placa.converter_para_mercosul(valor)}"]
    try:
        antiga = placa.formatar(placa.converter_para_antiga(valor))
    except ValueError:
        antiga = "sem equivalente"
    return ["padrão: Mercosul", f"antiga: {antiga}"]


def _detalhes_telefone(valor: str) -> list[str]:
    tipo = "celular" if telefone.eh_celular(valor) else "fixo"
    return [f"tipo: {tipo}", f"internacional: {telefone.formatar(valor, internacional=True)}"]


def _detalhes_chave(valor: str) -> list[str]:
    c = chave_nfe.decompor(valor)
    return [
        f"UF: {c.uf} ({c.codigo_uf})",
        f"emissão: {c.mes:02d}/{c.ano}",
        f"emitente: {c.tipo_emitente} {c.documento_emitente}",
        f"modelo: {c.modelo} ({c.modelo_descricao})",
        f"série: {c.serie}",
        f"número: {c.numero}",
        f"tipo de emissão: {c.tipo_emissao}",
        f"código numérico: {c.codigo_numerico}",
        f"dígito verificador: {c.dv}",
    ]


_DOCUMENTOS: dict[str, _Documento] = {
    "cpf": _Documento(cpf.validar, cpf.formatar, lambda **_: cpf.gerar(formatado=True)),
    "cnpj": _Documento(
        cnpj.validar,
        cnpj.formatar,
        lambda alfanumerico=False: cnpj.gerar(alfanumerico=alfanumerico, formatado=True),
        _detalhes_cnpj,
    ),
    "cep": _Documento(cep.validar, cep.formatar),
    "pis": _Documento(pis.validar, pis.formatar, lambda **_: pis.gerar(formatado=True)),
    "renavam": _Documento(renavam.validar, renavam.formatar, lambda **_: renavam.gerar()),
    "placa": _Documento(
        placa.validar, placa.formatar, lambda **_: placa.gerar(formatado=True), _detalhes_placa
    ),
    "chave-nfe": _Documento(
        chave_nfe.validar,
        chave_nfe.formatar,
        lambda **_: chave_nfe.gerar(formatado=True),
        _detalhes_chave,
    ),
    "telefone": _Documento(telefone.validar, telefone.formatar, None, _detalhes_telefone),
}
_APELIDOS = {"chave": "chave-nfe", "nfe": "chave-nfe", "pasep": "pis", "nit": "pis", "fone": "telefone"}


def _criar_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="validador-br",
        description="Valida, formata e gera documentos brasileiros.",
        epilog=(
            "exemplos:\n"
            "  validador-br cnpj 12.ABC.345/01DE-35\n"
            "  validador-br placa ABC-1234\n"
            "  validador-br cpf --gerar 3\n"
            "  validador-br cnpj --gerar 2 --alfanumerico"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    tipos = sorted(_DOCUMENTOS) + sorted(_APELIDOS)
    parser.add_argument("tipo", choices=tipos, metavar="tipo", help=f"um de: {', '.join(sorted(_DOCUMENTOS))}")
    parser.add_argument("valores", nargs="*", help="valores a validar (ou um por linha na entrada padrão)")
    parser.add_argument("-g", "--gerar", type=int, metavar="N", help="gera N documentos válidos para testes")
    parser.add_argument("-a", "--alfanumerico", action="store_true", help="com --gerar cnpj, gera CNPJs alfanuméricos")
    parser.add_argument("-q", "--quieto", action="store_true", help="não mostra os detalhes extras")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def _formatar_seguro(documento: _Documento, valor: str) -> str:
    try:
        return documento.formatar(valor)
    except ValueError:
        return valor


def main(argv: Sequence[str] | None = None) -> int:
    """Ponto de entrada da CLI. Devolve 0 se todos os valores forem válidos e 1 caso contrário."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    parser = _criar_parser()
    args = parser.parse_args(argv)
    tipo = _APELIDOS.get(args.tipo, args.tipo)
    documento = _DOCUMENTOS[tipo]

    if args.gerar is not None:
        if documento.gerar is None:
            parser.error(f"não é possível gerar {tipo}")
        if args.gerar < 1:
            parser.error("--gerar precisa de um número maior que zero")
        for _ in range(args.gerar):
            print(documento.gerar(alfanumerico=args.alfanumerico))
        return 0

    valores = list(args.valores)
    if not valores and not sys.stdin.isatty():
        valores = [linha.strip() for linha in sys.stdin if linha.strip()]
    if not valores:
        parser.error("informe ao menos um valor")

    todos_validos = True
    for valor in valores:
        if documento.validar(valor):
            print(f"válido    {_formatar_seguro(documento, valor)}")
            if not args.quieto:
                for linha in documento.detalhes(valor):
                    print(f"          {linha}")
        else:
            todos_validos = False
            print(f"inválido  {valor}")
    return 0 if todos_validos else 1


if __name__ == "__main__":
    raise SystemExit(main())
