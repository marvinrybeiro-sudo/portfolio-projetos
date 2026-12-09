# Verificação do que foi gerado em 23/11/2026 — `pbip-dual`

Auditoria **somente leitura** (nada do PBIP, modelo, specs, gerador ou protótipos foi alterado; este é o único arquivo gravado no projeto). Scripts e saídas em `scratchpad\qa\` (`a1`–`a6.py`, `n0`–`n3.py`). Python `-I` (stdlib + `openpyxl`/`jsonschema`); render com `vl-convert` do venv do scratchpad. Desktop **não** foi aberto: nada de M, DAX ou Deneb foi executado dentro do Power BI.

## 1. Resumo executivo

| Área | Semáforo | Em uma frase |
|---|---|---|
| Integridade dos arquivos | VERDE (1 ressalva) | Desktop fechado; 130 arquivos, 0 JSON inválido, `.tmdl` todos CRLF sem BOM como o original, caminho máx. 161 chars. **`testepbip` NÃO está idêntico ao backup** (ver A1). |
| PBIR (páginas/visuais) | VERDE | 5 páginas, 79 visuais, 0 erros de schema 2.13.0, ids únicos, tudo dentro de 1600 × 900, menu de 5 botões em todas as páginas com a atual destacada, filtros salvos corretos. |
| Referências relatório → modelo | VERDE | 140 referências distintas (colunas/medidas) em 79 visuais: 0 ausentes, 0 nomes antigos (`Fato_Atividade`, `Natureza`, `ProximoServicoPlanilha`). |
| Modelo TMDL/M/DAX (estático) | AMARELO | Sintaxe e referências íntegras; riscos de abrir/atualizar no Desktop (Formula.Firewall entre sites, `Web.Contents` dinâmico, M não testado). |
| Números | VERDE | Recalculados direto de `basesorbit\`: **todos os valores de referência batem, diferença 0**. |
| Specs Deneb | VERDE | 14 specs válidas, 13 idênticas às embutidas (a 14ª, `home.json`, difere só pelo que o gerador injeta). Renders sem corte, texto ≥ 14 px, contraste OK. |
| Consistência entre artefatos | AMARELO | Páginas/rótulos coerentes; documentação com pequenas defasagens e 1 texto visível com "simulação". |
| Carga/desempenho | AMARELO | Arquivo de 22 MB e a Quasar reavaliados várias vezes por refresh; `eam-lista` recebe produto cartesiano (13.205 linhas). |

**Veredito: sem achado Crítico estático.** 2 achados Importantes de risco de abertura/atualização e 4 de comportamento/desempenho que só o Desktop confirma. A sessão interrompida do agente da página Atividades eAM **está completa e consistente** (ver item 2).

## 2. A página "Atividades eAM" (sessão interrompida) está completa?

Sim. Conferido: 17 visuais (logo, descritor, traço, 5 botões do menu, cartão `[Texto da Extração eAM]`, busca `Busca_Atividade[Termo]`, 7 Deneb), 7 specs `eam-*.json` iguais ao que está embutido nos visuais, `vega.version 6.4.0`, só propriedades `vega` válidas, `visualInteractions` com `NoFilter` isolando `eam-config` (5024) e `eam-conferir` (5025) e todos os ids existentes, 79 visuais no relatório, 0 erros de schema (`deneb\validar_pbir.py`). Os 7 renders (`png\eam-*qa.png`) mostram: KPIs 95 / 139 / 95 de 95 / 500,5 / 40 / 326; configuração 134 de 139 REPAIR e 136 de 139 T801-CIVIL; lista com 95 atividades. Sem cortes.

## 3. Números (recalculados de forma independente)

Fonte: `basesorbit\*.xlsx` (extração 23/11/2026), referência 23/11/2026, 1 técnico, 35 HH/semana. Scripts `scratchpad\qa\n1.py`, `n2.py`, `n3.py`.

| Item | CLAUDE.md | Recalculado | Diferença |
|---|---|---|---:|
| Atividades CS-CALIB (balança / rota / semanal) | 95 (59/35/1) | 95 (59/35/1) | 0 |
| WOs não canceladas | 139 | 139 (todas Released) | 0 |
| Atividades com WO | 95/95 | 95/95 | 0 |
| HH por ciclo (soma da Quasar) | 500,5 | 500,5 | 0 |
| Ciclos extras (Cycle Id ≥ 2, fora o semanal) | 40 | 40 | 0 |
| Pesos nas rotas | 326 | 326 | 0 |
| WOs no padrão (REPAIR e T801-CIVIL) | 131 | 131 | 0 |
| Intervalos 336 / 168 / 84 / 7 | 40/32/22/1 | 40/32/22/1 | 0 |
| Diretorias (pelo código) RED/REF/POR/PAE | 48/30/13/4 | 48/30/13/4 | 0 |
| Duplicatas Z26 | 9 + 1 | 10 abertas: 9 no escopo + 1 fora (WO 98854675, Z26-BL-031); 2 canceladas ficam de fora | 0 |
| 12 sem. (até 14/02/2027) | 52 ocorr., 271,5 HH, cap. 420, folga +148,5, pico 31,5 | 52, 271,5, 420, +148,5, 31,5 | 0 |
| 52 sem. (até 21/11/2027) | 245 ocorr., 1.463 HH, cap. 1.820, folga +357, pico 35 (S09, S15) | 245, 1.463, 1.820, +357, 35 em 2027-S09 e S15; 0 semanas acima | 0 |
| Planejado 12 sem. | 48 WO (243,5) + 4 a lançar (28) | 48 (243,5) + 4 (28) | 0 |
| Planejado 52 sem. | 139 WO (780,5) + 106 a lançar (682,5) | 139 (780,5) + 106 (682,5) | 0 |
| Cobertura de WO 12 sem. (visto no render) | — | 243,5 ÷ 271,5 = 89,7 % (mostra 90 %) | — |

Ressalva: o cálculo é independente do modelo (replica as regras em Python); só o Desktop prova que o DAX/M entrega o mesmo. `Dt Ultimo Serviço` está vazio nas 95 linhas da Quasar, portanto o "último serviço estimado" vale para todas.

## 4. Achados

### Importante

| # | Onde | Evidência | Correção sugerida | Encaminhar |
|---|---|---|---|---|
| A1 | `testepbip` | Pedido: confirmar intacto contra `_backup\2026-11-23-pbip-completo\testepbip\`. `diff -rq`: `tables\Dim_Atividade_eAM.tmdl` e `tables\Fato_WO.tmdl` **diferem** (testepbip usa `Web.Contents` direto na URL, backup usa `SharePoint.Contents`, alterados em 23/11 12:06) e falta `.pbi\cache.abf` (movido para `_backup\2026-11-23-cache-abf\`). Há backup da troca em `_backup\2026-11-23-orbit-web-contents\` (`testepbip\`, `pbip-dual\`, `pos-edicao\`), mas o `CLAUDE.md` diz que o `testepbip` "não foi alterado". | Corrigir a frase no `CLAUDE.md` (6g) ou reverter; as mudanças são intencionais e documentadas só em backup. | especialista-relatorio |
| A2 | `Dim_Atividade_eAM.tmdl` (M) e `WOs_Base` (`expressions.tmdl:20+`) | Mesma consulta lê o site RelatoriosEAM (`Web.Contents`) **e** referencia outras consultas: `Dim_Atividade_eAM` → `Fato_Balanca_Calibracao`, `Fato_Peso_Calibracao`, `Dim_Area_Diretoria` (site CentralBalancasEmpX); `WOs_Base` → `Dim_Atividade_eAM[Atividade]`. Risco de `Formula.Firewall` (níveis de privacidade) ao Atualizar. O padrão antigo (`Fato_Peso_Calibracao`) é do mesmo site e já foi validado; este cruza dois sites e usa `Web.Contents`. M **não testado** (CLAUDE.md 6g). | Se o Desktop acusar firewall: marcar as duas fontes como "Organizacional" (Editar permissões) ou isolar em consultas de preparo sem referência cruzada. Testar já no 1º Atualizar. | especialista-dados |
| A3 | Seis `Web.Contents` com URL montada (`Text.TrimEnd(Pasta,"/") & "/" & NomeArquivo`) | URL dinâmica funciona no Desktop; no Serviço (etapa 7) o refresh agendado costuma recusar fonte dinâmica sem `RelativePath`. | Antes de publicar: base literal + `RelativePath`, ou confirmar o refresh no Serviço. | especialista-dados |
| A4 | Carga (`WOs_Base`, `Dim_Atividade_eAM`, `Atividade_Ocorrencia`) | `Dim_Atividade_eAM` (Quasar 38 mil linhas + Routing) é lida por `WOs_Base`, `Fato_WO`, `Fato_WO_Duplicata` e `Atividade_Ocorrencia`; `WOs_Base` (WOs de 22 MB, ~80 mil linhas) por `Fato_WO` e `Fato_WO_Duplicata` (e indiretamente por `Atividade_Ocorrencia`). `Table.Buffer` só vale dentro de cada avaliação. Pode virar 2–3 leituras do xlsx de 22 MB e várias da Quasar por Atualizar. | Medir o tempo do 1º refresh; se lento, agregar em uma consulta de preparo carregada (ou `Fato_WO` carregada e `Fato_WO_Duplicata` derivada dela). | especialista-dados |
| A5 | `eam-lista` (`a1c0b2a1ad0e5e1a5026`) | `Fato_WO` está isolada: a consulta cruza Atividade × WO (**13.205 linhas = 95 × 139**) × 25 campos; `[WOs eAM]` tem `+ 0` e `[Tipo de WO Padrão]` é constante, então nenhuma linha é descartada (o próprio `templates\data-model-tmpl.md` descreve como "produto cartesiano"). Abaixo do limite de 30 mil do Deneb, mas cresce com atividades × WOs. | Relação N:1 `Fato_WO[Atividade]` → `Dim_Atividade_eAM[Atividade]` (ou medidas sem `+ 0`) para o modelo devolver só os pares reais; conferir no Performance Analyzer. | especialista-dados |
| A6 | Bookmark `Estado Inicial` (`bookmarks\6f75e45197e60d500e25`), botão "Limpar filtros" `0108` | O bookmark guarda só os filtros de campo dos segmentadores (`Dim_Area_Diretoria[Diretoria]`/`[Area]`), **sem** o filtro de visual `AreaVirtual = 'Não'` dos segmentadores `0103`/`0104`. Ao aplicar, pode remover esse filtro e a área virtual REFINARIA aparecer na Visão Operacional. | Validar no Desktop depois de clicar em "Limpar filtros"; se aparecer, regravar o indicador com o filtro ou mover o filtro `AreaVirtual` para o filtro da página. | especialista-relatorio |

### Menor

| # | Onde | Evidência | Correção sugerida |
|---|---|---|---|
| M1 | Bookmark `Estado Inicial` | Referencia 2 visuais que não existem mais na página (`…0101`, `…0102`, antigos logo/título). Inofensivo. | Regravar o indicador. |
| M2 | `deneb\home.json` × visual `…1020` | O arquivo tem 3 cartões e `cartoesAltura` 204; o embutido tem 4 cartões (Atividades eAM) e 184: o gerador injeta `menu` e a geometria. O `CLAUDE.md` 6h diz "`deneb/home.json` atualizado". Render standalone do arquivo não mostra o estado final. | Ajustar a frase do `CLAUDE.md` (ou gravar o menu atual no JSON). |
| M3 | `_Medidas` `[Aviso da Simulação]` (linha 1024) | Texto visível "...fora da **simulação**" no selo âmbar do Horizonte; a regra é não ter "simul" visível. Demais ocorrências são nomes internos (`Origem = "Simulada"`, ícone `simulacao`, `description` das specs). | Trocar por "fora do horizonte". |
| M4 | Alt text e tabulação | Sem `altText`: segmentadores `0103`, `0104`, `0107`, `0109`, `4022`, `4023` e botão `0108` (herdado de B4 do checklist de 17/11). `tabOrder` repetido em todas as páginas (1 em 2–3 visuais; Visão Operacional também 2, 3 e 4). | `alt=` no gerador; tirar traço/descritor da tabulação. |
| M5 | `templates\measures-catalog-tmpl.md` | 6 medidas fora do catálogo: `Cobertura de Atividades com WO (Texto)`, `Fim da Análise (Linha)`, `Horas Seg-Sex (Linha)`, `Horas Sábado (Linha)`, `Início da Análise (Linha)`, `Técnicos (Linha)`. | Acrescentar. |
| M6 | `templates\data-model-tmpl.md` | Trechos antigos sobre `Fato_Atividade`, `ProximoServicoPlanilha`, `Natureza`, `APOIO`, aba `ATIVIDADES` (linhas 56 e 106–110 marcadas como histórico, mas o texto do item 108 ainda diz "cada rota é uma linha de ATIVIDADES"); sem as tabelas `Param_*`, `Opcao_Pesos`, `Situacao_Prazo`. | Marcar claramente como histórico ou remover. |
| M7 | `_Medidas` | 41 medidas sem uso em visual nem em outra medida (maioria de conferência/aviso; ex.: `Pico de HH Semanal`, `HH Médio por Semana`, `Folga até a Capacidade (HH)`, `WOs no Padrão`). | Conferir se são intencionais (conferência) ou aposentar. |
| M8 | `pbip-dual\` | Não versionado no git (`?? pbip-dual/`). | Decidir se entra no controle de versão. |
| M9 | Texto do botão atual do menu | Página atual usa `#003F7A` no estado `selected`, as demais `#DCEAF6`; confirmar visualmente (aqui só se confirma a configuração). | Validar no Desktop. |

