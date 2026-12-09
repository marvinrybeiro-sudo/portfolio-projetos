# Dashboard Consumo Pintura

> ▶ **Demo interativa (dados fictícios):** [abrir no navegador](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/dashboard-consumo-pintura/projeto/prototipos/visao-geral/index.html?apresentacao) · [todos os cases](https://marvinrybeiro-sudo.github.io/portfolio-projetos/)

> Painel Power BI de página única que mostra o consumo mensal do contrato de pintura (R$, m², custo por m²) contra a média contratual, para o gestor decidir onde segurar ou liberar novas OS.

- **Categoria:** 01-Power-BI-Dashboards
- **Período:** iniciado em 29/10/2026; últimos registros em 03/11/2026 (`CLAUDE.md`, `pendencias.md`, `historico/`)
- **Status:** em andamento. Modelo conferido no Desktop pelo usuário em 30/10/2026 ("tudo ok"); página Visão geral gerada no PBIP em 03/11/2026, mas falta conferir no Desktop; QA, auditoria de design e publicação ainda pendentes.

## Problema de negócio
O contrato de pintura (EMPRESAX) tem valor total de R$ 24 milhões em 60 meses. O controle era uma planilha Excel no SharePoint (`Consumo Pintura.xlsx`), sobrescrita a cada mês e sem histórico, e o relatório anterior tinha 4 páginas e medidas sem uso. O gestor precisava ver, mês a mês e por área, quanto foi executado frente à média contratual para decidir onde segurar ou liberar novas ordens de serviço (OS) de pintura.

## Solução
- Brief de Discovery (`dashboard-brief.md`) com as perguntas Q1 a Q15 respondidas ou registradas como pendência. KPIs confirmados: Valor Executado (R$), m² executados, Custo por m² e Consumo vs média do contrato, sem metas inventadas.
- Modelo estrela em PBIP/TMDL: `f_os_fechamento` (1 linha por OS + mês de fechamento, chave `ChaveOSMes`), `f_itens_pintura`, `d_area`, `p_area` e `d_calendario`. A fonte é lida com `SharePoint.Contents` e uma trava de cabeçalhos obrigatórios (`ColunasObrigatorias`).
- Relatório reduzido para uma única página, Visão geral (decisão do usuário em 30/10/2026). Ela tem segmentadores nativos (Período, Área e Tag), uma tabela nativa com todos os fechamentos e 5 visuais Deneb (Vega): frase-resumo, cartões KPI, colunas mensais com a linha da média, barras por área e rodapé. Há também um pintor animado em SVG/SMIL.
- Protótipos em HTML/CSS/JS aprovados antes de qualquer visual (`prototipos/visao-geral`; a capa e a capa-kpis foram descontinuadas).
- Um gerador em Python (`deneb/gerar_pagina.py`) regrava a página do PBIP a partir das specs JSON e confere os campos contra o TMDL.
- Uma referência de validação foi calculada direto na planilha com Python sem dependências (`qualidade/`), mais scripts de drift, perfil e reconciliação.

## Tecnologias e ferramentas
Power BI Desktop (PBIP/PBIR, TMDL), Power Query (M) com SharePoint, DAX, Deneb (Vega/Vega-Lite), HTML/CSS/JS (protótipos), SVG/SMIL, Python (stdlib: gerador de páginas, leitor `xlsx_lite`, testes de regras, `vl-convert` para renderizar specs), Claude Code com agentes especialistas e o framework próprio de projetos com IA.

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  A[Consumo Pintura.xlsx<br/>SharePoint TIMEPLAN] -->|SharePoint.Contents + trava de cabeçalhos| B[stg_pintura]
  B --> C[f_os_fechamento<br/>646 fechamentos]
  B --> D[f_itens_pintura]
  C --> E[d_area / p_area / d_calendario]
  F[deneb/*.json specs] -->|gerar_pagina.py| G[Página Visão geral do PBIP]
  E --> G
  H[cópia local db_local/] -->|python -I qualidade/scripts| I[referencia-validacao.md]
  I -.confere.-> G
```

## Estrutura dos arquivos
- `projeto/CLAUDE.md`: contexto, regras do usuário e o estado de cada etapa com gate.
- `projeto/dashboard-brief.md`: Discovery (perguntas de negócio, KPIs, público, fontes).
- `projeto/pendencias.md`: pendências com dono e data, e o que falta validar no Desktop.
- `projeto/db_local/BI arquivos/`: PBIP (Report + SemanticModel em TMDL).
- `projeto/db_local/Consumo Pintura.xlsx`: planilha **fictícia** com as mesmas 33 colunas da fonte real (gerada por `projeto/dados-ficticios/gerar_dados_ficticios.py`).
- `projeto/dados-ficticios/`: gerador dos dados fictícios (semente fixa, `python -I`).
- `projeto/deneb/`: specs Vega, gerador da página, contrato de dados e testes de renderização.
- `projeto/prototipos/`: protótipos HTML (visao-geral, capa, capa-kpis, _modelo) e a animação do pintor.
- `projeto/historico/`: 13 registros datados de decisões e diagnósticos (29 e 30/10/2026).
- `projeto/qualidade/`: regras, testes, scripts (drift, perfil, reconciliação) e referência de validação.
- `projeto/00-constitution.md`, `01-guia-mestre.md`, `agents/`, `checklists/`, `templates/`, `workflows/`, `metodologia/`, `memoria-semente/`, `referencia-gerador/`, `.claude/agents` e `.claude/skills`: framework próprio de projetos com IA (ver abaixo).
- `projeto/marca-empresax/` e `projeto/design-system-empresax/`: tokens e design system da marca.

### Framework de projetos com IA (embutido)
O projeto nasceu do "kit de projeto de controle" do Marvin (`iniciar-projeto.py`). Ele traz uma constitution com 8 artigos inegociáveis (pergunta de negócio antes da métrica, modelo estrela, fonte única da verdade, sem invenção…) e um guia-mestre com 6 fases (Discovery, Modelo, DAX, Design, QA, Governança), cada uma com agente, template e checklist de gate. Sobre isso há a camada de etapas 0 a 7 do projeto de controle, agentes especialistas e squads (qualidade, portfólio) em `.claude/agents`, além de memórias semente com as regras do usuário (protótipo antes do visual, delegar a agentes, otimizar a carga, design system, não inventar números). Descrição completa em `07-Frameworks-e-Metodologia/framework-projetos-com-ia/README.md`.

## Resultados e impacto
Apenas o que está documentado:
- Referência de validação (proposta, 29/10/2026): 646 fechamentos de OS, 620 OS distintas, valores em R$ e m² que bateram com os cartões do Desktop, conforme o usuário em 30/10/2026 (neste repositório os valores financeiros aparecem reescalados; ver abaixo).
- O relatório passou de 4 páginas para 1 e 4 medidas sem uso foram removidas (48 medidas na pasta Visão Geral).
- Gerador validado: 14 visuais, 45 campos conferidos no TMDL, 18 JSON válidos nos schemas, 8 cenários renderizados e maior caminho do PBIP com 168 caracteres.
- Não há registro de publicação nem de métricas de uso.

## Habilidades demonstradas
- Discovery de requisitos e tradução de uma decisão de negócio em KPIs
- Modelagem dimensional (estrela) e TMDL/PBIP versionável
- Power Query com SharePoint otimizado e trava de esquema
- DAX (medidas de consumo, rótulos dinâmicos, flags de seleção)
- Visualização avançada com Deneb/Vega e formatação pt-BR sem depender de locale
- Prototipação HTML/CSS/JS e animação SVG
- Automação em Python (geração de relatório como código, validação de schema)
- Qualidade de dados (reconciliação, drift, perfil, testes de regras)
- Engenharia de prompts e orquestração de agentes de IA (Claude Code)

## Como apresentar em entrevista
- **Situação:** contrato de pintura de R$ 24 mi em 60 meses, controlado numa planilha sobrescrita todo mês, com um relatório de 4 páginas sem foco de decisão.
- **Tarefa:** dar ao gestor do contrato uma visão mensal do consumo contra a média contratual, por área, para decidir onde segurar ou liberar OS.
- **Ação:** conduzi o Discovery, corrigi o modelo (chave OS + mês, trava de cabeçalhos, SharePoint.Contents), prototipei em HTML antes de construir e passei a gerar a página do Power BI a partir de specs Deneb com um gerador Python, validando os números contra uma contagem independente feita na planilha.
- **Resultado:** painel de página única cujos números bateram com a referência no Desktop (646 fechamentos; valores financeiros omitidos). A conferência final no Desktop e a publicação ainda estão pendentes.

## Sobre os dados deste repositório
- **Todos os dados são fictícios.** A planilha `projeto/db_local/Consumo Pintura.xlsx` e o `projeto/prototipos/visao-geral/dados.js` são gerados por `python -I dados-ficticios/gerar_dados_ficticios.py` e `python -I prototipos/visao-geral/gera_dados.py` (na pasta `projeto/`), com semente fixa: 60 fechamentos de OS, 125 linhas, jan a out/2026, OS, WO, TAGs (`EQ-xxx-PIN-yy`) e solicitantes inventados.
- **Escala diferente da real:** o contrato fictício vale R$ 24 milhões em 60 meses (média de R$ 400.000/mês), e é esse o valor usado no DAX (`Media Mensal Contrato`), nas specs Deneb e nos protótipos. Nos documentos de histórico e de qualidade, os valores em R$ e m² do projeto real foram **reescalados por um fator fixo** e as TAGs/WOs trocadas por códigos fictícios; servem para mostrar o método e não batem com o conjunto fictício. A referência do conjunto fictício está no início de `projeto/qualidade/referencia-validacao.md`.
- Nome da empresa trocado por EmpresaX; site e pasta do SharePoint por marcadores (`contoso.sharepoint.com`, `TIMEPLAN`); o logotipo embutido no protótipo, nos SVGs do pintor e na medida HTML do modelo foi trocado por um selo "EmpresaX".
- **Não publicados:** o `.pbix` original, a planilha real, as capturas de tela (`capturas/`) e os backups. O PBIP publicado é a versão em texto (TMDL/PBIR); para abri-lo no Power BI Desktop é preciso apontar os parâmetros de SharePoint para uma cópia da planilha fictícia.
