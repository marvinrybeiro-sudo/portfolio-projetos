# Plano de ALM / Lançamento — {Nome do Projeto}

> Preenchido na Fase 6. Ver `agents/launch-agent.md`.

## Ambientes

| Ambiente | Tipo (sandbox/produção) | URL | Finalidade |
|---|---|---|---|
| Dev | Sandbox | | Desenvolvimento, solution não-gerenciada |
| Test/UAT | Sandbox | | Validação antes de produção |
| Produção | Produção | | Uso real dos usuários finais |

## Estrutura da Solution

- Nome da solution: {ex: PowerApp_NomeDoProjeto}
- Versão: {ex: 1.0.0.0}
- Componentes incluídos: {tabelas, app(s), flows, connection references, environment variables, security roles}

## Connection References / Environment Variables

| Nome | Tipo | Valor em Dev | Valor em Produção |
|---|---|---|---|
| {ex: conn_SharePoint} | Connection reference | {conta dev} | {conta produção} |
| {ex: env_UrlAPI} | Environment variable | {url dev} | {url produção} |

## Plano de Deploy

1. {Exportar solution gerenciada de Dev}
2. {Importar em Test/UAT, validar checklist QA}
3. {Importar em Produção}
4. {Configurar connection references/environment variables no ambiente de destino}

## DLP Policies

- Conectores usados pelo app: {lista}
- Validado contra as DLP policies do tenant? {sim/não, detalhes}

## Plano de Rollback

{O que fazer se algo crítico for encontrado logo após o lançamento — ex: reimportar versão anterior da solution, desativar flow específico}

## Comunicação e Treinamento

- Público a avisar: {lista}
- Canal: {e-mail, Teams, reunião}
- Material de treinamento: {sim/não, onde}

## Monitoramento Pós-Lançamento

- Responsável: {nome}
- Período de acompanhamento intensivo: {ex: primeiros 5 dias úteis}
- Onde ver erros: {Power Automate run history, Application Insights, feedback direto dos usuários}

---
**Status:** Draft / Aprovado / Lançado
**Data de lançamento:** {data}
