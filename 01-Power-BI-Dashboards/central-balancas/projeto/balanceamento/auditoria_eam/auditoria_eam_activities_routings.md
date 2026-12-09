# Auditoria eAM x plano v6 — base Activities Routings (CS-CALIB), relatório de 19/11/2026

Planilha de apoio: `auditoria_eam_activities_routings.xlsx` (abas Resumo, Mapa_Activity com as 95 linhas, Divergencias).

## Estrutura do código Activity (fato = observado; inferência = marcado)
- `Y1Z` = organização (Org Code Y1Z). Depois, 3 famílias:
  - `Y1ZSCAL-CA-CONTRATADAC-<DIR>-INST<nnn>` — 59 balanças. DIR = PAE / POR / RED / REF; nnn = sequencial por diretoria.
  - `Y1ZROUT-CA-ROTA-<DIR>-INST<área>-<nnn>` — 35 rotas de pesos (área = 134, 232, 254, Z10, Z30, 025, Z16, Z35, Z01, Z17, Z19; nnn = sequencial na área).
  - `Y1ZBLDG-SR-CONTRATADAC-REF-INST001` — 1 atendimento semanal (7D, 7 HH).
- INFERÊNCIA (confirmada em 89/89 casos com a descrição): nas balanças, nnn é a posição do Asset Number em ordem alfabética dentro da diretoria (PAE 4, POR 8, RED 26, REF 21). Nas rotas, `área-nnn` = o sufixo do Asset Route do plano (AR-LC05-INST-Z21-001 -> ROUT-CA-ROTA-RED-INSTZ21-001).
- Activity ↔ ativo: o código **não contém o TAG**; o ativo só aparece no Item Desc ("<N>D CALIBRACAO E CERTIFICACAO DA BALANCA <Asset Number>"). Todos os 59 Asset Numbers extraídos batem exatamente com o plano.
- Regra de extração: texto após `BALANCA ` até o fim (59/59 ok). Falha em: as 35 rotas (a descrição traz o peso `Z21-P2-001`, a balança `Z05-BL-003`/`Z10-BL-09` ou o código curto `B22`/`A6A`/`C13 E C14`, que não são Asset Number) e no atendimento (sem ativo). Rotas casam pela descrição inteira contra `Asset Route Desc` (PESOS - GERAL), ignorando "ROTA / ANUAL / DE".
- Nenhum arquivo do plano (CARGA v6, ATIVIDADES, ATIVIDADESBASELINE) contém o código Activity. O casamento por código foi feito pela descrição (Activity Name da baseline = Item Desc em 59/59 balanças) e pela regra de código acima; o plano em si não é recuperável só por código sem essa regra.

## Contagens
| Indicador | Qtde |
|---|---:|
| Linhas no eAM / itens no plano | 95 / 95 |
| Previsto e carregado | 95 |
| Previsto e NÃO carregado | 0 |
| Carregado e NÃO previsto (códigos sem item no plano) | 0 |
| Duplicados (ativo em >1 Activity / código repetido) | 0 / 0 |
| Período (84D/168D/336D) x Period. | 0 divergências |
| Usage x HH do plano | 0 divergências |
| Assigned Units x Pessoas | 0 divergências (todos 1) |
| Resource Code = CS-CALIB; Operation Seq = 10; Schedule = Yes; Active Association = Y; Op Disable Date vazia | 95/95 |
| Dept. atribuído | T801-CIVIL em 95/95 |

Semanal `ROTA-CALIB-SEM-001` x `Y1ZBLDG-SR-CONTRATADAC-REF-INST001`: casamento por INFERÊNCIA (7D, 7 HH, 1 pessoa; plano não tem código). Não é "carregado e não previsto". "ATENDIMENTO E ELABORACAO DE CERTIFICADOS" é essa mesma atividade.

## Pontos de atenção (não alteram contagem)
1. 5 rotas do PORTO (Z01-001/002, Z17-001, Z19-001/002) têm Item Desc sem "ROTA ANUAL" ("336D CALIBRACAO E CERTIFICACAO DOS PESOS DA BALANCA DA B17"), enquanto o Asset Route Desc no cadastro tem "336D ROTA ANUAL DE CALIBRACAO ...". Casam só ignorando essas palavras.
2. Long Description difere do Item Desc em 94/95 (acrescenta ANUAL/SEMESTRAL/TRIMESTRAL; só o BLDG é igual). A rota REF-INSTZ16-001 (A1) tem Long Description sem "ANUAL".
3. Creation Date: lotes em 18/11 — 13h (1: REF-051X-001), 14h (1: PAE-INST001), 20h (23), 21h (37), 22h (33); tudo por RAFAELA CAMPOS. Fuso do relatório não confirmado. Op Effective Date posterior à Creation Date em 2 linhas (SCAL-PAE-INST001: 22:35 x 14:36; ROUT-RED-INSTZ21-001: 22:17 x 21:52).
4. Rotas de REDUÇÃO 134 descrevem 1 peso cada (P2-001...), enquanto 232/254/Z10/Z30 usam a balança e as demais usam o código curto da balança (B22, A6...); cadastros heterogêneos, coerentes com o Asset Route Desc.

## Regra de chave proposta
- **Chave = Activity (código Y1Z...)**, única em 95/95. Tabela de ponte (1 linha por Activity) com: Activity, tipo (SCAL/ROUT/BLDG), Asset Number (balança) ou Asset Route (AR-...) e a diretoria. Os dados vêm da aba Mapa_Activity.
- Colunas utilizáveis como chave: Activity (única, estável, recomendada); Item Desc (único nas 95 linhas, mas texto livre e com variações); Activity+Operation Seq (todos 10, sem ganho). Org Code, Resource Code, Created By, Schedule e Assigned Department são constantes (inúteis).
- Chave antiga (Asset Number / Asset Route): **recuperável**, mas só pela descrição (balanças, 59/59) ou pelo Asset Route Desc (rotas, 35/35), não pelo código. Recomenda-se gravar a ponte Activity -> Asset Number/Asset Route nas abas ATIVIDADES/CARGA e usar a regra dir+seq só como conferência.
