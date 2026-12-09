# Controle de Andaimes (BI de faturamento e permanência)

> ▶ **Demo interativa (dados fictícios):** [abrir no navegador](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/controle-andaimes/projeto/prototipos/visao-mensal/index.html?apresentacao) · [todos os cases](https://marvinrybeiro-sudo.github.io/portfolio-projetos/)

> Painel analítico em Power BI, ainda em fase de modelagem e protótipo, que mostra mês a mês quanto a EMPRESAX paga pelo aluguel de andaimes (por diretoria, área, classificação de cobrança e TAG) e quanto desse valor é custo de permanência (recobrança e fixo), a partir das planilhas financeiras da contratada.

- **Pasta original:** Downloads\ControleAndaimes
- **Categoria:** 01-Power-BI-Dashboards
- **Período:** kit do framework v2 de 29/11/2026; discovery em 03/12/2026; modelo v2.3 e protótipos v2/v3 em 05/12/2026 (datas dos próprios arquivos)
- **Status:** em andamento. Discovery e proposta de modelo (v2.3) prontas; dois protótipos HTML aguardam aprovação do usuário. **Ainda não existe PBIP/PBIX:** nada foi gravado em modelo ou relatório do Power BI (`modelagem/proposta-modelo.md`, `prototipos/visao-mensal/NOTAS.md`).

## Problema de negócio
O contrato de andaimes da EMPRESAX é medido todo mês em duas planilhas Excel preenchidas pela contratada (Contratada-C): uma da Refinaria (que inclui o Porto) e uma da Redução. Elas têm milhares de linhas por ano, grafias inconsistentes, metragens "fictícias" em lançamentos de valor fechado (SPOT, HH) e nenhuma visão consolidada. A base consolidada que alimentava o BI anterior era montada colando os meses à mão. Faltava responder com segurança: quanto foi faturado no mês, de qual diretoria e área, quanto é montagem nova e quanto é andaime parado gerando recobrança mês após mês, e quais TAGs estão há mais tempo montadas.

## Solução
Projeto de BI conduzido com um framework próprio de agentes (Claude Code) em fases com gate: Discovery → Modelagem → DAX → Design → QA → Publicação.
- **Discovery:** leitura somente leitura das planilhas (openpyxl), pauta coluna a coluna com o usuário, hipóteses de domínio rotuladas (H1 a H11) e decisões registradas (`discovery/decisoes-colunas.md`).
- **Modelo estrela proposto** (`modelagem/proposta-modelo.md`): `Fato_Cobranca` (1 linha = 1 andaime cobrado de uma TAG num mês de fechamento) com `Dim_Calendario` (ciclo de 21 a 20), `Dim_Area` (Diretoria fixa REFINARIA, PORTO, REDUÇÃO, PAE + Área como na fonte), `Dim_Asset` (TAG), `Dim_GrupoCobranca` (regra de negócio em tabela fixa, com precedência) e `Dim_FaixaIdade`; tabelas de correção (`Correcoes`) e de/para.
- **Carga pensada para performance e governança:** Power Query via `SharePoint.Contents` com caminho parametrizado, cada arquivo aberto uma vez, trava de cabeçalhos obrigatórios (erro explícito se uma coluna sumir), histórico 2023–2025 congelado.
- **Réplica das regras em Python** (`qualidade/scripts/replica_v2.py`, `regras_andaimes.py`) com testes (`qualidade/regras/test_regras_andaimes.py`) e reconciliação contra a base consolidada antiga, para que os números do protótipo sejam a referência do futuro DAX.
- **Protótipos HTML interativos** (A: `prototipos/visao-mensal`; B: `prototipos/visao-mensal-b`), com páginas Visão mensal, Classificação, Permanência, Áreas, TAG e Documentação, filtros cruzados, busca por TAG, autoteste por query string e paleta com contraste medido (WCAG).

## Tecnologias e ferramentas
Power BI (modelo estrela, Power Query/M, DAX, PBIP/TMDL e Deneb previstos), Excel/SharePoint como fonte, Python (openpyxl, scripts de perfil, réplica e reconciliação, testes), HTML/CSS/JavaScript (protótipos), Edge headless (capturas), Claude Code com agentes e skills (framework próprio de BI), Design System EMPRESAX (tokens, tema Power BI).

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  REF[Planilha financeira REF. 2026<br/>Financeira_Refinaria] --> PQ[Power Query<br/>staging + trava de cabeçalhos]
  RED[Planilha financeira REDUÇÃO 2026<br/>Financeira_Redução] --> PQ
  BG[Base geral: aba Planilha2<br/>de/para solicitante → área/diretoria] --> PQ
  HIST[Histórico BD 2023–2025<br/>congelado] --> PQ
  PQ --> FATO[(Fato_Cobranca)]
  FATO --> DIMS[Dimensões: Calendário, Área/Diretoria,<br/>Asset TAG, Grupo de cobrança, Faixa de idade]
  FATO --> REL[Relatório Power BI<br/>planejado]
  PY[Réplica Python das regras] -->|dados.json| PROTO[Protótipos HTML]
  PY -.confere.-> FATO
```

## Estrutura dos arquivos
- `projeto/LEIA-ME.md`, `00-constitution.md`, `01-guia-mestre.md`: framework de BI v2 (princípios, fases e orquestração).
- `projeto/discovery/`: brief do dashboard, auditoria do BI atual, pauta e decisões coluna a coluna.
- `projeto/modelagem/proposta-modelo.md`: modelo estrela v2.3, regras de negócio, parâmetros e riscos.
- `projeto/modelagem/documentacao-regras.md`: texto da página de documentação do relatório.
- `projeto/prototipos/visao-mensal` e `visao-mensal-b`: protótipos HTML (com `NOTAS.md` e `gera_dados.py`; as capturas não foram publicadas).
- `projeto/qualidade/scripts/`: perfil, réplica das regras, reconciliação com a base antiga.
- `projeto/qualidade/regras/`: catálogo de regras e testes.
- `projeto/qualidade/relatorios/`: resumos do perfil de colunas e da reconciliação de 03/12/2026.
- `projeto/db_box/`: planilhas financeiras e base geral fictícias (ver "Sobre os dados").
- `projeto/.claude/`, `agents/`, `checklists/`, `templates/`, `workflows/`, `metodologia/`, `referencia-gerador/`: o framework (agentes de discovery, dados, design, QA, governança, performance, apresentação e portfólio).
- `projeto/marca-empresax/design-system-empresax/`: Design System EMPRESAX (site, tokens, kit Office/Power BI).
- `projeto/dados-ficticios/gerar_dados_ficticios.py`: gera as planilhas fictícias de `db_box/`.
- `projeto/iniciar-projeto.py` e `verificar-ambiente.py`: scripts do kit para criar um projeto novo e checar o ambiente.
- Pasta `_backup/` (versões anteriores do modelo) **não foi copiada**, conforme a regra do squad.

## Resultados e impacto
Somente o que está documentado:
- Discovery com 11 hipóteses de domínio, 10 perguntas de negócio candidatas e KPIs candidatos (nenhum aprovado ainda).
- Modelo estrela v2.3 especificado, com as regras decididas pelo usuário e as dúvidas marcadas como "A CONFIRMAR".
- Volume tratado: cerca de 3,1 mil linhas por ano mais cerca de 9 mil linhas históricas (2023–2025), segundo a proposta do modelo.
- Reconciliação documentada da base consolidada antiga com as tabelas cruas (pares casados, linhas só de um lado e anomalias como lançamentos com metragem incoerente), que levou a uma tabela de correções no modelo.
- Protótipo B conferido ao centavo contra a réplica Python (seção "Conferência" do `NOTAS.md`) e com autoteste de 42 telas.
- Não há resultado em produção: o relatório Power BI ainda não foi construído nem publicado.

## Habilidades demonstradas
- Discovery de requisitos de BI e tradução de regra de negócio em modelo dimensional
- Modelagem estrela (fato/dimensões, granularidade, cardinalidade) para Power BI
- Power Query/M orientado a performance e a falha visível (trava de cabeçalhos, parâmetros)
- Qualidade de dados: perfil, reconciliação, réplica de regras em Python e testes automatizados
- Prototipação de dashboards em HTML/JS com filtros cruzados e acessibilidade de cores
- Governança: confidencialidade de dados, versionamento de decisões e status honesto
- Engenharia de prompts e orquestração de agentes de IA (Claude Code) em um framework próprio

## Como apresentar em entrevista
- **Situação:** o faturamento mensal de andaimes alugados da EMPRESAX vivia em duas planilhas grandes e inconsistentes da contratada, e a base consolidada era montada à mão.
- **Tarefa:** criar uma visão analítica mensal confiável por diretoria, área, classificação e TAG, com destaque para o custo de andaimes parados (recobrança).
- **Ação:** conduzi o discovery coluna a coluna, desenhei um modelo estrela com regras de cobrança explícitas, repliquei e testei as regras em Python, reconciliei com a base antiga e construí protótipos HTML para validar o layout antes do Power BI.
- **Resultado:** modelo v2.3 e protótipos com números conferidos ao centavo contra a réplica, prontos para aprovação; o relatório Power BI é o próximo passo (não há ganho medido ainda).

## Sobre os dados deste repositório
- **Todos os dados são fictícios.** As planilhas em `projeto/db_box/` (financeiras REF. 2026 e REDUÇÃO, base geral e `lists_red local`) foram geradas por `projeto/dados-ficticios/gerar_dados_ficticios.py` (Python + openpyxl, semente fixa; rodar com `python -I`). Elas mantêm os nomes de abas, tabelas, colunas, tipos e formatos das originais, com 20 a 200 linhas de valores plausíveis e os mesmos tipos de defeito que o projeto trata (grafias de área, nomes ambíguos no de/para, linha com metragem incoerente).
- Nomes de pessoas, TAGs, WOs, centros de custo, preços por metro e valores em R$ foram trocados por exemplos. A empresa aparece como EmpresaX e as contratadas como Contratada-A, B, C...; o endereço do SharePoint é `contoso.sharepoint.com`.
- `prototipos/**/dados.js`, `dados.json` e `qualidade/referencia-validacao.md` foram regerados a partir das planilhas fictícias; os números citados nos documentos de discovery e modelagem são ilustrativos e não batem com o contrato real.
- Os relatórios de perfil e de reconciliação de 03/12/2026 foram substituídos por resumos ("Não publicado"), porque eram tirados linha a linha dos dados reais.
- Os binários originais (.pbix, .pptx, .pdf, capturas de tela e logotipos da marca) **não foram publicados**.

## Relação com o projeto "Fluxo Automatizado Cobrança Andaimes"
Os dois projetos tratam do **mesmo contrato de aluguel de andaimes da contratada Contratada-C na EMPRESAX** e se complementam:
- **Este projeto (BI) olha para o dinheiro e para o passado:** quanto foi faturado por mês, de quem, e quanto é custo de permanência (RECOBRANÇA e FIXO, andaimes que continuam montados e são cobrados de novo a cada fechamento).
- **O projeto de cobrança (Power Automate e app Kaizen) age sobre o presente:** todo mês, cobra dos gerentes das áreas a decisão de desmontar ou manter cada andaime marcado pela coordenação, para que andaime ocioso deixe de ser pago.
- **Mesmo domínio de dados:** os dois leem planilhas financeiras de andaime da Contratada-C com os mesmos conceitos (FECHAMENTO mensal, TAG, CLASSIFICAÇÃO, RECOBRANÇA, ÁREA, SOLICITANTE, DIRETORIA) e sofrem com os mesmos problemas de cadastro (grafias de área diferentes, de/para de responsáveis incompleto, classificações como "HR NORMAL" e "HORA NORMAL").
- **Mesma base de método e marca:** o kit de Power Automate usado na cobrança foi "inspirado no kit de projeto de controle (Power BI)", que é o framework deste projeto (a pasta de cobrança guarda uma versão anterior dele em `kit-projeto-controle/`), e os dois carregam uma cópia idêntica do `design-system-empresax`.
- **Ligação possível (não documentada como feita):** o indicador do Kaizen "custo de recobrança evitado" poderia ser acompanhado por este BI.
