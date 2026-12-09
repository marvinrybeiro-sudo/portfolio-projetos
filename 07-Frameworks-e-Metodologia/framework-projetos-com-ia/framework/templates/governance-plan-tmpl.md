# Plano de Governança & Publicação — {Nome do Projeto}

> Preenchido na Fase 6. Ver `agents/governance-agent.md`.

## Workspaces

| Workspace | Estágio | Quem tem acesso de edição |
|---|---|---|
| {ex: BI-Vendas-Dev} | Dev | {equipe de desenvolvimento} |
| {ex: BI-Vendas-Test} | Test/UAT | {desenvolvimento + validadores de negócio} |
| {ex: BI-Vendas-Prod} | Produção | {apenas administradores} |

Deployment Pipeline configurada? {sim/não}

## Distribuição

- Nome do App: {ex: Dashboard de Vendas}
- Quem recebe acesso: {grupos/usuários}
- Nível de acesso: {visualização / build}

## Gateway (se houver fonte on-premises)

- Fonte: {ex: SQL Server interno}
- Gateway configurado e testado? {sim/não}

## Agendamento de Atualização

- Frequência: {ex: diária às 6h}
- Testado sem erro? {sim/não}

## Mapeamento de RLS

| Papel (do data-model-tmpl) | Usuários/Grupos no Power BI Service |
|---|---|
| {ex: Gerente Regional Sul} | {grupo AD "Gerentes-Sul"} |

## Certificação do Dataset

Certificado/Promovido? {sim/não} — necessário se reutilizado por outros relatórios.

## Comunicação

- Público a avisar: {lista}
- Canal: {e-mail, Teams}
- Onde encontrar o relatório: {link do App}

## Responsável pela Manutenção

- Dono do relatório: {nome}
- Contato para dúvidas/problemas: {canal}

---
**Status:** Draft / Aprovado / Publicado
**Data de publicação:** {data}
