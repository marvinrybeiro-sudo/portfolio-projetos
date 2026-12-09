# Catálogo de Medidas — Central Contratada-A (contrato de dados, etapa 3)

> Fase 3, 29/11/2026; **v2 em 30/11/2026**: o SOI saiu do painel (6 medidas removidas: `[HH Contratadas]`, `[HH Realizadas]`, `[HH Realizadas Acumuladas]`, `[Saldo HH]`, `[% HH Consumido]`, `[Justificativas SOI]`) e entraram 5 medidas para a visão por tag. Total: 33 medidas. Cada medida de negócio existe **uma única vez** (Artigo IV) e fica na tabela `_Medidas` do `pbi/CentralContratada-A.pbip`, em pastas de exibição por frente. Revalide os números quando a fonte ou o modelo mudar (`qualidade/referencia-validacao.md`). Só entram medidas pedidas no brief (rev. 4). **Nenhuma meta foi criada no modelo**: a única meta vem da tabela `Metas` (1.300 tubos/mês, informada pelo usuário).

**Status:**
- **confirmado**: regra dita no brief ou pelo usuário;
- **premissa Pn**: escolha técnica razoável, ainda sem confirmação do usuário (lista abaixo);
- **An**: pergunta em aberto do brief.

**Dono/validador:** o usuário (gestor do contrato), para todas as medidas, em 29/11/2026, pendente de validação no Desktop.

## Premissas a confirmar com o usuário

| # | Premissa | Afeta | Recomendação |
|---|---|---|---|
| P1 | Saldo e consumo são acumulados **até o último fechamento do contexto**. Sem período selecionado = tudo o que foi medido | `[Medido Acumulado]`, `[Saldo do Contrato]`, `[% Consumido]` | Manter: é como a Vigência calcula o SALDO |
| P2 | Atrasado = término realizado **> previsto**, mesmo que por horas (sem tolerância); igual = no prazo; antes = adiantado (A4). Hoje a contagem por dia de calendário dá o mesmo resultado (28/8/6) | `[Serviços Atrasados]`, `[Serviços no Prazo]`, `[Serviços Adiantados]`, coluna `Situacao_Prazo` | Manter até haver tolerância definida |
| P3 | O custo previsto só conta na linha que tem **custo real lançado**. Evita contar o previsto duas vezes quando um serviço pendente passa de um fechamento para o outro | `[Custo Previsto]`, `[Variação de Custo]`, `[Custo Adicional]` | Confirmar que a contratada lança o custo real uma vez, no fechamento em que o serviço termina |
| P4 | Variação em dias **agregada** (cartão, total do mês) = **média** por serviço. Num serviço é o desvio dele | `[Variação em Dias]` | Média; se preferir soma ou pior caso (máximo), é só trocar a agregação |
| P5 | Disponibilidade agregada = Σ trabalhadas ÷ Σ disponíveis (não é a média das razões por equipamento) | `[Disponibilidade HJ]` | Manter (pondera pelas horas) |
| P6 | Correção: por Fechamento + chave **vale a última linha** (primeiro Hist_X, depois X) | todas as fatos de lançamento | Manter (é a regra da planilha de coleta) |
| P7 | PAS agregado = média simples dos valores informados; sem meta (A7) | `[PAS]` | Mostrar por contrato e mês até a fórmula oficial vir |
| A1 | A meta de 1.300 tubos é do **total** do contrato TT-MON no mês e vale igual todo mês (a planilha repete a meta ao abrir cada fechamento) | `[Meta de Tubos]`, `[% da Meta de Tubos]` | Sim aos dois |

## Perguntas da visão por tag (v2, 30/11/2026)

