# Dashboard Consumo Pintura — contexto de trabalho

Projeto iniciado em 29/10/2026 a partir do kit de projeto de controle. Cliente/marca: EMPRESAX.
Framework: ler `00-constitution.md` e `01-guia-mestre.md`; método em `metodologia/playbook.md`; armadilhas em `metodologia/licoes-tecnicas.md`. **Responder sempre em português.**

> **Mantenha este arquivo enxuto** (alvo < 15 KB). Ele é lido a cada sessão. Pendências vão para `pendencias.md`; histórico de etapas concluídas para `historico/AAAA-MM-DD-assunto.md`; números de referência para `qualidade/referencia-validacao.md`; decisões para `decisoes/ADR-*.md`. Aqui ficam só o contexto, as regras e o **estado atual** de cada etapa (uma linha).

## Contexto do projeto

- **Decisão que o dashboard apoia (confirmada 29/10/2026):** o gestor do contrato vê o consumo mensal contra a média contratual e decide onde segurar ou liberar novas OS de pintura. Média: R$ 24 mi / 60 meses, fixa no DAX por ora (dono e data de início do contrato não informados).
- **KPIs (confirmados):** Valor Executado (R$), m² executados, Custo por m², Consumo vs média do contrato. Sem metas. "Por área" = coluna ÁREA (16). Executado fora do cabeçalho não entra no consumo (só sinalizar na Conferência). Sem RLS nesta versão. Não mexer agora na página "native" nem nas medidas sem uso.
- **Público e cadência:** gestor do contrato + equipe de planejamento e controle; uso ancorado no fechamento de mês. Em aberto: quem alimenta a planilha, dia de corte, se out/2026 é parcial (Q5/Q9).
- **Brief:** `dashboard-brief.md` (Rascunho — respostas registradas em 29/10/2026; abertas em `pendencias.md`: Q5/Q9, Q7, Q8b, Q13, Q14, licença/Deneb).
- **Planilha (fatos):** 2.683 linhas; 646 cabeçalhos de OS+mês (chave `ChaveOSMes`, sem duplicidade) + 2.037 linhas de item; fechamentos mensais jan a out/2026; 16 áreas. Planilha de controle sobrescrita, sem histórico.
- **Fonte oficial:** `Consumo Pintura.xlsx` (aba `Sheet1`) no SharePoint (site `TIMEPLAN`, pasta `Pintura/`; parâmetros em `expressions.tmdl`). Cópia local em `db_local/Consumo Pintura.xlsx` = só análise.
- **Projeto Power BI:** `db_local/BI arquivos/Dashboard Consumo Pintura.pbip` (já existente; backup do `.pbix` em `_backup/2026-10-29-estado-inicial/`) · **Pasta de trabalho:** `C:\Users\usuario\Downloads\DashBoard Pintura` (atenção ao limite de 260 caracteres do Power BI Desktop; o maior caminho do PBIP hoje tem ~170)
- **Pasta oficial/OneDrive de referência (se houver):** {…}

## Regras do usuário (valem sempre)

1. **Protótipo antes de visual:** nenhum visual é criado no Power BI antes de o usuário aprovar um protótipo HTML + CSS + JS (`prototipos/<página>/`, partindo de `prototipos/_modelo/`; 1600 × 900 escalando para a janela; dados reais da cópia local; só o que dá para fazer no Deneb/nativo; rodapé dizendo o que vira Deneb e o que vira nativo). Modelo (consultas, tabelas, medidas, relacionamentos) pode ser feito antes. Depois da aprovação: specs em `deneb/` e gerador.
2. **Sempre delegar a agentes**, escolhendo o especialista pelo tipo de tarefa (`.claude/agents/`): modelo/M/DAX/TMDL → `especialista-dados`; páginas/visuais/protótipos/Deneb/gerador → `especialista-relatorio`; crítica de design → `especialista-design`; validação → `especialista-qa` e squad `qualidade-*`; publicação → `especialista-governanca`; escopo incerto → `especialista-discovery`; versionamento → `especialista-github`; portfólio → squad `portfolio-*`. Tarefa que mistura modelo e visual: dados primeiro, relatório depois.
3. **Otimizar a carga de dados** por padrão (Power Query/modelo), sem esperar pedido: navegar direto à pasta, selecionar colunas e filtrar cedo, tipar logo, ler cada arquivo uma vez, `List.Buffer`, nada de join por linha.
4. **Design system sempre** (`templates/design-system.md` e skills `design-*`): intuitivo e limpo, **sem informação redundante**; contraste medido com `.claude/skills/design-auditoria/scripts/paleta.py`.
5. **Nunca inventar** KPI, meta, número ou regra (Artigo VIII): o que falta vira pergunta ao usuário, com recomendação.
6. **Backup antes de mexer** em `_backup/AAAA-MM-DD-assunto/`; Desktop **fechado** para gravar no PBIP ou rodar o gerador.
7. **Dados internos não saem da máquina**: repositório sempre privado; `*.xlsx` e `_backup/` fora do Git; peças públicas (portfólio) só anonimizadas e revisadas.

