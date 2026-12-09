# Dashboard Brief — Controle de Andaimes (EMPRESAX)

> Fase 1 (Discovery) — **RASCUNHO de 03/12/2026**, montado a partir da leitura das planilhas (somente leitura, `openpyxl` `read_only`/`data_only`, valores em cache do último salvamento). O REF. 2026 estava aberto no Excel: o que não foi salvo não aparece aqui.
> Tudo marcado **A CONFIRMAR** depende do usuário. Nenhum KPI, meta ou regra abaixo está aprovado (Artigo VIII). Hipóteses estão rotuladas como **H#**.
> **Escopo definido pelo usuário (03/12/2026):** só as tabelas Excel `Financeira_Refinaria` (aba FINANCEIRA REFINARIA, B6:BT8108, arquivo REF. 2026) e `Financeira_Redução` (aba FINANCEIRA REDUÇÃO, B6:BG606, arquivo REDUÇÃO - Novembro). A aba FINANCEIRA FIXO - RECOBRANÇA e as demais abas estão **fora do escopo**.
> Pedido literal do usuário: *"quero ter uma visão analítica dos meses, vamos ver quais colunas são importantes uma a uma"*. Pauta coluna a coluna: `discovery/pauta-colunas.md`.

## 1. Entendimento do domínio (hipóteses a validar)

| # | Hipótese | Evidência na planilha | Grau |
|---|---|---|---|
| H1 | **REFINARIA × REDUÇÃO são as duas plantas da EMPRESAX** (Refinaria de alumina e Redução/smelter), não tipos de cobrança. Cada planta tem seu arquivo/aba de medição. | Áreas da REFINARIA: Precipitação, Clarificação, Digestão, Calcinação, Utilidades, Porto…; da REDUÇÃO: ABC, Eletrodos/Ânodos, Lingotamento, Sistema de Força, Alucoque… Sem área em comum. | forte |
| H2 | **PORTO** é uma diretoria dentro do arquivo da Refinaria (coluna DIRETORIA = `SE(ÁREA="PORTO";"PORTO";"REFINARIA")`). | Fórmula da coluna DIRETORIA. | forte |
| H3 | **TIPO DE SERVIÇO** = natureza do serviço: MONTAGEM (montagem nova; o preço do contrato é "Montagem/Desmontagem", ou seja, a desmontagem já está incluída), RECOBRANÇA (permanência > 30 dias), ANDAIME FIXO (andaime montado antes do contrato), AJUSTE, HH / HH EMERGÊNCIA (homem-hora), DESMONTAGEM (só na Redução). | Domínios observados. | média |
| H4 | **CLASSIFICAÇÃO** = linha do contrato que define o **PREÇO (R$/ml)**: HORA NORMAL 10,00 · HORA EXTRA 14,50 · NOTURNO 11,20 · NOTURNO EX 16,80 · RECOBRANÇA 8,00 · FIXO 4,60 (linha 30 "andaimes fixos montados antes da vigência"). HH e SPOT não seguem a regra. | Combinação TIPO × CLASSIFICAÇÃO × PREÇO; fórmula do PREÇO (`SE(CLASSIFICAÇÃO="RECOBRANÇA";8;SE(…="FIXO";4,60;…`). | forte |
| H5 | **VALOR (R$) = METRAGEM (ml) × PREÇO (R$/ml)**; **METRAGEM = Σ (quantidade de peças × comprimento equivalente)** (SOMARPRODUTO da linha 5 com as colunas de peças). "Metro linear" é metro de tubo/peça, não altura. | Fórmulas das colunas O/P/Q (Refinaria) e Q/R/S (Redução). | forte |
| H6 | **SPOT e HH são valor fechado digitado**: a metragem é "de mentira" (calculada de trás para frente, ex.: R$ 65.849 ÷ 10,00 = 10.786,1 ml) ou 0/1. Somar metragem com SPOT/HH distorce a produção física. | Linha SPOT de jan/26 com 10.786,1 ml; HH sem preço e com VALOR digitado; 26 linhas na Refinaria em que VALOR ≠ METRAGEM × PREÇO. | forte |
| H7 | **FECHAMENTO = mês de medição/faturamento** (sempre dia 1). O ciclo parece ser **21 do mês anterior a 20 do mês** (fórmula quebrada na linha 1 da Refinaria: `SE(DIA(x)=1; DATA(ANO;MÊS-1;21)…)` e `DATA(ANO;MÊS;20)`); ~45 % das montagens têm DATA INÍCIO no mês anterior ao FECHAMENTO. | Linha 1 da aba FINANCEIRA REFINARIA; distribuição DATA INÍCIO × FECHAMENTO. | média |
| H8 | **RECOBRANÇA e ANDAIME FIXO são relançados todo mês** enquanto o andaime está montado: a mesma TAG/WO/DATA INÍCIO aparece em vários FECHAMENTOS (78 andaimes da Refinaria aparecem nos 11 meses). Logo, o arquivo **guarda o histórico mensal do que foi cobrado** — mas não o histórico de status (montado/desmontado). | Repetição de chaves por mês. | forte |
| H10 | **Não há meta de faturamento nas duas tabelas do escopo.** (Existe um 296.000 digitado numa aba fora do escopo, sem dizer se é mensal ou de qual planta — não usar sem o usuário confirmar.) | — | A CONFIRMAR |
| H11 | **PPU** e **PER.NOTURNO EX** não existem nas duas tabelas do escopo (só em abas auxiliares fora do escopo). | Domínios observados. | forte |

