# Auditoria eAM (parte 5): relatório de WOs reanalisado em 19/11/2026 15:22

Fontes: `basesorbit/WOs_contratada_c_cs_calib.xlsx` (15:22), `quasar_atividades_contratada_c_cs_calib.xlsx` (11:09, **anterior** à geração das WOs das 92), `asset_routes_cs_calib.xlsx`, `07_cutoff_form_wo_rotas.xlsx`, `CARGA_SISTEMA_LAST_SERVICE-v6.xlsx`. Nenhum arquivo existente foi alterado. Detalhe em `auditoria_eam_wos_v2.xlsx` (abas 1 a 9).
Marcação: **FATO** = lido nas bases; **INFERÊNCIA** = interpretação minha.

## 1. Resposta curta
- **FATO: as WOs já foram geradas para 86 das 92 atividades da planilha 07** (e também para a rota 232-002 e a semanal, que não estão na 07). Criador RAFAELA CAMPOS, hoje 10:57 a 15:09, todas Released: 131 WOs em 88 activities. Falta WO em 7 activities (6 balanças + rota 232-001).
- **Rodar o form de novo para as 86 duplicaria as WOs.** Em todas as 88 a 1ª WO cai exatamente na 1ª execução do Quasar (delta 0 dia).
- **FATO: 39 activities têm um 2º ciclo fora do Cut Off** (38 balanças de 84D/168D + rota 232-002): WO do ciclo 2 em +84/+168 dias, até 18/10/2027. O form gerou mais que as 6 semanas.
- **FATO: o form gera também WO de activity ANTIGA do mesmo ativo** (WO 95096652, Z26-BL-006, criada hoje 14:17 pelo usuário, activity antiga 336D, 08/10/2027). Há 10 duplicatas formais ativas nas balanças do laboratório Z26 (ver item 4).
- Relatório de WOs **não tem** Recurso nem Set Name/Schedule; não serve de histórico (janela começa em 19/11/2026).

## 2. Estrutura do relatório (FATO)
- Aba `ReportOutput`: **58.900 WOs únicas, 61 colunas** (Work Order No, Asset Activity, Asset Number, Status, Sched Start/Completion, Cycle Id, Pm Suggested Start/End, WO Create Date, WO Creator, Owning Department, Asset Owning Department, Work Order Type, Activity Type, Total Estimated Hours etc.). `ReportDetails`: Organization Y1Z, **Sched Start Date = 11/19/2026** (único filtro preenchido), demais vazios.
- Sched Start de 19/11/2026 a 21/01/2037. Status: Released 50.047, Cancelled 3.267, Unreleased 2.648, Complete 1.708, Draft 1.160, Closed 64, Cancelled By PM 5, Complete - No Charges 1.
- **Recurso (CS-CALIB) e Set Name/Schedule Name não existem no relatório de WOs.** O vínculo com o projeto é por `Asset Activity` (código Y1Z...) + `Asset Number`; `Owning Department` e `Cycle Id` são o que há. Set/Schedule só no Quasar (`Schedule Name`).
- Observação: as WOs geradas hoje saíram como `Work Order Type` REPAIR (126) e ADMINISTRATIVE (5, semanal), `Owning Department` T801-CIVIL em quase todas (3 com 010A-MANUT, ALDG-052X); as WOs preventivas antigas do mesmo ativo são PREVENTIVE/PREDICTIVE com o departamento da área (ex. 254-MANUT, 134G-MANUT). INFERÊNCIA: departamento/tipo vêm do padrão do form; conferir se é o desejado.

## 3. O que mudou vs. a análise anterior
| Item | Anterior | Agora |
|---|---|---:|
| WOs no relatório | 75.289 (Sched >= 01/11) | 58.900 (Sched >= 19/11) |
| WOs das activities Y1Z... novas | 0 | **131** (88 activities) |
| WOs de calibração abertas (antigas) | 63 em 23 ativos | 59 em 23 ativos (critério: descrição CALIBR/AFERI/CERTIF/RBC); 52 das 63 seguem abertas, 11 saíram da janela (Sched < 19/11) |
| WOs de calibração concluídas | 18 em 10 ativos | não mensurável (histórico saiu da janela) |
- O último real por ativo (item 5) não mudou: 67 de 67 idênticos ao da análise anterior (mesma fonte: Quasar 11:09).

