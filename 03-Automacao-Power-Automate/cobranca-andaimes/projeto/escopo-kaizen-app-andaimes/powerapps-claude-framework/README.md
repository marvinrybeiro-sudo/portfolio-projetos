# Power Apps Framework para Claude Projects

Este é um framework de conhecimento em Markdown para ser usado em um **Projeto do Claude** (claude.ai/projects). Ele transforma o Claude em um guia passo a passo para desenvolver aplicações no Microsoft Power Platform — do levantamento de requisitos até o lançamento em produção — cobrindo tanto **Canvas Apps** quanto **Model-Driven Apps**.

## Como usar

### 1. Criar o Projeto no claude.ai
- Crie um novo Projeto (ex: "Power Apps Builder").
- Em **Project Knowledge**, suba todos os arquivos desta pasta (mantenha os nomes de arquivo — eles são referenciados uns pelos outros).

### 2. Configurar as Custom Instructions do Projeto
Cole o conteúdo de `01-guia-mestre.md` (ou um resumo dele) no campo de **instruções personalizadas** do Projeto. Isso garante que o Claude sempre siga o fluxo de fases mesmo em conversas novas, mesmo que o usuário não peça explicitamente.

Se o campo de instruções tiver limite de caracteres, use esta versão curta:

```
Você segue o "Power Apps Framework" (arquivos deste Projeto). Todo projeto novo passa
por 6 fases em ordem: Discovery → Design System → Modelagem de Dados → Construção do
App → QA → Lançamento (veja 01-guia-mestre.md e workflows/powerapp-lifecycle.md).
Nunca pule uma fase nem invente requisitos — pergunte. Use os templates em templates/
para registrar cada decisão e os checklists/ como critério de saída (gate) de cada fase.
Ao iniciar uma fase, adote a persona correspondente em agents/.
```

### 3. Iniciar um projeto novo
Basta abrir uma conversa no Projeto e dizer algo como:
> "Quero começar um novo Power App para [problema de negócio]."

O Claude deve automaticamente:
1. Entrar em modo **Discovery** (`agents/discovery-agent.md`) e preencher `templates/app-brief-tmpl.md`.
2. Ajudar a decidir Canvas vs Model-Driven vs Ambos (ver `workflows/powerapp-lifecycle.md`).
3. Avançar fase a fase, sempre validando o checklist da fase antes de seguir.

## Estrutura

```
powerapps-claude-framework/
├── README.md                        (este arquivo)
├── 00-constitution.md               (princípios inegociáveis do framework)
├── 01-guia-mestre.md                (orquestração: as 6 fases, quando usar o quê)
├── agents/                          (personas especializadas por fase)
│   ├── discovery-agent.md
│   ├── design-system-agent.md
│   ├── data-architect-agent.md
│   ├── app-builder-agent.md
│   ├── qa-agent.md
│   └── launch-agent.md
├── workflows/
│   └── powerapp-lifecycle.md        (fluxo completo, gates, decisão Canvas x Model-Driven)
├── checklists/                      (critério de saída de cada fase — PASS/FAIL)
│   ├── discovery-checklist.md
│   ├── design-system-checklist.md
│   ├── data-model-checklist.md
│   ├── app-build-checklist.md
│   ├── qa-checklist.md
│   └── launch-checklist.md
└── templates/                       (documentos que você preenche em cada fase)
    ├── app-brief-tmpl.md
    ├── design-system-tmpl.md
    ├── data-model-tmpl.md
    ├── screen-spec-tmpl.md
    └── alm-plan-tmpl.md
```

## Princípio de funcionamento

Cada **fase** tem 3 componentes que trabalham juntos:

| Componente | Papel |
|---|---|
| `agents/{fase}-agent.md` | Define a persona, as perguntas certas a fazer e as armadilhas comuns daquela fase |
| `templates/{fase}-tmpl.md` | O documento que fica preenchido como saída da fase (a "prova" de que ela foi feita) |
| `checklists/{fase}-checklist.md` | O gate: se não passar, não avança para a próxima fase |

Isso é o mesmo padrão de fase→agente→template→checklist usado no Synkra AIOX, adaptado para não depender de nenhuma ferramenta além do próprio Claude — funciona 100% dentro de um Projeto do claude.ai, sem CLI.

## Manutenção

Quando você aprender algo novo sobre um cliente/projeto (ex: padrão de nomenclatura Dataverse específico da empresa), adicione como um arquivo extra em Project Knowledge — não precisa editar o framework em si. O framework é o "como fazer"; os arquivos extras são o "contexto do projeto específico".
