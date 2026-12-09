# Framework de projetos com IA (kit de projeto de controle)
> Framework próprio do Marvin para conduzir projetos de BI (Power BI + planilha/SharePoint + Deneb) com o Claude Code. Combina princípios inegociáveis, fases com gate, agentes especialistas e memórias de regras do usuário, para que a IA trabalhe de forma previsível, rastreável e sem inventar números.

- **Categoria:** 07-Frameworks-e-Metodologia
- **Período:** kit original de 29/10/2026 (citado no LEIA-ME); v2 de 29/11/2026. Usado em projetos de 29/10/2026 (Pintura) e 06/12/2026 (Gerenciamento da Rotina).
- **Status:** em uso. É a base de todos os projetos de dashboard recentes.

## Problema de negócio
Usar um assistente de IA em projetos reais de BI tem riscos recorrentes: a IA cria KPIs "prováveis" que ninguém pediu, constrói visuais antes de a pergunta de negócio estar clara, os números não batem entre telas, o contexto se perde entre sessões e as mesmas armadilhas técnicas (caminho > 260 caracteres, Desktop gravando por cima, SharePoint.Files lento) voltam a cada projeto. Faltava um método repetível que transformasse o aprendizado de um projeto (Central de Balanças, EMPRESAX) em ponto de partida para os seguintes.

## Solução
Um kit para copiar e iniciar projetos. O script `iniciar-projeto.py` cria a pasta, troca os placeholders, aplica a marca, instala as memórias e faz o `git init`. O kit tem estas camadas:

| Camada | Arquivo/pasta | Função |
|---|---|---|
| Princípios | `00-constitution.md` | 8 artigos: I pergunta de negócio antes de métrica; II modelo estrela; III medida antes de coluna calculada; IV fonte única da verdade; V RLS desde a modelagem; VI performance é requisito; VII governança de publicação via App; VIII sem invenção. |
| Orquestração | `01-guia-mestre.md` | Diz à IA quando usar o quê: 6 fases (Discovery, Modelagem, DAX, Design, QA, Governança), cada uma com agente, template de saída e checklist de gate. Inclui a regra de ativação, quando pular fases e sinais de correção de curso. |
| Etapas do projeto de controle | `CLAUDE.md.tmpl` + `metodologia/playbook.md` | Etapas 0 a 7 com gate (Organização, Arquitetura, Modelo, Contrato de dados, Spike do visual mais difícil, Demais visuais, QA, Auditoria de design, Publicação), com uma linha de estado por etapa no `CLAUDE.md`, que deve ficar abaixo de 15 KB. |
| Agentes por fase | `agents/` | 6 personas (discovery, data-modeling, dax, report-design, qa, governance). |
| Especialistas e squads | `.claude/agents/` e `.claude/skills/` (nos projetos) | Especialistas (dados, relatório, design, QA, governança, discovery, GitHub) e squads de qualidade, portfólio, performance e apresentações executivas. Na v2: 30 agentes e 25 skills. |
| Templates | `templates/` | Brief, modelo de dados, catálogo de medidas, spec de página, plano de governança e de publicação, design system e tema Power BI. |
| Gates | `checklists/` (nos projetos) | Um checklist por fase e roteiro de QA no Desktop. |
| Memória | `memoria-semente/` | Regras do usuário instaladas como memória do Claude Code: protótipo antes do visual, usar agentes, orquestrar squads, otimizar carga de dados, design system sempre, sem inventar números. |
| Conhecimento acumulado | `metodologia/` | Playbook, ordem de trabalho típica, lições técnicas (armadilhas já pagas), checklist de instalação e roteiro do squad de performance. |
| Gerador | `referencia-gerador/` (nos projetos) | Gerador anotado de páginas PBIP/Deneb a partir de specs JSON ("relatório como código"). |

Ciclo típico: brief aprovado → modelo → contrato de dados → **protótipo HTML aprovado** → spec Deneb → gerador → conferência no Desktop contra uma referência calculada em Python direto na planilha → publicação via App.

## Tecnologias e ferramentas
Claude Code (agentes, skills, memórias, CLAUDE.md), Markdown como "sistema operacional" do projeto, Python (stdlib) para scaffolding, validação e geração, Power BI PBIP/TMDL/PBIR, Deneb/Vega, Git.

