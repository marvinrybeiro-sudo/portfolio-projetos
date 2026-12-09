# Portfólio de Projetos: dados, BI e automação para manutenção industrial

Projetos de **Power BI, Power Apps, Power Automate e Python** feitos em estágio de planejamento de manutenção numa planta industrial. Eles cobrem a calibração de balanças, a lubrificação, os contratos de pintura e de andaimes, a hora extra e a rotina de gestão.

O desenvolvimento usou um **framework próprio para projetos com IA (Claude Code)**, com constitution, fases com gates, agentes especializados, skills e memórias. Cada projeto mantém os agentes e as skills que usou.

## ▶ Experimente os protótipos no navegador
**[Abrir a vitrine interativa](https://marvinrybeiro-sudo.github.io/portfolio-projetos/)**: uma página com os cases e protótipos que funcionam com dados fictícios. Os filtros, cartões e gráficos respondem como nos painéis originais.

| Demo | Case |
|---|---|
| [Demanda × capacidade de HH](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/central-balancas/projeto/prototipos/simulacao-dual/index.html?apresentacao) · [Programação semanal](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/central-balancas/projeto/prototipos/v3-programacao/index.html?apresentacao) · [Certificados](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/central-balancas/projeto/prototipos/certificados/index.html?apresentacao) | Central de Balanças |
| [Saldo e medição dos contratos](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/central-contratada-a/projeto/Central-Contratada-A/prototipos/visao-geral/index.html?apresentacao) | Central de Contratos (Contratada-A) |
| [Consumo × média contratual](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/dashboard-consumo-pintura/projeto/prototipos/visao-geral/index.html?apresentacao) | Consumo do Contrato de Pintura |
| [Visão mensal de andaimes](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/controle-andaimes/projeto/prototipos/visao-mensal/index.html?apresentacao) | Controle de Andaimes |
| [Fluxo antes × depois](https://marvinrybeiro-sudo.github.io/portfolio-projetos/03-Automacao-Power-Automate/cobranca-andaimes/projeto/projeto-cobranca-andaimes/documentos/fluxograma-melhoria-antes-depois.html?apresentacao) · [App do Kaizen](https://marvinrybeiro-sudo.github.io/portfolio-projetos/03-Automacao-Power-Automate/cobranca-andaimes/projeto/escopo-kaizen-app-andaimes/mvp-html/index.html?apresentacao) | Cobrança de Andaimes |
| [Sorteador de plantão](https://marvinrybeiro-sudo.github.io/portfolio-projetos/04-Python-e-Ferramentas/sorteador-plantao/projeto/sorteador/Sorteador_Plantao_PCS_2027.html?apresentacao) | Sorteador de Plantão |
| [Horizonte de 52 semanas](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/central-balancas/projeto/balanceamento/auditoria_eam/grafico_horizonte_v6.html?apresentacao) | Balanceamento da Calibração |
| [Visão geral da rotina](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/gerenciamento-da-rotina/projeto/prototipos/rotina-visao-geral/index.html?apresentacao) | Gerenciamento da Rotina |
| [Visão Operacional (árvore de ativos e agenda)](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/central-balancas/projeto/prototipos/visao-rotas/index.html?apresentacao) | Central de Balanças |
| [Retirada de óleo e graxa](https://marvinrybeiro-sudo.github.io/portfolio-projetos/02-Power-Apps/controle-materiais-central-lub/projeto/dashboard/Arquivos/prototipo-retirada-oleo-graxa.html?apresentacao) | Controle de Materiais |

**[Como os projetos foram feitos: o método com IA, explicado com animações](https://marvinrybeiro-sudo.github.io/portfolio-projetos/framework.html)**

> **Sobre os dados:** todo o conteúdo foi anonimizado. A empresa aparece como *EmpresaX*, as contratadas como *Contratada-A, B, C…* e as pessoas, TAGs e valores são fictícios. As planilhas foram regeradas por scripts `dados-ficticios/gerar_dados_ficticios.py`, com semente fixa. Os binários originais (.pbix, .msapp, .pptx) não foram publicados. Os números citados nos documentos são ilustrativos.

## Projetos

| Projeto | O que é | Stack principal |
|---|---|---|
| [Central de Balanças](01-Power-BI-Dashboards/central-balancas/) | Controle da calibração de balanças e pesos-padrão e da carga de HH contra a capacidade, com um estudo de balanceamento por otimização (MILP) | Power BI PBIP/TMDL, DAX, M + SharePoint REST, Deneb, Python (SciPy) |
| [Gerenciamento da Rotina](01-Power-BI-Dashboards/gerenciamento-da-rotina/) | Auditoria do painel legado (51 regras, 20 fontes) e reconstrução v2 alinhada à norma interna | PBIP/TMDL, DAX, M, Python |
| [Consumo do Contrato de Pintura](01-Power-BI-Dashboards/dashboard-consumo-pintura/) | Consumo mensal (R$, m², R$/m²) comparado à média contratual | PBIP, DAX, Deneb/Vega, Python |
| [Controle de Andaimes](01-Power-BI-Dashboards/controle-andaimes/) | Faturamento e custo de permanência dos andaimes, com modelo estrela e regras replicadas em Python com testes | Power Query, DAX, Python |
| [Central de Contratos (Contratada-A)](01-Power-BI-Dashboards/central-contratada-a/) | Acompanhamento por TAG do saldo das OCs, do custo adicional e do atraso | PBIP, DAX, Python |
| [Portal da Lubrificação](01-Power-BI-Dashboards/portal-lubrificacao-analise-oleo/) | Análises de óleo e gestão de vazamentos de lubrificante | Power BI, Excel, Forms |
| [Balanço de Rotas de Lubrificação](01-Power-BI-Dashboards/balanco-rotas-lubrificacao/) | Carga semanal de H/H das rotas de lubrificação comparada à referência | Power BI, Excel |
| [Controle de Materiais](02-Power-Apps/controle-materiais-central-lub/) | App de retirada de materiais da central de lubrificação e o dashboard que lê a mesma base | Power Apps, Excel Online, Power BI |
| [Cobrança de Andaimes](03-Automacao-Power-Automate/cobranca-andaimes/) | Fluxo mensal que cobra dos gerentes a decisão de desmontar ou manter cada andaime, com um **linter próprio de fluxos** | Power Automate, SharePoint, Outlook, Python |
| [Aprovação de Hora Extra](03-Automacao-Power-Automate/aprovacao-hora-extra/) | Diagnóstico e correção do fluxo Forms → SharePoint → 3 aprovações | Power Automate, Forms, Python |
| [Sorteador de Plantão](04-Python-e-Ferramentas/sorteador-plantao/) | HTML offline gerado por Python, com motor de regras em JS e sorteio reproduzível | Python, JavaScript |
| [Balanceamento da Calibração](05-Planilhas-e-Processos/balanceamento-calibracao-balancas/) | Plano anual de calibração: 7 cenários comparados e nenhuma semana acima da capacidade | Excel, Python |
| [Planilhas de Cadastro eAM](05-Planilhas-e-Processos/planilhas-cadastro-eam/) | Formulários padronizados para pedir cadastro de ativos, rotas e PMs no Oracle eAM | Excel, VBA |
| [Apresentações](06-Apresentacoes/apresentacoes-estagio/) | Resumo das apresentações do estágio | — |
| [Framework de projetos com IA](07-Frameworks-e-Metodologia/framework-projetos-com-ia/) | O método usado em todos os projetos: constitution, 6 fases com gates, agentes, skills e memórias | Claude Code, Markdown, Python |

## Como os projetos se conectam
- **Balanças:** o balanceamento gera o plano, as planilhas de cadastro levam esse plano ao eAM e a Central de Balanças acompanha a execução.
- **Andaimes:** o BI mede o custo de permanência, e o fluxo de cobrança age para reduzi-lo.
- **Lubrificação:** o controle de materiais, o portal de análise de óleo e o balanço de rotas.

## Estrutura de cada projeto
```
<projeto>/
├── README.md      contexto: problema, solução, stack, arquitetura e roteiro STAR
├── HISTORIA.md    histórico das sessões de trabalho
└── projeto/       código, modelos (PBIP/TMDL), fluxos, protótipos, .claude/ (agentes e skills) e dados fictícios
```
