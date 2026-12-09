---
name: design-powerbi
description: Como aplicar as recomendações de design no Power BI deste projeto — tokens do design system, tema JSON, visuais Deneb (Vega/Vega-Lite) e o fluxo spec → gerador de páginas. Usar quando uma recomendação de design precisar virar mudança concreta no relatório, numa spec em deneb/ ou no tema.
---

# Design no Power BI — Dashboard Consumo Pintura

## 1. Fontes da verdade

| O quê | Onde |
|---|---|
| Identidade visual, tokens de cor, tipografia | `templates/design-system.md` |
| Tema do Power BI | `templates/tema-powerbi.json` (se o projeto tiver) |
| Visuais Deneb | specs em `deneb/*.json` (**fonte da verdade**) |
| Geração das páginas | `python -I deneb/gerar_pagina.py`, **com o Power BI Desktop fechado** — regrava as páginas inteiras |
| Gate de design | `checklists/report-design-checklist.md`; QA em `checklists/qa-checklist.md` |
| Regras do framework | `00-constitution.md` (Artigo I: pergunta antes do visual; Artigo VIII: sem invenção) |

Edição feita no editor do Deneb dentro do Desktop precisa ser copiada de volta para a spec, senão o gerador sobrescreve.

## 2. Tokens

Os tokens (cores de marca, status, superfícies, texto, fonte, escala de texto) ficam em `templates/design-system.md`. **Antes de propor cor nova, medir** com `.claude/skills/design-auditoria/scripts/paleta.py` (contraste com o fundo e ΔE nas simulações de daltonismo). Status sempre com **texto ou ícone** além da cor. Cores de status são semântica de dados, não cor de marca.

## 3. Padrões Vega-Lite/Vega para as recomendações

| Recomendação | Como fazer na spec |
|---|---|
| Tirar grade e borda do gráfico (dados-tinta) | `"config": {"view": {"stroke": null}, "axis": {"grid": false, "domain": false, "ticks": false}}` |
| Rótulo direto em vez de eixo | camada `"mark": "text"` com `dx`/`dy`; então `"axis": null` no canal |
| Destacar só a exceção | `"color": {"condition": {"test": "datum['Dias'] < 0", "value": "<cor-alerta>"}, "value": "<cor-neutra>"}` |
| Linha de meta/referência | camada `"mark": {"type": "rule", "strokeDash": [4, 3]}` com `datum` fixo + rótulo `text` na ponta |
| Barra começando em zero | padrão do Vega-Lite (`scale.zero: true`); não sobrescrever em `bar` |
| Faixa ajustada em linha | `"scale": {"zero": false}` ou `"domain": [a, b]` — escrever a faixa no título/eixo |
| Lacuna em série temporal | eixo `temporal`/`ordinal` com todos os períodos (`impute` ou dado nulo); não filtrar o período fora |
| Status redundante | `"mark": "point"` com `shape` por situação, ou ícone/texto ao lado da cor |
| Detalhe sob demanda | `"tooltip"` com campos formatados; tirar da tela o que foi para a dica |
| Formato pt-BR | `"format"` com d3-format; Deneb usa a localidade do Power BI — conferir separadores no Desktop |
| Clicável parecer clicável | `"cursor": "pointer"` no mark + estado selecionado visível (opacidade dos não selecionados) |

**Filtro cruzado no Deneb:** `pbiCrossFilterApply(event, 'datum.Campo == _{Campo}_', {limit: 2500})` com `vega.selectionMode = 'advanced'` e `enableSelection = true`. A expressão é um filtro Vega sobre o dataset (`datum.X`, não `@X`). Detalhes em `metodologia/licoes-tecnicas.md`.

## 4. Validação

- Renderizar a spec com dados das planilhas locais usando `vl-convert` (Python) antes de entregar; olhar o PNG gerado.
- Conferir no Desktop: tamanho real, tema, interação, desempenho.
- Registrar mudanças de decisão visual em `decisoes/` (ADR) e na tabela de etapas do `CLAUDE.md` quando o usuário aprovar.

## 5. Limites

- Não criar medida/KPI novo sem confirmação (Artigo VIII). Se a melhoria de design pedir dado novo (meta, ano anterior), propor como pergunta.
- Não mudar o tema global sem avisar: afeta todas as páginas.
- Não recolorir, recortar ou recompor a marca (ver o design system).
