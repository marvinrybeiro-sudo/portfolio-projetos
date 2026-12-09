# Referência de validação — Dashboard Consumo Pintura

> Números calculados **direto na planilha** (leitor `qualidade/scripts/xlsx_lite.py`, `python -I`), por data de referência e por cópia local. O Power BI tem que bater com estas tabelas. **A vigente é a mais recente**; ao calcular uma nova, marque a anterior como "superada" (não apague). Quem aprova o bloco novo é o usuário.


## Referência do conjunto FICTÍCIO (para conferir o PBIP com `db_local/Consumo Pintura.xlsx` deste repositório)

> Gerada a partir de `dados-ficticios/gerar_dados_ficticios.py` (semente fixa). Mesmas regras da referência histórica abaixo; média mensal do contrato fictício = R$ 24.000.000 / 60 = R$ 400.000,00.

| Medida | Valor esperado |
|---|---:|
| Fechamentos de OS (cabeçalhos) | 60 |
| Linhas da planilha | 125 |
| Valor Total Informado (R$) | 6.764.078,53 |
| Valor Executado Informado (R$) | 6.448.620,67 |
| Metragem Informada (m²) | 222.029,05 |
| Custo por m² | 29,04 |

| Mês | Fechamentos | Valor Total (R$) | Valor Executado (R$) | m² | Exec. / média do contrato |
|---|---:|---:|---:|---:|---:|
| 2026-01 | 7 | 883.221,01 | 836.181,99 | 32.542,47 | 209,0% |
| 2026-02 | 6 | 1.095.223,58 | 1.090.116,00 | 29.174,31 | 272,5% |
| 2026-03 | 7 | 1.063.418,67 | 1.062.416,21 | 35.029,50 | 265,6% |
| 2026-04 | 7 | 942.763,37 | 874.028,17 | 30.656,94 | 218,5% |
| 2026-05 | 6 | 280.527,54 | 269.017,74 | 13.087,85 | 67,3% |
| 2026-06 | 5 | 159.498,53 | 146.653,19 | 6.160,89 | 36,7% |
| 2026-07 | 5 | 211.316,65 | 184.802,11 | 6.878,64 | 46,2% |
| 2026-08 | 6 | 768.511,99 | 721.532,49 | 18.097,72 | 180,4% |
| 2026-09 | 5 | 677.321,45 | 624.559,13 | 23.443,07 | 156,1% |
| 2026-10 | 6 | 682.275,74 | 639.313,64 | 26.957,66 | 159,8% |

---

> **Nota de portfólio:** as seções abaixo são a referência histórica do projeto real, com os valores em R$ e m² **reescalados** (fator fixo) e TAGs/WOs trocados por códigos fictícios. Elas não batem com o conjunto fictício acima e servem só para mostrar o método.

## Referência vigente — 29/10/2026 (cópia local `db_local/Consumo Pintura.xlsx`, aba `Sheet1`, 2.683 linhas de dados) — PROPOSTA, aguardando aprovação do usuário

**Regra de negócio confirmada pelo usuário (29/10/2026): só entram no consumo as linhas com `STATUS FINANCEIRO` preenchido** (filtro de `stg_pintura`). Todas as somas abaixo são calculadas só sobre essas 646 linhas. Ficam de fora 2.037 linhas de item (jan 392, ago 627, set 516, out 492, sem fechamento 10).

Regras replicadas (do brief e dos TMDL; nada novo foi inventado):
- Consumo = soma das **linhas de cabeçalho** (646 linhas com `VALOR TOTAL (R$)` e `STATUS FINANCEIRO` preenchidos; 1 por OS + mês de fechamento). Executado em linha de item (1 linha, R$ 1.256,03, OS 1701 de jan) **não entra** (Q11).
- Mês = coluna `FECHAMENTO`. Out/2026 vem como texto "Outubro/2026" e foi tratado aqui como 01/10/2026.
- "Por área" = coluna `ÁREA` (16 valores) do cabeçalho (Q10).
- Média mensal do contrato = R$ 6.206.897 / 60 = R$ 400.000,00 (fixa no DAX, Q7).

### Totais

