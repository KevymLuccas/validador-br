# validador-br

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
![Testes](https://img.shields.io/badge/testes-292%20passando-2ea44f)
![Dependências](https://img.shields.io/badge/depend%C3%AAncias-nenhuma-blue)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)

Valida, formata, limpa e gera documentos brasileiros em Python puro — já pronto para o **CNPJ alfanumérico** que a Receita Federal começa a emitir em julho de 2026.

<p align="center"><img src="docs/terminal.png" alt="validador-br rodando no terminal" width="90%"></p>

## O problema

A partir de julho de 2026, novos CNPJs podem ter letras: `12.ABC.345/01DE-35` é um CNPJ válido. Validadores que aceitam apenas dígitos vão rejeitar clientes, fornecedores e notas fiscais legítimas. E o problema não fica só no cadastro: o CNPJ do emitente faz parte da **chave de acesso** da NF-e, que também passa a ter letras.

O `validador-br` resolve isso com uma API pequena e previsível, sem nenhuma dependência, para os documentos mais usados no dia a dia de sistemas brasileiros.

## Recursos

- **CNPJ numérico e alfanumérico** com o cálculo oficial da Receita Federal (letras minúsculas são normalizadas).
- **Chave de acesso** de NF-e, NFC-e, CT-e e MDF-e: valida e decompõe em UF, data, emitente, modelo, série, número etc. — inclusive com CNPJ alfanumérico.
- **Placas** no padrão antigo e Mercosul, com conversão nos dois sentidos.
- **Geradores** de números válidos para testes e dados fictícios.
- **CLI** para validar ou gerar documentos direto do terminal.
- Tipagem completa (`py.typed`), docstrings em português e zero dependências.

## Documentos suportados

| Módulo | Documento | Valida | Formata | Gera | Observação |
|---|---|:---:|:---:|:---:|---|
| `cpf` | CPF | ✅ | `000.000.000-00` | ✅ | rejeita dígitos repetidos |
| `cnpj` | CNPJ (numérico e alfanumérico) | ✅ | `00.000.000/0000-00` | ✅ | `gerar(alfanumerico=True)` |
| `pis` | PIS/PASEP/NIT/NIS | ✅ | `000.00000.00-0` | ✅ | |
| `renavam` | RENAVAM | ✅ | 11 dígitos | ✅ | aceita o formato antigo de 9 dígitos |
| `placa` | Placa antiga e Mercosul | ✅ | `ABC-1234` / `ABC1D23` | ✅ | conversão antiga ↔ Mercosul |
| `chave_nfe` | Chave de acesso (NF-e, NFC-e, CT-e, MDF-e) | ✅ | blocos de 4 | ✅ | `decompor()` |
| `telefone` | Telefone fixo e celular | ✅ | `(11) 91234-5678` | — | confere DDD e faixa do número |
| `cep` | CEP | ✅ | `00000-000` | — | só formato (não há dígito verificador) |

## Instalação

```bash
pip install git+https://github.com/KevymLuccas/validador-br
```

Requer Python 3.10 ou superior. Nenhuma dependência é instalada junto.

## Uso como biblioteca

Todos os módulos seguem o mesmo padrão: `limpar`, `validar`, `formatar` e, quando faz sentido, `gerar`. `validar` nunca levanta exceção — devolve `True` ou `False`. `formatar` levanta `ValueError` se o valor não tiver a estrutura do documento.

```python
from validador_br import cnpj, cpf, chave_nfe, placa, telefone

# CNPJ alfanumérico (exemplo oficial da Receita Federal)
cnpj.validar("12.ABC.345/01DE-35")     # True
cnpj.validar("12abc34501de35")         # True (minúsculas são normalizadas)
cnpj.formatar("12abc34501de35")        # '12.ABC.345/01DE-35'
cnpj.eh_alfanumerico("12ABC34501DE35") # True
cnpj.calcular_dv("12ABC34501DE")       # '35'
cnpj.gerar(alfanumerico=True)          # ex.: 'GDAQ5HJSB0BU78'

# CPF
numero = cpf.gerar()                   # CPF válido e aleatório para testes
cpf.validar(numero)                    # True
cpf.validar("111.111.111-11")          # False (dígitos repetidos)
cpf.limpar("123.456.789-09")           # '12345678909'

# Placas
placa.converter_para_mercosul("ABC-1234")  # 'ABC1C34'
placa.converter_para_antiga("ABC1C34")     # 'ABC1234'
placa.eh_mercosul("abc1c34")               # True

# Telefone
telefone.formatar("11912345678")                     # '(11) 91234-5678'
telefone.formatar("+55 11 2345-6789", internacional=True)  # '+55 11 2345-6789'
telefone.eh_celular("(11) 91234-5678")               # True
telefone.validar("(20) 91234-5678")                  # False (DDD inexistente)
```

### Chave de acesso da NF-e

```python
from datetime import date
from validador_br import chave_nfe

chave = chave_nfe.gerar(uf="SP", emissao=date(2026, 7, 1), cnpj="12ABC34501DE35", serie=1, numero=1234)
chave_nfe.validar(chave)   # True
chave_nfe.formatar(chave)  # '3526 0712 ABC3 4501 DE35 5500 1000 0012 341...' (código numérico aleatório)

dados = chave_nfe.decompor(chave)
dados.uf                   # 'SP'
dados.ano, dados.mes       # (2026, 7)
dados.tipo_emitente        # 'CNPJ'
dados.documento_emitente   # '12ABC34501DE35'
dados.modelo_descricao     # 'NF-e'
dados.numero               # '000001234'
```

`decompor` devolve um `dataclass` imutável com todos os campos da chave. A validação confere o formato, o dígito verificador, o código IBGE da UF e o mês.

## CNPJ alfanumérico

A Instrução Normativa RFB nº 2.229/2024 alterou a IN RFB nº 2.119/2022 para permitir letras no CNPJ a partir de julho de 2026. CNPJs já existentes não mudam.

- As **12 primeiras posições** (raiz + ordem) podem ter dígitos ou letras de **A a Z**; os **2 dígitos verificadores** continuam numéricos.
- Cada caractere vale o seu **código ASCII menos 48**: `0`–`9` valem 0–9, `A` vale 17, `B` vale 18 ... `Z` vale 42.
- Os dígitos verificadores usam o **módulo 11** com pesos de 2 a 9 da direita para a esquerda — o mesmo cálculo do CNPJ numérico, que continua funcionando sem mudança.
- A Receita orienta aceitar **todas as 26 letras**; o bloqueio de combinações indesejadas é feito por ela na hora de emitir o número.

Fontes oficiais:

- [Página do projeto CNPJ Alfanumérico — Receita Federal](https://www.gov.br/receitafederal/pt-br/acesso-a-informacao/acoes-e-programas/programas-e-atividades/cnpj-alfanumerico)
- [Perguntas e respostas — Receita Federal (PDF)](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/perguntas-e-respostas/cnpj/cnpj-alfanumerico.pdf)
- [Cálculo do DV do CNPJ alfanumérico — Serpro (PDF)](https://serpro.gov.br/menu/noticias/videos/calculodvcnpjalfanaumerico.pdf)
- [Simulador Nacional de CNPJ](https://servicos.receitafederal.gov.br/servico/cnpj-alfa/simular), para gerar CNPJs fictícios oficiais
- Nota Técnica Conjunta 2025.001 do [Portal da NF-e](https://www.nfe.fazenda.gov.br/portal/), que leva o CNPJ alfanumérico para a chave de acesso

Os testes usam o exemplo resolvido do documento de perguntas e respostas (`12.ABC.345/01DE-35`) e os exemplos `AA345678/000A-29` e `12.345.678/000A-08` da pergunta 23. O exemplo `AA345678/0003-29`, da mesma pergunta, não confere com o próprio algoritmo oficial (o DV correto seria `86`) e por isso não é usado como referência.

## Linha de comando

Depois de instalar, use `validador-br` (ou `python -m validador_br`):

```bash
validador-br cnpj 12.ABC.345/01DE-35
```

```text
válido    12.ABC.345/01DE-35
          tipo: alfanumérico
          raiz: 12ABC345
```

```bash
validador-br placa ABC-1234 XYZ9Z99 AB12345
```

```text
válido    ABC-1234
          padrão: antigo
          Mercosul: ABC1C34
válido    XYZ9Z99
          padrão: Mercosul
          antiga: sem equivalente
inválido  AB12345
```

Gerar documentos para testes:

```bash
validador-br cpf --gerar 3
validador-br cnpj --gerar 2 --alfanumerico
```

| Opção | Descrição |
|---|---|
| `tipo` | `cpf`, `cnpj`, `pis`, `renavam`, `placa`, `chave-nfe`, `telefone` ou `cep` |
| `valores` | um ou mais valores; sem valores, lê um por linha da entrada padrão |
| `-g N`, `--gerar N` | gera N documentos válidos (CPF, CNPJ, PIS, RENAVAM, placa, chave) |
| `-a`, `--alfanumerico` | com `--gerar`, gera CNPJs alfanuméricos |
| `-q`, `--quieto` | mostra só válido/inválido e o valor formatado |

O código de saída é `0` quando todos os valores são válidos e `1` quando algum é inválido — prático para scripts e CI.

## Regras e fontes

| Documento | Regra | Fonte |
|---|---|---|
| CNPJ | módulo 11, ASCII − 48, pesos 2–9 | Receita Federal e Serpro (links acima) |
| Chave de acesso | 44 posições, módulo 11, pesos 2–9 | NT Conjunta 2025.001 (Portal da NF-e) |
| CPF | módulo 11, pesos 10–2 e 11–2 | [Cadastro de Pessoas Físicas — Wikipédia](https://pt.wikipedia.org/wiki/Cadastro_de_Pessoas_F%C3%ADsicas) |
| RENAVAM | 11 dígitos, "módulo 11, peso 9" | Portarias DENATRAN [nº 27/2013](https://www.normasbrasil.com.br/norma/portaria-27-2013_250594.html) e [nº 3/1986](https://www.normasbrasil.com.br/norma/portaria-3-1986_250623.html) |
| Placa | `LLLNNNN` e `LLLNLNN`, 5ª posição 0→A ... 9→J | Resoluções CONTRAN [nº 780/2019](https://www.legisweb.com.br/legislacao/?id=424984) e [nº 969/2022](https://www.gov.br/transportes/pt-br/pt-br/assuntos/transito/conteudo-contran/resolucoes/resolucao9692022.pdf) |
| Telefone | fixo 8 dígitos (2–6), celular 9 dígitos (7–9), 67 DDDs | [Resolução Anatel nº 749/2022](https://informacoes.anatel.gov.br/legislacao/resolucoes/2022/1641-resolucao-749) e [Plano de Numeração](https://www.gov.br/anatel/pt-br/regulado/numeracao/plano-de-numeracao-brasileiro) |
| PIS/PASEP/NIT | módulo 11, pesos 3,2,9,8,7,6,5,4,3,2 | regra de mercado amplamente usada; não há publicação oficial do cálculo |
| CEP | 8 dígitos, sem dígito verificador | formato dos Correios |

## Limitações

- **Título de eleitor e CNH ficaram de fora de propósito.** A Resolução TSE nº 20.132/1998 descreve a estrutura do título, mas não os pesos do cálculo nem os casos especiais de alguns estados; o cálculo dos dígitos da CNH é gerado pelo sistema do DENATRAN e não é publicado. Os algoritmos que circulam têm variações, e este projeto só implementa regras verificáveis em fonte pública.
- `validar` confere estrutura e dígitos verificadores, não a existência do documento. Um CPF ou CNPJ válido pode não estar cadastrado.
- O CEP é validado apenas pelo formato; para saber se ele existe é preciso consultar os Correios.
- Telefones especiais (0800, 0300, 4004, números curtos como 190) não são tratados.
- Na chave de acesso, o tipo de emitente (CNPJ ou CPF) é deduzido pelos dígitos verificadores, pois a chave não traz essa informação.

## Desenvolvimento

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -e . pytest
pytest
```

A suíte tem 292 testes, 15 deles de validação cruzada. O arquivo `tests/test_cruzado.py` compara os resultados com bibliotecas independentes (`validate-docbr`, `brazilnum` e `python-stdnum`) em milhares de números aleatórios; ele é ignorado automaticamente se essas bibliotecas não estiverem instaladas:

```bash
pip install validate-docbr brazilnum python-stdnum
pytest tests/test_cruzado.py
```

Essas bibliotecas são usadas só nos testes; o pacote continua sem nenhuma dependência.

## Autor

**Kevym Luccas** — [github.com/KevymLuccas](https://github.com/KevymLuccas)

## Licença

[MIT](LICENSE)
