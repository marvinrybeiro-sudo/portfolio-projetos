# Regras de negócio implementadas — Gerenciamento da Rotina

> **O que é:** levantamento, em linguagem de negócio, de tudo o que o modelo Power BI **faz hoje** (filtros, metas, classificações, cálculos). É uma leitura do código, **não** uma validação do negócio: onde o código parece divergir da intenção, isso está marcado como dúvida (seção 5).
> **Levantado em:** 02/12/2026, lendo os arquivos do projeto PBIP (somente leitura; nenhum arquivo do Power BI foi alterado).
> **Siglas de caminho usadas nas citações:**
> - `SM/` = `ProjetoPbipGR/Gerenciamento da Rotina.SemanticModel/definition/`
> - `RP/` = `ProjetoPbipGR/Gerenciamento da Rotina.Report/definition/`
> - Os nomes de páginas e indicadores estão escritos como no código (inclusive erros de digitação como `NOTIFCAÇÃO` e `PRODUTIVDADE`, que precisam ser iguais para as fórmulas funcionarem).

---

## 1. Visão geral

### 1.1 A ideia do painel em uma frase
Para cada **responsável** (cadastro `dResponsavel`), o painel conta quantos registros de rotina ele fez no período (DDS, inspeções, CCFV, notificações, PARE, Tempos e Movimentos, Inova/Atitude) e compara com uma **meta por pessoa** (tabela `dIndicador`: quantidade por dia, semana ou mês), **descontando os dias justificados** (planilha de justificativas). O resultado aparece como realizado × meta, % de aderência e um ícone por pessoa (OK / JUSTIFICADO / PENDENTE / DESCONSIDERAR).

### 1.2 Domínios e indicadores

| Domínio | Indicador no painel (`dIndicador[Indicador]`) | Fonte (SharePoint) | Tabela no modelo | Como o realizado é contado | Meta (por pessoa) |
|---|---|---|---|---|---|
| HS — DDS | `DDS` | Lista do site TIMEPLAN (id `346e3ec5…`) | `DDS` | 1 linha = 1 DDS registrado (`[TotalDDS]`) | 3/semana; 12/mês |
| HS — Inspeção de Atividades | (compõe ATP/AST/Risco Crítico) | Lista do site TIMEPLAN (id `56d0a625…`) | `InspeçãodeAtividades` | 1 linha = 1 inspeção (`[InspecaoAtividade]`) | — (ver RN31) |
| HS — CCFV | `CCFV` | Arquivo `*safetyincidentselfreport*` no site PCI | `CCFV` | 1 linha = 1 verificação CCFV (`[ccfv]`) | 1/dia; 5/semana; 20/mês |
| HS — ATP | `ATP` | Lista do site TIMEPLAN (id `1500653d…`) | `ATP` | **Não conta a lista ATP**: `[ATP]` = Inspeções de Atividades + CCFV (RN31) | 1/dia; 5/semana; 20/mês |
| HS — AST | `AST` | — | — | `[InspecaoAST]` = Inspeções de Atividades + CCFV | 1/dia; 5/semana; 20/mês |
| HS — Risco Crítico | `RISCO CRÍTICO` | — | — | `[InspecaoRiscosCriticos]` = Inspeções de Atividades + CCFV | 1/dia; 5/semana; 20/mês |
| HS — Notificação de Perigo | `NOTIFCAÇÃO` | `Notificação de Perigo e PARE 3.xlsx` (Forms), site SITESEGURANCA | `notificacao/pare` | linhas com Ferramenta = "Notificação de Perigo" | 1/mês |
| HS — PARE | `PARE` | mesmo arquivo | `notificacao/pare` | linhas com Ferramenta = "Pare" | 1/mês |
| Produtividade | `TEMPOS E MOV.` | Lista "Produtividade" do site TIMEPLAN (id `4c2ae453…`) | `TMProdutividade` | 1 linha = 1 registro de Tempos e Movimentos | 1/semana; 4/mês (ver RN49) |
| Pessoas — Inova/Atitude | `Inova / Atitude` | Último arquivo `REPORT_INOVEMPRESAX_-_CADASTRO_DE_INICIATIVAS_-_*` no site PCI | `InovEmpresaX/Atitude` | 1 linha = 1 iniciativa enviada | 2/mês |
| Pessoas — Treinamento | (página própria) | Planilha(s) "*Perto*" em pasta "TREINAMENTOS", site TIMEPLAN | `Treinamento` | situação vinda da planilha (OK, Vencido, A vencer…) | — |
| Pessoas — Férias | (página própria) | `Controle de férias PC&S 2026`, site TIMEPLAN | `Ferias` | período de férias por pessoa | — |
| Justificativa de Gerenciamento | (abate meta) | `Gerenciamento da Rotina.xlsx`, site TIMEPLAN | `JustificativaGerenciamento` | célula preenchida = dia justificado | — |
| Pessoas/Responsáveis | (dimensão) | **digitado no modelo** | `dResponsavel` | — | — |
| Calendário/Feriados | (dimensão) | calculado + feriados digitados | `Dcalendario`, `Feriados` | — | — |

### 1.3 Quem é medido (cadastro `dResponsavel`, decodificado de `SM/tables/dResponsavel.tmdl`)
28 pessoas digitadas no modelo; o Power Query remove 2 por nome ("Cardim, Mauro (Contratada-C)" — que nem consta da lista — e "Falcão, Iara S"). Restam **27**:

| Área | Coordenador | Planejador | Analista | Total |
|---|---:|---:|---:|---:|
| Refinaria | 9 | 5 | 2 | 16 |
| Redução | 8 | 0 | 0 | 8 |
| Porto | 3 | 0 | 0 | 3 |
| **Total** | **20** | **5** | **2** | **27** |

- Empresa: 22 EMPRESAX, 5 Contratada-C (os 5 planejadores).
- "Visão Semanal" = SIM para 22; vazio para 5 (Lacerda, Andrade Débora, Viana, Pimentel, Brandão).

### 1.4 Páginas do relatório (`RP/pages/pages.json`)
Visíveis: **Mês** (página inicial), **HS** (`3f9a2c70…`), **PESSOAS**, **PRODUTIVDADE**. Ocultas (acessadas por botões): Semanal, Diário, HS (`e8a29647…`, cópia sem medidores), AST, ATP, RISCO CRÍTICO, DDS, NOTIFCAÇÃO, PARE, INOVA/ATITUDE, Gestão de Treinamento, Férias, Tooltip.

---

## 2. Catálogo de regras de negócio

Formato de cada regra: **regra (negócio)** · *onde vive* · lógica resumida · observações.

### 2.1 Regras transversais (valem para vários indicadores)

**RN01 — Só o ano de 2026 entra nas bases de HS e Produtividade.**
*Onde:* passo M `Linhas Filtradas` (`[Ano] = 2026`) em `SM/tables/ATP.tmdl`, `CCFV.tmdl`, `DDS.tmdl`, `InspeçãodeAtividades.tmdl`, `TMProdutividade.tmdl`, `notificacao%2Fpare.tmdl`.
Lógica: `Table.SelectRows(..., each ([Ano] = 2026))`.
Obs.: ano **cravado no código**. `InovEmpresaX/Atitude` e `Treinamento` **não** têm filtro de ano; `Ferias` depende do nome do arquivo "…2026"; `JustificativaGerenciamento` tem as 365 colunas de 2026 digitadas; `Feriados` só tem 2026. Na virada para 2027 várias consultas quebram ou ficam vazias (ver D17).