## Etapas (com gate) — estado atual

| # | Etapa | Estado |
|---|---|---|
| 0 | Organização (pasta curta, backups, git) | {pendente} |
| 1 | Arquitetura: brief aprovado + ADR de visuais (Deneb × nativo) + licença/tenant | {pendente} |
| 2 | Modelo (fontes, trava de cabeçalhos, dimensões, calendário, relacionamentos) | 30/10/2026 — stg_pintura com SharePoint.Contents + trava ColunasObrigatorias, chave N° OS completo+FECHAMENTO, separador " vs " e descrição corrigidos (`historico/2026-10-30-correcoes-modelo.md`); usuário informou "tudo ok" na conferência no Desktop em 30/10/2026 (cartões esperados: 646 / R$ 3.358.918,81) |
| 3 | Contrato de dados: medidas e campos de cada visual | 03/11/2026 — ajustes no SemanticModel: `WOExibicao`, `d_area`/`p_area[AreaRotulo]` (D-4 resolvida), 4 medidas sem uso removidas (48 na pasta `03 Visao Geral`; backup `_backup/2026-11-03-ajustes-modelo/`); contrato `deneb/contrato-dados-visao-geral.md` (seção 4); **falta validar no Desktop** e o gerador trocar os campos (`pendencias.md` #15) |
| 4 | Spike do visual mais difícil (prova de que o Deneb/nativo dá conta) | {pendente} |
| 5 | Demais visuais (protótipo aprovado → spec → gerador) | 03/11/2026 — página `overview` com segmentadores Período/Área/Tag nativos, tabela NATIVA com todos os fechamentos, barras Deneb sem clique; **rótulos do modelo aplicados** (#15: Área → `d_area[AreaRotulo]`, WO → `WOExibicao`, barras → `p_area[AreaRotulo]`, specs sem conversão de caixa; 14 visuais, 45 campos no TMDL, schemas OK, caminho 168, 8 cenários renderizados; backup `_backup/2026-11-03-gerador-rotulos/`) (`historico/2026-10-30-visuais-segmentadores.md`, adendo 03/11); **falta conferir no Desktop**; pintor com logo EMPRESAX só no protótipo, **aguardando aprovação** |
| 5b | Páginas | 30/10/2026 — Visão geral aprovada; relatório de página única (removidas detail, audit, native; `historico/2026-10-30-remocao-paginas.md`) |
| 6 | Interações e QA (checklist, números contra a planilha) | {pendente} |
| 6b | Auditoria de design (`especialista-design`) | {pendente} |
| 7 | Publicação via App (`templates/plano-publicacao-tmpl.md`) | {pendente} |

Atualize **uma linha por etapa** (data + resultado + link para `historico/` ou ADR). Detalhes não ficam aqui.

## Pendências

Ver `pendencias.md` (cada uma com dono e data). Resumo das bloqueantes: {…}

## Referência de validação

Ver `qualidade/referencia-validacao.md` (calculada direto na planilha, por data de referência). **A vigente é a mais recente**; as anteriores ficam como histórico. Última conferência no Desktop: 30/10/2026 (usuário: "tudo ok").

## Observações técnicas (só o que muda o jeito de trabalhar neste projeto)

- {ex.: fonte e navegação; qual aba é obrigatória; regra de chave}
- Visuais Deneb: a fonte da verdade são as specs em `deneb/*.json`; para mudar um visual, editar a spec e rodar `python -I deneb/gerar_pagina.py` com o Desktop **fechado** (regrava a página). Edição feita no editor do Deneb dentro do Desktop precisa ser copiada de volta para a spec.
- Demais armadilhas conhecidas: `metodologia/licoes-tecnicas.md`.
