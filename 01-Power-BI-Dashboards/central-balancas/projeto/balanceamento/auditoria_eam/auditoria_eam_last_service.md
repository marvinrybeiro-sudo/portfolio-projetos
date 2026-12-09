# Auditoria eAM (parte 4): Last Service do plano v6 × último serviço no eAM

Data das bases: 19/11/2026. Fontes: `WOs_contratada_c_cs_calib.xlsx` (ReportOutput, 75.289 WOs), `quasar_atividades_contratada_c_cs_calib.xlsx` (38.197 linhas), `asset_routes_cs_calib.xlsx`, `CARGA_SISTEMA_LAST_SERVICE-v6.xlsx` (col. K), planilha `02_ultimo_servico_95_activities.xlsx`. Nenhum arquivo existente foi alterado. Detalhe completo em `auditoria_eam_last_service.xlsx`.
Marcação: **FATO** = lido nas bases; **INFERÊNCIA** = interpretação minha.

## 1. Resposta curta
- **O Last Service sugerido da v6 NÃO coincide com o último serviço que o eAM registra.** FATO: das 54 balanças com referência no eAM, v6 é igual em 1, posterior em 45 e anterior em 8 (mediana +138,5 dias); nas 13 rotas de pesos com referência, v6 é sempre posterior (+24 a +379 dias). Contra o baseline (planilha): igual em 0 de 94; posterior em 75; anterior em 19. INFERÊNCIA: o Last v6 é uma data rebalanceada (Last + Period. = próxima desejada), não um registro do real.
- **O relatório de WOs não serve como histórico.** FATO: o parâmetro do relatório é `Sched Start Date = 11/01/2026`; só entram WOs agendadas de 01/11/2026 em diante. As WOs concluídas (Complete) são execuções de nov/2026.
- **A fonte útil de último serviço no eAM é o Quasar das activities ANTIGAS** (`Dt Ultimo Serviço`), não as 95 novas (vazias, confirmado).

## 2. O que o eAM tem (FATO)
| Fonte | Resultado |
|---|---|
| WOs das 95 Activities novas | **0** (activities criadas em 18/11/2026; nenhuma WO gerada) |
| WOs nas 35 rotas AR-... do plano | **0** (nenhuma WO de calibração de peso no relatório) |
| WOs nos 59 ativos-balança + prédio | 447 WOs; 18 de calibração concluídas, em 10 ativos; 63 de calibração abertas (54 Released, 9 Unreleased) em 23 ativos |
| Calibração Contratada-C concluída | 1: WO97428826 (Z16-BL-021, 11/11/2026). Em Z05-BL-003 há 2 corretivas "CALIBRAR BALANÇA" (05/11 e 12/11, esta "EMERG-"); as outras 15 são verificações 7D/14D/28D das activities antigas |
| Quasar, activities antigas | 54 de 59 balanças têm activity antiga de calibração/aferição com `Dt Ultimo Serviço` (48 anuais/semestrais, >=168D; 6 com intervalo curto 7D/14D ou WO). Sem referência: Z21-BL-013, Z34-BL-002 (ELGE), Z06-BL-009, Z26-BL-041, Z26-BL-042 |
| Rotas de pesos | 326 pesos nas 35 rotas; só 13 rotas têm um peso com activity antiga de calibração datada (pesos primário/secundário 134: `Y1ZTLNG-IN-GAUTSCHI500TON-148N01/N02`, 728D/364D). 22 rotas sem último serviço no eAM |
| Semanal (ROTA-CALIB-SEM-001) | Ativo eAM é o prédio BLDG-LC08-148-PE-003: nenhuma WO/atividade de certificados; Last v6 = 09/12/2026 (futuro) |