**RN02 — Cada registro é atribuído a uma pessoa pelo e-mail do autor (ou matrícula, no caso de Notificação/PARE).**
*Onde:* passos M de expansão do autor: DDS, Inspeção, TMProdutividade (`Created By` → `email`); ATP (`Author` → `email`); CCFV (`CreatedBy`); Inova (`Remetente`); Notificação/PARE (`ID1` ↔ `dResponsavel[ID]`, matrícula). Relacionamentos em `SM/relationships.tmdl`.
Obs.: quem registra é quem recebe o crédito (não há campo "responsável pela atividade" distinto do autor).

**RN03 — Só contam registros de pessoas cadastradas.**
*Onde:* filtros "inner" no M — CCFV (`[Email] <> null` após mesclar com `dResponsavel`), Inova (`[Nome] <> null`), Notificação/PARE (`[ID] <> null`). Para DDS, Inspeção, TM e Justificativa a exclusão acontece no relatório: filtro de **relatório** `dResponsavel[Nome]` NÃO em {vazio, "Camargo, Igor B"} (`RP/report.json`).
Obs.: o filtro de relatório também **exclui "Camargo, Igor B" de todo o painel**, embora ele esteja no cadastro com Função = Coordenador (D13).

**RN04 — Data que posiciona cada registro no calendário.**
*Onde:* relacionamentos com `Dcalendario[Date]` (`SM/relationships.tmdl`) e passos de renomeação no M.

| Tabela | Coluna usada como data | Origem |
|---|---|---|
| DDS | `DATA DO DDS` | campo da lista |
| InspeçãodeAtividades | `Created` | **é o campo `DATA DA INSPECAO`** renomeado |
| TMProdutividade | `Data` | campo `Data de Inicio` |
| CCFV | `DateOccurred` | data da ocorrência |
| notificacao/pare | `Data` | **`Start time` do Forms** (hora em que a pessoa abriu o formulário, lida em formato en-US). O campo "Data" do formulário é descartado. |
| InovEmpresaX/Atitude | `Data Envio` | data de envio da iniciativa |
| ATP | `Modified` (relacionamento) e `Created` (filtro de ano) | datas de sistema da lista |
| Treinamento | `Dia, Mês e Ano` | coluna da planilha |
| JustificativaGerenciamento | `Data` | cabeçalho da coluna (dd/mm/2026) |
| Ferias | — | **sem relação com o calendário** |

**RN05 — Data/hora da última atualização em horário de Brasília (UTC−3).**
*Onde:* `SM/tables/LastUpdate.tmdl`, `DateTimeZone.SwitchZone(DateTimeZone.LocalNow(), -3)`. Exibida em cartão em todas as páginas.

### 2.2 Pessoas / Responsáveis (`dResponsavel`)

**RN06 — O cadastro de responsáveis é uma tabela digitada dentro do modelo.**
*Onde:* `SM/tables/dResponsavel.tmdl` (`Json.Document(Binary.Decompress(...))`, conteúdo na seção 1.3). Colunas: Nome, Área, Função, Email, login, Visão Semanal, ID (matrícula), EMPRESA.
Passos M: remove a linha de cabeçalho repetida (`[Nome] <> "Nome"`); troca vazio por "-" em Email e login; **remove "Cardim, Mauro (Contratada-C)" e "Falcão, Iara S"**; e-mail em minúsculas.
Obs.: qualquer entrada/saída de pessoa exige editar o modelo (D14).

**RN07 — Só Coordenadores têm meta na maioria dos indicadores.**
*Onde:* medidas `HSMetaDiária`, `HSMetaSemanal` (ramo padrão), `HSMetaMensal` (variável `vPropInova`) em `SM/tables/_Medidas.tmdl`.
Lógica: `FILTER(VALUES(DResponsavel[Nome]), CALCULATE(COUNTROWS(DResponsavel), dResponsavel[Função] = "Coordenador") > 0)`.
Exceções: **Tempos e Movimentos** (meta semanal para todas as pessoas no filtro) e **Notificação/PARE** (meta = nº de linhas de `dResponsavel` no filtro, qualquer função).

**RN08 — Planejador sem justificativa e abaixo da meta aparece como "DESCONSIDERAR".**
*Onde:* `IconDia`, `IconSemanal`, `IconMensal` (`_Medidas.tmdl`). Ver RN27.

**RN09 — Filtros de pessoas por página (exclusões cravadas no relatório).**
*Onde:* `filterConfig` de cada `RP/pages/<id>/page.json` e de alguns `visual.json`.

| Página | Função | Empresa | Nomes excluídos (além de vazio) |
|---|---|---|---|
| (todas — filtro de relatório) | — | — | Camargo, Igor B |
| Mês | Coordenador, Planejador | — | Brandão, Viana |
| Semanal (matriz) | Coordenador, Planejador | — | Viana, Lacerda |
| Diário | Coordenador | — | Viana, Brandão, Lacerda, 5 planejadores Contratada-C (Cardim, Falcão) |
| DDS | Coordenador | — | Viana, Brandão, Andrade Débora, Lacerda, 5 planejadores Contratada-C (Cardim, Falcão) |
| ATP | Coordenador | — | Viana, Brandão, Lacerda, 5 planejadores Contratada-C (Cardim, Falcão) |
| AST | Coordenador | EMPRESAX | Viana, Brandão, Andrade Débora |
| RISCO CRÍTICO | Coordenador | EMPRESAX | Viana, Brandão |
| NOTIFCAÇÃO / PARE | (todas) | EMPRESAX | — (PARE também filtra `DiaUtil` = 1) |
| INOVA/ATITUDE | (todas) | EMPRESAX | medidor: 5 planejadores Contratada-C; filtra Dia da Semana ≠ sáb/dom |
| PRODUTIVDADE | Coordenador, Planejador | — | Viana, Brandão, Peixoto Davi, Siqueira Bárbara (Contratada-C), Lacerda, Andrade Débora (Cardim, Falcão) |
| HS (`3f9a2c70…`) | — | — | Lacerda, 4 planejadores Contratada-C (Moraes, Borges, Siqueira, Rezende), (Cardim, Falcão); medidores de Risco Crítico/DDS excluem Brandão, Andrade Débora, Viana |

Obs.: as listas de exclusão **diferem entre páginas** (D12). Nenhuma regra no modelo explica por que essas pessoas saem (ex.: desligamento, mudança de função).

**RN10 — "Visão Semanal" não tem efeito hoje.**
*Onde:* usada só na variável `vPropTempMov` de `HSMetaMensal`, que **não é usada no RETURN**; filtro de página "Semanal" sem condição.

### 2.3 Calendário e feriados

**RN11 — O calendário cobre o(s) ano(s) que existem na lista ATP.**
*Onde:* `SM/tables/Dcalendario.tmdl`, tabela calculada `CALENDAR(DATE(YEAR(MIN(ATP[Created])),1,1), DATE(YEAR(MAX(ATP[Created])),12,31))`.
Obs.: como a ATP é filtrada em 2026 (RN01), o calendário vai de **01/01/2026 a 31/12/2026** (365 dias). Se a lista ATP ficar vazia o calendário quebra. Registros de outros anos (Inova, Treinamento) ficam sem data no calendário.

**RN12 — Feriados considerados: 13 feriados nacionais de 2026, digitados no modelo.**
*Onde:* `SM/tables/Feriados.tmdl` (`#table` literal): 01/01, 16/02 e 17/02 (Carnaval), 03/04, 21/04, 01/05, 04/06 (Corpus Christi), 07/09, 12/10, 02/11, 15/11, 20/11, 25/12.
Obs.: não há feriados estaduais/municipais nem pontos facultativos; ano fixo.

