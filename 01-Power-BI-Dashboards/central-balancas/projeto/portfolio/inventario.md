# Inventário de ativos do case — Central de Balanças

**Status:** Etapa 2 do fluxo do squad de portfólio — inventário concluído, **aguardando o briefing** (`portfolio/briefing.md`) para virar plano.
**Finalidade:** saber o que o case pode contar, de onde vem cada fato e o que precisa de anonimização/autorização antes de virar peça pública.
**Fontes percorridas:** `CLAUDE.md`, `decisoes/ADR-001-visuais-html-deneb.md`, `decisoes/ADR-002-distribuicao-design-system.md`, `deneb/`, `prototipos/`, `_backup/`, listagem de arquivos do repositório e `git log`.
**Regra de ouro:** os dados são internos da EMPRESAX. Tudo marcado 🔴 ou 🟡 fica de fora de peça pública até o usuário liberar **por escrito** no `briefing.md`. Mesmo o marcado 🟢 depende da autorização geral (D9).

## Legenda de sensibilidade

| Marca | Significado |
|---|---|
| 🔴 **Alto** | Dado operacional real ou identificador: nunca em peça pública sem autorização explícita e anonimização. |
| 🟡 **Médio** | Contém nomes de marca, tenant, caminhos internos, TAGs ou números escondidos no conteúdo; anonimizar por padrão. |
| 🟢 **Baixo** | Processo, método ou decisão sem dado identificável; ainda assim depende da autorização D9. |

---

## 1. Decisões e ADRs 🟡

| Ativo | O que sustenta no case | Sensibilidade |
|---|---|---|
| `decisoes/ADR-001-visuais-html-deneb.md` (19/10) | Decisão de arquitetura: Deneb dentro do Power BI (opção B) vs. página HTML independente vs. `pbiviz`; mantém modelo semântico como fonte única; traz o **fallback** (Matriz nativa) e **pendências** (TI/liberação do visual, licença Pro/PPU/Premium/Fabric). | 🟡 cita tenant **EmpresaX**; o resto é decisão técnica. |
| `decisoes/ADR-002-distribuicao-design-system.md` (23/10) | 15 fatos com fonte (Microsoft Learn) + 9 opções avaliadas + decisão de biblioteca SharePoint/página moderna/PDF; mostra processo de decisão com pesquisa e rejeições justificadas (HTML renomeado, site externo público, CDN de fonte comercial). | 🟡 cita EmpresaX, EMPRESAX, caminhos SharePoint, suposições S1–S5. |
| `decisoes/plano-publicacao.md` | Plano de publicação/distribuição (referenciado no `CLAUDE.md`). | 🟡 pode conter caminhos, licenças e decisões de tenant — conferir antes de usar. |
| `CLAUDE.md` — tabela de etapas 0–7 | Fio condutor do projeto: organização → arquitetura → modelo → contrato de dados → spike → visuais → interações/QA → home/menu/animação → simulação → período/Manutenível → cabeçalho → publicação (não feita). Data de cada marco (19/10 a 05/11). | 🟡 mistura fatos seguros com TAGs, números e caminhos internos. |
| `CLAUDE.md` — "Observações técnicas" | Decisões rastreáveis: protótipo antes do visual, filtro cruzado `datum.X` + `{limit: 2500}`, `__selected__`, hierarquia achatada, botão "Limpar filtros", calendário dinâmico, TAG do peso = Asset Number, Manutenível, empilhamento por área desligado. | 🟡 contém TAGs reais e números. |

**LIMITAÇÃO IMPORTANTE (honestidade de status):** `git log` tem **um único commit** (`09fcc45`, "Versão inicial da Central de Balanças"). Não há histórico de commits que sustente narrativa de evolução — a evidência de evolução está em `_backup/` e nas datas do `CLAUDE.md`. Não apresentar "histórico git" como se existisse.

---

## 2. Protótipos (regra: protótipo aprovado antes do visual)

