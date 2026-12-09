# Contrato de dados — Visão geral (página única)

> Etapa 3. Baseado no protótipo aprovado em 30/10/2026 (`prototipos/visao-geral/`). Modelo: `db_local/BI arquivos/Dashboard Consumo Pintura.SemanticModel/`. **Revisão de 30/10/2026 (segmentadores Período, Área e TAG + tabela com todas as linhas)**, pedida pelo usuário: "período, área e tag na segmentação, inclua também uma tabela com todas as linhas". Reverte a D-1 (o segmentador de mês volta, agora como **período**). As medidas estão em `f_os_fechamento.tmdl` (pasta `03 Visao Geral`, **48 medidas** depois da revisão de 03/11/2026); DAX completo no Apêndice, gerado do TMDL. Backup do estado anterior: `_backup/2026-10-30-segmentador-mes/`. **Revisão de 03/11/2026 (ajustes do modelo, autorizados pelo usuário):** coluna `f_os_fechamento[WOExibicao]`, rótulo de área `d_area[AreaRotulo]` / `p_area[AreaRotulo]` (D-4 resolvida) e remoção de 4 medidas sem uso; backup em `_backup/2026-11-03-ajustes-modelo/`; resumo na seção 4. **Ainda não validado no Desktop** (gravado com ele fechado).

## 1. Regras de negócio aplicadas

- Consumo = `VALOR EXECUTADO (R$)` das linhas de cabeçalho (só linhas com `STATUS FINANCEIRO` preenchido = `f_os_fechamento`, 646 linhas). Mês = `FECHAMENTO` (data no dia 1 do mês); o mês é sempre completo.
- Média mensal do contrato = R$ 24 mi ÷ 60 = R$ 400.000,00, fixa no DAX (`[Media Mensal Contrato]`). Sem metas; nenhuma cor de alerta.
- **Período** (segmentador `d_calendario[Data]`, estilo "Entre") filtra **tudo**, inclusive as colunas mensais (o gráfico mostra só os meses do período). Um mês entra no período se o dia 1 dele está dentro do intervalo (o fechamento é datado no dia 1).
- **Mês de referência** (`[AnoMes Referencia]`) = último mês com fechamento **dentro do período**, contando todas as áreas e TAGs; com uma coluna clicada, é o mês clicado; período sem nenhum fechamento = último mês do período (os cartões mostram "sem fechamentos"). Sem filtro = último mês da base (out/2026). **Área e TAG não mudam o mês de referência** (premissa P-1, a confirmar).
- **Mês anterior** = mês anterior do calendário, mesmo fora do período (ex.: período só set/2026 compara com ago/2026). No primeiro mês da base o cartão mostra "primeiro mês da base".
- **Área** (segmentador `d_area[AreaRotulo]`; as medidas aceitam também `d_area[Area]`) e **TAG** (segmentador `f_os_fechamento[Tag]`) formam o "recorte": filtram cartões 2 a 4, frase, colunas (coluna cheia), barras (valores) e tabela.
- **Cartão 1 (consumo vs média) ignora área e TAG**: é o consumo do contrato. O contorno das colunas (`[Executado Todas Areas]`) também ignora área e TAG.
- **Barras por área**: mostram sempre todas as áreas com fechamento no mês de referência (respeitando a TAG); a área do segmentador é destacada e as demais esmaecidas, mesmo fora do top 8.
- TAG é usada **como escrita na planilha** (257 valores; 25 células têm várias TAGs separadas por "/", ex.: `EQ-281-PIN-01/152`, que vira um item só). Separar exige regra de negócio (P-3).

## 2. Contrato por visual

Campos: `d_calendario[...]`, `d_area[AreaRotulo]`, `p_area[AreaRotulo]`, `f_os_fechamento[...]`. Medidas entre colchetes (todas em `f_os_fechamento`).

**Nome de área para exibição (03/11/2026, D-4):** todo texto de área sai do modelo já em Title Case com siglas (`d_area[AreaRotulo]`, `p_area[AreaRotulo]` e as medidas de texto `[Rotulo Area Filtrada]`, `[Rotulo Recorte]`, `[Tag Area Selecionada]`, `[Frase Resumo]`, `[Titulo Grafico Mes]`, `[Titulo Tabela]`). Mapeamento explícito das 16 áreas no M de `d_area` (só a caixa muda; área nova fora do mapa aparece em MAIÚSCULAS até ser incluída). As chaves continuam `d_area[Area]` / `p_area[Area]` (MAIÚSCULAS, como na planilha) e seguem funcionando: as medidas aceitam o segmentador em qualquer das duas colunas e o eixo das barras em qualquer das duas.

### 2.1 Topo: descritor, assinatura, pintor, segmentadores, limpar

| Elemento | Tipo | Dados |
|---|---|---|
| Assinatura EMPRESAX, descritor, pintor | Imagem / caixa de texto | estáticos |
| **Segmentador Período** | nativo, estilo **Entre** (datas) | `d_calendario[Data]` (formato dd/MM/yyyy). Sem seleção salva (padrão = base inteira, referência = último mês). |
| **Segmentador Área** | nativo, lista suspensa | **`d_area[AreaRotulo]`** (03/11/2026; ordenada por `Area`, mesma ordem de antes; nunca `p_area`). Trocar de `d_area[Area]` para `d_area[AreaRotulo]` no gerador; com `d_area[Area]` as medidas continuam certas, só o texto do segmentador fica em MAIÚSCULAS. **Tem de filtrar o visual de barras** (apagar a interação NoFilter atual), senão o destaque não aparece. |
| **Segmentador TAG** | nativo, lista suspensa com **pesquisa**, seleção múltipla permitida | `f_os_fechamento[Tag]` (coluna da fato = dimensão degenerada; a lista já encolhe com período e área). |
| Limpar filtros | botão | `ClearAllSlicers` basta se os cliques ficarem só nas colunas (ver 2.4); com o indicador "Estado inicial", também limpa o clique. |

### 2.2 Frase-resumo

`[Frase Resumo]`. Sem recorte: "Out/2026: consumo de R$ 0,37 mi; Asset Integrity concentra 57% do mês." Com área e/ou TAG: "Out/2026 · Asset Integrity · TAG EQ-353-PIN-01: R$ 13 mil, 3% do consumo do mês." O nome da área já vem do modelo em Title Case: a conversão de caixa da spec `frase-resumo` pode ser desligada (sobre o texto novo ela não muda nada).

### 2.3 Quatro cartões (Deneb `cartoes-kpi`, campos sem mudança)

