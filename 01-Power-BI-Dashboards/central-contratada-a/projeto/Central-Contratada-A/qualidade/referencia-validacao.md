# Referência de validação — Central Contratada-A

> Números calculados **direto na planilha** (script em `qualidade/scripts/reconcilia.py` ou equivalente), por data de referência e por cópia local. O Power BI tem que bater com estas tabelas. **A vigente é a mais recente**; ao calcular uma nova, marque a anterior como "superada" (não apague). Quem aprova o bloco novo é o usuário.

## Modelo v2 (sem SOI, visão por tag) × planilha de coleta — 30/11/2026 (arquivo `coleta/Contratada-A - Fechamento Mensal.xlsx` de 29/11/2026 11:36) — VIGENTE

Calculada com `python -I qualidade/scripts/reconcilia_coleta.py` (`--md` para tabelas). Mesmas regras da referência de 29/11 (P1, P2, P3, P6) mais a **R15**: as frentes da consulta M `Frentes_Fora` (hoje só **SOI**, pedido do usuário em 30/11/2026) saem de `Dim_Contrato` e `Dim_Tag`; os lançamentos dos contratos dessas frentes (`SOI-MON`) saem das fatos logo depois da leitura. A planilha não muda. As tabelas `Fech_SOI`/`Hist_SOI` deixam de ser lidas.

O que mudou em relação a 29/11: só o que vinha do SOI-MON (OC 20.151.445,50; medido 4.132.157,37; saldo 16.019.288,13; 8 linhas de medição). Tanques e Vasos não muda (o SOI não tinha execução).

| Contrato | [Valor da OC] | [Medido Acumulado] | [Saldo do Contrato] | [% Consumido] | Fechamentos com medição |
|---|---:|---:|---:|---:|---|
| TV-MON | 38.991.533,73 | 8.600.901,83 | 30.390.631,90 | 22,1% | 2026-03 a 2026-09 (7) |
| TV-FER | 12.997.177,91 | 1.249.173,29 | 11.748.004,62 | 9,6% | 2026-03 a 2026-09 (7) |
| TT-MON | 8.524.468,20 | 1.891.809,26 | 6.632.658,93 | 22,2% | 2026-02 a 2026-09 (8) |
| TT-FER | 1.995.015,96 | 421.251,54 | 1.573.764,42 | 21,1% | 2026-02 a 2026-09 (8) |
| HJ-MON | 27.776.825,68 | 5.717.556,31 | 22.059.269,37 | 20,6% | 2026-02 a 2026-09 (8) |
| HJ-FER | 19.612.237,97 | 5.265.895,29 | 14.346.342,69 | 26,9% | 2026-02 a 2026-09 (8) |
| **Total (6 contratos)** | **109.897.259,45** | **23.146.587,52** | **86.750.671,93** | **21,1%** | |

Por frente (`Dim_Contrato[Frente]`): Tanques e Vasos 51.988.711,64 / 9.850.075,12 / 42.138.636,52 / 18,9% · Troca de tubos 10.519.484,16 / 2.313.060,80 / 8.206.423,35 / 22,0% · Hidrojato 47.389.063,66 / 10.983.451,60 / 36.405.612,06 / 23,2%.

Com filtro **Fechamento = jun/2026** (P1): `[Medido Acumulado]` total = 12.316.595,04 (TV-MON 4.571.043,82); `[Saldo do Contrato]` TV-MON = 34.420.489,90; `[Valor Medido]` do mês = 2.931.422,82.

**Tanques e Vasos sem filtro** (iguais a 29/11): `[Custo Previsto]` 5.204.517,15 · `[Custo Real]` 6.505.678,22 · `[Variação de Custo]` 1.301.161,08 · `[Custo Adicional]` 1.516.363,22 · `[Impacto Contratada-A (h)]` −727,72 · `[Impacto EmpresaX (h)]` 2.426,88 · `[Serviços Concluídos]` 42 · atrasados / no prazo / adiantados 28 / 8 / 6 · `[Variação em Dias]` 5,12 · `[Justificativas TV]` 34. A tabela por fechamento e as quebras por área e tipo do bloco de 29/11 continuam valendo.

