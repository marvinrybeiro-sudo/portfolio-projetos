# Squad de Performance e Tempo de Carregamento

Criado em 23/11/2026, a pedido do usuário ("achei o Deneb meio travando os visuais"). Prefixo `performance-`; agentes em `.claude/agents/`. **Os agentes novos só são reconhecidos como `subagent_type` depois de reiniciar a sessão do Claude Code**; até lá, execute o papel seguindo o corpo do arquivo de cada um.

## Agentes

| Agente | Entrega |
|---|---|
| `performance-lider` | Define o problema, exige linha de base, prioriza (impacto × esforço × risco), protege as regras do projeto e entrega plano + relatório antes/depois |
| `performance-medicao` | Roteiro e análise do Performance Analyzer, DAX Studio, VertiPaq Analyzer, tempo de atualização por consulta, linhas por visual Deneb; `linha-de-base-*.md` e `resultados.md` |
| `performance-deneb` | Diagnóstico das specs Vega/Deneb (timers, re-render, marcas, transforms, filtro cruzado) e propostas de diff |
| `performance-modelo` | DAX, relacionamentos, tabelas calculadas, tamanho do modelo, com equivalência de resultado |
| `performance-carga` | Power Query e atualização: leituras repetidas, ordem de passos, Serviço (`RelativePath`, firewall) |
| `performance-relatorio` | Página e relatório: nº de visuais/consultas, interações, segmentadores, abertura da Início |

Quem grava no PBIP continua sendo `especialista-relatorio` (specs, gerador) e `especialista-dados` (modelo/M). Regressão dos números: `especialista-qa` / `qualidade-reconciliador`. Trade-off com a experiência: `especialista-design`. Serviço: `especialista-governanca`.

## Fluxo

1. **Linha de base** medida (`performance/linha-de-base-AAAA-MM-DD.md`). Sem ela não há otimização.
2. **Diagnóstico** (`diagnostico.md`): causa, evidência, confiança (medido × "a testar").
3. **Priorização** (`plano.md`), com aprovação do usuário.
4. **Mudança**, uma por vez, com backup em `_backup/<data>-perf-<assunto>/`, Desktop fechado e o fluxo spec → construtor → gerador (ou TMDL por `especialista-dados`).
5. **Medição depois**, mesmo roteiro; registro em `resultados.md`.
6. **Regressão** contra os números de referência do `CLAUDE.md`; se algum mudou, reverte.

Pastas: `performance/scripts/` (scripts `python -I`, só biblioteca padrão), `performance/dados/` (JSONs exportados), `performance/propostas/<id>.md`.

## Roteiro de medição para o usuário (Performance Analyzer)

1. Abra o `pbip-dual` no Power BI Desktop e deixe a página a testar aberta (uma por vez: Início, Horizonte de Atividades, Atividades eAM, depois Visão Operacional).
2. **Exibir › Analisador de Desempenho** (Performance Analyzer).
3. **Iniciar gravação**.
4. **Atualizar visuais** (no painel do analisador) para medir a abertura da página; depois faça a ação a medir (ex.: clicar numa semana do Horizonte, escolher uma diretoria, digitar na busca, Limpar filtros). Cada ação gera um bloco de eventos.
5. **Parar** e **Exportar** (gera um `.json`). Salve em `performance/dados/` com nome `AAAA-MM-DD-<página>-<ação>-<n>.json`.
6. **Como ler cada visual:**
   - **Consulta DAX**: tempo do modelo calculando os dados do visual (medidas, filtros, relacionamentos). Alto = problema de DAX/modelo (`performance-modelo`).
   - **Exibição visual**: tempo do visual desenhando. Para Deneb, inclui o Vega (spec, transforms, marcas, animação). Alto = `performance-deneb`.
   - **Outros**: tempo de espera/preparação (fila, outros visuais consultando ao mesmo tempo). Alto com muitos visuais = `performance-relatorio`.
7. **Repetições:** 3 por página e ação.
   - **Cache frio:** feche e reabra o arquivo (ou limpe o cache no Analisador) antes da 1ª.
   - **Cache quente:** repita sem fechar; anote as duas séries.