| Cartão | Etiqueta | Valor | Linha 1 | Linha 2 |
|---|---|---|---|---|
| 1 Consumo do mês vs média (ignora área e TAG) | `[Tag KPI Consumo vs Media]` ("todas as áreas", "todas as tags" ou "todas as áreas e tags") | `[KPI1 Valor]` | `[KPI1 Linha 1]` | `[KPI1 Linha 2]` |
| 2 Valor executado | `[Tag Area Selecionada]` (= `[Rotulo Recorte]`, ex.: "Asset Integrity · TAG EQ-353-PIN-01") | `[KPI2 Valor]` | `[KPI2 Linha 1]` | `[KPI2 Linha 2]` |
| 3 m² executados | idem | `[KPI3 Valor]` | `[KPI3 Linha 1]` | `[KPI3 Linha 2]` |
| 4 Custo por m² | idem | `[KPI4 Valor]` | `[KPI4 Linha 1]` | `[KPI4 Linha 2]` |

Etiqueta de área já em Title Case a partir de 03/11/2026: a conversão de caixa da spec `cartoes-kpi` (e a do subtítulo em `colunas-mes`) pode ser desligada; sobre o texto novo ela é neutra (conferido nas 16 áreas).

### 2.4 Colunas mensais (Deneb `colunas-mes`)

- **Eixo:** `d_calendario[MesRotulo]` (agora "Out/2026", ordem `AnoMes`) e `d_calendario[AnoMes]`. **Recebe o filtro de período** (interação padrão): só os meses do período.
- **Valores (sem mudança de nomes):** `[Executado Todas Areas]` (contorno; ignora área e TAG), `[Valor Executado Informado]` (coluna cheia = recorte), `[Media Mensal Contrato]`, `[Pct da Media Mes]`, `[Texto Pct da Media]`, `[Flag Ultimo Mes]` (agora = último mês com fechamento **do período**; constante dentro do visual via `ALLSELECTED`), `[Fechamentos de OS]`, `[Metragem Informada]`, `[Executado por m2 Informado]`.
- Subtítulo: `[Titulo Grafico Mes]` = "R$ mi · Jan/2026 a Out/2026" (período) e, com recorte, "· coluna cheia = ..., contorno = total do mês".
- **Clique na coluna: continua valendo** (filtra `d_calendario[AnoMes]` nos outros visuais; vira o mês de referência e a tabela mostra só aquele mês). Não há outro controle de mês para disputar com ele: o período define o intervalo e o clique escolhe um mês dentro dele.

### 2.5 Barras por área, top 8 + demais (Deneb `barras-area`)

- **Eixo: `p_area[AreaRotulo]`** (03/11/2026; tabela desconectada) no lugar de `p_area[Area]`: o nome já vem em Title Case com siglas, então a spec `barras-area` deve **desligar a conversão de caixa** e usar o campo como veio (manter o apelido `Area` no gerador evita mexer no resto da spec). `p_area[Area]` continua funcionando, se o gerador ainda não foi trocado. Assim o segmentador de Área filtra o visual sem esconder as outras áreas.
- **Valor:** `[Executado Area Mes Ref]`; **rótulo %:** `[Pct do Mes por Area]` (% do consumo do mês, todas as áreas e TAGs); **ordem/top 8:** `[Rank Area Mes Ref]`; **demais:** somados pela própria spec (as medidas `Executado Demais Areas Mes Ref`, `Qtd Demais Areas Mes Ref` e `Texto Demais Areas` não eram usadas e foram removidas em 03/11/2026); **destaque:** **`[Flag Area Selecionada]`** (1 = área do segmentador, 0 = esmaecer, vazio = sem filtro de área); tooltip `[Fechamentos Mes Ref]`, `[Metragem Mes Ref]`, `[Rotulo Mes Referencia]`; título `[Titulo Grafico Area]` (com TAG: "... · TAG x").
- A área escolhida fora do top 8 deve ser desenhada (Flag = 1 com `Rank > 8`); se ela não tem fechamento no mês, vem com Flag = 1 e valor vazio: o spec mostra "sem fechamento em <mês>".
- **Clique nas barras: desligar** (`enableSelection = false`). Motivo: o eixo é desconectado; um clique filtraria `p_area`, que só os cartões enxergam, e a tabela/colunas não; um controle por dimensão (o segmentador) é o mais limpo.
- Interações: segmentador Área → barras = **filtrar** (padrão; remover o NoFilter de hoje); segmentador TAG e Período → barras = filtrar.

### 2.6 Tabela com todas as linhas (NATIVA, substitui a "10 maiores")

Uma linha por fechamento (OS + mês), respeitando período, área, TAG e o clique na coluna; ordenada por `[Valor Executado Informado]` decrescente; rolagem e exportação nativas; linha de total ligada.

| Coluna (ordem sugerida) | Campo |
|---|---|
| Mês | `d_calendario[MesRotulo]` |
| OS | `f_os_fechamento[OS]` (N° OS; garante 1 linha por fechamento junto com o mês) |
| WO | **`f_os_fechamento[WOExibicao]`** (03/11/2026: WO/ST/EDAP sem o apóstrofo inicial e vazio onde a planilha tem "-"/"—"/nada; `f_os_fechamento[WO]` original continua no modelo) |
| Área | **`d_area[AreaRotulo]`** (03/11/2026; antes `f_os_fechamento[Area]`, em MAIÚSCULAS) |
| TAG | `f_os_fechamento[Tag]` |
| Descrição | `f_os_fechamento[Descricao]` (DESCRIÇÃO DO ORÇAMENTO) |
| Status financeiro | `f_os_fechamento[StatusFinanceiro]` (**coluna nova**, texto como na planilha) |
| Executado (R$) | `[Valor Executado Informado]` |
| m² | `[Metragem Informada]` |
| R$/m² | `[Executado por m2 Informado]` (total = executado ÷ m², correto na linha de total) |

Outras colunas disponíveis (não sugeridas para não poluir): `Solicitante`, `ValorTotalInformado` / `[Valor Total Informado]`, `PercentualFonte` (EXEC. %), `DataInicio`, `DataFim`, `Status` (sempre CONCLUÍDO), `LinhaExcel` (útil para conferência). Título: `[Titulo Tabela]` ("Fechamentos de Jan/2026 a Out/2026 · Asset Integrity"); contagem: `[Subtitulo Tabela]` ("646 fechamentos"). Interação: tabela → demais visuais = **nenhuma** (clique numa linha não deve filtrar a página nem mexer no cartão 1).

### 2.7 Rodapé

`[Texto Rodape Dados]` (último mês da base, ignora filtros) + texto fixo da regra.

## 3. Medidas existentes aproveitadas

`[Valor Executado Informado]`, `[Metragem Informada]`, `[Executado por m2 Informado]` (= `[Custo Executado por m²]`; manter só uma), `[Fechamentos de OS]`, `[Media Mensal Contrato]`. Sem uso (não mexi): `[Variacao Mensal Execucao]`, `[Periodo Comparacao Mensal]`. `[Valor Médio por WO]` foi removida em 30/10/2026 (apontava para `[WOs Distintas]`, inexistente).

