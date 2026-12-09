# Central de Balanças

> ▶ **Demo interativa (dados fictícios):** [abrir no navegador](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/central-balancas/projeto/prototipos/simulacao-dual/index.html?apresentacao) · [todos os cases](https://marvinrybeiro-sudo.github.io/portfolio-projetos/)

> Relatório Power BI (PBIP) que centraliza o controle de calibração das balanças e dos pesos-padrão de uma planta industrial e planeja a carga de trabalho do técnico de calibração contra a capacidade semanal, com visuais Deneb/Vega gerados por Python e um estudo de balanceamento por otimização (MILP).

- **Pasta original:** Downloads\CentralBalancas (snapshot de handoff em Downloads\CentralBalancas-HANDOFF-2026-12-05)
- **Categoria:** 01-Power-BI-Dashboards
- **Período:** 14/10/2026 (brief citado no handoff) a 05/12/2026 (pacote de handoff). Cópia de trabalho criada em 19/10/2026; commits no git entre 23/11 e 29/11/2026.
- **Status:** em andamento, perto da entrega. 6 páginas geradas no `pbip-dual`; só a página Certificados foi validada no Desktop pelo dono (05/12/2026). Várias mudanças desde 23/11 continuam **pendentes de conferência no Desktop**. A publicação via App (etapa 7) **não começou**. Foi feito um pacote formal de handoff em 05/12/2026.

## Problema de negócio
O controle de calibração era feito em planilhas (`CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx`) e num PBIX antigo, já descontinuado. Os prazos eram calculados à mão, o vínculo entre peso e balança era frágil e não havia visão da carga de trabalho contra a capacidade da equipe. O handoff cita como "antes" um print do BI antigo com 9 semanas acima de 40 HH e um pico de 77 HH (memória do usuário, 25/11/2026). Também era preciso saber onde está o certificado vigente de cada ativo.

## Solução
- **Relatório Power BI em PBIP/TMDL** (`pbip-dual/`) com 6 páginas: Início, Visão Operacional, Horizonte de Atividades, Programação semanal (com exportação para Excel), Certificados e Como usar.
- **Prazos calculados no modelo** a partir de uma data de referência (`TODAY()` ou um parâmetro). A mesma regra vale em todas as páginas.
- **Hierarquia única Diretoria › Área › Balança › Peso**, tratando os pesos compartilhados e os não vinculados.
- **Carga × capacidade** em duas visões: Ideal (grade da periodicidade) e Planejado (WOs do eAM mais o que falta lançar). A capacidade considera técnicos, horas por dia e um calendário de feriados.
- **Certificados** lidos da pasta do SharePoint pela API REST (só os metadados e o link) e ligados ao ativo, com a conferência "pendente de arquivar".
- **Visuais Deneb (Vega)** para a árvore, a agenda, os cartões clicáveis e as listas (ADR-001). As páginas inteiras são **geradas por Python** (`deneb/gerar_pagina.py`) a partir de specs JSON versionadas.
- **Processo:** nenhum visual entra no Power BI sem um protótipo HTML/CSS/JS aprovado (`prototipos/`); framework em 6 fases com gates (`00-constitution.md`, `01-guia-mestre.md`); ADRs; QA e auditorias de números.
- **Estudo de balanceamento** (`balanceamento/`, `final_balance/`): cenários e um modelo MILP (SciPy) para distribuir 95 atividades (60 balanças e 35 rotas de pesos) em semanas de 35 HH.
- **Design system corporativo** (`design-system-empresax/`) com tokens, tema Power BI e kit Office, e um **squad de apresentações** que produziu decks executivos e o deck de handoff.

## Tecnologias e ferramentas
Power BI Desktop (PBIP/PBIR, TMDL), Power Query M (`SharePoint.Contents`, `Web.Contents` e a API REST do SharePoint), DAX (216 medidas, segundo o handoff), Deneb/Vega 6 e Vega-Lite, Python (openpyxl, pandas, numpy, SciPy `milp`, vl-convert), HTML/CSS/JS (protótipos), SharePoint Online, eAM/Orbit (fonte das atividades e WOs), Git, Claude Code (agentes e skills em `.claude/`), PowerPoint (decks gerados) e Figma (design system).

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  A[SharePoint: planilha de controle] -->|SharePoint.Contents| PQ[Power Query M]
  B[SharePoint Orbit: Quasar, WOs, Routing do eAM] -->|Web.Contents URL literal| PQ
  C[SharePoint: pasta de certificados] -->|API REST| PQ
  PQ --> M[Modelo semântico Import - pbip-dual]
  S[deneb/*.json + gerar_pagina.py] --> R
  M --> R[Relatório 6 páginas: Deneb + nativos]
  R -.etapa 7, não iniciada.-> APP[App do Power BI Service]
```
Os arquivos locais (planilhas na raiz, `balanceamento/`) servem só para análise e para as réplicas de conferência. O modelo lê direto do SharePoint.

## Estrutura dos arquivos
- `projeto/CLAUDE.md`: diário do projeto, com decisões datadas, números de referência e o status de cada etapa (fonte de verdade).
- `projeto/00-constitution.md`, `01-guia-mestre.md`, `agents/`, `checklists/`, `templates/`, `workflows/`: framework Power BI em 6 fases com gates. O `README.md` da raiz é o README genérico desse framework.
- `projeto/pbip-dual/`: relatório **vigente** (abrir `Central de Balanças.pbip`).
- `projeto/testepbip/`: versão anterior, com 4 páginas e a base ATIVIDADES, mantida como referência.
- `projeto/deneb/`: specs Vega/Deneb, o gerador de páginas, os construtores por página e o validador PBIR.
- `projeto/prototipos/`: protótipos HTML de cada página/visual, com capturas.
- `projeto/decisoes/`: ADR-001 (Deneb dentro do Power BI), ADR-002 (distribuição do design system) e o plano de publicação.
- `projeto/handoff/`: kit escrito de handoff (visão geral, arquitetura, rotinas, como manter, pendências, mapa de pastas, um arquivo por página e glossário) e `apresentacao-handoff.pptx`.
- `projeto/balanceamento/` e `projeto/final_balance/`: cenários de balanceamento, simuladores Excel e scripts MILP/heurísticos (v1 a v6).
- `projeto/apresentacao/`: squad de apresentações e os decks (`deck/` v1 a v12, `externa/`, `historia/`, `a3/`, `prints/`).
- `projeto/design-system-empresax/`: tokens DTCG, kit Office, tema Power BI e arquivos do Figma.
- `projeto/framework-bi-v2/` e `projeto/kit-projeto-controle/`: versões reutilizáveis do método, extraídas deste projeto (o `framework-bi-v2` é idêntico ao que está em CentralContratada-A).
- `projeto/certificados-sharepoint/`: passo a passo da pasta de certificados e das planilhas de preenchimento (sem os PDFs; ver a nota de cópia abaixo).
- `projeto/auditoria/`, `qualidade/`, `checklists/qa-*`: auditorias e conferências de números.
- `projeto/portfolio/`: squad de portfólio, com briefing (aguardando respostas) e inventário de ativos do case.
- `handoff-2026-12-05/`: `00-LEIA-PRIMEIRO.md` e `apresentacao-handoff.pptx` do pacote de handoff de 05/12/2026 (ver a nota sobre a duplicata).

### Nota sobre a cópia (decisão de exclusão)
A pasta original tem cerca de 480 MB. Com as exclusões padrão (.git, `_backup`, `__pycache__`, `.opencode`, `*.log` etc.), a cópia ficaria com cerca de 307 MB. Para chegar a cerca de 150 MB, também foram excluídos **apenas dados brutos, cache e binários repetidos**:
- `basesorbit/` (57,7 MB): exports brutos do eAM/Orbit (WOs, Quasar, rotas) e PDFs de certificados repetidos;
- `certificados-sharepoint/Certificados/` (25 MB): PDFs reais dos certificados de calibração (dado bruto e sensível);
- `certificados-sharepoint/preenchimento/_cache/` (10,3 MB): cache de leitura;
- `Assets.xlsx` (15,6 MB): export bruto de ativos do eAM;
- `vl_convert_python-...whl` (30,6 MB): pacote Python de terceiros (ferramenta);
- os zips da raiz (`design-system-empresax.zip`, `framework-bi-v2.zip`, `final_balance.zip`, `kit-projeto-controle.zip`, `coordenadas-dataload.zip`): cópias compactadas de pastas que já foram copiadas.

Também ficaram de fora o `_backup/` (97 MB, com 36 backups datados que provam a iteração) e o `.git` (74 MB), pela regra padrão. Os `*.log` dos solvers em `balanceamento/scripts/` não foram copiados. Tamanho final do destino: cerca de 152 MB.

### Nota sobre o snapshot de handoff
`CentralBalancas-HANDOFF-2026-12-05\projeto\` é uma **duplicata** desta pasta. A comparação por caminho e tamanho mostrou 8.073 arquivos, todos presentes aqui com o mesmo tamanho, e nenhum arquivo exclusivo do snapshot. A pasta original só tem a mais 52 arquivos `__pycache__/*.pyc`. O `apresentacao-handoff.pptx` da raiz do snapshot tem o mesmo hash SHA-256 do arquivo em `handoff/`. Por isso só o `00-LEIA-PRIMEIRO.md` e o pptx foram copiados.

## Resultados e impacto
Somente o que está documentado:
- Relatório com 6 páginas e 107 visuais gerados por código, e um modelo com 216 medidas (contagem do TMDL em 05/12/2026, segundo o handoff).
- A página Certificados foi validada pelo usuário em 05/12/2026; a auditoria do mesmo dia não encontrou diferença nos números.
- As etapas 2, 5 e 6 (modelo, visuais e interações da Visão Operacional) foram validadas no Desktop em 20/10/2026.
- Balanceamento (12/11/2026): o MILP alcançou **37 de 52 semanas com exatamente 35 HH**, sem semana acima de 35 HH e sem dia acima de 7 HH. O solver provou que 37 é o máximo do modelo para o primeiro ano. Para comparação, o cenário anterior (C3) tinha pico de 63 HH e 8 semanas acima de 35. O documento diz que isso "não é plano aprovado". Segundo o handoff, o plano v6 (35 HH/semana) foi carregado no eAM e começa no sistema em 14/12/2026 (memória do usuário, 25/11).
- Não há ganho de tempo, depoimento nem resultado de negócio medido nos arquivos.

## Habilidades demonstradas
- Modelagem estrela no Power BI, com hierarquia de ativos, tabelas desconectadas e parâmetros
- DAX avançado (KEEPFILTERS, TREATAS, medidas por data de referência, cerca de 216 medidas)
- Power Query M com SharePoint: limite de 5.000 itens, URL literal para atualizar no Serviço, API REST e trava de cabeçalhos obrigatórios
- Power BI como código: PBIP/PBIR/TMDL e geração de páginas por Python
- Visualização customizada com Deneb/Vega (filtro cruzado, seleção, animação)
- Prototipagem HTML/CSS/JS antes de construir
- Pesquisa operacional: modelagem MILP com SciPy para balancear a carga de trabalho
- Governança de BI: ADRs, gates de QA, plano de publicação, RLS e decisões de licença
- Design system corporativo (tokens, tema Power BI, kit Office)
- Documentação de handoff e storytelling executivo (decks, A3, roteiro do orador)
- Uso de agentes de IA (Claude Code) para orquestrar especialistas

## Como apresentar em entrevista
- **Situação:** o controle de calibração de cerca de 60 balanças e mais de 300 pesos-padrão era feito em planilhas e num BI antigo, com prazos calculados à mão e sem visão da carga de trabalho contra a capacidade de um único técnico.
- **Tarefa:** construir um relatório confiável e governado que mostrasse o que vence, onde está o certificado e se a demanda semanal cabe na capacidade, e entregá-lo documentado para outra pessoa manter.
- **Ação:** modelei um esquema estrela no PBIP/TMDL com três fontes SharePoint, criei visuais Deneb gerados por Python a partir de specs versionadas, exigi protótipo HTML aprovado antes de cada visual, registrei as decisões em ADRs e otimizei o calendário de calibrações com MILP.
- **Resultado:** 6 páginas em produção local, a página Certificados validada e auditada sem divergência, uma proposta de balanceamento com 37 de 52 semanas em exatamente 35 HH (máximo provado pelo solver) e um pacote completo de handoff. A publicação no Serviço ainda está pendente.

## Sobre os dados deste repositório
- **Todos os dados são fictícios.** As planilhas foram recriadas por `projeto/dados-ficticios/gerar_dados_ficticios.py` (semente fixa, `python -I`), com as mesmas abas, tabelas, colunas e tipos das originais: `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` e os quatro relatórios do eAM em `projeto/basesorbit/`. As balanças e os pesos têm TAGs genéricas (`EQ-101-BAL-01`), as pessoas são inventadas e o período foi mantido. A lógica de negócio continua a mesma: 1 técnico, 7 h por dia e 35 HH por semana.
- Os `dados.js` dos protótipos `simulacao`, `arvore-rotas`, `visao-rotas`, `simulacao-dual`, `dicas-wo`, `depto-wo` e `rodape-programacao` foram regerados a partir desses dados. Nos demais textos, specs, CSVs e JSONs, as TAGs, os códigos de área e de local, os números de WO e os nomes de pessoas foram trocados por códigos e nomes fictícios. Por isso, os números citados na documentação (contagens, HH) são ilustrativos e não batem com os dados gerados.
- O nome da empresa, dos fornecedores e dos sites do SharePoint foi substituído (EmpresaX, Contratada-C, `contoso.sharepoint.com`).
- Os binários originais não foram publicados: `.pbix`, `.pptx`, `.pdf`, as imagens, os PDFs de certificados e as demais planilhas (simuladores, versões antigas e auditorias). O relatório está no formato PBIP (texto), e o modelo aponta para o SharePoint fictício.