**Glossário provisório:** WO = ordem de trabalho do sistema de manutenção da EMPRESAX; TAG = equipamento/local de instalação; N° OS = número da ordem de serviço da contratada (formulários OS das abas de impressão); ID PROJETO = número do projeto do andaime (provável software de projeto da contratada — A CONFIRMAR); CTCS = ? (aparece na aba Planilha2 como conferência de ML por encarregado — A CONFIRMAR).

## 2. Pergunta(s) de Negócio

**Que decisão este dashboard apoia?** — **A CONFIRMAR** (pergunta nº 1 ao usuário).
Recomendação para validar: *"Acompanhar mês a mês quanto se fatura de andaime por planta, tipo de cobrança e área, para (a) conferir a medição antes de aprovar e (b) atacar o custo de permanência — andaimes que ficam montados e geram recobrança mês após mês."*

**O que a pessoa faz diferente depois de olhar?** — A CONFIRMAR. Candidatos: cobrar das áreas a liberação para desmontagem de andaimes antigos; contestar lançamentos atípicos antes do fechamento; replanejar o volume de montagem com a contratada; prestar contas da meta.

**Perguntas candidatas da visão mensal** (cada uma vira visual só se o usuário confirmar):

| # | Pergunta | Colunas-fonte | Fonte permite? |
|---|---|---|---|
| P1 | Quanto foi medido/faturado em cada mês, e como evolui? | FECHAMENTO, VALOR | Sim |
| P2 | Quanto disso é montagem nova × recobrança × fixo × HH/SPOT? | TIPO DE SERVIÇO, CLASSIFICAÇÃO | Sim (com padronização) |
| P3 | Quanto de cada planta/diretoria (Refinaria, Porto, Redução)? | arquivo/aba de origem, DIRETORIA | Sim (DIRETORIA recalculada no Power Query) |
| P4 | Quais áreas e solicitantes mais consomem andaime (R$ e ml)? | ÁREA, SOLICITANTE | Sim (com mapa de nomes de área) |
| P5 | Quantos metros lineares foram montados no mês (produção física), em hora normal × extra × noturno? | METRAGEM, CLASSIFICAÇÃO | Sim, excluindo SPOT/HH |
| P6 | Quantos andaimes estão em recobrança/fixo no mês, há quanto tempo, e quais são os mais antigos/caros? | TAG, WO, DATA INÍCIO, FECHAMENTO | Parcial: só vê quem foi **cobrado**; não há status/desmontagem na Refinaria |
| P7 | Faturamento × meta (R$ e %) | VALOR + meta | **Não** até a meta ser definida (H10) |
| P8 | Produtividade por encarregado/efetivo | — | **Não**: as duas tabelas não têm ENCARREGADO nem EFETIVO |
| P9 | Recobranças prestes a vencer (andaimes perto de 30 dias) | DATA INÍCIO | **Não** confiável: não há status nem data de desmontagem |
| P10 | Que mix de tipo de andaime (torre, bancada, passarela…) é montado? | TIPO DE ANDAIME | Sim (com padronização) |