**RN13 — "Dia útil" = segunda a sexta… e também qualquer feriado.**
*Onde:* coluna calculada `Dcalendario[DiaUtil]`:
```dax
IF( WEEKDAY(Dcalendario[Date],2) <= 5 || NOT(ISBLANK(Dcalendario[Feriado])), 1, 0 )
```
Obs.: do jeito que está escrito, **feriado conta como dia útil** (o `||` = "ou"). Resultado 2026: **262 dias úteis** (261 dias de seg–sex + 15/11, domingo). Se a intenção for "seg–sex e não feriado", seriam **249** (D01). Por mês (código → intenção presumida): jan 22→21, fev 20→18, mar 22→22, abr 22→20, mai 21→20, jun 22→21, jul 23→23, ago 21→21, set 22→21, out 22→21, nov 22→19, dez 23→22.

**RN14 — Semana do mês começa na segunda-feira; S1 vai do dia 1 até o primeiro domingo.**
*Onde:* `Dcalendario[Semana do Mês]` ("S1"…"S6"); a mesma conta está repetida em `NºSemanaDoMes` (número), `SemanaDoMes` (texto), `AnoMes_SemanaMes`, `Mes_SemanaMes`, `Ordem_MesSemana`.
Lógica: `INT((DAY(Data) + WEEKDAY(PrimeiroDoMes,2) − 1 − 1) / 7) + 1`.
Obs.: semanas partidas (início/fim de mês) contam como uma semana inteira nas metas semanais (RN22). Em 2026, março, agosto e novembro têm 6 semanas; os demais, 5 (63 "semanas do mês" no ano). Os rótulos "S1…S6" não carregam o mês: se mais de um mês estiver selecionado, "S1" de janeiro e "S1" de fevereiro viram um único item (D07).

**RN15 — Outras colunas de calendário.** `Ano`, `Nome do Mês` (abreviado, ordenado por `MesNo`), `Dia`, `Dia da Semana` (abreviado), `Dia da Semana No` (`WEEKDAY` padrão, domingo = 1), `Feriado` (= data do feriado, via relacionamento), `Mes Ano`, `Até a Data de Hoje` (`Date <= TODAY()`, só recalcula na atualização; não usada no relatório). `Nome do Mês` não tem o ano — supõe um único ano.

**RN16 — Data/hora automática do Power BI está ligada.** `SM/model.tmdl`: `__PBI_TimeIntelligenceEnabled = 1`; existem 7 tabelas `LocalDateTable_*` e 1 `DateTableTemplate_*`. `Dcalendario` não está marcada como tabela de datas.

### 2.4 Metas por indicador (`dIndicador`)

**RN17 — Tabela de metas digitada no modelo.**
*Onde:* `SM/tables/dIndicador.tmdl` (`Json.Document(Binary.Decompress(...))`, decodificada abaixo). O passo M divide `Peso` por 100.

| Grupo | Indicador | Categoria (cadência) | Diário | Semanal | Mensal | Peso |
|---|---|---|---:|---:|---:|---:|
| HS | DDS | Semanal | — | 3 | 12 | 10% |
| HS | ATP | Diário | 1 | 5 | 20 | 10% |
| HS | AST | Diário | 1 | 5 | 20 | 10% |
| HS | RISCO CRÍTICO | Diário | 1 | 5 | 20 | 10% |
| PRODUTIVIDADE | TEMPOS E MOV. | Semanal | — | 1 | 4 | 10% |
| PESSOAS | Inova / Atitude | Mensal | — | — | 2 | 10% |
| HS | NOTIFCAÇÃO | Mensal | — | — | 1 | 10% |
| HS | PARE | Mensal | — | — | 1 | 10% |
| HS | CCFV | Diário | 1 | 5 | 20 | 10% |

Obs.: a tabela é **desconectada** (sem relacionamento); as medidas leem o indicador com `SELECTEDVALUE(dIndicador[Indicador])`. Os pesos somam 90% (9 × 10%) e são todos iguais. A página "Diário" mostra só `Categoria = "Diário"`.

### 2.5 Justificativa de Gerenciamento

**RN18 — Dia justificado = célula preenchida na grade pessoa × dia.**
*Onde:* `SM/tables/JustificativaGerenciamento.tmdl`. Lê o arquivo `Gerenciamento da Rotina.xlsx` (primeiro objeto da pasta de trabalho, `{0}`), remove a coluna 1, promove cabeçalhos (Área, Função, Email + 365 colunas 01/01/2026…31/12/2026) e **despivota** (`Table.UnpivotOtherColumns`): cada célula não vazia vira uma linha (Email, Data, Valor = texto da justificativa).
Obs.: qualquer texto conta como justificativa (não há lista de motivos válidos). Dias de fim de semana/feriado também podem ser justificados e são contados em algumas metas (D05). As colunas de data estão digitadas uma a uma no código.

**RN19 — A justificativa reduz a meta (proporcionalmente ao período).**
*Onde:* `HSMetaDiária`, `HSMetaSemanal`, `HSMetaMensal`, `HSProporcao`.
- Diária: o dia justificado sai da contagem de dias da pessoa.
- Semanal: meta × (dias da semana − justificativas na semana) / dias da semana.
- Mensal: meta × (dias úteis do mês − justificativas no mês) / dias úteis do mês.
Detalhes em RN21–RN24.

**RN20 — Tooltip de justificativa.** Página "Tooltip": `Data Inicio` = menor data justificada, `Data Fim` = maior, e o texto (`Valor`). Medida-legenda `Comments`: "✅ OK → Realizou no período / ⚠️ Justificado → Possui justificativa cadastrada / 🔴 Pendente → Sem realização e sem justificativa" (não cita "DESCONSIDERAR").

### 2.6 Como o "realizado vs. meta" é calculado

**RN21 — Meta diária (`HSMetaDiária`).**
Para cada Coordenador no filtro: (nº de datas do calendário no filtro − datas justificadas dele) × soma de `dIndicador[Diário]` dos indicadores no filtro.
```dax
SUMX( FILTER(VALUES(DResponsavel[Nome]), <é Coordenador>),
      COUNTROWS(EXCEPT(VALUES(Dcalendario[Date]), <datas justificadas da pessoa>)) * SUM(dIndicador[Diário]) )
```
Obs.: conta **todos os dias do calendário**, inclusive sábados, domingos e feriados (não usa `DiaUtil`; os filtros "Dia da Semana"/"DiaUtil" das páginas Diário e Mês estão sem condição). Sem indicador selecionado, soma 1+1+1+1 = **4 por dia** (ATP, AST, Risco Crítico, CCFV).

**RN22 — Meta semanal (`HSMetaSemanal`).**
`SUM(dIndicador[Semanal])` × Σ pessoas Σ semanas-do-mês no filtro de (dias da semana − justificativas)/dias da semana.
- `TEMPOS E MOV.`: todas as pessoas no filtro.
- `NOTIFCAÇÃO` e `PARE`: `COUNTROWS(dResponsavel)` (1 por pessoa, sem justificativa).
- demais: só Coordenadores.
Obs.: "dias da semana" = dias de calendário (não úteis); semana partida vale 1 semana inteira; justificativas são contadas por linha (não por data distinta).