## 4. O que mudou (revisões de 30/10/2026 e 03/11/2026)

| Tipo | Item |
|---|---|
| Tabela nova | `p_area` (calculada DAX: `SELECTCOLUMNS(ALLNOBLANKROW(d_area[Area]), "Area", d_area[Area])`; oculta; sem relacionamento; não relê a planilha) |
| Coluna nova | `f_os_fechamento[StatusFinanceiro]` (M: campo `STATUS FINANCEIRO` do cabeçalho, já lido pelo `stg_pintura`; sem leitura extra) |
| Coluna alterada | `d_calendario[MesRotulo]`: "out/2026" → "Out/2026" (M fixo, não depende da cultura; o spec das colunas continua igual) |
| Medidas novas (5) | `Flag Area Selecionada`, `Rotulo Area Filtrada`, `Rotulo Tag Filtrada`, `Rotulo Recorte`, `Rotulo Periodo` |
| Medidas alteradas (19) | `AnoMes Referencia` (período), `Executado/Metragem/Fechamentos Mes Ref` (linha de `p_area`), `Executado Todas Areas` e `Consumo Mes Ref Contrato` (ignoram TAG), `Flag Ultimo Mes` (último do período), `Executado Area Mes Ref` (= `Executado Mes Ref`), `Rank Area Mes Ref`, `Executado Demais Areas Mes Ref`, `Qtd Demais Areas Mes Ref` (iteram `p_area`), `Tag Area Selecionada`, `Tag KPI Consumo vs Media`, `Frase Resumo`, `Titulo Grafico Mes`, `Titulo Grafico Area`, `Titulo Tabela`, `Subtitulo Tabela`, `Flag Fechamento Mes Ref` (só descrição: obsoleta) |
| Medida removida | `Rotulo Primeiro Mes` (sem uso depois de `Rotulo Periodo`) |
| Não criada | `p_mes_ref`: com o período filtrando tudo, a tabela desconectada de mês deixou de ser necessária |

Todas as medidas mantêm o nome usado pelo Report atual; o Report continua funcionando até o gerador ser atualizado.

### Revisão de 03/11/2026 (ajustes do modelo; backup `_backup/2026-11-03-ajustes-modelo/`)

| Tipo | Item |
|---|---|
| Coluna nova | `f_os_fechamento[WOExibicao]` (M, passo `WOLimpo` depois de `Extra`; usa o WO já expandido, sem reler a planilha): tira o apóstrofo inicial (3 casos) e devolve vazio onde o WO é "-", "—" ou nada (12 "-" + 13 vazios = 25). Nada mais muda (espaços finais e NBSP ficam como na planilha). `WO` original mantida. |
| Coluna nova | `d_area[AreaRotulo]` (M: registro `MapaRotulo` com as 16 áreas; `Record.FieldOrDefault` devolve a própria área se ela não estiver no mapa; `sortByColumn: Area`) |
| Coluna nova | `p_area[AreaRotulo]` (DAX: `SELECTCOLUMNS ( ALLNOBLANKROW ( d_area ), "Area", d_area[Area], "AreaRotulo", d_area[AreaRotulo] )`) |
| Medidas alteradas (8) | `Executado Mes Ref`, `Metragem Mes Ref`, `Fechamentos Mes Ref` (linha das barras com eixo `p_area[Area]` e/ou `p_area[AreaRotulo]`; `REMOVEFILTERS ( d_area )` antes do `TREATAS`, senão um segmentador em `d_area[AreaRotulo]` esconderia as outras áreas nas barras), `Rank Area Mes Ref` (`RANKX ( ALL ( p_area ) ...)`), `Flag Area Selecionada` e `Rotulo Area Filtrada` (segmentador em `d_area[Area]` ou `d_area[AreaRotulo]`; o rótulo sai de `AreaRotulo`), `Frase Resumo` (área líder por `p_area[AreaRotulo]`, desempate fixo por `p_area[Area]`), descrições de `Executado Area Mes Ref`, `Tag Area Selecionada`, `Rotulo Recorte` |
| Medidas removidas (4) | `Flag Fechamento Mes Ref`, `Executado Demais Areas Mes Ref`, `Qtd Demais Areas Mes Ref`, `Texto Demais Areas` (grep em SemanticModel, Report, `deneb/` e `prototipos/`: nenhuma referência fora do próprio TMDL e da documentação) |
| Não mexido | Medidas HTML antigas (`HTML Dashboard Pintura`, `Resumo Executivo Pintura`) ainda citam `d_area[Area]` em MAIÚSCULAS: estão sem uso e a regra Q15 é não mexer nelas agora. |

## 5. Decisões e perguntas

| # | Pergunta | Recomendação / estado |
|---|---|---|
| D-1 | Segmentador de mês × clique na coluna | **Revertida 30/10/2026**: segmentador de **Período** (`d_calendario[Data]`, Entre) filtra tudo; clique na coluna continua como escolha do mês dentro do período. Sem tabela desconectada de mês. |
| D-2 | Barras com "Demais áreas" e área fora do top 8 | Deneb com eixo `p_area[Area]` + `[Flag Area Selecionada]`; clique desligado. |
| D-3 | "detalhe completo na página de detalhe" | Resolvida: a tabela agora tem todas as linhas. |
| D-4 | Áreas em MAIÚSCULAS ou "Asset Integrity"? | **Resolvida 03/11/2026** (usuário autorizou): `d_area[AreaRotulo]` / `p_area[AreaRotulo]` por mapa explícito no M, só caixa (siglas CVI e PC&S em maiúsculas; "de" minúsculo; "Areas Comuns" sem acento, como na planilha). Chaves seguem em MAIÚSCULAS. A confirmar com o usuário: acento em "Areas Comuns" e "de" minúsculo. |
| P-1 | Área/TAG mudam o mês de referência? | Recomendo **não** (mês definido só pelo período/clique; cartão 1 e cartões 2-4 sempre no mesmo mês). Efeito: TAG sem fechamento no último mês mostra R$ 0 no mês e o anterior na linha 1. |
| P-2 | Período "Entre" por data ou lista de meses? | Recomendo `d_calendario[Data]` Entre (de-até de verdade). Alternativa: `d_calendario[MesRotulo]` em lista com seleção múltipla (Shift seleciona intervalo) — as medidas funcionam com os dois. |
| P-3 | TAG com várias no mesmo campo (25 de 257, ex.: `EQ-176-PIN-01/002/003`) | Usar como está. Separar exige regra (sufixos abreviados) e tabela-ponte; só com regra confirmada. |
| Q5/Q9 | Out/2026 é parcial? | Mês tratado como completo (confirmado em 30/10/2026). |

## 6. Números de referência (planilha local, 30/10/2026) e roteiro no Desktop

