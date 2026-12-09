# Pauta coluna a coluna — Controle de Andaimes (Discovery, 03/12/2026)

> **Escopo (definido pelo usuário em 03/12/2026):** só as duas tabelas Excel de lançamento:
> - **REF** = tabela `Financeira_Refinaria` — aba FINANCEIRA REFINARIA, `B6:BT8108`, arquivo `PLANILHA FINANCEIRA ANDAIME REF. 2026.xlsm` — 2.925 linhas preenchidas (até a linha 7911), FECHAMENTO jan–nov/2026.
> - **RED** = tabela `Financeira_Redução` — aba FINANCEIRA REDUÇÃO, `B6:BG606`, arquivo `PLANILHA FINANCEIRA ANDAIME REDUÇÃO - 2026 - Novembro.xlsm` — 565 linhas preenchidas (até a linha 571), FECHAMENTO jan–nov/2026.
> As demais abas ficam fora (a FIXO - RECOBRANÇA inclusive).
>
> Conduzir **uma coluna por vez**, na ordem abaixo (mais importantes para a visão mensal primeiro). A sugestão é só recomendação; a decisão é do usuário.
> **Presença:** Ambas / Só REF / Só RED. **Coluna na fato única:** nome proposto para empilhar as duas tabelas numa fato `Lancamentos` com a coluna nova **Origem = "Refinaria" | "Redução"** — sugestão, **A CONFIRMAR**.
> **Sugestão:** Dimensão · Medida (soma/contagem) · Detalhe (só na página de conferência/dica) · Descartar · Dúvida.
> Os fatos vêm da leitura em cache das planilhas (último salvamento); nada aqui é número validado.

## A. Núcleo da visão mensal

