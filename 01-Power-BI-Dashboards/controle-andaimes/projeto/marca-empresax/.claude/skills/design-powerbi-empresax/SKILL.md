---
name: design-powerbi-empresax
description: Como aplicar as recomendações de design no Power BI deste projeto (Central de Balanças EMPRESAX) — tokens do design system, tema JSON, visuais Deneb (Vega/Vega-Lite) e o fluxo spec → gerar_pagina.py. Usar quando uma recomendação de design precisar virar mudança concreta no relatório, numa spec em deneb/ ou no tema.
---

# Design no Power BI — Central de Balanças EMPRESAX

## 1. Fontes da verdade

| O quê | Onde |
|---|---|
| Identidade visual, tokens de cor, tipografia | `templates/design-system-empresax.md` |
| Tema do Power BI | `templates/central-balancas-empresax-theme.json` |
| Visuais da página `Visão Operacional` | specs em `deneb/*.json` (fonte da verdade) |
| Geração da página | `python -I deneb/gerar_pagina.py`, **com o Power BI Desktop fechado** — regrava a página inteira |
| Gate de design | `checklists/report-design-checklist.md`; QA em `checklists/qa-checklist.md` |
| Regras do framework | `00-constitution.md` (Artigo I: pergunta antes do visual; Artigo VIII: sem invenção) |

Edição feita no editor do Deneb dentro do Desktop precisa ser copiada de volta para a spec, senão o gerador sobrescreve.

## 2. Tokens (resumo — conferir no design system)

- `brand-primary` `#0057A5`: marca, títulos, séries neutras, selecionado.
- Status (semântica, **não** cor de marca): vencida `#D84A52` · esta semana `#8A5A00` · até 30 dias `#C2820F` · em dia `#239874` · sem data `#7D8D99`.
- Texto de status (selos): `#B83740` · `#8A5A00` · `#17694F` · `#56697A`.
- Agenda: balanças `#0057A5`, pesos `#9A7CC9`.
- Superfícies: página `#F3F7F9`, cartão `#FFFFFF`, bloco "período → agenda e lista" `#E6EFF8`; texto `#163247`, secundário `#566978`, borda `#E3EBF0`.
- O segmentador de período filtra só agenda e lista (`visualInteractions` NoFilter para cartões e árvore em `gerar_pagina.py`).
- Fonte: Helvetica (oficial) → **Arial** no Power BI/web. Caixa alta só em rótulos curtos.
- Escala: **14 px** metadados (mínimo; 10,5 pt nativo), **16 px** conteúdo principal (12 pt), **20 px** títulos, **40 px** números de destaque. Página 1600 × 900 com margem de 24 px (constantes em `gerar_pagina.py`).
- Status sempre com **texto ou ícone** além da cor.

Antes de propor cor nova, medir com `.claude/skills/design-auditoria/scripts/paleta.py` (contraste com o fundo e ΔE nas simulações de daltonismo).

## 3. Padrões Vega-Lite/Vega para as recomendações

| Recomendação | Como fazer na spec |
|---|---|
| Tirar grade e borda do gráfico (dados-tinta) | `"config": {"view": {"stroke": null}, "axis": {"grid": false, "domain": false, "ticks": false}}` |
| Rótulo direto em vez de eixo | camada `"mark": "text"` com `dx`/`dy`; então `"axis": null` no canal |
| Destacar só a exceção | `"color": {"condition": {"test": "datum['Dias até a Calibração'] < 0", "value": "#D84A52"}, "value": "#7D8D99"}` |
| Linha de meta/referência | camada `"mark": {"type": "rule", "strokeDash": [4, 3]}` com `datum` fixo + rótulo `text` na ponta |
| Barra começando em zero | padrão do Vega-Lite (`scale.zero: true`); não sobrescrever em `bar` |
| Faixa ajustada em linha | `"scale": {"zero": false}` ou `"domain": [75, 100]` — escrever a faixa no título/eixo |
| Lacuna em série temporal | eixo `temporal`/`ordinal` com todos os meses (`impute` ou dado nulo); não filtrar o mês fora |
| Status redundante | `"mark": "point"` com `shape` por situação, ou ícone/texto ao lado da cor |
| Detalhe sob demanda | `"tooltip"` com campos formatados; tirar da tela o que foi para a dica |
| Formato pt-BR | `"format"` com d3-format; Deneb usa a localidade do Power BI. Conferir separadores no Desktop |
| Clicável parecer clicável | `"cursor": "pointer"` no mark + estado selecionado visível (opacidade dos não selecionados) |

Filtro cruzado no Deneb: seguir as notas técnicas do `CLAUDE.md` (`pbiCrossFilterApply` com `datum.X`, `{limit: 2500}`, `selectionMode = 'advanced'`).

## 4. Validação

- Renderizar a spec com dados das planilhas locais usando `vl-convert` (Python) antes de entregar; olhar o PNG gerado.
- Conferir no Desktop: tamanho real, tema, interação, desempenho.
- Registrar mudanças de decisão visual no `CLAUDE.md` (tabela de etapas/observações) quando o usuário aprovar.

## 5. Limites

- Não criar medida/KPI novo sem confirmação (Artigo VIII). Se a melhoria de design pedir dado novo (ex.: meta, ano anterior), propor como pergunta.
- Não mudar o tema global sem avisar: afeta todas as páginas.
- Marca EMPRESAX: não recolorir, recortar ou recompor (ver design system Marca).
