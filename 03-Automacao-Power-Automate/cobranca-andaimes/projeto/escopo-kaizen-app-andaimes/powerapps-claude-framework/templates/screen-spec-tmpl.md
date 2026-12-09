# Screen Spec — {Nome da Tela/Formulário/View}

> Preenchido na Fase 4, um por tela. Ver `agents/app-builder-agent.md`.

## Propósito

{Que ação o usuário completa nesta tela?}

## Tipo

Canvas Screen / Model-Driven Form / Model-Driven View / Business Process Flow stage

## Dados

| Tabela (do Data Model) | Colunas usadas | Operação (ler/criar/editar/excluir) |
|---|---|---|
| {ex: Pedido} | {Nome, Status, Data} | {ler, editar} |

## Componentes do Design System usados

{Lista de Canvas Components/padrões de forms usados, referenciando design-system-tmpl.md}

## Lógica / Regras (Power Fx ou Business Rules)

| Regra | Condição | Ação |
|---|---|---|
| {ex: Ocultar botão Aprovar} | {Status <> "Pendente"} | {Visible = false} |

## Delegação / Performance

- Existe filtro/busca sobre um dataset que pode crescer? {sim/não}
- Fórmula é delegável? {sim/não — se não, qual o plano de mitigação (ex: paginação, view pré-filtrada no Dataverse)}

## Navegação

| De | Para | Gatilho |
|---|---|---|
| {Tela Lista} | {esta tela} | {clique em item} |
| {esta tela} | {Tela Detalhe} | {botão Salvar} |

---
**Status:** Draft / Implementado / Testado