| Ativo | Status conforme arquivos | Sensibilidade |
|---|---|---|
| `prototipos/simulacao/` (`index.html`, `estilo.css`, `app.js`, `dados.js`, `gera_dados.py`, `deneb/*.json`, `empresax-logo.png`) | **Aprovado em 21/10** (`CLAUDE.md` etapa 6d); barras de cor única; gerado no PBIP em 21/10. | 🔴 `dados.js` e `gera_dados.py` com dados operacionais; 🟡 logo. |
| `prototipos/home/` (`index.html`, `estilo.css`, `app.js`, `captura/inicio.png`, `deneb/ilustracao-balanca.json`, `empresax-assinatura-cor-456.png`) | **Aprovado em 29/10** (`CLAUDE.md` etapa 6c): herói trocado para balança integradora de correia transportadora. | 🔴 números no herói; 🟡 assinatura, captura. |
| `prototipos/cabecalho/` (`PLANO.md`, `index.html`, `estilo.css`, `app.js`, `dados.js`, `img/`) | **Aprovado em 27/10**, variação A ("tudo desce 20 px"); gerado no PBIP em 27/10. | 🟡 assinatura EMPRESAX, `antes-empresax-consortium-logo.png`, plano. |
| `prototipos/arvore-rotas/` (`index.html`, `app.js`, `specs.js`, `estilo.css`, `dados.js`, `gera_dados.py`, `teste.js`, `vendor/vega-bundle.js`, `deneb/`, `captura/`) | Spike/protótipo da árvore (19/10, etapa 4 do `CLAUDE.md`), com **11 capturas**. **Aprovação explícita não localizada nos arquivos lidos — confirmar com o usuário antes de chamar de "aprovado".** | 🔴 TAGs e códigos de balanças aparecem nas capturas e nos dados; 🟡 assinatura. |
| Regra em `CLAUDE.md` (21/10) | "Nenhum visual é criado no Power BI antes de o usuário aprovar um protótipo em HTML + CSS + JS." | 🟢 ótimo material didático sobre processo. |

---

## 3. Specs Deneb, gerador e modelo 🟡/🔴

| Ativo | O que contém | Sensibilidade |
|---|---|---|
| `deneb/cartoes-situacao.json` | 4 cartões clicáveis (Vencidas, Esta semana, Até 30 dias, Em dia), tabela desconectada `Situacao_Prazo`, cores por status. | 🔴 contagens reais. |
| `deneb/arvore-ativos.json` | Árvore Diretoria › Área › Balança › Peso, expansão/rolagem, filtro cruzado, selos ("sem data", "compartilhada", "N venc."). | 🔴 TAGs e nomes de áreas/diretorias. |
| `deneb/agenda-semanal.json` | Agenda ISO por semana com rolagem lateral e coluna "Atrasadas". | 🔴 datas/contagens; 🟡 cores EMPRESAX. |
| `deneb/proximas-calibracoes.json` | Lista de próximas calibrações, atrasos no topo, "última calibração" nas dicas. | 🔴 TAGs e datas. |
| `deneb/home.json` | Página Início: herói com totalizador animado, ilustração da integradora, % em dia, barra empilhada, cartões do menu. | 🔴 números do herói; 🟡 marca. |
| `deneb/simulacao.json` | Resumo + demanda × capacidade; sinal `empilharPorArea` **desligado** (decisão futura reservada). | 🔴 HH, capacidade, diretorias. |
| `deneb/simulacao-lista.json` | Lista com resumo da semana clicada, seção "PASSADO · previsto, não executado". | 🔴 HH e TAGs. |
| `deneb/gerar_pagina.py` | Gerador das 4 páginas (1600×900), tema, menu, constantes de layout e animação; `MENU` numera as páginas; regrava a página inteira com o Desktop fechado. | 🟢 código/método; 🟡 nomes EMPRESAX e constantes de marca. |
| `testepbip/` | Relatório Power BI (modelo + páginas) — fonte única do projeto. | 🔴 contém dados internos e a planilha carregada. |

---

## 4. Antes/depois — evidência de evolução (`_backup/`, 36 pastas)

Grupos com valor de case (a lista completa está em `_backup/`):

| Grupo | Pastas (exemplos) | O que mostra |
|---|---|---|
| Estrutura e fonte | `2026-10-19-etapa2/`, `2026-10-19-sharepoint/`, `2026-10-20-base-controle/`, `2026-10-20-copia-local/`, `2026-10-21-antes-sharepoint/` | migração de `SharePoint.Files` → `SharePoint.Contents`, ida e volta da cópia local, troca de fonte para uma planilha só. |
| Visuais e interação | `2026-10-20-auditoria-design/`, `2026-10-20-selecao/`, `2026-10-20-botao-tag/`, `2026-10-21-compartilhados/`, `2026-10-21-minicards/`, `2026-10-21-segmentadores/` | auditoria de design, seleção nos Deneb, TAG, pesos compartilhados, cartões e segmentadores. |
| Simulação e capacidade | `2026-10-21-simulacao/`, `2026-10-21-simulacao-pagina/`, `2026-10-22-periodo-manutenivel/`, `2026-10-22-resumo-semana/`, `2026-10-22-segmentadores-topo/`, `2026-11-05-rotas/`, `2026-11-10-validade-rota/` | evolução da pergunta "cabe na capacidade?" até rotas e validade de rota. |
| Marca e design system | `2026-10-23-shadcn/`, `2026-10-23-kit/`, `2026-10-23-decisoes-v03/`, `2026-10-23-cabecalho/`, `2026-10-29-home-integradora/`, `2026-10-29-docs/` | geração do kit, decisões v0.3, cabeçalho, ilustração nova. |
| Regras de dados | `2026-10-22-corrige-atualizacao/`, `2026-10-27-tag-provisoria/`, `2026-10-28-asset-tag-peso/`, `2026-10-28-desc-tooltip/`, `2026-10-20-trava-eam/`, `2026-10-20-calendario/` | Manutenível, TAG provisória → Asset Number, descrição na dica, trava de cabeçalhos, calendário dinâmico. |