**RN23 — Meta mensal (`HSMetaMensal`).**
- `Inova / Atitude`, `DDS`, `CCFV`, `ATP`, `AST`, `RISCO CRÍTICO`: `SUM(dIndicador[Mensal])` × Σ Coordenadores Σ meses de (dias úteis − justificativas)/dias úteis.
- `TEMPOS E MOV.`: devolve a **meta semanal** (`[HSMetaSemanal]`) — ou seja, 1 por semana-do-mês (5 ou 6/mês), não os 4/mês da tabela.
- `NOTIFCAÇÃO`, `PARE`: `COUNTROWS(dResponsavel)` — 1 por pessoa **independentemente de quantos meses** estão no filtro.
- sem indicador selecionado: devolve a meta **diária** (`[HSMetaDiária]`).
Obs.: as variáveis `vPropCoord`, `vPropTempMov` e `vPropGeral` são calculadas e não usadas. "Dias úteis" segue RN13 (feriado conta).

**RN24 — Meta mensal alternativa (`HSMensal` / `HSProporcao`).**
`HSMensal` = Σ pessoas (todas no filtro, qualquer função) `HSProporcao` × `SUM(dIndicador[Mensal])`, onde `HSProporcao` = (dias de calendário − datas justificadas distintas) / dias de calendário.
Obs.: é a "meta" exibida nos cartões/gráficos das páginas Diário, Semanal, DDS, NOTIFCAÇÃO e PARE, enquanto os medidores dessas páginas usam `HSMetaMensal`/`HSMetaSemanal`/`HSMetaDiária` (D03).

**RN25 — Meta dinâmica (semana × mês).**
*Onde:* `Meta Dinâmica` e `Variação Dinâmica`. Se o usuário selecionou **menos semanas do mês do que as existentes**, usa a meta/variação **semanal**; senão, a **mensal**. Usada na página Mês.

**RN26 — Realizado por indicador (`HSRealizado`).**
`SWITCH` sobre o indicador selecionado: AST → `[InspecaoAST]`; DDS → `[TotalDDS]`; ATP → `[ATP]`; RISCO CRÍTICO → `[InspecaoRiscosCriticos]`; TEMPOS E MOV. → `[TemposeMovimentos]`; NOTIFCAÇÃO → `[InspecaoNOTIFICACAO]`; PARE → `[InspecaoPARE]`; CCFV → `[ccfv]`; Inova / Atitude → `[InoEmpresaX]`.
**Sem indicador selecionado** (totais/subtotais): `[InspecaoAST] + [InspecaoAtividade] + [ATP] + [InspecaoRiscosCriticos] + [TotalDDS] + [TemposeMovimentos]` = **4 × Inspeções + 3 × CCFV + DDS + TM** (D02).

**RN27 — Ícone de situação por pessoa/período.**

| Medida | Ordem de teste | Usada em |
|---|---|---|
| `IconDia` | 1) tem justificativa → JUSTIFICADO; 2) realizado ≥ `HSMetaDiária` → OK; 3) Planejador sem justificativa → DESCONSIDERAR; 4) PENDENTE | Diário |
| `IconSemanal` | igual, com `HSMetaSemanal` | Semanal, DDS, PRODUTIVDADE |
| `IconMensal` | **1) realizado ≥ `Meta Dinâmica` → OK**; 2) justificativa → JUSTIFICADO; 3) Planejador → DESCONSIDERAR; 4) PENDENTE | Mês, AST, ATP, RISCO CRÍTICO, NOTIFCAÇÃO, PARE, INOVA/ATITUDE |

Ícones no relatório: OK = círculo verde, PENDENTE = círculo vermelho, JUSTIFICADO = sinal amarelo; DESCONSIDERAR não tem ícone. Obs.: "JUSTIFICADO" vale com **qualquer** justificativa no período (1 dia justificado num mês já marca o mês todo), e a precedência difere entre Mensal e Dia/Semana (D06).

**RN28 — Percentuais de aderência.**

| Medida | Fórmula | Teto 100%? |
|---|---|---|
| `%HSDiário` | `DIVIDE(HSRealizado, HSMetaDiária, 0)` | não |
| `%HSSemanal` | `DIVIDE(HSRealizado, HSMetaSemanal, 0)` | não |
| `%HSMês` | `HSRealizado / HSMetaMensal` (divisão simples) | não |
| `%Aderencia Indicador` | `MIN(DIVIDE(HSRealizado, HSMetaMensal), 1)` | sim |
| `%Aderencia Ponderada` | média ponderada por `Peso` do `%Aderencia Indicador` de cada indicador | sim (por indicador) |
| `%Aderencia Indicador 2` | `HSRealizado2 / Meta Dinâmica` | não |
| `%AderenciaNOTIFICAO` | média por pessoa de Notificações ÷ (nº de meses) | não |
| `%AderenciaPARE` | média por pessoa de PARE ÷ (nº de meses), **limitada a 100% no total** | sim (na média) |

**RN29 — Variação (falta/sobra).** `VariaçãoMensal` = realizado − meta; `VariaçãoDiario` e `VariaçãoSemanal` = **meta − realizado** (sinal invertido, D08).

**RN30 — Cores e faixas.**
- Medidas de cor: `CorHSDiário`/`CorHSSemanal`/`CorHSMensal` = verde `#1E9137` se realizado ≥ meta, senão vermelho `#C22525`; `CorProd` (não usada) `#5CCD63`/`#C22525`.
- Medidores (formatação no relatório): escala até **120%**, alvo **100%**; verde `#1E930C` se ≥ 100%, vermelho `#D64550` se abaixo. Medidores da página PESSOAS e Treinamento: escala 0–100%, sem cor condicional.

### 2.7 HS — DDS, Inspeção, CCFV, ATP/AST/Risco Crítico, Notificação, PARE

**RN31 — ATP, AST e Risco Crítico são a mesma conta: Inspeções de Atividades + CCFV.**
*Onde:* `_Medidas.tmdl`: `ATP = [InspecaoAtividade]+[ccfv]+0`; `InspecaoAST = [InspecaoAtividade]+[ccfv]+0`; `InspecaoRiscosCriticos = [InspecaoAtividade]+[ccfv]+0`.
Obs.: a lista ATP (`ATP`) é carregada mas **não entra em nenhuma medida**; as colunas `OPORTUNIDADE CPT`, `OPORTUNIDADE ATP` e `RISCO CRÍTICO IDENTIFICADO` da Inspeção também não são usadas para separar os indicadores (D02, pergunta P1).

**RN32 — DDS = cada item da lista DDS em 2026.** `TotalDDS = COUNTROWS(DDS)+0`. Sem filtro de tema/tarefa.

**RN33 — Inspeção de Atividades = cada item da lista em 2026** (data = `DATA DA INSPECAO`). `InspecaoAtividade = COUNTROWS('InspeçãodeAtividades')`.

**RN34 — CCFV = linhas do relatório "safety incident self report" com tipo CCFV.**
*Onde:* `SM/tables/CCFV.tmdl`: arquivo cujo nome contém `safetyincidentselfreport` (pega o **primeiro** encontrado, `{0}`); remove colunas 1, 5, 8, 9; filtra `Event Report Type = "CCFV - Critical Control Field Verification"`; `CreatedBy` em minúsculas e mesclado com o cadastro; ano 2026. Medida `ccfv = COUNTROWS(CCFV)`.

**RN35 — Lista ATP: padronização do nome do aprovador (tabela `CheckAtpNome`).**
*Onde:* `SM/expressions.tmdl` (`CheckAtpNome` e `CheckAtpNome (2)`, idênticas, decodificadas) + passo `Consultas Mescladas` de `ATP.tmdl`: se o aprovador digitado está na tabela, troca pelo nome padronizado ("Sobrenome, Nome"); senão mantém.

