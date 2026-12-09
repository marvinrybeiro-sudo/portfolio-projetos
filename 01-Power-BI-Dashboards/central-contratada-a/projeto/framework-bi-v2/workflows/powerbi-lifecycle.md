# Workflow — Power BI Lifecycle

Fluxo completo, fase a fase, com inputs/outputs e critério de gate. Motor referenciado por `01-guia-mestre.md`.

## Visão geral do fluxo

```
Discovery → Modelagem de Dados → Medidas & DAX → Design do Relatório → QA & Validação → Governança & Publicação
    (1)              (2)                (3)                (4)                (5)                  (6)
```

Cada seta só é percorrida se o checklist da fase anterior passar (gate). Retrocesso é esperado quando algo muda.

---

## Fase 1 — Discovery

- **Input:** nada (ou um pedido informal: "quero um dashboard para X")
- **Agente:** `agents/discovery-agent.md`
- **Output:** `templates/dashboard-brief-tmpl.md` preenchido
- **Gate:** `checklists/discovery-checklist.md`

## Fase 2 — Modelagem de Dados

- **Input:** `dashboard-brief` aprovado
- **Agente:** `agents/data-modeling-agent.md`
- **Output:** `templates/data-model-tmpl.md` preenchido (fatos, dimensões, relacionamentos, RLS)
- **Gate:** `checklists/data-model-checklist.md`
- **Decisão tomada nesta fase:** Import vs DirectQuery vs Composite (ver seção abaixo)

## Fase 3 — Medidas & DAX

- **Input:** modelo de dados aprovado
- **Agente:** `agents/dax-agent.md`
- **Output:** `templates/measures-catalog-tmpl.md` preenchido (todas as medidas documentadas)
- **Gate:** `checklists/dax-checklist.md`

## Fase 4 — Design do Relatório

- **Input:** modelo + catálogo de medidas aprovados
- **Agente:** `agents/report-design-agent.md`
- **Output:** um `templates/report-spec-tmpl.md` por página do relatório
- **Gate:** `checklists/report-design-checklist.md`

## Fase 5 — QA & Validação

- **Input:** relatório construído conforme as report-specs da Fase 4
- **Agente:** `agents/qa-agent.md`
- **Output:** relatório de teste (validação de dados, performance, RLS, acessibilidade)
- **Gate:** `checklists/qa-checklist.md`
- **Verdicts:** PASS (segue para Governança) / CONCERNS (segue com ressalvas documentadas) / FAIL (volta para Fase 4, 3 ou 2)

## Fase 6 — Governança & Publicação

- **Input:** QA com verdict PASS ou CONCERNS aceito
- **Agente:** `agents/governance-agent.md`
- **Output:** `templates/governance-plan-tmpl.md` preenchido (workspaces, RLS testada, agendamento de atualização, distribuição via App)
- **Gate:** `checklists/governance-checklist.md`

---

## Decisão Import vs DirectQuery vs Composite

Pergunte, na Fase 2, e responda com base nas respostas:

| Pergunta | Aponta para Import | Aponta para DirectQuery | Aponta para Composite |
|---|---|---|---|
| Os dados precisam estar sempre 100% atuais (near real-time)? | Não | Sim | Parcialmente (só algumas tabelas) |
| Volume total de dados cabe no limite de memória do workspace/licença? | Sim | Não necessariamente | Fatos grandes ficam de fora, dimensões cabem |
| A fonte de dados já é performática o suficiente para consultas diretas? | N/A | Sim (banco bem indexado) | Sim para as tabelas em DirectQuery |
| Refresh agendado (ex: a cada hora/diariamente) é suficiente? | Sim | Não | Depende da tabela |
| Há requisito de governança que impede copiar os dados para o Power BI? | Não | Sim | Parcial |

**Composite:** quando a resposta é mista — ex: tabela fato transacional muito grande em DirectQuery + dimensões pequenas (produto, cliente, calendário) em Import, usando agregações para acelerar consultas sobre o fato grande.

## Modelo Estrela — referência rápida (Fase 2)

```
        Dim_Calendario
             │
Dim_Produto ─┼─ Fato_Vendas ─┼─ Dim_Cliente
             │
        Dim_Loja/Região
```

- **Tabelas fato**: granulares (uma linha por transação/evento), majoritariamente numéricas + chaves estrangeiras.
- **Tabelas dimensão**: descritivas, com atributos para filtro/agrupamento, hierarquias (ex: Ano > Trimestre > Mês > Dia).
- **Tabela calendário**: sempre presente e marcada como "Date Table" quando há qualquer medida de time intelligence (`TOTALYTD`, `SAMEPERIODLASTYEAR`, etc.).
- **Relacionamentos**: direção única (single) sempre que possível; bidirecional só quando genuinamente necessário (aumenta risco de ambiguidade e impacto de performance).

## RLS — referência rápida (Fase 2, testado na Fase 5)

- **Estática**: papéis fixos (ex: "Gerente Regional Sul" vê só linhas da região Sul) — definida em Roles do Power BI Desktop.
- **Dinâmica**: baseada no usuário logado via `USERPRINCIPALNAME()`/`USERNAME()` cruzado com uma tabela de mapeamento usuário→região/departamento — escala melhor quando há muitos papéis.
- **Teste obrigatório**: "View as roles" no Power BI Desktop para cada papel antes de publicar (Artigo V da Constitution).

## Governança de Publicação — referência rápida (Fase 6)

```
Workspace Dev  →  Workspace Test  →  Workspace Produção  →  App (distribuição)
```

- Workspaces separados por estágio (ou Deployment Pipelines nativas do Power BI para automatizar a promoção).
- Gateway configurado quando há fonte de dados on-premises.
- Agendamento de atualização definido conforme a necessidade real de atualidade dos dados (não "a cada 15 min" por padrão sem necessidade).
- Distribuição para usuários finais via **App do Power BI Service** (não compartilhamento de `.pbix` nem link direto ao workspace de produção).