| # | Coluna (REF / RED) | Presença | Coluna na fato única (A CONFIRMAR) | O que parece ser | Fatos observados | Para qual pergunta mensal | Sugestão | PERGUNTA ao usuário |
|---|---|---|---|---|---|---|---|---|
| 1 | **FECHAMENTO** / FECHAMENTO | Ambas | `Fechamento` (data, dia 1) → Calendário | Mês de medição/faturamento | 100 % preenchida nas duas; 11 meses; 606–809 linhas/mês na REF, 42–71 na RED. Indício de ciclo 21→20 (fórmula quebrada na linha 1 da aba REF). | Eixo de tempo de tudo | **Dimensão** | "FECHAMENTO é o mês em que a linha foi **medida/faturada**? O ciclo vai do dia 21 do mês anterior ao dia 20? Um mês já fechado ainda pode ser editado?" |
| 2 | **VALOR (R$)** / VALOR (R$) | Ambas | `Valor` | METRAGEM × PREÇO (fórmula); em HH/SPOT é digitado | REF jan–nov 13,89 mi (cache); RED 1,25 mi. 26 linhas REF com VALOR ≠ ml × preço (HH, SPOT…), 1 na RED. 30 linhas HH da REF sem preço (R$ 26 mil). | Faturamento do mês, por tipo, planta, área | **Medida** (soma) | "O VALOR é o que vai na **medição aprovada/nota** ou é o lançamento antes da conferência? Glosa é abatida aqui ou fora?" |
| 3 | **TIPO DE SERVIÇO** / TIPO DE SERVIÇO | Ambas (domínios diferentes) | `TipoServico` (+ coluna derivada `GrupoCobranca`) | Natureza do serviço | REF: RECOBRANÇA 1.484 · MONTAGEM 915 (+1 "MONTAGEM " com espaço) · ANDAIME FIXO 463 · AJUSTE 114 · HH EMERGÊNCIA 29 · HH 21 · vazio 6. RED: RECOBRANÇA 264 · MONTAGEM 256 · ANDAIME FIXO 33 · **DESMONTAGEM 12 (só na RED)**. | Mix de cobrança no mês | **Dimensão** → agrupar | "Estes grupos servem para a visão mensal: Montagem · Recobrança · Fixo · HH/Emergência · Ajuste · Desmontagem? Por que DESMONTAGEM só aparece na Redução — na Refinaria ela já está no preço da montagem (linha 'Montagem/Desmontagem')?" |
| 4 | **CLASSIFICAÇÃO** / CLASSIFICAÇÃO | Ambas (grafias diferentes) | `Classificacao` (padronizar "HR …" → "HORA …") → liga à Linha de contrato | Linha do contrato que define o PREÇO | REF: RECOBRANÇA 1.484 · HORA NORMAL 865 · FIXO 464 · HORA EXTRA 239 · HH NORMAL AUT 30 · NOTURNO 18 · NOTURNO EX 9 · SPOT 5. RED: RECOBRANÇA 283 · HR NORMAL 241 · FIXO 33 · HR EXTRA 8. MONTAGEM classificada como RECOBRANÇA (preço 8 em vez de 10,00): 2 na REF, 19 na RED. | Normal × extra × noturno; conferência de preço | **Dimensão** | "CLASSIFICAÇÃO é a linha do contrato que paga a linha? MONTAGEM com classificação RECOBRANÇA é erro ou regra? O que é **SPOT** (valor fechado fora da tabela de ml?) e **HH NORMAL AUT**?" |
| 5 | **METRAGEM (ml)** / METRAGEM (ml) | Ambas | `Metragem` (+ flag `MetragemFisica`) | Metro linear = Σ (peças × comprimento) (fórmula) | REF 1,196 mi ml (cache), mas inclui ml fictícios: SPOT jan/26 = 10.786 ml (R$ 66 mil ÷ 10,00); AJUSTE set/26 = 6.482 ml (R$ 40 mil). HH com 0 ou 1 ml. RED 42.442 ml, máx. 834. | Produção física do mês | **Medida**, só com a flag "metragem física" (sem SPOT/HH) | "Para 'metros montados no mês' contamos só MONTAGEM (e AJUSTE/DESMONTAGEM?) e **excluímos** SPOT e HH? Os 6.482 ml do AJUSTE de set/26 estão certos?" |
| 6 | **ÁREA** / ÁREA | Ambas (sem nenhum valor em comum) | `Area` → tabela de/para Área → Diretoria | Área requisitante | REF 14 valores (Precipitação 2.759, Porto 1.212, Clarificação 1.162, Digestão 860…; "porto" minúsculo 4). RED 17 valores (ABC 293, Eletrodos…) com grafias duplicadas ("CHUMBAMENTO/CHUMBAMENTOS DE ANODOS", "MPR/ MANUTENÇÃO" × "MPR/MANUTENÇÃO"). | Quem consome andaime | **Dimensão** (com de/para) | "Quem mantém a lista oficial de áreas? Podemos unificar as grafias numa tabela de/para que você aprova? Precisa de um nível acima da área (gerência/diretoria)?" |
| 7 | — / *(nova)* **Origem** | Não existe; criada no Power Query | `Origem` = "Refinaria" (tabela REF) / "Redução" (tabela RED) | Planta/negócio de origem da linha | Nenhuma ÁREA se repete entre as tabelas → hipótese: Refinaria (alumina) e Redução (smelter) da EMPRESAX | Faturamento por planta | **Dimensão** | "Refinaria e Redução são **contratos/medições separados que se somam** no faturamento do mês, ou o mesmo contrato? Pode haver a mesma linha nas duas?" |
| 8 | **DIRETORIA** / — | **Só REF** | `Diretoria` — **recalcular** no Power Query a partir de ÁREA + Origem (RED = "REDUÇÃO"?) | Fórmula: ÁREA = "PORTO" → PORTO, senão REFINARIA | Vazia em 932 linhas da REF (ago–nov quase inteiros: fórmula não propagou). "ASSET INTEGRITY PORTO" cai ora em REFINARIA (33), ora em PORTO (6). | Refinaria × Porto × Redução | **Dimensão** (calculada, não lida) | "A divisão que importa é Refinaria × Porto × Redução? 'ASSET INTEGRITY PORTO' é Porto? Há outras áreas do Porto?" |
| 9 | **DATA INICIO** / DATA INICIO | Ambas | `DataInicio` (+ derivada `IdadeNoFechamento` = FECHAMENTO − DATA INICIO) | Data da montagem | REF 2.649 datas + 744 textos; de 2012 a nov/26 (674 linhas com 26/05/2017). RED 561 datas + 4 textos; 2023–2026. Recobrança: idade mediana 224 dias (REF) / 117 (RED); 262 recobranças REF e 43 RED com < 30 dias (mín. −5). | Há quanto tempo o andaime está montado (faixas de idade) | **Atributo** (gera faixa de idade) | "Na RECOBRANÇA, DATA INICIO é a data da montagem original? Se sim, por que há recobrança com menos de 30 dias? A regra é 1 recobrança a cada 30 dias montado?" |

## B. Identificação do andaime (chave)

