# Squad de Qualidade e Confiança dos Dados — Dashboard Consumo Pintura

Agentes em `.claude/agents/`. Complementa `especialista-qa` (QA do relatório e checklist) com a verificação **dos dados e das regras**. Scripts em Python puro (stdlib), rodados com `python -I`.

| Agente | Pergunta que responde | Script | Saída |
|---|---|---|---|
| `qualidade-lider` | Posso confiar nos números agora? | — | `relatorios/<data>-resumo.md` (semáforo) |
| `qualidade-drift` | A estrutura da planilha mudou? | `scripts/drift.py` | `relatorios/<data>-drift.md`, `snapshots/` |
| `qualidade-perfilador` | O conteúdo está íntegro? | `scripts/perfil.py` | `relatorios/<data>-perfil.md` |
| `qualidade-regras` | As regras de negócio passam nos testes? | `regras/test_regras.py` | `regras/regras.md`, `relatorios/<data>-regras.md` |
| `qualidade-reconciliador` | O BI bate com a planilha? | `scripts/reconcilia.py` | `relatorios/<data>-reconciliacao.md`, `referencia-validacao.md` |

## Fluxo

`drift → perfilador → regras → reconciliador → resumo (líder)`. Rode quando: a planilha for nova/alterada, antes de Atualizar e de publicar, e ao fechar o gate de QA.

## Primeiros passos

0. **Antes de auditar, classifique as colunas:** o bloco `colunas` do `config.json` guarda `critica | normal | ignorar | a classificar` por coluna (com `motivo`). Colunas "a classificar" são perguntadas ao usuário primeiro; `critica` sobe a gravidade dos achados, `ignorar` os torna só informativos. Os relatórios listam o que ainda falta classificar.
1. Edite `config.json` (abas, colunas obrigatórias — **a mesma lista da trava `ColunasObrigatorias` do modelo** —, chave, colunas de data, flag de exclusão, vínculos pai/filho, janela de atenção). Apague `"_exemplo": true`.
2. `python -I qualidade/scripts/xlsx_lite.py dados-locais/planilha.xlsx` — confira abas e cabeçalhos.
3. `python -I qualidade/scripts/drift.py dados-locais/planilha.xlsx` — grava o primeiro snapshot.
4. `python -I qualidade/scripts/perfil.py dados-locais/planilha.xlsx`.
5. `python -I qualidade/regras/test_regras.py` — suíte de regras (acrescente as do seu domínio).
6. `python -I qualidade/scripts/reconcilia.py dados-locais/planilha.xlsx --data AAAA-MM-DD` — preencha a coluna BI com o que o Desktop mostra.
7. Peça ao `qualidade-lider` o resumo (semáforo) e registre o bloco vigente em `referencia-validacao.md` (com a aprovação do usuário).

## Estrutura

```
qualidade/
  config.json           abas, colunas, chave, datas, flag, vínculos, limites (exemplo — troque)
  referencia-validacao.md   números esperados por data (vigente = mais recente)
  scripts/              xlsx_lite.py, nucleo.py, drift.py, perfil.py, reconcilia.py
  regras/               regras.md (catálogo R01…), test_regras.py
  snapshots/            estrutura das fontes por data   (fora do Git: tem chaves reais)
  relatorios/           um arquivo por agente e data    (fora do Git: tem dados reais)
```

## Regras

1. Reporta, não corrige: a correção é do usuário (planilha) ou do `especialista-dados` (modelo).
2. Os números do BI vêm do usuário; o squad calcula o lado da planilha.
3. Dados reais ficam só nesta pasta local; nada daqui vai para portfólio ou Git sem revisão.
4. Acionar: *"use o qualidade-lider para rodar a rodada de hoje"*.