Base: `db_local/Consumo Pintura.xlsx`, 646 cabeçalhos com STATUS FINANCEIRO. Média = R$ 400.000,00. Detalhe em `qualidade/referencia-validacao.md` (bloco "Segmentadores").

| # | Cenário | Esperado (nomes de área pelo rótulo `AreaRotulo`, 03/11/2026) |
|---|---|---|
| 1 | Sem filtro | Ref. Out/2026. Frase "Out/2026: consumo de R$ 0,37 mi; Asset Integrity concentra 57% do mês." Cartão 1 ▼ R$ 31 mil · 7,6% abaixo; cartão 2 R$ 0,37 mi (Set R$ 0,32 mi; ▲ R$ 52 mil · 16,4%); 39.356 m²; R$ 36,30. Colunas Jan a Out, destaque Out; subtítulo "R$ mi · Jan/2026 a Out/2026". Barras: 10 áreas. Tabela: "Fechamentos de Jan/2026 a Out/2026", 646 linhas, total R$ 3.358.918,81; 93.342,92 m²; R$ 35,98/m²; 1ª linha R$ 43.154,18. |
| 2 | Período 01/01/2026 a 30/09/2026 | Colunas Jan a Set, destaque Set. Ref. Set/2026: cartão 1 ▼ R$ 82 mil · 20,6% abaixo (79,4% da média); cartão 2 R$ 0,32 mi; "mês anterior (Ago): R$ 0,36 mi"; ▼ R$ 47 mil · 13,0% abaixo; cartão 3 36.153 m² (Ago 39.579; ▼ 3.426 m² · 8,7%); cartão 4 R$ 33,96 (Ago R$ 35,64; ▼ R$ 1,68 · 4,7%). Frase: "...Asset Integrity concentra 48% do mês." Barras: 11 áreas, top 8 + "Demais áreas (3)" R$ 2.488,70. Tabela: 568 linhas, R$ 2.989.467,94. |
| 3 | Sem período, clique na coluna Set | Cartões e barras = cenário 2; tabela "Fechamentos de Set/2026", 70 linhas, R$ 317.528,00. |
| 4 | Área = Asset Integrity | Cartão 1 continua ▼ R$ 31 mil (etiqueta "todas as áreas"); cartão 2 R$ 211 mil (Set R$ 151 mil; ▲ R$ 60 mil · 39,6%); 21.371 m²; R$ 38,14. Frase "Out/2026 · Asset Integrity: R$ 211 mil, 57% do consumo do mês." Barras: as 10 áreas visíveis, Asset Integrity destacada (Flag 1), demais esmaecidas. Tabela 289 linhas, R$ 2.055.504,08. |
| 5 | Área = Facilities | Barras: Facilities (10ª, R$ 560,47, 0,0%) aparece destacada fora do top 8. |
| 6 | TAG = EQ-353-PIN-01 | Cartão 1 ▼ R$ 31 mil ("todas as tags"); cartão 2 R$ 13 mil (Set R$ 5 mil; ▲ R$ 8 mil · 150,0%); 1.308 m² (Set 533; ▲ 774 m² · 145,1%); R$ 38,21 (Set R$ 37,46; ▲ R$ 0,74 · 2,0%). Frase "Out/2026 · TAG EQ-353-PIN-01: R$ 13 mil, 3% do consumo do mês." Barras: só Asset Integrity (R$ 12.921,66; 3,5%). Tabela 20 linhas, R$ 48.659,98. |
| 7 | TAG = EQ-353-PIN-01 + Área = Asset Integrity | Etiqueta "Asset Integrity · TAG EQ-353-PIN-01"; cartão 2 R$ 13 mil; linha 2 "sem consumo do mês anterior para comparar"; tabela 3 linhas, R$ 16.484,77. |
| 8 | Área = Utilidades + período até 30/09/2026 | Ref. Set/2026; cartão 2 R$ 0 ("mês anterior (Ago): R$ 10 mil"; ▼ R$ 10 mil · 100,0%); barras: Utilidades com Flag 1 e sem valor (spec: "sem fechamento"). |

## Apêndice — DAX das 48 medidas da pasta `03 Visao Geral` (gerado de `f_os_fechamento.tmdl` em 03/11/2026)

#### AnoMes Referencia

Mês de referência (aaaa-mm): o último mês com fechamento dentro do período filtrado (segmentador de período em d_calendario[Data] ou coluna clicada), contando todas as áreas e TAGs; sem fechamento no período, o último mês do período. Sem filtro = último mês da base. Área e TAG não mudam o mês.

```dax
AnoMes Referencia =
    VAR UltimaComFechamento = CALCULATE ( MAX ( f_os_fechamento[DataFechamento] ), REMOVEFILTERS ( d_area ), REMOVEFILTERS ( f_os_fechamento[Area] ), REMOVEFILTERS ( f_os_fechamento[Tag] ) )
    VAR UltimaDoPeriodo = MAX ( d_calendario[Data] )
    RETURN
        FORMAT ( COALESCE ( UltimaComFechamento, UltimaDoPeriodo ), "yyyy-MM", "en-US" )
```

#### Data Mes Referencia

Primeiro dia do mês de referência.

```dax
Data Mes Referencia =
    VAR A = [AnoMes Referencia]
    RETURN
        DATE ( VALUE ( LEFT ( A, 4 ) ), VALUE ( RIGHT ( A, 2 ) ), 1 )
```

#### Rotulo Mes Referencia

Rótulo do mês de referência, ex.: Out/2026 (abreviação fixa, não depende da cultura do servidor).

```dax
Rotulo Mes Referencia =
    VAR D = [Data Mes Referencia]
    RETURN
        MID ( "JanFevMarAbrMaiJunJulAgoSetOutNovDez", ( MONTH ( D ) - 1 ) * 3 + 1, 3 ) & "/" & YEAR ( D )
```

#### AnoMes Anterior

Mês anterior ao de referência (aaaa-mm), pelo calendário.

```dax
AnoMes Anterior =
    FORMAT ( EDATE ( [Data Mes Referencia], -1 ), "yyyy-MM", "en-US" )
```

#### Existe Mes Anterior

Verdadeiro se há fechamento (de qualquer área) no mês anterior ao de referência; falso no primeiro mês da base.

```dax
Existe Mes Anterior =
    VAR Ant = [AnoMes Anterior]
    RETURN
        CALCULATE ( COUNTROWS ( f_os_fechamento ), REMOVEFILTERS (), d_calendario[AnoMes] = Ant ) > 0
```

#### Rotulo Ultimo Mes

Rótulo do último mês com fechamento na base (ignora filtros).

```dax
Rotulo Ultimo Mes =
    VAR D = CALCULATE ( MAX ( f_os_fechamento[DataFechamento] ), REMOVEFILTERS () )
    RETURN
        MID ( "JanFevMarAbrMaiJunJulAgoSetOutNovDez", ( MONTH ( D ) - 1 ) * 3 + 1, 3 ) & "/" & YEAR ( D )
```