| # | Pergunta | Afeta | Recomendação |
|---|---|---|---|
| T1 | Bancada: os serviços estão na tag da bancada (ex.: `Z37-RE-011 ao 015`); as tags filhas não têm lançamento. Na lista, a bancada aparece como uma tag só, ou cada filha herda os serviços da bancada? | lista de tags, `Dim_Tag[Tag_Pai]` | Mostrar a bancada como uma linha (é como a contratada lança; o áudio pede "usar a tag da bancada"). Filhas ficam fora da lista até terem lançamento próprio |
| T2 | Variação em dias **por tag** com mais de um serviço: média (P4), soma dos atrasos ou maior atraso? | `[Variação em Dias]` | Manter a média (P4), igual ao resto do painel; na micro, a tabela de serviços mostra o desvio de cada um |
| T3 | Troca de Tubos por tag: há custo previsto/real por tag (PPU por tubo × tubos) ou só tubos? Hoje `Fech_TT` só tem tubos; custo de TT existe só por contrato (Medição) | custo na micro de TT | Só tubos por tag nesta versão; custo de TT por contrato |
| T4 | Quem cadastra as tags de Troca de Tubos (Frente = Troca de tubos, Área) e a Descrição das 44 tags (vazia)? | atributos da tag, micro de TT | A EmpresaX pré-cadastra na aba `Tags` (como TV); a contratada só escolhe na lista |
| T5 | "Último serviço" da tag = data do último término realizado (TV) ou o último fechamento com lançamento? Em 18 dos 42 serviços o término cai num fechamento posterior ao do lançamento | `[Último Término Realizado]`, `[Último Fechamento com Lançamento]` | Mostrar o término realizado em TV e o fechamento em TT; corrigir na coleta o fechamento dos 18 serviços se o término é que vale |

## Medidas do projeto (contrato de dados)

