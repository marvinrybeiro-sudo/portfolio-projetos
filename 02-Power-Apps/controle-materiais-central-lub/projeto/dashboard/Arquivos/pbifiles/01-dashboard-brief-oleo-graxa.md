# Dashboard Brief — Retirada de Óleo e Graxa (Central de Lubrificação)

> Preenchido na Fase 1 (Discovery), em versão enxuta por se tratar de nova página em modelo já aprovado. Ver `agents/discovery-agent.md`.

## Pergunta(s) de Negócio

**Que decisão este dashboard apoia?**
Visão operacional e gerencial das retiradas de óleo e graxa na Central de Lubrificação: quanto está sendo consumido, onde (área/equipamento), e sinalização de equipamentos com consumo fora do padrão (possível vazamento/desperdício). Complementa a aba "Materiais" já existente, que trata contagem de itens de forma genérica.

## Público-Alvo

| Perfil | Quantidade | Nível de detalhe necessário |
|---|---|---|
| Gestão/executivo | não informado | executivo — visão consolidada de volume e tendência |
| Operacional (supervisão de área/manutenção) | não informado | operacional — detalhe por área e equipamento |

## Cadência

- Frequência de consulta: mensal
- Frequência de atualização de dados necessária: diária

## KPIs Principais

| KPI | Definição oficial | Dono/validador da definição |
|---|---|---|
| Óleo Retirado (L) | Soma de quantidade retirada onde `dLubrificantes[Unidade] = "L"` | Marvin Teixeira |
| Graxa Retirada (kg) | Soma de quantidade retirada onde `dLubrificantes[Unidade] = "kg"` | Marvin Teixeira |
| Qtd. Retiradas | Contagem de registros válidos da retirada | Marvin Teixeira |
| Consumo por Área | Óleo/Graxa retirado agrupado por `dAreas` | Marvin Teixeira |
| Top Equipamento (TAG) por volume | Óleo/Graxa retirado agrupado pela TAG bruta do formulário | Marvin Teixeira |

> ✅ Definições validadas por Marvin Teixeira em 2026-07-22.

## Fontes de Dados

| Fonte | Tipo | Acesso confirmado? |
|---|---|---|
| Formulário Microsoft Forms — "Controle de Retirada de Óleo na Central de Lubrificação" (exportado como .xlsx) | Planilha / export de formulário | Sim — arquivo já recebido |

## Segmentação / Segurança (RLS)

Não identificada necessidade de RLS neste escopo (dado interno de uma única central, sem segregação por gestor/região). Assumido, não confirmado formalmente.

## Volume de Dados (estimado)

876 linhas brutas no export (jan–jul/2026); 818 linhas válidas após limpeza (93%). Ordem de grandeza: milhares, cabe com folga em Import.

## Restrições

- Prazo: não informado
- Licenciamento: assume-se o mesmo do relatório "Materiais" já existente
- Compliance/segurança: nenhum requisito específico levantado

---
**Status:** Aprovado
**Aprovado por:** Marvin Teixeira, 2026-07-22
