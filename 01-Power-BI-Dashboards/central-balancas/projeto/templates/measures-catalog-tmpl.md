# Catálogo de Medidas — Central de Balanças

> Fase 3 — medidas implementadas e conferidas manualmente no PBIX em 15/10/2026. Como o desenvolvimento atual segue no PBIP e suas fontes SharePoint ainda precisam ser atualizadas e conferidas, revalidar esses resultados no PBIP antes de usá-los como baseline atual.
> Todas as medidas ficam na tabela dedicada `_Medidas`, organizadas nas pastas de exibição `Cadastro`, `Prazos - Balanças` e `Prazos - Pesos`.

## Cadastro

### Total de Balanças

```dax
Total de Balanças =
COUNTROWS(Fato_Balanca_Calibracao)
```

- **Descrição de negócio:** quantidade de registros de balanças no cadastro; inclui todas as linhas, pois `Status_calibracao` não identifica confiavelmente ativos e desativados.
- **Dono/validador:** Gestor da área de Calibração/Metrologia; regra e resultado conferidos pelo usuário no PBIX.
- **Usada em:** cartões de resumo e cálculo das categorias de prazo.
- **Pasta de exibição:** Cadastro.
- **Observações de performance:** contagem direta de linhas.

### Total de Pesos

```dax
Total de Pesos =
IF(
    ISFILTERED(Opcao_Pesos[Opcao]),
    COUNTROWS(Fato_Peso_Calibracao),
    CALCULATE(
        COUNTROWS(Fato_Peso_Calibracao),
        KEEPFILTERS(Fato_Peso_Calibracao[StatusCadastro] = "Ativo")
    )
)
```

- **Descrição de negócio:** quantidade de registros de pesos no contexto atual de filtros.
- **Dono/validador:** Gestor da área de Calibração/Metrologia; regra e resultado conferidos pelo usuário no PBIX.
- **Usada em:** cartões de resumo e cálculo das categorias de prazo.
- **Pasta de exibição:** Cadastro.
- **Observações de performance:** contagem direta de linhas. Para o padrão de ativos, usar um segmentador de `Fato_Peso_Calibracao[StatusCadastro]` com `Ativo` selecionado; permitir `Desativado` quando desejado.

## Prazos de Calibração

### Data de Referência

```dax
Data de Referência =
VAR DataSelecionada = SELECTEDVALUE(Param_Data_Referencia[Data])
RETURN
    COALESCE(DataSelecionada, TODAY())
```

- **Descrição de negócio:** data usada para classificar os prazos. Sem seleção, é hoje (`TODAY()`); com uma data escolhida em `Param_Data_Referencia[Data]`, todas as medidas de prazo passam a usar essa data.
- **Dono/validador:** Gestor da área de Calibração/Metrologia.
- **Usada em:** todas as medidas de prazo; segmentador de data de referência somente em página de QA/conferência.
- **Pasta de exibição:** Prazos.
- **Observações de performance:** calculada uma vez por medida (`VAR`), não por linha. Não deixar data selecionada em páginas publicadas, senão o relatório "congela" naquela data.

### Balanças Vencidas

```dax
Balanças Vencidas =
VAR DataReferencia = [Data de Referência]
RETURN
    CALCULATE(
        [Total de Balanças],
        KEEPFILTERS(
            NOT ISBLANK(Fato_Balanca_Calibracao[ProximaCalibracao])
                && Fato_Balanca_Calibracao[ProximaCalibracao] < DataReferencia
        )
    )
```

- **Descrição de negócio:** balanças cuja próxima calibração ocorreu antes de hoje.
- **Dono/validador:** Gestor da área de Calibração/Metrologia; regra e resultado conferidos pelo usuário no PBIX.
- **Usada em:** resumo de prazos.
- **Pasta de exibição:** Prazos.
- **Observações de performance:** filtra a fato de balanças (cerca de 62 registros na fonte inspecionada).

### Balanças Vencendo em Até 30 Dias

```dax
Balanças Vencendo em Até 30 Dias =
VAR DataReferencia = [Data de Referência]
RETURN
    CALCULATE(
        [Total de Balanças],
        KEEPFILTERS(
            Fato_Balanca_Calibracao[ProximaCalibracao] >= DataReferencia
                && Fato_Balanca_Calibracao[ProximaCalibracao] <= DataReferencia + 30
        )
    )
```

- **Descrição de negócio:** balanças com próxima calibração de hoje até hoje + 30 dias, inclusive.
- **Dono/validador:** Gestor da área de Calibração/Metrologia; regra e resultado conferidos pelo usuário no PBIX.
- **Usada em:** cartão de próximas calibrações e resumo de prazos.
- **Pasta de exibição:** Prazos.
- **Observações de performance:** usa a mesma categoria de prazo aprovada no Discovery.

### Balanças em Dia

```dax
Balanças em Dia =
VAR DataReferencia = [Data de Referência]
RETURN
    CALCULATE(
        [Total de Balanças],
        KEEPFILTERS(Fato_Balanca_Calibracao[ProximaCalibracao] > DataReferencia + 30)
    )
```

- **Descrição de negócio:** balanças com próxima calibração posterior a hoje + 30 dias.
- **Dono/validador:** Gestor da área de Calibração/Metrologia; regra e resultado conferidos pelo usuário no PBIX.
- **Usada em:** resumo de prazos.
- **Pasta de exibição:** Prazos.
- **Observações de performance:** filtra a fato de balanças.

### Balanças sem Data de Próxima Calibração

```dax
Balanças sem Data de Próxima Calibração =
CALCULATE(
    [Total de Balanças],
    KEEPFILTERS(ISBLANK(Fato_Balanca_Calibracao[ProximaCalibracao]))
)
```

- **Descrição de negócio:** balanças sem data de próxima calibração preenchida.
- **Dono/validador:** Gestor da área de Calibração/Metrologia; regra e resultado conferidos pelo usuário no PBIX.
- **Usada em:** resumo de prazos.
- **Pasta de exibição:** Prazos.
- **Observações de performance:** filtra a fato de balanças.

### Pesos Vencidos

```dax
Pesos Vencidos =
VAR DataReferencia = [Data de Referência]
RETURN
    CALCULATE(
        [Total de Pesos],
        KEEPFILTERS(
            NOT ISBLANK(Fato_Peso_Calibracao[ProximaCalibracao])
                && Fato_Peso_Calibracao[ProximaCalibracao] < DataReferencia
        )
    )
```

- **Descrição de negócio:** pesos cuja próxima calibração ocorreu antes de hoje.
- **Dono/validador:** Gestor da área de Calibração/Metrologia; regra e resultado conferidos pelo usuário no PBIX.
- **Usada em:** resumo de prazos.
- **Pasta de exibição:** Prazos.
- **Observações de performance:** respeita filtros de área, vínculo e situação do cadastro.

### Pesos Vencendo em Até 30 Dias

```dax
Pesos Vencendo em Até 30 Dias =
VAR DataReferencia = [Data de Referência]
RETURN
    CALCULATE(
        [Total de Pesos],
        KEEPFILTERS(
            Fato_Peso_Calibracao[ProximaCalibracao] >= DataReferencia
                && Fato_Peso_Calibracao[ProximaCalibracao] <= DataReferencia + 30
        )
    )
```

- **Descrição de negócio:** pesos com próxima calibração de hoje até hoje + 30 dias, inclusive.
- **Dono/validador:** Gestor da área de Calibração/Metrologia; regra e resultado conferidos pelo usuário no PBIX.
- **Usada em:** cartão de próximas calibrações e resumo de prazos.
- **Pasta de exibição:** Prazos.
- **Observações de performance:** respeita filtros de área, vínculo e situação do cadastro.

### Pesos em Dia