## 3. Público-Alvo — A CONFIRMAR

| Perfil | Quantidade | Nível de detalhe necessário |
|---|---|---|
| Gestor/fiscal do contrato de andaimes (EMPRESAX) — provável usuário principal | A CONFIRMAR | Mês, planta, tipo de cobrança, área; exceções |
| Gerências das áreas (Refinaria, Porto, Redução) | A CONFIRMAR | Sua área: R$, ml, andaimes em permanência |
| Medição/planejamento da contratada | A CONFIRMAR | Linha a linha para conferência |

## 4. Cadência

- Consulta: **mensal** (no fechamento da medição) — proposta; confirmar se há uso semanal (a aba antiga tinha SEMANA).
- Atualização: mensal após o fechamento (dia 20?) — A CONFIRMAR. Hoje: planilhas preenchidas manualmente (por quem? A CONFIRMAR).

## 5. KPIs candidatos (nenhum aprovado)

| KPI | Pergunta | Fórmula em português | Escopo | Unidade | Fonte | Dono | Meta |
|---|---|---|---|---|---|---|---|
| Valor medido do mês | P1 | Soma de VALOR (R$) das linhas do FECHAMENTO | Refinaria + Redução (A CONFIRMAR se soma) | R$ | VALOR, FECHAMENTO | A CONFIRMAR | sem meta na fonte (H10) |
| Valor por tipo de cobrança | P2 | Soma de VALOR por grupo (Montagem / Recobrança / Fixo / HH-SPOT / Ajuste) | idem | R$ e % | TIPO DE SERVIÇO, CLASSIFICAÇÃO | A CONFIRMAR | sem meta |
| Metros lineares montados | P5 | Soma de METRAGEM das linhas MONTAGEM (+ AJUSTE? + DESMONTAGEM?) **sem SPOT/HH** | idem | ml | METRAGEM, TIPO, CLASSIFICAÇÃO | A CONFIRMAR | sem meta |
| % em hora extra/noturno | P5 | ml (ou R$) em HORA EXTRA + NOTURNO + NOTURNO EX ÷ ml montados | montagem | % | CLASSIFICAÇÃO | A CONFIRMAR | sem meta |
| Andaimes em permanência no mês | P6 | Contagem distinta de andaimes (chave A CONFIRMAR: TAG+WO+DATA INÍCIO?) com RECOBRANÇA ou FIXO no FECHAMENTO | idem | nº | TAG, WO, DATA INÍCIO | A CONFIRMAR | sem meta |
| Custo de permanência | P6 | VALOR de RECOBRANÇA + FIXO ÷ VALOR total | idem | % | idem | A CONFIRMAR | sem meta |
| Idade média em permanência | P6 | Média de (FECHAMENTO − DATA INÍCIO) das linhas de recobrança | idem | dias | idem | A CONFIRMAR | sem meta |

## 6. Fontes de Dados

| Fonte | Aba / tabela | Linhas úteis (cache) | Período FECHAMENTO | Tipo | Acesso |
|---|---|---|---|---|---|
| `db_box/PLANILHA FINANCEIRA ANDAIME REF. 2026.xlsm` | FINANCEIRA REFINARIA (`Financeira_Refinaria`, B6:BT8108) | 2.925 | jan–nov/2026 | Excel local (cópia) | cópia local; oficial A CONFIRMAR |
| idem | LINHAS CONTRATO (30 linhas, preço por ml/hora/viagem) | 30 | — | idem | fora do escopo; os preços já vêm em cada linha (PREÇO) — usar como dimensão só se o usuário quiser — A CONFIRMAR |
| idem | VALIDAÇÃO DE DADOS (domínios) | — | — | idem | fora do escopo; só consulta para montar o de/para — A CONFIRMAR |
| `db_box/PLANILHA FINANCEIRA ANDAIME REDUÇÃO - 2026 - Novembro.xlsm` | FINANCEIRA REDUÇÃO (`Financeira_Redução`, B6:BG606) | 565 | jan–nov/2026 (acumulado no ano, apesar de "Novembro" no nome) | idem | idem |