| Medida | Valor esperado |
|---|---:|
| Fechamentos de OS (cabeçalhos) | 646 |
| OS distintas (`N° OS`, texto aparado) | 620 |
| Valor Total Informado (R$) | 3.808.493,47 |
| Valor Executado Informado (R$) | 3.358.918,81 |
| Metragem Informada (m²) | 93.342,92 |
| Custo por m² (Executado / m²) | 35,98 |
| Execução sobre Total | 88,2% |
| Executado em linha de item, fora do consumo pela regra (R$) | 1.256,03 (1 linha) |
| Soma de `TOTAL GERAL` nas 2.683 linhas / só nas 2.037 de item, informativo (R$) | 1.884.098,11 / 1.202.609,15 |

### Por mês de fechamento (cabeçalhos)

| Mês | Fechamentos | Valor Total (R$) | Valor Executado (R$) | m² | R$/m² | Exec. / média do contrato |
|---|---:|---:|---:|---:|---:|---:|
| 2026-01 | 73 | 481.287,96 | 479.759,72 | 13.207,83 | 36,32 | 119,9% |
| 2026-02 | 49 | 351.431,77 | 350.304,10 | 9.588,62 | 36,53 | 87,6% |
| 2026-03 | 50 | 252.636,79 | 241.566,67 | 6.837,93 | 35,33 | 60,4% |
| 2026-04 | 57 | 253.781,89 | 253.296,45 | 7.407,16 | 34,20 | 63,3% |
| 2026-05 | 52 | 294.147,02 | 293.301,99 | 8.018,53 | 36,58 | 73,3% |
| 2026-06 | 50 | 320.213,51 | 315.143,30 | 8.679,05 | 36,31 | 78,8% |
| 2026-07 | 74 | 374.075,12 | 373.721,83 | 9.839,74 | 37,98 | 93,4% |
| 2026-08 | 93 | 371.492,20 | 364.845,88 | 10.235,97 | 35,64 | 91,2% |
| 2026-09 | 70 | 673.710,20 | 317.528,00 | 9.349,86 | 33,96 | 79,4% |
| 2026-10 | 78 | 435.717,01 | 369.450,86 | 10.178,23 | 36,30 | 92,4% |
| **Total** | **646** | **3.808.493,47** | **3.358.918,81** | **93.342,92** | **35,98** | |

Observações: out/2026 inclui o cabeçalho da linha Excel 2126 (OS em branco, R$ 616,67 executado, 36 m²); sem ele o executado de out/2026 seria R$ 368.834,19. Se out/2026 for parcial (Q5/Q9), a comparação com a média não é de mês cheio.

### Por ÁREA (cabeçalhos)

| ÁREA | Fechamentos | Valor Total (R$) | Valor Executado (R$) | m² |
|---|---:|---:|---:|---:|
| ASSET INTEGRITY | 289 | 2.232.447,29 | 2.055.504,08 | 55.649,54 |
| DIGESTÃO | 44 | 376.365,40 | 289.469,90 | 8.617,15 |
| CLARIFICAÇÃO | 82 | 299.598,56 | 279.031,87 | 7.390,99 |
| PRECIPITAÇÃO | 19 | 303.352,90 | 242.153,74 | 6.924,66 |
| OFICINA CENTRAL | 91 | 240.852,94 | 183.100,88 | 5.825,37 |
| OVERHAUL | 19 | 140.651,58 | 94.666,11 | 2.376,16 |
| CALCINAÇÃO | 25 | 44.884,77 | 44.652,20 | 1.255,04 |
| UTILIDADES | 18 | 31.740,92 | 31.740,92 | 928,91 |
| PORTO | 18 | 26.417,65 | 26.417,65 | 802,13 |
| AREAS COMUNS | 10 | 26.184,55 | 26.184,55 | 869,65 |
| TIME DE CORREIAS | 5 | 25.999,58 | 25.999,58 | 884,45 |
| ALMOXARIFADO CENTRAL | 6 | 18.884,37 | 18.884,37 | 686,02 |
| SISTEMA DE FORÇA | 2 | 11.961,83 | 11.961,83 | 312,46 |
| PC&S | 2 | 11.819,17 | 11.819,17 | 324,71 |
| CVI | 8 | 10.853,95 | 10.853,95 | 315,32 |
| FACILITIES | 8 | 6.478,02 | 6.478,02 | 697,40 |
| **Total (16 áreas)** | **646** | **3.808.493,47** | **3.358.918,81** | **93.342,92** |