```dax
Pesos em Dia =
VAR DataReferencia = [Data de Referência]
RETURN
    CALCULATE(
        [Total de Pesos],
        KEEPFILTERS(Fato_Peso_Calibracao[ProximaCalibracao] > DataReferencia + 30)
    )
```

- **Descrição de negócio:** pesos com próxima calibração posterior a hoje + 30 dias.
- **Dono/validador:** Gestor da área de Calibração/Metrologia; regra e resultado conferidos pelo usuário no PBIX.
- **Usada em:** resumo de prazos.
- **Pasta de exibição:** Prazos.
- **Observações de performance:** respeita filtros de área, vínculo e situação do cadastro.

### Pesos sem Data de Próxima Calibração

```dax
Pesos sem Data de Próxima Calibração =
CALCULATE(
    [Total de Pesos],
    KEEPFILTERS(ISBLANK(Fato_Peso_Calibracao[ProximaCalibracao]))
)
```

- **Descrição de negócio:** pesos sem data de próxima calibração preenchida.
- **Dono/validador:** Gestor da área de Calibração/Metrologia; regra e resultado conferidos pelo usuário no PBIX.
- **Usada em:** resumo de prazos.
- **Pasta de exibição:** Prazos.
- **Observações de performance:** respeita filtros de área, vínculo e situação do cadastro.

## Árvore e listas (19/10/2026)

Medidas por ativo usadas pelos visuais Deneb da `Visão Operacional` (árvore e próximas calibrações). Pasta de exibição: Árvore e listas.

### Ativos

```dax
Ativos =
[Total de Balanças] + [Total de Pesos]
```

- **Descrição:** Balanças + pesos no contexto; vazio quando nenhum ativo passa pelos filtros. Faz cada linha da árvore/lista sumir quando o ativo é filtrado (ex.: peso desativado).

### Próxima Calibração

```dax
Próxima Calibração =
VAR ProximaBalanca = MIN(Fato_Balanca_Calibracao[ProximaCalibracao])
VAR ProximaPeso = MIN(Fato_Peso_Calibracao[ProximaCalibracao])
RETURN
    IF(
        ISBLANK(ProximaBalanca),
        ProximaPeso,
        IF(ISBLANK(ProximaPeso), ProximaBalanca, MIN(ProximaBalanca, ProximaPeso))
    )
```

- **Descrição:** Menor próxima calibração entre balanças e pesos do contexto; numa linha de ativo, a do próprio ativo.

### Próxima Calibração Texto

```dax
Próxima Calibração Texto =
VAR Proxima = [Próxima Calibração]
RETURN
    IF(NOT ISBLANK(Proxima), FORMAT(Proxima, "dd/mm/yyyy"))
```

- **Descrição:** A mesma data como texto `dd/mm/aaaa`, para exibição nos visuais Deneb sem depender de fuso/locale do navegador.

### Dias até a Calibração

```dax
Dias até a Calibração =
VAR Proxima = [Próxima Calibração]
RETURN
    IF(NOT ISBLANK(Proxima), INT(Proxima - [Data de Referência]))
```

- **Descrição:** Dias entre a data de referência e a próxima calibração (negativo = vencida). Usada na lista de próximas calibrações.

### Situação do Prazo

```dax
Situação do Prazo =
VAR Dias = [Dias até a Calibração]
RETURN
    SWITCH(
        TRUE(),
        ISBLANK([Ativos]), BLANK(),
        ISBLANK(Dias), "Sem data",
        Dias < 0, "Vencida",
        Dias <= 30, "Até 30 dias",
        "Em dia"
    )
```

- **Descrição:** Classificação por ativo com a **mesma regra** das medidas de prazo (Vencida / Até 30 dias / Em dia / Sem data). Usada na árvore.

### Última Calibração

```dax
Última Calibração =
VAR UltimaBalanca = MAX(Fato_Balanca_Calibracao[UltimaCalibracao])
VAR UltimaPeso = MAX(Fato_Peso_Calibracao[UltimaCalibracao])
RETURN
    IF(
        ISBLANK(UltimaBalanca),
        UltimaPeso,
        IF(ISBLANK(UltimaPeso), UltimaBalanca, MAX(UltimaBalanca, UltimaPeso))
    )
```

- **Descrição:** última calibração registrada; numa linha de ativo, a do próprio ativo. `Última Calibração Texto` é a mesma data em `dd/mm/aaaa` para os visuais Deneb (lista e dica da árvore).

## Interação por situação (19/10/2026)

Os 4 cartões são um único visual Deneb sobre a tabela desconectada `Situacao_Prazo` (Vencida, Até 30 dias, Em dia, Esta semana — o cartão "Sem data" foi trocado por "Esta semana" em 19/10/2026 porque toda calibração tem ciclo; a categoria "Sem data" continua existindo nas medidas como exceção). Clicar num cartão filtra essa tabela; as medidas abaixo leem a escolha (`VALUES(Situacao_Prazo[Situacao])`; sem escolha = todas) e reaproveitam as medidas de prazo existentes. Não há horizonte fixo: agenda e lista mostram tudo a partir da data de referência, com os atrasos separados.

### Fim da Semana de Referência

```dax
Fim da Semana de Referência =
VAR DataReferencia = [Data de Referência]
RETURN
    DataReferencia + 7 - WEEKDAY(DataReferencia, 2)
```

### Balanças a Calibrar Nesta Semana

```dax
Balanças a Calibrar Nesta Semana =
VAR DataReferencia = [Data de Referência]
VAR FimSemana = [Fim da Semana de Referência]
RETURN
    CALCULATE(
        [Total de Balanças],
        KEEPFILTERS(
            Fato_Balanca_Calibracao[ProximaCalibracao] >= DataReferencia
                && Fato_Balanca_Calibracao[ProximaCalibracao] <= FimSemana
        )
    )
```

- `Pesos a Calibrar Nesta Semana` segue a mesma regra sobre `Fato_Peso_Calibracao`. "Esta semana" = da data de referência até o domingo; é um subconjunto de "Até 30 dias" (os atrasados da semana ficam em "Vencidas").

### Balanças na Situação

```dax
Balanças na Situação =
VAR Situacao = SELECTEDVALUE(Situacao_Prazo[Situacao])
VAR Valor =
    SWITCH(
        Situacao,
        "Vencida", [Balanças Vencidas],
        "Até 30 dias", [Balanças Vencendo em Até 30 Dias],
        "Em dia", [Balanças em Dia],
        "Esta semana", [Balanças a Calibrar Nesta Semana]
    )
RETURN
    COALESCE(Valor, 0)
```

### Pesos na Situação

```dax
Pesos na Situação =
VAR Situacao = SELECTEDVALUE(Situacao_Prazo[Situacao])
VAR Valor =
    SWITCH(
        Situacao,
        "Vencida", [Pesos Vencidos],
        "Até 30 dias", [Pesos Vencendo em Até 30 Dias],
        "Em dia", [Pesos em Dia],
        "Esta semana", [Pesos a Calibrar Nesta Semana]
    )
RETURN
    COALESCE(Valor, 0)
```

### Ativos no Filtro de Situação

```dax
Ativos no Filtro de Situação =
VAR Escolhidas = VALUES(Situacao_Prazo[Situacao])
VAR Situacao = [Situação do Prazo]
VAR Dias = [Dias até a Calibração]
VAR DiasAteDomingo = INT([Fim da Semana de Referência] - [Data de Referência])
VAR Passa =
    NOT ISFILTERED(Situacao_Prazo[Situacao])
        || Situacao IN Escolhidas
        || ("Esta semana" IN Escolhidas && NOT ISBLANK(Dias) && Dias >= 0 && Dias <= DiasAteDomingo)
RETURN
    IF(Passa, [Ativos])
```

### Balanças na Agenda

