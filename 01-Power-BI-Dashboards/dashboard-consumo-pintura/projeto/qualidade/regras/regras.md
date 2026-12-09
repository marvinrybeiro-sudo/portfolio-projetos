# Catálogo de regras de negócio — Dashboard Consumo Pintura

> Mantido pelo `qualidade-regras`. Uma linha por regra; cada regra tem teste em `test_regras.py` (`python -I qualidade/regras/test_regras.py`). Regra mudou? Atualize catálogo, teste e `qualidade/scripts/nucleo.py` **no mesmo passo**, com a data. Divergência entre este catálogo e o modelo é reportada, não resolvida em silêncio.

| Id | Regra (linguagem de negócio) | Onde vive no modelo | Decisão (data / fonte) | Teste |
|---|---|---|---|---|
| R01 | Situação do prazo: vencida (antes da referência), até N dias (hoje até hoje + N), em dia (depois), sem data | {medida `[Situação do Prazo]`} | exemplo — {data} | `R01_SituacaoDoPrazo` |
| R02 | "Esta semana" = de hoje até o domingo da semana ISO; subconjunto de "até N dias" | {medida} | exemplo — {data} | `R02_EstaSemana` |
| R03 | Flag de exclusão: 0/"Não"/"N"/"FALSE" = fora do BI inteiro; vazio = dentro | {função M `EhMantenivel`-like} | exemplo — {data} | `R03_FlagDeExclusao` |
| R04 | Chave aparada (espaço e NBSP) | {consulta M} | exemplo — {data} | `R04_ChaveELimpeza` |
| R05 | Datas: número de série e texto dd/mm/aaaa | {tipagem no M} | exemplo — {data} | `R05_Datas` |
| R06 | Cabeçalhos com sinônimos na trava de colunas | {`ColunasObrigatorias`} | exemplo — {data} | `R06_Sinonimos` |
| R07 | {regra do seu domínio: vínculo pai/filho, tag, cadência, capacidade…} | | | |

Os ids R01–R06 vêm como **exemplo** do projeto de origem; apague os que não valem e acrescente os do seu domínio.
