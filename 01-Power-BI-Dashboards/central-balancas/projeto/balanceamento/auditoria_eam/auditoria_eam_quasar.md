# Auditoria eAM (parte 2): base Quasar x plano v6

Data: 19/11/2026. Detalhe por Activity em `auditoria_eam_quasar.xlsx` (abas Resumo, Activities, Divergencias).

## Granularidade
- ReportOutput: 38.197 linhas; 95 com Recurso CS-CALIB, todas do projeto (Y1ZSCAL-CA-CONTRATADAC-*, Y1ZROUT-CA-ROTA-*, Y1ZBLDG-SR-CONTRATADAC-REF-INST001). Nenhuma atividade CS-CALIB fora do projeto; nenhuma atividade do projeto com outro recurso.
- **Chave: coluna `Atividade`** (o `Schedule Name` e outro codigo, ex. Y1ZAR-ELFA-INST-Z06-005). **1 linha por Activity** (95 x 1): a rota de pesos NAO expande por peso; o `Número do Ativo` e a propria Asset Route (AR-*), igual a chave do plano. Balancas: Numero do Ativo = Asset Number do plano. Unica excecao: BLDG semanal, ativo BLDG-LC08-148-PE-003 (predio) x chave virtual ROTA-CALIB-SEM-001 do plano.
- Nenhuma normalizacao de hora foi necessaria para o resultado: todas as Proximas Execucoes sao 08:30; comparei por dia (data sem hora).

## Resultado
| Classe | Activities |
|---|---:|
| Data confere (Prox. eAM = Last v6 + Period.) | 93 |
| Last Service difere | 0 |
| So a proxima difere | 2 |
| Sem linha no Quasar | 0 |
| Quasar sem plano | 0 |

Outros campos: HH igual 95/95; Qtde Tecnicos = Pessoas 95/95; Op 10 / Seq Res 10 em todas; Status "No Prazo" em 95; Intervalo = Period. em 93.

**Dt Ultimo Servico esta vazia nas 95 linhas** do Quasar: nao da para comparar diretamente com o Last Service v6 nem com o real do baseline. Usei o **ultimo implicito** (Proxima Execucao - Intervalo): igual ao Last v6 (K) em 93 de 95 (delta 0 dia). Nas 2 divergentes o implicito difere de K em 168 dias.

Delta Proxima eAM - Proxima v6 (dias): 93 com 0; 2 com +168 (min 0, max 168, mediana 0).

## Divergencias (ranking)
| Activity | Last v6 | Period. plano | Intervalo eAM | Prox. v6 | Prox. eAM | Delta |
|---|---|---:|---:|---|---|---:|
| Y1ZROUT-CA-ROTA-RED-INSTZ05-001 (balanca Z05-BL-003) | 24/07/2026 | 168 | 336 | 08/01/2027 | 25/06/2027 | +168 |
| Y1ZROUT-CA-ROTA-RED-INSTZ05-002 (balanca Z05-BL-004) | 03/08/2026 | 168 | 336 | 18/01/2027 | 05/07/2027 | +168 |

Nas duas, a descricao no eAM diz "168D ROTA SEMESTRAL", mas o campo Intervalo em Dias esta 336 (Prox. eAM = Last v6 + 336 exatos).

## Hipoteses (inferencia, nao confirmada)
1. **A carga no eAM usou o Last Service sugerido da v6** (93/93 conferem ao dia, inclusive datas bem distintas do baseline). Forte evidencia.
2. As 2 rotas 232: intervalo cadastrado errado (336 no lugar de 168) no schedule do eAM, ou herdado de template anual. Nao e erro de carga de data. Se o eAM esta correto, o plano v6 tem Period. errado.
3. Fuso/recalculo do eAM: descartados (hora uniforme 08:30, delta 0 em dias).
4. Dt Ultimo Servico vazia: provavelmente o relatorio mostra a data da ultima OS executada (nenhuma ainda), nao o Last Service carregado — inferencia.

## Contexto baseline (ATIVIDADESBASELINE)
O baseline traz a data real de ultima calibracao (94 linhas; semanal ausente). Last v6 x ultimo real: mediana +82,5 dias (min -215, max +419), nenhum igual: o v6 deslocou as datas de proposito (balanceamento). Proxima eAM x proxima baseline: mediana -62 dias, 0 iguais.

## Verificacao sugerida
Corrigir o Intervalo das Activities INSTZ05-001/-002 no eAM (168) e re-exportar; depois pedir o Dt Ultimo Servico para confirmar a hipotese 1.
