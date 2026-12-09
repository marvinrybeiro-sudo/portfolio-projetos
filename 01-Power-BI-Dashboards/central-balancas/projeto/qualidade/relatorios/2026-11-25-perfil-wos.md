# Perfil do novo relatório de WOs (25/11/2026)

Fonte: `basesorbit\WOs_contratada_c_cs_calib.xlsx` (25/11/2026 09:23; relatório "XXEAM Work Order Operation Resources - New", filtro Resource Code = CS-CALIB). Cruzado com `quasar_atividades_contratada_c_cs_calib.xlsx` e `activitiesroutings_cscalib.xlsx` (23/11): 95 atividades, sendo 59 SCAL, 35 ROUT e 1 BLDG. Somente leitura, sem alteração no PBIP. Dados reais: manter só nesta pasta local.

## Resumo
Base limpa: nenhum achado BLOQUEIA. Em relação ao relatório antigo, três mudanças relevantes: (1) o relatório não traz mais a coluna `Cycle Id` (ATENÇÃO para o modelo); (2) as 10 duplicatas do Z26 sumiram porque o filtro por recurso as exclui; (3) uma WO teve o HH alterado de 3,5 para 7 em 25/11, o que muda o total de HH. Fora isso os números batem.

## Números
| Item | Antigo | Novo (25/11) |
|---|---:|---:|
| WOs (linhas) | 139 (+10 duplicatas) | **139** (a aba tem 140 linhas: 1 linha vazia no fim) |
| Atividades com WO | 95/95 | 95/95 |
| Status | todas Released (+10 Unreleased duplicatas) | todas Released (139) |
| Recurso | CS-CALIB | CS-CALIB em 139/139 (1 único valor) |
| Ciclos extras (2ª WO) | 40 | 40 (SCAL/ROUT; 54 atividades com 1 WO, 40 com 2, BLDG com 5) |
| HH total das WOs | 780,5 | **784,0** (+3,5) |
| HH do 1º ciclo por atividade | 500,5 | 500,5 |
| Duplicatas do Z26 | 10 | **0** |
| `Cycle Id` | presente | **ausente** |