Valores em cache (só para orientar; **não** são referência validada): Refinaria jan–nov soma 5.138.226,19; por mês entre ~1,0 e ~1,67 milhão. Redução jan–nov soma 461.022,32; por mês entre ~34 mil e ~47 mil. Detalhe por mês × tipo foi calculado no scratchpad e deve virar a primeira referência da skill `validacao-numeros` depois que as regras forem aprovadas.

**Regras de fonte:** qual arquivo é oficial e onde ficará (SharePoint/OneDrive) — A CONFIRMAR. Decisão do usuário: só `Financeira_Refinaria` e `Financeira_Redução`, empilhadas numa fato única com coluna **Origem** (mapa de colunas em `pauta-colunas.md`, seção D — A CONFIRMAR).

**O que a fonte não permite (fatos):**
1. **Não há status nem data de desmontagem** na Refinaria e na Redução → não dá para dizer "quantos andaimes estão montados hoje", só "quantos foram cobrados por permanência no mês". Andaime montado há < 30 dias e ainda não recobrado não aparece no estoque.
2. **Sem ENCARREGADO, EFETIVO, HORAS, PRODUTIVIDADE** nas duas tabelas → produtividade fora desta versão.
3. **Sem meta** nas tabelas: precisa ser informada pelo usuário (valor, mensal ou anual, por planta), se existir.
4. **SPOT e HH** não têm metragem real → não entram em ml.
5. Linhas sobrescritas/corrigidas depois do fechamento não deixam rastro (não há data de lançamento nem versão). Se o mês fechado for editado, o número do BI muda sem aviso → recomendação: snapshot mensal (skill `qualidade-dados-fontes`).
6. Não há DATA DE LANÇAMENTO por linha, nem identificador único de linha (nenhuma coluna é chave única — ver pauta).

**Problemas de qualidade encontrados (amostra — o relatório completo é do perfilador):**
- FECHAMENTO: 100 % preenchido nas duas tabelas (bom).
- DIRETORIA vazia em 932 linhas da Refinaria (ago–nov quase inteiro): fórmula não propagada → recalcular no Power Query.
- ÁREA com variações: `porto`/`PORTO`; "ELETRODOS CHUMBAMENTO DE ANODOS" × "…CHUMBAMENTOS…"; "ELETRODOS MPR/ MANUTENÇÃO" × "…MPR/MANUTENÇÃO"; "ALMOXERIFADO".
- TIPO DE SERVIÇO: "MONTAGEM " com espaço; 6 linhas sem tipo (HH). TIPO DE ANDAIME: "RODIZIO"/"RODÍZIO", vazio, "MONTAGEM" (valor de outro campo).
- CLASSIFICAÇÃO na Redução usa "HR NORMAL/HR EXTRA", na Refinaria "HORA NORMAL/HORA EXTRA".
- WO: 395 "N/A", "ATIVIDADE PLANTÃO"/"ATIVIDADE PLATÃO", espaços; 7 numéricos.
- DATA FIM: 1.704 de 2.925 como **texto** (dd/mm/aaaa) na Refinaria; HORA INÍCIO/FIM mistura texto e hora.
- DATA INÍCIO de 2012 a 2026 (fixos antigos); 674 linhas com 26/05/2017.
- RECOBRANÇA com menos de 30 dias entre DATA INÍCIO e FECHAMENTO: 262 linhas na Refinaria (mín. −5 dias), 43 na Redução → regra dos 30 dias precisa ser confirmada.
- Linhas idênticas no mesmo mês (mesmo FECHAMENTO, TAG, WO, tipo, metragem, início): 39 grupos/182 linhas excedentes na Refinaria (ex.: uma TAG 12× em jan/26), 11 na Redução — podem ser andaimes distintos no mesmo equipamento ou duplicidade: **A CONFIRMAR**.
- Atípicos: SPOT de R$ 65.849 em jan/26 (10.786 ml fictícios); AJUSTE de R$ 39.572,79 em set/26 (6.482 ml em HORA NORMAL) — conferir; DIAS DE MONTAGEM mínimo −12.192.
- MONTAGEM com CLASSIFICAÇÃO RECOBRANÇA (2 na Refinaria, 19 na Redução) → preço 8 em vez de 10,00: erro ou regra?
- REF tem DIRETORIA/QUANTIDADE DE TUBOS/DIAS DE MONTAGEM e RED não; RED tem ID PROJETO e N° OS e REF não.
- Cabeçalhos das colunas de peças estão corrompidos/deslocados ("14", "26", "32", "0,52"; na Redução "Coluna1" = peça de 0,5 m e todos os rótulos seguintes estão uma coluna à direita). O comprimento verdadeiro está na linha 5.

