# Análise da chave WO/ST/EDAP + FECHAMENTO — 30/10/2026

Cópia analisada: `db_local/Consumo Pintura.xlsx` (cópia local, leitura apenas; fonte oficial é a do SharePoint). Aba Sheet1: 2.683 linhas = 646 cabeçalhos (STATUS FINANCEIRO preenchido) + 2.037 itens.

**Decisão do usuário (30/10/2026):** trocar a chave de `ChaveOSMes` (N° OS|FECHAMENTO) por WO/ST/EDAP + FECHAMENTO.
**Veredito: NÃO viável como está.** `chave` no config.json mantida em "N° OS"; modelo não alterado.

## Classificação das colunas
33 de 33 classificadas, nenhuma "a classificar". Críticas (5): VALOR EXECUTADO (R$), m² TOTAL, ÁREA, FECHAMENTO, STATUS FINANCEIRO. Normais (17). Ignorar (11): N° OS, DATA JUNTA, LINHAS, COMPR., LARG., ALT., QTD. LADOS, DESC., PREÇO HN, PREÇO 50%, PREÇO 100%.

## Resultado nos 646 cabeçalhos
| Teste | Resultado |
|---|---|
| WO vazio | **13**, exatamente as linhas esperadas: 725, 785, 1100, 1419, 1466, 1554, 1569, 1597, 1701, 1878, 2500, 2512, 2578. A linha 2126 NÃO tem WO vazio: WO = WO90004366; o que está em branco nela é o N° OS (" "). |
| Valores que não são identificador de WO | "-" (12 linhas), PLANTÃO (37), OVERHAUL (12), N/A (1), PROCURAR EDAP (1), EMERGÊNCIA (1), ST OVERHAUL (1), "ST" (1). Além dos 13 vazios, ~66 cabeçalhos têm WO que não identifica uma ordem. |
| Combinações WO+FECHAMENTO duplicadas | **90 grupos, 263 linhas** (173 linhas excedentes; R$ 1,34 mi de VALOR EXECUTADO dentro dos grupos). Sem os pseudo-valores ("-", PLANTÃO, OVERHAUL, N/A etc.) ainda restam muitos grupos de WO real (56 grupos, 138 linhas). |
| Formato | 45 WO com espaços nas bordas, 7 com NBSP; 7 são numéricos (float, ex. 90013727 sem prefixo "ST"); "WO90000000" (espaço interno, linhas 702 e 710), 3 com apóstrofo inicial ('WO...), "ST8..." sem espaço (3), "WO #" (2). Nenhum minúsculo. Precisaria aparar, trocar NBSP e padronizar prefixo. |
| N° OS com chave atual | 0 duplicidade em N° OS|FECHAMENTO; único problema é a linha 2126 (N° OS em branco). |

Valores executados dos 13 WO vazios (N° OS / FECHAMENTO serial / R$): 725 (511, 46204, 43.154,18); 785 (601, 46204, 1.153,49); 1100 (692, 46235, 1.153,49); 1419 (646, 46235, 7.465,78); 1466 (691, 46235, 1.153,49); 1554 (727, 46266, 3.651,38); 1569 (729, 46266, 948,70); 1597 (751, 46266, 888,70); 1701 (717, 46266, 1.125,39); 1878 (802, 46266, 268,98); 2500 (853, 46296, 4.300,16); 2512 (854, 46296, 2.653,60); 2578 (676, 46296, 439,60). Se a chave nova exigir WO preenchido, esses 13 sairiam do consumo (cerca de R$ 68 mil).

## Duplicados: são sub-OS?
Em geral NÃO. Uma mesma WO/ST cobre várias OS distintas (ex.: WO90005217 em jul/2026 tem 497, 502, 503, 549; 90005476 tem 8 OS diferentes no mesmo mês). Cada uma tem valor próprio, então a soma é legítima e a chave nova as fundiria. Só alguns grupos têm padrão sub-OS (mesma base com sufixo -1/-2/-3 ou ponto):
- OVERHAUL set/2026: 609-2, 609-3 (+ 731, 732 que são OS distintas)
- 90011285 set/2026: 369-1, 369-2, 369-3
- WO90001776 out/2026: 747, 747-1, 747-2
- WO90008510 fev/2026: 122 e "122." (+140); 90001221 mai/2026: 306 e "306." (+308); WO90005217 mai/2026: 296 e "296."
Obs.: "609-2/609-3" caem em OVERHAUL, que não é WO; sub-OS e OS com ponto final ("122.") parecem a mesma OS reaberta, mas só o usuário pode confirmar. Lista completa dos 90 grupos reproduzível com o script de análise (não gravado no projeto).

## Itens
Nas 2.037 linhas de item, WO/ST/EDAP está vazio em **todas**. Com a chave WO+FECHAMENTO, nenhum item (0 de 2.037) casa com um cabeçalho. Hoje 2.014 itens casam por N° OS + FECHAMENTO; 23 não (18 sem N° OS, 5 outros). Ou seja, a chave nova quebra o vínculo cabeçalho/item e só funcionaria se a WO fosse preenchida (ou propagada) nos itens.

## Conclusão
Chave nova inviável: tem vazios (13) e duplicidade (90 grupos), e não liga itens. N° OS+FECHAMENTO é única nos 646 cabeçalhos (exceto a linha 2126 em branco). WO/ST/EDAP não é identificador de OS: é agrupador de OS.

## Perguntas ao usuário (Artigo VIII)
1. WO/ST/EDAP+FECHAMENTO deveria identificar uma linha ou uma ordem de serviço? Os dados mostram que uma WO tem várias OS no mês. Recomendação: manter N° OS+FECHAMENTO como chave e usar WO como atributo; corrigir só a linha 2126 (informar o N° OS; WO90004366).
2. Se a intenção é consolidar por WO, isso é outra granularidade (agregação por WO), não a chave. Confirmar.
3. Preencher a WO dos 13 cabeçalhos vazios e padronizar os "-", PLANTÃO, OVERHAUL, N/A (qual a WO real, ou qual é a regra para essas OS)?
4. Os itens devem receber a WO do cabeçalho? Se a nova chave for mantida, é obrigatório.
5. Ponto final no N° OS ("122.", "296.") significa a mesma OS ou outra? E "-1/-2/-3": sub-OS somam ao pai?

## Efeito da classificação no perfil
Com as colunas críticas, o perfil passou de ATENÇÃO para BLOQUEIA: STATUS FINANCEIRO vazio (2.019), ÁREA vazia (1.000) e VALOR EXECUTADO vazio (2.018). A maior parte são linhas de item que, por desenho, não têm cabeçalho; precisa de decisão se esses vazios são esperados nas linhas de item (aí a regra deve checar só nos cabeçalhos) ou erro. Não alterei o script (decisão do usuário/Artigo VIII).
