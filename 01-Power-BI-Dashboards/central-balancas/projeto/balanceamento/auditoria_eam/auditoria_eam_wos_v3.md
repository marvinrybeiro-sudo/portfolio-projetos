# Auditoria eAM (parte 6): delta do relatório de WOs, v3 (16:01) vs v2 (15:22)

Fontes: `basesorbit/WOs_contratada_c_cs_calib.xlsx` (16:01) contra o parse da v2 (15:22/15:24). Ligação por `Asset Activity` + `Asset Number`. Detalhe em `auditoria_eam_wos_v3.xlsx` (abas 1 a 5). Nenhum arquivo existente foi alterado.

## 1. Totais
- WOs: 58.900 (v2) -> **58.943** (+43 novas, 0 removidas).
- Status v2 -> v3: Released 50.047 -> 49.955; Complete 1.708 -> 1.832; Cancelled 3.267 -> 3.277; Unreleased 2.648 -> 2.647; Draft 1.160 -> 1.162; Closed 64, Cancelled By PM 5 e Complete - No Charges 1 sem mudança.
- Alteradas (campos-chave) em WOs que já existiam: 143 (132 de status: 120 Released->Complete, 10 Released->Cancelled, 1 Unreleased->Complete, 1 Complete->Released; 9 com Sched Start alterado; 5 com HH alterado). Nenhuma delas pertence às 95 atividades.

## 2. As 95 atividades
- **As 7 que estavam sem WO agora têm WO** (criador RAFAELA CAMPOS, 19/11 de 15:39 a 15:48, todas Released, REPAIR, T801-CIVIL, data = 1ª execução esperada):
  - Z21-BL-010: 97773220 (22/12/2026) e 92301433 (ciclo 2, 16/03/2027)
  - Z21-BL-008: 92430092 (04/02/2027)
  - Z21-BL-007: 96717595 (05/02/2027)
  - Z21-BL-011: 90901476 (05/02/2027)
  - BMF-Z03-BL-021: 90275235 (09/02/2027)
  - Z21-MF-014-325: 99401992 (11/02/2027)
  - rota 232-001: 98615458 (08/01/2027)
- Resultado: **95 de 95 atividades com WO** (WOs das 95: 131 -> 139, todas Released). As outras 88 atividades não mudaram (mesmos nº, status, datas, tipo e departamento).
- **Ciclos extras (39) não foram cancelados.** Passaram a 40: a Z21-BL-010 ganhou um ciclo 2 (16/03/2027, fora do Cut Off de 01/02/2027).
- **WO semanal de 20/01/2027: não criada.** Segue com 5 WOs (16/12/2026 a 13/01/2027).
- **As 10 duplicatas do Z26 continuam abertas** (todas Unreleased, activity `Y1ZSCALE-IN-INSPSCALE-OFCEL001`): 95096652, 97833666, -413, -414, 94723889, -780, 98849425, -205, -206, -207. Não foram canceladas nem alteradas.
- **Duplicatas novas: nenhuma.** A checagem por ativo e mesmo dia (activity de calibração antiga aberta vs nova) deu o mesmo resultado da v2 (1 caso, inalterado). As 8 WOs novas não conflitam com WOs antigas abertas.
- **Tipo e departamento:** inalterados no padrão; as 8 novas também saíram REPAIR e T801-CIVIL. Entre as 139 WOs: REPAIR/T801-CIVIL 131, ADMINISTRATIVE/T801-CIVIL 5, REPAIR/010A-MANUT 3.

## 3. Outras mudanças no relatório (fora das 95)
- 43 WOs novas: 8 são as das atividades acima (planejador); as outras 35 foram criadas por 15 pessoas diferentes (maioria 19/11 às 15h) e não ligam às 95 atividades nem a descrições de calibração dos ativos.
- 10 WOs canceladas por OLIVIA FONSECA (15:30 a 15:40), todas `Y1ZSTKR-PD-GAUTSCHI-134G01` (STKR-CAIS-Z21-MF-Z11-270 e -MF-010-270, dez/2026, criadas pelo EAMSCHED); a WO90692647 (CRAN-ESPC-106-PR-004) foi cancelada por BEATRIZ DUARTE às 15:22.
- 120 WOs de rotas e sensores foram concluídas hoje 15:19 a 15:51 (não são as 95).

## 4. Ações que continuam abertas
1. Cancelar as 10 duplicatas do Z26 (ou as novas) e desativar as activities antigas formais.
2. Decidir os 40 ciclos extras fora do Cut Off e criar a WO semanal de 20/01/2027.
3. Confirmar se REPAIR e T801-CIVIL são o desejado.
