# QA — modelo e página Certificados (auditoria somente leitura, 05/12/2026)

Escopo: `pbip-dual` (SemanticModel + página `…0007`), `handoff/certificados.md`, referências do `CLAUDE.md` (6m). Nada foi alterado. Réplicas rodadas: `_backup/2026-12-04-certificados-pagina-modelo/preparado/replica_pagina.py` e `replica_period.py` (ref. 05/12) e `_backup/2026-12-05-prox-wo/preparado/replica_wo.py`.

**Verdict: PASS com CONCERNS.** Os números batem com as referências; não há erro de modelo que bloqueie. Há 1 decisão de negócio aberta que muda os cartões (365 × 730 dias) e 3 correções recomendadas antes de publicar.

## 1. Números (réplica x referência)

| Item | Referência | Réplica 05/12 | Resultado |
|---|---|---|---|
| Linhas da lista | 92 = 57 balanças + 35 rotas | 57 + 35 = 92 | OK |
| Arquivos na pasta | 106 (0 para completar) | 106, 0 pendência | OK |
| Ponte `Certificado_Ativo` | 667 (57 + 602 via rota + 8 fora) | 667 (57 / 602 / 8) | OK |
| Cartões (Vencido · Vence em breve · Em dia) | 1 · 25 · 357 | balanças 1·1·55, rotas 0·1·34, pesos 0·24·302. Vencido 1; vence em breve 1+24 = 25 (+1 rota = 26 linhas); em dia 55+302 = 357 | OK (25 e 357 = balanças + pesos, sem rotas) |
| Pendentes de arquivar (tol. 0) | 29 linhas / 212 ativos | 29 (17 bal. + 12 rotas) / 212 (17 + 195) | OK |
| Próx. WO Released | 86 com / 6 sem | 86 / 6 (52+34 com; 5 bal. + a rota Z10-001 sem, todas só com WO Cancelled) | OK |
| TAGs fora do cadastro | 8 | 8 (Manutenível 0 ou desativados) | OK |

A diferença é 0 em todos os itens (a data 05/12 não muda nenhuma faixa em relação a 04/12). Conta: vencido = PRÓX. CALIBRAÇÃO (balança) ou ÚLT. CALIBRAÇÃO + 730 (peso) < referência; vence em breve = de 0 a 30 dias.

## 2. Achados priorizados

### Bloqueia (decisão, não defeito de código)

**B1. Validade dos pesos: 365 (decisão de 04/12) x 730 (modelo).** `handoff/certificados.md:72` diz que todo certificado vale 365 dias; o modelo ainda usa 730 (`tables/Fato_Peso_Calibracao.tmdl:75` e `:220`, `DiasValidadeCertificado = 730`) e a página herda isso. Com 365, o resultado muda (cartões dos pesos e Visão Operacional passam a divergir da referência 1·25·357). Antes de publicar, o usuário precisa confirmar qual vale (o handoff cita "modelo ainda não ajustado"). Encaminhar: `especialista-dados` (valor da constante) depois da decisão.

### Corrigir

**C1. A lista Deneb gravada não traz a coluna "Tipo".** `deneb/gerar_pagina.py:1349` projeta `[Tipo do Último Certificado]` (alias `Tipo`), mas `pages/a1c0b2a1ad0e5e1a0007/visuals/a1c0b2a1ad0e5e1a7031/visual.json` (salvo em 05/12 10:06) tem 14 campos sem `Tipo` (aliases: Ativo … Numero, Calibrado, Arquivamento, PDF). A coluna aparece vazia, e a medida fica sem uso. Verificar se foi remoção intencional; se não, regerar só a página 0007 (`grava_pagina(CERT, visuais_certificados())`). Encaminhar: `especialista-relatorio`.

**C2. `[TAGs Fora do Cadastro]` e `[TAGs Fora do Cadastro (Texto)]` não removem `Busca_Certificado`.** `tables/_Medidas.tmdl:2364-2389` usam `REMOVEFILTERS(Busca_Tag)` (a busca antiga), mas a página filtra por `Busca_Certificado`, que é bidirecional para `Hierarquia_Ativos` (`relationships.tmdl:57-60`). Com uma TAG digitada, o filtro chega em `Certificado_Ativo` pela hierarquia e a faixa mostra "0 TAGs fora do cadastro" (nenhuma fora tem `ChaveAtivo`), contrariando o comentário "ignora filtros de ativo, área e busca". Correção: acrescentar `REMOVEFILTERS(Busca_Certificado)` nas duas medidas (`[Aviso dos Certificados]`, `[Texto TAGs Fora do Cadastro]` e `[Dica TAGs Fora do Cadastro]` herdam). Confirmar no Desktop digitando uma TAG. Encaminhar: `especialista-dados`.