#### Executado Mes Ref

Valor executado do mês de referência, respeitando área e TAG. Na linha das barras por área (eixo p_area[AreaRotulo] e/ou p_area[Area]), usa a área da linha no lugar do filtro de área.

```dax
Executado Mes Ref =
    VAR Ref = [AnoMes Referencia]
    RETURN
        IF (
            ISFILTERED ( p_area[Area] ) || ISFILTERED ( p_area[AreaRotulo] ),
            CALCULATE ( [Valor Executado Informado], REMOVEFILTERS ( d_calendario ), d_calendario[AnoMes] = Ref, REMOVEFILTERS ( d_area ), TREATAS ( VALUES ( p_area[Area] ), d_area[Area] ) ),
            CALCULATE ( [Valor Executado Informado], REMOVEFILTERS ( d_calendario ), d_calendario[AnoMes] = Ref )
        )
```

#### Metragem Mes Ref

m² executados no mês de referência, respeitando área e TAG. Na linha das barras por área (eixo p_area[AreaRotulo] e/ou p_area[Area]), usa a área da linha no lugar do filtro de área.

```dax
Metragem Mes Ref =
    VAR Ref = [AnoMes Referencia]
    RETURN
        IF (
            ISFILTERED ( p_area[Area] ) || ISFILTERED ( p_area[AreaRotulo] ),
            CALCULATE ( [Metragem Informada], REMOVEFILTERS ( d_calendario ), d_calendario[AnoMes] = Ref, REMOVEFILTERS ( d_area ), TREATAS ( VALUES ( p_area[Area] ), d_area[Area] ) ),
            CALCULATE ( [Metragem Informada], REMOVEFILTERS ( d_calendario ), d_calendario[AnoMes] = Ref )
        )
```

#### Fechamentos Mes Ref

Fechamentos de OS (cabeçalhos) no mês de referência, respeitando área e TAG. Na linha das barras por área (eixo p_area[AreaRotulo] e/ou p_area[Area]), usa a área da linha no lugar do filtro de área.

```dax
Fechamentos Mes Ref =
    VAR Ref = [AnoMes Referencia]
    RETURN
        IF (
            ISFILTERED ( p_area[Area] ) || ISFILTERED ( p_area[AreaRotulo] ),
            CALCULATE ( [Fechamentos de OS], REMOVEFILTERS ( d_calendario ), d_calendario[AnoMes] = Ref, REMOVEFILTERS ( d_area ), TREATAS ( VALUES ( p_area[Area] ), d_area[Area] ) ),
            CALCULATE ( [Fechamentos de OS], REMOVEFILTERS ( d_calendario ), d_calendario[AnoMes] = Ref )
        )
```

#### Custo m2 Mes Ref

Custo por m² (executado ÷ m²) do mês de referência, respeitando o filtro de área.

```dax
Custo m2 Mes Ref =
    DIVIDE ( [Executado Mes Ref], [Metragem Mes Ref] )
```

#### Executado Mes Anterior

Valor executado do mês anterior ao de referência, respeitando o filtro de área.

```dax
Executado Mes Anterior =
    VAR Ref = [AnoMes Anterior]
    RETURN
        CALCULATE ( [Valor Executado Informado], REMOVEFILTERS ( d_calendario ), d_calendario[AnoMes] = Ref )
```

#### Metragem Mes Anterior

m² executados no mês anterior ao de referência, respeitando o filtro de área.

```dax
Metragem Mes Anterior =
    VAR Ref = [AnoMes Anterior]
    RETURN
        CALCULATE ( [Metragem Informada], REMOVEFILTERS ( d_calendario ), d_calendario[AnoMes] = Ref )
```

#### Custo m2 Mes Anterior

Custo por m² do mês anterior ao de referência, respeitando o filtro de área.

```dax
Custo m2 Mes Anterior =
    DIVIDE ( [Executado Mes Anterior], [Metragem Mes Anterior] )
```

#### Executado Todas Areas

Valor executado ignorando área e TAG (mantém o período/mês). Contorno/total das colunas mensais.

```dax
Executado Todas Areas =
    CALCULATE ( [Valor Executado Informado], REMOVEFILTERS ( d_area ), REMOVEFILTERS ( f_os_fechamento[Area] ), REMOVEFILTERS ( f_os_fechamento[Tag] ) )
```

#### Consumo Mes Ref Contrato

Consumo (valor executado) do mês de referência somando todas as áreas e TAGs; ignora área e TAG. É o que se compara com a média do contrato (cartão 1).

```dax
Consumo Mes Ref Contrato =
    VAR Ref = [AnoMes Referencia]
    RETURN
        CALCULATE ( [Valor Executado Informado], REMOVEFILTERS ( d_calendario ), REMOVEFILTERS ( d_area ), REMOVEFILTERS ( f_os_fechamento[Area] ), REMOVEFILTERS ( f_os_fechamento[Tag] ), d_calendario[AnoMes] = Ref )
```

#### Desvio vs Media Mes Ref

Consumo do mês de referência (todas as áreas) menos a média mensal do contrato. Negativo = abaixo da média.

```dax
Desvio vs Media Mes Ref =
    VAR C = [Consumo Mes Ref Contrato]
    RETURN
        IF ( ISBLANK ( C ), BLANK (), C - [Media Mensal Contrato] )
```

#### Pct da Media Mes Ref

Consumo do mês de referência (todas as áreas) como % da média mensal do contrato.

```dax
Pct da Media Mes Ref =
    DIVIDE ( [Consumo Mes Ref Contrato], [Media Mensal Contrato] )
```

#### Pct da Media Mes

Consumo do mês (todas as áreas) como % da média mensal do contrato; uma linha por mês no gráfico de colunas.

```dax
Pct da Media Mes =
    DIVIDE ( [Executado Todas Areas], [Media Mensal Contrato] )
```

#### Texto Pct da Media

Texto da anotação do gráfico de colunas, ex.: 92,4% da média. O visual desenha só no mês de referência/selecionado.

```dax
Texto Pct da Media =
    VAR P = [Pct da Media Mes]
    RETURN
        IF ( ISBLANK ( P ), BLANK (), FORMAT ( P, "0.0%", "pt-BR" ) & " da média" )
```

#### Flag Ultimo Mes

1 no último mês com fechamento do período selecionado (todas as áreas e TAGs) = coluna destacada sem clique; 0 nos demais; vazio em meses sem dados.

```dax
Flag Ultimo Mes =
    VAR Ultima = CALCULATE ( MAX ( f_os_fechamento[DataFechamento] ), ALLSELECTED ( d_calendario ), REMOVEFILTERS ( d_area ), REMOVEFILTERS ( f_os_fechamento[Area] ), REMOVEFILTERS ( f_os_fechamento[Tag] ) )
    RETURN
        IF (
            ISBLANK ( [Executado Todas Areas] ),
            BLANK (),
            IF ( MAX ( d_calendario[AnoMes] ) = FORMAT ( Ultima, "yyyy-MM", "en-US" ), 1, 0 )
        )
```