```dax
Balanças na Agenda =
VAR Escolhidas = VALUES(Situacao_Prazo[Situacao])
VAR SoEstaSemana = ISFILTERED(Situacao_Prazo[Situacao]) && "Esta semana" IN Escolhidas && NOT ("Até 30 dias" IN Escolhidas)
RETURN
    IF(
        SoEstaSemana,
        [Balanças a Calibrar Nesta Semana],
        IF("Até 30 dias" IN Escolhidas, [Balanças Vencendo em Até 30 Dias])
            + IF("Em dia" IN Escolhidas, [Balanças em Dia])
    )
```

### Pesos na Agenda

```dax
Pesos na Agenda =
VAR Escolhidas = VALUES(Situacao_Prazo[Situacao])
VAR SoEstaSemana = ISFILTERED(Situacao_Prazo[Situacao]) && "Esta semana" IN Escolhidas && NOT ("Até 30 dias" IN Escolhidas)
RETURN
    IF(
        SoEstaSemana,
        [Pesos a Calibrar Nesta Semana],
        IF("Até 30 dias" IN Escolhidas, [Pesos Vencendo em Até 30 Dias])
            + IF("Em dia" IN Escolhidas, [Pesos em Dia])
    )
```

### Balanças Atrasadas na Agenda

```dax
Balanças Atrasadas na Agenda =
IF("Vencida" IN VALUES(Situacao_Prazo[Situacao]), [Balanças Vencidas])
```

### Pesos Atrasados na Agenda

```dax
Pesos Atrasados na Agenda =
IF("Vencida" IN VALUES(Situacao_Prazo[Situacao]), [Pesos Vencidos])
```

### Rotas na Agenda (01/12/2026)

Rotas distintas (`Hierarquia_Ativos[Rota]`) dos pesos contados em `[Pesos na Agenda]` no contexto (na agenda, a semana da validade do certificado). Mesma regra do cartão clicado e do cadastro (só ativos sem `Opcao_Pesos`). Vazio sem pesos; 0 = há pesos e nenhum tem rota. Uso: dica da agenda ("Pesos: 24 em 1 rota"). Referência 01/12/2026: 2026-S51 = 1.

```dax
Rotas na Agenda =
VAR Escolhidas = VALUES(Situacao_Prazo[Situacao])
VAR SoEstaSemana = ISFILTERED(Situacao_Prazo[Situacao]) && "Esta semana" IN Escolhidas && NOT ("Até 30 dias" IN Escolhidas)
VAR IncluiAte30 = "Até 30 dias" IN Escolhidas
VAR IncluiEmDia = "Em dia" IN Escolhidas
VAR SoAtivos = NOT ISFILTERED(Opcao_Pesos[Opcao])
VAR DataReferencia = [Data de Referência]
VAR Inicio = IF(SoEstaSemana || IncluiAte30, DataReferencia, DataReferencia + 31)
VAR Fim = SWITCH(TRUE(), SoEstaSemana, [Fim da Semana de Referência], IncluiEmDia, DATE(9999, 12, 31), DataReferencia + 30)
VAR Rotas =
    CALCULATETABLE(
        SUMMARIZE(Fato_Peso_Calibracao, Hierarquia_Ativos[Rota]),
        KEEPFILTERS(Fato_Peso_Calibracao[ValidadeCertificado] >= Inicio && Fato_Peso_Calibracao[ValidadeCertificado] <= Fim),
        KEEPFILTERS(FILTER(ALL(Fato_Peso_Calibracao[StatusCadastro]), NOT SoAtivos || Fato_Peso_Calibracao[StatusCadastro] = "Ativo"))
    )
VAR N = COUNTROWS(FILTER(Rotas, NOT ISBLANK(Hierarquia_Ativos[Rota])))
RETURN
    IF(SoEstaSemana || IncluiAte30 || IncluiEmDia, IF(NOT ISBLANK(N), N, IF(NOT ISBLANK([Pesos na Agenda]), 0)))
```

### Rotas Atrasadas na Agenda (01/12/2026)

Rotas distintas dos pesos vencidos, **sem** o filtro da semana (`ALLEXCEPT(Dim_Calendario, Dim_Calendario[Data])`: tira a semana da linha e mantém o segmentador de período). A coluna Atrasadas soma as semanas, e contagem distinta não se soma. Só devolve valor em linhas que já têm algo na agenda (senão todas as semanas do calendário entrariam no visual); 0 = nenhuma. Referência 01/12/2026: 0.

```dax
Rotas Atrasadas na Agenda =
VAR TemLinha =
    NOT ISBLANK([Balanças na Agenda]) || NOT ISBLANK([Pesos na Agenda])
        || NOT ISBLANK([Balanças Atrasadas na Agenda]) || NOT ISBLANK([Pesos Atrasados na Agenda])
VAR SoAtivos = NOT ISFILTERED(Opcao_Pesos[Opcao])
VAR DataReferencia = [Data de Referência]
VAR Rotas =
    CALCULATETABLE(
        SUMMARIZE(Fato_Peso_Calibracao, Hierarquia_Ativos[Rota]),
        ALLEXCEPT(Dim_Calendario, Dim_Calendario[Data]),
        KEEPFILTERS(NOT ISBLANK(Fato_Peso_Calibracao[ValidadeCertificado]) && Fato_Peso_Calibracao[ValidadeCertificado] < DataReferencia),
        KEEPFILTERS(FILTER(ALL(Fato_Peso_Calibracao[StatusCadastro]), NOT SoAtivos || Fato_Peso_Calibracao[StatusCadastro] = "Ativo"))
    )
RETURN
    IF("Vencida" IN VALUES(Situacao_Prazo[Situacao]) && TemLinha, COALESCE(COUNTROWS(FILTER(Rotas, NOT ISBLANK(Hierarquia_Ativos[Rota]))), 0))
```

## Vínculo dos pesos (01/12/2026; pasta `Vínculo dos pesos`)

Aviso dos pesos sem balança na Visão Operacional. Contam os pesos ativos com `StatusVinculo` = "Não vinculado" (Parent Asset vazio ou sem balança única no BI, e nenhuma balança citada em OBSERVAÇÕES); ficam no nó "Pesos não vinculados" da área. Os compartilhados ("Indicado nas observações") **não** contam. Respeitam Diretoria, Área e TAG. Referência (cópia local, 01/12/2026): **13**, todos LINGOTAMENTO. `[Aviso da Simulação]` não mudou.

### Pesos Sem Balança

```dax
Pesos Sem Balança =
CALCULATE([Total de Pesos], KEEPFILTERS(Fato_Peso_Calibracao[StatusVinculo] = "Não vinculado"))
```

### TAGs de Pesos Sem Balança

Lista para a dica, em ordem alfabética, separada por vírgula.

```dax
TAGs de Pesos Sem Balança =
VAR SoAtivos = NOT ISFILTERED(Opcao_Pesos[Opcao])
RETURN
    CALCULATE(
        CONCATENATEX(VALUES(Fato_Peso_Calibracao[Tag]), Fato_Peso_Calibracao[Tag], ", ", Fato_Peso_Calibracao[Tag], ASC),
        KEEPFILTERS(Fato_Peso_Calibracao[StatusVinculo] = "Não vinculado"),
        KEEPFILTERS(FILTER(ALL(Fato_Peso_Calibracao[StatusCadastro]), NOT SoAtivos || Fato_Peso_Calibracao[StatusCadastro] = "Ativo"))
    )
```

### Aviso de Pesos Sem Balança

"13 pesos sem balança vinculada — corrigir o Parent Asset no eAM" (singular com 1); vazio quando 0.

```dax
Aviso de Pesos Sem Balança =
VAR N = [Pesos Sem Balança]
RETURN
    IF(
        N > 0,
        FORMAT(N, "#,##0") & IF(N = 1, " peso sem balança vinculada", " pesos sem balança vinculada")
            & " — corrigir o Parent Asset no eAM"
    )
```