| Pasta | Medida | Definição | Fonte | Status | Formato |
|---|---|---|---|---|---|
| Contratos | `[Valor da OC]` | Valor da OC (R$) dos contratos no contexto (Dim_Contrato). Não muda com o período. | Dim_Contrato[Valor_OC] ← Contratos.Valor_OC_R$ | confirmado | `"R$" #,##0.00;-"R$" #,##0.00` |
| Contratos | `[Valor Medido]` | Valor medido (R$) nos fechamentos do contexto (soma de Fato_Medicao). | Fato_Medicao ← Hist_Medicao + Medicao | confirmado | `"R$" #,##0.00;-"R$" #,##0.00` |
| Contratos | `[Medido Acumulado]` | Valor medido (R$) desde o início até o último fechamento do contexto (sem período selecionado = tudo). Premissa P1: o saldo é "até o fechamento selecionado". | Fato_Medicao | premissa P1 | `"R$" #,##0.00;-"R$" #,##0.00` |
| Contratos | `[Saldo do Contrato]` | Saldo (R$) = Valor da OC − medido acumulado até o fechamento do contexto. Regra do brief (Contratos). | Contratos + Medicao | confirmado (regra) + P1 | `"R$" #,##0.00;-"R$" #,##0.00` |
| Contratos | `[% Consumido]` | Consumo do saldo = medido acumulado ÷ Valor da OC. | Contratos + Medicao | confirmado + P1 | `0.0%` |
| Contratos | `[PAS]` | PAS (indicador de performance) informado na Medição. Agregado = média simples dos valores informados (premissa P7; meta e fórmula: A7). Sem valor = vazio. | Fato_Medicao ← Medicao.PAS (%) | premissa P7 (meta/fórmula: A7) | `0.0%` |
| Tanques e Vasos › Prazo | `[Serviços Concluídos]` | Serviços programados com término realizado (linhas de Fato_Execucao com Termino_Real). | Fato_Execucao | confirmado | `#,##0` |
| Tanques e Vasos › Prazo | `[Serviços Atrasados]` | Serviços com término realizado depois do previsto (variação > 0 dia, com hora). Premissa P2 (A4: qualquer atraso conta, sem tolerância). | Fato_Execucao[Situacao_Prazo] | premissa P2 (A4) | `#,##0` |
| Tanques e Vasos › Prazo | `[Serviços no Prazo]` | Serviços com término realizado igual ao previsto (variação = 0). Premissa P2. | Fato_Execucao[Situacao_Prazo] | premissa P2 (A4) | `#,##0` |
| Tanques e Vasos › Prazo | `[Serviços Adiantados]` | Serviços com término realizado antes do previsto (variação < 0). Premissa P2. | Fato_Execucao[Situacao_Prazo] | premissa P2 (A4) | `#,##0` |
| Tanques e Vasos › Prazo | `[Serviços Lançados]` | Serviços programados lançados (linhas de Fato_Execucao) no contexto, concluídos ou em aberto. Na visão por tag = serviços da tag no período. | Fato_Execucao | confirmado (contagem; v2) | `#,##0` |
| Tanques e Vasos › Prazo | `[Serviços em Aberto]` | Serviços lançados sem término realizado (Situacao_Prazo = Em aberto). | Fato_Execucao[Situacao_Prazo] | confirmado (regra da coluna; v2) | `#,##0` |
| Tanques e Vasos › Prazo | `[Variação em Dias]` | Término realizado − término previsto, em dias (com hora). Num serviço = o desvio dele; agregado = média por serviço (premissa P4: confirmar média × soma × máximo). | Execucao.Término realizado − Programacao.Termino_Previsto | confirmado por serviço; agregado = premissa P4 | `+#,##0.0;-#,##0.0;0` |
| Tanques e Vasos › Custo | `[Custo Previsto]` | Custo previsto (acordado com o comercial) dos serviços com custo real lançado (premissa P3). | Programacao.Custo_Previsto | premissa P3 | `"R$" #,##0.00;-"R$" #,##0.00` |
| Tanques e Vasos › Custo | `[Custo Real]` | Custo real lançado pela contratada. | Execucao.Custo real (R$) | confirmado | `"R$" #,##0.00;-"R$" #,##0.00` |
| Tanques e Vasos › Custo | `[Variação de Custo]` | Custo real − custo previsto (pode ser negativo). Referência do áudio: ≈ R$ 3 Mi no ano. | Execucao + Programacao | confirmado | `"R$" #,##0.00;-"R$" #,##0.00` |
| Tanques e Vasos › Custo | `[Custo Adicional]` | Soma por serviço de MAX(0, custo real − custo previsto): o que passou do previsto e consome o saldo. Calculado por linha no Power Query. | Execucao + Programacao | confirmado (MAX(0, real − previsto) por linha; bate com a GERAL) | `"R$" #,##0.00;-"R$" #,##0.00` |
| Tanques e Vasos › Impacto | `[Impacto Contratada-A (h)]` | Impacto em horas atribuído à Contratada-A (ganho = negativo). | Execucao.Impacto Contratada-A (h) | confirmado | `#,##0.0` |
| Tanques e Vasos › Impacto | `[Impacto EmpresaX (h)]` | Impacto em horas atribuído à EmpresaX (ganho = negativo). | Execucao.Impacto EmpresaX (h) | confirmado | `#,##0.0` |
| Troca de Tubos | `[Tubos Trocados]` | Tubos trocados (und) no contexto (por tag, área, contrato, fechamento). | Fato_TT ← Hist_TT + Fech_TT | confirmado | `#,##0` |
| Troca de Tubos | `[Meta de Tubos]` | Objetivo de tubos do contrato no(s) fechamento(s) do contexto, lido da tabela Metas (1.300/mês, usuário 29/11/2026). Premissa A1: meta do TOTAL do contrato, por isso fica VAZIA quando há filtro de tag/área. Fechamento sem meta cadastrada = vazio. | Fato_Metas ← Metas | meta confirmada (1.300); total do contrato = premissa A1 | `#,##0` |
| Troca de Tubos | `[% da Meta de Tubos]` | Tubos trocados ÷ meta, só nos fechamentos que têm meta cadastrada (meses sem meta não entram no numerador). | Fech_TT + Metas | premissa A1 | `0.0%` |
| Hidrojato | `[Horas Trabalhadas]` | Horas trabalhadas do Hidrojato: HH em HJ-MON, horas-máquina em HJ-FER. Unidades diferentes: com os dois contratos no contexto fica VAZIO (não soma HH com hora-máquina). | Fato_HJ ← Hist_HJ + Fech_HJ | confirmado | `#,##0.0` |
| Hidrojato | `[Horas Disponíveis]` | Horas disponíveis do Hidrojato (mesma guarda de unidade de [Horas Trabalhadas]). | Fato_HJ | confirmado | `#,##0.0` |
| Hidrojato | `[Disponibilidade HJ]` | Disponibilidade = horas trabalhadas ÷ horas disponíveis (regra confirmada, por equipamento). Agregado = razão das somas (premissa P5). | Fato_HJ | confirmado (regra); agregado = premissa P5 | `0.0%` |
| Justificativas | `[Justificativas TV]` | Lançamentos de execução (Tanques e Vasos) com justificativa preenchida. | Fato_Execucao[Justificativa] | confirmado (texto livre) | `#,##0` |
| Justificativas | `[Justificativas TT]` | Lançamentos de troca de tubos com justificativa preenchida. | Fato_TT[Justificativa] | confirmado (texto livre) | `#,##0` |
| Justificativas | `[Justificativas HJ]` | Lançamentos de hidrojato com justificativa preenchida. | Fato_HJ[Justificativa] | confirmado (texto livre) | `#,##0` |
| Justificativas | `[Justificativas]` | Total de lançamentos com justificativa (TV + TT + HJ). Com filtro em Dim_Tag (tag, área, frente da tag) conta só TV e TT: o Hidrojato não tem tag e repetiria o mesmo número em cada linha da lista de tags. | as três acima | confirmado (texto livre); guarda de tag = v2 | `#,##0` |
| Tag | `[Tag Selecionada]` | Tag em foco (uma única tag no filtro ou no detalhamento); vazio com várias ou nenhuma. Só para título da visão de detalhe. | Dim_Tag[Tag] | técnica (rótulo; v2) | `texto` |
| Tag | `[Último Término Realizado]` | Último término realizado (data e hora) de Tanques e Vasos no contexto: o último serviço concluído da tag no período. Vazio sem serviço concluído. | Fato_Execucao[Termino_Real] | confirmado (v2); ver T5 | `dd/MM/yyyy HH:mm` |
| Tag | `[Último Fechamento com Lançamento]` | Último fechamento (rótulo, ex.: set/2026) com lançamento de execução (TV) ou de troca de tubos (TT) no contexto. Em TT faz o papel de "último serviço" (não há data de término por tag). | Fato_Execucao, Fato_TT, Dim_Periodo | confirmado (v2); ver T5 | `texto` |
| Conferência | `[Aviso de Dados]` | Texto com os problemas de dados da planilha (vazio = tudo certo). Ignora filtros. Mostrar numa página de QA ou num aviso discreto. | todas as fatos e cadastros | técnica (conferência) | `texto` |