| Aprovador digitado | Nome padronizado |
|---|---|
| Sérgio A.B. Valadares | Valadares, Sérgio A.B. |
| Heitor Mendonça | Mendonça, Heitor P |
| Rodolfo Rezende | (quebra de linha) + "Rezende, Rodolfo P" |
| Murilo C. F. Fontes | *(vazio)* |
| Wagner Galvão | Galvão, Wagner D |
| Gustavo Queiroz | Queiroz, Gustavo |
| Paula Teles | Teles, Paula L |
| Mendonça, Tatiane F | Mendonça, Tatiane F |
| Vitor Siqueira | Siqueira, Vitor D |
| Igor Camargo | Camargo, Igor B |
| Simone Fontes | Fontes, Simone |
| Luana Andrade | Andrade, Luana C |
| Rui Prates | Prates, Rui d |
| Rui Marçal | *(vazio)* |
| Caio N. Andrade | Andrade, Caio N. |
| Otávio Borges | Borges, Otávio R |
| Valter Sobrinho | Valter Sobrinho |
| Regina Andrade | Andrade, Regina d |

Obs.: como a regra só mantém o original quando o resultado é `null`, os mapeamentos para vazio **apagam** o aprovador (Murilo, Rui Marçal); "Rodolfo Rezende" ganha uma quebra de linha; "Valter Sobrinho" não bate com o cadastro ("Sobrinho, Valter M"). Sem efeito nos números hoje, porque a ATP não é usada em medidas (D02).

**RN36 — Notificação de Perigo e PARE vêm do mesmo formulário (Forms).**
*Onde:* `SM/tables/notificacao%2Fpare.tmdl`: arquivo `Notificação de Perigo e PARE 3.xlsx`, tabela `OfficeForms.Table`; data = `Start time` (RN04); mantém ID1 (matrícula), Nome, Contratada, Data, Perigo de Fatalidade, Ferramenta; 2026; só matrículas do cadastro.
Medidas: `InspecaoNOTIFICACAO` = linhas com `Ferramenta = "Notificação de Perigo"`; `InspecaoPARE` = linhas com `Ferramenta = "Pare"`.
Padronização de contratada: "CONTRATADA-I"→"CONTRATADA-I", "CONTRATADA-J"→"CONTRATADA-J", **"CONTRATADA-D"→"CONTRATADA-D"**, "CONTRATADA-G"→"CONTRATADA-G", "CONTRATADA-H"→"CONTRATADA-H", depois apara espaços e caracteres invisíveis.

**RN37 — Meta de Notificação/PARE = 1 por pessoa por mês.**
`MetaNotificao/Pare = DISTINCTCOUNT(Dcalendario[Nome do Mês]) * COUNTROWS(dResponsavel)` (número cravado no código, independente de `dIndicador`). Aderência por pessoa ver RN28.

### 2.8 Produtividade (Tempos e Movimentos)

**RN38 — Realizado = cada registro da lista "Produtividade" em 2026**, pela `Data de Inicio`. `TemposeMovimentos = COUNTROWS(TMProdutividade)+0`.

**RN39 — Meta de Tempos e Movimentos tem três versões.** Semanal: 1 por pessoa por semana-do-mês (todas as funções, RN22). Mensal (`HSMetaMensal`): igual à semanal (5–6/mês). Legada `MetaTM`: `DISTINCTCOUNT(Nome do Mês) × 4 × pessoas` (4 cravado; não usada). `dIndicador` diz 4/mês (D04). A página PRODUTIVDADE mostra Coordenadores e Planejadores.

### 2.9 Pessoas — Inova/Atitude

**RN40 — Iniciativas válidas.**
*Onde:* `SM/tables/InovEmpresaX%2FAtitude.tmdl`: pega o arquivo `REPORT_INOVEMPRESAX_-_CADASTRO_DE_INICIATIVAS_-_*` **mais recente** (por data de criação); aba `Sheet1`; ignora a linha "Formulário"; **exclui Status "Cancelado" e "Rascunho"**; só remetentes do cadastro (mescla por e-mail **antes** de passar o e-mail para minúsculas). Medida `InoEmpresaX = COUNTROWS('InovEmpresaX/Atitude')+0`.

**RN41 — Ideia implementada** = `Iniciativa já implementada? = "Sim"` (`Ideia Implementada`; só usada no parâmetro de campos `ParametrosPessoas`, que não está em nenhum visual).

**RN42 — Meta Inova.** Mensal: 2 por Coordenador por mês, proporcional aos dias úteis não justificados (RN23). Legada `%InovEmpresaX`: real ÷ (dias úteis × pessoas × **2**) — ou seja, 2 **por dia útil** (aparece só no painel de filtros, sem condição).

### 2.10 Pessoas — Treinamento

**RN43 — Base de treinamentos = colaboradores de 3 gestores.**
*Onde:* `SM/tables/Treinamento.tmdl`: todos os arquivos em pasta com "TREINAMENTOS" no caminho e "Perto" no nome, aba `Export`; mantém só `Gestor` ∈ {"Monteiro, Fabrício Augusto Moraes", "Arruda, Celina R.S.", "Rezende, Rodolfo Fontes"} (cravado).

**RN44 — Situação do treinamento vem pronta da planilha.** Valores contados: "OK", "Vencido", "A Vencer 7 dias", "A Vencer 30 dias", "A Vencer 60 dias", "A Vencer 90 dias" (medidas `OK`, `Vencidos`, `A Vencer …`). O modelo não calcula prazo.

**RN45 — % Treinamento = OK ÷ Vencidos; 100% se não houver vencidos.**
`%Treinamento = COALESCE(DIVIDE([OK], [Vencidos]), 1)`. Obs.: não é "OK ÷ total" — pode passar de 100% e ignora os "A vencer" (D09).

**RN46 — Quantidade de pessoas treinadas** = nº de linhas (pessoa × treinamento), não pessoas distintas (`Qtde Pessoas Treinadas = COUNTROWS('Treinamento')`).

**RN47 — Alertas na matriz de treinamento** (formatação no relatório): Vencidos > 0 → círculo vermelho; A vencer 7 dias > 0 → círculo amarelo; 30 e 60 dias > 0 → sinal amarelo; 90 dias > 0 → cor `#D64550`.

### 2.11 Pessoas — Férias

**RN48 — Base de férias.** *Onde:* `SM/tables/Ferias.tmdl`: arquivo `Controle de férias PC&S 2026` na pasta `.../Base de Dados/CONTROLE DE FERIAS/` (caminho fixo), aba "Férias"; datas/dias inválidos viram vazio; nome em "Maiúsculas Iniciais".

**RN49 — Férias "Concluido" = já terminou e não está com Status "Marcar".**
Coluna `Ferias[Status 2] = IF(TODAY() > Ferias[Fim] && Ferias[Status] <> "Marcar", "Concluido", "Pendente")`. Obs.: `TODAY()` em coluna só muda na atualização; férias sem data de fim ficam "Pendente".

**RN50 — % Férias = férias concluídas ÷ total de linhas** (`%Ferias`). Rótulo do Gantt: `Rotulo` = "d/mmm - d/mmm".
Obs.: `Ferias` não tem relação com calendário nem com responsáveis — **os filtros de período e de Área não mudam o % Férias** (D10).

**RN51 — % Pessoas (não usado)** = média simples de `%Ferias` e `%InovEmpresaX`.