## 5. Verificações sem achado (evidência)

- **Estado do Desktop:** `tasklist` sem `PBIDesktop`/`msmdsrv`.
- **Árvore:** 130 arquivos (testepbip 101; 29 a mais = visuais novos + `Busca_Atividade.tmdl` + `Fato_WO_Duplicata.tmdl` + `page.json` da 0005); JSONs todos válidos; `.tmdl` 28 de 28 em CRLF, sem BOM (igual ao `testepbip`); caminho mais longo 161 chars.
- **PBIR:** `pages.json`: ordem Início › Visão Operacional › Horizonte › Atividades eAM › Como usar; `activePageName` = `…0002` (Início). Filtros salvos: Visão = Planejado, Horizonte = 12, Técnicos = 1, Horas seg–sex = 7, sábado = 0 (`GENERATESERIES(0,12,0.5)` inclui 0), Período e Busca vazios; `Dim_Area_Diretoria[AreaVirtual] = 'Não'` em `0103`/`0104`. Menu: 5 botões × 5 páginas com navegação correta; Início com 4 botões transparentes (y 692, 184 px) mais o do herói. Posições: nenhum visual fora da página; as únicas sobreposições são as intencionais (blocos de fundo atrás de segmentadores/Deneb, botões transparentes sobre a Início, segmentador de busca sobre o cabeçalho da lista). Fontes nativas ≥ 10,5 pt (14 px); specs sem `fontSize` literal < 14. Page 1 interactions: período (`0109`) com `NoFilter` para cartões e árvore.
- **Modelo:** parênteses/colchetes/chaves/aspas balanceados em todos os `.tmdl`; 0 `lineageTag` duplicado; 127 medidas únicas; 0 referência `Tabela[Coluna]` ou `[Medida]` inexistente; `///` só antes de table/column/measure/expression; `model.tmdl` com `ref table` para as 21 tabelas e `ref expression` para os 4; parâmetros `Orbit_Site`, `Orbit_Pasta`, `Orbit_Atividade_Antiga` presentes; `WOs_Base` sem parâmetro e sem `ref table` (não carregada); `sortByColumn` válidos (`MesProximo` → `MesProximoOrdem`, `Visao` → `VisaoOrdem`, `SemanaISO` → `SemanaISOOrdem`); todas as `sourceColumn` aparecem no M; relacionamentos: 11, sem ciclo, colunas existem, `Dim_Atividade_eAM[Area]` → `Dim_Area_Diretoria[Area]` (N:1), `Atividade_Ocorrencia[Atividade]` → `Dim_Atividade_eAM[Atividade]`, `Busca_Atividade[Atividade]` → `Dim_Atividade_eAM[Atividade]` (dupla), nenhum `description` em relacionamento. Área virtual REFINARIA em `Dim_Area_Diretoria` com `AreaVirtual = "Sim"`; `[Cobertura de WO]` com `MIN(1, …)` (trava em 100 %).
- **Specs:** 14 JSONs válidos; `$schema` Vega v5; `autosize none`; `enableSelection true`, `selectionMode advanced`, `version 6.4.0`; filtro cruzado `datum.X == _{X}_` + `{limit: 2500}` (ou `datum.filtro`); todas com `description`. Contraste dos textos `eam-*`: 0 abaixo de 4,5:1 sobre branco (branco sobre fundo escuro e `#CFE0F1` sobre `#0057A5` = 5,36 são intencionais). Render do gráfico Planejado/12 sem corte (Cabe na capacidade, pico 31,5 na S51, cobertura 90 %).

