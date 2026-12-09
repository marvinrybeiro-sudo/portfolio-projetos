# Modelo de Dados — {Nome do Projeto}

> Preenchido na Fase 3. Ver `agents/data-architect-agent.md`.

## Plataforma de Dados

**Escolha:** Dataverse / SharePoint Lists / SQL Server / Azure SQL

**Justificativa:** {referenciar Artigo III da Constitution — por que essa escolha e não Dataverse por padrão, se aplicável}

## Tabelas

### Tabela: {Nome}

| Coluna | Tipo | Obrigatório? | Descrição |
|---|---|---|---|
| {ex: Nome} | Texto | Sim | |
| {ex: Status} | Choice | Sim | Valores: {lista} |

**Relacionamentos:**
- {ex: 1:N com Tabela X — um {Nome} tem vários {X}}

(repita esta seção para cada tabela)

## Choices/Option Sets Reutilizáveis

| Nome | Valores | Usado em |
|---|---|---|
| {ex: StatusPedido} | {Pendente, Aprovado, Rejeitado} | {Tabela A, Tabela B} |

## Matriz de Segurança

| Security Role | Tabela | Criar | Ler | Editar | Excluir |
|---|---|---|---|---|---|
| {ex: Vendedor} | {ex: Pedido} | Sim | Sim (próprios) | Sim (próprios) | Não |
| {ex: Gerente} | {ex: Pedido} | Sim | Sim (todos) | Sim (todos) | Sim |

## Column-Level Security

{Campos sensíveis que precisam de segurança em nível de coluna, se houver}

## Migração de Dados Legados

- Origem: {planilha/sistema atual}
- Estratégia: {import manual, Power Automate, Dataflow}

## Regras de Negócio Candidatas a Business Rules/Automação

{Liste regras que devem viver no nível de dados/automação, não só na tela}

## Auditoria

{Tabelas que precisam de audit log habilitado}

---
**Status:** Draft / Aprovado
**Aprovado por:** {nome, data}