## 7. Segmentação / Segurança (RLS)

A CONFIRMAR. Recomendação: **RLS não necessária nesta versão** se o público for a fiscalização do contrato; se cada gerência só puder ver a sua área, RLS por DIRETORIA/ÁREA (exige tabela área → e-mail). Há nomes de pessoas (SOLICITANTE) — dado interno, não sai do tenant.

## 8. Volume

Refinaria ~2,9 mil linhas/11 meses (~720/mês); Redução ~565 linhas/11 meses. Ordem de 4 mil linhas/ano → Import sem restrição. Atenção: a aba da Redução declara ~1 milhão de linhas (intervalo usado inflado) e as tabelas têm linhas vazias no fim (REF até 8108 com dados até 7911; RED até 606 com dados até 571) → ler pela **tabela** e filtrar FECHAMENTO não nulo.

## 9. Restrições

- Prazo: A CONFIRMAR.
- Licenciamento: Pro / PPU / Premium — A CONFIRMAR com a TI.
- Tenant: política de visuais AppSource (Deneb) — A CONFIRMAR com a TI.
- Arquivos .xlsm com macros e o REF. 2026 aberto em edição: o Power BI deve ler uma cópia publicada no SharePoint, nunca o arquivo em uso.
- Fora desta versão: aba FIXO - RECOBRANÇA e demais abas (decisão do usuário); produtividade por encarregado; status de desmontagem; histórico anterior a 2026.

## 10. Divisão do trabalho (após aprovação do brief)

**especialista-dados** (etapas 2–3):
1. Consultas M das tabelas `Financeira_Refinaria` e `Financeira_Redução` lendo pela tabela; renomear para o mapa comum (pauta, seção D) e empilhar numa fato `Lancamentos` com coluna **Origem**; só colunas aprovadas; tipos corretos (DATA FIM texto → data).
2. Normalizações: TRIM/maiúsculas; mapa de ÁREA (tabela de/para); CLASSIFICAÇÃO "HR"→"HORA"; TIPO DE SERVIÇO/ANDAIME padronizados; DIRETORIA recalculada.
3. Coluna "Grupo de cobrança" (Montagem / Recobrança / Fixo / HH-SPOT / Ajuste / Desmontagem) e flag "Metragem física" (exclui SPOT/HH) — regras do usuário.
4. Dimensões: Calendário (mês de FECHAMENTO), Área/Diretoria/Origem, Classificação (preço), Tipo de andaime; tabela de Meta só se o usuário fornecer.
5. Medidas candidatas da seção 5 no `measures-catalog`; réplica Python (`qualidade/reconcilia.py`) e primeira referência no `CLAUDE.md`.
6. Snapshot/drift mensal (`qualidade/config.json`) para detectar mês fechado editado.

**especialista-relatorio** (etapas 4–5, só depois do protótipo HTML aprovado):
1. Protótipo da página "Visão mensal": KPI do mês (valor, Δ mês anterior, meta se houver), barras mensais empilhadas por grupo de cobrança, ml montados por mês, top áreas, andaimes em permanência por faixa de idade.
2. Página de detalhe/drill-through (linha a linha para conferência da medição).
3. Rodapé com data de corte e fonte.

---
**Status:** Rascunho (Discovery em andamento) — falta: decisão, público, KPIs com dono, meta, fonte oficial, RLS.
**Aprovado por:** —
