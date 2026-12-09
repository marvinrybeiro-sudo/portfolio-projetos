# DOCUMENTAÇÃO — como os números deste relatório são calculados

> Texto da futura página/aba **DOCUMENTAÇÃO** do relatório Controle de Andaimes (versão de 05/12/2026: Diretoria como corte principal — REFINARIA, PORTO, REDUÇÃO e PAE; "Área" no lugar de "C.C", com o nome exatamente como está na fonte; classificação de cobrança e pesquisa por TAG). Linguagem para gestor; detalhes técnicos em `modelagem/proposta-modelo.md`. Itens marcados **A CONFIRMAR** ainda aguardam decisão e podem mudar. A montagem da página (visual) fica com o `especialista-relatorio`, depois do protótipo aprovado.

## 1. De onde vêm os dados

| Fonte | O que é | Como entra |
|---|---|---|
| Planilha financeira da **Refinaria** (tabela `Financeira_Refinaria`) | Medição mensal de andaimes das diretorias REFINARIA, PORTO e PAE | Lida direto, todo mês |
| Planilha financeira da **Redução** (tabela `Financeira_Redução`) | Medição mensal de andaimes da diretoria REDUÇÃO | Lida direto, todo mês |
| **Base geral de andaime** — aba Planilha2 | Lista "solicitante → área (FUNCAO) → diretoria" | Dá a Área e a Diretoria das linhas da Refinaria/Porto |
| **Base geral de andaime** — aba BD (2023 a 2025) | Base consolidada antiga | Congelada; serve **só para mostrar a tendência** dos anos anteriores |

- As duas planilhas financeiras são **substituídas todo mês** por uma versão mais completa, acumulada no ano. O relatório sempre lê **o arquivo atual** de cada uma. Não existe empilhamento de arquivos mensais.
- **Vale a planilha financeira (crua).** A Base geral não é mais a fonte de 2026: ela serve para comparação. Por isso os números de 2026 podem diferir do BI antigo (o BI antigo não tinha a Redução de abril, maio e julho a novembro, e tinha linhas editadas à mão).
- Tudo é mostrado por **Diretoria**: REFINARIA, PORTO, REDUÇÃO e PAE. As diretorias somam no faturamento do mês. O relatório não separa por arquivo.

## 2. O mês de fechamento e o ciclo 21–20

- **FECHAMENTO** é o mês medido e faturado. Todo valor do relatório é do mês de fechamento, não da data em que o andaime foi montado.
- O ciclo de medição vai do **dia 21 do mês anterior ao dia 20 do mês** (ex.: fechamento de outubro = 21/09 a 20/10).
- Mês fechado não é editado. Se um mês já fechado mudar no arquivo novo, o relatório mostra o número novo e a equipe de qualidade recebe um aviso.

## 3. Grupos de cobrança e preço do contrato

Cada linha da planilha cai em **um** grupo, nesta ordem de prioridade:

| Grupo | Quando | Preço do contrato | Entra em |
|---|---|---|---|
| **SPOT** | Classificação = SPOT | Valor global combinado, digitado | Valor (sim) · Andaimes (não) · ml físico (não) |
| **HH** | Serviço por hora-homem (HH, HH emergência, HH normal aut.) | Valor digitado por horas, sem preço por metro | Valor · Andaimes · ml físico **não** (A CONFIRMAR) |
| **AJUSTE** | Ajuste em andaime já montado | Preço do turno (hora normal, extra ou noturno) | Valor · Andaimes · ml montado |
| **DESMONTAGEM** | Desmontagem cobrada à parte (só Redução) | Preço do turno | Valor · Andaimes · ml desmontado |
| **RECOBRANÇA** | Andaime que continua montado e é cobrado de novo no mês | R$ 1,85 por metro linear, a cada mês | Valor · Andaimes · ml em permanência · **custo de permanência** |
| **FIXO** | Andaime fixo, montado antes do contrato, cobrado todo mês | R$ 4,60 por metro linear, a cada mês | Valor · Andaimes · ml em permanência · custo de permanência (**A CONFIRMAR**) |
| **HORA NORMAL** | Montagem em horário normal | R$ 10,00 por metro linear (montagem + desmontagem) | Valor · Andaimes · ml montado |
| **HORA EXTRA** | Montagem em hora extra | R$ 14,50 por metro linear | Valor · Andaimes · ml montado |
| **NOTURNO** | Montagem noturna (inclui noturno extra) | R$ 11,20 (noturno) ou R$ 16,80 (noturno extra) por metro linear | Valor · Andaimes · ml montado |