## Fórmulas (idênticas ao TMDL `pbi/CentralContratada-A.SemanticModel/definition/tables/_Medidas.tmdl`)

### Contratos

```dax
Valor da OC =
SUM ( Dim_Contrato[Valor_OC] )
```

```dax
Valor Medido =
SUM ( Fato_Medicao[Valor_Medido] )
```

```dax
Medido Acumulado =
VAR UltimoPeriodo = MAX ( Dim_Periodo[Periodo_Ordem] )
RETURN
    CALCULATE (
        [Valor Medido],
        REMOVEFILTERS ( Dim_Periodo ),
        Dim_Periodo[Periodo_Ordem] <= UltimoPeriodo
    )
```

```dax
Saldo do Contrato =
VAR ValorOC = [Valor da OC]
RETURN
    IF ( ISBLANK ( ValorOC ), BLANK (), ValorOC - [Medido Acumulado] )
```

```dax
% Consumido =
DIVIDE ( [Medido Acumulado], [Valor da OC] )
```

```dax
PAS =
AVERAGE ( Fato_Medicao[PAS_Percentual] )
```

### Tanques e Vasos › Prazo

```dax
Serviços Concluídos =
CALCULATE (
    COUNTROWS ( Fato_Execucao ),
    KEEPFILTERS ( NOT ISBLANK ( Fato_Execucao[Termino_Real] ) )
)
```

