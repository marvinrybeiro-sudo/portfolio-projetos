# Checklist — QA & Validação (Gate da Fase 5)

Auditoria **estática** (sem Desktop) em 17/11/2026 pelo `especialista-qa`: leitura do `testepbip`, das specs `deneb/`, do gerador e do `CLAUDE.md`. Nenhum modelo, visual ou spec foi alterado. Evidências em `arquivo:linha`. Detalhes em `checklists/qa-2026-10-26.md` (auditoria anterior) e no relatório ao final.

## Obrigatórios (🔴)

| Item | Status | Justificativa (evidência) |
|---|---|---|
| 🔴 Números validados contra fonte independente | ⏳ **CONCERNS — pendente Desktop** | Já houve réplica independente (QA 26/10) batendo com a planilha local. O `CLAUDE.md:105–128` traz a referência vigente (05/11: 60 balanças, 326 pesos, 66 vencidos; simulação com 95 atividades). **Não validável por arquivo:** o Desktop lê o SharePoint (`CLAUDE.md:148`), não a cópia local. |
| 🔴 Performance com volume de produção | ⏳ **pendente Desktop** | Volume pequeno, mas animação da Início a 25 q/s, `Busca_Tag` bidirecional e medidas `REMOVEFILTERS`+`LOOKUPVALUE` só se medem no Desktop (`CLAUDE.md:161`). |
| 🔴 RLS testada por papel | ⏳ **N/A a confirmar** | Nenhum papel definido no modelo; depende da confirmação do usuário de público único (`qa-2026-10-26.md:17`). |
| 🔴 Consistência entre páginas | ❌ **CONCERNS** | **Passa:** specs embutidas = `deneb/` (6 idênticas; `home.json` difere só no que o gerador injeta: dados `menu` e `cartoesA` 204→184); mesmo contexto de filtro (Início e cartões usam as mesmas medidas); `NoFilter` do período → cartões/árvore em `page.json:34–45`; navegação e logo → Início em todas as páginas; azul `#0057A5` no tema/specs, sem resíduo `#0058A6`. **Falha:** `pages.json:9` abre no "Como usar" (0003) em vez da Início (0002, `gerar_pagina.py:808`, `CLAUDE.md:161`); Simulação abre com horizonte 30 e sábado 4 h (`a1c0b2a1ad0e5e1a4021/visual.json:45,151` e `a1c0b2a1ad0e5e1a4027/visual.json:45,151`) em vez de 12/1/7/5 (`gerar_pagina.py:628`). |
| 🔴 Atualização (refresh) sem erro | ⏳ **pendente Desktop** | Só o Desktop confirma refresh pelo SharePoint sem erro de dependência circular (`CLAUDE.md:149,166`). |

## Recomendados (🟡)

| Item | Status | Justificativa (evidência) |
|---|---|---|
| 🟡 Usuário real testou | ⏳ **pendente** | Nenhuma sessão observada registrada. |
| 🟡 Acessibilidade (contraste, alt text, tabulação) | ⚠️ **CONCERNS** | **Contraste PASS:** `paleta.py` — `#56697A` 5,68, `#B83740` 5,74, `#8A5A00` 5,93, `#17694F` 6,62 (branco); `#566978` 4,90 sobre `#E6EFF8`; branco/`#0057A5` 7,22. Cores claras (`#C2820F` 3,23, `#7D8D99` 3,42, `#D84A52` 4,18) não aparecem como texto nas specs — só como elementos gráficos (≥ 3:1). **Alt text parcial:** os 7 Deneb e os botões de menu têm; faltam os segmentadores `0103`, `0104`, `0107`, `0109`, o botão `0108` e `4022`, `4023` (`visual.json:13`, sem `altText`). **Tabulação:** `tabOrder` 1 repetido em todas as páginas (traço + descritor + nome da página); ordem real só no Desktop. |

## Achados destaque (estáticos)

