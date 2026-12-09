# Workflow — Power App Lifecycle

Fluxo completo, fase a fase, com inputs/outputs e critério de gate. Este é o "motor" que `01-guia-mestre.md` referencia.

## Visão geral do fluxo

```
Discovery → Design System → Modelagem de Dados → Construção do App → QA → Lançamento
   (1)            (2)               (3)                  (4)          (5)      (6)
```

Cada seta só é percorrida se o checklist da fase anterior passar (gate). Retrocesso é permitido e esperado quando algo muda.

---

## Fase 1 — Discovery

- **Input:** nada (ou um pedido informal do usuário: "quero um app para X")
- **Agente:** `agents/discovery-agent.md`
- **Output:** `templates/app-brief-tmpl.md` preenchido
- **Gate:** `checklists/discovery-checklist.md`
- **Decisão tomada nesta fase:** Canvas vs Model-Driven vs Ambos (ver seção abaixo)

## Fase 2 — Design System

- **Input:** `app-brief` aprovado
- **Agente:** `agents/design-system-agent.md`
- **Output:** `templates/design-system-tmpl.md` preenchido (paleta, tipografia, inventário de componentes)
- **Gate:** `checklists/design-system-checklist.md`
- **Nota:** se o tipo de app é Model-Driven puro, esta fase é mais enxuta (tema do Dataverse + ícones de tabela), mas não é eliminada — consistência visual de forms/views ainda importa.

## Fase 3 — Modelagem de Dados

- **Input:** `app-brief` aprovado
- **Agente:** `agents/data-architect-agent.md`
- **Output:** `templates/data-model-tmpl.md` preenchido (tabelas, colunas, relacionamentos, security roles)
- **Gate:** `checklists/data-model-checklist.md`
- **Pode rodar em paralelo** com a Fase 2 (Design System) já que são preocupações independentes — mas ambas devem estar prontas antes da Fase 4.

## Fase 4 — Construção do App

- **Input:** Design System + Data Model aprovados
- **Agente:** `agents/app-builder-agent.md`
- **Output:** um `templates/screen-spec-tmpl.md` por tela/formulário/view
- **Gate:** `checklists/app-build-checklist.md`
- **Nota:** cada screen-spec referencia componentes do Design System (não recria) e tabelas do Data Model (não inventa campos).

## Fase 5 — QA

- **Input:** app construído (todas as screen-specs da Fase 4 implementadas)
- **Agente:** `agents/qa-agent.md`
- **Output:** relatório de teste (funcional, delegação/performance, acessibilidade)
- **Gate:** `checklists/qa-checklist.md`
- **Verdicts:** PASS (segue para Lançamento) / CONCERNS (segue com ressalvas documentadas) / FAIL (volta para Fase 4 ou 3)

## Fase 6 — Lançamento

- **Input:** QA com verdict PASS ou CONCERNS aceito
- **Agente:** `agents/launch-agent.md`
- **Output:** `templates/alm-plan-tmpl.md` preenchido (ambientes, solution, plano de deploy)
- **Gate:** `checklists/launch-checklist.md`

---

## Decisão Canvas vs Model-Driven

Pergunte, na Fase 1, e responda com base nas respostas:

| Pergunta | Aponta para Canvas | Aponta para Model-Driven |
|---|---|---|
| A UI precisa ser customizada visualmente (marca, layout não-padrão)? | Sim | Não / tanto faz |
| O processo é uma sequência estruturada de aprovações/etapas (BPF)? | Não | Sim |
| Precisa funcionar offline / em campo / mobile? | Sim | Raramente |
| Quantos usuários internos vão usar o app rotineiramente? | Poucos, ou externos | Muitos (dezenas a milhares) |
| Os dados já existem ou serão modelados em Dataverse com relacionamentos complexos? | Não necessariamente | Sim |
| Precisa de views/formulários configuráveis sem reabrir o editor de app? | Não | Sim |

**Ambos:** quando a resposta é mista — ex: back-office estruturado (Model-Driven) + coleta de dados em campo simplificada (Canvas), ambos apontando para o mesmo Dataverse. Registre essa decisão explicitamente no `app-brief`, incluindo qual parte do processo cada app cobre.

## ALM / Ambientes (referência rápida para a Fase 6)

Padrão mínimo recomendado:

```
Dev (sandbox)  →  Test/UAT (sandbox)  →  Produção
     ↑                                        │
     └── solution não-gerenciada aqui         └── solution gerenciada, sem edição direta
```

- Desenvolvimento acontece em **solution não-gerenciada** no ambiente Dev.
- Exportação como **solution gerenciada** para Test/UAT e Produção.
- Connection references e environment variables usadas para parametrizar por ambiente (nunca hard-code de URLs/IDs de conexão).
- Pipelines (Power Platform Pipelines ou Azure DevOps) automatizam esse fluxo quando o time cresce além de 1-2 devs.