### 2.12 Tabelas digitadas e auxiliares (resumo)

| Tabela | Onde | O que representa |
|---|---|---|
| `dResponsavel` | `SM/tables/dResponsavel.tmdl` | cadastro de 28 pessoas (27 após filtros) — seção 1.3 |
| `dIndicador` | `SM/tables/dIndicador.tmdl` | metas por indicador e cadência + peso — RN17 |
| `CheckAtpNome` / `CheckAtpNome (2)` | `SM/expressions.tmdl` | de-para do nome do aprovador da ATP — RN35 (duplicadas; só a (2) é usada) |
| `_Medidas_` | `SM/expressions.tmdl` | consulta vazia (sobra; não carregada) |
| `Feriados` | `SM/tables/Feriados.tmdl` | 13 feriados nacionais de 2026 — RN12 |
| `_IndicadoresHS` | parâmetro de campos | ATP, DDS, AST, Riscos Críticos, Insp. Atividade, Tempos e Mov., InovEmpresaX/Atitude (só no painel de filtros) |
| `_IndicadoresProdutividade` | parâmetro de campos | Tempos e Movimentos (não usado) |
| `ParametrosPessoas` | parâmetro de campos | InovEmpresaX / Ideias Implementadas (não usado) |
| `LastUpdate` | M | data/hora da atualização (RN05) |

---

## 3. Catálogo das medidas

Uso no relatório (varredura de `RP/pages/**/visual.json` e `page.json`): **V** = em visual; **C** = só em cor/formatação condicional; **F** = só no painel de filtros, sem condição; **I** = só usada por outra medida; **—** = não usada.

### 3.1 Contagens (realizado)

| Medida | Pasta | O que mede | Regra | Depende de | Uso |
|---|---|---|---|---|---|
| `TotalDDS` | _HS | DDS realizados | `COUNTROWS(DDS)+0` | DDS | I |
| `InspecaoAtividade` | _HS | Inspeções de atividade | `COUNTROWS(InspeçãodeAtividades)` | Inspeção | I |
| `ccfv` | _CCFV | Verificações CCFV | `COUNTROWS(CCFV)` | CCFV | I |
| `ATP` | _HS | "ATP" | Inspeções + CCFV | InspecaoAtividade, ccfv | I |
| `InspecaoAST` | _HS | "AST" | Inspeções + CCFV | idem | I |
| `InspecaoRiscosCriticos` | _HS | "Risco Crítico" | Inspeções + CCFV | idem | I |
| `InspecaoNOTIFICACAO` | _Notificacao | Notificações de perigo | linhas com Ferramenta = "Notificação de Perigo" | notificacao/pare | V |
| `InspecaoPARE` | _Pare | PARE | linhas com Ferramenta = "Pare" | notificacao/pare | V |
| `TemposeMovimentos` | _Produtividade | Registros de T&M | `COUNTROWS(TMProdutividade)+0` | TMProdutividade | I |
| `InoEmpresaX` | _Pessoas | Iniciativas Inova/Atitude | `COUNTROWS(InovEmpresaX/Atitude)+0` | Inova | I |
| `Ideia Implementada` | _Pessoas | Iniciativas implementadas | Inova com "Sim" | InoEmpresaX | — (só parâmetro não usado) |
| `InspecoesCanteiros` | _HS | Inspeções de canteiro | `COUNTROWS('InspeçãoCanteiro')` | **tabela inexistente** | — (medida quebrada) |
| `HSRealizado` | _HS | Realizado do indicador selecionado | `SWITCH` (RN26) | 9 contagens + dIndicador | V |
| `HSRealizado2` | _HS | Soma de tudo | soma das 10 contagens (com duplicidade) | contagens | I |

### 3.2 Metas, variação e aderência (rotina)

| Medida | Pasta | O que mede | Regra | Depende de | Uso |
|---|---|---|---|---|---|
| `HSMetaDiária` | _IndicadorDiario | Meta diária | RN21 | dResponsavel, Dcalendario, Justificativa, dIndicador[Diário] | V |
| `HSMetaSemanal` | _IndicadorSemanal | Meta semanal | RN22 | idem + dIndicador[Semanal] | V |
| `HSMetaMensal` | _IndicadorMensal | Meta mensal | RN23 | idem + dIndicador[Mensal], HSMetaSemanal, HSMetaDiária | V |
| `HSProporcao` | _IndicadorMensal | Fração do período não justificada | (dias − justificados)/dias | Dcalendario, Justificativa | I |
| `HSMensal` | _IndicadorMensal | Meta mensal alternativa | RN24 | HSProporcao, dIndicador[Mensal] | V |
| `Meta Dinâmica` | (raiz) | Meta semanal ou mensal conforme seleção | RN25 | HSMetaSemanal, HSMetaMensal | V |
| `Variação Dinâmica` | (raiz) | Variação semanal ou mensal | RN25 | VariaçãoSemanal, VariaçãoMensal | V |
| `VariaçãoDiario` | _IndicadorDiario | Falta para a meta | meta − realizado | — | V |
| `VariaçãoSemanal` | _IndicadorSemanal | Falta para a meta | meta − realizado | — | V |
| `VariaçãoMensal` | _IndicadorMensal | Diferença | realizado − meta | — | V |
| `%HSDiário` | _IndicadorDiario | Aderência diária | RN28 | HSRealizado, HSMetaDiária | V |
| `%HSSemanal` | _IndicadorSemanal | Aderência semanal | RN28 | HSRealizado, HSMetaSemanal | V |
| `%HSMês` | _IndicadorMensal | Aderência mensal | RN28 | HSRealizado, HSMetaMensal | V |
| `%Aderencia Indicador` | _IndicadorMensal | Aderência com teto 100% | RN28 | idem | V |
| `%Aderencia Ponderada` | _IndicadorMensal | Média ponderada pelos pesos | RN28 | dIndicador[Peso] | C (cor do medidor da página Mês) |
| `%Aderencia Indicador 2` | (raiz) | Aderência geral | HSRealizado2 / Meta Dinâmica | — | V (medidor da página Mês) |
| `%HSDiário2` | _IndicadorDiario | (nome sugere %, devolve o realizado) | `RETURN vTotal` | — | — |
| `MetaNotificao/Pare` | _Notificacao | Meta Notificação/PARE | meses × pessoas | Dcalendario, dResponsavel | V |
| `%AderenciaNOTIFICAO` | _Notificacao | Aderência Notificação | média por pessoa | — | V |
| `%AderenciaNOTIFICAO_Total` | _Notificacao | Média por Nome da anterior | `AVERAGEX(VALUES(Nome), …)` | — | — |
| `%AderenciaPARE` | _Pare | Aderência PARE | média por pessoa, teto 100% | — | V |
| `IconDia` / `IconSemanal` / `IconMensal` | por cadência | Situação | RN27 | metas, Justificativa, Função | C |
| `CorHSDiário` / `CorHSSemanal` / `CorHSMensal` | por cadência | Cor | RN30 | metas | C |
| `TituloHS` | _HS | Nome do indicador | `SELECTEDVALUE(dIndicador[Indicador])` | — | — |
| `check` | (raiz) | TEMPOS E MOV. e Área = Refinaria | teste lógico | — | F |

### 3.3 Medidas legadas da primeira versão (meta = dias úteis × pessoas)

