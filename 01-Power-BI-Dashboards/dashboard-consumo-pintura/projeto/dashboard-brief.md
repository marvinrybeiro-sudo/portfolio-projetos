# Dashboard Brief — Dashboard Consumo Pintura

> Preenchido na Fase 1 (Discovery), em 29/10/2026. Ver `agents/discovery-agent.md`. Nada de medida ou visual novo antes de este brief estar aprovado (Artigo I).
> Legenda: **[Confirmado]** = deduzido de arquivo do projeto (cita onde). **[Pergunta]** = não dá para deduzir; vira pergunta ao usuário (Artigo VIII), com recomendação.
> Base da análise: `db_local/Consumo Pintura.xlsx` (cópia local, só leitura), TMDL e páginas do relatório em `db_local/BI arquivos/`.

## Pergunta(s) de Negócio

**Que decisão este dashboard apoia?**
[Confirmado, parcial] Acompanhar o consumo (valor executado em R$ e metragem em m²) de serviços de pintura, por área, por mês de fechamento e por OS, contra a média mensal teórica do contrato (R$ 24 milhões em 60 meses, literal na medida `Media Mensal Contrato`), e conferir se os fechamentos batem com os itens da planilha (página Conferência).
**[Resolvido Q1, 29/10/2026]** O gestor do contrato vê o consumo mensal contra a média contratual e decide onde segurar ou liberar novas OS de pintura (recomendação aprovada pelo usuário).

**O que a pessoa faz diferente depois de olhar?**
**[Resolvido Q2, 29/10/2026]** A ação é segurar ou liberar novas OS de pintura, conforme o consumo frente à média contratual (mesma resposta de Q1).

## Público-Alvo

| Perfil | Quantidade | Nível de detalhe necessário |
|---|---|---|
| Gestor do contrato | não informada | Visão consolidada (Visão geral) |
| Equipe de planejamento e controle | não informada | Conferência e Itens por OS |

**[Resolvido Q3, 29/10/2026]** Perfis aprovados pelo usuário. A quantidade de pessoas por perfil não foi informada (não bloqueante).

Fato: o relatório tem 4 páginas que sugerem 3 usos (visão geral por área/mês; conferência de reconciliação; consulta item a item por OS), mas isso é a leitura do que existe, não confirmação de quem usa. Recomendação: gestor do contrato (visão consolidada, página Visão geral), e equipe de planejamento/controle (Conferência e Itens por OS). Usuário confirma perfis e quantidade.

## Cadência

- Frequência de consulta: **[Resolvido Q4, 29/10/2026]** ancorada no fechamento de mês. Consulta semanal no mês corrente não foi confirmada.
- Frequência de atualização: **[Aberta Q5]** Hoje: a fonte é um Excel no SharePoint (`TIMEPLAN`), lido por parâmetros em `expressions.tmdl`; quem edita e quando **não consta**. Confirmado em 30/10/2026: mês adicionado é sempre completo (nunca parcial). Em aberto: quem alimenta a planilha e o dia de corte do mês. Recomendação (não confirmada): definir o agendamento no Serviço depois dessa resposta.

## KPIs Principais (3–5)

**KPIs escolhidos pelo usuário em 29/10/2026 (Q6/Q8):** Valor Executado (R$), m² executados, Custo por m² e Consumo vs média do contrato. Sem metas (nenhuma informada; não criar). A confirmação formal das definições com o dono da métrica segue pendente (dono não informado). Abaixo, o que **já existe como medida/visual** (fato).

| KPI (já existe no modelo) | Definição hoje no modelo (fato) | Dono/validador |
|---|---|---|
| Valor Executado Informado | Soma de `VALOR EXECUTADO (R$)` das linhas de cabeçalho de OS (1 por OS+mês de fechamento). Cartão na Visão geral | [Pergunta Q6] |
| Metragem Informada | Soma de `m² TOTAL` do cabeçalho. Cartão na Visão geral | [Pergunta Q6] |
| Fechamentos de OS / OS Distintas | Linhas de cabeçalho / OS únicas | [Pergunta Q6] |
| Média Mensal do Contrato | R$ 6.206.897 / 60, constante fixa no DAX; linha de referência no gráfico mensal | [Pergunta Q7] |
| Execução sobre Total, Saldo Aritmético, Custo por m², Valor Médio por WO, Variação Mensal | Medidas existentes, **sem uso identificado nos visuais lidos** (Execução/Saldo/Variação não aparecem em visual; checar) | [Pergunta Q8] |
| Fechamentos Conciliados / com Diferença / Execução Fora do Cabeçalho | Conferência de dados (qualidade), não KPI de negócio | técnico |

