---
name: qualidade-dados-fontes
description: Perfilamento e monitoramento das fontes (planilhas e exportações) — snapshot de abas, cabeçalhos, tipos e volumes; drift (coluna faltando/renomeada, aba nova, chave sumida); perfil de conteúdo (vazios, duplicatas de chave, órfãos, datas impossíveis, NBSP, atípicos); severidade e relatório datado. Usar antes de modelar, antes de atualizar quando "a planilha mudou" e antes de publicar.
---

# Qualidade das fontes

## 1. Ferramentas do kit
`qualidade/scripts/` (só Python padrão): `xlsx_lite.py` (lê .xlsx sem openpyxl), `drift.py`, `perfil.py`, `reconcilia.py`; `qualidade/config.json` diz arquivos, abas, chaves e colunas obrigatórias. Rodar sempre com `python -I` e arquivos em `dados-locais/`.

## 2. Snapshot e drift
Snapshot = `{aba: {colunas: [...], tipos: {...}, linhas: N, chaves: hash}}` em `qualidade/snapshots/AAAA-MM-DD.json`. Comparar com o último:
| Mudança | Severidade | Efeito |
|---|---|---|
| Coluna obrigatória sumiu/renomeada | **Bloqueia** | atualização para (`ColunasObrigatorias`) |
| Aba renomeada | **Bloqueia** | consulta não acha |
| Coluna nova | Info | avaliar se é regra nova |
| Volume ±20 % | Alerta | confirmar com o dono |
| Chaves novas/sumidas | Alerta | listar |

## 3. Perfil de conteúdo
Por coluna: % vazio, distintos, mín/máx, exemplos. Por regra:
- chave duplicada (TAG, Asset Number) — listar linhas;
- órfão (filho aponta para pai inexistente ou fora do escopo);
- data impossível (futuro distante, antes de 2000, última > próxima);
- texto com espaço/NBSP nas bordas, maiúsculas mistas em chave;
- números atípicos (HH 10× a mediana).

## 4. Relatório
`qualidade/relatorios/AAAA-MM-DD-<tipo>.md`: resumo (bloqueia / alerta / info), tabela de achados com linha da planilha, ação sugerida e dono. Achado intencional (ex.: pai = prédio por decisão) vai para uma lista de exceções conhecidas e não reaparece como erro.

## 5. Nunca
Corrigir a planilha oficial por conta própria; publicar relatório com dados reais fora do grupo.