**Medidas novas, sem filtro:** `[Serviços Lançados]` 42 · `[Serviços em Aberto]` vazio · `[Último Término Realizado]` 21/10/2026 23:10 · `[Último Fechamento com Lançamento]` out/2026 · `[Tag Selecionada]` vazio · `[Justificativas]` 34 (sem filtro e com filtro de tag dá TV + TT; HJ só entra sem filtro em `Dim_Tag`).

**Linhas por tabela (D4):** `Dim_Contrato` 6 · `Dim_Tag` 44 · `Dim_Equipamento` 0 · `Dim_Periodo` 11 (2026-02 a 2026-12) · `Fato_Execucao` 42 · `Fato_TT` 0 · `Fato_HJ` 0 · `Fato_Medicao` 52 (46 com valor) · `Fato_Metas` 1. `Fato_SOI` não existe mais.

### Conferência por tag (filtro em `Dim_Tag[Tag]`, sem filtro de período)

34 das 44 tags têm execução. As 10 sem execução são as filhas das duas bancadas (`Z37-RE-011`…`015`, `Z37-RE-021`…`025`): os serviços estão lançados na tag da bancada. Troca de tubos: **nenhuma tag de TT cadastrada** em `Tags` e `Fech_TT`/`Hist_TT` vazias, então toda medida de TT por tag fica **vazia** (não zero).

| Tag | Área | [Serviços Lançados] | Atras. / no prazo / adiant. | [Variação em Dias] | [Custo Previsto] | [Custo Real] | [Variação de Custo] | [Custo Adicional] | [Impacto Contratada-A (h)] | [Impacto EmpresaX (h)] | [Justificativas] | [Último Término Realizado] | [Último Fechamento com Lançamento] |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| Z31-EP-012 | Clarificação | 1 | 1 / – / – | 36,19 | 397.292,33 | 1.343.076,10 | 945.783,76 | 945.783,76 | 0,0 | 868,6 | 1 | 01/05/2026 12:00 | mar/2026 |
| Z07-PI-001 | Clarificação | 8 | – / 8 / – | 0,00 | 233.699,78 | 233.699,78 | 0,00 | 0,00 | 0,0 | 0,0 | (vazio) | 20/10/2026 16:48 | out/2026 |
| Z37-VA-022 | Digestão | 2 | 2 / – / – | 4,68 | 239.190,54 | 239.190,54 | 0,00 | 0,00 | 0,0 | 224,6 | 2 | 14/10/2026 06:40 | out/2026 |
| Z37-VA-012 | Digestão | 1 | – / – / 1 | −2,44 | 102.452,11 | 123.926,56 | 21.474,46 | 21.474,46 | −55,5 | 12,0 | 1 | 06/08/2026 14:45 | ago/2026 |
| Z37-RE-011 ao 015 (bancada) | Digestão | 1 | 1 / – / – | 11,50 | 278.038,95 | 171.271,99 | −106.766,95 | 0,00 | 0,0 | 276,0 | 1 | 21/10/2026 23:10 | out/2026 |
| qualquer tag de TT | — | (vazio) | — | (vazio) | (vazio) | (vazio) | (vazio) | (vazio) | (vazio) | (vazio) | (vazio) | (vazio) | (vazio); `[Tubos Trocados]` (vazio) |

"–" = medida vazia. Com filtro de período, exemplo **set/2026 + tag Z31-LV-012**: 1 serviço, `[Custo Adicional]` 161.294,84, `[Variação em Dias]` 1,37. A lista completa das 34 tags sai da réplica (seção "Por tag"); a soma de `[Custo Adicional]` das tags = 1.516.363,22.

Atenção ao comparar "último serviço": em 18 dos 42 serviços o término realizado cai num fechamento posterior ao do lançamento (ex.: Z31-EP-012 lançado em mar/2026 com término 01/05/2026). Por isso `[Último Término Realizado]` e `[Último Fechamento com Lançamento]` podem apontar meses diferentes (pergunta T5 em `pendencias.md`).

**Cenário só para decisão (não vigente):** se o Hidrojato também sair, o total fica OC 62.508.195,79 · medido 12.163.135,92 · saldo 50.345.059,87 · 19,5% (`python -I qualidade/scripts/reconcilia_coleta.py --sem-hj`).

**Status da conferência no Desktop:** pendente (roteiro em `pendencias.md` › Validar no Desktop).