| # | Coluna (REF / RED) | Presença | Coluna na fato única | O que parece ser | Fatos | Pergunta mensal | Sugestão | PERGUNTA |
|---|---|---|---|---|---|---|---|---|
| 10 | **Tag** / **TAG** | Ambas (nome difere na caixa) | `Tag` (TRIM) | Equipamento/local do andaime | REF 603 distintos, 17 vazios, espaços no fim; RED 203. A mesma TAG aparece várias vezes no mesmo mês (ex.: 12 linhas iguais em jan/26 na REF). | Quais andaimes estão em permanência | **Detalhe** (+ parte da chave) | "Uma TAG pode ter mais de um andaime ao mesmo tempo? O que identifica **um andaime** ao longo dos meses: TAG + WO + DATA INICIO? N° OS? ID PROJETO?" |
| 11 | **WO** / WO | Ambas | `WO` (TRIM; "N/A"/vazio → flag `SemWO`) | Ordem de trabalho da EMPRESAX | REF 830 distintos; 395 "N/A", 145 "ATIVIDADE PLANTÃO/PLATÃO", 7 numéricos sem o prefixo "WO". RED 33 "N/A", 40 vazios. | % de serviço sem WO no mês | **Detalhe** + flag | "Serviço sem WO é algo que você quer **acompanhar por mês**? 'ATIVIDADE PLANTÃO' é categoria válida?" |
| 12 | — / **N° OS** | **Só RED** | `NumOS` (nulo na REF) | Nº da ordem de serviço da contratada | 259 distintos em 565 linhas (repete nas recobranças) | Chave de conferência | **Detalhe** | "N° OS identifica o andaime ou o serviço? Por que a Refinaria não tem N° OS?" |
| 13 | — / **ID PROJETO** | **Só RED** | `IdProjeto` (nulo na REF) | Nº do projeto do andaime | 268 distintos, 33 zeros, 39 vazios | Chave de conferência | **Dúvida** | "De onde vem o ID PROJETO? É a melhor chave do andaime? Vai passar a existir na Refinaria?" |

## C. Atributos descritivos

| # | Coluna (REF / RED) | Presença | Coluna na fato única | O que parece ser | Fatos | Pergunta mensal | Sugestão | PERGUNTA |
|---|---|---|---|---|---|---|---|---|
| 14 | **TIPO DE ANDAIME** / TIPO DE ANDAIME | Ambas | `TipoAndaime` (padronizar) | Tipo construtivo | REF 19 valores (TORRE 4.827, BANCADA 1.154, GUARDA CORPO 443…; 432 vazios; "MONTAGEM" 66 = valor de outro campo). RED 11 ("RODIZIO"/"RODÍZIO"; "BARREIRA FISICA" só na RED). | Mix de tipos | **Dimensão** ou Detalhe | "Você decide algo pelo tipo de andaime? Se não, fica só no detalhe." |
| 15 | **SOLICITANTE** / SOLICITANTE | Ambas | `Solicitante` (TRIM) | Pessoa da EMPRESAX que pediu | REF 72 nomes (um concentra ~27 % das linhas); RED 38; espaços e apelidos | Quem pede | **Dimensão** secundária ou Detalhe | "Ranking por solicitante é útil ou sensível? Basta por área?" |
| 16 | **DESCRIÇÃO DA ATIVIDADE** / **DESCRIÇÃO** | Ambas (nome difere) | `Descricao` | Texto livre | REF 743 textos distintos; RED 228 | Conferência | **Detalhe** | "Precisa ver a descrição no painel ou só na página de conferência?" |
| 17 | **PREÇO (R$/ml)** / PREÇO (R$/ml) | Ambas | `Preco` (só para conferir) | Preço pela CLASSIFICAÇÃO (fórmula) | REF: 8 · 10,00 · 4,60 · 14,50 · 11,20 · 16,80; RED: 8 · 10,00 · 4,60 · 14,50 — batem com LINHAS CONTRATO | Conferência de preço | **Detalhe** (preço oficial vem da linha de contrato) | "Os preços mudaram em 2026 (reajuste)? Se mudarem, a planilha guarda o preço da época?" |
| 18 | **DATA FIM** / DATA FIM | Ambas | `DataFim` | Fim da montagem | REF: 1.704 em **texto** dd/mm/aaaa + 1.220 datas; RED: 561 datas + 4 textos | Prazo de montagem | **Dúvida** | "Prazo de montagem (início → fim) interessa no mês? Se não, descartamos." |
| 19 | **HORA INÍCIO / HORA FIM** | Ambas | — | Horário da montagem | Misturam texto e hora; 964 vazios na REF | Justificar HE/noturno | **Descartar** (salvo auditoria de HE) | "Usa os horários para validar hora extra/noturno? Se não, descartamos." |
| 20 | **DIAS DE MONTAGEM** / — | **Só REF** | — | Dias úteis início→fim (fórmula) | Vazia em 1.304 linhas; mínimo −12.192 | — | **Descartar** (recalculável) | "Confirma descarte?" |
| 21 | **QUANTIDADE DE TUBOS** / — | **Só REF** | — | Soma das peças (fórmula) | Vazia em 1.304 linhas; máx. 10.786 (o SPOT) | Material | **Descartar** (recalculável) | "Quantidade de peças é algo que você acompanha?" |
| 22 | **Colunas de peças** (~40: tubo liso 0,5–6 m, tubo de encaixe, ESCADA, ARCO, RODAPÉ, PORTILHOLA, PRANCHÃO, ESCADA PREDIAL) | Ambas, **mas desalinhadas** | — (fora da fato; opcional tabela de detalhe despivotada) | Quantidade por peça — base da METRAGEM | Cabeçalhos corrompidos ("14", "26", "32", "0,52"). Na RED os rótulos estão **uma coluna à direita**: "Coluna1" é a peça de 0,5 m, "0,5" é a de 0,75 m etc. O comprimento verdadeiro está na **linha 5** das duas abas. | Inventário de material (não é visão mensal) | **Descartar do modelo** (usar só METRAGEM) | "Alguém precisa ver material por peça no BI, ou basta a metragem?" |
| 23 | **HORAS TOTAIS / HORAS ESPECIFICAS / Coluna1…Coluna10** / — | **Só REF** | — | Sem uso | 100 % vazias | — | **Descartar** | "Confirma que estão sem uso?" |

