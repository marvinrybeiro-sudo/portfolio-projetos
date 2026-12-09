# Catálogo de Medidas — Dashboard Consumo Pintura

> Fase 3. Cada medida de negócio existe **uma única vez** (Artigo IV). Todas ficam numa tabela dedicada (ex.: `_Medidas`), em pastas de exibição por tema. Revalide os números quando a fonte ou o modelo mudar (`qualidade/referencia-validacao.md`).

## Como preencher cada medida

````
### {Nome da Medida}

```dax
{Nome da Medida} =
VAR ... 
RETURN ...
```

- **Descrição de negócio:** {o que significa, em palavras do usuário}
- **Dono/validador:** {quem confirmou a regra} — {data}
- **Usada em:** {páginas / visuais}
- **Pasta de exibição:** {tema}
- **Observações de performance:** {iteração? tamanho da tabela? guarda contra multiplicar linhas?}
````

## Exemplos de padrões (ilustrativos — adapte ou apague)

### Data de Referência

```dax
Data de Referência =
VAR DataSelecionada = SELECTEDVALUE(Param_Data_Referencia[Data])
RETURN
    COALESCE(DataSelecionada, TODAY())
```

- **Descrição de negócio:** data usada para classificar os prazos. Sem seleção é hoje; com uma data escolhida, todas as medidas de prazo usam essa data.
- **Observações de performance:** calculada uma vez por medida (`VAR`). Não deixar data selecionada em página publicada (o relatório "congelaria"). No serviço `TODAY()` é UTC — ver o plano de publicação.

### Total de itens vencidos

```dax
Itens Vencidos =
VAR DataReferencia = [Data de Referência]
RETURN
    CALCULATE(
        COUNTROWS(Fato_Itens),
        KEEPFILTERS(
            NOT ISBLANK(Fato_Itens[ProximaData])
                && Fato_Itens[ProximaData] < DataReferencia
        )
    )
```

- **Observações:** `KEEPFILTERS` preserva os filtros de página/segmentador em vez de substituí-los.

## Regras e limitações

- Medida constante (sem coluna de linha) usada numa lista **multiplica as linhas**: guarde-a com a medida de valor (ex.: `IF([Valor] > 0, [Constante])`).
- Tabela calculada com `TODAY()` só recalcula na atualização; medida recalcula a cada consulta.
- Coluna calculada que depende de dimensão ligada por relacionamento novo pode criar **dependência circular** — prefira medida com `LOOKUPVALUE`/`REMOVEFILTERS()`.

## Medidas do projeto

Tabela que guarda as medidas: `f_os_fechamento` (não há tabela `_Medidas`). Dono/validador: a confirmar com o usuário (Q7/Q8b). Fórmulas completas e uso por visual em `deneb/contrato-dados-visao-geral.md` (apêndice).

### 01 Indicadores / 02 Conferencia (existentes)
`Valor Total Informado`, `Valor Executado Informado`, `Metragem Informada`, `OS Distintas`, `Fechamentos de OS`, `Execucao Sobre Total`, `Saldo Aritmetico`, `Executado por m2 Informado` (= `Custo Executado por m²`, duplicada), `Media Mensal Contrato` (R$ 24 mi ÷ 60, fixa), conferência (`Valor dos Itens`, `Linhas de Itens`, `Fechamentos Conciliados`, `Fechamentos com Diferenca`, `Linhas com Area Divergente`, `Execucao Fora do Cabecalho`). Sem uso hoje: `Variacao Mensal Execucao`, `Periodo Comparacao Mensal`, HTML. `Valor Médio por WO` foi **removida** em 30/10/2026 (apontava para `[WOs Distintas]`, inexistente; autorizada pelo usuário); o equivalente que fica é `Custo Médio Executado por WO` (tabela `d_area`, executado ÷ WOs não vazias).