#### Executado Area Mes Ref

Valor executado do mês de referência da área da linha (eixo p_area[AreaRotulo] ou p_area[Area] nas barras, ou d_area); respeita a TAG. Igual a [Executado Mes Ref].

```dax
Executado Area Mes Ref =
    [Executado Mes Ref]
```

#### Pct do Mes por Area

Participação da área no consumo do mês de referência (todas as áreas).

```dax
Pct do Mes por Area =
    DIVIDE ( [Executado Area Mes Ref], [Consumo Mes Ref Contrato] )
```

#### Rank Area Mes Ref

Posição da área por valor executado no mês de referência (1 = maior), entre as áreas de p_area; respeita a TAG. Vazio se a área não tem fechamento no mês.

```dax
Rank Area Mes Ref =
    IF (
        ISBLANK ( [Executado Area Mes Ref] ),
        BLANK (),
        RANKX ( ALL ( p_area ), [Executado Area Mes Ref], , DESC, SKIP )
    )
```

#### Flag Area Selecionada

Destaque das barras por área: 1 = área escolhida no segmentador de área (d_area[AreaRotulo] ou d_area[Area]), 0 = demais (esmaecer); vazio sem filtro de área. Use com o eixo p_area[AreaRotulo] (ou p_area[Area]) e com o segmentador de área filtrando o visual de barras.

```dax
Flag Area Selecionada =
    VAR Linha = SELECTEDVALUE ( p_area[Area] )
    VAR FiltroArea = ISFILTERED ( d_area[Area] ) || ISFILTERED ( d_area[AreaRotulo] )
    RETURN
        IF ( ISBLANK ( Linha ) || NOT FiltroArea, BLANK (), IF ( Linha IN VALUES ( d_area[Area] ), 1, 0 ) )
```

#### Tag Area Selecionada

Etiqueta dos cartões 2 a 4: área e/ou TAG filtradas (ex.: Asset Integrity · TAG EQ-353-PIN-01); vazio sem filtro. Igual a [Rotulo Recorte].

```dax
Tag Area Selecionada =
    [Rotulo Recorte]
```

#### Rotulo Area Filtrada

Área filtrada no segmentador, pelo rótulo de exibição (d_area[AreaRotulo], ex.: Asset Integrity), ou "várias áreas"; vazio sem filtro de área. Vale com o segmentador em d_area[AreaRotulo] ou d_area[Area].

```dax
Rotulo Area Filtrada =
    VAR FiltroArea = ISFILTERED ( d_area[Area] ) || ISFILTERED ( d_area[AreaRotulo] )
    VAR Sel = VALUES ( d_area[AreaRotulo] )
    VAR AreaFato = SELECTEDVALUE ( f_os_fechamento[Area] )
    RETURN
        SWITCH (
            TRUE (),
            FiltroArea, IF ( COUNTROWS ( Sel ) = 1, MAXX ( Sel, d_area[AreaRotulo] ), "várias áreas" ),
            ISFILTERED ( f_os_fechamento[Area] ), IF ( ISBLANK ( AreaFato ), "várias áreas", COALESCE ( LOOKUPVALUE ( d_area[AreaRotulo], d_area[Area], AreaFato ), AreaFato ) ),
            BLANK ()
        )
```

#### Rotulo Tag Filtrada

TAG filtrada no segmentador ("TAG x", ou "várias tags"); vazio sem filtro de TAG.

```dax
Rotulo Tag Filtrada =
    VAR Sel = FILTERS ( f_os_fechamento[Tag] )
    RETURN
        IF ( ISFILTERED ( f_os_fechamento[Tag] ), IF ( COUNTROWS ( Sel ) = 1, "TAG " & MAXX ( Sel, f_os_fechamento[Tag] ), "várias tags" ) )
```

#### Rotulo Recorte

Recorte ativo (área pelo rótulo de exibição e/ou TAG), ex.: Asset Integrity · TAG EQ-353-PIN-01; texto vazio sem filtro.

```dax
Rotulo Recorte =
    VAR A = [Rotulo Area Filtrada]
    VAR T = [Rotulo Tag Filtrada]
    RETURN
        A & IF ( NOT ISBLANK ( A ) && NOT ISBLANK ( T ), " · " ) & T
```

#### Rotulo Periodo

Período com fechamento dentro do filtro de período (todas as áreas e TAGs), ex.: Jan/2026 a Out/2026; um mês só = Out/2026. Constante dentro das colunas mensais (ALLSELECTED).

```dax
Rotulo Periodo =
    VAR Ini = CALCULATE ( MIN ( f_os_fechamento[DataFechamento] ), ALLSELECTED ( d_calendario ), REMOVEFILTERS ( d_area ), REMOVEFILTERS ( f_os_fechamento[Area] ), REMOVEFILTERS ( f_os_fechamento[Tag] ) )
    VAR Fim = CALCULATE ( MAX ( f_os_fechamento[DataFechamento] ), ALLSELECTED ( d_calendario ), REMOVEFILTERS ( d_area ), REMOVEFILTERS ( f_os_fechamento[Area] ), REMOVEFILTERS ( f_os_fechamento[Tag] ) )
    VAR RotIni = MID ( "JanFevMarAbrMaiJunJulAgoSetOutNovDez", ( MONTH ( Ini ) - 1 ) * 3 + 1, 3 ) & "/" & YEAR ( Ini )
    VAR RotFim = MID ( "JanFevMarAbrMaiJunJulAgoSetOutNovDez", ( MONTH ( Fim ) - 1 ) * 3 + 1, 3 ) & "/" & YEAR ( Fim )
    RETURN
        IF ( ISBLANK ( Ini ), "sem fechamentos no período", IF ( RotIni = RotFim, RotIni, RotIni & " a " & RotFim ) )
```

#### Tag KPI Consumo vs Media

Etiqueta do cartão 1: indica que o cartão ignora os filtros de área e TAG.

```dax
Tag KPI Consumo vs Media =
    VAR TemArea = NOT ISBLANK ( [Rotulo Area Filtrada] )
    VAR TemTag = NOT ISBLANK ( [Rotulo Tag Filtrada] )
    RETURN
        SWITCH ( TRUE (), TemArea && TemTag, "todas as áreas e tags", TemArea, "todas as áreas", TemTag, "todas as tags", "" )
```

#### Frase Resumo

Frase-resumo do topo: sem recorte, consumo do mês de referência e área que mais concentra (pelo rótulo, ex.: Asset Integrity); com área e/ou TAG, valor do recorte e % do consumo do mês.

