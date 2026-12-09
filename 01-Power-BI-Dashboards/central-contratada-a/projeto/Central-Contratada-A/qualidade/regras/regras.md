# Catálogo de regras de negócio — Central Contratada-A

> Mantido pelo `qualidade-regras`. Uma linha por regra; cada regra tem teste em `test_regras.py` (`python -I qualidade/regras/test_regras.py`). Regra mudou? Atualize catálogo, teste e `qualidade/scripts/nucleo.py` **no mesmo passo**, com a data. Divergência entre este catálogo e o modelo é reportada, não resolvida em silêncio.

| Id | Regra (linguagem de negócio) | Onde vive no modelo | Decisão (data / fonte) | Teste |
|---|---|---|---|---|
| R01 | Situação do prazo: vencida (antes da referência), até N dias (hoje até hoje + N), em dia (depois), sem data | {medida `[Situação do Prazo]`} | exemplo — {data} | `R01_SituacaoDoPrazo` |
| R02 | "Esta semana" = de hoje até o domingo da semana ISO; subconjunto de "até N dias" | {medida} | exemplo — {data} | `R02_EstaSemana` |
| R03 | Flag de exclusão: 0/"Não"/"N"/"FALSE" = fora do BI inteiro; vazio = dentro | {função M `EhMantenivel`-like} | exemplo — {data} | `R03_FlagDeExclusao` |
| R04 | Chave aparada (espaço e NBSP) | {consulta M} | exemplo — {data} | `R04_ChaveELimpeza` |
| R05 | Datas: número de série e texto dd/mm/aaaa | {tipagem no M} | exemplo — {data} | `R05_Datas` |
| R06 | Cabeçalhos com sinônimos na trava de colunas | {`ColunasObrigatorias`} | exemplo — {data} | `R06_Sinonimos` |
| R07 | Fechamento vira texto AAAA-MM (aceita "2026-11", "2026/11", "11/2026", data ou número de série); inválido = vazio, contado no `[Aviso de Dados]` | função M `fnPeriodo` | modelo 29/11/2026 | `R07_Periodo` |
| R08 | Lançamentos: primeiro Hist_X, depois X; por Fechamento + chave vale a última linha (correção, P6); linha sem chave é descartada; cabeçalho obrigatório ausente = erro | `fnLancamentos`, `fnTabela` | coleta 29/11/2026 (premissa P6) | `R08_UltimaLinha` |
| R09 | Custo adicional = MAX(0, real − previsto) por linha; o previsto só conta na linha com custo real (P3) | `Fato_Execucao[Custo_Previsto]`, `[Custo_Adicional]` | usuário/GERAL 29/11/2026; P3 a confirmar | `R09_Custos` |
| R10 | Situação do prazo: término realizado − previsto (com hora) > 0 = atrasado; = 0 no prazo; < 0 adiantado; sem término = em aberto (P2, A4) | `Fato_Execucao[Situacao_Prazo]` | premissa P2 (A4) | `R10_SituacaoPrazo` |
| R11 | Chave aparada (espaço, NBSP, controle) e em maiúsculas | `fnChave` | modelo 29/11/2026 | `R11_Chave` |
| R12 | Número digitado como texto: com vírgula = pt-BR; sem vírgula = ponto decimal; inválido = vazio | `fnNumero` | modelo 29/11/2026 | `R12_Numero` |
| R13 | Saldo = Valor da OC − medido acumulado até o fechamento do contexto (P1) | `[Saldo do Contrato]` (`[Saldo HH]` saiu com o SOI em 30/11/2026) | brief rev. 4; P1 a confirmar | `Regressao_ReferenciaVigente` |
| R14 | Fechamento de 21 a 20; rótulo = mês do dia 20 (dia > 20 já é o mês seguinte) | `Dim_Periodo` | usuário 29/11/2026 | `R14_Fechamento2120` |
| R15 | Frentes fora do painel (hoje SOI): contrato e tag da frente saem dos cadastros; lançamentos dos contratos dessas frentes saem das fatos logo depois de ler; ID de contrato sem cadastro **não** sai. Nada é apagado da planilha | consultas M `Frentes_Fora`, `Contratos_Fora`, `fnLancamentos`, `Dim_Contrato`, `Dim_Tag`, `Fato_Execucao`, `Fato_Metas` | usuário 30/11/2026 (v2: "pode tirar SOI") | `R15_FrentesFora` |

Os ids R01–R06 vêm como **exemplo** do projeto de origem; apague os que não valem e acrescente os do seu domínio.

R07–R15 são do domínio Central Contratada-A. Testes em `test_regras_coleta.py` (`python -I qualidade/regras/test_regras_coleta.py`); réplica em `qualidade/scripts/reconcilia_coleta.py`.