## Arquitetura e fluxo de dados
```mermaid
flowchart TD
  K[Kit: constitution, guia-mestre, templates, agentes, memórias] -->|iniciar-projeto.py| P[Projeto novo]
  P --> F1[Fase 1 Discovery: brief] --> G1{gate}
  G1 --> F2[Modelo] --> F3[Medidas / contrato] --> PR[Protótipo HTML aprovado]
  PR --> F4[Specs Deneb + gerador] --> F5[QA vs referência Python] --> F6[Publicação via App]
  P -. lições e decisões .-> K
```

## Estrutura dos arquivos (cópia em `framework/`)
- `00-constitution.md`: os 8 artigos.
- `01-guia-mestre.md`: fases, agentes, templates, gates e decisão Import/DirectQuery/Composite.
- `CLAUDE.md.tmpl`: esqueleto do contexto de trabalho, com as 7 regras do usuário e a tabela de etapas.
- `agents/`: 6 agentes de fase.
- `templates/`: 7 modelos em Markdown e o tema JSON.
- `memoria-semente/`: índice `MEMORY.md` e 6 memórias.
- `metodologia/`: playbook, ordem de trabalho, lições técnicas, checklist de instalação e squad de performance.

Não foram copiadas aqui (existem em cada projeto): `checklists/`, `workflows/`, `.claude/agents`, `.claude/skills`, `referencia-gerador/`, `iniciar-projeto.py` e `verificar-ambiente.py`.

## Resultados e impacto
Apenas o que está documentado:
- O kit foi reaproveitado em pelo menos 5 pastas de projeto em Downloads (CentralBalancas, ControleAndaimes, DashBoard Pintura, FluxoHoraExtra, Gerenciamentoderotina).
- A v2 incorporou o aprendizado do projeto de origem até 29/11/2026: squads de performance e de apresentações, design system completo, gerador atualizado e 20 skills novas.
- O `CLAUDE.md` do projeto de origem chegou a 49 KB; o kit impõe menos de 15 KB, com pendências, histórico e decisões em arquivos próprios.
- Ganhos de tempo ou qualidade não estão medidos nos arquivos.

## Habilidades demonstradas
- Engenharia de contexto e de prompts para agentes de IA (Claude Code)
- Desenho de método e governança (princípios, gates, ADRs, rastreabilidade)
- Orquestração multiagente (especialistas e squads, ordem do fluxo, revisor por último)
- Gestão do conhecimento (lições técnicas, memórias, kit reutilizável)
- Automação em Python (scaffolding, validação, relatório como código)
- Boas práticas de BI (modelo estrela, fonte única da verdade, QA de números, publicação via App)
- Confidencialidade de dados por padrão (repositório privado, dados fora do Git, peças públicas anonimizadas)

## Como apresentar em entrevista
- **Situação:** eu usava IA generativa para construir dashboards corporativos, mas cada projeto repetia os mesmos problemas: KPIs inventados, visuais antes da pergunta, números que não batiam e contexto perdido entre sessões.
- **Tarefa:** tornar o trabalho com IA repetível e auditável, e transformar o que um projeto aprendeu em ponto de partida para os próximos.
- **Ação:** escrevi uma constitution com 8 princípios, um guia de 6 fases com gates, agentes especialistas e squads com skills, memórias com as minhas regras de trabalho, templates, lições técnicas e um script que cria o projeto pronto.
- **Resultado:** o kit está na v2 e é a base de pelo menos 5 projetos. Não há métrica de ganho registrada (ver perguntas).

## Sobre os dados deste repositório
- Esta pasta não tem dados de negócio: só o método (constitution, guia-mestre, `CLAUDE.md.tmpl`, agentes de fase, templates, metodologia e memórias semente), copiado de um dos projetos.
- Nome da empresa e do projeto de origem trocados por EmpresaX; identificadores de sessão das memórias removidos (`<removido>`); sócias da marca trocadas por Parceira-A/B.
- Os exemplos citados nos textos (campos, regras, cores de status) vêm do projeto de origem e estão rotulados como exemplo.