```dax
Serviços Atrasados =
CALCULATE (
    COUNTROWS ( Fato_Execucao ),
    KEEPFILTERS ( Fato_Execucao[Situacao_Prazo] = "Atrasado" )
)
```

```dax
Serviços no Prazo =
CALCULATE (
    COUNTROWS ( Fato_Execucao ),
    KEEPFILTERS ( Fato_Execucao[Situacao_Prazo] = "No prazo" )
)
```

```dax
Serviços Adiantados =
CALCULATE (
    COUNTROWS ( Fato_Execucao ),
    KEEPFILTERS ( Fato_Execucao[Situacao_Prazo] = "Adiantado" )
)
```

```dax
Serviços Lançados =
COUNTROWS ( Fato_Execucao )
```

```dax
Serviços em Aberto =
CALCULATE (
    COUNTROWS ( Fato_Execucao ),
    KEEPFILTERS ( Fato_Execucao[Situacao_Prazo] = "Em aberto" )
)
```

```dax
Variação em Dias =
AVERAGE ( Fato_Execucao[Variacao_Dias] )
```

### Tanques e Vasos › Custo

```dax
Custo Previsto =
SUM ( Fato_Execucao[Custo_Previsto] )
```

```dax
Custo Real =
SUM ( Fato_Execucao[Custo_Real] )
```

```dax
Variação de Custo =
VAR Real = [Custo Real]
VAR Previsto = [Custo Previsto]
RETURN
    IF ( ISBLANK ( Real ) && ISBLANK ( Previsto ), BLANK (), Real - Previsto )
```

```dax
Custo Adicional =
SUM ( Fato_Execucao[Custo_Adicional] )
```

### Tanques e Vasos › Impacto

```dax
Impacto Contratada-A (h) =
SUM ( Fato_Execucao[Impacto_Contratada-A_h] )
```

```dax
Impacto EmpresaX (h) =
SUM ( Fato_Execucao[Impacto_EmpresaX_h] )
```

### Troca de Tubos

```dax
Tubos Trocados =
SUM ( Fato_TT[Tubos_Trocados] )
```

```dax
Meta de Tubos =
IF (
    ISFILTERED ( Dim_Tag ),
    BLANK (),
    CALCULATE (
        SUM ( Fato_Metas[Meta] ),
        KEEPFILTERS ( Fato_Metas[Indicador] = "Tubos trocados" )
    )
)
```

```dax
% da Meta de Tubos =
VAR Meta = [Meta de Tubos]
VAR TubosComMeta =
    SUMX (
        VALUES ( Dim_Periodo[Periodo_Fech] ),
        IF ( NOT ISBLANK ( [Meta de Tubos] ), [Tubos Trocados] )
    )
RETURN
    DIVIDE ( TubosComMeta, Meta )
```

### Hidrojato

```dax
Horas Trabalhadas =
IF (
    DISTINCTCOUNT ( Fato_HJ[ID_Contrato] ) > 1,
    BLANK (),
    SUM ( Fato_HJ[Horas_Trabalhadas] )
)
```

```dax
Horas Disponíveis =
IF (
    DISTINCTCOUNT ( Fato_HJ[ID_Contrato] ) > 1,
    BLANK (),
    SUM ( Fato_HJ[Horas_Disponiveis] )
)
```

```dax
Disponibilidade HJ =
DIVIDE (
    SUM ( Fato_HJ[Horas_Trabalhadas] ),
    SUM ( Fato_HJ[Horas_Disponiveis] )
)
```

### Justificativas

```dax
Justificativas TV =
CALCULATE (
    COUNTROWS ( Fato_Execucao ),
    KEEPFILTERS ( NOT ISBLANK ( Fato_Execucao[Justificativa] ) )
)
```

```dax
Justificativas TT =
CALCULATE (
    COUNTROWS ( Fato_TT ),
    KEEPFILTERS ( NOT ISBLANK ( Fato_TT[Justificativa] ) )
)
```

