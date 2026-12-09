# Catálogo de Medidas — {{NOME_PROJETO}}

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

{inclua aqui, por pasta de exibição, cada medida no formato acima}

## Validação manual

{data, fonte independente, tabela esperado × obtido — detalhes em `qualidade/referencia-validacao.md`}