Perguntas:
- **Q6 [Resolvido].** Oficiais: Valor Executado, m² executados, Custo por m² e Consumo vs média do contrato. Os demais ficam como apoio/conferência.
- **Q7 [Decidido manter; baixa prioridade aberta].** Manter R$ 24 mi ÷ 60 fixo no DAX por ora. Dono do número e data de início do contrato continuam não informados (a média só faz sentido numa janela de 60 meses). Não tratar como meta.
- **Q8 [Resolvido].** Sem metas inventadas; mostrar só a média contratual.
- **Q8b. Valor Executado x Valor Total x "Falta/Cobrado":** a planilha tem `VALOR TOTAL (R$)`, `VALOR EXECUTADO (R$)`, `EXEC. (%)` e `STATUS FINANCEIRO` ("100% cobrado", "Falta: R$ x", "Cobrou a mais"). O dashboard hoje não mostra o status financeiro. Pergunta [Aberta, baixa prioridade]: o foco é consumo (executado) ou cobrança/faturamento? Não respondida explicitamente; os KPIs escolhidos são de consumo, então cobrança fica fora até o usuário pedir.

## Fontes de Dados

| Fonte | Tipo | Acesso confirmado? |
|---|---|---|
| `Consumo Pintura.xlsx`, aba `Sheet1`, SharePoint site `TIMEPLAN`, pasta `.../Planejamento/Pintura/` (parâmetros `SiteSharePointPintura`, `PastaSharePointPintura`, `NomeArquivoPintura`) | Excel no SharePoint (Import) | [Pergunta Q9] o modelo já foi construído sobre ela, mas o acesso do usuário final/Serviço não está registrado |
| `db_local/Consumo Pintura.xlsx` | Cópia local | Só análise; não é fonte oficial |

Regras de fonte: a oficial é a do SharePoint; a local serve só para análise e validação. Os dados internos não saem da máquina (CLAUDE.md, regra 7).

**O que a fonte permite (fatos da cópia local, 2.683 linhas de dados, 33 colunas):**
- Estrutura em blocos: cada OS+mês tem 1 linha de cabeçalho (com `STATUS FINANCEIRO`, `VALOR TOTAL`, `VALOR EXECUTADO`, `m² TOTAL`, solicitante, TAG, WO, datas) seguida de linhas de item (serviço, medidas, preço, `TOTAL GERAL`). São 646 cabeçalhos e 2.037 linhas de item.
- 646 chaves OS+mês únicas, sem duplicidade (a chave `ChaveOSMes` do modelo funciona).
- Fechamentos mensais de jan a out/2026 (10 meses). Cabeçalhos por mês: jan 73, fev 49, mar 50, abr 57, mai 52, jun 50, jul 74, ago 93, set 70, out 78.
- 16 áreas nos cabeçalhos (ASSET INTEGRITY lidera, 289 cabeçalhos).
- Somas dos cabeçalhos: valor total R$ 3,81 mi; valor executado R$ 3,36 mi; 93.343 m². `EXEC. (%)` = 100% em 617 de 628 preenchidas.

**O que a fonte não permite / riscos encontrados:**
1. **Sem histórico de execução:** é uma planilha de controle sobrescrita. Só há o instantâneo atual e o mês de fechamento; não dá para saber como estava em data passada, nem prever, nem calcular evolução de uma OS entre atualizações. Variação mensal só compara fechamentos, não estados.
2. **Linhas de item podem estar sendo descartadas pelo modelo [a confirmar pelo especialista-dados]:** `stg_pintura` filtra `STATUS FINANCEIRO` não vazio, mas as 2.037 linhas de item têm esse campo vazio (só o cabeçalho o preenche). Pelo código M, `f_itens_pintura` ficaria com 1 linha por OS (só o cabeçalho), e a reconciliação "cabeçalho x itens" e a página Itens por OS não refletiriam os itens reais. Isso precisa ser conferido no Desktop (não li o cache do modelo).
3. **FECHAMENTO misto:** 9 meses são datas (1º dia do mês) e out/2026 vem como texto "Outubro/2026" (570 linhas); há 10 linhas sem fechamento. O modelo tipa como data com cultura pt-BR; o último mês pode falhar ou ficar fora, o que mataria justamente o mês corrente.
4. **ÁREA x ÁREA BASE divergem** em 1.504 das 2.683 linhas (ex.: OS 99 com ÁREA UTILIDADES e ÁREA BASE ASSET INTEGRITY); ÁREA BASE tem 29 valores, ÁREA tem 16. Qual vale para o consumo por área? (Q10)
5. **Textos de status misturados:** `STATUS FINANCEIRO` tem 81 variações ("Falta: R$ valor" embutido no texto), `CONTROLE` é vazio em 1.019 linhas, `STATUS` e `STATUS BASE` têm 1 valor só (CONCLUÍDO), `DESC.` está vazia. Pouca utilidade analítica hoje.
6. **WO vazio em 13 cabeçalhos**, e `DATA INÍCIO` tem valor de 1900 (data inválida) em algum cabeçalho.
7. **Valor executado em linhas fora do cabeçalho:** a medida `Execucao Fora do Cabecalho` existe porque isso acontece; precisa de regra (Q11).
8. Texto acentuado dos comentários/medidas no TMDL aparece corrompido (mojibake, ex.: o separador de `Periodo Comparacao Mensal` e o comentário do contrato). Risco de rótulo errado; tratar na etapa de modelo.

