---
name: deneb-vega-powerbi
description: Visuais Deneb (Vega/Vega-Lite) dentro do Power BI — spec JSON como fonte da verdade, campos e dataset, filtro cruzado avançado (pbiCrossFilterApply, datum.X, limit 2500), destaque __selected__, tooltips, animação de entrada com timer, limites conhecidos (view recriada a cada filtro, sem navegação), teste local com vl-convert e fluxo construtor → gerador → validador. Usar ao criar, alterar ou depurar uma spec Deneb.
---

# Deneb no Power BI

## 1. Fluxo
1. Protótipo HTML aprovado (skill `prototipo-html-pbi`).
2. Spec em `deneb/<visual>.json` — **a fonte da verdade**. Se for gerada por código, `deneb/construir_<pagina>.py` grava o JSON.
3. `python -I deneb/gerar_pagina.py` (Desktop **fechado**) grava `visual.json` com a spec, campos e propriedades.
4. `python -I deneb/validar_pbir.py` → 0 erros.
5. Edição feita no editor do Deneb dentro do Desktop **volta para a spec**, senão o gerador sobrescreve.

## 2. Dados
- O dataset chega como `dataset` (Vega: `{"name": "dataset"}`); os nomes das colunas são os **nomes de exibição** dos campos (renomeie no gerador para nomes sem espaço: `Proxima`, `Situacao`).
- Liste os campos de cada visual na `description` da spec (contrato de dados).
- Limite de linhas: o Deneb busca até 11 mil (configurável); para listas longas agregue no DAX.
- Medidas constantes multiplicam linhas → guardá-las (skill `dax-padroes` 4).

## 3. Filtro cruzado (Deneb 2.x, conferido no código-fonte)
```json
"vega": { "enableSelection": true, "selectionMode": "advanced" }
```
No evento: `pbiCrossFilterApply(event, "datum.Area == _{Area}_", {"limit": 2500})`. A expressão é **filtro Vega sobre o dataset** (`datum.X`, não `@X`); `_{campo}_` é trocado pelo valor clicado. Limite padrão 50 pontos — use `{limit: 2500}` (máximo). `pbiCrossFilterClear()` para limpar; Ctrl/Shift = múltipla.

## 4. Estado selecionado
O Deneb pode **recriar a view a cada filtro** (sinais internos zeram). Destaque por `datum.__selected__ == 'on'` (preenchido no modo avançado), com sinal interno só como reserva. Segundo clique no mesmo item limpa.

## 5. O que o Deneb não faz bem
- **Navegar entre páginas**: use botões nativos transparentes por cima (z maior), com a mesma geometria (sinais da spec gerados pelo gerador).
- **Navegador de período** dentro do Deneb: o clique na tabela desfaz — use segmentador nativo.
- Animação: timer `t` (`init: now()`, 40 ms) roda, mas repete a cada filtro cruzado. Sinal `duracaoEntrada` (0 = estado final) para desligar sem reescrever. Loop contínuo (25 q/s) só onde é a mensagem (home).

## 6. Estilo
- Tokens do design system nos dados `estilo` ou em `config` (fonte, cores, raios); nada de cor solta.
- Texto mínimo 14 px; contraste ≥ 4,5:1 para texto, ≥ 3:1 para marcas; azul reservado para seleção.
- Tooltip: `"tooltip": {"signal": "{'Ativo': datum.Tag, 'Próxima': timeFormat(datum.Proxima, '%d/%m/%Y')}"}`; `enableTooltips: true`.
- Datas e números em pt-BR: `formatLocale`/`timeFormatLocale` em `config` ou formatar no DAX como texto.
- Texto alternativo no `visual.json` (`altText`), único na página.

## 7. Teste sem o Desktop
`vl-convert` (Python, roda offline): `vl_convert.vega_to_png(spec_com_dados_inline)` — troque `dataset` por valores de exemplo das planilhas locais, fixe `t0/t` para testar quadros da animação e confira o estado final.

## 8. Desempenho (ver agente `performance-deneb`)
Menos marcas e transforms; agregue no DAX; evite `lookup` grandes; uma spec com 4 cartões é mais barata que 4 visuais.