| Medida | Regra | Uso |
|---|---|---|
| `%DDS`, `%ATP`, `%AST`, `%RiscosCriticos`, `%ATIVIDADE` | real ÷ (dias úteis × nº de pessoas), divisão simples | — |
| `Meta` | nº de dias úteis | — |
| `%TemposMovimentos`, `MetaTM` | meta = meses × **4** × pessoas | — |
| `CorProd` | verde se T&M ≥ MetaTM | — |
| `%InovEmpresaX` | real ÷ (dias úteis × pessoas × **2**) | F |
| `%Pessoas` | média de %Ferias e %InovEmpresaX | — |
| `DiasTrabalhados` | dias do período por pessoa (calcula justificados mas não usa) | — |
| `Meta de Hora Extra` (pasta _CCFV) | constante **0** | — |
| `All`, `Min`, `Max` (_Calendario) | nº de dias; menor e maior data do filtro | Min/Max: V (cartões de período) |

### 3.4 Pessoas

| Medida | O que mede | Regra | Uso |
|---|---|---|---|
| `%Ferias` | Férias concluídas | Concluido ÷ total (RN50) | V |
| `Qtde Pessoas Treinadas` | Linhas de treinamento | `COUNTROWS` | V |
| `OK`, `Vencidos`, `A Vencer 7/30/60/90 dias` | Treinamentos por situação | contagem por `Situação` | V |
| `%Treinamento` | "Aderência" de treinamento | OK ÷ Vencidos, 100% se não há vencidos | V |

### 3.5 Tabela `JustificativaGerenciamento`

| Medida | Regra | Uso |
|---|---|---|
| `Data Inicio` / `Data Fim` | menor / maior data justificada no contexto | V (tooltip) |
| `Justificativas Texto` | concatena `Valor` com `ALL(JustificativaGerenciamento)` — junta as justificativas de **todos** | — |
| `Comments` | texto-legenda fixo dos ícones | V |

---

## 4. Relacionamentos (`SM/relationships.tmdl`)

Todos **ativos**; nenhum `USERELATIONSHIP` nas medidas. Sem indicação contrária no TMDL, o padrão é muitos→um, filtro em direção única (da dimensão para a tabela de fatos).

| De (muitos) | Para (um) | Cardinalidade | Direção | Implicação para os números |
|---|---|---|---|---|
| DDS[email] | dResponsavel[Email] | N:1 | única | DDS filtrado por pessoa/Área/Função |
| InspeçãodeAtividades[email] | dResponsavel[Email] | N:1 | única | idem para Inspeção (e, por tabela, ATP/AST/Risco Crítico) |
| TMProdutividade[email] | dResponsavel[Email] | N:1 | única | idem T&M |
| CCFV[Email] | dResponsavel[Email] | N:1 | única | idem CCFV |
| InovEmpresaX/Atitude[Remetente] | dResponsavel[Email] | N:1 | única | idem Inova |
| JustificativaGerenciamento[Email] | dResponsavel[Email] | N:1 | única | justificativa vale para a pessoa do e-mail |
| notificacao/pare[ID] | dResponsavel[ID] | N:1 | única | ligação por **matrícula** |
| DDS[DATA DO DDS] | Dcalendario[Date] | N:1 | única | período |
| InspeçãodeAtividades[Created] | Dcalendario[Date] | N:1 | única | período (data da inspeção) |
| TMProdutividade[Data] | Dcalendario[Date] | N:1 | única | período |
| CCFV[DateOccurred] | Dcalendario[Date] | N:1 | única | período |
| InovEmpresaX/Atitude[Data Envio] | Dcalendario[Date] | N:1 | única | período |
| JustificativaGerenciamento[Data] | Dcalendario[Date] | N:1 | única | período |
| notificacao/pare[Data] | Dcalendario[Date] | N:1 | única | período = abertura do formulário |
| ATP[Modified] | Dcalendario[Date] | N:1 | única | ATP filtrada pela data de **modificação** (sem efeito em medidas hoje) |
| Treinamento[Dia, Mês e Ano] | Dcalendario[Date] | N:1 | única | período filtra treinamentos por essa data; datas fora de 2026 ficam sem calendário |
| Feriados[Data] | Dcalendario[Date] | **1:1** | **ambas** | alimenta `Dcalendario[Feriado]`; bidirecional sem motivo escrito |
| ATP[Created], Ferias[Início], Ferias[Fim], Treinamento[Realização], LastUpdate, Dcalendario[Date], Dcalendario[Feriado] | `LocalDateTable_*` | N:1 | única | tabelas automáticas de data/hora (RN16) |

**O que isso implica:**
- **ATP, Treinamento e Férias não têm ligação com `dResponsavel`**: os segmentadores de Área/Nome/Função e os filtros de página por pessoa **não** filtram essas tabelas (o segmentador "Área" das páginas Férias e Gestão de Treinamento não tem efeito).
- **Férias não tem ligação com `Dcalendario`**: Ano/Mês/Semana/Dia não mudam o `%Ferias`.
- `dIndicador` e os parâmetros de campos são **desconectados** — o indicador é lido por `SELECTEDVALUE` nas medidas.
- Registros cujo e-mail/matrícula não está no cadastro caem no item "vazio" de `dResponsavel` e são removidos pelo filtro de relatório (RN03).

---

## 5. Inconsistências e dúvidas a confirmar com o negócio

Cada item: o que o código faz · por que preocupa · pergunta (com recomendação).

**D01 — Feriado conta como dia útil.** `Dcalendario[DiaUtil]` usa "seg–sex **ou** feriado" (RN13): 262 dias úteis em 2026 em vez de 249. Afeta `HSMetaMensal` (denominador da proporção), o filtro da página PARE e as medidas legadas. *Pergunta:* dia útil = seg–sex **exceto** feriados? *Recomendação:* sim, trocar para `WEEKDAY(...,2) <= 5 && ISBLANK(Feriado)`.

**D02 — ATP, AST e Risco Crítico mostram o mesmo número (Inspeções + CCFV), e a lista ATP não é contada.** (RN31) Na página Mês aparecem como três indicadores, e o total sem indicador soma 4 × Inspeções + 3 × CCFV (RN26). *Pergunta:* qual é a fonte de cada um? Hipóteses a confirmar: ATP = lista ATP; AST = Inspeções; Risco Crítico = Inspeções com `RISCO CRÍTICO IDENTIFICADO` preenchido; CCFV à parte. *Recomendação:* definir uma fonte por indicador e nunca somar indicadores que compartilham registros.

**D03 — Duas "metas mensais" diferentes na mesma página.** `HSMetaMensal` (dias úteis, só Coordenadores) alimenta os medidores; `HSMensal` (dias corridos, todas as funções) aparece nos cartões/gráficos das páginas Diário, Semanal, DDS, NOTIFCAÇÃO e PARE. *Pergunta:* qual é a meta oficial? *Recomendação:* uma só medida de meta mensal (Artigo IV).

**D04 — Metas por cadência não são coerentes entre si.**
- Diária conta **todos os dias** (inclusive fins de semana) — 1/dia ≈ 30/mês; mensal = 20; semanal = 5 × 5–6 semanas = 25–30.
- T&M: tabela diz 4/mês; `HSMetaMensal` usa a semanal (5–6/mês); a legada usava 4.
- Inova: tabela 2/mês; legada `%InovEmpresaX` usa 2 por dia útil.
- Notificação/PARE: 1/mês cravado em `MetaNotificao/Pare` e em `HSMetaMensal` (que não multiplica pelo nº de meses).
*Pergunta:* confirmar a meta de cada indicador por cadência e se a meta diária vale só para dias úteis. *Recomendação:* meta diária e semanal sobre dias úteis; mensal = valor da `dIndicador` × meses × proporção.