## D. Mapa para empilhar as duas tabelas (sugestão — A CONFIRMAR)

| Coluna na fato `Lancamentos` | REF (`Financeira_Refinaria`) | RED (`Financeira_Redução`) | Tratamento |
|---|---|---|---|
| Origem | constante "Refinaria" | constante "Redução" | criada no M |
| Fechamento | FECHAMENTO | FECHAMENTO | data |
| Tag | Tag | TAG | TRIM; renomear |
| WO | WO | WO | TRIM; "N/A"/vazio → nulo + flag SemWO |
| NumOS | — (nulo) | N° OS | só RED |
| IdProjeto | — (nulo) | ID PROJETO | só RED; 0 → nulo |
| TipoServico | TIPO DE SERVIÇO | TIPO DE SERVIÇO | TRIM/maiúsculas |
| Classificacao | CLASSIFICAÇÃO | CLASSIFICAÇÃO | "HR NORMAL"→"HORA NORMAL", "HR EXTRA"→"HORA EXTRA" |
| TipoAndaime | TIPO DE ANDAIME | TIPO DE ANDAIME | de/para (RODIZIO→RODÍZIO…) |
| DataInicio / DataFim | DATA INICIO / DATA FIM | DATA INICIO / DATA FIM | texto dd/mm/aaaa → data (cultura pt-BR) |
| Solicitante | SOLICITANTE | SOLICITANTE | TRIM |
| Area | ÁREA | ÁREA | de/para aprovado pelo usuário |
| Diretoria | (recalculada de ÁREA) | (recalculada: "REDUÇÃO"?) | não ler a coluna DIRETORIA da REF |
| Descricao | DESCRIÇÃO DA ATIVIDADE | DESCRIÇÃO | renomear; detalhe |
| Metragem | METRAGEM (ml) | METRAGEM (ml) | número; flag MetragemFisica |
| Preco | PREÇO (R$/ml) | PREÇO (R$/ml) | conferência |
| Valor | VALOR (R$) | VALOR (R$) | número; "" → nulo |

Colunas comuns de verdade (mesmo nome e significado): FECHAMENTO, WO, TIPO DE SERVIÇO, TIPO DE ANDAIME, CLASSIFICAÇÃO, DATA INICIO, HORA INÍCIO, DATA FIM, HORA FIM, SOLICITANTE, ÁREA, METRAGEM (ml), PREÇO (R$/ml), VALOR (R$). Mesma coisa com nome diferente: Tag/TAG, DESCRIÇÃO DA ATIVIDADE/DESCRIÇÃO. **Só REF:** DIRETORIA, QUANTIDADE DE TUBOS, DIAS DE MONTAGEM, HORAS TOTAIS, HORAS ESPECIFICAS, Coluna1–10. **Só RED:** ID PROJETO, N° OS. Domínios só numa: DESMONTAGEM (RED); HH, HH EMERGÊNCIA, AJUSTE, SPOT, NOTURNO, NOTURNO EX (REF).

Nenhuma coluna é chave única de linha nas duas tabelas (recobrança e fixo se repetem todo mês por desenho). Recomendação: chave técnica = Origem + nº da linha na tabela, só para conferência — A CONFIRMAR.