**C3. Tolerância do "pendente de arquivar" = 0.** 212 ativos (29 linhas) pendentes, dos quais 210 têm defasagem > 90 dias (planilha com calibração nova sem PDF na pasta). Não é erro, mas o indicador mostra a defasagem de arquivo, não risco. Tolerâncias 3 a 21 dias mudam só 1 linha (`replica_pagina`, seção 4). Decisão do usuário pendente (CLAUDE.md 6m).

### Opcional

**O1. `[Conferência no Filtro]` (`_Medidas.tmdl:2506-2517`) avalia `[Certificado Pendente de Arquivar]` mesmo sem seleção no segmentador.** A `VAR Pendente` só é usada nos ramos seguintes do `||`, mas o DAX não garante curto-circuito. Cada chamada gera `[Ativos Pendentes de Arquivar]` (iterador de `ChaveAtivo` com 2 medidas por ativo). Reescrever como `IF(NOT ISFILTERED(...), 1, <ramo com a VAR>)` corta o custo dos 4 cartões e da lista (cada linha chama a medida via `[Unidade no Filtro]`).

**O2. Medidas sem uso na página (candidatas a arquivar ou a documentar como reserva).** `Origem da Data-Base`, `Situação do Certificado`, `Ativos sem Certificado`, `Ativos com Certificado Vencido / Vencendo em Até 3 Semanas / em Dia`, `Aviso de Divergência dos Certificados`, `Aviso dos Certificados`, `Pesos na Unidade`, `Defasagem do Certificado (Dias)`, `Cor da Conferência`, `Aviso de Certificados Pendentes`, `Resumo da Lista de Certificados`, `Fundo da Situação da Unidade`, `Cor dos Dias`, `Texto Próxima WO`, mais `Tipo do Último Certificado` (ver C1). Não há referência a objeto inexistente: as únicas "refs" não resolvidas são `Value1`, `Value2`, `Date` (colunas de tabela de DAX; já existentes, fora do escopo). O handoff já registra `Resumo da Lista` como reserva.

**O3. Nomes com `@`.** `Hierarquia_Ativos.tmdl` (colunas auxiliares `@AtividadeRota`, `@Atividade`, `@Rota`, `@ChaveBalanca`, referenciadas como `[@x]`, linhas 237-314 e `"@Atividade"` nas balanças) e `Busca_Tag.tmdl:64-67`. Funcionam no Desktop (usuário validou em 05/12), mas o `@` não é nome documentado de coluna; se o Desktop reclamar no futuro, renomear para `_AtividadeRota`. Não há `@` nas 6 tabelas de certificados (`Certificado_*`, `Fato_Certificado`, `Busca_Certificado`, `Situacao_*`).

**O4. `Certificados_Base` é referenciada por 2 consultas (`Fato_Certificado`, `Certificado_Tag`).** Cada uma pode disparar a chamada REST (`expressions.tmdl:137`); `Table.Buffer` não é compartilhado entre consultas. Custo pequeno (1 chamada por consulta). Se o refresh ficar lento, ler uma vez (`Certificados_Base` como tabela carregada oculta ou `Table.Buffer` + referência única).

**O5. `Fato_Certificado[IdCertificado]` é `Int64.Type` não nulo** (`expressions.tmdl`, tipo da tabela). Se algum arquivo vier sem `ListItemAllFields.Id`, a atualização falha. Hoje 106/106 preenchidos; usar `Int64.Type` nullable ou descartar linha sem Id é mais seguro.

## 3. Consistência do TMDL (item 1 do pedido)

| Verificação | Resultado |
|---|---|
| `lineageTag` duplicados em `definition/` | nenhum |
| Fins de linha | todos os `.tmdl` em CRLF, sem BOM, sem arquivo misto |
| Relacionamentos novos | `Certificado_Ativo.IdCertificado → Fato_Certificado`, `Certificado_Ativo.ChaveAtivo → Hierarquia_Ativos`, `Busca_Certificado.ChaveAtivo → Hierarquia_Ativos` (bidirecional), ids únicos, sem `///` indevido; sem dependência circular por leitura (ponte DAX depende de `Certificado_Tag` e fatos, não da hierarquia) |
| `model.tmdl` | as 6 tabelas estão em `ref table`; `Certificados_Base`, `Fato_Certificado`, `Certificado_Tag` estão em `PBI_QueryOrder` |
| VAR com palavras reservadas | `VAR Id`, `VAR Data`, `VAR N`, `VAR Tags` (não reservadas); `Tipo do Último Certificado` usa `Id` (`_Medidas.tmdl:2642`). Nenhum `VAR Date/Value`. `[Value]` em `Aviso dos Certificados` (`:2404`) é a coluna padrão do construtor de tabela, correto |
| Medidas com objeto inexistente | nenhuma nas pastas Certificados / Certificados - Página / Conferência |
| `Certificado_Ativo[Ultimo]` | O(n²) sobre 667 linhas (≈ 445 mil comparações), aceitável; cresce quadrático se a pasta passar de alguns milhares de linhas |