| # | Grav. | Onde | Evidência | Correção sugerida | Encaminhar |
|---|---|---|---|---|---|
| B1 | Média | `pages.json:9` | `activePageName = a1c0b2a1ad0e5e1a0003` ("Como usar"); o gerador grava HOME em `gerar_pagina.py:808`. O `git diff --cached` mostra que era 0002 e foi alterado por gravação do Desktop. | Deixar a Início ativa e salvar no Desktop; ou regerar com o Desktop fechado (cuidado: regerar desfaz A2). | especialista-relatorio |
| B2 | Média | Simulação `4021`, `4027` | Horizonte salvo `30D` e sábado `4D` (`visual.json:45,151`); o esperado é 12/1/7/5 (`gerar_pagina.py:628`, `CLAUDE.md:28,117,175`). As referências de `CLAUDE.md:113–122` não aparecem ao abrir. | Regravar 12 / 1 / 7 / 5 no Desktop e salvar. | especialista-relatorio |
| B3 | Baixa | Como usar `2023/visual.json:47` | Título "Diretoria, Área e **Vínculo dos pesos**" cita segmentador removido em 28/10 (`gerar_pagina.py:430`, o visual `0106` não existe). As 3 colunas não explicam Simulação/capacidade/período/passado (A9 antigo). | Trocar o texto e acrescentar bloco da Simulação. | especialista-relatorio |
| B4 | Baixa | Visão/Simulação (alt text) | Segmentadores e "Limpar filtros" sem `altText`; `tabOrder` 1 repetido. | `visual(..., alt=...)` no gerador; tirar o traço da tabulação. | especialista-relatorio |
| B5 | Baixa (herdado) | `deneb/simulacao.json` sinais `capacidade`/`saldo`/`saldoAtr`/`nAcima` | Métricas calculadas em Vega enquanto as medidas DAX equivalentes existem sem uso (A5 de `qa-2026-10-26.md:113`). | Usar as medidas DAX ou marcar como "conferência". | especialista-dados + relatorio |

**Não é achado:** `#56697A` é token `status-sem-data-texto` legítimo (`design-system-empresax/tokens/tokens.json:97`); o filtro de data salvo que escondia as vencidas (A1 de 26/10) foi removido — `0109/visual.json` não tem valor salvo; a busca por TAG abre vazia; o bookmark "Estado Inicial" vale para todos os visuais (sem `targetVisualNames`).

## Verdict

- **CONCERNS (gate ainda aberto)** — os itens 🔴 dependem do Desktop e há 2 inconsistências estáticas ativas (B1, B2) que fazem o relatório abrir fora do estado de referência. Corrigir B1–B2, rodar o roteiro do Desktop, confirmar RLS/público único e fazer a sessão com usuário real; B3–B5 podem seguir como CONCERNS aceitos.
- **PASS**: todos os 🔴 marcados, sem ressalvas → seguir para Fase 6 (Governança & Publicação).
- **FAIL**: algum 🔴 não marcado com dado incorreto/vazamento/performance inaceitável → volta para Fase 4, 3 ou 2.

## Só o usuário pode validar no Desktop

1. Atualizar (SharePoint) sem erro e conferir os números vigentes de `CLAUDE.md:105–128` (60/326, 66 vencidos; 95 atividades, capacidade/saldo da referência 05/11).
2. B1/B2: abrir na Início e com 12/1/7/5 antes de salvar.
3. Início: timer do Vega (herói e ilustração a 25 q/s não ficarem zerados); navegação dos botões transparentes; repetição da animação a cada clique.
4. Interações: `__selected__` no modo avançado (destaque/2º clique), filtro cruzado `datum.X` com `{limit: 2500}`, Ctrl/Shift+clique, "Limpar filtros", clique em semana da Simulação.
5. Cantos arredondados gravados em `shape`, traço de 1 px, alinhamento do cabeçalho e dos segmentadores; ordem de tabulação real.
6. Performance (Performance Analyzer) e sessão com planejador; confirmação de RLS e do aval da Comunicação (decisões 6–8) antes de publicar.
