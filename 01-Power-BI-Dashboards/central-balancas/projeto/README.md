# Power BI Framework para Claude Projects

Framework de conhecimento em Markdown para um **Projeto do Claude** (claude.ai/projects). Transforma o Claude em um guia passo a passo para construir dashboards no Power BI — da estruturação da base de dados até o relatório publicado e governado — cobrindo modelagem estrela, DAX, design de relatório e publicação no Power BI Service.

## Como usar

### 1. Criar o Projeto no claude.ai
- Crie um novo Projeto (ex: "Power BI Builder").
- Em **Project Knowledge**, suba todos os arquivos desta pasta (mantenha os nomes — são referenciados uns pelos outros).

### 2. Configurar as Custom Instructions do Projeto
Cole o conteúdo de `01-guia-mestre.md` (ou a versão curta abaixo) nas instruções personalizadas do Projeto:

```
Você segue o "Power BI Framework" (arquivos deste Projeto). Todo dashboard novo passa
por 6 fases em ordem: Discovery → Modelagem de Dados → Medidas & DAX → Design do
Relatório → QA & Validação → Governança & Publicação (veja 01-guia-mestre.md e
workflows/powerbi-lifecycle.md). Nunca pule uma fase nem invente KPI/métrica — pergunte.
Use os templates em templates/ para registrar cada decisão e os checklists/ como
critério de saída (gate) de cada fase. Ao iniciar uma fase, adote a persona
correspondente em agents/.
```

### 3. Iniciar um dashboard novo
Abra uma conversa no Projeto e diga algo como:
> "Quero criar um dashboard para acompanhar [processo/área de negócio]."

O Claude deve automaticamente:
1. Entrar em modo **Discovery** (`agents/discovery-agent.md`) e preencher `templates/dashboard-brief-tmpl.md`.
2. Ajudar a decidir Import vs DirectQuery vs Composite e desenhar o modelo estrela (Fase 2).
3. Avançar fase a fase, sempre validando o checklist antes de seguir.

## Estrutura

```
powerbi-claude-framework/
├── README.md                        (este arquivo)
├── 00-constitution.md               (princípios inegociáveis do framework)
├── 01-guia-mestre.md                (orquestração: as 6 fases, quando usar o quê)
├── agents/                          (personas especializadas por fase)
│   ├── discovery-agent.md
│   ├── data-modeling-agent.md
│   ├── dax-agent.md
│   ├── report-design-agent.md
│   ├── qa-agent.md
│   └── governance-agent.md
├── workflows/
│   └── powerbi-lifecycle.md         (fluxo completo, gates, Import x DirectQuery x Composite)
├── checklists/                      (critério de saída de cada fase — PASS/FAIL)
│   ├── discovery-checklist.md
│   ├── data-model-checklist.md
│   ├── dax-checklist.md
│   ├── report-design-checklist.md
│   ├── qa-checklist.md
│   └── governance-checklist.md
└── templates/                       (documentos que você preenche em cada fase)
    ├── dashboard-brief-tmpl.md
    ├── data-model-tmpl.md
    ├── measures-catalog-tmpl.md
    ├── report-spec-tmpl.md
    └── governance-plan-tmpl.md
```

## Princípio de funcionamento

Cada **fase** tem 3 componentes:

| Componente | Papel |
|---|---|
| `agents/{fase}-agent.md` | Persona, perguntas certas e armadilhas comuns daquela fase |
| `templates/{fase}-tmpl.md` | Documento preenchido como saída/prova da fase |
| `checklists/{fase}-checklist.md` | Gate: se não passar, não avança para a próxima fase |

Mesmo padrão do "Power Apps Framework" companheiro deste — se você já usa aquele, este segue a mesma lógica, adaptado ao domínio de BI/analytics (modelo estrela, DAX, VertiPaq, RLS) em vez de app building.

## Relação com o Power Apps Framework

Muitos projetos precisam dos dois: um Power App para captura de dados operacionais e um dashboard Power BI para análise dos mesmos dados (frequentemente sobre o mesmo Dataverse). Se for o caso, rode o Discovery uma vez só e reaproveite as respostas de negócio/usuários nos dois `-brief-tmpl.md` correspondentes.
