# ADR-001 — Visuais HTML interativos dentro do Power BI (Deneb)

**Data:** 19/10/2026
**Status:** Proposta — aguardando confirmação da TI sobre o visual Deneb no tenant
**Decisor:** Usuário (responsável pelo projeto Central de Balanças)

## Contexto

A especificação da página `Visão Operacional` previa visuais nativos (Matriz, Cartões, Colunas, Tabela). A Matriz nativa não foi provada para a árvore Diretoria → Área → Balança → Peso: as duas fatos não compartilham uma hierarquia única e `Dim_Asset_eAM` tem ~18 mil ativos para ~62 balanças. O usuário solicitou visuais HTML totalmente interativos.

## Opções avaliadas

| Opção | Resumo | Motivo da escolha/rejeição |
|---|---|---|
| A. Página HTML independente | Script lê os Excel e gera HTML com dados embutidos | Rejeitada: sai da governança do Power BI (Artigo VII) e da atualização agendada |
| **B. Deneb (certificado) + HTML Content dentro do Power BI** | Especificações Vega/Vega-Lite alimentadas pelo modelo semântico | **Escolhida:** mantém modelo, medidas validadas, refresh e App; permite seleção cruzada e tooltips |
| C. Visual customizado próprio (`pbiviz`) | TypeScript/D3 empacotado | Rejeitada nesta versão: exige Node.js e aprovação de visual organizacional |

## Decisão

Construir os sete visuais da `Visão Operacional` com Deneb (e HTML Content onde a árvore expansível exigir), mantendo slicers nativos e o modelo semântico do `testepbip` como fonte única.

## Consequências

- Altera a diretriz "visuais nativos primeiro" do `design-system-empresax.md` e do `wireframe-homepage.md` para esta página.
- Exige uma tabela de hierarquia achatada (`Hierarquia_Ativos`) no modelo — Fase 2 é reaberta.
- Cada visual Deneb fica versionado como especificação JSON no projeto.
- **Fallback:** se a TI não liberar o Deneb, voltar à Matriz nativa + tabela de hierarquia (mesmo modelo).

## Pendências para fechar a decisão

- [ ] TI confirma que o Deneb (AppSource, certificado) é permitido no tenant EmpresaX.
- [ ] Confirmar licença Power BI disponível (Pro / Premium / Fabric).