## Regras e Limitações da Implementação

- As quatro categorias são mutuamente exclusivas: vencida (`< referência`), vence em até 30 dias (`referência` a `referência + 30`, inclusive), em dia (`> referência + 30`) e sem data.
- Filtros de Diretoria/Área chegam às fatos por `Hierarquia_Ativos`: peso vinculado conta na área **da balança**; peso sem vínculo, na área cadastrada nele.
- Desde 19/10/2026, `[Total de Pesos]` conta **só pesos ativos** quando a caixa "Incluir desativados" (`Opcao_Pesos`) não está marcada, e ativos + desativados quando está. Assim o botão "Limpar filtros" (limpa todos os segmentadores) volta ao padrão de ativos. Referência: 329 sem marcar; 404 marcando.
- O campo `StatusCadastro` de balanças vem de `Status_calibracao` e contém valores `ATIVO`, `Inoperante, aguardando peça.` e vazios. Como não identifica com confiança o estado ativo/desativado do ativo, o total e as categorias de balanças incluem todas as linhas; não aplicar filtro de status para imitar o seletor de ativos.
- As medidas usam `[Data de Referência]` (hoje, salvo data escolhida em `Param_Data_Referencia`) e se atualizam quando o modelo/relatório recalcula. Desde 19/10/2026 os filtros usam `KEEPFILTERS` sobre a coluna `ProximaCalibracao` em vez de `FILTER` na tabela inteira (mesmo resultado, menos custo). Desde 19/10/2026 a lista e a agenda não têm horizonte fixo (decisão do usuário): mostram atrasos e todo o horizonte; o recorte é feito clicando nos cartões de situação.
- Não há medidas YTD ou comparação temporal no escopo aprovado; o uso da semana ISO é feito pelos campos da `Dim_Calendario`.

## Simulação do horizonte (21/10/2026; refeita sobre o eAM em 23/11/2026)

Pastas `Simulação`, `Simulação - Visão`, `Simulação - Capacidade`, `Simulação - Período` e `Simulação - Conferência` em `_Medidas`. Base: `Atividade_Ocorrencia` (grade da Quasar + WOs do eAM, consulta M), `Dim_Atividade_eAM` e `Fato_WO`; Diretoria/Área pelos filtros de `Dim_Area_Diretoria` → `Dim_Atividade_eAM[Area]` → `Atividade_Ocorrencia[Atividade]`. **A aba `ATIVIDADES` não é mais fonte.** Dono das definições: gestor de Calibração/Metrologia (usuário). Sem passado.

**Visão (Ideal × Planejado):** `Param_Visao` (desconectada). As medidas de horizonte filtram `Atividade_Ocorrencia[Visao] IN {[Visão Selecionada], "Ambas"}`.

| Medida | Regra | Formato |
|---|---|---|
| Visão Selecionada | `SELECTEDVALUE(Param_Visao[Visao], "Planejado")` | texto |
| HH da Visão / Ocorrências da Visão | soma de HH / contagem das linhas da visão escolhida (base das medidas de horizonte) | #,##0.0 / #,##0 |
| Horizonte (Semanas) | `SELECTEDVALUE(Param_Horizonte[Semanas], 12)` | 0 |
| Fim do Horizonte | `[Data de Referência] + 7 × semanas − 1` | dd/mm/yyyy |
| HH no Horizonte | `[HH da Visão]` com `Data` entre `[Início do Futuro]` e `[Fim da Análise]`, `KEEPFILTERS` | #,##0.0 |
| Ocorrências no Horizonte | `[Ocorrências da Visão]` com o mesmo filtro | #,##0 |
| Atividades Atrasadas | linhas da visão com `Atrasavel` = 1 (pendente e [WO ou Ordem 0]) e `Data` antes da referência. **Planejado:** WO aberta vencida (Sched < referência) + grade "a lançar" com `Ordem` 0 vencida; **Ideal:** só a 1ª data da grade (`Ordem` 0) vencida. Nunca entra em `[HH no Horizonte]` | #,##0 |
| HH Atrasado | HH dessas linhas (alimenta HH Previsto, Saldo com Atrasadas e Atrasadas em Semanas) | #,##0.0 |
| HH Previsto | HH no horizonte + HH atrasado (linhas da lista) | #,##0.0 |
| HH Passado | **desligada**: `BLANK()` (sem passado nesta fonte); mantida para as specs | #,##0.0 |
| HH Lançado (WO) | HH com `Origem` = "WO" na janela, qualquer visão | #,##0.0 |
| HH a Lançar / Ocorrências a Lançar | grade da Quasar com data depois da cobertura por WO da atividade (maior de `max(Sched, data esperada do ciclo)`; `Origem` = "Simulada", `Visao` = "Ambas") na janela; **pendente de confirmação do usuário como parte do Planejado** | #,##0.0 / #,##0 |
| **HH da Grade** | HH da grade da Quasar (`Origem` = "Simulada") na janela, qualquer visão; denominador da cobertura (novo, 23/11/2026) | #,##0.0 |
| **Cobertura de WO** | `MIN(1, [HH Lançado (WO)] ÷ [HH da Grade])`, **travada em 100%** no resultado final (por semana ISO a trava vale em cada semana); vazia sem grade na janela, 0% com grade e sem WO. Hoje 12 sem. 89,7% (243,5 de 271,5 HH), 52 sem. 53,3% (780,5 de 1.463) (novo, 23/11/2026) | 0% |
| Pico de HH Semanal | `MAXX(VALUES(SemanaISOOrdem), [HH no Horizonte])` | #,##0.0 |
| HH Médio por Semana | HH no horizonte ÷ semanas | #,##0.0 |
| Dias até a Ocorrência | data da ocorrência − referência (negativo = atrasada); vazio fora do horizonte | 0 |
| Técnicos / Horas Seg-Sex / Horas Sábado | `SELECTEDVALUE` dos `Param_*` com padrões **1 / 7 / 0** (23/11/2026) | 0 / #,##0.0 |
| Capacidade por Semana (HH) | técnicos × (5 × horas seg–sex + horas sábado) = **35 HH** com os padrões; **nominal, sem feriados** (03/12/2026): só para conversões como `[Atrasadas em Semanas]` | #,##0.0 |
| Capacidade da Semana (HH) | capacidade dia a dia da semana ISO do contexto (1ª e última semana só com os dias da janela) **× fator do calendário EMPRESAX** (`Dim_Feriado`, 03/12/2026); sem semana no contexto, a do horizonte | #,##0.0 |
| Capacidade no Horizonte (HH) | capacidade dia a dia de `[Início do Futuro]` a `[Fim da Análise]` **× fator do calendário EMPRESAX** (03/12/2026) | #,##0.0 |
| **Folga até a Capacidade (HH)** | `[Capacidade da Semana (HH)] − [HH no Horizonte]` (positivo = folga; negativo = estouro). **Base da decisão do usuário sobre quais WOs editar no eAM** (23/11/2026) | +#,##0.0;-#,##0.0;0 |
| Saldo no Horizonte (HH) / Saldo com Atrasadas (HH) / Atrasadas em Semanas | capacidade − demanda; − HH atrasado; HH atrasado ÷ capacidade semanal | +#,##0.0;-#,##0.0;0 / #,##0.0 |
| Semanas Acima da Capacidade | semanas ISO da janela com HH da visão > capacidade da semana (com o calendário EMPRESAX desde 03/12/2026) | 0 |
| Início da Análise / Fim da Análise / Início do Futuro | `Param_Periodo` ou data de referência / fim do horizonte; o futuro começa em `MAX(referência, início)` | dd/mm/yyyy |
| Filtro de Semana Ativo; Técnicos, Horas Seg-Sex, Horas Sábado, Início da Análise e Fim da Análise `(Linha)` | auxiliares da lista (guardadas por `[HH Previsto]`) | — |