- O grupo segue o **preço que foi cobrado**. Se uma linha diz "montagem" mas foi cobrada com preço de recobrança, ela conta como RECOBRANÇA (22 linhas em 2026; aparecem no aviso de conferência).
- **Metro linear (ml)** = soma do comprimento das peças do andaime (tubos e acessórios), não a altura.
- Além do grupo, o relatório mostra a **Classificação de cobrança** exatamente como a planilha a escreve (HORA NORMAL, HORA EXTRA, NOTURNO, NOTURNO EX, RECOBRANÇA, FIXO, HH NORMAL AUT, SPOT; "HR NORMAL"/"HR EXTRA" da Redução viram HORA NORMAL/HORA EXTRA). A diferença: o **grupo** também olha o tipo de serviço (AJUSTE e DESMONTAGEM são tipos de serviço, não classificações), a **classificação** não. Em 2026, por classificação: HORA NORMAL R$ 824.118,53 · RECOBRANÇA R$ 670.369,88 · FIXO R$ 226.354,16 · SPOT R$ 150.774,31 · HORA EXTRA R$ 122.671,72 · HH NORMAL AUT R$ 25.913,28 · NOTURNO EX R$ 6.984,70 · NOTURNO R$ 5.100,68.
- Os anos de 2023 a 2025 aparecem como **HISTÓRICO**, sem divisão por grupo (a base antiga não guarda o tipo de forma confiável).

## 4. Regra do SPOT

SPOT é um serviço com **valor global** (um pacote combinado), não um andaime medido por metro. Por isso:
- **entra no valor** do mês, como grupo próprio;
- **não conta** como andaime;
- **não entra** no metro linear físico (a metragem lançada no SPOT é só uma conta de trás para frente: valor ÷ preço).

Em 2026 houve 5 lançamentos SPOT, R$ 150.774,31 no total: jan/26 R$ 65.848,90 (REFINARIA) e R$ 6.947,86 (PORTO), mar/26 R$ 55.902,43 (REFINARIA), abr/26 R$ 22.075,12 (REFINARIA). Nesses meses o valor do relatório é bem maior que o do BI antigo, que deixava o SPOT de fora.

## 5. O que conta como andaime

- **Andaime** = cada linha da planilha de cobrança, **exceto SPOT**. Cada linha é um andaime cobrado de um equipamento/local (**asset**, identificado pela **TAG**) naquele mês.
- O mesmo andaime físico aparece em vários meses enquanto continua montado (recobrança e fixo). Então "andaimes do mês" = **andaimes cobrados no mês**, não andaimes novos.
- **Pesquisa por TAG:** a busca ignora maiúsculas/minúsculas e espaços a mais ("035-fl-032" encontra "035-Fl-032"), mas a TAG é exibida como está na planilha. Em 2026 há 678 TAGs. Para cada TAG: diretoria(s), área(s), nº de WOs, primeira DATA INÍCIO, meses cobrados, valor no ano e por mês, valor por classificação, ml físico, se ainda está em permanência no último mês e as linhas de cobrança.
- **Assets distintos** = quantas TAGs diferentes tiveram andaime cobrado (sem SPOT e sem linhas sem TAG).
- **Custo de permanência** = valor de RECOBRANÇA + FIXO; o **%** é sobre o valor total do mês (com SPOT).
- **Idade em permanência** = meses completos entre a DATA INÍCIO do andaime e o **dia 20 do mês de fechamento** (fim do ciclo). Faixas: menos de 1 mês · 1 a 2 · 3 a 5 · 6 a 11 · 12 a 23 · 24 meses ou mais.

## 6. Diretoria e Área

**Diretoria** é o primeiro corte do relatório. **Área** é o nível abaixo dela (o que antes aparecia como "C.C").

| Linhas de | Diretoria | Área |
|---|---|---|
| Planilha da Redução | sempre **REDUÇÃO** | a ÁREA escrita na planilha |
| Planilha da Refinaria, solicitante na lista da Planilha2 | a da lista: **REFINARIA**, **PORTO** ou **PAE** — exceto ALMOXARIFADO e OFICINA CENTRAL, que são **REFINARIA** | a FUNCAO do solicitante na lista |
| Planilha da Refinaria, solicitante fora da lista | a da área na lista; senão PORTO se a área for do Porto; senão REFINARIA | a ÁREA escrita na planilha |

- **As diretorias são quatro: REFINARIA, PORTO, REDUÇÃO e PAE** (decisão do usuário, 05/12/2026). Não existe "OUTRAS".
- **ALMOXARIFADO e OFICINA CENTRAL pertencem à REFINARIA**, embora a lista da Planilha2 as marque como PAE. Em 2026 são 10 linhas, R$ 1.824,03 (ALMOXARIFADO 6 linhas / R$ 726,12; OFICINA CENTRAL 4 linhas / R$ 2.967,33, de junho a novembro). No histórico de 2023 a 2025 também passam para REFINARIA (11 linhas, R$ 1.661,32).
- **PAE continua como diretoria** e aparece nos filtros, mas **não tem nenhuma linha em 2026** (as únicas eram ALMOXARIFADO e OFICINA CENTRAL). Em 2026 o valor de PAE é zero; nos anos de 2023 a 2025 PAE tem R$ 14.804,91.
- Nos anos de 2023 a 2025 aparece ainda **CAPEX** (R$ 7.914,50), com esse nome (**A CONFIRMAR**). A diretoria "SERVIÇOS TÉCNICOS", que existia numa linha da base antiga, não existe nas regras novas: aquela linha é do ALMOXARIFADO (REFINARIA).
- Em 2026: REFINARIA tem 22 áreas, PORTO 4 e REDUÇÃO 17.
- **Os nomes das Áreas não são alterados** (decisão do usuário, 05/12/2026). Cada Área aparece exatamente como está escrita na fonte: na lista da Planilha2 (Refinaria e Porto) ou na planilha (Redução). Por exemplo, "CC: 0101 - MANUTENÇÃO" aparece assim. Só são retirados espaços invisíveis no começo e no fim do texto.
- Por isso, grafias parecidas aparecem como Áreas separadas. Em 2026 são estas:
  - **PORTO:** "PORTO" e "porto";
  - **REDUÇÃO:** "ELETRODOS CHUMBAMENTO DE ANODOS" e "ELETRODOS CHUMBAMENTOS DE ANODOS";
  - **REDUÇÃO:** "ELETRODOS MPR/MANUTENÇÃO" e "ELETRODOS MPR/ MANUTENÇÃO".

  Para juntar, corrija a grafia na fonte.