**D05 — Justificativa em fim de semana/feriado reduz a meta mensal.** Numerador da proporção conta todas as justificativas; denominador só dias úteis (pode até dar meta negativa se houver muitas). Semanal conta linhas (não datas distintas). *Pergunta:* justificativa só vale em dia útil? *Recomendação:* contar só datas úteis distintas.

**D06 — Ícone mensal × diário/semanal com precedência diferente.** No mensal, "OK" vence "JUSTIFICADO"; no diário/semanal, "JUSTIFICADO" vence "OK". Além disso, 1 dia justificado marca o mês todo como JUSTIFICADO, e "DESCONSIDERAR" não tem ícone nem legenda. *Pergunta:* qual a ordem desejada e quando um período é "justificado"? *Recomendação:* OK primeiro em todos; JUSTIFICADO só se a meta proporcional (já descontada) não foi atingida.

**D07 — "Semana do mês" sem mês.** Com mais de um mês selecionado, as semanas S1…S6 se fundem e a meta semanal e a `Meta Dinâmica` ficam erradas; semanas partidas contam como semana inteira. *Pergunta:* a semana de gestão é a semana ISO (seg–dom, cruzando meses) ou a semana dentro do mês? *Recomendação:* chave de semana com ano+mês (já existe `AnoMes_SemanaMes`) e meta semanal proporcional aos dias úteis da semana.

**D08 — Sinal da variação invertido.** Diário/Semanal = meta − realizado; Mensal = realizado − meta; `Variação Dinâmica` alterna entre os dois sinais na página Mês. *Recomendação:* padronizar (ex.: realizado − meta, negativo = falta).

**D09 — % Treinamento = OK ÷ Vencidos.** Pode passar de 100% e vale 100% quando não há vencidos. *Pergunta:* a regra é OK ÷ total (ou (total − vencidos) ÷ total)? E "pessoas treinadas" é linhas ou pessoas distintas?

**D10 — Férias, Treinamento e ATP não respondem aos filtros de pessoa/período.** (seção 4) *Pergunta:* devem responder? Treinamento usa 3 gestores cravados (RN43) em vez do cadastro.

**D11 — Medidores com rótulo e medida trocados (relatório).** Página HS (`3f9a2c70…`): os três medidores do topo têm o título "INSPEÇÃO DE RISCOS CRÍTICOS" e o filtro `RISCO CRÍTICO`, embora fiquem acima dos botões Risco Crítico, AST e ATP; mostram `%HSDiário` mas a cor segue `%HSMês`. O medidor "PARTICIPAÇÃO EM DDS" mostra `%HSSemanal` com cor por `%HSMês`. O medidor da página Mês mostra `%Aderencia Indicador 2` com cor por `%Aderencia Ponderada`. Página NOTIFCAÇÃO: regra de vermelho escrita como "< 0" (nunca dispara). *Observação:* correção é do especialista de relatório, após decisão.

**D12 — Listas de exclusão de pessoas diferentes por página.** (RN09) Ex.: Andrade Débora sai de DDS/AST mas entra em ATP e Mês; Brandão sai do Mês mas fica na matriz Semanal; os planejadores Contratada-C saem de Diário/DDS/ATP mas entram em Mês e Semanal; Peixoto Davi só sai da Produtividade. A soma das páginas não bate com a página Mês. *Pergunta:* qual é a regra (função? data de entrada? afastamento?). *Recomendação:* coluna "Participa da rotina" (e data de início/fim) no cadastro, em vez de nomes nos filtros.

**D13 — "Camargo, Igor B" excluído de todo o relatório** (filtro de relatório) e "Falcão, Iara S" removida no M. *Pergunta:* desligados? Se sim, registrar data de saída para manter o histórico.

**D14 — Cadastro de responsáveis, metas e de-para digitados dentro do modelo.** Toda mudança exige editar o PBIP. *Recomendação:* planilha de cadastro no SharePoint com trava de colunas obrigatórias.

**D15 — Data de Notificação/PARE = hora de abertura do Forms**, não a data informada da ocorrência. *Pergunta:* qual data deve contar?

**D16 — `Ano` de análise e calendário dependem da lista ATP**, que não é usada em nenhum indicador. *Recomendação:* calendário dinâmico a partir das datas de todos os fatos (ou ano parametrizado).

**D17 — Ano 2026 cravado em vários pontos** (RN01, Feriados, 365 colunas da Justificativa, nome do arquivo de férias). Em janeiro/2027 a Justificativa quebra (cabeçalhos mudam) e as bases ficam vazias. *Pergunta:* o painel deve mostrar histórico de mais de um ano?

**D18 — Escolha de arquivo frágil.** CCFV e Justificativa pegam o **primeiro** arquivo que bate com o nome no site inteiro (`{0}`, ordem não garantida); Treinamento e Notificação/PARE juntam **todos** os arquivos que batem (duplicaria linhas se houver cópia). Inova ordena pelo mais recente (correto). Todas usam `SharePoint.Files` do site inteiro (lento; ver skill power-query-sharepoint). Nenhuma tem trava de colunas obrigatórias.

**D19 — Mescla de Inova sensível a maiúsculas.** O e-mail do remetente só é passado para minúsculas **depois** da mescla com o cadastro (que está em minúsculas) — remetente com maiúscula é descartado sem aviso.

**D20 — `CheckAtpNome` com valores vazios e quebra de linha** (RN35) e consulta duplicada (`CheckAtpNome` e `CheckAtpNome (2)`).

**D21 — Pesos da aderência ponderada.** 9 indicadores × 10% = 90%, todos iguais; a ponderada vira média simples. *Pergunta:* há pesos diferentes por indicador?

**D22 — Totais e subtotais por Grupo.** Sem indicador único no contexto, `HSRealizado` soma 6 medidas (inclui T&M dentro do grupo HS) e a meta vira a diária (4/dia). Subtotais da matriz da página Mês não representam a soma das linhas.

**D23 — Medidas sem uso ou quebradas** (candidatas a remoção após confirmação): `InspecoesCanteiros` (tabela inexistente), `%DDS`, `%ATP`, `%AST`, `%RiscosCriticos`, `%ATIVIDADE`, `Meta`, `%TemposMovimentos`, `MetaTM`, `CorProd`, `%Pessoas`, `%InovEmpresaX` (só no painel de filtros), `%HSDiário2`, `DiasTrabalhados`, `%AderenciaNOTIFICAO_Total`, `Meta de Hora Extra`, `TituloHS`, `All`, `Justificativas Texto`, `check` (só no painel de filtros), `Ideia Implementada` e os parâmetros `_IndicadoresProdutividade`, `ParametrosPessoas` (e `_IndicadoresHS`, só no painel de filtros). Variáveis não usadas em `HSMetaMensal`.

**D24 — Aderência de Notificação sem teto e de PARE com teto só na média.** Uma pessoa com 5 PARE compensa outras 4 com zero antes do teto. *Pergunta:* teto de 100% por pessoa (recomendado) ou nenhum?

**D25 — "Feriados" bidirecional 1:1** e data/hora automática ligada (7 tabelas ocultas). Não altera números hoje; é custo e risco de ambiguidade.

---

### Referências cruzadas
- Regras para teste automatizado: `qualidade/regras/regras.md` (ainda não preenchido com estas regras).
- Modelo e catálogo: `templates/data-model-tmpl.md` e `templates/measures-catalog-tmpl.md` (ainda em branco — preencher após as decisões da seção 5).