Perguntas de fonte:
- **Q9 [Parcialmente resolvida].** Resolvido em 30/10/2026: "sempre que um mês é adicionado, é completo, nunca parcial" (out/2026 é mês completo). Em aberto: quem alimenta a planilha, quando, e o dia de corte do mês.
- **Q10 [Resolvido].** "Por área" = coluna `ÁREA` (16 valores).
- **Q11 [Resolvido].** Executado fora do cabeçalho NÃO entra no consumo; só sinalizar na página Conferência.

## Segmentação / Segurança (RLS)

Nada nos arquivos indica RLS (sem tabela de segurança nem papéis no modelo). **[Resolvido Q12, 29/10/2026]** Sem RLS nesta versão (todos veem tudo).

## Volume de Dados (estimado)

Fato: ~2,7 mil linhas na planilha; `f_os_fechamento` ~646 linhas; `f_itens_pintura` até ~2,7 mil; `d_calendario` e `d_area` pequenas (16 áreas). Compatível com Import com folga. Crescimento esperado: ~60 a 90 cabeçalhos/mês (visto em 2026).

## Restrições

- Prazo: [Aberta Q13] não informado.
- Licenciamento: a confirmar com a TI (pendência 2 já aberta).
- Compliance/segurança: valores contratuais da EMPRESAX; repositório privado, `*.xlsx` fora do Git (CLAUDE.md regra 7). O tenant `contoso.sharepoint.com` indica o ambiente corporativo; política de visuais Deneb/AppSource a confirmar com a TI (pendência 2).
- Tenant: a confirmar (pendência 2).
- Evolução futura (fora desta versão): [Aberta Q14] não informada. Candidatos que a planilha permitiria, só se o usuário pedir: cobrança/status financeiro por mês, análise por tipo de serviço (22 serviços) e por TAG/WO.

## O que o dashboard já mostra (inventário do relatório existente, fato)

| Página | Conteúdo lido |
|---|---|
| overview "Consumo Pintura EmpresaX" (1600x900) | Filtros mês, área e TAG; cartões Valor Executado, Metragem, Média Mensal do Contrato, Fechamentos de OS; combo mensal Valor Executado x Média Mensal; barras por área (valor executado e fechamentos); tabela por OS (área, data, descrição, solicitante, TAG, WO, executado, m²); texto "Resumo Executivo" gerado por DAX |
| native "Visão nativa" | sem visuais (vazia) |
| audit "Conferência" | Cartões Fechamentos Conciliados, com Diferença, Execução Fora do Cabeçalho; tabela de conciliação por OS+mês |
| detail "Itens por OS" | Segmentação por chave OS+mês e tabela dos itens (área, área base, serviço, metragem) |

Observação: o dashboard existente nasceu sem brief aprovado. Visuais e medidas só continuam se rastrearem a uma pergunta confirmada (Artigo VIII); o que não rastrear vira candidato a remoção (ex.: página "native" vazia, medidas sem uso). **[Resolvido Q15, 29/10/2026]** Não mexer agora na página "native" nem nas medidas sem uso; revisar depois.

## Divisão do trabalho (depois da aprovação)

- **especialista-dados:** (a) conferir no Desktop o item 2 (filtro de `STATUS FINANCEIRO` descartando itens) e o item 3 (mês de out/2026 em texto); (b) corrigir mojibake do TMDL; (c) mover R$ 24 mi / 60 para parâmetro conforme Q7; (d) auditar relacionamentos e medidas sem uso; (e) preencher `qualidade/referencia-validacao.md` com os números da planilha (somas acima como ponto de partida).
- **especialista-relatorio:** só após protótipo aprovado (regra 1): revisar a Visão geral conforme KPIs de Q6, decidir o destino da página "native" vazia e da página de itens, aplicar o design system. Nenhum visual novo antes da aprovação.
- **especialista-discovery:** consolidar as respostas do usuário e marcar o brief como aprovado.

---
**Status:** Rascunho — respostas registradas (29/10/2026). Abertas: Q5/Q9 (quem alimenta e dia de corte; out/2026 completo, resolvido 30/10), Q7 (dono e início do contrato), Q8b, Q13, Q14 e licença/Deneb (pendência 2). Aprovação formal bloqueada pelo `checklists/discovery-checklist.md`: faltam definição dos KPIs confirmada com o dono da métrica, acesso à fonte confirmado (Q9) e revisão do brief com o usuário/dono do processo.
**Aprovado por:** pendente
