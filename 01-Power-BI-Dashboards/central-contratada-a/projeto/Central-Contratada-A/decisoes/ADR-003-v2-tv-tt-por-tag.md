# ADR-003 — v2 do painel: só Tanques e Vasos e Troca de Tubos, navegação por tag (macro → micro)

**Data:** 30/11/2026
**Status:** Proposta: escopo decidido pelo usuário; detalhes dependem de V1–V5 do brief
**Decisor:** Usuário (gestor do projeto Central Contratada-A)

## Contexto

A v1 (brief rev. 4, 29/11/2026) cobria os 7 contratos: uma visão geral, uma página de Tanques e Vasos e um esqueleto para TT, HJ e SOI. Os protótipos estão aguardando aprovação. Em 30/11/2026 o usuário pediu: "focar só em Tanques e Vasos e Troca de Tubos, pode tirar SOI, queremos agora filtrar por Tag e ter uma visão mais micro, quando a pessoa clicar no tag e abrir a visão".

Restrições vistas nos dados (planilha de coleta, 30/11/2026):
- as 44 tags cadastradas são de TV; não há tag de TT cadastrada e TT não tem lançamento;
- 32 das 34 tags de TV com serviço têm 1 serviço só, e só 2 aparecem em mais de um fechamento;
- os contratos CONTRATADA-B só têm medição por contrato, sem dado por tag.

## Opções avaliadas

| Opção | Resumo | Motivo da escolha/rejeição |
|---|---|---|
| A. Manter a v1 e só acrescentar um filtro de tag | 7 contratos, páginas por frente | Rejeitada: contraria o pedido (tirar o SOI, foco em TV e TT) e não dá a visão micro |
| **B. v2 com TV + TT, macro por tag e drill-through para a micro da tag** | Macro: tags filtráveis (Tag, Frente, Área, Fechamento) e o saldo dos 4 contratos (se V4). Micro: ficha da tag com serviços, custos, prazo, impacto em horas, tubos, justificativas e histórico | **Escolhida:** é o pedido do usuário; reusa o modelo e as medidas existentes, sem KPI novo; o drill-through é nativo |
| C. Uma página por tag, ou dica de contexto no lugar da micro | Detalhe só ao passar o mouse | Rejeitada: a dica não comporta justificativa longa nem a lista de serviços |

## Decisão

A v2 cobre TV-MON, TV-FER, TT-MON e TT-FER. O **SOI sai** (usuário, 30/11/2026). O **Hidrojato** depende de V1, com recomendação de sair. A navegação é **macro (quais tags pedem atenção) → clique → micro (o que aconteceu nesta tag)**, só com os KPIs já definidos no brief e no catálogo de medidas.

## Consequências

- **Modelo:** nada muda agora. As tabelas e medidas de HJ e SOI ficam no PBIP, sem visual. Depois de V1–V5, o `especialista-dados` avalia:
  - a medida/coluna de ordem da lista (V3);
  - o campo de drill-through (`Dim_Tag[Tag]`);
  - o tratamento das tags filhas de bancada, que não têm lançamento;
  - a remoção de HJ/SOI, se o usuário confirmar.
- **Protótipos:** os v1 (`visao-geral`, `frentes`, `tanques-vasos`) deixam de ser candidatos à aprovação. Recomendação (V5): arquivar em `prototipos/_arquivo/v1/` e criar `macro-tags` e `micro-tag`.
- **TT:** enquanto não houver tags de TT cadastradas e o primeiro `Fech_TT`, a macro e a micro de TT são esqueleto ("aguardando o primeiro fechamento"), sem número inventado.
- **Micro:** precisa funcionar com 1 serviço e 1 fechamento (o caso comum hoje). O histórico por fechamento ganha valor à medida que os fechamentos se acumulam.
- **Pendências 5 (HH do SOI) e 6 (equipamentos do HJ):** deixam de bloquear a v2.
- **Fallback:** se o drill-through não atender (por exemplo, no App), usar um botão "ver tag" com indicador de página e filtro de tag.

## Pendências para fechar a decisão
- [ ] V1–V5 do `dashboard-brief` (rev. 5) — dono: usuário
- [ ] Cadastro das tags de TT, com área — dono: usuário/contratada
- [ ] Aprovar os protótipos `macro-tags` e `micro-tag` antes de qualquer visual (regra 1) — dono: usuário
