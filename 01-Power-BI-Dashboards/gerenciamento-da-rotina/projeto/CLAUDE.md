# Gerenciamento da Rotina (v2, refeito do zero) — contexto de trabalho

Projeto iniciado em 06/12/2026 a partir do kit de projeto de controle. Cliente/marca: EMPRESAX.
Framework: ler `00-constitution.md` e `01-guia-mestre.md`; método em `metodologia/playbook.md`; armadilhas em `metodologia/licoes-tecnicas.md`. **Responder sempre em português.**

> **Mantenha este arquivo enxuto** (alvo < 15 KB). Ele é lido a cada sessão. Pendências vão para `pendencias.md`; histórico de etapas concluídas para `historico/AAAA-MM-DD-assunto.md`; números de referência para `qualidade/referencia-validacao.md`; decisões para `decisoes/ADR-*.md`. Aqui ficam só o contexto, as regras e o **estado atual** de cada etapa (uma linha).

## Contexto do projeto

- **Decisão que o dashboard apoia:** no DMS/reunião semanal do PC&S, decidir quem cobrar ou apoiar para cumprir a rotina da norma PR-0028 R005 (lista nominal de pendências). Brief: `decisoes/dashboard-brief.md`
- **Público e cadência:** ~4 gerentes PC&S + coordenadores (17–20) e planejadores/analistas (~7) medidos; uso semanal, fechamento mensal, consulta diária; atualização 1×/dia útil
- **Fonte oficial:** listas e Excel nos sites SharePoint TIMEPLAN, SITEPLANEJAMENTO e SITESEGURANCA (mapa em `documentacao/02-mapa-fontes-de-dados.md`). Cópia local em `contextocorporativo/` e `qualidade/` = só análise.
- **Projeto Power BI:** novo PBIP em pasta própria (a definir na etapa 2); o antigo `ProjetoPbipGR/` é só referência — não alterar · **Pasta de trabalho:** `c:/Users/usuario/Downloads/Gerenciamentoderotina` (caminho curto: o Power BI Desktop falha com mais de 260 caracteres)
- **Pasta oficial/OneDrive de referência (se houver):** —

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
| 0 | Organização (pasta curta, backups, git) | 06/12/2026: CLAUDE.md e pendências criados; sem git por ora (dados confidenciais) |
| 1 | Arquitetura: brief aprovado + ADR de visuais (Deneb × nativo) + licença/tenant | 06/12/2026: brief aprovado pelo usuário (D-1…D-8); falta aval do dono R005, ADR de visuais e licença |
| 2 | Modelo (fontes, trava de cabeçalhos, dimensões, calendário, relacionamentos) | 06/12/2026: `decisoes/data-model.md` + `RotinaV2/` (TMDL) + `config/` semente; falta validar no Desktop e subir config (`pendencias.md`) |
| 3 | Contrato de dados: medidas e campos de cada visual | 06/12/2026: `decisoes/measures-catalog.md` (21 medidas); gate FAIL até Férias K5, dono R005 e conferência no Desktop |
| 4 | Spike do visual mais difícil (prova de que o Deneb/nativo dá conta) | pendente |
| 5 | Demais visuais (protótipo aprovado → spec → gerador) | pendente |
| 6 | Interações e QA (checklist, números contra a planilha) | pendente |
| 6b | Auditoria de design (`especialista-design`) | pendente |
| 7 | Publicação via App (`templates/plano-publicacao-tmpl.md`) | pendente |

Atualize **uma linha por etapa** (data + resultado + link para `historico/` ou ADR). Detalhes não ficam aqui.

## Pendências

Ver `pendencias.md` (cada uma com dono e data). Resumo das bloqueantes: confirmação formal do dono R005 (D-1…D-7), extratos ATP/T&M/Notificação-PARE do ano, Deneb/licença com a TI.

## Referência de validação

Ver `qualidade/referencia-validacao.md` (calculada direto na planilha, por data de referência). **A vigente é a mais recente**; as anteriores ficam como histórico. Última conferência no Desktop: pendente.

## Observações técnicas (só o que muda o jeito de trabalhar neste projeto)

- Documentação do painel antigo em `documentacao/` (00–07, HTML via `python -I documentacao/gerar_html.py`); regras e reconciliação em `qualidade/`.
- Dados confidenciais EMPRESAX: `contextocorporativo/` fora do Git; nada publicado como artefato.
- Visuais Deneb: a fonte da verdade são as specs em `deneb/*.json`; para mudar um visual, editar a spec e rodar `python -I deneb/gerar_pagina.py` com o Desktop **fechado** (regrava a página). Edição feita no editor do Deneb dentro do Desktop precisa ser copiada de volta para a spec.
- Demais armadilhas conhecidas: `metodologia/licoes-tecnicas.md`.
