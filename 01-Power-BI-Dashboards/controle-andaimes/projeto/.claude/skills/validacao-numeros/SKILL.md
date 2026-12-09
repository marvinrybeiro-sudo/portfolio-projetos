---
name: validacao-numeros
description: Como provar que o relatório mostra os números certos — réplica das regras em Python sobre a cópia local da planilha, tabela de referência datada no CLAUDE.md, data de referência fixa para comparar, roteiro de conferência no Desktop, registro do resultado e regras de "não inventar". Usar ao fechar etapa, depois de Atualizar, antes de publicar ou quando "os números não batem".
---

# Validação de números

## 1. Princípio
O BI está certo quando bate com uma **conta independente** feita direto na fonte. A réplica é Python (`python -I`, sem pandas se não houver: `qualidade/scripts/xlsx_lite.py`), nunca o próprio DAX.

## 2. Réplica
1. Copiar a planilha para `dados-locais/` e anotar **data e hora da cópia**.
2. Script `qualidade/reconcilia.py` (ou `scratchpad/ref_<data>.py`) aplica as mesmas regras do modelo: filtros (ex.: Manutenível = 0 fora), chaves, situação do prazo, cadência, capacidade.
3. Saída: tabela por data de referência — total, por situação, por diretoria/área, horizontes da simulação.
4. Regras do modelo e da réplica vivem no mesmo lugar (`qualidade/regras/regras.md` + `test_regras.py`); regra mudou → os dois mudam.

## 3. Referência no CLAUDE.md
```
### Referência de DD/MM/AAAA (cópia local de HH:MM) — VIGENTE / SUPERADA em DD/MM
| Data de referência | | Total | Vencidas | Até 30 dias | Em dia |
```
- Marcar a anterior como **SUPERADA** (não apagar: explica diferenças).
- Explicar toda mudança entre referências ("3 balanças receberam calibração nova").

## 4. Conferência no Desktop (roteiro para o usuário)
1. Página Inicial › **Atualizar**.
2. Fixar o parâmetro de data na data da referência (`Param_Data_Referencia`).
3. Comparar cartão a cartão; numa tabela temporária, as contagens por grupo.
4. Divergência → listar as chaves que diferem (réplica gera a lista) antes de mexer em DAX.
5. Registrar em `checklists/qa-desktop-AAAA-MM-DD.md`: ok / divergente / não conferido.

## 5. Diagnóstico típico de divergência
| Sintoma | Causa comum |
|---|---|
| Diferença pequena e estável | Desktop com dados antigos (não atualizou) |
| Total certo, divisão por grupo errada | dimensão/mapeamento área→diretoria diferente no SharePoint |
| Segmentador não muda o total | `REMOVEFILTERS(Tabela)` removendo filtros de dimensão |
| Linha some | chave com espaço/NBSP/maiúscula |
| Soma inflada | medida constante sem guarda numa lista |

## 6. Não inventar
Nenhum KPI, meta ou número entra em visual, slide ou texto sem fonte no projeto. Faltou → pergunta ao usuário com uma recomendação. Estimativas são rotuladas ("último serviço **estimado**").