Todos os backups são **🔴/🟡** (código + dados + marca). Para o case, servem como **prova de iteração** — nunca como anexo público sem anonimização.

---

## 5. Capturas e evidências visuais 🔴/🟡

| Ativo | Quantidade / conteúdo | Sensibilidade |
|---|---|---|
| `prototipos/arvore-rotas/captura/` | 11 PNGs (inicial, clique, atrasada, c13c14, b17, a1a2-com-rodape, naovinc, mista, umpeso, texto, atual) | 🔴 TAGs reais visíveis nas telas. |
| `prototipos/home/captura/inicio.png` | 1 PNG da Início | 🔴 números; 🟡 assinatura. |
| `checklists/qa-desktop-2026-10-29.md`, `checklists/qa-2026-10-26.md` | Registros de validação no Desktop | 🔴 números comparados; 🟢 formato do checklist. |
| **Não existe** captura do PBIP final nos arquivos | Só dos protótipos — ver pergunta E3 do briefing | — |

---

## 6. Referências numéricas (todas 🔴 — internas, com data e cópia)

| Referência | O que é | Estado |
|---|---|---|
| 15/10 e 20/10/2026 (`CLAUDE.md`) | Contagem nas abas da planilha: balanças 63 / vencidas 17 / até 30 dias 5 / em dia 41 / esta semana 1; pesos ativo 329, ativo+desativado 404. | Histórico — superada. |
| 21/10 e 22/10/2026 | Coluna Manutenível entra; balanças 60, pesos ativos 328; simulação 12/52 semanas com capacidade 480/2.080 HH. | Histórico — superada. |
| 29/10/2026 | Totais 60 balanças / 326 pesos ativos; simulação 36 ocorr. / 171,5 HH (12 sem.) e 156 / 828,5 (52 sem.); Início "9 ativos vencidos", 82,9 % em dia. | Superada para Simulação e Início; totais 60/326 seguem valendo. |
| **05/11/2026 — VIGENTE** | Cópia local 09:49; 95 atividades (60 balanças + 35 rotas); 12 sem.: 45 ocorr., 269,5 HH, 44 atrasadas (318,5 HH), capacidade 480, saldo +210,5, com atrasadas −108,0, 3 semanas acima; 52 sem.: 209 ocorr., 1.624 HH, capacidade 2.080, saldo +456,0, com atrasadas +137,5, 19 semanas acima; HH por diretoria; Início "66 ativos vencidos", 82,9 % em dia. | **Pendente de conferência no Desktop** — não afirmar como validado. |
| Scripts de referência | `scratchpad/` (fora do repositório), `_backup/2026-11-05-rotas/scripts/sim2.py`; `scratchpad/simulacao/ref22.py` (citado). | 🔴 números; 🟢 método de cálculo como processo. |
| Planilhas na raiz | `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` (fonte oficial), `Assets.xlsx`, `db_Balancas_Pesos.xlsx`, `db_original_auditar.xlsx`, `mapeamento_asset_location_area.csv`, vários `Simulador HH - *.xlsx`, `Balanceamento Plano de Manutenção - Balança - Tags.xlsx` | 🔴 máxima sensibilidade: TAGs, datas, HH, localização. |

**Atenção ao escrever:** a tabela acima existe para **não inventar** — qualquer número usado em peça pública deve vir dela, com a data certa, e só depois da liberação D3. Nunca misturar referências de datas diferentes.

---

## 7. Marca, design system e Figma 🟡/🔴