```dax
Justificativas HJ =
CALCULATE (
    COUNTROWS ( Fato_HJ ),
    KEEPFILTERS ( NOT ISBLANK ( Fato_HJ[Justificativa] ) )
)
```

```dax
Justificativas =
VAR ComTag = [Justificativas TV] + [Justificativas TT]
RETURN
    IF ( ISFILTERED ( Dim_Tag ), ComTag, ComTag + [Justificativas HJ] )
```

### Tag

```dax
Tag Selecionada =
SELECTEDVALUE ( Dim_Tag[Tag] )
```

```dax
Último Término Realizado =
MAX ( Fato_Execucao[Termino_Real] )
```

```dax
Último Fechamento com Lançamento =
VAR OrdemExecucao = CALCULATE ( MAX ( Dim_Periodo[Periodo_Ordem] ), Fato_Execucao )
VAR OrdemTT = CALCULATE ( MAX ( Dim_Periodo[Periodo_Ordem] ), Fato_TT )
VAR Ultima = MAX ( OrdemExecucao, OrdemTT )
RETURN
    IF (
        NOT ISBLANK ( Ultima ),
        CALCULATE (
            SELECTEDVALUE ( Dim_Periodo[Rotulo] ),
            REMOVEFILTERS ( Dim_Periodo ),
            Dim_Periodo[Periodo_Ordem] = Ultima
        )
    )
```

### Conferência

```dax
Aviso de Dados =
VAR SemProgramacao =
    CALCULATE ( COUNTROWS ( Fato_Execucao ), REMOVEFILTERS (), ISBLANK ( Fato_Execucao[ID_Contrato] ) )
VAR SemPeriodo =
    CALCULATE ( COUNTROWS ( Fato_Execucao ), REMOVEFILTERS (), ISBLANK ( Fato_Execucao[Periodo_Fech] ) )
        + CALCULATE ( COUNTROWS ( Fato_TT ), REMOVEFILTERS (), ISBLANK ( Fato_TT[Periodo_Fech] ) )
        + CALCULATE ( COUNTROWS ( Fato_HJ ), REMOVEFILTERS (), ISBLANK ( Fato_HJ[Periodo_Fech] ) )
        + CALCULATE ( COUNTROWS ( Fato_Medicao ), REMOVEFILTERS (), ISBLANK ( Fato_Medicao[Periodo_Fech] ) )
        + CALCULATE ( COUNTROWS ( Fato_Metas ), REMOVEFILTERS (), ISBLANK ( Fato_Metas[Periodo_Fech] ) )
VAR TagsLancadas =
    DISTINCT (
        UNION (
            SELECTCOLUMNS ( ALL ( Fato_Execucao[Tag_Chave] ), "Chave", Fato_Execucao[Tag_Chave] ),
            SELECTCOLUMNS ( ALL ( Fato_TT[Tag_Chave] ), "Chave", Fato_TT[Tag_Chave] )
        )
    )
VAR TagsSemCadastro =
    COUNTROWS (
        FILTER (
            EXCEPT ( TagsLancadas, SELECTCOLUMNS ( ALL ( Dim_Tag[Tag_Chave] ), "Chave", Dim_Tag[Tag_Chave] ) ),
            NOT ISBLANK ( [Chave] )
        )
    )
VAR EquipSemCadastro =
    COUNTROWS (
        FILTER (
            EXCEPT (
                SELECTCOLUMNS ( ALL ( Fato_HJ[Equipamento_Chave] ), "Chave", Fato_HJ[Equipamento_Chave] ),
                SELECTCOLUMNS ( ALL ( Dim_Equipamento[Equipamento_Chave] ), "Chave", Dim_Equipamento[Equipamento_Chave] )
            ),
            NOT ISBLANK ( [Chave] )
        )
    )
VAR HorasAcima =
    COUNTROWS (
        FILTER (
            ALL ( Fato_HJ ),
            NOT ISBLANK ( Fato_HJ[Horas_Disponiveis] )
                && Fato_HJ[Horas_Trabalhadas] > Fato_HJ[Horas_Disponiveis]
        )
    )
VAR Texto =
    IF ( SemProgramacao > 0, SemProgramacao & " lançamento(s) de execução sem item na Programacao · " )
        & IF ( SemPeriodo > 0, SemPeriodo & " lançamento(s) com fechamento inválido · " )
        & IF ( TagsSemCadastro > 0, TagsSemCadastro & " tag(s) lançada(s) sem cadastro · " )
        & IF ( EquipSemCadastro > 0, EquipSemCadastro & " equipamento(s) do Hidrojato sem cadastro · " )
        & IF ( HorasAcima > 0, HorasAcima & " linha(s) do Hidrojato com horas trabalhadas acima das disponíveis · " )
RETURN
    IF ( Texto = "", BLANK (), LEFT ( Texto, LEN ( Texto ) - 3 ) )
```