## 3. Distribuição dos Δ (dias, v6 − eAM; positivo = v6 mais novo que o eAM)
| Grupo | n | = 0 | 1 a 7 | 8 a 30 | 31 a 90 | 91 a 180 | > 180 | negativos | mediana |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Balanças (v6 − eAM) | 54 | 1 | 3 | 1 | 6 | 15 | 20 | 8 (de -1 a -61) | +138,5 |
| Rotas de pesos (v6 − eAM) | 13 | 0 | 0 | 2 | 4 | 4 | 3 | 0 | +116 |
| Todos (v6 − baseline) | 94 | 0 | 8 | 7 | 14 | 25 | 21 | 19 | +82,5 |
| baseline − eAM (sinal: baseline mais novo = +) | 67 | 9 | 6 | 0 | 4 | 6 | 9 | 33 | 0 |
Classificação v6 × WO concluída (10 ativos com WO de calibração): v6 = WO 1 (15C-017, 05/11); v6 posterior 1; v6 anterior 8; sem WO concluída 85. **Classificação v6 × eAM (95):** posterior 58 (45 balanças + 13 rotas), anterior 8, igual 1, sem último real no eAM 28 (5 balanças, 22 rotas, 1 semanal). (As faixas exatas por grupo estão na aba `2_Distribuicao`.)

## 4. WOs já geradas das atividades novas × próxima v6
FATO: nenhuma. A próxima das 93 activities novas no eAM é igual à v6; nas 2 rotas 232 difere +168 dias (intervalo 336, correção do usuário ainda sem reexportação). 18 activities têm próxima v6 até 31/12/2026 (aba `4_WOs_novas_vs_v6`); como não há WO, o eAM ainda não as gerou (INFERÊNCIA: depende do horizonte de geração do PM, não verificado).

## 5. Achados e riscos
1. **Last futuro (FATO):** 12 activities têm Last v6 posterior a 19/11/2026 (semanal 09/12; balanças ADM-Z11-BL-002E 24/11, MED-Z11-BL-002 30/11, ALDG-Z19-BL-013 03/12, BXC-Z28-BL-011 26/11, BXC-Z01-BL-022 01/12, COKE-Z24-BL-011 11/12, Z21-MF-002 07/12, ELFA-Z06-BL-001 08/12 e -003 24/11; rotas BXT-025-004 20/11 e AHDG-051X-002 04/12). É serviço que não aconteceu (INFERÊNCIA: o eAM pode aceitar, mas o histórico fica com um "último serviço" inexistente).
2. **v6 mais novo que o real (45+13 casos):** carregar o Last v6 empurra a próxima para depois da que o eAM já calcula (27 de 54 balanças têm a próxima da activity antiga anterior à v6). INFERÊNCIA: risco de calibração vencer (certificado) antes da próxima v6; ver decisão de "peso válido antes da balança".
3. **v6 mais antigo que o real (8 balanças):** Z05-BL-003 (-56 dias vs. WO emergencial de 12/11), ESFA-Z30-BL-001, AHDG-Z16-BL-011/-012, AHDG-Z35-BL-001 (referências de intervalo 7D/14D, não comparáveis: INFERÊNCIA), Z16-BL-021 (WO Contratada-C 11/11 contra v6 11/09), COAL-Z17-BL-011. Carregar o v6 antecipa a próxima.
4. **Duplicidade com activities antigas (FATO):** as activities antigas de calibração (7D, 14D, 28D, 84D, 336D etc.) continuam ativas nos mesmos ativos; 63 WOs de calibração abertas em 23 ativos. 11 estão vencidas (sched < 19/11) em 7 ativos; há 3 casos de WOs duplicadas no mesmo dia (Z03-BL-021: 2 em 10/11; Z03-BL-051: 3 em 05/11). A próxima das activities antigas cai a ±30 dias da v6 em 15 de 54 balanças. INFERÊNCIA: sem desativar/ajustar as antigas haverá calibração dupla.
5. **Baseline × eAM divergem em 36% (FATO; 24 de 67 com |Δ| > 30 dias; 38 de 67 dentro de 7 dias):** diferenças grandes em 232 (baseline 2026-09/10, eAM 2025-09), 254 (baseline 2026-10/11, eAM 2026-04), Z21-MF (eAM 2026-01 a 06). INFERÊNCIA: ou a atividade antiga não foi fechada após a calibração (eAM desatualizado) ou o baseline está adiantado; só o certificado resolve.
6. **Cobertura:** sem WOs para rotas e sem activity antiga de peso em 22 rotas: não há como validar o Last das rotas pelo eAM; só pelo baseline/certificados.

