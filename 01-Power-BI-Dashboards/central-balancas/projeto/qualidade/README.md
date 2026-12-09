# Squad de Qualidade e Confiança dos Dados

Agentes em `.claude/agents/`. Complementa `especialista-qa` (QA do relatório e checklist) com a verificação **dos dados e das regras**.

| Agente | Pergunta que responde | Saída |
|---|---|---|
| `qualidade-lider` | Posso confiar nos números agora? | `relatorios/<data>-resumo.md` (semáforo) |
| `qualidade-drift` | A estrutura da planilha mudou? | `relatorios/<data>-drift.md`, `snapshots/` |
| `qualidade-perfilador` | O conteúdo está íntegro? | `relatorios/<data>-perfil.md` |
| `qualidade-regras` | As regras de negócio passam nos testes? | `regras/`, `relatorios/<data>-regras.md` |
| `qualidade-reconciliador` | O BI bate com a planilha? | `relatorios/<data>-reconciliacao.md` |

## Fluxo

`drift → perfilador → regras → reconciliador → resumo (líder)`

Quando rodar: planilha nova/alterada, antes de Atualizar e de publicar, e ao fechar o gate de QA (etapa 6 / 7).

## Estrutura

```
qualidade/
  scripts/      drift.py, perfil.py, reconcilia.py (python -I, stdlib)
  regras/       regras.md (catálogo R01…), test_regras.py
  snapshots/    estrutura das fontes por data
  relatorios/   um arquivo por agente e data
```

## Regras

1. Reporta, não corrige: a correção é do usuário (planilha) ou do `especialista-dados` (modelo).
2. Os números do BI vêm do usuário; o squad calcula o lado da planilha e a tabela "esperado".
3. Dados reais ficam só nesta pasta local; nada daqui vai para portfólio ou Git sem revisão.
4. Acionar: *"use o qualidade-lider para rodar a rodada de hoje"*.
