# Auditoria eAM (parte 3) — Asset Routes dos pesos e lista de ações

Base: `basesorbit/asset_routes_cs_calib.xlsx` (XXEAM Asset Routes, 19/11/2026) × plano (`CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx`: PESOS - GERAL, BALANÇAS - GERAL, ATIVIDADESBASELINE) × auditorias anteriores (Activities/Routings e Quasar). Detalhe em `auditoria_eam_asset_routes.xlsx` (abas Resumo, Rotas_35, Pesos_328, Descricao_pesos_47, Balancas_63, Acoes_eAM). FATO = medido nos arquivos; INFERÊNCIA = interpretação.

## 1. Filtro
O relatório tem 56.797 linhas e ~4.700 rotas de todas as áreas (transformadores, civil, instrumentação...). Filtrando pelas 35 AR-... do plano (as Asset Route de PESOS - GERAL, iguais às 35 de ATIVIDADESBASELINE tipo "peso"): **326 linhas (vínculos) em 35 rotas**. Nenhuma outra rota do relatório contém pesos do plano (nem desativados).

## 2. Rotas (35) — tudo bate (FATO)
- 35/35 existem como Asset Route (Asset Number = AR-...), Asset Description = Asset Route Desc do plano (sem acento/caixa). Owning Department = departamento da área (134G-MANUT, Z22-CALC, 010A-MANUT, 148A-RETRO, 254-MANUT, 232-MANUT, ABC-MANUT), não CS-CALIB.
- Effective To Date vazia em todas (nenhuma expirada). Effective From: 16/11/2026 (34 rotas, 302 vínculos) e 18/11/2026 (AR-LC19-INST-Z19-002, 24 vínculos) — rotas recém-carregadas. Asset Sequence vazia.

## 3. Membros (FATO)
Casamento: Associated Asset Number do eAM = `Asset Number` do plano (aparado), exato; **326/326 casaram, 0 falhas** (o TAG da planilha não é usado: o eAM usa o Asset Number).
- Pesos do plano que faltam no eAM: 0. Pesos no eAM fora do plano: 0. Conjunto de membros idêntico em cada uma das 35 rotas.
- Pesos em mais de uma rota: 0. Desativados (75) e Manutenível = 0 (Z21-S2-001/-002) em alguma rota: 0.
- Contagem por rota: 134-001..013 = 1 cada; 232-001/-002 = 1; 254-001..005 = 4; ABC Z10 = 2, Z30 = 1; Z19 24+24; Z01 42+15; Z17 10; 025 24/24/17/18; Z16 32/16/18; Z35 24.
- Descrição do peso (Associated Asset Description × Asset Desc do plano): 279 iguais, **47 diferentes**: 13 com Asset Desc vazia no plano (134), 18 só de formato (Z16-003, WI-001..018; WI-011 com "PES OP311" no eAM) e **16 trocadas** — os ativos `...ALU-Z16-BL-31P1..31P16` (rota Z16-001) têm no eAM exatamente a descrição dos `...21P1..21P16` (rota Z16-002), enquanto o plano os descreve como C-05, C-06, P/13-13... (FATO). Qual está certa = INFERÊNCIA (conferir placas/certificados).
- Parent Asset do plano: 287 pesos com balança como pai; 39 não (13 vazios, 16 → STRC-LC18-Z16-TT-019, 10 → BLDG-LC15-Z17-PI-001). Balanças Z17-BL-011/-012 trazem a rota Z17-001, mas nenhum peso as tem como pai.

## 4. Activity ↔ Asset Route (FATO)
As 35 Activities Y1ZROUT-CA-ROTA-* têm Número do Ativo (Quasar) = AR-... das 35 rotas; todas as rotas existem no eAM e têm 1 a 42 membros. Rota sem Activity: 0. Activity sem rota ou sem membros: 0. Intervalo eAM = plano em 33/35 (exceção: 232-001/-002, 336 × 168).