## 4. Desempenho (item 3)

- **Lista Deneb:** 4 colunas + 13 medidas por linha (92 linhas); as mais caras são `[Conferência (Texto)]` e `[Unidade no Filtro]` (ver O1) e `[Situação da Unidade]` (chama `[Situação do Prazo]` por rota com até 42 pesos). Volume pequeno; medir no Performance Analyzer.
- **Cartões:** `[Balanças/Rotas/Pesos/Unidades na Faixa]` iteram todas as unidades × 3 faixas; `[Pesos na Faixa]` chega a 326 iterações com `[Conferência no Filtro]`.
- **LOOKUPVALUE:** concentrado nas colunas calculadas (`Hierarquia_Ativos`, `Certificado_Ativo`), calculadas uma vez no refresh. Nenhum em medida chamada por linha.
- **`Busca_Certificado`** (união de 5 fontes, distinta) bidirecional: todo filtro em `Hierarquia_Ativos` se propaga para ela; a tabela só serve ao segmentador. Custo baixo hoje.
- **`[Próxima WO Released]`:** `TREATAS` + `MIN` sobre 139 WOs, por linha; sem risco.

## 5. Segurança e privacidade (item 4)

- A leitura é pela API REST do site TIMEPLAN, com a credencial de quem atualiza (Conta organizacional). O modelo guarda no semântico nome do arquivo, caminho, link (`Url`), TAGs, nº e **`Observacao`** (texto livre, visível) de todos os 106 arquivos. Quem tem permissão de Build/Reshare no conjunto vê tudo isso, mesmo sem acesso à pasta. Sugestão: ocultar `Nome`, `Observacao`, `Pendencia` (`Fato_Certificado.tmdl`, hoje só `IdCertificado` e `CaminhoServidor` estão ocultos) ou não publicar o campo `Observacao`.
- **Link do PDF:** o leitor do App só abre se tiver acesso à pasta no TIMEPLAN; sem isso vê "sem permissão" (handoff `:102`, pendente com a TI). Ampliar leitura da pasta para "todos exceto externos" é decisão da TI/governança; enquanto isso a coluna PDF aparece para todos, mas não abre.
- **Credencial:** o site TIMEPLAN é diferente da planilha (outro login no Desktop, outra credencial no Serviço); a fonte é URL literal (estática), sem fonte dinâmica, sem segredo no TMDL.
- **RLS:** não há papéis no modelo; público único (pendência do QA geral).
- Limite de 5.000 itens da biblioteca: a consulta lê só a pasta, mas se a pasta crescer a chamada pode falhar (visão de lista).

## 6. O que a réplica não cobre (item 5)

1. DAX real: `[Situação do Prazo]`/`[Próxima Calibração]` por rota (menor prazo entre pesos) e as 12 medidas projetadas na lista (confrontar com a réplica no Desktop).
2. Ponte DAX `Certificado_Ativo` (`SituacaoTag`, `ViaRota`, `Ultimo`) e o refresh sem dependência circular: Atualizar e conferir `Fato_Certificado` = 106, `Certificado_Ativo` = 667.
3. Interações: cartão clicado filtra a lista (`Situacao_Certificado`); segmentador `Situacao_Arquivo`; busca por TAG de balança, rota e Asset Number; efeito da busca nas faixas (C2).
4. Datas vindas do SharePoint: fuso (+12 h antes de tirar o dia) e `Modificado` em UTC-3 só com dados reais.
5. `href` do Deneb abrindo o PDF e o aviso de saída do relatório; formato das datas do Deneb; rolagem/ordenação da lista.
6. Permissões do App (leitura da pasta), desempenho (Performance Analyzer) e RLS.
7. Datas de referência diferentes de 04/12 e 05/12 (a réplica só rodou nessas).

## 7. Encaminhamentos

- `especialista-dados`: B1 (após decisão), C2, O1, O3/O5 (se aceitar), ocultar campos (seção 5).
- `especialista-relatorio`: C1 (regerar a lista com a coluna Tipo ou confirmar a remoção).
- Usuário: B1 (365 x 730), C3 (tolerância), permissão da pasta com a TI.