**Conferência (`Simulação - Conferência`; todas ignoram filtros, `REMOVEFILTERS()`):**

| Medida | Regra |
|---|---|
| Data da Extração eAM | `Generated Date` (ReportDetails) mais antigo entre a Quasar e as WOs; dd/mm/yyyy |
| Relatórios eAM com Datas Diferentes | 1 se a extração da Quasar e a das WOs diferem |
| Atividades com Diretoria Divergente / TAGs com Diretoria Divergente | sigla do código (RED/REF/POR/PAE → diretoria) ≠ Diretoria do modelo (área da balança, da rota ou REFINARIA no atendimento semanal; o semanal tem sigla REF e área REFINARIA, então não diverge); "TAG (código X, área Y)" |
| Atividades sem Balança | `TipoAtivo` = "Balança" com `ChaveAtivo` vazia (inclui balança com Manutenível = 0) |
| Atividades com Tipo Desconhecido | família de código diferente de SCAL, ROUT e BLDG |
| Atividades sem Próx. Serviço | sem Próxima Execução ou Intervalo: sem grade |
| Atividades com Último Serviço Estimado | `UltimoServicoOrigem` = "Estimado" (hoje 95) |
| Atividades sem WO | atividade sem WO não cancelada |
| WOs com Ativo Diferente da Atividade | `Asset Number` da WO ≠ Número do Ativo da atividade (WOs de outras atividades nem são carregadas) |
| WOs com HH Diferente | `Total Estimated Hours` ≠ HH da atividade |
| WOs Duplicadas na Mesma Data | pares atividade + `Sched Start` com mais de uma WO não cancelada |
| WOs Canceladas no Meio da Série | WO cancelada com data antes da última WO não cancelada da atividade (buraco no Planejado; só avisa) |
| WOs Abertas Atrasadas | WO aberta com `Sched Start` antes da referência (contam como atrasadas no Planejado). Hoje 0 |
| **WOs Reagendadas** / **TAGs com WO Reagendada** | WO `Aberta` cuja `Sched Start` não cai numa data da grade da própria atividade (`UltimoServico` + k × Intervalo, k ≥ 1; `Dif < Intervalo` ou `MOD(Dif, Intervalo) <> 0`); regra por data, sem `Cycle Id` (ver `data-model-tmpl.md`). Dica: "TAG (WO nº em dd/mm/aaaa; grade dd/mm/aaaa)". Hoje 0 (novo, 23/11/2026) |
| Rotas sem Atividade / Rotas sem Peso / Pesos sem Rota / Rotas com Mais de uma Área / Rotas com Datas Divergentes | como antes, agora sobre `Dim_Atividade_eAM` (rota = `Asset Route` dos pesos) |
| Balanças com Certificado Vencido / TAGs com Certificado Vencido / Balanças com Rota Desconhecida / Dias para o Certificado Sair | alerta de certificado mantido (lê `ValidadeCertificado` e `PrimeiraDataRota` da dimensão por `RELATED`), na visão escolhida |
| Aviso da Simulação | junta com " · " as conferências acima (item 12 = WOs reagendadas; os itens seguintes foram renumerados, a ordem de exibição é a mesma) e "coluna Manutenível ausente" / "coluna Rota dos pesos ausente"; vazio quando não há nada a avisar (hoje: ao menos "95 atividades com último serviço estimado") |

**Removidas em 23/11/2026** (dependiam da aba `ATIVIDADES`, de `BaseCiclo`/`PrimeiraData` ou de rota atrasada por certificado): HH Atrasado por Certificado, Atividades Atrasadas por Certificado, Rotas Atrasadas, Rotas Aguardando 1º Ciclo, Rotas em Dia, Rotas com Data Diferente dos Pesos.

**Referência vigente (Orbit de 23/11/2026, referência 23/11/2026, 1 técnico, 35 HH/semana; `prototipos/simulacao-dual/referencia-numeros.md`):** Ideal e Planejado somam o mesmo (as 139 WOs já estão na grade, 0 desvios); 12 semanas (até 14/02/2027) → 52 ocorrências, 271,5 HH, capacidade 420, folga +148,5, pico 31,5 HH, 0 semanas acima; 52 semanas (até 21/11/2027) → 245 ocorrências, 1.463 HH, capacidade 1.820, folga +357, pico 35 HH (2027-S09 e S15), 0 semanas acima; Planejado: WO 139 / 780,5 HH + a lançar 106 / 682,5 HH; atrasadas 0.

**Histórico (superado em 23/11/2026, base `ATIVIDADES`):**

**Referência vigente (cópia local de 05/11/2026 09:49, referência 05/11/2026; balanças + rotas, 1 técnico):** 12 semanas → 45 ocorrências, 269,5 HH, 44 atrasadas (318,5 HH), capacidade 480, saldo +210,5, com atrasadas −108, 3 semanas acima; 52 semanas → 209 ocorrências, 1.624 HH, capacidade 2.080, saldo +456, com atrasadas +137,5, 19 semanas acima. Todas as medidas de conferência = vazio. Detalhe em `CLAUDE.md`. As referências abaixo são históricas.

**Referência (cópia local de 21/10/2026 11:07, referência 21/10/2026):** 12 semanas → 39 ocorrências, 178 HH, 39 atrasadas (198 HH), pico 32,5 HH em 2026-S52, fim 12/01/2027; 52 semanas → 155 ocorrências, 830,5 HH, pico 45 HH em 2027-S07, fim 19/10/2027. HH por diretoria do modelo (12 sem.): REDUÇÃO 51 · REFINARIA 55,5 · PORTO 54 · PAE 17,5. Aviso: 2 atividades (B-17 e B-18: aba PORTO, área RETROPORTO = REFINARIA).

## Atividades eAM (23/11/2026; pasta `Atividades eAM` em `_Medidas`, só no `pbip-dual`)

Para a página "Atividades eAM" (protótipo `prototipos/atividades-eam/`). Respeitam os filtros de `Dim_Atividade_eAM` (diretoria, periodicidade, mês, busca); `Fato_WO` e `Fato_WO_Duplicata` não têm relacionamento e entram por `TREATAS(VALUES(Dim_Atividade_eAM[Atividade]), ...)`. WOs = não canceladas. "Ignora os filtros" = fixo da página. Valores de referência: extração 23/11/2026.