### 03 Visao Geral (30/10/2026; 48 medidas após os ajustes de 03/11/2026; Desktop ainda não validou)
- Mês de referência: `AnoMes Referencia` (último mês com fechamento no período, todas as áreas e TAGs; ou a coluna clicada), `Data Mes Referencia`, `Rotulo Mes Referencia`, `AnoMes Anterior`, `Existe Mes Anterior`, `Rotulo Ultimo Mes` (base), `Rotulo Periodo` (período com fechamento, `ALLSELECTED`).
- Mês de referência respeitando área e TAG (na linha de `p_area`, a área da linha): `Executado Mes Ref`, `Metragem Mes Ref`, `Fechamentos Mes Ref`, `Custo m2 Mes Ref`, `Executado Mes Anterior`, `Metragem Mes Anterior`, `Custo m2 Mes Anterior`.
- Contrato (ignora área e TAG): `Executado Todas Areas`, `Consumo Mes Ref Contrato`, `Desvio vs Media Mes Ref`, `Pct da Media Mes Ref`, `Pct da Media Mes`, `Texto Pct da Media`, `Flag Ultimo Mes` (último mês do período).
- Áreas (iteram `p_area`): `Executado Area Mes Ref` (= `Executado Mes Ref`), `Pct do Mes por Area`, `Rank Area Mes Ref` (`RANKX ( ALL ( p_area ) ...)`), `Flag Area Selecionada` (destaque). "Demais áreas" é somado pela spec Deneb.
- Recorte e textos (nome de área sempre por `d_area[AreaRotulo]` / `p_area[AreaRotulo]`, ex.: Asset Integrity): `Rotulo Area Filtrada`, `Rotulo Tag Filtrada`, `Rotulo Recorte`, `Tag Area Selecionada` (= recorte), `Tag KPI Consumo vs Media`, `Frase Resumo`, `KPI1..KPI4 Valor / Linha 1 / Linha 2`, `Titulo Grafico Mes`, `Titulo Grafico Area`, `Titulo Tabela`, `Subtitulo Tabela`, `Texto Rodape Dados`.
- Removidas: `Rotulo Primeiro Mes` (30/10/2026); `Flag Fechamento Mes Ref`, `Executado Demais Areas Mes Ref`, `Qtd Demais Areas Mes Ref`, `Texto Demais Areas` (03/11/2026, sem uso: grep em SemanticModel, Report, `deneb/`, `prototipos/`; pendência #14).
- 03/11/2026 (rótulo de área, D-4): `Executado Mes Ref`, `Metragem Mes Ref`, `Fechamentos Mes Ref` reconhecem a linha das barras com eixo `p_area[Area]` **ou** `p_area[AreaRotulo]` e fazem `REMOVEFILTERS ( d_area )` antes do `TREATAS` (sem isso, o segmentador em `d_area[AreaRotulo]` esconderia as demais áreas nas barras); `Flag Area Selecionada` e `Rotulo Area Filtrada` aceitam o segmentador em `d_area[Area]` ou `d_area[AreaRotulo]`; `Rotulo Area Filtrada` e `Frase Resumo` devolvem o rótulo; `Frase Resumo` com desempate fixo por `p_area[Area]`.
- Observação de performance: nenhuma iteração sobre a fato; `ADDCOLUMNS`/`TOPN`/`RANKX` só sobre as 16 áreas; `TREATAS` com 1 valor por linha das barras.
- 30/10/2026 (fix; medidas removidas em 03/11/2026): `Executado Demais Areas Mes Ref` e `Qtd Demais Areas Mes Ref` usavam `VAR TopN` (nome de função DAX) e não compilavam no Desktop; agora `VAR QtdTopo = 8`, com desempate `p_area[Area], ASC` no `TOPN` (exatamente 8 no topo, como o `row_number <= 8` do visual). Regra: nenhuma VAR com nome de função/palavra reservada DAX (`metodologia/licoes-tecnicas.md`).

## Validação manual

30/10/2026: out/2026 conferido na planilha local (R$ 369.450,86; 10.178,23 m²; R$ 36,30/m²; 78 fechamentos; −R$ 30.549,13 vs média = 7,6%). Detalhes em `qualidade/referencia-validacao.md` e `deneb/contrato-dados-visao-geral.md`. Conferência no Desktop: pendente.
