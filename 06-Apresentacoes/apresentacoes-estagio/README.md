# Apresentações do Estágio (Engenharia de Lubrificação e Planejamento)
> Descrição das apresentações que resumem os trabalhos do estágio: reestruturação das rotas de lubrificação, automações, app e dashboards, um A3 de lubrificação automática e um manual do eAM. Os arquivos originais (.pptx/.pdf) não estão neste repositório.

- **Categoria:** 06-Apresentacoes
- **Período:** arquivos de jan a jul/2026; os conteúdos citam os ciclos "2025", "25/26" e "2026".
- **Status:** concluído (decks finais).

## Problema de negócio
Mostrar à gestão e a avaliadores do estágio o que foi feito, com o cenário antes e depois, e padronizar o conhecimento operacional do eAM para a equipe.

## As apresentações
Os títulos foram extraídos dos arquivos originais com python-pptx (e do PDF com PyMuPDF).

### 1. Projetos do Estágio (13 slides, também exportado em PDF): deck principal do portfólio
"Principais trabalhos desenvolvidos 25/26 – Marvin Teixeira"

| Slide | Título / tema | Projeto do portfólio relacionado |
|---|---|---|
| 1 a 3 | Planos de Lubrificação: cenário anterior e posterior (rotas separadas por área de operação, anexos convertidos em Folhas de Revisão no padrão global da empresa, checklists por tipo de equipamento, taxonomia atualizada) | `05-Planilhas-e-Processos/planilhas-cadastro-eam` |
| 4 | Planos de Lubrificação: automações em Python, com "estimativa de ganho de produção acima de 70%" (Gerador de Taxonomia, Divisor de rotas, Gerador de Etiquetas de Identificação de Ativos, Corretor de checklists) | ferramentas Python (fora deste conjunto) |
| 5 | (slide só com imagem) | — |
| 6 a 8 | Rotas de Lubrificação por área (Digestão, Utilidades, Moagem), com tabelas Rotas x Planos de manutenção | `01-Power-BI-Dashboards/balanco-rotas-lubrificacao` |
| 9 | App de Controle e Registro de Materiais da Central de Lubrificação | `02-Power-Apps/controle-materiais-central-lub` |
| 10 | Dashboard Autônomo de Controle de Abertura de WOs | (outro projeto do portfólio) |
| 11 | Dashboard Autônomo de Controle de Blindagem | `01-Power-BI-Dashboards/portal-lubrificacao-analise-oleo` |
| 12 | Dashboard de Análise de Distribuição de H/H em Rotas de Lubrificação | `01-Power-BI-Dashboards/balanco-rotas-lubrificacao` |
| 13 | Resumo dos níveis de competência alcançados | — |

### 2. Business Case – Atividades de Lubrificação 2025 (7 slides)
Versão anterior do conteúdo dos slides 1 a 8 de "Projetos do Estágio": rotas de lubrificação de Digestão, Utilidades (incluindo a migração das rotas de uma área depois da reorganização de outra unidade) e Moagem, no formato "Principais trabalhos desenvolvidos – Engenharia Lubrificação". O primeiro slide do arquivo original era um modelo de outra pessoa e não faz parte do trabalho descrito aqui.

### 3. Projeto Estágio 2025: A3 de lubrificação automática (5 slides)
- "A3 – Estudo de Viabilidade Técnica para Instalação de Lubrificadores Automáticos nos Motores Elétricos dos Moinhos". SPA: Marvin Teixeira; sponsor: gestor da área.
- Meta: "otimização da rotina de lubrificação (a cada 1 mês para a cada 9 meses), redução do H/H em 75% nas rotas de Inspeção". Plano com 5 ações, de set/2025 a mar/2026.
- Cenário antes e depois da instalação (lubrificação manual x automática, aceleração RMS, temperatura, app de monitoramento) e encerramento.

### 4. eAM – Criação e Alteração de Ativos e Atividades (57 slides): manual passo a passo
Oracle eAM: cadastro de grupo de ativos, cadastro e alteração de ativo, cadastro de atividade, associação de Asset Number à atividade (PM), anexo de Folha de Revisão por URL, geração da 1ª WO, alteração de descrição, dissociação de Asset Number e cancelamento de anexo.
Projeto relacionado: `05-Planilhas-e-Processos/planilhas-cadastro-eam`.

## Tecnologias e ferramentas
PowerPoint · PDF · metodologia A3 / Business Case · Oracle eAM · (citados nos slides) Python, Power Apps, Power BI

## Resultados e impacto (como aparecem nos slides)
- A3 de lubrificação automática: meta de passar a lubrificação de mensal para a cada 9 meses e reduzir em 75% o H/H nas rotas de inspeção; ações 1 a 4 concluídas e a 5 em andamento na última revisão do A3.
- Automações em Python: "estimativa de ganho de produção acima de 70%".
- Rotas por área (Rotas x Planos de manutenção): Digestão 5/25 e 45/45; Utilidades 16/47 e 42/42; Moagem 6/24 e 26/26 — leitura provável "antes" (rotas aglutinadas) e "depois" (uma rota por plano).

## Habilidades demonstradas
- Comunicação executiva (antes e depois, business case, A3)
- Documentação de processos e treinamento (manual de 57 slides do eAM)
- Engenharia de lubrificação e confiabilidade (lubrificação automática, vibração e temperatura)
- Gestão de projeto com SPA, sponsor, plano de ação e indicadores

## Como apresentar em entrevista (STAR)
- **Situação:** rotas de lubrificação aglutinadas, anexos em TXT, listas de ativos desatualizadas e H/H alto por rota; lubrificação manual dos motores dos moinhos expondo operadores a riscos.
- **Tarefa:** reestruturar os planos de lubrificação, criar ferramentas de apoio e avaliar a lubrificação automática.
- **Ação:** separei as rotas por área de operação, padronizei os anexos em Folhas de Revisão, criei automações em Python, um app de materiais e dashboards, conduzi o A3 de lubrificadores automáticos e documentei o cadastro no eAM.
- **Resultado:** rotas reorganizadas (por exemplo, Digestão passou de 5 rotas e 25 planos para 45 e 45), meta de redução de 75% do H/H de inspeção com lubrificadores automáticos e ganho estimado acima de 70% com as automações (números dos slides).

## Sobre os dados deste repositório
Os arquivos .pptx e .pdf **não foram publicados**: contêm telas de sistemas internos, fotos da planta, nomes de colegas e um slide com trabalho e valores financeiros de outra pessoa. Este README descreve apenas o conteúdo das apresentações, sem nomes de terceiros e sem valores de terceiros. A empresa é referida como EmpresaX.