```dax
Frase Resumo =
    VAR Rot = [Rotulo Mes Referencia]
    VAR Cont = [Consumo Mes Ref Contrato]
    VAR Atual = [Executado Mes Ref]
    VAR Recorte = [Rotulo Recorte]
    VAR Areas = FILTER ( ADDCOLUMNS ( ALL ( p_area ), "@v", [Executado Area Mes Ref] ), NOT ISBLANK ( [@v] ) )
    VAR Maior = TOPN ( 1, Areas, [@v], DESC, p_area[Area], ASC )
    VAR NomeMaior = MAXX ( Maior, p_area[AreaRotulo] )
    VAR ValorMaior = MAXX ( Maior, [@v] )
    VAR Share = DIVIDE ( Atual, Cont )
    VAR TxtShare = IF ( Share > 0 && Share < 0.005, "<1%", FORMAT ( Share, "0%", "pt-BR" ) )
    VAR ValorAtual = COALESCE ( Atual, 0 )
    RETURN
        IF (
            ISBLANK ( Cont ),
            Rot & ": sem fechamentos no mês de referência.",
            IF (
                Recorte <> "",
                Rot & " · " & Recorte & ": " & IF ( ABS ( ValorAtual ) >= 1000000, "R$ " & FORMAT ( ValorAtual / 1000000, "#,##0.00", "pt-BR" ) & " mi",
        IF ( ABS ( ValorAtual ) >= 1000, "R$ " & FORMAT ( ValorAtual / 1000, "#,##0", "pt-BR" ) & " mil",
            "R$ " & FORMAT ( ValorAtual, "#,##0", "pt-BR" ) ) ) & ", " & TxtShare & " do consumo do mês.",
                Rot & ": consumo de " & IF ( ABS ( Cont ) >= 1000000, "R$ " & FORMAT ( Cont / 1000000, "#,##0.00", "pt-BR" ) & " mi",
        IF ( ABS ( Cont ) >= 1000, "R$ " & FORMAT ( Cont / 1000, "#,##0", "pt-BR" ) & " mil",
            "R$ " & FORMAT ( Cont, "#,##0", "pt-BR" ) ) ) & "; " & NomeMaior & " concentra " & FORMAT ( DIVIDE ( ValorMaior, Cont ), "0%", "pt-BR" ) & " do mês."
            )
        )
```

#### KPI1 Valor

Cartão 1 (valor grande): desvio do consumo do mês de referência vs média mensal, com seta. Ex.: ▼ R$ 31 mil.

```dax
KPI1 Valor =
    VAR D = [Desvio vs Media Mes Ref]
    RETURN
        IF ( ISBLANK ( D ), "—", IF ( D >= 0, "▲ ", "▼ " ) & IF ( ABS ( ABS ( D ) ) >= 1000000, "R$ " & FORMAT ( ABS ( D ) / 1000000, "#,##0.00", "pt-BR" ) & " mi",
        IF ( ABS ( ABS ( D ) ) >= 1000, "R$ " & FORMAT ( ABS ( D ) / 1000, "#,##0", "pt-BR" ) & " mil",
            "R$ " & FORMAT ( ABS ( D ), "#,##0", "pt-BR" ) ) ) )
```

#### KPI1 Linha 1

Cartão 1, linha 1: executado do mês e média mensal do contrato.

```dax
KPI1 Linha 1 =
    VAR C = COALESCE ( [Consumo Mes Ref Contrato], 0 )
    VAR M = [Media Mensal Contrato]
    RETURN
        "Executado " & IF ( ABS ( C ) >= 1000000, "R$ " & FORMAT ( C / 1000000, "#,##0.00", "pt-BR" ) & " mi",
        IF ( ABS ( C ) >= 1000, "R$ " & FORMAT ( C / 1000, "#,##0", "pt-BR" ) & " mil",
            "R$ " & FORMAT ( C, "#,##0", "pt-BR" ) ) ) & " · média " & IF ( ABS ( M ) >= 1000000, "R$ " & FORMAT ( M / 1000000, "#,##0.00", "pt-BR" ) & " mi",
        IF ( ABS ( M ) >= 1000, "R$ " & FORMAT ( M / 1000, "#,##0", "pt-BR" ) & " mil",
            "R$ " & FORMAT ( M, "#,##0", "pt-BR" ) ) )
```

#### KPI1 Linha 2

Cartão 1, linha 2: % acima/abaixo da média mensal.

```dax
KPI1 Linha 2 =
    VAR P = [Pct da Media Mes Ref]
    RETURN
        IF ( ISBLANK ( P ), "", FORMAT ( ABS ( P - 1 ), "0.0%", "pt-BR" ) & IF ( P >= 1, " acima", " abaixo" ) & " da média mensal" )
```

#### KPI2 Valor

Cartão 2 (valor grande): valor executado do mês de referência, respeitando o filtro de área.

```dax
KPI2 Valor =
    VAR Atual = COALESCE ( [Executado Mes Ref], 0 )
    RETURN
        IF ( ABS ( Atual ) >= 1000000, "R$ " & FORMAT ( Atual / 1000000, "#,##0.00", "pt-BR" ) & " mi",
        IF ( ABS ( Atual ) >= 1000, "R$ " & FORMAT ( Atual / 1000, "#,##0", "pt-BR" ) & " mil",
            "R$ " & FORMAT ( Atual, "#,##0", "pt-BR" ) ) )
```

#### KPI2 Linha 1

Cartão 2, linha 1: valor do mês anterior (ou aviso de primeiro mês da base).

```dax
KPI2 Linha 1 =
    VAR Prev = COALESCE ( [Executado Mes Anterior], 0 )
    RETURN
        IF ( [Existe Mes Anterior], "mês anterior (" & MID ( "JanFevMarAbrMaiJunJulAgoSetOutNovDez", ( VALUE ( RIGHT ( [AnoMes Anterior], 2 ) ) - 1 ) * 3 + 1, 3 ) & "): " & IF ( ABS ( Prev ) >= 1000000, "R$ " & FORMAT ( Prev / 1000000, "#,##0.00", "pt-BR" ) & " mi",
        IF ( ABS ( Prev ) >= 1000, "R$ " & FORMAT ( Prev / 1000, "#,##0", "pt-BR" ) & " mil",
            "R$ " & FORMAT ( Prev, "#,##0", "pt-BR" ) ) ), "primeiro mês da base" )
```

#### KPI2 Linha 2

Cartão 2, linha 2: variação absoluta e % contra o mês anterior, em texto com seta (sem cor de alerta: não há meta).

