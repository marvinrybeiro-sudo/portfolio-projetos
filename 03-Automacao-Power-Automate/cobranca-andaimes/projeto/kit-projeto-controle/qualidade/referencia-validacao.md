# Referência de validação — {{NOME_PROJETO}}

> Números calculados **direto na planilha** (script em `qualidade/scripts/reconcilia.py` ou equivalente), por data de referência e por cópia local. O Power BI tem que bater com estas tabelas. **A vigente é a mais recente**; ao calcular uma nova, marque a anterior como "superada" (não apague). Quem aprova o bloco novo é o usuário.

## Referência vigente — {data} (cópia local de {dd/mm/aaaa hh:mm}, referência {data})

Regras replicadas: {flag de exclusão, regra de chave, janela de "atenção" em dias, definição de "esta semana", …}.

| Data de referência | Grupo | Total | Vencidas | Até N dias | Em dia | Sem data | Esta semana |
|---|---|---:|---:|---:|---:|---:|---:|
| {aaaa-mm-dd} | {ex.: ativos tipo A} | | | | | | |

Quebras por dimensão: {ex.: por diretoria/área}.

**Status da conferência no Desktop:** {pendente | OK em dd/mm | diverge: …}

## Histórico (superadas)

| Data | Motivo da superação |
|---|---|
