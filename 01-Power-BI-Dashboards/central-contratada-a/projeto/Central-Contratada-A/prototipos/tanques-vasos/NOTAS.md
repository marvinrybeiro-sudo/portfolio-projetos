# Protótipo — Tanques e Vasos (v1, 29/11/2026)

Abrir `index.html`. Dados: `../_comum/dados.js` (ver `../_comum/gera_dados.py`). Prova Vega dos termos: `python -I prototipos/tanques-vasos/vega_termos.py` (vl-convert, offline). Estado: **aguardando aprovação**.

## Perguntas que a página responde (brief + áudio 05:15–06:05)
Serviços do fechamento; custo previsto × real × adicional por serviço; atraso no término; impacto em horas Contratada-A × EmpresaX; por quê (justificativas); saldo das 2 OCs.

## Variações (bloco de justificativas)
- **A — Barras de termos (recomendada):** posição/comprimento, comparável; clique destaca os serviços que citam.
- **B — Nuvem de palavras:** pedida no áudio; lê por tamanho (área), palavra longa parece maior, grafias diferentes separam ("cúpula"/"cupula"). `wordcloud` existe no Vega, mas **não é testável no vl-convert** (sem canvas): só no Desktop.

## Regras usadas (conferir no modelo)
- Adicional por serviço = MAX(0, real − previsto). Líquido = real − previsto.
- Variação em dias = término realizado − término previsto (início previsto não existe na carga inicial). > 0 = atraso (A4).
- Termos: tira rótulos da carga inicial, minúsculas, ≥ 4 letras, sem palavras vazias (inclui "atraso(s)/antecipação", "contratada-a", "empresax"); conta **serviços que citam**. Top 10 do Vega = Python (10/10).

## Cortado por redundância
Coluna Área (segmentador + dica), custos previsto/real em número (barra + dica), datas (dica), justificativa por extenso (dica + termos), total real × previsto no gráfico mensal (cartão), termos "atraso(s)/antecipação".

## Perguntas
1. Termos A ou B? 2. Adicional = soma dos excessos (R$ 1,52 Mi no ano) ou líquido (R$ 1,30 Mi)? 3. Saldos TV-MON/TV-FER repetidos aqui ficam? 4. Variação por término ok? 5. PAS reservado. 6. Tirar "contratada-a"/"empresax" dos termos? 7. Termos seguem o fechamento ou acumulado do ano (recomendado; no mês há poucos textos)?

## A provar no spike (etapa 4)
Filtro cruzado a partir de um termo (expressão sobre o texto: `indexof(lower(datum.Justificativa), _{termo}_) >= 0`); rolagem vertical por roda; eixo de fechamentos que ignora o segmentador (pedido ao especialista-dados).

## Conferência (gera_dados.py)
Ano: 42 serviços · previsto R$ 5.204.517,15 · real R$ 6.505.678,23 · líquido R$ 1.301.161,08 · adicional R$ 1.516.363,22 · 28 com atraso · Contratada-A −727,8 h · EmpresaX +2.426,8 h. 2026-09: 10 serviços, adicional R$ 375.104, 9 com atraso. 2026-10: 3 serviços, adicional 0, 2 com atraso (maior +11,5 d, Z37-RE-011 ao 015).