| Medida | Regra | Formato | Referência |
|---|---|---|---|
| `[Atividades eAM]` | linhas de `Dim_Atividade_eAM` | 0 | 95 |
| `[Atividades de Balança]` / `[Atividades de Rota]` / `[Atividades Semanais]` | por `TipoAtivo` (Balança, Rota, Apoio) | 0 | 59 / 35 / 1 |
| `[Tipos de Atividade (Texto)]` | "59 bal. · 35 rotas · 1 semanal" | texto | |
| `[WOs eAM]` | WOs não canceladas das atividades do filtro | 0 | 139 |
| `[Atividades com WO]`, `[Atividades sem WO no Filtro]` | atividades com / sem WO (a `[Atividades sem WO]` da Conferência ignora filtros) | 0 | 95 / 0 |
| `[Cobertura de Atividades com WO]` e `(Texto)` | com WO ÷ atividades; "95 de 95" (não confundir com `[Cobertura de WO]`, por HH) | 0% / texto | 100% |
| `[HH por Ciclo]` | soma de `HH` de uma execução de cada atividade | 0,0 | 500,5 |
| `[Ciclos Extras]`, `[Atividades com Ciclo Extra]` | WOs com `CicloExtra` = "Sim" e atividades afetadas | 0 | 40 / 40 |
| `[Pesos nas Rotas]` | soma de `PesosNaRota` | 0 | 326 |
| `[Tipo de WO Padrão]`, `[Departamento de WO Padrão]` | constantes "REPAIR" e "T801-CIVIL" (mudar aqui se a regra mudar) | texto | |
| `[WOs no Padrão]`, `[% de WOs no Padrão]` | WOs com tipo E departamento padrão; ÷ `[WOs eAM]` | 0 / 0% | 131 / 94% |
| `[WOs com Tipo Fora do Padrão]`, `[WOs com Departamento Fora do Padrão]` | contagem de exceções | 0 | 5 / 3 |
| `[Atividades com Tipo de WO Fora do Padrão]`, `[Atividades com Departamento de WO Fora do Padrão]` | atividades com a exceção | 0 | 1 / 2 |
| `[TAGs com Tipo de WO Fora do Padrão]`, `[TAGs com Departamento de WO Fora do Padrão]` | dica: "rótulo (WO nº, valor); ..." | texto | |
| `[WOs da Semanal]`, `[Última WO da Semanal]`, `[Próxima WO da Semanal Esperada]` | ignoram filtros; próxima = última + 7 d | 0 / data | 5 / 13/01/2027 / 20/01/2027 |
| `[Duplicatas Z26 Abertas]` | WOs abertas da activity antiga (ignora filtros) | 0 | 10 |
| `[Duplicatas Z26 no Escopo]`, `[Atividades com Duplicata Z26]` | nas balanças das atividades do filtro (funciona por linha) | 0 | 9 / 9 |
| `[Duplicatas Z26 Fora do Escopo]` | ativo fora das 95 (ignora filtros) | 0 | 1 (Z26-BL-031) |
| `[TAGs com Duplicata Z26]` | dica: "Z26-BL-xxx (WO nº, status); ... · fora do escopo" | texto | |
| `[Atividades sem Dt Último Serviço]` | `UltimoServicoEAM` vazio | 0 | 95 |
| `[Texto da Extração eAM]` | "Dados do eAM de dd/mm/aaaa" a partir de `[Data da Extração eAM]` (reaproveitada) | texto | 23/11/2026 |

Colunas para o gerador: ver `templates/data-model-tmpl.md` (Atividades eAM). A página abre ordenada por `Dim_Atividade_eAM[ProximoServico]`.

## Validação manual no PBIX — 15/10/2026

Os resultados abaixo foram conferidos pelo usuário numa tabela temporária do PBIX, usando a data de referência 15/10/2026:

| Filtro de pesos | Total | Vencidos | Até 30 dias | Em dia | Sem data |
|---|---:|---:|---:|---:|---:|
| Balanças (sem filtro de status) | 62 | 30 | 6 | 26 | 0 |
| Pesos — Ativo | 329 | 11 | 59 | 259 | 0 |
| Pesos — Ativo + Desativado | 404 | 74 | 59 | 259 | 12 |

- As medidas de prazo de balanças e pesos coincidem com a referência calculada das fontes locais.
- Quando não há linhas em uma categoria, o visual pode exibir vazio em vez de `0`; vazio foi interpretado como zero nesta conferência.
- O usuário esclareceu que calibrações seguem ciclos e que a expectativa é a categoria “Sem data” tender a zero. Ela permanece útil como exceção para identificar cadastro sem próxima data.
- Ao integrar uma futura base de ordens de serviço (OS), revisar a definição e a fonte da próxima calibração para refletir o ciclo e os agendamentos operacionais.

---
**Status:** Medidas e resultados validados manualmente no PBIX; regra de “Sem data” documentada como exceção e sujeita a revisão na integração de OS.
**Dono/validador:** Gestor da área de Calibração/Metrologia (nome não informado).

**Alinhamento de 23/11/2026 (alinha-regras):** reagendada = regra por data; cobertura por WO no M (`max(Sched, Próxima Execução + (Ciclo − 1) × Intervalo)`) define o início do "a lançar"; `[Cobertura de WO]` e atrasada no Ideal inalteradas. Nenhuma medida DAX mudou; só a coluna `Visao` de `Atividade_Ocorrencia`.


**Programação semanal (25/11/2026, pasta de exibição `Programação semanal`, 23 medidas):** `Início da Semana de Referência`, `Início da Semana Ativa` (Param_Semana ou semana da referência), `Semana Ativa` (texto ISO), `HH da Semana` (guarda das linhas: datas >= referência + atrasadas da semana, na visão escolhida, sem horizonte), `Ocorrências da Semana`, `Âncora da Semana` (guarda das medidas de semana; uma linha reserva quando a semana está vazia), `Início da Semana Ativa (Linha)`, `Total da Semana (HH)`, `Capacidade da Semana Ativa (HH)` (= `[Capacidade por Semana (HH)]`, 35), `Folga da Semana Ativa (HH)`, `Capacidade do Dia Útil (HH)` (7), `Capacidade do Sábado (HH)` (0), `HH do Dia`, `Atrasadas em Outras Semanas`, `HH Atrasado em Outras Semanas`, `Semana da Atrasada Mais Antiga`, `Próxima Semana com Atividades`, `Situação da Ocorrência`, `Ocorrência Atrasada`, `Área da Ocorrência`, `Diretoria da Ocorrência`, `Descrição da Atividade`, `Texto da Exportação`. Referência (23/11/2026, 12 sem. a partir de 2026-S48, Ideal e Planejado): 52 ocorrências, 271,5 HH; S48-S50 vazias; S51 31,5 (5), S52 29 (11), S53 29, 2027-S01 31,5, S02 30,5, S03 31,5, S04 30,5, S05 29, S06 29; 52 semanas 1.463 HH; 0 atrasadas; próxima semana depois da S48 = 2026-S51.

**Correção de 25/11/2026 (filtros de Diretoria/Área; backup `_backup/2026-11-25-programacao-modelo/tables/_Medidas.antes-correcao-filtros.tmdl`):** `REMOVEFILTERS(Atividade_Ocorrencia)` removia também os filtros de `Dim_Atividade_eAM`/`Dim_Area_Diretoria` (tabela expandida N:1) e fazia totais, folga, próxima semana, atrasadas e âncora ignorarem os segmentadores. Em 8 medidas trocado por `REMOVEFILTERS` das 23 colunas de `Atividade_Ocorrencia` (inclui `SemanaISOOrdem`); `[HH do Dia]` troca `ALLEXCEPT` pelo mesmo, mantendo `Data`. Filtros vindos das dimensões e de `Busca_Atividade` seguem valendo. Réplica (não DAX executado), ref. 23/11, 12 sem.: Diretoria PAE = 0 ocorrências (próxima semana 2027-S07); área REFINARIA = 9 ocorrências, 63 HH (7 HH por semana, próxima 2026-S51); zero ocorrências = grade sem linhas, navegador com todas as semanas. Pendente validar no Desktop.

**Dicas das WOs (02/12/2026; backup `_backup/2026-12-02-dicas-wo-modelo/`):** **nenhuma medida nova.** Nas 9 ocorrências de `REMOVEFILTERS` das colunas de `Atividade_Ocorrencia` da pasta `Programação semanal` (7 medidas: `Âncora da Semana` ×2, `Próxima Semana com Atividades` ×2, `Total da Semana (HH)`, `HH do Dia`, `Atrasadas em Outras Semanas`, `HH Atrasado em Outras Semanas`, `Semana da Atrasada Mais Antiga` — as da correção de 25/11) a lista passou de 23 para **27 colunas** (+ `DescricaoLegivel`, `Localizacao`, `DepartamentoWO`, `HorarioWO`), porque a grade da Programação agora agrupa também por elas; sem isso, as medidas de semana passariam a ser calculadas por departamento/horário e o total, a folga e a capacidade sairiam errados por linha. Os filtros vindos das dimensões continuam valendo. As medidas da lista do Horizonte não precisaram de mudança: `[HH no Horizonte]`, `[HH Atrasado]` e as constantes `(Linha)` filtram por `KEEPFILTERS` ou são guardadas por `[HH Previsto]`, e as colunas novas não criam linhas. Textos das dicas (status em português, "a cada N dias", "N HH (P pessoas × H h)", "Onde") são montados nas specs (`dica_wo()` em `deneb/construir_simulacao_dual.py`), não em DAX. **Pendente: validar no Desktop** (totais da Programação iguais aos de antes).