### Conferência sob a regra (modelo atual, filtro mantido)

| Item | Esperado no modelo atual |
|---|---:|
| `f_os_fechamento` / `f_itens_pintura` (linhas) | 646 / 646 |
| Fechamentos Conciliados / com Diferença (compara `VALOR TOTAL` com `TOTAL GERAL` da própria linha de cabeçalho) | 13 / 633 |
| Execução Fora do Cabeçalho (R$) | 0,00 |
| Linhas de item fora do filtro (informativo) | 2.037 (TOTAL GERAL R$ 1.202.609,15; 35.931,01 m²; R$ 1.256,03 executado em 1 linha) |

A Conferência cabeçalho × itens fica indefinida até a decisão D1 (ver `historico/2026-10-29-diagnostico-modelo.md`). Informativo, se o usuário optar por ler os itens só para conferência: 282 conciliados, 20 com diferença real, 344 blocos sem itens.

**Status da conferência no Desktop:** pendente (Desktop fechado; nenhum número do modelo foi lido).

### Complemento — mês de referência out/2026 (30/10/2026, mesma regra e mesma planilha; não substitui a tabela vigente)

| Item | Valor |
|---|---:|
| Executado out/2026 (todas as áreas) | 369.450,86 |
| m² / R$ por m² / fechamentos | 10.178,23 / 36,2981 / 78 |
| Média mensal do contrato | 400.000,00 |
| Desvio vs média / % da média | −30.549,13 / 92,36% (7,64% abaixo) |
| Set/2026 (executado; m²; R$/m²) | 317.528,00; 9.349,86; 33,9607 |
| Δ out vs set (executado; m²; R$/m²) | +51.922,87 (+16,35%); +828,38 (+8,86%); +2,34 (+6,88%) |
| Áreas em out/2026 | 10 (top 8 = 368.417,21; demais 2 = 1.033,65) |
| Maior área em out/2026 | ASSET INTEGRITY 210.799,02 (57,1%; 27 fechamentos) |
| Maior fechamento em out/2026 | 39.355,93 (ASSET INTEGRITY, OS 632) |

Detalhe por área e conferência com o protótipo (sem divergências) em `deneb/contrato-dados-visao-geral.md`, seção 6. Conferência no Desktop: pendente.

### Complemento — segmentadores Período, Área e TAG + tabela com todas as linhas (30/10/2026, mesma regra e mesma planilha; não substitui a tabela vigente)

Script: leitor `xlsx_lite.py`, `python -I`. Mês de referência = último mês com fechamento no período (todas as áreas e TAGs). TAG como escrita na planilha (257 valores; 25 células com várias TAGs separadas por "/").

| Cenário | Executado do mês de ref. | m² / R$ por m² / fech. | Mês anterior (exec.; m²; R$/m²) | Tabela (linhas; executado) |
|---|---:|---:|---:|---:|
| Período jan–set/2026 (ref. set) | 317.528,00 (vs média −82.472,00; 79,38%) | 9.349,86 / 33,9607 / 70 | ago: 364.845,88; 10.235,97; 35,6435 (Δ −47.317,88 = −12,97%; −886,11 m² = −8,66%; −1,6828 = −4,72%) | 568; 2.989.467,94 (83.164,69 m²) |
| Clique em set (sem período) | igual ao anterior | igual | igual | 70; 317.528,00 |
| Área ASSET INTEGRITY (ref. out) | 210.799,02 (57,06% do mês) | 5.526,92 / 38,1405 / 27 | set: 150.994,09; 4.200,86; 35,9437 (Δ +59.804,93 = +39,61%) | 289; 2.055.504,08 |
| TAG EQ-353-PIN-01 (ref. out) | 12.921,66 (3,50% do mês; só ASSET INTEGRITY) | 338,21 / 38,2056 / 2 | set: 5.168,71; 533,46; 37,4643 (Δ +7.752,95 = +150,00%; +774,30 m² = +145,15%; +0,7413 = +1,98%) | 20; 48.659,98 |
| ASSET INTEGRITY + TAG EQ-353-PIN-01 | 12.921,66 | 338,21 / 38,2056 / 2 | set: 0 | 3; 16.484,77 |
| UTILIDADES, período até set | 0 (sem fechamento em set) | — | ago: 9.548,38; 289,58 | — |