## Regras e limitações

- **Unidades do Hidrojato:** HJ-MON mede HH e HJ-FER mede horas-máquina. `[Horas Trabalhadas]` e `[Horas Disponíveis]` ficam vazias quando os dois contratos estão no mesmo contexto, para nunca somar unidades diferentes. Nos visuais, use o contrato (ou o equipamento) no eixo. `[Disponibilidade HJ]` é uma razão e pode ser agregada.
- **Constantes em listas:** `[Valor da OC]` não depende do período. Numa lista por fechamento, elas se repetem em todas as linhas (isso é correto para saldo). Num visual que soma as linhas, use `[Saldo do Contrato]`, não a OC.
- **Meta de tubos × tag:** a meta é do total do contrato. Com filtro de tag ou área, `[Meta de Tubos]` fica vazia (não é dividida por tag).
- **Visão por tag (v2):** `Dim_Tag` filtra só `Fato_Execucao` e `Fato_TT`. Por tag funcionam: custos (`[Custo Previsto]`, `[Custo Real]`, `[Variação de Custo]`, `[Custo Adicional]`), prazo (`[Serviços Lançados]`, `[Serviços Concluídos]`, `[Serviços Atrasados]`/`no Prazo`/`Adiantados`/`em Aberto`, `[Variação em Dias]`), impacto (h), `[Justificativas]`, `[Tubos Trocados]`, `[Último Término Realizado]`, `[Último Fechamento com Lançamento]`. **Não** mudam com a tag: OC, medição, saldo, `% Consumido`, PAS (por contrato) e Hidrojato; `[Meta de Tubos]` fica vazia (A1). Não foi criada medida "quase igual" por tag (Artigo IV): a mesma medida serve para a lista e para a micro. Sem regra do usuário, ficaram de fora: % de atrasados, soma ou máximo de dias de atraso por tag (T2), custo de TT por tag (T3).
- **Justificativas:** o filtro de tag ou área afeta só TV e TT. A nuvem de palavras e o Pareto de termos dependem do protótipo (etapa 5) e de uma tabela de termos que ainda não existe. Ela será desenhada junto com o visual (ver `pendencias.md`).
- **Aviso de Dados:** ignora todos os filtros. Fica vazio quando está tudo certo.
- **Performance:** todas as medidas são agregações simples de coluna, exceto duas: `[% da Meta de Tubos]` itera os fechamentos (dezenas de linhas) e `[Aviso de Dados]` itera chaves distintas. As fatos têm dezenas de linhas por mês.
- **Fora desta versão** (Artigo VIII):
  - incidentes e "CBCD" (A5);
  - variação de início (o início previsto não existe na fonte);
  - unidade física de TV-FER e TT-FER (A6);
  - produtividade HH/pessoa.

## Validação manual

Esperado: réplica Python (`python -I qualidade/scripts/reconcilia_coleta.py`) sobre `coleta/Contratada-A - Fechamento Mensal.xlsx` de 29/11/2026 11:36. Ela bate com a referência vigente em `qualidade/referencia-validacao.md` (v2 de 30/11/2026: saldos dos 6 contratos sem o SOI, custos e impactos de TV e a conferência por tag). Obtido no Desktop: **pendente**. O roteiro está em `pendencias.md` › Validar no Desktop.