**Calendário EMPRESAX na capacidade (03/12/2026; `Dim_Feriado`; backup `_backup/2026-12-03-feriados/`, script `preparado/aplica.py`, réplica `preparado/replica.py`).** Capacidade de cada dia = técnicos × horas do dia (seg–sex = `[Horas Seg-Sex]`; sábado = `[Horas Sábado]`; domingo 0) × `Dim_Feriado[FatorCapacidade]` (feriado/ponte 0; meio expediente 0,5; dia fora da tabela 1). Padrão em DAX: `VAR Feriados = CALCULATETABLE(SELECTCOLUMNS(Dim_Feriado, "@Data", …, "@Fator", …), REMOVEFILTERS(Dim_Feriado))` e, por dia, `COALESCE(MAXX(FILTER(Feriados, [@Data] = Dia), [@Fator]), 1)`. Dono/validador: usuário (planejamento CS-CALIB).

| Medida | Pasta | Regra | Formato |
|---|---|---|---|
| Capacidade no Horizonte (HH) | Simulação - Capacidade | **alterada**: × fator do dia | #,##0.0 |
| Capacidade da Semana (HH) | Simulação - Capacidade | **alterada**: × fator do dia (base de `[Folga até a Capacidade (HH)]`) | #,##0.0 |
| Semanas Acima da Capacidade | Simulação - Capacidade | **alterada**: capacidade de cada semana com o fator | 0 |
| Capacidade da Semana Ativa (HH) | Programação semanal | **alterada**: semana inteira (seg–dom) dia a dia × fator (antes = `[Capacidade por Semana (HH)]`); 2026-S52 = 21 | #,##0.0 |
| Folga da Semana Ativa (HH) | Programação semanal | **alterada**: `[Capacidade da Semana Ativa (HH)] − [Total da Semana (HH)]` | +#,##0.0;-#,##0.0;0 |
| Capacidade por Semana (HH), Capacidade do Dia Útil (HH), Capacidade do Sábado (HH) | — | **inalteradas, nominais** (sem feriado); o fator do dia vem de `[Feriados da Semana Ativa]` | #,##0.0 |
| Saldo no Horizonte (HH), Saldo com Atrasadas (HH), Folga até a Capacidade (HH) | Simulação - Capacidade | fórmula igual; mudam porque leem as capacidades acima | +#,##0.0;-#,##0.0;0 |
| **Feriados da Semana Ativa** (nova) | Programação semanal | texto `aaaa-mm-dd\|fator em %\|Tipo\|Descrição` separado por `;`, em ordem de data, dos dias de `Dim_Feriado` na semana ativa (seg–dom); vazia sem feriado; guardada por `[Âncora da Semana]`. Ex. S52: `2026-12-24\|0\|Ponte\|Véspera de Natal;2026-12-25\|0\|Feriado\|Natal` | texto |
| **Feriados na Análise** (nova) | Simulação - Capacidade | mesmo formato, de `[Início do Futuro]` a `[Fim da Análise]`; sem guarda (gráfico) | texto |
| **Feriados na Análise (Linha)** (nova) | Simulação | a anterior guardada por `[HH Previsto]` (lista) | texto |
| **Feriado do Dia** (nova) | Simulação - Capacidade | com uma única `Atividade_Ocorrencia[Data]` no contexto: "Tipo · Descrição" (ex.: "Feriado · Natal"); vazia em dia normal | texto |
| **Capacidade do Dia (HH)** (nova) | Simulação - Capacidade | com uma única `Atividade_Ocorrencia[Data]`: técnicos × horas do dia × fator | #,##0.0 |

`[Atrasadas em Semanas]` continua dividindo pela semana nominal (35). Nenhum `REMOVEFILTERS` de `Atividade_Ocorrencia` mudou.

## Certificados (03/12/2026; pastas `Certificados` e `Certificados - Conferência` em `_Medidas`, só no `pbip-dual`)

Modelo: `Fato_Certificado` + ponte `Certificado_Ativo` + colunas por ativo em `Hierarquia_Ativos` (ver `data-model-tmpl.md`, "Certificados de calibração"). Backup `_backup/2026-12-03-certificados-modelo/`. **Escopo** = balanças e pesos **ativos** do cadastro manutenível (`Hierarquia_Ativos[StatusCadastro] = "Ativo"`). As medidas por ativo ignoram filtros feitos em `Fato_Certificado` (`REMOVEFILTERS(Fato_Certificado)`): o último certificado de um ativo não muda se alguém filtrar o ano ou o tipo do arquivo. Faixas **próprias dos certificados** (04/12/2026): vencido · vence em até 3 semanas (`[Janela de Atenção (Dias)]` = 21) · em dia, com `[Data de Referência]`; a Visão Operacional continua com 30 dias. Frequência da validade = `PERIOD.` da planilha (reserva: intervalo do eAM) — backup `_backup/2026-12-04-certificados-period/`, réplica `preparado/replica_period.py`. Padrão das contagens: `VAR Chaves = CALCULATETABLE(VALUES(Hierarquia_Ativos[ChaveAtivo]), KEEPFILTERS(StatusCadastro = "Ativo"))` e `COUNTROWS(FILTER(Chaves, <teste em [Validade do Certificado]>))` (no máximo ~400 ativos). Dono/validador: **a definir** (pendência do brief; proposta: gestor de Calibração/Metrologia). Réplica: `_backup/2026-12-03-certificados-rota/preparado/replica_rota.py` (03/12 à noite: TAGs de pesos = ROTA, expandida em todos os pesos ativos da rota na ponte `Certificado_Ativo`; medidas inalteradas; números da coluna "Ref." já nessa regra).