Áreas em set/2026 (11): ASSET INTEGRITY 150.994,09 (47,6%), OVERHAUL 41.940,26, DIGESTÃO 41.546,01, PRECIPITAÇÃO 33.370,64, CLARIFICAÇÃO 31.257,06, OFICINA CENTRAL 7.467,70, PORTO 4.813,70, CALCINAÇÃO 3.649,82 (top 8); demais 3 (FACILITIES 888,70, TIME DE CORREIAS 863,51, CVI 736,49) = 2.488,70. Maior linha da base: R$ 43.154,18. Conferência no Desktop: pendente.

### Complemento — WO de exibição e rótulo de área (03/11/2026, mesma regra e mesma planilha; não substitui a tabela vigente)

Script: leitor `xlsx_lite.py`, `python -I`, sobre os 646 cabeçalhos; emula o M gravado (`f_os_fechamento[WOExibicao]`, `d_area[AreaRotulo]`, mapa lido do próprio TMDL). Totais, meses e valores por área **não mudam** (só exibição).

| Item | Esperado |
|---|---:|
| `WOExibicao` vazio (blank) | 25 (12 "-" + 13 células vazias; nenhum "—" nos cabeçalhos) |
| `WOExibicao` sem o apóstrofo inicial | 3 (`'WO90007030`, `'WO90009583 `, `'WO90004699 ` → sem o `'`; o espaço final fica) |
| `WOExibicao` igual a `WO` | 618 (inclui 7 WO numéricos, ex.: 90013727, e 50 com espaço/NBSP no fim, mantidos) |
| WO distintos: original / exibição (não vazios) | 390 / 388 ("-" some; `'WO90004699 ` passa a ser igual a `WO90004699 `) |
| `d_area[AreaRotulo]` distintos | 16 (1 por área; só a caixa muda) |

| `Area` (chave) | `AreaRotulo` | Fechamentos | Executado (R$) |
|---|---|---:|---:|
| ALMOXARIFADO CENTRAL | Almoxarifado Central | 6 | 18.884,37 |
| AREAS COMUNS | Areas Comuns | 10 | 26.184,55 |
| ASSET INTEGRITY | Asset Integrity | 289 | 2.055.504,08 |
| CALCINAÇÃO | Calcinação | 25 | 44.652,20 |
| CLARIFICAÇÃO | Clarificação | 82 | 279.031,87 |
| CVI | CVI | 8 | 10.853,95 |
| DIGESTÃO | Digestão | 44 | 289.469,90 |
| FACILITIES | Facilities | 8 | 6.478,02 |
| OFICINA CENTRAL | Oficina Central | 91 | 183.100,88 |
| OVERHAUL | Overhaul | 19 | 94.666,11 |
| PC&S | PC&S | 2 | 11.819,17 |
| PORTO | Porto | 18 | 26.417,65 |
| PRECIPITAÇÃO | Precipitação | 19 | 242.153,74 |
| SISTEMA DE FORÇA | Sistema de Força | 2 | 11.961,83 |
| TIME DE CORREIAS | Time de Correias | 5 | 25.999,58 |
| UTILIDADES | Utilidades | 18 | 31.740,92 |

Frase sem filtro: "Out/2026: consumo de R$ 0,37 mi; Asset Integrity concentra 57% do mês." Período até set: "... Asset Integrity concentra 48% do mês." Ranking out/2026: Asset Integrity, Precipitação, Oficina Central, Clarificação, Calcinação, Overhaul, Porto, CVI, Utilidades, Facilities. Conferência no Desktop: pendente.

## Histórico (superadas)

| Data | Motivo da superação |
|---|---|
