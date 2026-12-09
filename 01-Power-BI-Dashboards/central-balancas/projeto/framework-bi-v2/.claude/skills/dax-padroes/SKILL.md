---
name: dax-padroes
description: Padrões de DAX testados neste framework — data de referência parametrizada, situação de prazo, medidas por linha guardadas, REMOVEFILTERS por coluna (tabela expandida), KEEPFILTERS, ISFILTERED, tabelas desconectadas para cartões clicáveis e parâmetros, capacidade × demanda e medidas de aviso/conferência. Usar ao escrever, revisar ou otimizar medidas DAX.
---

# DAX — padrões e armadilhas

## 1. Princípios
- Medida antes de coluna calculada; uma métrica = uma medida (catálogo).
- `VAR` para tudo que é usado duas vezes; `RETURN` legível.
- Toda medida de negócio tem descrição (`///`) dizendo regra e unidade.
- Nunca usar `TODAY()` espalhado: uma medida `[Data de Referência]` = valor do parâmetro ou hoje. Isso permite reproduzir uma referência de validação ("como estava em 15/10").

```dax
Data de Referência =
VAR Sel = SELECTEDVALUE ( Param_Data_Referencia[Data] )
RETURN COALESCE ( Sel, TODAY () )
```

## 2. Situação do prazo (por ativo)
```dax
Situação do Prazo =
VAR Ref = [Data de Referência]
VAR Prox = [Próxima Calibração]
RETURN
    SWITCH ( TRUE (),
        ISBLANK ( Prox ), "Sem data",
        Prox < Ref, "Vencida",
        Prox <= Ref + 30, "Até 30 dias",
        "Em dia" )
```
Contagens por situação: `COUNTROWS ( FILTER ( VALUES ( Dim[Chave] ), [Situação do Prazo] = "Vencida" ) )` — iterar a **dimensão**, não a fato.

## 3. Filtros — armadilhas pagas
- **`REMOVEFILTERS ( Fato )` remove também os filtros das dimensões ligadas N:1** (a fato "expandida" inclui as colunas delas). Para ignorar só semana/data da fato, remova **as colunas** da fato: `REMOVEFILTERS ( Fato[Semana], Fato[Data] )`.
- `ALLEXCEPT` tem o mesmo efeito colateral; prefira `REMOVEFILTERS` de colunas.
- `KEEPFILTERS` quando o filtro da medida deve **intersectar** a seleção do usuário (ex.: prazo dentro de um período escolhido), não substituí-la.
- `ISFILTERED ( T[Col] )` vale verdadeiro em **toda linha** se `T[Col]` estiver no próprio visual. Coluna usada para "há seleção?" não pode estar na consulta do visual.

## 4. Medidas por linha (listas Deneb/tabela)
Constantes (capacidade, técnicos, fim do horizonte) sem guarda **multiplicam as linhas** do visual. Guardar pela medida principal:
```dax
Técnicos (Linha) = IF ( NOT ISBLANK ( [HH Previsto] ), [Técnicos] )
```

## 5. Tabelas desconectadas
- **Cartões clicáveis** que filtram a página: tabela `Situacao_Prazo` (Vencida, Esta semana…) sem relação; medida `[Filtro Situação] = IF ( ISFILTERED(Situacao_Prazo[Situacao]), IF ( [Situação do Prazo] IN VALUES(Situacao_Prazo[Situacao]), 1 ), 1 )` usada como filtro de visual = 1.
- **Parâmetros numéricos** (técnicos, horas): `GENERATESERIES` + `SELECTEDVALUE ( …, padrão )`; segmentador de valor único.
- **Período independente** (`Param_Periodo`): datas próprias, sem relação; medidas `[Início da Análise]`/`[Fim da Análise]` leem MIN/MAX.

## 6. Capacidade × demanda (padrão)
`Capacidade por Semana = Técnicos × (Horas seg–sex × 5 + Horas sábado)`; `Folga = Capacidade − Demanda`; `Semanas Acima = COUNTROWS ( FILTER ( VALUES(Semana), [Demanda] > [Capacidade] ) )`. Atrasadas = estoque, contam **uma vez** fora das semanas.

## 7. Medidas de aviso e conferência
Uma medida-texto `[Aviso]` concatena problemas de dados ("N atividades sem ativo", "coluna X ausente") e fica **vazia** quando está tudo certo — visível no relatório, não para a atualização. Medidas de conferência usam `REMOVEFILTERS()` e ficam na pasta "… - Conferência".

## 8. Performance
- Evitar `FILTER ( Fato, … )` sobre a tabela inteira — filtrar colunas (`Fato[Col] = x` como argumento de `CALCULATE`).
- `LOOKUPVALUE`/`REMOVEFILTERS` em medida chamada por linha de lista grande = custo × linhas: materializar no M ou numa coluna.
- `DIVIDE` em vez de `/`; `SELECTEDVALUE` em vez de `IF(HASONEVALUE…)`.
- Antes/depois medido no Performance Analyzer (squad `performance-*`).