## 4. Por atividade (92 da planilha 07 + 3 fora dela) — aba `4_Atividades_95`
| Classe | Qtde |
|---|---:|
| JÁ GERADA, 1 WO dentro do Cut Off (33 rotas + 15 balanças + semanal) | 49 |
| JÁ GERADA + ciclo extra fora do Cut Off (38 balanças + 232-002) | 39 |
| SEM WO | 7 |
- **Sem WO (gerar):** SCAL-LC05-Z21-BL-010 (1ª 22/12), -BL-008 (04/02), -BL-007 (05/02), -BL-011 (05/02), SCAL-LC22-Z03-BL-021 (09/02), SCAL-LC05-Z21-MF-014-325 (11/02), AR-LC11-INST-Z05-001 (08/01; fora da 07). INFERÊNCIA: as 1ªs execuções caem depois do que o usuário gerou, ou o form falhou para elas. 232-001: o Quasar já mostra próxima 25/06/2027 (= 08/01 + 168) mas não há WO no relatório; conferir no eAM.
- **Semanal** (BLDG-LC17-T801-PE-001, ativo mudou do prédio MRM-148): 5 WOs (16/12/2026 a 13/01/2027, ciclos 1 a 5). Faltou a de 20/01/2027 (Cut Off 26/01).
- Datas das 88 WOs de ciclo 1: 100% = 1ª execução esperada (v6 = Quasar).
- Ciclos extras fora do Cut Off: aba `5_WOs_novas` (coluna "Posição vs Cut Off"). Decisão: manter ou cancelar (INFERÊNCIA: não são erro de data, só excesso de horizonte).

## 5. Atividades ANTIGAS ativas nos mesmos ativos — abas `6_Antigas_ativas`, `7_WOs_antigas_abertas`
- 59 WOs abertas de calibração (antigas) em 23 ativos; 13 delas "formais" (anual/semestral) e 46 de rotina (7D/14D/28D).
- **Duplicatas formais reais (10), todas balanças do laboratório Z26:** Z26-BL-006 (95096652, 08/10/2027, criada hoje), -026 (97833666, 23/12), -028 (91507058, 23/12), -030 (90812848, 23/12), -033 (94723889, 24/12), -034 (92828469, 24/12), -036 (98849425, 25/12), -038 (99308236, 25/12), -039 (98419741, 25/12), -040 (94063101, 25/12). Todas Unreleased, activity antiga `Y1ZSCALE-IN-INSPSCALE-OFCEL001` (336D serviços preventivos e calibração RBC); as 9 de dez/2026 foram criadas pelo EAMSCHED em 09/11 e caem no mesmo dia da nova WO. As 3 restantes dos "formais" não são activity de calibração (WO98151889 e WO90486409 em Z30-BL-001 e Z10-BL-A9: remoção da corrente; WO99218996 em BXC-Z28-BL-011: pesos estáticos).
- **35 ativos** têm activity antiga formal no Quasar (336D/364D/365D/728D, EXTERNO ou RBC) com Próxima Execução <= Cut Off da nova (34 já têm WO nova, 1 sem WO: BMF-Z03-BL-021, antiga 364D em 16/03/2027). Total de balanças com activity antiga formal: 52 de 59; 13 rotas têm peso com activity antiga (728D/364D, 134-007 próxima 15/06/2027).
- 22 ativos com 57 WOs antigas <= Cut Off, a maioria rotina (Z21-BL-*, AHDG-051X/Z35, ALDG-052X, ELFA-254, BXC-012, BMF-025, ESFA). Não são duplicatas formais, mas o form também as gera.
- Rotas de pesos (AR-...): nenhuma WO antiga aberta de calibração nos pesos associados.
- Ação: desativar/ajustar as activities antigas formais antes de novas gerações; cancelar as 10 WOs duplicadas do Z26 (ou as novas), conforme a decisão.

## 6. Último serviço real × Last Service v6 — aba `8_Ultimo_Servico`
- Fonte do "real": Quasar das activities antigas (11:09) e WOs concluídas do relatório (só >= 19/11).
- 61 com evidência formal: v6 posterior ao eAM em 57 (44 balanças + 13 rotas), anterior em 3, igual em 1; mediana v6 - eAM = +146 dias (de -29 a +510). **52 com divergência > 30 dias.**
- Sem último real no eAM: 28 (5 balanças, 22 rotas, semanal). Só referência curta (7D/14D/28D, não comparável): 6 balanças.
- 12 Last v6 no futuro (> 19/11/2026), como na análise anterior.
- Conclusão igual à anterior: o Last v6 é data rebalanceada; não confirmável contra o relatório de WOs atual.

## 7. Ações recomendadas
1. Não rodar o form de novo para as 86 activities já geradas; gerar só as 7 sem WO (antes conferir 232-001 no eAM).
2. Decidir os 39 ciclos extras fora do Cut Off (manter/cancelar) e a WO semanal faltante (20/01/2027).
3. Cancelar as 10 duplicatas do Z26 e desativar as 52+ activities antigas formais.
4. Conferir tipo REPAIR e Owning Department T801-CIVIL das WOs geradas.
5. Reexportar o Quasar (11:09 é anterior à geração) para ver Próxima/Dt Último atuais.
