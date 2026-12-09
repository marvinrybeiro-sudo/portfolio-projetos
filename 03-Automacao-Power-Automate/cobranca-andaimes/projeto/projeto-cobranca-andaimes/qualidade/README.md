# Squad de qualidade — Cobranca Andaimes Contratada-C

Agentes em `.claude/agents/`. Scripts em Python puro, rodados com `python -I`.

| Agente | Pergunta | Ferramenta | Saída |
|---|---|---|---|
| `qualidade-lider` | Posso confiar nesta automação agora? | — | `relatorios/<data>-resumo.md` (semáforo) |
| `qualidade-estatica` | A definição está sã? | `flowlint`, `flowdoc`, `flowdiff` | `relatorios/<data>-lint.md` |
| `qualidade-seguranca` | Há exposição? | `flowlint`, `sanitizar` | `relatorios/<data>-seguranca.md` |
| `qualidade-contrato` | A fonte bate com o contrato? | `contrato` | `relatorios/<data>-contrato.md` |
| `qualidade-regras` | As regras passam? | `regras/test_regras.py` | `relatorios/<data>-regras.md` |
| `qualidade-reconciliador` | O fluxo entregou o que devia? | Python + `xlsx_lite` | `relatorios/<data>-reconciliacao.md` |

## Quando rodar

Ao importar um fluxo existente, quando a planilha mudar, antes de publicar e ao fechar o gate de testes. Peça: *"use o qualidade-lider para a rodada de hoje"*.

## Configuração

1. `flowlint.json`: ajuste `dominios_internos` e, com motivo, `desligar` e `niveis`.
2. `contrato-dados.json`: gere o esqueleto com `contrato.py esqueleto` e complete abas, tipos, chaves e `cobertura`. O arquivo inicial é **exemplo**.
3. `regras/`: troque R01 e R02 pelas regras do projeto.

## Regras

1. Reporta, não corrige.
2. Cobertura parcial não vira "OK": diga o que não foi verificado.
3. `relatorios/` e `dados-locais/` têm dados reais e ficam fora do Git.
