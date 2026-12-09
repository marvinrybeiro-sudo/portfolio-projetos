# Auditoria do BI atual e proposta da visão mensal — Custos com Andaime (Contratada-C do Brasil)

> Fase 1/4 · 03/12/2026 · material auditado: `discovery/referencias/bi-atual-2026-10-refinaria.png` (captura 1484 × 811 px, filtros DIRETORIA = REFINARIA, Ano/Mês = 2026 + outubro, demais "Todos").
> Contexto: `discovery/dashboard-brief.md` (rascunho) e `discovery/decisoes-colunas.md`. Público e decisão ainda **A CONFIRMAR**; suposição usada aqui: **gestor/fiscal do contrato, uso mensal no fechamento da medição, em monitor e em reunião (projetor)**.
> Todos os números abaixo saem do próprio print, com a conta mostrada. Nenhuma meta ou KPI novo foi inventado: o que depende de decisão do usuário está marcado **PERGUNTA**. Cores amostradas da captura são **aproximadas** (compressão e antisserrilhamento); contraste medido com `.claude/skills/design-auditoria/scripts/paleta.py`.

---

## 1. Veredito

O painel é limpo, cabe numa tela, usa uma cor só e ordena as barras — boa base. O problema central é que **ele mostra totais sem contexto e mistura coisas diferentes no mesmo número**: o "Total de ml" soma montagem nova com metros que já estavam montados e só foram recobrados (≈ 68 % dos ml de outubro, pela reconstrução da seção 3), o "Tipo" esconde AJUSTE e MONTAGEM dentro de "HORA NORMAL", e nenhum cartão diz se outubro foi bom ou ruim (sem mês anterior, média ou meta). O efeito no leitor: ele vê "R$ 126 mil, 31 mil ml, 560 andaimes" e **não percebe que metade do custo do mês (R$ 62,67 mil = 49,8 %) é permanência** — justamente a alavanca de redução de custo.

## 2. Inventário

| # | Visual | Pergunta que (tenta) responder | Medida / campo | Período | Referência | Tipo |
|---|---|---|---|---|---|---|
| V1 | Cartão Valor Total | Quanto custou o mês? | soma Valor | mês filtrado | nenhuma | cartão |
| V2 | Cartão Total de Andaimes | Quantos andaimes? | contagem (definição não visível) | mês | nenhuma | cartão |
| V3 | Cartão Total de ml | Quanto volume? | soma ml | mês | nenhuma | cartão |
| V4 | Total pago por Diretoria | Quanto por diretoria? | Valor × DIRETORIA | mês | nenhuma | barra horizontal (1 barra) |
| V5 | Histórico de custos | Como evolui? | Valor e ml × mês | jan–out/2026 (ignora o filtro de mês) | nenhuma | linha dupla |
| V6 | Custos por Área | Quem consome? | Valor × C.C | mês | nenhuma | barra horizontal, 15 itens + rolagem |
| V7 | Total pago por Tipo | Que tipo de cobrança? | Valor × "Tipo" (na prática, CLASSIFICAÇÃO) | mês | nenhuma | barra horizontal |
| V8 | Tabela | Conferir linhas | Data, Tipo, C.C, TAG, Descrição, Valor Total | mês | total | tabela com rolagem |
| F1–F5 | Segmentadores | DIRETORIA, Área, Ano/Mês, TAG, TIPO | — | — | — | listas suspensas |
| — | Data de atualização | Quando foi atualizado? | 06/11/2026 15:04:53 | — | — | texto |

## 3. Checagem dos dados (antes do design)