## 6. O que NÃO foi possível verificar sem o Desktop

1. Que o modelo abre (TMDL) e atualiza: M de `Dim_Atividade_eAM`, `WOs_Base`, `Fato_WO`, `Fato_WO_Duplicata`, `Atividade_Ocorrencia`; firewall; credenciais do site RelatoriosEAM; tabelas DAX (`Busca_Atividade`).
2. Que as medidas DAX devolvem os números da seção 3 (só se provou a regra por réplica).
3. Tipos/ordenações no modelo carregado, formatos pt-BR, `[Visão Selecionada]` sem seleção.
4. Deneb dentro do Power BI: nomes dos campos (colunas sem alias aparecem como `Atividade`/`HH`/`Pessoas`, como nas specs já validadas), `__selected__`, 2º clique, filtro `datum.HHAtraso > 0` (suposição), temporizador da Início, desempenho a 25 q/s.
5. Cantos arredondados, traço de 1 px, alinhamento do cabeçalho, ordem de tabulação real, leitor de tela.
6. Comportamento do bookmark (A6), segmentadores de valor único com 76 px, desempenho da consulta do gráfico (19 medidas por linha) e da lista.
7. Comparação pixel a pixel com os protótipos (só conferi o render do gráfico Planejado e dos 7 `eam-*`).