## 6. O que isso implica para carregar Last sugerido × real (apenas informe; a decisão é do usuário)
- Carregar o **sugerido v6**: preserva o balanceamento, mas o Last deixa de ser fato (58 posteriores, 12 no futuro) e o eAM mostrará serviço que não ocorreu.
- Carregar o **real**: o eAM só tem real confiável em 54 balanças (e ainda só 6 com data de calibração certificada recente); baseline e eAM divergem; o plano v6 teria de ser reprojetado a partir do real (próxima = real + Period.).
- As activities antigas precisam de decisão (desativar/transferir) para evitar WO duplicada.

## 7. Tabela por Activity/ativo (95)
Colunas: ativo/rota | tipo (bal/peso/sem) | período | Last v6 | baseline real | último real eAM | Δ v6−eAM (dias) | classe (*curto* = referência 7D/14D; fut = Last v6 > 19/11/2026). Versão completa (activity, WO, status, Δ vs. WO, próxima antiga, WOs abertas) na aba `1_Comparativo_95`.

| Ativo / rota | Tipo | Per. | Last v6 | Baseline | eAM | Δ | Classe |
|---|---|---:|---|---|---|---:|---|
| BLDG-LC08-148-PE-003 | sem | 7 | 09/12/26 | - | - | - | sem último real no eAM fut |
| SCAL-LC14-Z11-BL-002 | bal | 168 | 22/09/26 | 10/10/26 | 03/07/25 | 446 | posterior ao eAM (mais novo) |
| SCAL-LC14-Z11-BL-002E | bal | 84 | 24/11/26 | 18/09/26 | 02/07/25 | 510 | posterior ao eAM (mais novo) fut |
| SCAL-LC10-Z11-BL-002 | bal | 84 | 30/11/26 | 10/03/26 | 16/03/26 | 259 | posterior ao eAM (mais novo) fut |
| SCAL-LC10-Z11-BL-003 | bal | 168 | 04/09/26 | 10/03/26 | 16/03/26 | 172 | posterior ao eAM (mais novo) |
| SCAL-LC19-Z19-BL-013 | bal | 84 | 03/12/26 | 22/04/26 | 28/04/26 | 219 | posterior ao eAM (mais novo) fut |
| SCAL-LC19-Z19-BL-015 | bal | 84 | 10/11/26 | 22/04/26 | 28/04/26 | 196 | posterior ao eAM (mais novo) |
| SCAL-LC01-Z28-BL-011 | bal | 84 | 26/11/26 | 24/04/26 | 28/04/26 | 212 | posterior ao eAM (mais novo) fut |
| SCAL-LC01-Z01-BL-022 | bal | 84 | 01/12/26 | 14/10/26 | 10/10/26 | 52 | posterior ao eAM (mais novo) fut |
| SCAL-LC01-WT-Z01-017 | bal | 84 | 05/11/26 | 13/10/26 | 10/10/26 | 26 | posterior ao eAM (mais novo) |
| SCAL-LC15-Z17-BL-011 | bal | 84 | 12/10/26 | 28/10/26 | 10/11/26 | -29 | anterior ao eAM (mais antigo) |
| SCAL-LC15-Z17-BL-012 | bal | 84 | 09/10/26 | 16/10/26 | 21/10/26 | -12 | anterior ao eAM (mais antigo) |
| SCAL-LC23-Z24-BL-011 | bal | 84 | 11/12/26 | 27/04/26 | 28/04/26 | 227 | posterior ao eAM (mais novo) fut |
| SCAL-LC05-Z21-BL-004 | bal | 84 | 19/10/26 | 10/06/26 | 10/06/26 | 131 | posterior ao eAM (mais novo) |
| SCAL-LC05-Z21-BL-005 | bal | 84 | 04/11/26 | 09/06/26 | 11/06/26 | 146 | posterior ao eAM (mais novo) |
| SCAL-LC05-Z21-BL-007 | bal | 84 | 13/11/26 | 13/06/26 | 09/06/26 | 157 | posterior ao eAM (mais novo) |
| SCAL-LC05-Z21-BL-008 | bal | 84 | 12/11/26 | 10/06/26 | 09/06/26 | 156 | posterior ao eAM (mais novo) |
| SCAL-LC05-Z21-BL-010 | bal | 84 | 29/09/26 | 11/06/26 | 11/06/26 | 110 | posterior ao eAM (mais novo) |
| SCAL-LC05-Z21-BL-011 | bal | 84 | 13/11/26 | 12/06/26 | 11/06/26 | 155 | posterior ao eAM (mais novo) |
| SCAL-LC05-Z21-BL-013 | bal | 84 | 25/09/26 | 11/06/26 | - | - | sem último real no eAM |
| SCAL-LC05-Z21-MF-Z11-325 | bal | 84 | 07/12/26 | 10/06/26 | 22/01/26 | 319 | posterior ao eAM (mais novo) fut |
| SCAL-LC05-Z21-MF-Z15-325 | bal | 84 | 21/10/26 | 11/06/26 | 30/01/26 | 264 | posterior ao eAM (mais novo) |
| SCAL-LC05-Z21-MF-014-325 | bal | 84 | 19/11/26 | 21/07/26 | 10/06/26 | 162 | posterior ao eAM (mais novo) |
| SCAL-LC16-Z06-BL-001 | bal | 168 | 08/12/26 | 20/10/26 | 28/04/26 | 224 | posterior ao eAM (mais novo) fut |
| SCAL-LC16-Z06-BL-002 | bal | 168 | 14/07/26 | 20/10/26 | 28/04/26 | 77 | posterior ao eAM (mais novo) |
| SCAL-LC16-Z06-BL-003 | bal | 168 | 24/11/26 | 12/11/26 | 05/05/26 | 203 | posterior ao eAM (mais novo) fut |
| SCAL-LC16-Z06-BL-004 | bal | 168 | 03/11/26 | 20/10/26 | 05/05/26 | 182 | posterior ao eAM (mais novo) |
| SCAL-LC16-Z06-BL-005 | bal | 168 | 27/10/26 | 20/10/26 | 22/04/26 | 188 | posterior ao eAM (mais novo) |
| SCAL-LC16-Z06-BL-006 | bal | 168 | 11/08/26 | 19/08/26 | 14/04/26 | 119 | posterior ao eAM (mais novo) |
| SCAL-LC21-Z34-BL-002 | bal | 168 | 29/06/26 | 08/04/26 | - | - | sem último real no eAM |
| SCAL-LC11-Z05-BL-001 | bal | 168 | 15/10/26 | 08/10/26 | 10/09/25 | 400 | posterior ao eAM (mais novo) |
| SCAL-LC11-Z05-BL-002 | bal | 168 | 22/10/26 | 08/10/26 | 12/09/25 | 405 | posterior ao eAM (mais novo) |
| SCAL-LC11-Z05-BL-003 | bal | 168 | 17/09/26 | 12/11/26 | 24/09/25 | 358 | posterior ao eAM (mais novo) |
| SCAL-LC11-Z05-BL-004 | bal | 168 | 06/08/26 | 10/09/26 | 01/10/25 | 309 | posterior ao eAM (mais novo) |
| SCAL-LC06-Z06-BL-007 | bal | 168 | 31/07/26 | 27/10/26 | 22/04/26 | 100 | posterior ao eAM (mais novo) |
| SCAL-LC06-Z06-BL-008 | bal | 168 | 10/08/26 | 08/04/26 | 22/04/26 | 110 | posterior ao eAM (mais novo) |
| SCAL-LC06-Z06-BL-009 | bal | 168 | 07/07/26 | 27/10/26 | - | - | sem último real no eAM |
| SCAL-LC04-Z10-BL-A9 | bal | 84 | 30/10/26 | 21/10/26 | 11/11/26 | -12 | anterior ao eAM (mais antigo) *curto* |
| SCAL-LC04-Z30-BL-001 | bal | 84 | 05/10/26 | 09/04/26 | 13/11/26 | -39 | anterior ao eAM (mais antigo) *curto* |
| SCAL-LC20-Z16-BL-011 | bal | 168 | 16/11/26 | 15/09/26 | 10/11/26 | 6 | posterior ao eAM (mais novo) *curto* |
| SCAL-LC20-Z16-BL-012 | bal | 168 | 23/09/26 | 07/10/26 | 12/11/26 | -50 | anterior ao eAM (mais antigo) *curto* |
| SCAL-LC20-Z16-BL-021 | bal | 168 | 11/09/26 | 13/11/26 | 11/11/26 | -61 | anterior ao eAM (mais antigo) *curto* |
| SCAL-LC20-Z35-BL-001 | bal | 168 | 13/10/26 | 09/10/26 | 16/11/26 | -34 | anterior ao eAM (mais antigo) *curto* |
| SCAL-LC22-Z03-BL-021 | bal | 168 | 25/08/26 | 17/03/26 | 17/03/26 | 161 | posterior ao eAM (mais novo) |
| SCAL-LC22-Z03-BL-031 | bal | 168 | 29/09/26 | 24/03/26 | 24/03/26 | 189 | posterior ao eAM (mais novo) |
| SCAL-LC22-Z03-BL-041 | bal | 168 | 08/10/26 | 19/03/26 | 19/03/26 | 203 | posterior ao eAM (mais novo) |
| SCAL-LC22-Z03-BL-051 | bal | 168 | 01/10/26 | 26/03/26 | 26/03/26 | 189 | posterior ao eAM (mais novo) |
| SCAL-LC02-Z26-BL-006 | bal | 336 | 20/01/26 | 19/01/26 | 05/12/25 | 46 | posterior ao eAM (mais novo) |
| SCAL-LC02-Z26-BL-026 | bal | 336 | 08/05/26 | 20/01/26 | 21/01/26 | 107 | posterior ao eAM (mais novo) |
| SCAL-LC02-Z26-BL-027 | bal | 336 | 18/05/26 | 19/01/26 | 09/02/26 | 98 | posterior ao eAM (mais novo) |
| SCAL-LC02-Z26-BL-028 | bal | 336 | 13/03/26 | 20/01/26 | 21/01/26 | 51 | posterior ao eAM (mais novo) |
| SCAL-LC02-Z26-BL-030 | bal | 336 | 22/01/26 | 19/01/26 | 21/01/26 | 1 | posterior ao eAM (mais novo) |
| SCAL-LC02-Z26-BL-033 | bal | 336 | 02/03/26 | 19/01/26 | 22/01/26 | 39 | posterior ao eAM (mais novo) |
| SCAL-LC02-Z26-BL-034 | bal | 336 | 16/03/26 | 20/01/26 | 22/01/26 | 53 | posterior ao eAM (mais novo) |
| SCAL-LC02-Z26-BL-036 | bal | 336 | 29/01/26 | 19/01/26 | 23/01/26 | 6 | posterior ao eAM (mais novo) |
| SCAL-LC02-Z26-BL-038 | bal | 336 | 25/05/26 | 20/01/26 | 23/01/26 | 122 | posterior ao eAM (mais novo) |
| SCAL-LC02-Z26-BL-039 | bal | 336 | 22/01/26 | 19/01/26 | 23/01/26 | -1 | anterior ao eAM (mais antigo) |
| SCAL-LC02-Z26-BL-040 | bal | 336 | 23/01/26 | 19/01/26 | 23/01/26 | 0 | = eAM |
| SCAL-LC02-Z26-BL-041 | bal | 336 | 06/04/26 | 20/01/26 | - | - | sem último real no eAM |
| SCAL-LC02-Z26-BL-042 | bal | 336 | 22/01/26 | 20/01/26 | - | - | sem último real no eAM |
| AR-LC05-INST-Z21-001 | pes | 336 | 02/06/26 | 30/07/25 | 01/08/25 | 305 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-002 | pes | 336 | 30/06/26 | 16/07/25 | 01/08/25 | 333 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-003 | pes | 336 | 16/07/26 | 23/02/26 | 23/02/26 | 143 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-004 | pes | 336 | 28/07/26 | 23/02/26 | 23/02/26 | 155 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-005 | pes | 336 | 19/06/26 | 23/02/26 | 23/02/26 | 116 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-006 | pes | 336 | 31/08/26 | 13/07/26 | 12/06/26 | 80 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-007 | pes | 336 | 09/07/26 | 07/08/25 | 25/06/25 | 379 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-008 | pes | 168 | 21/07/26 | 23/02/26 | 12/06/26 | 39 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-009 | pes | 168 | 06/10/26 | 10/06/26 | 12/06/26 | 116 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-010 | pes | 168 | 04/08/26 | 10/06/26 | 12/06/26 | 53 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-011 | pes | 168 | 06/07/26 | 10/06/26 | 12/06/26 | 24 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-012 | pes | 168 | 31/08/26 | 09/06/26 | 12/06/26 | 80 | posterior ao eAM (mais novo) |
| AR-LC05-INST-Z21-013 | pes | 168 | 10/07/26 | 08/06/26 | 12/06/26 | 28 | posterior ao eAM (mais novo) |
| AR-LC11-INST-Z05-001 | pes | 168 | 24/07/26 | 22/10/26 | - | - | sem último real no eAM |
| AR-LC11-INST-Z05-002 | pes | 168 | 03/08/26 | 22/10/26 | - | - | sem último real no eAM |
| AR-LC16-INST-Z06-001 | pes | 336 | 26/10/26 | 16/09/25 | - | - | sem último real no eAM |
| AR-LC16-INST-Z06-002 | pes | 336 | 02/07/26 | 16/09/25 | - | - | sem último real no eAM |
| AR-LC16-INST-Z06-003 | pes | 336 | 05/06/26 | 23/09/25 | - | - | sem último real no eAM |
| AR-LC16-INST-Z06-004 | pes | 336 | 23/07/26 | 23/09/25 | - | - | sem último real no eAM |
| AR-LC16-INST-Z06-005 | pes | 336 | 13/01/26 | 30/09/25 | - | - | sem último real no eAM |
| AR-LC09-INST-Z03-001 | pes | 336 | 11/05/26 | 06/03/26 | - | - | sem último real no eAM |
| AR-LC09-INST-Z03-002 | pes | 336 | 28/09/26 | 06/03/26 | - | - | sem último real no eAM |
| AR-LC09-INST-Z03-003 | pes | 336 | 15/01/26 | 05/03/26 | - | - | sem último real no eAM |
| AR-LC09-INST-Z03-004 | pes | 336 | 20/11/26 | 05/03/26 | - | - | sem último real no eAM fut |
| AR-LC01-INST-Z01-001 | pes | 336 | 14/05/26 | 10/10/26 | - | - | sem último real no eAM |
| AR-LC01-INST-Z01-002 | pes | 336 | 09/03/26 | 10/10/26 | - | - | sem último real no eAM |
| AR-LC15-INST-Z17-001 | pes | 336 | 10/07/26 | 10/10/26 | - | - | sem último real no eAM |
| AR-LC19-INST-Z19-001 | pes | 336 | 12/02/26 | 20/12/24 | - | - | sem último real no eAM |
| AR-LC19-INST-Z19-002 | pes | 336 | 05/02/26 | 06/05/25 | - | - | sem último real no eAM |
| AR-LC04-INST-Z10-001 | pes | 336 | 22/01/26 | 12/09/25 | - | - | sem último real no eAM |
| AR-LC04-INST-Z30-001 | pes | 336 | 31/07/26 | 14/09/25 | - | - | sem último real no eAM |
| AR-LC20-INST-Z16-001 | pes | 336 | 31/03/26 | 10/04/26 | - | - | sem último real no eAM |
| AR-LC20-INST-Z16-002 | pes | 336 | 04/12/26 | 10/04/26 | - | - | sem último real no eAM fut |
| AR-LC20-INST-Z16-003 | pes | 336 | 17/04/26 | 22/04/26 | - | - | sem último real no eAM |
| AR-LC20-INST-Z35-001 | pes | 336 | 24/08/26 | 10/04/26 | - | - | sem último real no eAM |