| # | Conferência | Conta | Resultado |
|---|---|---|---|
| C1 | Tipos somam o total? | 154,26 + 133,39 + 35,98 + 12,88 + 9,63 = **340,07 mil** vs 340,07 | OK (arredondamento) |
| C2 | Áreas somam o total? | 71,95 + 53,17 + 35,70 + 35,25 + 30,22 + 26,85 + 22,90 + 22,69 + 20,63 + 24,79 + 12,93 + 7,40 + 6,18 + 3,60 + 0,91 = **340,02 mil** vs 340,07 | **Faltam ≈ R$ 48**, acima do erro máximo de arredondamento (15 × 0,005 mil = R$ 28) → provável 16ª categoria (talvez "(Em branco)") escondida na rolagem. Conferir. |
| C3 | O que é "Total de ml"? | Reconstruindo ml = R$ ÷ preço do contrato: HORA NORMAL 154.260 ÷ 10,00 = 9.349 · RECOBRANÇA 133.392 ÷ 8,00 = 16.674 · FIXO 35.979 ÷ 4,60 = 4.765 · HORA EXTRA 12.876 ÷ 14,50 = 544 → **31.332 ml** (cartão: 31.332,01) | O cartão soma **todos** os ml cobrados. **Recobrança + fixo = 21.439 ml = 68,4 %**; montagem (normal + extra) ≈ 9.893 ml = 31,6 %. "Total de ml" **não** é produção do mês. (Reconstrução aproximada: os valores em R$ mil do print têm 2 casas; erro ≤ ±1 ml por tipo.) |
| C4 | O que é "Total de Andaimes = 560"? | 31.332 ÷ 560 = 151 ml por "andaime"; R$ 125.825 ÷ 560 = R$ 607 | Definição não aparece (linhas? TAGs distintas? andaimes distintos?). O brief registra 39 grupos/182 linhas idênticas no mesmo mês na Refinaria e a mesma TAG com vários andaimes → se for contagem de linhas ou de TAG, o número está errado em sentidos opostos. **PERGUNTA:** o que identifica um andaime (TAG + WO + DATA INÍCIO? Nº OS?). |
| C5 | Grandeza do mês bate com a fonte? | Print (DIRETORIA = REFINARIA): jan/26 = 319.607,94; meses entre 0,86 e 1,16 mi. Brief 6 (cache da tabela `Financeira_Refinaria`): meses entre ~1,0 e ~1,67 mi | **Diferença não explicada.** Candidatos: Porto excluído pelo filtro DIRETORIA, SPOT de R$ 65.849 em jan/26, linhas fora da "Base geral". Precisa ser reconciliado mês a mês antes de o novo modelo ser dado como certo (skill `validacao-numeros`). |
| C6 | "Tipo" é uma coisa só? | O visual V7 lista HORA NORMAL, RECOBRANÇA, FIXO, HORA EXTRA, HH (domínio de **CLASSIFICAÇÃO**); a tabela mostra "Tipo = RECOBRANÇA" | MONTAGEM e AJUSTE em hora normal ficam juntos em "HORA NORMAL". O brief cita um AJUSTE de R$ 39.572,79 em set/26 classificado como HORA NORMAL: se estiver na Refinaria, seria ~32 % de set (334.284,58) **invisível** como ajuste. |
| C7 | A "Data" da tabela é do mês filtrado? | Filtro out/2026, primeira linha "11/03/2025 · RECOBRANÇA" | Não é erro: é a **data de início** de um andaime recobrado há ~19 meses. Mas a coluna se chama só "Data" e não há FECHAMENTO na tabela. |
| C8 | Unidade e formato coerentes? | Cartão "31.332,01"; rótulos da linha "84006,72" | Rótulos de ml sem separador de milhar e sem unidade; cartão com. |
| C9 | Período | Histórico jan–out/2026 completo (10 meses, sem lacuna); atualizado 06/11/2026 | OK. Falta dizer o ciclo de medição (out/2026 = 21/09 a 20/10). |

**Série do histórico (do print):**

| Mês | R$ | Δ R$ M-1 | ml | Δ ml M-1 | R$/ml |
|---|---|---|---|---|---|
| jan | 319.607,94 | — | 31.082,49 | — | 10,28 |
| fev | 368.553,31 | +15,3 % | 34.322,47 | +10,4 % | 10,74 |
| mar | 369.408,37 | +0,2 % | 36.076,20 | +5,1 % | 10,24 |
| abr | 334.666,78 | −9,4 % | 31.113,37 | −13,8 % | 10,76 |
| mai | 342.414,98 | +2,3 % | 30.515,92 | −1,9 % | 11,22 |
| jun | 365.892,11 | +6,9 % | 31.646,04 | +3,7 % | 11,56 |
| jul | 369.507,31 | +1,0 % | 34.249,79 | +8,2 % | 10,79 |
| ago | 428.191,86 | +15,9 % | 36.998,72 | +8,0 % | 11,57 |
| set | 334.284,58 | −21,9 % | 30.146,34 | −18,5 % | 11,09 |
| out | 340.068,10 | +1,7 % | 31.332,01 | +3,9 % | 10,85 |
| **jan–out** | **3.572.595,34** (média 357.259,53) | | **327.483,35** (média 32.748,33) | | 10,91 |

Outubro: +1,7 % sobre setembro e **−4,8 %** sobre a média jan–out. Nada disso aparece no painel.

## 4. O que funciona (manter)