## 7. Preenchimento do `checklists\qa-checklist.md` (não editado; resultado desta rodada para o `pbip-dual`)

| Item | Status | Justificativa |
|---|---|---|
| Números contra fonte independente | **PASS (estático)** / CONCERNS (Desktop) | Seção 3, diferença 0; falta confirmar que o DAX bate. |
| Performance | **CONCERNS** | A4, A5. |
| RLS | N/A | Sem papéis; depende de confirmação do público único. |
| Consistência entre páginas | **PASS com ressalvas** | `activePageName` Início e 12/1/7/0 salvos (B1 e B2 de 17/11 resolvidos), Como usar sem "Vínculo dos pesos" (B3 resolvido); falta M2, M3, A6. |
| Refresh sem erro | **CONCERNS** | A2, A3; M não testado. |
| Acessibilidade | **CONCERNS** | Contraste PASS; alt text parcial (M4). |
| Usuário real | pendente | — |

**Verdict: CONCERNS (gate aberto).** Nenhum FAIL; não há dado incorreto nem relatório quebrado detectável sem o Desktop.

## 8. Roteiro para o usuário no Desktop (nesta ordem)

1. Fechar o Desktop se estiver aberto; abrir `pbip-dual\Central de Balanças.pbip` (sem aviso de TMDL/relatório).
2. **Atualizar** (Página Inicial › Atualizar): informar login do site RelatoriosEAM; se aparecer `Formula.Firewall` ou "fonte dinâmica", tratar A2/A3. Anotar o tempo (A4).
3. Modelo: tabelas `Dim_Atividade_eAM` (95), `Fato_WO` (139), `Fato_WO_Duplicata` (10), `Atividade_Ocorrencia`, `Busca_Atividade` populadas, sem dependência circular; `[Aviso da Simulação]` vazio (ou só alertas esperados).
4. Início: abre na Início; herói e ilustração animam; 4 cartões e botões do menu navegam.
5. Visão Operacional: filtros em y 120, cartões e árvore intactos; Diretoria/Área **sem** REFINARIA virtual; clicar em "Limpar filtros" e confirmar que REFINARIA continua ausente (A6).
6. Horizonte de Atividades: 12 / 1 / 7 / 0, Visão Planejado; esperado 12 sem.: 271,5 HH, capacidade 420, folga +148,5, pico 31,5; trocar para Ideal e 52 semanas (1.463 / 1.820 / +357 / 35); clicar numa semana e na coluna Atrasadas; texto sem "simulação" (M3).
7. Atividades eAM: KPIs 95 / 139 / 95 de 95 / 500,5 / 40 / 326; filtros por periodicidade, diretoria, mês e busca; `eam-config` e `eam-conferir` não mudam com os filtros; abrir o Performance Analyzer na lista (A5).
8. Conferir alt text (M4) e a aparência do botão da página atual.
9. Salvar só depois de conferir; se o Desktop reescrever os JSON, copiar as mudanças para as specs/gerador.