- Também convivem áreas de nível diferente, como vêm da fonte: por exemplo PRECIPITAÇÃO e PRECIPITAÇÃO MANUTENÇÃO PROCESSO, ou DIGESTÃO e DIGESTÃO PROCESSO.
- A diretoria de cada Área vem de uma **tabela editável** dentro do relatório (DeParaArea). Área nova que aparecer na planilha entra no aviso até ser incluída na tabela.
- Na Redução, as áreas PAE, OFICINA CENTRAL e ALMOXARIFADO CENTRAL continuam em **REDUÇÃO**, porque a Redução entra inteira (a regra do ALMOXARIFADO/OFICINA CENTRAL → REFINARIA vale só para a planilha da Refinaria).
- Em 2026, 66 linhas da Refinaria (R$ 174.861,44) têm solicitante fora da lista. Desse valor, R$ 150.774,31 são os 5 lançamentos SPOT. O relatório avisa.
- **A CONFIRMAR** — três nomes aparecem na lista com duas áreas diferentes:
  - **GERALDO AMORIM**: Calcinação Manutenção × Calcinação;
  - **DENIS LOBO**: Digestão Processo × Digestão;
  - **JOSE SALES × JOSÉ SALES**: Digestão Manutenção × Digestão Operação.

  Por enquanto vale o primeiro da lista, que é a área mais detalhada. A diretoria é a mesma nos dois casos; só 11 linhas (R$ 2.023,61) mudariam de área.

## 7. Tabela de correções

O arquivo da planilha é substituído todo mês, então um erro corrigido "à mão" no relatório voltaria no mês seguinte. Por isso as correções ficam numa **tabela de correções dentro do relatório**, visível aqui:

| Id | Linha corrigida | Campo | Valor na planilha | Valor corrigido | Motivo | Decidido em |
|---|---|---|---:|---:|---|---|
| C001 | Refinaria, fechamento set/26, TAG EQ-704-PI-67, WO91349125, ajuste de 01/09/2026 | METRAGEM | 6.482,03 ml | 22,63 ml | metragem digitada no lugar da soma das peças | 03/12/2026 (usuário) |
| C002 | mesma linha | VALOR | R$ 39.572,79 | R$ 138,13 | 22,63 ml × R$ 10,00 (hora normal) | 03/12/2026 (usuário) |

- Efeito: setembro/26 da diretoria REFINARIA cai **R$ 39.434,66**.
- A correção só vale se a linha ainda estiver igual na planilha. Se a origem for corrigida, a correção para sozinha e aparece como "Não aplicada — conferir" (não corrige duas vezes).
- Toda correção nova entra nesta tabela com motivo, data e quem decidiu, e deve ser corrigida também na planilha de origem.

## 8. Limites conhecidos

- **Não sabemos quantos andaimes estão montados hoje:** as planilhas não têm status nem data de desmontagem. O relatório mostra o que foi **cobrado** em cada mês.
- Andaime montado há menos de um ciclo e ainda não recobrado só aparece no mês em que foi montado.
- Não há meta de faturamento nas fontes; nenhuma meta é mostrada.
- **HH e SPOT** têm valor digitado; a metragem deles não é física.
- Uma recobrança de ago/26 (TAG EQ-751-CA-79, R$ 3.989,54) tem 1.347,82 ml lançados contra 448 ml nas peças; não foi corrigida — está em conferência com a contratada. Outros 31 lançamentos têm diferença menor entre a metragem e as peças (22 deles são fixos da Redução com metragem fixa de 138,22 ml).
- 2023–2025 vêm da Base geral antiga, congelada: servem para tendência; não comparar grupo de cobrança nesses anos (2024 está todo como hora normal; dez/2025 foi gravado como texto e convertido).
- Na virada para 2027 o arquivo do ano muda; a versão final de 2026 será guardada como ano fechado.
- Avisos de dados (solicitante fora da lista, área a confirmar, área nova fora da tabela, correção não aplicada) aparecem no quadro de aviso desta página e ficam vazios quando está tudo certo.
