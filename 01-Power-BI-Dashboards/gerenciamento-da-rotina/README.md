# Gerenciamento da Rotina (v2)

> ▶ **Demo interativa (dados fictícios):** [abrir no navegador](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/gerenciamento-da-rotina/projeto/prototipos/rotina-visao-geral/index.html?apresentacao) · [todos os cases](https://marvinrybeiro-sudo.github.io/portfolio-projetos/)

> Auditoria completa de um painel Power BI legado de rotina de gestão (PC&S/EMPRESAX) e reconstrução do zero, alinhada à norma PR-0028 R005, para mostrar no DMS semanal quem precisa ser cobrado ou apoiado.

- **Categoria:** 01-Power-BI-Dashboards
- **Período:** documentação do painel antigo em 02/12/2026; v2 iniciada em 06/12/2026 (`CLAUDE.md`)
- **Status:** em andamento. Brief aprovado pelo usuário (06/12/2026); modelo `RotinaV2` (TMDL) e catálogo de 21 medidas criados, mas ainda não validados no Desktop; protótipo da visão geral aguardando aprovação; visuais, QA e publicação pendentes.

## Problema de negócio
O PC&S (EMPRESAX) mede a rotina obrigatória de cerca de 27 pessoas (coordenadores, planejadores e analistas): inspeções ATP/AST/Risco Crítico, CCFV, DDS, tempos e movimentos, Inova/Atitude, treinamento e férias. O painel existente tinha erros graves documentados: ATP, AST e RC com a mesma fórmula, meta de CCFV diferente da norma, feriado contado como dia útil, ano 2026 fixo no código, páginas inalcançáveis e consultas que varriam sites SharePoint inteiros. No DMS, o que os gerentes realmente usam é uma **lista nominal de pendências**, não velocímetros.

## Solução
1. **Diagnóstico do painel antigo** (só leitura do PBIP), documentado em `documentacao/` (00 a 07, com geração de HTML): 51 regras de negócio, 72 medidas, 20 fontes mapeadas, 32 melhorias de modelo, mais de 20 de relatório, um briefing para o Copilot corporativo e a otimização das consultas Power Query.
2. **Qualidade de dados** em `qualidade/`: perfil, regras (R01 a R29) com testes, reconciliações de fev/2026 e nov/2026 e uma referência de validação calculada direto nas planilhas.
3. **Reconstrução (v2)** pelo framework próprio:
   - brief com KPIs alinhados à R005 (K1 pendências nominais, K2 aderência, K3 realizado × meta, K4 treinamento, K5 férias) e decisões D-1 a D-8;
   - modelo estrela novo em `RotinaV2/` (fRegistroRotina empilhando todas as fontes, fMetaDia com cota diária, fJustificativa, fotos de treinamento e férias, dPessoa, dIndicador, dCalendario);
   - tabelas de configuração em `config/`, que tiram cadastro, metas, feriados e motivos de dentro do código;
   - protótipo HTML com duas variações (A/B) em `prototipos/rotina-visao-geral/`.

## Tecnologias e ferramentas
Power BI (PBIP/TMDL), Power Query (M) com SharePoint (listas e Excel), DAX, Deneb (planejado), Python (stdlib: leitores `xlsx_lite`/`xls_lite`, perfil, drift, reconciliação, geração de config semente e de HTML de documentação), HTML/CSS/JS, Microsoft Copilot (levantamento de contexto corporativo), Claude Code com agentes especialistas e o framework próprio de projetos com IA.

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  subgraph SharePoint
    P[TIMEPLAN: ATP, DDS, Inspeção, T&M, Férias, Justificativas, Treinamento]
    C[PCI: CCFV, Inova]
    E[SITESEGURANCA: Notificação/PARE]
    K[config: Pessoas, Metas, Feriados, Motivos]
  end
  P & C & E --> R[fRegistroRotina]
  K --> M[fMetaDia / dPessoa / dIndicador / dMotivo]
  R & M --> V[RotinaV2: 21 medidas<br/>pendências, aderência, status]
  X[cópia local] -->|python -I qualidade/scripts| Q[referencia-validacao.md]
  Q -.confere.-> V
```

## Estrutura dos arquivos
- `projeto/CLAUDE.md`: contexto, regras do usuário e o estado das etapas 0 a 7.
- `projeto/pendencias.md`: 15 pendências abertas com dono e data, e o roteiro de validação no Desktop.
- `projeto/documentacao/`: dossiê do painel antigo (00 a 07) e a versão HTML.
- `projeto/decisoes/`: `dashboard-brief.md`, `data-model.md`, `measures-catalog.md` e as ADRs.
- `projeto/RotinaV2/`: PBIP novo (13 tabelas, 21 medidas).
- `projeto/ProjetoPbipGR/`: PBIP antigo (só referência).
- `projeto/config/`: planilhas de configuração (fictícias, geradas por `projeto/dados-ficticios/gerar_dados_ficticios.py`).
- `projeto/dados-ficticios/`: gerador dos dados fictícios (semente fixa, `python -I`).
- `projeto/qualidade/`: config, scripts, regras e testes, relatórios e a referência de validação.
- `projeto/prototipos/`: modelo e protótipo `rotina-visao-geral`.
- `projeto/contextocorporativo/DMS e planejamento/`: só as duas planilhas que os scripts leem, em versão fictícia (o material corporativo original não é publicado).
- `projeto/marca-empresax/`: design system EMPRESAX v0.3 (site, tokens, kit).
- Framework: `00-constitution.md`, `01-guia-mestre.md`, `CLAUDE.md.tmpl`, `agents/`, `checklists/`, `templates/`, `workflows/`, `metodologia/`, `memoria-semente/`, `referencia-gerador/`, `.claude/agents` (30 agentes) e `.claude/skills` (25 skills).

### Framework de projetos com IA (embutido, kit v2 de 29/11/2026)
O framework tem uma constitution com 8 artigos e um guia-mestre com 6 fases, cada uma com agente, template e checklist de gate. Por cima vêm as etapas 0 a 7 do projeto de controle, especialistas e squads (qualidade, performance, apresentação e portfólio) com skills próprias e memórias semente com as regras do usuário. Detalhes em `07-Frameworks-e-Metodologia/framework-projetos-com-ia/README.md`.

## Resultados e impacto
Apenas o que está documentado:
- Achados críticos do painel antigo comprovados nos arquivos: ATP/AST/RC com a mesma fórmula (Inspeções contadas 4× e CCFV 3× no total), velocímetros filtrados em "RISCO CRÍTICO", 262 dias úteis em vez de 249 (feriado contado como útil), ano 2026 fixo em 9 consultas e 365 colunas, 11 botões para páginas inexistentes e 48 links para "Meu workspace".
- Otimização das consultas Power Query aplicada a 12 arquivos do PBIP antigo (doc 07).
- Modelo v2 com 13 tabelas, 21 medidas e 14 relacionamentos, ainda não validado no Desktop.
- Não há registro de publicação nem de ganho medido em uso.

## Habilidades demonstradas
- Auditoria técnica de relatórios Power BI legados (modelo, DAX, M, layout)
- Levantamento e documentação de regras de negócio a partir de uma norma corporativa
- Modelagem dimensional e design de metas por dia útil com justificativas
- Parametrização (configuração no SharePoint em vez de valores no código)
- Otimização de Power Query (SharePoint.Contents, filtrar e selecionar cedo, List.Buffer)
- Qualidade de dados: perfil, reconciliação e testes de regras em Python sem dependências
- Prototipação de UX com variações A/B
- Uso de IA (Claude Code com agentes, Copilot) com governança de dados confidenciais

## Como apresentar em entrevista
- **Situação:** o painel de rotina do PC&S estava em uso no DMS semanal, mas dava números errados (fórmulas duplicadas, metas fora da norma, ano fixo) e não mostrava a lista nominal que os gerentes de fato usavam.
- **Tarefa:** diagnosticar o painel sem quebrá-lo e reconstruí-lo alinhado à norma R005.
- **Ação:** documentei 51 regras e 20 fontes, comprovei os erros nos arquivos, reconciliei os números com as planilhas em Python, escrevi o brief com KPIs aprovados, modelei um esquema estrela novo com configuração externa e prototipei a tela em HTML antes do Power BI.
- **Resultado:** brief aprovado e modelo v2 (13 tabelas, 21 medidas) pronto para validação. A validação no Desktop e a publicação ainda estão pendentes, com bloqueios registrados (aval do dono da norma, exports do ano inteiro, liberação do Deneb).

## Sobre os dados deste repositório
- **Pessoas, matrículas, e-mails e logins são fictícios.** Os ~27 integrantes do cadastro foram trocados de forma consistente em todos os arquivos (documentos, scripts, testes, TMDL, PBIR, tabelas embutidas no modelo antigo e protótipo): nomes inventados, matrículas `F0001…`, e-mails `@exemplo.com`, logins `usuarioNN`. Empresas contratadas viraram `Contratada-C…J`, as empresas sócias da marca viraram `Parceira-A/B`, e o procedimento interno passou a se chamar `PR-0028` (os demais códigos de procedimento, `PR-0001…0008`).
- **Planilhas fictícias** geradas por `python -I dados-ficticios/gerar_dados_ficticios.py` (na pasta `projeto/`, semente fixa), com as mesmas abas, colunas e formatos das reais: `config/Pessoas.xlsx`, `config/Metas.xlsx`, `config/Motivos.xlsx`, `config/Feriados.xlsx` (feriados locais genéricos), `contextocorporativo/DMS e planejamento/Gerenciamento da Rotina.xlsx` (grade de justificativas 2026) e `contextocorporativo/DMS e planejamento/Projeto Gerencial PC&S.xlsx` (só as abas Organograma e Planilha2, que os scripts leem). O mesmo script reescreve `prototipos/rotina-visao-geral/dados.js` com contagens sorteadas.
- **Não publicados:** as bases brutas (exports de DDS, Inspeção, CCFV, Inova, Notificação/PARE, Treinamento, Férias), os procedimentos internos (`.doc`), as pautas e apresentações do DMS (`.pptx`), os `.pbix`, os PDFs e os backups. Por isso os scripts de qualidade que leem as bases brutas (`perfil_rotina.py`, `reconcilia_rotina.py`, `reconcilia_v2.py`, `gera_dados.py`, `test_regras.py`, que lê um backup do modelo) não rodam sem elas; ficam como demonstração do método.
- As imagens embutidas no relatório antigo (`ProjetoPbipGR/.../StaticResources/RegisteredResources`, 15 SVGs com fundos/prints do painel legado) foram removidas; o `ProjetoPbipGR` é só referência do painel antigo.
- Sites, listas e IDs do SharePoint e do Power BI Service (GUIDs de listas, app, relatórios e `datasetId`) foram trocados por marcadores ou GUIDs fictícios. Os relatórios de qualidade e o dossiê em `documentacao/` são os do projeto real, com as mesmas trocas; números por pessoa referem-se a pessoas fictícias.