| Ativo | O que sustenta | Sensibilidade |
|---|---|---|
| `design-system-empresax/` (v0.2 → v0.3, 16 decisões de 23/10) | Tokens DTCG → CSS/shadcn → kit `.potx`/`.dotx`/tema Power BI/PDF; azul `#0057A5`, Helvetica/Arial, assinatura ≥ 113 px, traço `#C5D8EA`, escala/raios. | 🟡 marca EMPRESAX; 🟢 decisão de construir design system como parte do projeto. |
| `templates/assets/empresax-assinatura-cor-456.png` / `EmpresaXLogo.png` | Assinatura 114 × 77 usada no cabeçalho das 4 páginas. | 🔴/🟡 identidade visual — só com autorização D2/D8. |
| `Manual de Identidade da EMPRESAX.pdf` (raiz) | Referência de marca. | 🔴 documento interno. |
| `design-system-empresax/distribuicao/guia-publicacao-sharepoint.md` | Guia de publicação da biblioteca. | 🟡 caminhos/tenant. |
| Figma "Design System EMPRESAX v0.3" (link no `CLAUDE.md`) | Página Design System pronta (244 variáveis, 25 estilos, 124 variantes); App mobile com 8 telas e 26 reações; **Dashboard e Slides não iniciados** (cota do plano Starter). | 🔴 link interno + dados de tela (KPIs 8/0/0/52); 🟢 lição sobre restrição de cota como contexto, se anonimizado. |
| `balanceamento/kit-brainstorm-2026-11-11/` | Briefing e "leia-me" de brainstorm de balanceamento (11/11). | 🔴/🟡 conteúdo interno — conferir antes de usar. |

---

## 8. Processo e metodologia (melhor material didático) 🟢

| Ativo | O que sustenta |
|---|---|
| `00-constitution.md` | 8 artigos, entre eles **I — perguntas antes de métricas**, **VII — governança de publicação**, **VIII — sem invenção**. |
| `01-guia-mestre.md`, `workflows/powerbi-lifecycle.md` | Fluxo de fases do framework. |
| `kit-projeto-controle/` | Kit completo: templates, checklists, agentes, metodologia/playbook, `memoria-semente/` (inclui `sem-inventar-numeros.md`, `prototipo-antes-do-visual.md`, `design-system-sempre.md`), `referencia-gerador/`, `marca-empresax/`. |
| `.claude/agents/` | Squads especializados (dados, design, discovery, governança, QA, relatório, qualidade, portfólio) — mostra organização do trabalho. |
| `checklists/` (qa, dax, data-model, design, governance, discovery), `qualidade/`, `auditoria/2026-10-22-balancas.md`, `auditoria/2026-10-23-pesos.md` | Gates, auditorias e reconciliação — prova de que número foi conferido, não chutado. |
| `README.md` do projeto e `portfolio/README.md` | Visão geral e playbook do squad. |

Mesmo esses arquivos podem conter nomes EMPRESAX embutidos; conferir na revisão final.

---

## 9. Pendências que limitam o que o case pode afirmar

| Pendência (origem: `CLAUDE.md` / ADRs) | Impacto no case |
|---|---|
| Validação no Desktop das mudanças de 27/10 (cabeçalho), 29/10 (ilustração, desempenho 25 q/s, formato pt-BR), 05/11 (referência vigente) e itens de 22/10 | Não dizer "validado" onde não foi. |
| Confirmação da TI sobre Deneb no tenant e licença para distribuir o App (ADR-001) | Não dizer "publicado" nem "liberado". |
| Aval da Comunicação EMPRESAX (decisões 6–8) e v0.1 → v1.0 do design system (ADR-002) | Não divulgar a marca/design system como oficial. |
| Etapa 7 — Publicação via App: sem registro | O case termina em "pronto para publicar / pendente de publicação". |
| Figma: Dashboard e Slides não iniciados; script `pendente-corrige-escuro.js` por rodar | Não apresentar como entregue. |
| Aprovação do protótipo `arvore-rotas` não localizada | Perguntar ao usuário antes de rotular como aprovado. |
| Capturas do PBIP final não existem | Depende do usuário (pergunta E3). |
| Nenhum depoimento, ganho percentual ou resultado de negócio nos arquivos | Não escrever depoimento nem "economizou X horas" (Artigo VIII). |

---

## 10. Resumo para o gate

- **Pronto para virar história:** decisões de arquitetura com ADR, regra protótipo-antes-do-visual, evolução em `_backup/`, specs Deneb, design system, QA e auditorias, metodologia do kit.
- **Bloqueado até resposta do briefing:** marca, números, TAGs, nomes de áreas/diretorias, caminhos internos, Figma, capturas.
- **Bloqueado até o usuário agir:** capturas do PBIP final, autorização por escrito, confirmação de aprovação da árvore, validações pendentes no Desktop.