8. **Casos a medir:** Início (abrir); Horizonte de Atividades (abrir; trocar Visão Ideal × Planejado; clicar numa semana; clicar em Atrasadas); Atividades eAM (abrir; filtrar por periodicidade; buscar uma atividade; abrir a lista com a página limpa); Visão Operacional (abrir; clicar em cartão; clicar em balança na árvore).
9. **Com a Início aberta e parada por 1 minuto,** observe a CPU do Power BI Desktop no Gerenciador de Tarefas (teste da hipótese do timer/animação em loop).
10. **Tempo de atualização do modelo:** Página Inicial › Atualizar; cronometre do clique até o fim e anote o tempo por consulta no painel de atualização (que mostra as consultas carregando e as linhas lidas). Para detalhar por consulta, use as ferramentas de diagnóstico do Power Query (Ferramentas › Iniciar diagnóstico) a pedido do `performance-medicao`. Anote se a fonte é SharePoint/Orbit ou cópia local, e a hora.
11. Anote: versão do Desktop, versão do Deneb, máquina, data de referência.

Entregue ao `performance-medicao` os JSONs e os tempos de atualização.

## Orçamentos de desempenho (PROPOSTAS; o usuário ajusta)

| Item | Orçamento proposto |
|---|---|
| Resposta a uma interação (clique, filtro) até todos os visuais atualizados | < 1 s |
| Abertura de página (cache quente) | < 3 s |
| Maior consulta DAX individual | < 500 ms |
| Exibição de um visual Deneb | < 300 ms |
| CPU da Início parada | perto de ociosa (sem re-render contínuo) |
| Atualização completa do modelo | a definir após a primeira medição |
| Linhas enviadas a um visual Deneb | bem abaixo do limite de 11 mil (confirmar o limite na documentação do Deneb) |

## Hipóteses iniciais do Deneb (todas "a testar")

(a) timer de 40 ms re-renderizando a Início e as páginas animadas (`DURACAO_ENTRADA` 600, `DURACAO_HOME` 1200, `ANIMAR_ILUSTRACAO`); (b) 7 visuais Deneb por página recarregando a cada clique; (c) consulta do gráfico do Horizonte com 22 medidas por linha (incl. `[Aviso da Simulação]`, `[TAGs com WO Reagendada]`); (d) `eam-lista` com 95 × 139 = 4.886 linhas e filtro no cliente (A5); (e) filtro cruzado `{limit: 2500}`; (f) animação de entrada repetida a cada seleção (issue deneb-viz/deneb #504). Outros riscos já registrados: A3 (`Web.Contents` sem `RelativePath` no Serviço) e A4 (leituras repetidas do xlsx de 22 MB) em `qualidade/verificacao-2026-11-23.md`.

## Base de referência

- Documentação da Microsoft sobre o Analisador de Desempenho (Performance Analyzer) e sobre otimização de modelos e DAX do Power BI.
- Documentação do Deneb (deneb-viz.github.io) e do Vega (vega.github.io), incluindo sinais, transforms e renderers.
- Ferramentas: DAX Studio (Server Timings), VertiPaq Analyzer, Tabular Editor, diagnósticos de consulta do Power Query.
- Registros do projeto: `CLAUDE.md`, `qualidade/verificacao-2026-11-23.md`, `deneb/gerar_pagina.py`.
Os agentes só afirmam o que confirmarem nessas fontes ou medirem; o resto é "a testar".

## Como invocar

- "Peça ao `performance-lider` para diagnosticar o travamento do Deneb na página Atividades eAM."
- "Use o `performance-medicao` para montar a linha de base da Início e do Horizonte de Atividades com o JSON que exportei."
- "Peça ao `performance-deneb` para avaliar o custo do timer de 40 ms na Início."
- "Peça ao `performance-carga` para medir quantas vezes o arquivo de WOs é lido na atualização."

## Regras que valem para todo o squad

Protótipo antes de visual; só um escritor no PBIP por vez; Desktop fechado ao regerar; backup antes de gravar; números de referência não mudam; um achado por vez; reversível; não publica.