| Princípio | Onde aparece |
|---|---|
| Uma tela, sem rolagem da página (Few, erro 1) | Página inteira cabe em 1 tela |
| Barras ordenadas por valor (ranking) | V6 Custos por Área, V7 Tipo |
| Cor única e neutra para séries; nada de arco-íris | Todas as barras e a linha de R$ no mesmo azul (#165788 aprox.) |
| Histórico não obedece ao filtro de mês (contexto temporal) | V5 mostra jan–out com o filtro em outubro |
| Visibilidade do estado (Nielsen 1) | Data de atualização e "2026 (Ano) + outubro (Mês)" visíveis |
| Formato pt-BR e moeda nos cartões | V1–V3 |
| Linha de total na tabela | V8 |
| Quantidade de visuais (7) dentro da faixa 4–8 do checklist | Página |

## 5. Problemas por princípio

Severidade: **4** crítico (dado errado/decisão errada) · **3** grave (mensagem principal não aparece) · **2** moderado · **1** cosmético.

| # | Sev. | Onde | Fato (evidência) | Por que importa | Correção |
|---|---|---|---|---|---|
| 1 | **4** (a confirmar) | Todos os cartões e gráficos | Totais do print não reconciliam com o cache da tabela da Refinaria (C5); áreas não fecham o total (C2) | Se o número não bate com a medição, o painel perde a credibilidade e pode aprovar/contestar errado (Cairo: primeiro, verdadeiro) | Reconciliar mês a mês (Base geral × tabelas) antes do protótipo; mostrar "(Em branco)" como categoria explícita |
| 2 | **3** | V3 Total de ml e linha de ml do V5 | 68 % dos 31.332 ml de outubro são recobrança/fixo (C3); SPOT e HH têm ml fictício (brief H6) | O leitor lê "metros produzidos". Medida ruim (Few, erro 4): mistura estoque cobrado com produção | Separar **ml montados no mês** (montagem, sem SPOT/HH) de **ml em permanência** (recobrança + fixo) |
| 3 | **3** | V1–V3 | Cartões só com o valor: sem M-1, sem média, sem meta, sem Δ, sem status | Few, erro 2 (contexto insuficiente): ninguém sabe se R$ 126 mil é alto. O dado está na tela (V5) mas exige comparar de cabeça 10 rótulos (memória de trabalho ~4 blocos, Cowan 2001) | KPI completo: valor + período + Δ M-1 + Δ vs média do ano + sparkline; meta só se o usuário informar (**PERGUNTA**) |
| 4 | **3** | V7 Tipo | Agrupa por CLASSIFICAÇÃO (preço), não por natureza (C6) | AJUSTE e MONTAGEM somem em "HORA NORMAL"; a pergunta "quanto é permanência?" exige somar 2 barras de cabeça (RECOBRANÇA + FIXO = 49,8 %) | Agrupar por **grupo de cobrança** (Montagem · Recobrança · Fixo · HH/Emergência · Ajuste · SPOT) com % do total; classificação de preço vai para a dica/detalhe |
| 5 | **3** | V5 Histórico | Duas medidas de unidades diferentes (R$ ~333 mil e ml ~31 mil) num gráfico; a linha de ml aparece **reta**, mas varia 22,7 % (30.146 → 36.999); o pico de ago (+15,9 % R$) aparece como degrau pequeno | *Lie factor* < 1: a variação real some; escalas arbitrárias sugerem relação que não foi medida (eixo duplo, design-percepcao 4) | Um gráfico por medida, alinhados no mesmo eixo X (pequenos múltiplos), ou só R$ com composição empilhada; ml no seu próprio painel |
| 6 | **2** | V5 | 20 rótulos com 2 casas decimais (R$ 158.430,99) em pílulas cinza, mais eixo | Few, erro 3 (precisão em excesso) e dados-tinta: os rótulos viram a imagem. Mês selecionado (out) não é destacado | Rótulo só no mês selecionado e no máximo/mínimo; valores em "R$ mil"; mês selecionado em azul, demais em cinza; linha de média tracejada |
| 7 | **3** | V4 Diretoria e ausência da Redução | Uma barra só (REFINARIA, R$ 125,83 Mil) que repete o segmentador DIRETORIA e o cartão V1; ocupa ~14 % da área útil. A Redução não aparece: a decisão do usuário diz que **as duas plantas se somam** | Redundância (o mesmo número 3 vezes: V1, V4, total da tabela) e falta a visão do contrato inteiro | Trocar por "Planta no mês" (Refinaria · Porto? · Redução) com Δ M-1, ou retirar quando houver filtro de planta |
| 8 | **2** | V6 Custos por Área | 15 categorias + rolagem; rótulos cortados ("PRECIPITAÇÃO MANUTENÇÃO PR…", "…TR…"); caixa alta; pílulas de rótulo cinza #C0C4C7 com texto #605E5C = **3,68:1** (< 4,5:1) | Rolagem esconde a cauda (e os R$ 48 de C2); caixa alta lê mais devagar; concentração (2 C.C = 36,8 %, 5 = 66,5 %, 9 = 93,9 %) não aparece | Pareto: top 8 + "Outros (n)", % acumulado como rótulo, nome completo na dica, rótulo sem pílula |
| 9 | **2** | Nomes | O mesmo conceito tem 3 nomes: segmentador "Área", título "Custos por Área", coluna "C.C"; "Tipo" é ora classificação, ora tipo de serviço | Nielsen 4 (consistência) e 2 (termos do usuário) | Um nome por conceito, definido na página "Sobre os dados" |
| 10 | **2** | V8 Tabela | Coluna mais importante (Valor Total) **cortada** pela rolagem horizontal ("R$ 2.655,"); ordenada por C.C; Descrição quebra em até 4 linhas → só 5 linhas visíveis; sem FECHAMENTO, ml, preço, WO | Tabela de conferência que não permite conferir (ml × preço = valor) | Mover para página de detalhe (drill-through) com colunas de conferência, valor sempre visível à direita, ordenação por valor, descrição em 1 linha + dica |
| 11 | **2** | Segmentadores F1–F5 | 5 listas suspensas ocupam a faixa superior; TAG tem ~603 valores (brief) sem busca evidente; sem "Limpar filtros"; mês em lista suspensa | Hick-Hyman (muitas opções), Nielsen 3 (controle) e 7 (eficiência) | Na visão geral só **Mês** e **Planta** (botões/lista curta) + "Limpar"; TAG, C.C e Tipo na página de detalhe, com busca |
| 12 | **2** | Cabeçalho | "Contratada: Contratada-C do Brasil" em #B3B3B3 sobre branco = **2,10:1**; título em #808080 = 3,95:1 (passa só como texto grande); falta o ciclo de medição | WCAG 1.4.3; o leitor não sabe que "outubro" = 21/09–20/10 | Texto em `--cor-dashboard-texto` #163247 / secundário #566978 (5,69:1); linha "Medição 21/09–20/10/2026 · atualizado em …" |
| 13 | **2** | Destaque | Tudo no mesmo azul e peso; nenhuma exceção salta (pico de ago, queda de set, andaime recobrado desde 03/2025) | Few, erro 10 (destaque ausente) | Cinza para contexto, azul para o mês selecionado, uma cor só para a alavanca (permanência) |
| 14 | **1** | Texto | "Historico" sem acento; "Total de ml (Metro Linear)" com maiúsculas soltas; "R$ 125,83 Mil" × "R$ 125.825,20" (dois formatos do mesmo número) | Acabamento reduz confiança (Few, erro 13) | Revisão ortográfica; um formato por nível (cartão: R$ 125,8 mil; detalhe: centavos) |
| 15 | **1** | Cor | Azul amostrado #165788 (aprox.) ≠ azul EMPRESAX #0057A5; fundo #F2F2F2 ≠ `--cor-dashboard-pagina` #F3F7F9 | Consistência com o design system | Aplicar o tema `marca-empresax/design-system-empresax/kit/EMPRESAX-powerbi-tema.json` |
| 16 | **1** | V1 | Borda preta e ícones de filtro/"…" no cartão Valor Total | Provável artefato da captura (visual selecionado no Desktop) | Nenhuma, se for só a captura |

**Nota de evidência:** eixo da linha sem zero é escolha de propósito (Correll, Bertini & Franconeri, CHI 2020). Para R$ por mês, a variação é a notícia (0,86–1,16 mi), mas como a proposta usa **barras empilhadas** para o R$ mensal, o zero é obrigatório ali; uma eventual linha de R$/ml pode ter faixa ajustada, escrita no eixo.

## 6. Histórias escondidas (ligações entre cartões)

| # | História | Evidência no print | Como mostrar |
|---|---|---|---|
| H1 | **Metade do custo de outubro é permanência** | RECOBRANÇA 133,39 + FIXO 35,98 = 169,37 mil = **49,8 %** de 340,07 mil; em ml, 68,4 % | KPI "Custo de permanência" (R$ e % do mês) e a camada de permanência destacada na barra mensal |
| H2 | **Há andaimes recobrados há mais de um ano** | 1ª linha da tabela: início 11/03/2025, recobrança em out/2026 (~19 meses) | Página de permanência: faixas de idade e lista dos mais antigos com R$ acumulado |
| H3 | **R$/ml varia com o mix, não com o volume** | R$/ml de 10,24 (mar) a 11,57 (ago); ago +15,9 % em R$ com +8,0 % em ml | Composição mensal por grupo de cobrança: mostra se o pico veio de montagem (10,00/14,50) ou de recobrança (8,00) — hipótese a verificar |
| H4 | **Custo concentrado em poucos C.C** | 2 C.C = 36,8 %; 5 = 66,5 %; 9 = 93,9 % | Pareto com % acumulado; quem deve liberar desmontagens primeiro |
| H5 | **Set caiu 21,9 % depois do pico de ago** | 428.191,86 → 334.284,58 | Barra mensal com média tracejada; título dinâmico; detalhe por grupo (era AJUSTE? C6) |

## 7. Proposta — páginas para a visão mensal

### 7.1 Princípios comuns

- Página 1600 × 900, margem 24 px, espaço 12 px, tema EMPRESAX (fundo #F3F7F9, cartões brancos com borda #E3EBF0, raio 6, texto #163247/#566978, Arial, mínimo 14 px).
- **Mês de fechamento** é o filtro principal (seleção única, padrão = último mês fechado); a linha do cabeçalho mostra o ciclo ("out/2026 · medição 21/09–20/10/2026").
- **Planta**: Todas · Refinaria · Redução (e Porto, se o usuário confirmar que é uma divisão — **PERGUNTA**). Padrão "Todas", porque as plantas se somam.
- Gráficos de tempo mostram o ano inteiro (não obedecem ao filtro de mês) e **destacam** o mês selecionado.
- Navegação: Visão geral → filtro/clique → detalhe (Shneiderman). Visuais nativos primeiro; Deneb só onde indicado.
- **Média de 12 meses:** com o histórico limitado a 2026 (brief 9), de jan a nov não existem 12 meses. Proposta: "média dos meses fechados do ano até o mês" agora; trocar para média móvel de 12 meses quando houver histórico — **PERGUNTA**.
- **Meta:** não existe nas tabelas (brief H10). Nenhum visual abaixo depende de meta; se o usuário informar, entra como marcador nos KPIs e linha na barra mensal — **PERGUNTA**.

**Paleta dos grupos de cobrança** (medida com `paleta.py` sobre branco #FFFFFF):

| Grupo | Cor (token) | Contraste com o fundo | Observação |
|---|---|---|---|
| Montagem (hora normal, extra, noturno) | #0057A5 azul EMPRESAX (`chart-1`) | 7,22:1 | |
| Recobrança | #A98C70 areia (`chart-3`) | 3,15:1 | cor quente = alavanca; ΔE ≥ 42 contra o azul em todas as simulações |
| Fixo | #3795BE céu (`chart-2`) | 3,38:1 | ΔE ≥ 20 contra o azul nas 3 simulações |
| HH / SPOT / Ajuste / outros | #808284 cinza k60 | 3,86:1 | ΔE 14,9–19,9 contra areia e 16,5–22,0 contra céu ("atenção") → usar **rótulo direto** e ordem fixa das camadas |

Fundo dos gráficos sempre branco (a areia cai para 2,92:1 sobre #F3F7F9). Cores de status (#D84A52, #C2820F, #239874) ficam reservadas para status, não para séries.

### 7.2 Lista de páginas

| # | Página | Pergunta principal (brief) | Visuais |
|---|---|---|---|
| 1 | **Visão Mensal** | P1, P2, P3: quanto custou o mês, comparado com o quê, de onde veio | 4 KPIs + composição mensal + plantas + top C.C + resumo |
| 2 | **Permanência (recobrança e fixo)** | P6: quantos andaimes seguem cobrando, há quanto tempo, quais custam mais | 4 KPIs + idade + evolução + lista + C.C |
| 3 | **Áreas e C.C** | P4: quem consome e quem puxou a variação | Pareto + mapa C.C × mês + Δ por C.C |
| 4 | **Detalhe para conferência** (drill-through) | Conferir a medição linha a linha | tabela + filtros de busca |
| 5 | **Sobre os dados** | Definições, regras, ciclo, fonte | texto |

Fora desta proposta (o brief diz que a fonte não permite): produtividade por encarregado (P8), andaimes "prestes a vencer" 30 dias (P9), meta (P7) até o usuário informar. P5 (ml montados) e P10 (tipo de andaime) entram como KPI e dica, não como página.

### 7.3 Página 1 — Visão Mensal

```
0    160   320   480   640   800   960   1120  1280  1440  1600 px
┌───────────────────────────────────────────────────────────────────────────────────────────┐ 0
│ [EMPRESAX] Custos com andaime · Contratada-C do Brasil      Mês [out/2026 ▾]  Planta [Todas|Ref.|Red.] [Limpar]│
│ Medição 21/09–20/10/2026 · fonte: planilhas financeiras Refinaria e Redução · atualizado 06/11 │ 72
├───────────────────────────────────────────────────────────────────────────────────────────┤
│ RESUMO (texto dinâmico): "Out/26: R$ 126 mil (+1,7 % vs set; −4,8 % vs média do ano).       │ 84
│  Permanência = 50 % do mês. Maior C.C: Precipitação Manut. Pr… (21 %)."                      │ 124
├──────────────────────┬──────────────────────┬──────────────────────┬──────────────────────┤ 136
│ K1 Valor do mês      │ K2 Custo permanência │ K3 ml montados       │ K4 Andaimes em       │
│ R$ 125,8 mil         │ R$ 62,7 mil · 49,8 %│ (produção, sem       │    permanência       │
│ ▲ +1,7 % vs set      │ Δ p.p. vs set        │  SPOT/HH)            │ nº · Δ vs set        │
│ ▼ −4,8 % vs média ano│ ▁▂▃▅▃▂ sparkline     │ Δ vs set · sparkline │ sparkline            │
├──────────────────────┴──────────────────────┴──────────────┬───────┴──────────────────────┤ 256
│ G1 Composição mensal do custo (R$ mil) — jan a dez         │ G2 Plantas no mês            │ 268
│                                                            │ Refinaria ███████████ R$… Δ  │
│  ▇   ▇   ▇   ▇   ▇   ▇   ▇  ▇▇   ▇   ██   ·   ·            │ Redução   █ R$… Δ            │
│  ▆   ▆   ▆   ▆   ▆   ▆   ▆  ▆▆   ▆   ██                    │ (Porto?)                     │
│  ▅   ▅   ▅   ▅   ▅   ▅   ▅  ▅▅   ▅   ██                    ├──────────────────────────────┤ 520
│ - - - - - - - - - - - - - - - média do ano - - - - - - -   │ G3 Top 5 C.C do mês           │ 532
│ jan fev mar abr mai jun jul ago set [out] nov dez          │ 1 ████████ 21,2 %  Δ vs set   │
│ Rótulos diretos à direita: Montagem · Recobrança · Fixo ·  │ 2 ██████   15,6 %             │
│ HH/SPOT/Ajuste. Mês selecionado opaco, demais 45 %.        │ 3 ████     10,5 %             │
│                                                            │ … "ver Pareto →" (pág. 3)    │
└────────────────────────────────────────────────────────────┴──────────────────────────────┘ 876
 x: 24 ────────────────── 1000 px ─────────────────────────── 1036 ──── 540 px ─────── 1576
```
(Valores de exemplo tirados do print, filtro Refinaria; na versão final virão do modelo.)

| Visual | Pergunta respondida | Tipo | Medida(s) | Depende do modelo? |
|---|---|---|---|---|
| Resumo | O que mudou no mês e o que pede ação? | Cartão de texto com medida DAX de texto (título dinâmico) | `Texto Resumo Mês` (usa as medidas abaixo) | **Sim** (todas as dependências de K1–K4, G3) |
| K1 | Quanto custou o mês, vs mês anterior e vs média? | Cartão nativo (novo cartão) com valor de referência + sparkline | `Valor (R$)`, `Valor M-1`, `Δ Valor M-1 %`, `Valor Média Meses Fechados Ano`, `Δ vs Média %` | **Sim**: fato `Lancamentos` (Refinaria + Redução com `Origem`) e `dCalendario` por FECHAMENTO |
| K2 | Quanto do mês é permanência (alavanca)? | Cartão nativo: R$ + % + Δ p.p. | `Valor Permanência` (Recobrança + Fixo), `% Permanência`, `Δ % Permanência M-1 (p.p.)` | **Sim**: coluna `GrupoCobranca` (**PERGUNTA**: MONTAGEM com classificação RECOBRANÇA conta como quê?) |
| K3 | Quanto foi montado de fato (produção)? | Cartão nativo + Δ | `ml Montados` (grupo Montagem, `FlagMetragemFisica` = verdadeiro), `Δ ml Montados M-1 %` | **Sim**: `FlagMetragemFisica` (exclui SPOT/HH) e decisão sobre AJUSTE/DESMONTAGEM |
| K4 | Quantos andaimes continuam cobrando? | Cartão nativo + Δ | `Andaimes em Permanência` (contagem distinta da chave do andaime com Recobrança/Fixo no mês) | **Sim + PERGUNTA**: chave do andaime não definida (brief 5, pauta B) |
| G1 | Como o custo evolui e de que é feito? | Colunas empilhadas por mês (nativo), ordem fixa das camadas (Montagem na base), rótulo direto da série, total em cima de cada coluna em R$ mil, linha de média (linha constante do painel Análise) | `Valor (R$)` × `GrupoCobranca` × mês; `Valor Média Meses Fechados Ano` | **Sim**: `GrupoCobranca`, `dCalendario`. Destaque do mês selecionado: nativo exige formatação condicional por medida `Mês Selecionado?`; se não atender, **Deneb** |
| G2 | Quanto veio de cada planta e como variou? | Barras horizontais (nativo) com rótulo R$ e Δ M-1 em texto | `Valor (R$)` × `Origem`/`Diretoria`, `Δ Valor M-1 %` | **Sim**: `Origem` e `Diretoria` recalculada (**PERGUNTA**: Porto é divisão própria?) |
| G3 | Onde o custo do mês se concentra? | Barras horizontais top 5 + % do mês + Δ M-1; clique filtra a página; link para pág. 3 | `Valor (R$)`, `% do Mês`, `Δ Valor M-1 %` × C.C | **Sim**: dimensão de área/C.C com de/para (a "Base geral" tem C.C; as tabelas-fonte têm ÁREA — **PERGUNTA**: qual o nível usado: ÁREA ou C.C?) |

6 visuais + 2 segmentadores: dentro da faixa 4–8.

### 7.4 Página 2 — Permanência (recobrança e fixo)

```
┌───────────────────────────────────────────────────────────────────────────────────────────┐ 0
│ [EMPRESAX] Permanência: andaimes que continuam cobrando   Mês [out/2026 ▾] Planta [..] Grupo [Rec.|Fixo|Ambos] │
│ Medição 21/09–20/10/2026 · recobrança = R$ 1,85/ml/mês · fixo = R$ 4,60/ml/mês                │ 72
├──────────────────────┬──────────────────────┬──────────────────────┬──────────────────────┤ 84
│ P1 R$ permanência    │ P2 Andaimes em       │ P3 Idade mediana     │ P4 R$ permanência    │
│ no mês · % do mês    │ permanência · Δ      │ (meses desde início) │ acumulado no ano     │
├──────────────────────┴───────────────┬──────┴──────────────────────┴──────────────────────┤ 204
│ G4 Idade dos andaimes em permanência  │ G6 Andaimes mais caros em permanência (top 15)     │ 216
│  (R$ do mês por faixa)                │ TAG · C.C · início · meses cobrados · ml ·         │
│ até 3 m    ████ R$… · n              │ R$/mês · R$ acumulado ▓▓▓▓ (barra na célula)       │
│ 3–6 m      ██████                    │ ordenado por R$ acumulado; clique → detalhe        │
│ 6–12 m     ███████                   │                                                    │
│ > 12 m     █████████  ← destaque     │                                                    │
│ (Recobrança e Fixo em barras separadas)│                                                   │
├───────────────────────────────────────┤                                                    │ 540
│ G5 Evolução mensal (mesmo eixo X)     │                                                    │ 552
│ nº andaimes  ▁▂▂▃▃▃▄▄▃▃               ├────────────────────────────────────────────────────┤ 680
│ R$ mil       ▁▂▂▃▃▃▄▅▃▃               │ G7 R$ permanência por C.C (top 8 + Outros)         │ 692
│ jan … [out]                           │ ████████ … quem precisa liberar desmontagem         │
└───────────────────────────────────────┴────────────────────────────────────────────────────┘ 876
 24 ───────── 620 px ──────────── 644 ── 932 px ─────────────────────────────────────── 1576
```

| Visual | Pergunta respondida | Tipo | Medida(s) | Depende do modelo? |
|---|---|---|---|---|
| P1 | Quanto custa manter andaimes montados neste mês? | Cartão + % do mês | `Valor Permanência`, `% Permanência` | Sim (`GrupoCobranca`) |
| P2 | Quantos andaimes seguem cobrando? | Cartão + Δ M-1 | `Andaimes em Permanência`, `Δ Andaimes M-1` | **Sim + PERGUNTA** (chave do andaime) |
| P3 | Há quanto tempo estão montados? | Cartão (mediana, não média: fixos de 2017 distorcem a média) | `Idade Mediana Permanência (meses)` = mediana de FECHAMENTO − DATA INÍCIO por andaime | **Sim + PERGUNTA**: DATA INÍCIO confiável? 674 linhas com 26/05/2017 (brief) |
| P4 | Quanto a permanência já custou no ano? | Cartão | `Valor Permanência Acumulado Ano` | Sim (`dCalendario`) |
| G4 | Onde está o custo por idade? | Barras horizontais por faixa de idade, separadas Recobrança × Fixo (pequenos múltiplos, mesmo eixo) | `Valor Permanência` × `FaixaIdade`; `Andaimes em Permanência` na dica | **Sim + PERGUNTA**: faixas (até 3 m / 3–6 / 6–12 / > 12 m) são sugestão |
| G5 | O estoque em permanência cresce ou cai? | Duas linhas/colunas **em painéis separados** alinhados no mesmo X (não eixo duplo) | `Andaimes em Permanência`, `Valor Permanência` × mês | Sim |
| G6 | Quais andaimes atacar primeiro? | Tabela nativa com barra de dados na coluna R$ acumulado | `Meses Cobrados`, `Valor Permanência Mês`, `Valor Acumulado do Andaime` (no ano), `ml` | **Sim + PERGUNTA** (chave do andaime; acumulado limitado a 2026) |
| G7 | Que C.C concentra a permanência? | Barras horizontais top 8 + Outros | `Valor Permanência` × C.C | Sim (de/para de área) |

Limite declarado na página (texto do rodapé): "Mostra só andaimes **cobrados** por permanência; não há data de desmontagem nas planilhas, então um andaime desmontado deixa de aparecer no mês seguinte e um montado há menos de 30 dias ainda não aparece" (brief 6, fatos 1 e 2). As 262 recobranças com menos de 30 dias (brief) entram como **sinal de conferência** na página 4, não como regra aqui.

### 7.5 Página 3 — Áreas e C.C

```
┌───────────────────────────────────────────────────────────────────────────────────────────┐ 0
│ [EMPRESAX] Áreas e centros de custo     Mês [out/2026 ▾]  Planta [..]  Grupo [Todos|Mont.|Rec.|Fixo]   │ 72
├──────────────────────────────────────────┬────────────────────────────────────────────────┤ 84
│ A1 Pareto do mês (R$ e % acumulado)       │ A2 C.C × mês (mapa de calor, R$ mil)            │
│ C.C 1   █████████████ 194 · 21 %          │          jan fev mar abr mai jun jul ago set out │
│ C.C 2   ██████████    144 · 37 %          │ C.C 1    ░░  ▒▒  ▒▒  ░░  ▒▒  ▓▓  ▒▒  ██  ▒▒  ▓▓ │
│ C.C 3   ███████        96 · 47 %          │ C.C 2    …                                       │
│ …  (top 10 + "Outros (n)")                │ (top 12 + Outros; sequencial azul claro→escuro; │
│ marcador 80 % no texto, sem eixo duplo     │  valor exato na dica; mês selecionado com borda)│
├──────────────────────────────────────────┴────────────────────────────────────────────────┤ 520
│ A3 Quem puxou a variação do mês? Δ R$ vs mês anterior por C.C (barras divergentes a partir de 0) │ 532
│   ◄──── queda (cinza)          | 0 |         alta (azul) ────►     ordenado por |Δ|          │
└───────────────────────────────────────────────────────────────────────────────────────────┘ 876
```

| Visual | Pergunta respondida | Tipo | Medida(s) | Depende do modelo? |
|---|---|---|---|---|
| A1 | Quais C.C concentram o custo? | Barras horizontais ordenadas + rótulo "R$ · % acumulado" (Pareto sem eixo duplo) | `Valor (R$)`, `% Acumulado Pareto` | Sim (de/para de área) |
| A2 | Que C.C mudou de padrão ao longo do ano? (ex.: pico de ago) | Matriz nativa com formatação condicional sequencial (#A9C6E8 → #0057A5 → #092340) | `Valor (R$)` × C.C × mês | Sim. Obs.: #A9C6E8 tem 1,76:1 com o branco — aceitável em célula preenchida com valor na dica, não como marca isolada |
| A3 | Quem explica a variação M-1? | Barras divergentes (nativo, cor condicional por sinal + sinal no rótulo, não só cor) | `Δ Valor M-1 (R$)` × C.C | Sim (`dCalendario`) |

### 7.6 Página 4 — Detalhe para conferência (drill-through)

```
┌───────────────────────────────────────────────────────────────────────────────────────────┐ 0
│ [← Voltar]  Detalhe da medição · out/2026 · filtros herdados: Planta=Todas, C.C=…  [Limpar]  │ 64
│ Busca TAG [______]  WO [______]  Grupo [..]  Classificação [..]  Sinal [Todos|Só com alerta]  │ 112
├───────────────────────────────────────────────────────────────────────────────────────────┤ 124
│ Linhas: n · ml: … · R$: … (mesmos totais da página de origem)                                 │ 164
├───────────────────────────────────────────────────────────────────────────────────────────┤ 176
│ Fech. │Planta│ C.C │ TAG │ WO │ Grupo │ Classif. │ Início │ Meses │ ml │ R$/ml │ R$ │ Alerta │
│ out/26│ Ref. │ …   │ …   │ …  │ Recob.│ RECOB.   │11/03/25│  19   │ …  │ 8,00  │ …  │   ⚠ … │
│ (descrição em 1 linha, completa na dica; ordenado por R$ ↓; R$ sempre visível à direita)      │
└───────────────────────────────────────────────────────────────────────────────────────────┘ 876
```

| Visual | Pergunta respondida | Tipo | Medida(s) / campos | Depende do modelo? |
|---|---|---|---|---|
| Totais | O detalhe fecha com o número da visão geral? | Cartão de texto | `Linhas`, `ml Total`, `Valor (R$)` | Sim |
| Tabela | Esta linha está certa? (ml × preço = valor; data; duplicidade) | Tabela nativa, drill-through a partir de qualquer barra/linha das páginas 1–3 | campos da fato + `Meses desde Início` + `Alerta Conferência` (texto + ícone, não só cor) | **Sim + PERGUNTA**: regras dos alertas (Valor ≠ ml × preço [26 linhas, brief]; recobrança < 30 dias [262]; linhas idênticas no mês [182]; MONTAGEM com preço de recobrança) — dependem de `qualidade/regras` e da decisão do usuário |

### 7.7 Página 5 — Sobre os dados

Texto curto: ciclo de medição (21–20), FECHAMENTO, preços por classificação, definição de cada medida (ml montados × ml em permanência; o que é um "andaime"), plantas que se somam, o que a fonte não permite (sem desmontagem, sem meta, SPOT/HH sem ml), data de corte e responsável pela atualização (**PERGUNTA**).

## 8. Catálogo de medidas pedidas pela proposta

Nomes são sugestão; o nome final deve vir do `measures-catalog` e de `modelagem/proposta-modelo.md` (em elaboração por outro agente — ainda não existia quando esta auditoria foi escrita).

Legenda: **M** = depende de estrutura do modelo · **D** = depende de decisão do usuário · **Q** = depende de regra de qualidade.

| Medida | Definição em português | Usada em | Dependência |
|---|---|---|---|
| `Valor (R$)` | Soma de VALOR | todas | M (fato `Lancamentos` com Refinaria + Redução) |
| `Valor M-1`, `Δ Valor M-1 %`, `Δ Valor M-1 (R$)` | Valor do mês anterior de FECHAMENTO e diferença | K1, G2, G3, A3 | M (`dCalendario` marcada como tabela de datas) |
| `Valor Média Meses Fechados Ano`, `Δ vs Média %` | Média mensal dos meses fechados do ano até o mês | K1, G1 | M + D (média do ano × média móvel 12 m) |
| `Valor Permanência`, `% Permanência`, `Δ % Permanência (p.p.)` | Valor de Recobrança + Fixo; ÷ Valor | K2, P1, G4, G5, G7 | M + D (`GrupoCobranca`) |
| `ml Montados`, `Δ ml Montados M-1 %` | Soma de METRAGEM do grupo Montagem com metragem física | K3 | M + D (`FlagMetragemFisica`; AJUSTE/DESMONTAGEM entram?) |
| `ml em Permanência` | Soma de METRAGEM de Recobrança + Fixo | dica K2, detalhe | M + D |
| `Andaimes em Permanência`, `Δ Andaimes M-1` | Contagem distinta da chave do andaime com Recobrança/Fixo no mês | K4, P2, G4, G5 | M + **D (chave do andaime)** |
| `Idade Mediana Permanência (meses)`, `FaixaIdade` | Mediana de (FECHAMENTO − DATA INÍCIO) por andaime; faixas | P3, G4 | M + D + Q (DATA INÍCIO 2017/negativas) |
| `Meses Cobrados`, `Valor Acumulado do Andaime` | Nº de FECHAMENTOS e soma de VALOR por andaime no ano | G6 | M + D (chave) |
| `Valor Permanência Acumulado Ano` | Soma no ano até o mês | P4 | M |
| `% do Mês`, `% Acumulado Pareto` | Participação e acumulado ordenado por valor | G3, A1 | M (dimensão de área/C.C com de/para) |
| `Mês Selecionado?` | 1 se o mês do eixo = mês do segmentador | G1, G5, A2 | M (calendário desconectado ou `SELECTEDVALUE`) |
| `Texto Resumo Mês` | Frase dinâmica com as medidas acima | Resumo | M (todas acima) |
| `Alerta Conferência` | Texto/ícone das regras de conferência | Pág. 4 | Q + D |
| `Meta`, `% da Meta` | **Não proposta**: não há meta na fonte | — | **PERGUNTA** ao usuário |

## 9. Prioridade de execução

1. **Dados** — reconciliar Base geral × tabelas mês a mês (C2, C5); definir chave do andaime (C4); separar ml montados × permanência (C3); grupo de cobrança (C6).
2. **Mensagem** — KPIs com Δ M-1 e média; custo de permanência como KPI; resumo dinâmico.
3. **Layout** — página 1 com composição mensal; página 2 de permanência; tabela para drill-through.
4. **Limpeza** — rótulos só no selecionado/extremos; um formato numérico por nível; sem pílulas; um nome por conceito.
5. **Acessibilidade** — tema EMPRESAX (contraste do cabeçalho), status com texto/ícone, alt text, ordem de tabulação.

## 10. Perguntas ao usuário (bloqueiam partes da proposta)

1. O que identifica **um andaime** ao longo dos meses (TAG + WO + DATA INÍCIO? Nº OS? ID PROJETO)? — K4, P2, P3, G4, G6.
2. **Porto** é uma divisão a mostrar separada da Refinaria?
3. A visão é por **ÁREA** (tabelas-fonte) ou por **C.C** (Base geral)? Quem mantém o de/para?
4. Grupos de cobrança: Montagem · Recobrança · Fixo · HH/Emergência · Ajuste · SPOT · Desmontagem — confirmam? AJUSTE e DESMONTAGEM entram em "ml montados"?
5. Existe **meta** mensal (valor, por planta)? Se não, os KPIs comparam com M-1 e média do ano.
6. Faixas de idade da permanência (até 3 / 3–6 / 6–12 / > 12 meses) servem?
7. A diferença entre o BI atual (Refinaria jan = R$ 118.254,94) e a tabela da Refinaria (~0,4 mi ou mais por mês no cache) tem explicação conhecida (Porto, SPOT, filtros da Base geral)?

---
**Status:** proposta para aprovação. Próximo passo, depois do aceite: protótipo HTML da página 1 (skill `prototipo-html-pbi`), com dados reais das cópias locais.