## Modelo PBIP × planilha de coleta — 29/11/2026 (arquivo `coleta/Contratada-A - Fechamento Mensal.xlsx` de 29/11/2026 11:36) — SUPERADA em 30/11/2026 (v2: SOI fora do painel; totais com os 7 contratos)

Calculada com `python -I qualidade/scripts/reconcilia_coleta.py` (stdlib, lê as tabelas nomeadas como o Power Query). A réplica aplica as regras do modelo `pbi/CentralContratada-A.pbip`:
- Hist_X + X, com trava de cabeçalhos;
- vale a última linha por chave (P6);
- custo previsto só na linha com custo real (P3);
- atrasado se a variação for > 0 (P2);
- saldo acumulado até o fechamento do contexto (P1).

Os números são os mesmos da carga inicial, que fica abaixo como superada. No Desktop, conferir **sem filtro** (todos os fechamentos), salvo indicação em contrário.

| Contrato | [Valor da OC] | [Medido Acumulado] | [Saldo do Contrato] | [% Consumido] | Fechamentos com medição |
|---|---:|---:|---:|---:|---|
| TV-MON | 38.991.533,73 | 8.600.901,83 | 30.390.631,90 | 22,1% | 2026-03 a 2026-09 (7) |
| TV-FER | 12.997.177,91 | 1.249.173,29 | 11.748.004,62 | 9,6% | 2026-03 a 2026-09 (7) |
| TT-MON | 8.524.468,20 | 1.891.809,26 | 6.632.658,93 | 22,2% | 2026-02 a 2026-09 (8) |
| TT-FER | 1.995.015,96 | 421.251,54 | 1.573.764,42 | 21,1% | 2026-02 a 2026-09 (8) |
| HJ-MON | 27.776.825,68 | 5.717.556,31 | 22.059.269,37 | 20,6% | 2026-02 a 2026-09 (8) |
| HJ-FER | 19.612.237,97 | 5.265.895,29 | 14.346.342,69 | 26,9% | 2026-02 a 2026-09 (8) |
| SOI-MON | 20.151.445,50 | 4.132.157,37 | 16.019.288,13 | 20,5% | 2026-03 a 2026-09 (7) |
| **Total** | **130.048.704,95** | **27.278.744,89** | **102.769.960,06** | **21,0%** | |

Com filtro **Fechamento = jun/2026** (P1):
- `[Medido Acumulado]` total = 14.639.730,89; TV-MON = 4.571.043,82;
- `[Saldo do Contrato]` TV-MON = 34.420.489,90;
- `[Valor Medido]` do mês = 3.538.002,17.

**Tanques e Vasos** (`Fato_Execucao`, 42 linhas, todas concluídas, só TV-MON):

| Medida | Esperado |
|---|---:|
| [Custo Previsto] | 5.204.517,15 |
| [Custo Real] | 6.505.678,22 |
| [Variação de Custo] | 1.301.161,08 |
| [Custo Adicional] | 1.516.363,22 |
| [Impacto Contratada-A (h)] | −727,72 |
| [Impacto EmpresaX (h)] | 2.426,88 |
| [Serviços Concluídos] | 42 |
| [Serviços Atrasados] / [Serviços no Prazo] / [Serviços Adiantados] | 28 / 8 / 6 |
| [Variação em Dias] (média, P4) | 5,12 (set/2026: 1,36) |
| [Justificativas TV] | 34 |

Por fechamento (serviços, atrasados, custo adicional):

| Fechamento | Serviços | Atrasados | Custo adicional |
|---|---:|---:|---:|
| 2026-03 | 7 | 6 | 1.010.094,75 |
| 2026-04 | 3 | 1 | 51.020,22 |
| 2026-05 | 5 | 3 | 58.308,18 |
| 2026-06 | 5 | 4 | 133.161,50 |
| 2026-07 | 3 | 1 | 54.728,66 |
| 2026-08 | 6 | 2 | 47.755,06 |
| 2026-09 | 10 | 9 | 161.294,84 |
| 2026-10 | 3 | 2 | 0,00 |

Quebras de Tanques e Vasos:

| Quebra | Grupo | Serviços | Custo previsto | Custo real | Custo adicional | Atrasados |
|---|---|---:|---:|---:|---:|---:|
| Área (`Dim_Tag[Area]`) | Digestão | 23 | 2.260.604,34 | 2.199.792,57 | 154.390,37 | 19 |
| Área (`Dim_Tag[Area]`) | Clarificação | 19 | 2.943.912,81 | 4.305.885,66 | 1.361.972,85 | 9 |
| Tipo | PPU | 37 | 5.086.178,31 | 6.387.339,38 | 1.516.363,22 | — |
| Tipo | ADICIONAL | 5 | 118.338,84 | 118.338,84 | 0,00 | — |

**Vazio esperado** (sem lançamento ou cadastro ainda; o Desktop deve mostrar em branco, não zero):
- [Tubos Trocados] e [% da Meta de Tubos];
- [Horas Trabalhadas], [Horas Disponíveis] e [Disponibilidade HJ];
- [HH Realizadas], [HH Contratadas], [Saldo HH] e [% HH Consumido];
- [PAS].

Valores cadastrados:
- [Meta de Tubos] = 1.300 com Fechamento = dez/2026 ou sem filtro: a Metas só tem o fechamento 2026-11;
- [Aviso de Dados] = vazio;
- `Dim_Periodo` = 11 fechamentos (2026-02 a 2026-12). O de hoje (29/11) já é 2026-12.

**Status da conferência no Desktop:** pendente (roteiro em `pendencias.md` › Validar no Desktop).

## Carga inicial da planilha de coleta — 29/11/2026 (fonte: cópia de 16/11/2026) — SUPERADA em 29/11/2026 pela referência do modelo (mesmos números; regras do modelo aplicadas)

Calculada com openpyxl direto na planilha de controle e conferida na `coleta/Contratada-A - Fechamento Mensal.xlsx` gerada (`coleta/gerar_planilha_coleta.py`). Medição = colunas mensais da aba Vigência; mês civil tratado como fechamento AAAA-MM (premissa).

| Contrato | Valor da OC (R$) | Medido até set/2026 (R$) | Saldo (R$) | Meses com medição |
|---|---:|---:|---:|---|
| TV-MON | 38.991.533,73 | 8.600.901,83 | 30.390.631,90 | 2026-03 a 2026-09 |
| TV-FER | 12.997.177,91 | 1.249.173,29 | 11.748.004,62 | 2026-03 a 2026-09 |
| TT-MON | 8.524.468,20 | 1.891.809,26 | 6.632.658,93 | 2026-02 a 2026-09 |
| TT-FER | 1.995.015,96 | 421.251,54 | 1.573.764,42 | 2026-02 a 2026-09 |
| HJ-MON | 27.776.825,68 | 5.717.556,31 | 22.059.269,37 | 2026-02 a 2026-09 |
| HJ-FER | 19.612.237,97 | 5.265.895,29 | 14.346.342,69 | 2026-02 a 2026-09 |
| SOI-MON | 20.151.445,50 | 4.132.157,37 | 16.019.288,13 | 2026-03 a 2026-09 |

Saldos iguais à coluna SALDO da Vigência. Tanques e Vasos (42 serviços, fechamentos 2026-03 a 2026-10): custo previsto R$ 5.204.517,15 · custo real R$ 6.505.678,22 · real − previsto R$ 1.301.161,08 · custo adicional MAX(0, real − previsto) R$ 1.516.363,22 · impacto Contratada-A −727,72 h · impacto EmpresaX 2.426,88 h. Serviços por fechamento: 03 = 7, 04 = 3, 05 = 5, 06 = 5, 07 = 3, 08 = 6, 09 = 10, 10 = 3.

**Status da conferência no Desktop:** pendente (modelo ainda não lê a planilha de coleta).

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
| 30/11/2026 | Referência de 29/11 (7 contratos) substituída pela v2: o SOI saiu do painel (pedido do usuário); total do saldo 102.769.960,06 → 86.750.671,93 (−16.019.288,13 = saldo do SOI-MON). Entrou a conferência por tag. |
| 29/11/2026 | Carga inicial (cópia de 16/11/2026) substituída pela referência do modelo PBIP: mesmos números, agora com as regras do modelo (P1–P7) e as medidas de prazo, custo e justificativas. |