```dax
KPI2 Linha 2 =
    VAR Atual = COALESCE ( [Executado Mes Ref], 0 )
    VAR Prev = COALESCE ( [Executado Mes Anterior], 0 )
    RETURN
        IF ( NOT [Existe Mes Anterior], "",
            IF ( Prev = 0, "sem consumo do mês anterior para comparar",
            IF ( Atual >= Prev, "▲ ", "▼ " ) & IF ( ABS ( ABS ( Atual - Prev ) ) >= 1000000, "R$ " & FORMAT ( ABS ( Atual - Prev ) / 1000000, "#,##0.00", "pt-BR" ) & " mi",
        IF ( ABS ( ABS ( Atual - Prev ) ) >= 1000, "R$ " & FORMAT ( ABS ( Atual - Prev ) / 1000, "#,##0", "pt-BR" ) & " mil",
            "R$ " & FORMAT ( ABS ( Atual - Prev ), "#,##0", "pt-BR" ) ) ) & " · " & FORMAT ( ABS ( DIVIDE ( Atual - Prev, Prev ) ), "0.0%", "pt-BR" ) & IF ( Atual >= Prev, " acima ", " abaixo " ) & "do mês anterior" ) )
```

#### KPI3 Valor

Cartão 3 (valor grande): m² executados do mês de referência, respeitando o filtro de área.

```dax
KPI3 Valor =
    VAR Atual = COALESCE ( [Metragem Mes Ref], 0 )
    RETURN
        FORMAT ( Atual, "#,##0", "pt-BR" ) & " m²"
```

#### KPI3 Linha 1

Cartão 3, linha 1: valor do mês anterior (ou aviso de primeiro mês da base).

```dax
KPI3 Linha 1 =
    VAR Prev = COALESCE ( [Metragem Mes Anterior], 0 )
    RETURN
        IF ( [Existe Mes Anterior], "mês anterior (" & MID ( "JanFevMarAbrMaiJunJulAgoSetOutNovDez", ( VALUE ( RIGHT ( [AnoMes Anterior], 2 ) ) - 1 ) * 3 + 1, 3 ) & "): " & FORMAT ( Prev, "#,##0", "pt-BR" ) & " m²", "primeiro mês da base" )
```

#### KPI3 Linha 2

Cartão 3, linha 2: variação absoluta e % contra o mês anterior, em texto com seta (sem cor de alerta: não há meta).

```dax
KPI3 Linha 2 =
    VAR Atual = COALESCE ( [Metragem Mes Ref], 0 )
    VAR Prev = COALESCE ( [Metragem Mes Anterior], 0 )
    RETURN
        IF ( NOT [Existe Mes Anterior], "",
            IF ( Prev = 0, "sem consumo do mês anterior para comparar",
            IF ( Atual >= Prev, "▲ ", "▼ " ) & FORMAT ( ABS ( Atual - Prev ), "#,##0", "pt-BR" ) & " m²" & " · " & FORMAT ( ABS ( DIVIDE ( Atual - Prev, Prev ) ), "0.0%", "pt-BR" ) & IF ( Atual >= Prev, " acima ", " abaixo " ) & "do mês anterior" ) )
```

#### KPI4 Valor

Cartão 4 (valor grande): custo por m² do mês de referência, respeitando o filtro de área.

```dax
KPI4 Valor =
    VAR C = [Custo m2 Mes Ref]
    RETURN
        IF ( ISBLANK ( C ) || [Metragem Mes Ref] = 0, "—", "R$ " & FORMAT ( C, "#,##0.00", "pt-BR" ) )
```

#### KPI4 Linha 1

Cartão 4, linha 1: custo por m² do mês anterior (ou aviso).

```dax
KPI4 Linha 1 =
    VAR Q = COALESCE ( [Metragem Mes Anterior], 0 )
    VAR C = [Custo m2 Mes Anterior]
    RETURN
        IF ( [Existe Mes Anterior] && Q > 0, "mês anterior (" & MID ( "JanFevMarAbrMaiJunJulAgoSetOutNovDez", ( VALUE ( RIGHT ( [AnoMes Anterior], 2 ) ) - 1 ) * 3 + 1, 3 ) & "): " & "R$ " & FORMAT ( C, "#,##0.00", "pt-BR" ), "sem mês anterior com m²" )
```

#### KPI4 Linha 2

Cartão 4, linha 2: variação do custo por m² contra o mês anterior, em texto com seta.

```dax
KPI4 Linha 2 =
    VAR QAtual = COALESCE ( [Metragem Mes Ref], 0 )
    VAR QPrev = COALESCE ( [Metragem Mes Anterior], 0 )
    VAR Atual = [Custo m2 Mes Ref]
    VAR Prev = [Custo m2 Mes Anterior]
    RETURN
        IF ( NOT [Existe Mes Anterior] || QPrev = 0 || QAtual = 0, "",
            IF ( Prev = 0, "sem consumo do mês anterior para comparar",
            IF ( Atual >= Prev, "▲ ", "▼ " ) & "R$ " & FORMAT ( ABS ( Atual - Prev ), "#,##0.00", "pt-BR" ) & " · " & FORMAT ( ABS ( DIVIDE ( Atual - Prev, Prev ) ), "0.0%", "pt-BR" ) & IF ( Atual >= Prev, " acima ", " abaixo " ) & "do mês anterior" ) )
```

#### Titulo Grafico Mes

Subtítulo do gráfico de colunas: período com fechamento e, com área/TAG filtrada, a explicação coluna cheia × contorno.

```dax
Titulo Grafico Mes =
    VAR Recorte = [Rotulo Recorte]
    RETURN
        "R$ mi · " & [Rotulo Periodo]
            & IF ( Recorte <> "", " · coluna cheia = " & Recorte & ", contorno = total do mês", "" )
```

#### Titulo Grafico Area

Título do gráfico de barras por área (mês de referência; com TAG filtrada, acrescenta a TAG).

```dax
Titulo Grafico Area =
    VAR T = [Rotulo Tag Filtrada]
    RETURN
        "Consumo por área em " & [Rotulo Mes Referencia] & IF ( NOT ISBLANK ( T ), " · " & T, "" )
```

#### Titulo Tabela

Título da tabela de todas as linhas de fechamento: período (ou mês clicado) e recorte de área/TAG.

```dax
Titulo Tabela =
    VAR Recorte = [Rotulo Recorte]
    RETURN
        "Fechamentos de " & [Rotulo Periodo] & IF ( Recorte <> "", " · " & Recorte, "" )
```

#### Subtitulo Tabela

Quantidade de linhas da tabela de fechamentos (respeita período, área e TAG), ex.: 646 fechamentos.

```dax
Subtitulo Tabela =
    VAR N = COALESCE ( [Fechamentos de OS], 0 )
    RETURN
        FORMAT ( N, "#,##0", "pt-BR" ) & IF ( N = 1, " fechamento", " fechamentos" )
```

#### Texto Rodape Dados

Primeira linha do rodapé: último mês com fechamento na planilha.

```dax
Texto Rodape Dados =
    "Dados até " & [Rotulo Ultimo Mes] & " (último fechamento na planilha) · fonte: Consumo Pintura.xlsx (SharePoint, pasta Pintura)"
```