## Achados
| # | Gravidade | Achado | Quem corrige / ação |
|---|---|---|---|
| 1 | ATENÇÃO | **Coluna `Cycle Id` não existe** no novo relatório (nenhuma coluna com "Cycle"). O modelo (`Fato_WO[CicloNumero]`/`CicloExtra`, `WOs_Base`) precisa derivar o ciclo pela data (Próxima + (n−1) × Intervalo). Conferido aqui: 0 desvios de data em 139 WOs, então a derivação por data funciona. | Modelo: confirmar que as colunas de ciclo não dependem de `Cycle Id` antes de trocar o arquivo (trava de colunas obrigatórias). Não alterado. |
| 2 | ATENÇÃO | **WO 97409549** (`Y1ZSCAL-CA-CONTRATADAC-RED-INST017`, SCAL-LC21-Z34-BL-002, 14/12/2026) tem 7 HH, mas Quasar e Usage da rota dizem 3,5 HH (1 técnico). Alterada em 25/11 08:30. É a única divergência de HH em 139 (antes 0). Efeito: 784 em vez de 780,5 HH, e a Cobertura/Planejado do dia 14/12 sobe 3,5 HH. | Usuário no eAM: corrigir a WO para 3,5 HH ou atualizar a atividade (HH da balança vale para as próximas WOs). |
| 3 | INFO | Duplicatas: 0 de Work Order No, 0 de WO × recurso, 0 de ativo + data. As 10 WOs Unreleased do Z26 (95096652, 97833666 etc.) não aparecem mais. Provável causa: não têm recurso CS-CALIB ou o relatório "Operation Resources" só lista operações com o recurso. Não significa que foram canceladas no eAM. | Confirmar no eAM se continuam abertas (ação 1 da auditoria v3 segue válida). Se o modelo lia essas duplicatas para `Fato_WO_Duplicata`, ela ficará vazia. |
| 4 | INFO | Chaves: 0 órfãs (todo `Asset Activity` está nas 95), 0 atividades sem WO, 0 WO sem Asset Activity, `Asset Number` da WO = `Número do Ativo` do Quasar em 139/139. 1 ativo por atividade. | Nada a fazer. |
| 5 | INFO | Vazios: só a linha final em branco. `Operation Status`, `Update Source`, `Activity`, `Phantom`, `Operation Actual Comp Date` vazios em todas (sem WO concluída ou iniciada). `Moh - Major Works Category`, `Planned Duration`, `Moh - Shutdown Event` e `Budget Category` preenchidos só nas 2 WOs atípicas (item 9). | Ignorar a linha vazia na leitura (já deve ser filtrada por `Work Order Number`). |
| 6 | INFO | Datas: Sched Start ≤ Completion em 139/139; Start = WO Sched = Res Usage = OP Sched em todas; nenhuma WO no passado nem concluída; intervalo 14/12/2026 a 05/11/2027, sempre às 08:30. Nenhuma Próxima Execução vencida no Quasar (0 atrasadas). Duração = HH em todas (1 operação, 1 unidade). | Nada a fazer. |
| 7 | INFO | Ciclos: 1ª WO = Próxima Execução do Quasar em 95/95; 2ª WO = +Intervalo em 40/40 (mar a out/2027, todas depois do Cut Off de 01/02/2027, como antes; ainda não foram canceladas). | Usuário: decidir os 40 ciclos extras (ação 2 da auditoria v3). |
| 8 | INFO | Semanal (BLDG, `Y1ZBLDG-SR-CONTRATADAC-REF-INST001`, 7 HH): 5 WOs (16/12, 23/12, 30/12, 06/01, 13/01). A WO de 20/01/2027 continua sem existir. A 96921039 foi atualizada em 25/11 08:26 (recebeu Budget Category e Planned Duration = 1; sem mudança de data ou HH). | Usuário: criar as WOs seguintes se quiser cobertura contínua. |
| 9 | INFO | 3 WOs com departamento 010A-MANUT (= Asset Owning Department) e as demais T801-CIVIL (136); 2 WOs trazem `Budget Category` "Strategic - PDM Program Spend (B)" e texto 'None' em outros campos. `Moh - Major Works Category`='None' (texto) em 2 linhas: tratar como vazio. | Modelo: tratar 'None' como nulo. |
| 10 | INFO | Texto: 0 valores com espaço nas bordas ou NBSP. `Work Order Number` é texto (139), não número. Recurso: 1 valor distinto, nenhuma WO com mais de um recurso. Status inesperados: nenhum. Criada por RAFAELA CAMPOS em 19/11 (139), 137 sem alteração posterior. | Nada a fazer. |
| 11 | INFO | HH: valores 7 (96), 3,5 (22), 1 (11), 2,5 (4), 2 (2), 1,5 (2), 4 (1), 3 (1); sem negativos nem zero. Quasar HH = Usage em 95/95. | Nada a fazer. |

## O que mudou frente ao relatório antigo
1. Sem `Cycle Id`.
2. Sem as 10 duplicatas Unreleased do Z26 (filtro por recurso).
3. HH total 784 (era 780,5) pela WO 97409549 (7 HH contra 3,5 da atividade).
4. Semanal: mesma situação (5 WOs, falta 20/01/2027); 96921039 atualizada em 25/11.
5. Iguais: 139 WOs, 95/95 com WO, todas Released, 40 ciclos extras, 500,5 HH por ciclo, 0 desvios de data, 0 atrasadas.

## Ações sugeridas
1. (Modelo) Verificar a dependência de `Cycle Id` em `WOs_Base`/`Fato_WO` antes de apontar para este arquivo; ciclo por data funciona.
2. (Usuário, eAM) Acertar o HH da WO 97409549.
3. (Usuário, eAM) Confirmar o destino das 10 duplicatas do Z26 e decidir os 40 ciclos extras e a WO semanal de 20/01.
4. (Modelo) Tratar 'None' em texto como vazio e ignorar a linha em branco final.
