# Central Contratada-A

> ▶ **Demo interativa (dados fictícios):** [abrir no navegador](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/central-contratada-a/projeto/Central-Contratada-A/prototipos/visao-geral/index.html?apresentacao) · [todos os cases](https://marvinrybeiro-sudo.github.io/portfolio-projetos/)

> Painel Power BI (em construção) para acompanhar os contratos de manutenção industrial com uma contratada (Tanques e Vasos, Troca de Tubos) tag a tag: saldo das OCs, custo previsto × real, atrasos, impacto em horas e justificativas. Inclui uma planilha de coleta mensal padronizada, gerada por Python, que a contratada preenche.

- **Pasta original:** Downloads\CentralContratada-A
- **Categoria:** 01-Power-BI-Dashboards
- **Período:** 29/11/2026 (início, a partir do kit de projeto de controle) a 30/11/2026 (último registro: v2 do escopo). A cópia da planilha de controle é de 16/11/2026.
- **Status:** protótipo em andamento. O modelo semântico (etapas 2 e 3) está construído e conferido por réplica, mas falta validar no Desktop. Os protótipos HTML v1 ficaram aguardando aprovação e depois foram superados pela v2. O relatório Power BI ainda está **vazio**: nenhum visual foi criado. O repositório git existe, mas **não tem nenhum commit**.

## Problema de negócio
A gestão dos contratos Contratada-A × EmpresaX (Tanques e Vasos, Troca de Tubos, Hidrojato e SOI) dependia de uma planilha de controle de produtividade. O objetivo declarado no brief é "saber quais tags pedem atenção no fechamento (custo além do previsto, atraso, impacto em horas) e, em cada uma, o que aconteceu e por quê", para conferir e cobrar a contratada. Também é preciso acompanhar o consumo do saldo das OCs.

## Solução
- **Discovery documentado** (`decisoes/dashboard-brief.md`, rev. 5) com perguntas de negócio, escopo por contrato e as perguntas em aberto (V1 a V5, P1 a P7, T1 a T5). Não foi criado nenhum KPI sem regra do usuário.
- **Planilha de coleta mensal** (`coleta/gerar_planilha_coleta.py`): gera `Contratada-A - Fechamento Mensal.xlsx` com tabelas nomeadas, fechamento de 21 a 20, histórico em abas ocultas `Hist_*`, proteção leve e nenhum campo calculado digitado. Acompanham um roteiro de preenchimento para a contratada (MD/PDF) e um vídeo.
- **Modelo semântico PBIP/TMDL** (`pbi/`): na v2, 4 dimensões e 5 fatos, 13 relacionamentos 1:N e 33 medidas. A fonte é escolhida pelo parâmetro `Origem_Fonte` (Local ou SharePoint), com trava de cabeçalhos obrigatórios (`ColunasObrigatorias`).
- **v2 por tag (ADR-003):** foco em TV e TT, com navegação macro (quais tags pedem atenção) → drill-through → micro (o que aconteceu na tag).
- **Protótipos HTML v1** (`prototipos/visao-geral`, `frentes`, `tanques-vasos`) com variações A/B e capturas em `qualidade/snapshots/`.
- **Qualidade de dados:** scripts de perfil, drift, regras (pytest) e reconciliação da coleta contra a referência (`qualidade/`).
- **Briefing em áudio** do Hidrojato (21 min) transcrito localmente com faster-whisper (`historico/`).
- Reaproveita o **framework-bi-v2** extraído do projeto Central de Balanças: constituição, agentes, skills, gerador Deneb de referência e design system.

## Tecnologias e ferramentas
Power BI (PBIP/TMDL), Power Query M, DAX, Python (openpyxl, geração de Excel, scripts de reconciliação e testes), Excel (tabelas nomeadas, proteção), HTML/CSS/JS (protótipos), Vega/Deneb (planejado), faster-whisper (transcrição local), SharePoint (fonte futura), Git e Claude Code (agentes e skills em `.claude/`).

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  P[Planilha de controle da contratada - cópia 16/11] -->|carga inicial| G[gerar_planilha_coleta.py]
  G --> C[Contratada-A - Fechamento Mensal.xlsx]
  K[Contratada preenche o mês 21 a 20] --> C
  C -->|Origem_Fonte = Local / SharePoint| PQ[Power Query M + trava de cabeçalhos]
  PQ --> M[Modelo: 4 dim, 5 fatos, 33 medidas]
  M -.após protótipo aprovado.-> R[Relatório macro por tag → micro da tag]
  C --> Q[qualidade/reconcilia_coleta.py → referencia-validacao.md]
```

## Estrutura dos arquivos
- `projeto/Central-Contratada-A/CLAUDE.md`: contexto, regras do usuário e estado de cada etapa.
- `projeto/Central-Contratada-A/pendencias.md`: 13 pendências abertas, com dono e data, e o roteiro de validação no Desktop (D1 a D13).
- `projeto/Central-Contratada-A/decisoes/`: `dashboard-brief.md` (rev. 5), ADR-000 (modelo), ADR-001 (Deneb), ADR-002 (design system) e ADR-003 (v2 por tag).
- `projeto/Central-Contratada-A/pbi/`: projeto Power BI (modelo TMDL; relatório vazio).
- `projeto/Central-Contratada-A/coleta/`: gerador da planilha de coleta, a planilha, o roteiro e o vídeo para a contratada.
- `projeto/Central-Contratada-A/templates/`: `data-model-tmpl.md` e `measures-catalog-tmpl.md`, com o modelo e as medidas documentados.
- `projeto/Central-Contratada-A/prototipos/`: protótipos HTML v1 e o modelo-base.
- `projeto/Central-Contratada-A/qualidade/`: referência de validação, regras, testes, scripts e snapshots.
- `projeto/Central-Contratada-A/historico/`: transcrição do briefing do Hidrojato.
- `projeto/Central-Contratada-A/db_produtividade/`: planilhas de origem e o áudio do briefing (`.m4a`).
- `projeto/Central-Contratada-A/referencia-gerador/`, `metodologia/`, `memoria-semente/`, `.claude/`: material herdado do kit/framework.
- `projeto/db_produtividade/`: **duplicata** da planilha que também está em `Central-Contratada-A/db_produtividade/` (mesmo hash SHA-256).
- `projeto/framework-bi-v2/`: **duplicata** do `framework-bi-v2` de CentralBalancas (219 arquivos, mesmos caminhos e tamanhos).

## Resultados e impacto
Somente o que está documentado. Não há resultado de negócio, porque o painel ainda não foi entregue.
- A réplica do modelo bate com a referência v2, com saldo total de 86.750.671,93 (`CLAUDE.md`, etapa 3). A conferência no Desktop está pendente.
- O perfil dos dados (TV, ano até 2026-10) encontrou custo adicional em 15 das 34 tags. Uma única tag concentra cerca de 62% do adicional do ano, e há algum atraso em 27 das 34 tags. Esses números estão no `dashboard-brief.md` como base para definir o critério de atenção.

## Habilidades demonstradas
- Discovery e levantamento de requisitos com rastreabilidade (brief, ADRs, perguntas abertas)
- Desenho de processo de coleta de dados com fornecedor (planilha padronizada, roteiro, vídeo)
- Automação de Excel com Python (openpyxl, tabelas nomeadas, histórico, proteção)
- Modelagem estrela e DAX em PBIP/TMDL, com parâmetro de fonte Local/SharePoint
- Qualidade de dados: perfil, regras testadas, reconciliação e referência de validação
- Gestão de mudança de escopo (v1 → v2) registrada em ADR
- Prototipagem HTML antes do Power BI
- Reuso de framework próprio entre projetos

## Como apresentar em entrevista
- **Situação:** contratos de manutenção industrial com uma contratada eram acompanhados por uma planilha de produtividade, sem visão por tag de custo adicional, atraso e justificativa.
- **Tarefa:** criar um painel para conferir e cobrar a contratada no fechamento mensal, começando por uma coleta de dados confiável.
- **Ação:** conduzi o discovery, gerei por Python uma planilha de coleta padronizada com roteiro para a contratada, modelei o PBIP/TMDL (4 dimensões, 5 fatos, 33 medidas) com trava de cabeçalhos, reconciliei os números contra a planilha e registrei a mudança de escopo para a v2 por tag num ADR.
- **Resultado:** modelo e medidas conferidos por réplica, prontos para validar no Desktop. O relatório depende da aprovação dos protótipos e das respostas de negócio (projeto em andamento; sem resultado medido ainda).

## Sobre os dados deste repositório
- **Todos os dados são fictícios.** `projeto/dados-ficticios/gerar_dados_ficticios.py` (semente fixa, `python -I`) cria a planilha de controle fictícia, com as mesmas abas e colunas da original, e roda o gerador do próprio projeto (`coleta/gerar_planilha_coleta.py`), que monta `coleta/Contratada-A - Fechamento Mensal.xlsx`, a fonte do modelo. Os `dados.js` dos protótipos foram regerados a partir dela.
- As tags são genéricas (`EQ-110-TQ-01`), os valores em R$ estão em outra escala e o período foi mantido. Os valores e as tags citados nos documentos (brief, pendências, referência de validação) foram trocados ou multiplicados por um fator, então são ilustrativos e não batem com os dados gerados.
- Os nomes das empresas foram substituídos (EmpresaX, Contratada-A, Contratada-B). O áudio, o vídeo e a transcrição da reunião interna não foram publicados, nem os binários originais (`.xlsx`, `.pdf`, `.pptx`).