| Medida | Pasta | Regra | Formato | Ref. 04/12/2026 |
|---|---|---|---|---|
| Ativos no Escopo dos Certificados | Certificados | `COUNTROWS(Hierarquia_Ativos)` com `StatusCadastro = "Ativo"` | #,##0 | 383 (57 + 326) |
| Janela de Atenção (Dias) | Certificados | constante **21** (3 semanas; decisão de 04/12): faixa intermediária e tolerância da divergência; mudar só aqui | 0 | 21 |
| Data do Último Certificado | Certificados | maior `Certificado_Ativo[DataCalibracao]` das TAGs ligadas (`SituacaoTag` Balança/Peso) | dd/mm/yyyy | 24/10/2026 (sem filtro) |
| Data-Base da Validade | Certificados | por ativo (`HASONEVALUE`): a mais recente entre o último certificado e `Hierarquia_Ativos[UltimaWOConcluida]` | dd/mm/yyyy | — |
| Origem da Data-Base | Certificados | por ativo: "Certificado" ou "WO concluída" | texto | 383 "Certificado" |
| Validade do Certificado | Certificados | data-base + `FrequenciaDias` (`PERIOD.`; reserva eAM); com vários ativos, a menor | dd/mm/yyyy | — |
| Dias até a Validade | Certificados | `INT(validade − [Data de Referência])` | 0 | — |
| Situação do Certificado | Certificados | Vencido (< 0) · **Vence em até 3 semanas** (0 a `[Janela de Atenção (Dias)]`) · Em dia (> janela) · Sem certificado · Sem frequência | texto | — |
| Ativos com Certificado | Certificados | `DISTINCTCOUNT(Certificado_Ativo[ChaveAtivo])` com data preenchida | #,##0 | 383 (57 · 326) |
| Ativos sem Certificado | Certificados | escopo − com certificado | #,##0 | 0 (0 · 0) |
| Ativos com Certificado Vencido | Certificados | validade < referência | #,##0 | 210 (balanças 16 · pesos 194) |
| Ativos com Certificado Vencendo em Até 3 Semanas | Certificados | referência ≤ validade ≤ referência + `[Janela de Atenção (Dias)]` (antes "…Em Até 30 Dias", mesmo lineageTag) | #,##0 | 25 (1 · 24) |
| Ativos com Certificado em Dia | Certificados | validade > referência + `[Janela de Atenção (Dias)]` | #,##0 | 148 (40 · 108) |
| Link do Último Certificado | Certificados | `Certificado_Ativo[Url]` com `Ultimo = "Sim"`; vazio se os ativos do contexto não têm o mesmo último arquivo. **Categoria URL da Web** | texto (URL) | — |
| Nº do Último Certificado | Certificados | mesma regra, `NumeroCertificado` | texto | — |
| Divergência com a Planilha (Dias) | Certificados | por ativo: `INT(validade − Hierarquia_Ativos[ProximaCalibracaoPlanilha])` | 0 | — |
| Ativos com Divergência na Planilha | Certificados - Conferência | `ABS(divergência) > [Janela de Atenção (Dias)]` (substitui `[Tolerância de Divergência (Dias)]` = 0, removida) | #,##0 | 211 (17 · 194) |
| Aviso de Divergência dos Certificados | Certificados - Conferência | "N ativos com validade do certificado diferente da PRÓX. CALIBRAÇÃO da planilha em mais de 3 semanas"; vazio com 0 | texto | "211 ativos com…" |
| Ativos sem Frequência de Calibração | Certificados - Conferência | data-base preenchida e `FrequenciaDias` vazia | #,##0 | 0 |
| Arquivos de Certificado | Certificados - Conferência | `COUNTROWS(Fato_Certificado)` | #,##0 | 106 |
| Arquivos para Completar | Certificados - Conferência | `Fato_Certificado[Pendencia]` preenchida (sem TAGs e/ou sem data) | #,##0 | 0 |
| TAGs Fora do Cadastro | Certificados - Conferência | TAGs distintas com `ChaveAtivo` vazia; ignora filtros de ativo, área e busca (`REMOVEFILTERS` de `Hierarquia_Ativos`, `Busca_Tag`, `Busca_Certificado` (05/12, QA C2: a busca da página não zera mais a faixa), `Dim_Area_Diretoria`) | #,##0 | 8 |
| TAGs Fora do Cadastro (Texto) | Certificados - Conferência | lista em ordem alfabética, "(peso desativado)" quando é o caso | texto | 8 TAGs |
| Aviso dos Certificados | Certificados - Conferência | "N arquivos para completar (sem TAGs ou sem data) · N TAGs fora do cadastro · N ativos sem frequência" (global; ignora filtros do arquivo) | texto | "8 TAGs fora do cadastro" |

**Decidido em 04/12:** frequência = `PERIOD.` (eAM só de reserva; origem 383/383 `PERIOD.`); janela de atenção e tolerância = 21 dias. **Premissas a confirmar:** (1) validade exatamente na data de referência (dias = 0) conta como "vence em até 3 semanas", não como vencida (mesma convenção da Visão Operacional); (2) 209 dos 210 vencidos têm PRÓX. CALIBRAÇÃO futura na planilha — falta o PDF mais novo na pasta; (3) "Esta semana" não foi criada (os cartões da Visão Operacional têm; criar só se o protótipo pedir); (4) peso desativado citado num certificado fica fora das contagens. **Pendente: validar no Desktop.**

**Página Certificados sobre a Visão Operacional (04/12/2026).** Situação e prazos = [Situação do Prazo], [Próxima Calibração], [Última Calibração] (Visão Operacional, janela de 30 dias); as medidas de validade calculada acima (21 dias) ficam como informação auxiliar. Referência: 04/12/2026, 57 balanças · 35 rotas · 326 pesos.

| Medida | Pasta | Lógica | Formato | Referência |
|---|---|---|---|---|
| Situação da Unidade | Certificados - Página | `[Situação do Prazo]` com rótulos Vencida → Vencido, Até 30 dias → Vence em breve, Em dia, Sem data; só ativos (`KEEPFILTERS`); na rota = a do menor prazo | texto | bal. 1 · 1 · 55; rotas 0 · 1 · 34 |
| Cor da Situação da Unidade | Certificados - Página | `#B83740` · `#8A5A00` · `#17694F` · `#56697A` (formatação condicional "Valor do campo") | texto | — |
| Pesos na Unidade | Certificados - Página | pesos ativos no contexto (rota = nº de pesos; balança vazio) | 0 | rota 15C-001 = 42 |
| Defasagem do Certificado (Dias) | Certificados - Página | por ativo: `[Última Calibração]` − `[Data do Último Certificado]` | 0 | 210 acima de 90 dias |
| Tolerância de Arquivamento (Dias) | Certificados - Página | constante 0 (mudar só aqui) | 0 | 0 |
| Ativos Pendentes de Arquivar | Certificados - Página | ativos com ÚLT. CALIBRAÇÃO e (sem certificado ou defasagem > tolerância) | #,##0 | **212** (17 · 195) |
| Certificado Pendente de Arquivar | Certificados - Página | "Sim"/"Não" por linha (balança, rota ou peso): algum ativo pendente | texto | 29 "Sim" |
| Conferência (Texto) / Cor da Conferência | Certificados - Página | "Arquivar certificado novo" ou "—"; âmbar `#8A5A00` / cinza | texto | — |
| Conferência no Filtro | Certificados - Página | 1 se passa pelo segmentador `Situacao_Arquivo` (sem seleção, todos); 05/12 (QA O1): `IF(NOT ISFILTERED(...), 1, ...)` só calcula `[Certificado Pendente de Arquivar]` com seleção | 0 | — |
| Unidade no Filtro | Certificados - Página | filtro de visual da lista (não vazio): escopo + cartão `Situacao_Certificado` + conferência | 0 | 92 |
| Balanças na Faixa / Rotas na Faixa / Pesos na Faixa / Unidades na Faixa | Certificados - Página | cartões: contagem na faixa da linha de `Situacao_Certificado` (sem seleção, as 3 faixas), respeitando busca, Diretoria/Área e conferência | #,##0 | Vencido 1·0·0·1; Vence em breve 1·1·24·2; Em dia 55·34·302·89 |
| Tipo do Último Certificado | Certificados - Página | Certificado / Relatório / Laudo de verificação do último documento (mesma regra de Nº do Último Certificado; `LOOKUP` por `IdCertificado`, porque a ponte não filtra `Fato_Certificado`) | texto | — |
| Unidades Pendentes de Arquivar / Balanças … / Rotas … | Certificados - Conferência | linhas da lista com "Sim" | #,##0 | 29 / 17 / 12 |
| Aviso de Certificados Pendentes | Certificados - Conferência | "N itens (B balanças · R rotas; A ativos) com a calibração da planilha mais nova que o último certificado arquivado"; vazio com 0 | texto | "29 itens (17 balanças · 12 rotas; 212 ativos) …" |

Reutilizadas sem mudança na lista nativa: `[Próxima Calibração]`, `[Dias até a Calibração]`, `[Última Calibração]`, `[Data do Último Certificado]`, `[Nº do Último Certificado]`, `[Link do Último Certificado]`. **Premissa a confirmar:** tolerância 0 (qualquer certificado mais antigo que a planilha acusa; 3 dias = 211 ativos / 28 itens).
