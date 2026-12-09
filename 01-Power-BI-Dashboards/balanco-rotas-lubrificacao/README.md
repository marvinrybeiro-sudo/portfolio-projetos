# Dashboard de Balanceamento de H/H das Rotas de Lubrificação
> Dashboard Power BI e base simulada que mostram a carga semanal de homem-hora (H/H) das rotas de lubrificação por periodicidade e área, para equilibrar a programação da equipe.

- **Pasta original:** Dashboard Balanço de Rotas
- **Categoria:** 01-Power-BI-Dashboards
- **Período:** base de atividades de 25/06/2026 (com "Próxima Execução" a partir de jun/2026); `.pbix` de 30/10/2026
- **Status:** concluído como ferramenta de análise. Aparece em "Projetos do Estágio" como "Dashboard de Análise de Distribuição de H/H em Rotas de Lubrificação".

## Problema de negócio
As rotas de lubrificação (TEC-LUB) têm periodicidades diferentes (7 a 336 dias). Quando várias vencem na mesma semana, aparecem picos de H/H acima da capacidade da equipe e atrasos. Era preciso ver a carga futura semana a semana para redistribuir as datas.

## Solução
- Extração de todas as atividades de lubrificação do eAM (`allactivitieslub.xlsx`, aba `atividades`): schedule, ativo/rota, área, atividade, recurso, quantidade de técnicos, HH, intervalo, último serviço, próxima execução e status.
- Normalização da chave da rota (`asset_route_norm` / `Rota_Chave`) e da área (`area_code`), mais o cálculo de `HH_Total` (HH x técnicos), `Ano_Semana` e `Tipo_Intervalo`.
- **Simulação de recorrência** (aba `Simulacao`, cerca de 3.580 ocorrências): projeta cada atividade pela periodicidade e agrega em `Carga_Semanal` (Semana ISO x Periodicidade x HH).
- Aba `graficos`, com carga semanal simulada por semana ISO, segmentações e linha de **referência de 70 h/semana**.
- `Dashboard Balanceamento BI.pbix` consome essa base no Power BI.

## Tecnologias e ferramentas
Power BI Desktop · Excel (tabelas, segmentações, gráficos) · Oracle eAM (origem dos dados) · modelagem de carga por semana ISO

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  E[eAM: atividades TEC-LUB] --> X[allactivitieslub.xlsx<br/>atividades / Planilha1]
  X --> S[Simulacao: ocorrências<br/>data + k x período]
  S --> C[Carga_Semanal<br/>Semana ISO x Periodicidade]
  C --> G[graficos: ref. 70 h/sem]
  X --> P[Dashboard Balanceamento BI.pbix]
  C --> P
```

## Estrutura dos arquivos
- `projeto/Dashboard Balanceamento BI.pbix`: dashboard Power BI (binário, não aberto).
- `projeto/allactivitieslub.xlsx`: base e simulação, com as abas `atividades` (253 atividades), `Planilha1` (base tratada), `graficos`, `Simulacao` e `Carga_Semanal`.
- `projeto/dados-ficticios/gerar_dados_ficticios.py`: gera a base fictícia.

## Resultados e impacto (somente o que está documentado)
- A base cobre 253 atividades de lubrificação em 6 áreas: Clarificação 58, Utilidades 43, Precipitação 42, Calcinação 41, Digestão 41, Moagem 28. Na extração, 240 estavam "No Prazo" e 13 "Atrasado".
- As periodicidades mais comuns são 84D (63), 168D (57), 28D (53), 7D (41) e 336D (32).
- O deck "Projetos do Estágio" mostra a reestruturação das rotas por área (Digestão, Utilidades, Moagem), com "carga de H/H por rota regulada". Não há, nos arquivos, um número de antes e depois atribuído a este dashboard.

## Habilidades demonstradas
- Análise de capacidade e nivelamento de carga (H/H por semana ISO)
- Simulação de recorrência de manutenção preventiva
- Tratamento de extrações do eAM (normalização de chaves e áreas)
- Construção de dashboard Power BI para planejamento de manutenção

## Como apresentar em entrevista (STAR)
- **Situação:** as rotas de lubrificação, com periodicidades de 7 a 336 dias, criavam picos de H/H em algumas semanas e atrasos.
- **Tarefa:** dar visibilidade à carga futura da equipe para apoiar o balanceamento das rotas.
- **Ação:** extraí as 253 atividades do eAM, normalizei rotas e áreas, simulei as ocorrências futuras por periodicidade e montei a carga semanal contra uma referência de 70 h/semana, em Excel e Power BI.
- **Resultado:** o dashboard de distribuição de H/H foi apresentado entre os projetos do estágio e apoiou a separação de rotas por área (Digestão, Utilidades, Moagem). Os ganhos quantitativos ainda precisam ser confirmados com o Marvin.

## Sobre os dados deste repositório
`projeto/allactivitieslub.xlsx` é **fictícia**, gerada por `projeto/dados-ficticios/gerar_dados_ficticios.py` (semente fixa): 90 atividades de lubrificação com rotas `AR-<área>-nn-LUB-01` e atividades `ROTA-LUB-…`, nas mesmas abas (atividades, Planilha1, graficos, Simulacao, Carga_Semanal) e colunas da extração real do eAM. A simulação de recorrência e a carga semanal comparada com 70 h/semana seguem a mesma lógica. Os números citados neste README (253 atividades, distribuição por área) descrevem a base real. O `.pbix` não foi publicado.

Os binários originais (.pbix, .msapp, .pptx, .xlsb e as planilhas reais) **não foram publicados**. Nomes de pessoas, matrículas, e-mails, TAGs/Asset Numbers, códigos internos, valores e endereços internos foram substituídos por equivalentes fictícios (empresa = EmpresaX).