## 5. Balanças e atividade semanal (FATO)
- Nenhuma das 63 balanças (59 manuteníveis) é Associated Asset de rota de calibração. 20 aparecem em rotas de inspeção de outras equipes (AR-EMPRESAX-REF-BALANCA-1D, AR-Z06-BL, AR-Z05-BL, AR-FANOD-*, AR-TERM-ALUM002, AR-POR-*). 59/59 manuteníveis têm Activity SCAL no próprio ativo.
- BLDG-LC08-148-PE-003 = "PREDIO DA OFICINA CENTRAL", membro de 6 rotas civis (AR-CIVIL-*); é o ativo da Activity semanal. Que o prédio seja só ponto de apoio é INFERÊNCIA.

## 6. LISTA DE AÇÕES PARA ATUALIZAR NO eAM
| Prior. | Onde | O que | Atual → Correto | Evidência | Natureza |
|---|---|---|---|---|---|
| ALTA | Activity Y1ZROUT-CA-ROTA-RED-INSTZ05-001 e -002 | Intervalo | 336 d (próx. 25/06 e 05/07/2027) → 168 d (próx. 08/01 e 18/01/2027) | Quasar × plano (Period. 168) | Fato; lado certo = inferência (plano) |
| MÉDIA | 95 Activities (Quasar) | Dt Último Serviço vazia | vazia → Last Service v6 (CARGA_SISTEMA_LAST_SERVICE-v6) | 95/95 vazias; próx. já = Last v6 + Period. em 93 | Fato; efeito = inferência |
| MÉDIA | Pesos 31P1..31P16 (rota Z16-001) | Descrição | igual à dos 21P* → a do plano (C-05, C-06, P/13-13...) | aba Descricao_pesos_47 | Fato; verdade física = inferência |
| MÉDIA | 39 pesos | Parent Asset (prédio/vazio) | STRC-LC18-Z16-TT-019, BLDG-LC15-Z17-PI-001, vazio → balança(s) atendida(s) | aba Pesos_328 | Fato no plano; igual no eAM = inferência |
| MÉDIA | Activity semanal Y1ZBLDG-SR-CONTRATADAC-REF-INST001 | Ativo | BLDG-LC08-148-PE-003 (prédio, em rotas civis) → ativo/rota dedicado (decisão do negócio) | Quasar + Asset Routes | Fato; troca = inferência |
| BAIXA | Activities das 5 rotas PORTO (Z01-001/-002, Z17-001, Z19-001/-002) | Item Desc | sem "ROTA ANUAL DE" → alinhar à Asset Route (que já está igual ao plano) | Divergências Activities | Fato |
| BAIXA | Y1ZROUT-CA-ROTA-REF-INSTZ16-001 | Long Description | sem "ANUAL" → com "ANUAL" | auditoria Activities | Fato |
| BAIXA | Pesos SCAL-LC19-Z16-WI-001..018 | Descrição | "PESO P301 DE 10 KG DA BALANÇA DA A3" (WI-011 "PES OP311") → padrão do plano; corrigir typo | aba Descricao_pesos_47 | Fato; padrão = decisão |
| BAIXA | Plano (13 pesos 134) | Asset Desc vazia | vazia → preencher | idem | Fato |
| BAIXA | Descrições repetidas | 20 textos em 41 ativos (inclui B-22 P/07-PP004 na 025-001; 134 genéricos) | incluir TAG/marcação | Asset Routes | Fato; impacto = inferência |
| BAIXA | Plano: balanças Z17-BL-011/-012 | Rota informada, sem pesos com elas como pai | ajustar com a ação de Parent Asset | cruzamento | Fato |
| BAIXA | Asset Route | Asset Sequence vazia (326 vínculos) | sem ação se a ordem não importa | coluna Asset Sequence | Fato; irrelevância = inferência |
| BAIXA | Pesos Z21-S2-001/-002 e 75 desativados | Status no eAM | fora de rota (ok) → confirmar inativos | base sem status | Fato; status = inferência |

Sem ação: 35 rotas × Activities × membros (tudo consistente) e as 59 balanças (Activity própria).
