# Catálogo de Medidas — Gerenciamento da Rotina (v2 · RotinaV2)

> Fase 3, a partir de `templates/measures-catalog-tmpl.md`. Cada medida de negócio existe **uma única vez** (Artigo IV). Todas ficam em `_Medidas`, agrupadas em pastas de exibição. O DAX abaixo é cópia exata de `RotinaV2/Rotina.SemanticModel/definition/tables/_Medidas.tmdl`. Se mudar lá, mude aqui.
> As regras vêm de D-1…D-8 (`decisoes/dashboard-brief.md` §13), e os números R30–R46 estão em `qualidade/regras/regras.md`. Revalide os números quando a fonte ou o modelo mudar (`qualidade/referencia-validacao.md`, bloco v2).

## Mapa KPI → medida

| KPI (brief §4) | Medida(s) |
|---|---|
| K1 Pendências da rotina (nominal) | `[Status]` por pessoa × indicador, `[Pendências sem Justificativa]` e `[Pendências Justificadas]` |
| K2 Aderência por indicador | `[Aderência]` (teto de 100% por pessoa; sem índice consolidado) |
| K3 Realizado × meta por pessoa | `[Realizado]`, `[Meta Descontada]` e `[Variação]` |
| K4 Treinamento em dia | `[% Treinamento]` (com `[Pessoas do Cadastro (Treinamento)]` e `[Pessoas com Treinamento Vencido]`) |
| K5 Férias em dia | **sem medida**: a fórmula não foi definida no D-7 (pergunta em `pendencias.md`). A fato `fFeriasFoto` já está carregada. |
| D-3 Notificação e PARE | `[Notificações de Perigo]` e `[PARE]` (só contagem) |

## Regras de uso

- Todas as medidas cortam na **`[Data de Referência]`**. Sem seleção, ela é hoje em UTC−3; com uma data escolhida em `Param_Data_Referencia`, ela serve só para QA. Na prática, o "mês corrente" mostra a meta e o realizado acumulados até hoje (premissa P2).
- **`[Variação]` e `[Aderência]`** pedem um indicador no contexto: as unidades e cadências são diferentes, então não há total entre indicadores (D-5).
- **`[Status]`** pede uma pessoa e um indicador. Em tabela pessoa × indicador, a ordem é OK > Justificado > Pendente:
  - OK exige realizado ≥ meta descontada e algo a cumprir ou cumprido.
  - Se a meta foi totalmente justificada e o realizado é 0, o status é "Justificado".
- **Medidas constantes não multiplicam linhas:** `[Aviso]` e `[Pessoa Ativa na Foto (Linha)]` já têm guarda.

## Medidas do projeto

### Pasta 1. Rotina

#### Realizado

```dax
Realizado =
VAR Ref = [Data de Referência]
RETURN
    CALCULATE ( COUNTROWS ( fRegistroRotina ), KEEPFILTERS ( dCalendario[Data] <= Ref ) )
```

- **Descrição de negócio:** Registros da rotina no contexto (pessoa, indicador, período) até a data de referência. Unidade: registros. Regra R37.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 1. Rotina · formato `#,0`
- **Observações de performance:** CALCULATE simples sobre fRegistroRotina (~2,2 mil linhas/ano); KEEPFILTERS preserva segmentadores.

#### Meta Descontada

```dax
Meta Descontada =
VAR Ref = [Data de Referência]
VAR Bruta = [Meta Bruta]
VAR Soma =
    CALCULATE (
        SUM ( fMetaDia[Cota] ),
        KEEPFILTERS ( dCalendario[Data] <= Ref ),
        KEEPFILTERS ( fMetaDia[Justificado] = 0 )
    )
RETURN
    IF ( NOT ISBLANK ( Bruta ), ROUND ( COALESCE ( Soma, 0 ), 4 ) )
```

- **Descrição de negócio:** Meta do contexto até a data de referência, sem os dias úteis justificados (D-5). Vazia quando a pessoa/indicador não tem meta (ex.: Notificação, PARE, fora do público). Unidade: registros. Regras R34/R35.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 1. Rotina · formato `#,0.0`
- **Observações de performance:** Reusa [Meta Bruta] só para saber se há meta; mesmo custo de um SUM.

#### Variação

```dax
Variação =
VAR Meta = [Meta Descontada]
RETURN
    IF (
        HASONEVALUE ( dIndicador[Indicador] ) && NOT ISBLANK ( Meta ),
        COALESCE ( [Realizado], 0 ) - Meta
    )
```

- **Descrição de negócio:** Realizado − Meta Descontada (negativo = quanto falta), igual em todas as cadências. Só com um indicador no contexto (sem total entre indicadores). Regra R39.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 1. Rotina · formato `+#,0.0;-#,0.0;0`
- **Observações de performance:** Guarda HASONEVALUE: sem total entre indicadores (unidades diferentes).

#### Aderência

```dax
Aderência =
IF (
    HASONEVALUE ( dIndicador[Indicador] ),
    VAR PorPessoa =
        ADDCOLUMNS (
            VALUES ( dPessoa[ChavePessoa] ),
            "@Meta", [Meta Descontada],
            "@Real", COALESCE ( [Realizado], 0 )
        )
    VAR Meta = SUMX ( PorPessoa, [@Meta] )
    VAR RealComTeto = SUMX ( PorPessoa, IF ( NOT ISBLANK ( [@Meta] ), MIN ( [@Real], [@Meta] ) ) )
    RETURN
        DIVIDE ( RealComTeto, Meta )
)
```

- **Descrição de negócio:** Σ por pessoa de MIN(Realizado, Meta Descontada) ÷ Σ Meta Descontada, para um indicador (teto de 100% por pessoa; sem índice consolidado — D-5). Regra R40.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 1. Rotina · formato `0.0%`
- **Observações de performance:** Itera pessoas (≈26) × 2 medidas; barato. Teto por pessoa exige a iteração.

#### Status

```dax
Status =
VAR Bruta = [Meta Bruta]
VAR Meta = [Meta Descontada]
VAR Real = COALESCE ( [Realizado], 0 )
RETURN
    IF (
        HASONEVALUE ( dPessoa[ChavePessoa] ) && HASONEVALUE ( dIndicador[Indicador] ) && NOT ISBLANK ( Bruta ),
        SWITCH (
            TRUE (),
            Real >= Meta && ( Meta > 0 || Real > 0 ), "OK",
            Bruta > Meta, "Justificado",
            "Pendente"
        )
    )
```

- **Descrição de negócio:** Por pessoa × indicador: OK (realizado ≥ meta descontada) > Justificado (houve dia útil justificado) > Pendente. Vazio sem meta ou com mais de uma pessoa/indicador. Regra R38.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 1. Rotina · formato `texto`
- **Observações de performance:** Só com 1 pessoa e 1 indicador; texto — não usar em soma.

#### Pendências sem Justificativa

```dax
Pendências sem Justificativa =
VAR Pares =
    CROSSJOIN ( VALUES ( dPessoa[ChavePessoa] ), VALUES ( dIndicador[Indicador] ) )
RETURN
    COUNTROWS ( FILTER ( Pares, [Status] = "Pendente" ) )
```

- **Descrição de negócio:** K1: número de pares pessoa × indicador com Status = Pendente no contexto.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 1. Rotina · formato `#,0`
- **Observações de performance:** Itera pessoa × indicador (≈26 × 11 = 286 pares) chamando [Status]; aceitável.

#### Pendências Justificadas

```dax
Pendências Justificadas =
VAR Pares =
    CROSSJOIN ( VALUES ( dPessoa[ChavePessoa] ), VALUES ( dIndicador[Indicador] ) )
RETURN
    COUNTROWS ( FILTER ( Pares, [Status] = "Justificado" ) )
```

- **Descrição de negócio:** K1: número de pares pessoa × indicador com Status = Justificado no contexto.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 1. Rotina · formato `#,0`
- **Observações de performance:** Idem à anterior.

### Pasta 2. Notificação e PARE

#### Notificações de Perigo

```dax
Notificações de Perigo =
CALCULATE ( [Realizado], KEEPFILTERS ( dIndicador[Indicador] = "NOTIF" ) )
```

- **Descrição de negócio:** Contagem de Notificações de Perigo (D-3: sem meta nem status). Reusa [Realizado].
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 2. Notificação e PARE · formato `#,0`
- **Observações de performance:** Reusa [Realizado] (Artigo IV).

#### PARE

```dax
PARE =
CALCULATE ( [Realizado], KEEPFILTERS ( dIndicador[Indicador] = "PARE" ) )
```

- **Descrição de negócio:** Contagem de PARE (D-3: sem meta nem status). Reusa [Realizado].
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 2. Notificação e PARE · formato `#,0`
- **Observações de performance:** Reusa [Realizado] (Artigo IV).

### Pasta 3. Pessoas

#### Data da Foto de Treinamento

```dax
Data da Foto de Treinamento =
VAR Ref = [Data de Referência]
VAR FimPeriodo = MIN ( MAX ( dCalendario[Data] ), Ref )
RETURN
    CALCULATE (
        MAX ( fTreinamentoFoto[DataFoto] ),
        REMOVEFILTERS ( fTreinamentoFoto ),
        fTreinamentoFoto[DataFoto] <= FimPeriodo
    )
```

- **Descrição de negócio:** Foto de treinamento usada: a mais recente com data ≤ fim do período do contexto e ≤ data de referência. Igual para todas as pessoas (remove filtros da fato de propósito). Regra R42.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 3. Pessoas · formato `Short Date`
- **Observações de performance:** REMOVEFILTERS(fTreinamentoFoto) é intencional: a foto é a mesma para todas as pessoas do contexto.

#### Pessoas do Cadastro (Treinamento)

```dax
Pessoas do Cadastro (Treinamento) =
COUNTROWS ( FILTER ( VALUES ( dPessoa[ChavePessoa] ), [Pessoa Ativa na Foto (Linha)] = 1 ) )
```

- **Descrição de negócio:** Denominador do % Treinamento: participantes ativos na data da foto (D-7).
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 3. Pessoas · formato `#,0`
- **Observações de performance:** Itera ≈29 pessoas.

#### Pessoas com Treinamento Vencido

```dax
Pessoas com Treinamento Vencido =
VAR Foto = [Data da Foto de Treinamento]
RETURN
    COUNTROWS (
        FILTER (
            VALUES ( dPessoa[ChavePessoa] ),
            [Pessoa Ativa na Foto (Linha)] = 1
                && CALCULATE (
                    COUNTROWS ( fTreinamentoFoto ),
                    REMOVEFILTERS ( dCalendario ),
                    fTreinamentoFoto[DataFoto] = Foto,
                    fTreinamentoFoto[Situacao] = "Vencido"
                ) > 0
        )
    )
```

- **Descrição de negócio:** Participantes ativos com pelo menos um treinamento 'Vencido' na foto usada (D-7).
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 3. Pessoas · formato `#,0`
- **Observações de performance:** Itera ≈29 pessoas com CALCULATE por pessoa; fato pequena (≈300 linhas por foto).

#### % Treinamento

```dax
% Treinamento =
VAR Cadastro = [Pessoas do Cadastro (Treinamento)]
RETURN
    DIVIDE ( Cadastro - COALESCE ( [Pessoas com Treinamento Vencido], 0 ), Cadastro )
```

- **Descrição de negócio:** Pessoas sem treinamento vencido ÷ pessoas do cadastro (participantes ativos na data da foto) — D-7. Meta R005: 100% mensal. Regra R42.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 3. Pessoas · formato `0.0%`
- **Observações de performance:** Reusa as duas contagens; DIVIDE trata zero.

### Pasta 9. Apoio

#### Hoje

```dax
Hoje =
VAR Agora = UTCNOW () - 3 / 24
RETURN
    DATE ( YEAR ( Agora ), MONTH ( Agora ), DAY ( Agora ) )
```

- **Descrição de negócio:** Data de hoje no fuso de Brasília (UTC−3), também no Serviço (que roda em UTC).
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 9. Apoio · formato `Short Date`
- **Observações de performance:** Sem iteração. `UTCNOW()−3h` evita o desvio de `TODAY()` em UTC no Serviço.

#### Data de Referência

```dax
Data de Referência =
VAR Escolhida = SELECTEDVALUE ( Param_Data_Referencia[Data] )
RETURN
    COALESCE ( Escolhida, [Hoje] )
```

- **Descrição de negócio:** Data de corte de todas as medidas: a data escolhida em Param_Data_Referencia (só para QA) ou hoje. Não salvar seleção em página publicada.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 9. Apoio · formato `Short Date`
- **Observações de performance:** Calculada uma vez por medida (VAR). Não salvar seleção em página publicada.

#### Meta Bruta

```dax
Meta Bruta =
VAR Ref = [Data de Referência]
VAR Soma =
    CALCULATE ( SUM ( fMetaDia[Cota] ), KEEPFILTERS ( dCalendario[Data] <= Ref ) )
RETURN
    IF ( NOT ISBLANK ( Soma ), ROUND ( Soma, 4 ) )
```

- **Descrição de negócio:** Soma das cotas de meta dos dias úteis do contexto até a data de referência, sem descontar justificativas. Unidade: registros. Regra R34.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 9. Apoio · formato `#,0.0`
- **Observações de performance:** SUM sobre fMetaDia (~33 mil linhas/ano); ROUND 4 evita resíduo de dízima das cotas.

#### Pessoa Ativa na Foto (Linha)

```dax
Pessoa Ativa na Foto (Linha) =
VAR Foto = [Data da Foto de Treinamento]
VAR Participa = SELECTEDVALUE ( dPessoa[ParticipaRotina] )
VAR Entrada = SELECTEDVALUE ( dPessoa[DataEntrada] )
VAR Saida = SELECTEDVALUE ( dPessoa[DataSaida] )
RETURN
    IF (
        HASONEVALUE ( dPessoa[ChavePessoa] ) && NOT ISBLANK ( Foto ) && Participa = "Sim"
            && ( ISBLANK ( Entrada ) || Entrada <= Foto )
            && ( ISBLANK ( Saida ) || Saida >= Foto ),
        1
    )
```

- **Descrição de negócio:** 1 quando a pessoa do contexto participa da rotina e estava dentro da vigência na data da foto de treinamento. Feita para iterar dPessoa.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda) · medida oculta (apoio)
- **Pasta de exibição:** 9. Apoio · formato `0`
- **Observações de performance:** Oculta; só para iterar dPessoa. Guarda HASONEVALUE (não multiplica linhas).

#### Data de Corte da Fonte

```dax
Data de Corte da Fonte =
CALCULATE ( MAX ( fRegistroRotina[Data] ), REMOVEFILTERS ( dCalendario ) )
```

- **Descrição de negócio:** Data do registro mais recente de cada origem (use com fRegistroRotina[Origem]); ignora o período selecionado.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 9. Apoio · formato `Short Date`
- **Observações de performance:** Use com fRegistroRotina[Origem] numa tabela de 'saúde das fontes'.

#### Data do Arquivo

```dax
Data do Arquivo =
CALCULATE ( MAX ( fRegistroRotina[DataArquivo] ), REMOVEFILTERS ( dCalendario ) )
```

- **Descrição de negócio:** Data de modificação do arquivo lido para cada origem (vazio para listas SharePoint).
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 9. Apoio · formato `Short Date`
- **Observações de performance:** Idem.

#### Última Atualização

```dax
Última Atualização =
MAX ( Atualizacao[DataHoraAtualizacao] )
```

- **Descrição de negócio:** Data e hora (UTC−3) da última atualização do modelo.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 9. Apoio · formato `General Date`
- **Observações de performance:** Tabela de 1 linha.

#### Aviso

```dax
Aviso =
VAR SemCategoria =
    CALCULATE (
        COUNTROWS ( fJustificativa ),
        REMOVEFILTERS ( dCalendario ),
        REMOVEFILTERS ( dPessoa ),
        dMotivoJustificativa[CodMotivo] = "NAO_MAPEADO"
    )
VAR SemMatricula =
    CALCULATE (
        COUNTROWS ( dPessoa ),
        REMOVEFILTERS ( dPessoa ),
        dPessoa[ParticipaRotina] = "Sim",
        ISBLANK ( dPessoa[Matricula] )
    )
VAR T1 = IF ( SemCategoria > 0, SemCategoria & " dia(s) justificado(s) com texto sem categoria: atualizar a aba DePara de Motivos.xlsx" )
VAR T2 = IF ( SemMatricula > 0, SemMatricula & " participante(s) sem matrícula: Notificação/PARE e Treinamento não vinculam" )
VAR Texto = T1 & IF ( NOT ISBLANK ( T1 ) && NOT ISBLANK ( T2 ), " · " ) & T2
RETURN
    IF ( Texto <> "", Texto )
```

- **Descrição de negócio:** Texto com problemas de dados (vazio quando está tudo certo): justificativas com texto sem categoria e participantes sem matrícula.
- **Dono/validador:** pendente — dono do processo R005 (regra construída pela decisão do usuário de 06/12/2026)
- **Usada em:** Fase 4 (sem visual ainda)
- **Pasta de exibição:** 9. Apoio · formato `texto`
- **Observações de performance:** Duas contagens globais; vazio quando está tudo certo (não multiplica linhas em cartão).
## Validação manual

- **Data:** 06/12/2026.
- **Fonte independente:** réplica Python das regras (`qualidade/scripts/regras_v2.py` + `reconcilia_v2.py`), rodada sobre as cópias locais de 02/12/2026 e as sementes de `config/`.
- **Testes:** `python -I -m unittest` em `qualidade/regras/test_regras.py`, com 136 testes OK e 0 pulados.
- **Tabela de referência:** `qualidade/referencia-validacao.md`, bloco "Referência PROPOSTA — MODELO NOVO (RotinaV2)". O relatório completo está em `qualidade/relatorios/reconciliacao-v2-2026-12-06.md`. Alguns valores:

| Período (ref.) | Indicador | Realizado | Meta descontada | Variação | Aderência | OK / Just. / Pend. |
|---|---|---:|---:|---:|---:|---|
| fev/2026 (28/02) | AST | 61 | 324,00 | −263,00 | 15,1% | 1 / 0 / 17 |
| fev/2026 (28/02) | DDS | 81 | 216,00 | −135,00 | 31,0% | 0 / 0 / 18 |
| nov/2026 (30/11) | CCFV | 262 | 109,70 | +152,30 | 84,7% | 13 / 3 / 2 |
| nov/2026 (30/11) | INOVA | 14 | 40,95 | −26,95 | 27,8% | 5 / 18 / 3 |
| 2026-S48 (30/11) | CCFV | 82 | 28,00 | +54,00 | 78,6% | 11 / 4 / 3 |
| jun/2026 | NOTIF / PARE | 5 / 13 | — | — | — | — |
| foto 02/12/2026 | % Treinamento | 26 participantes, 0 com vencido | | | 100,0% | |

- **Esperado × obtido no Desktop:** **pendente**. Precisa:
  - dos parâmetros `Pasta_*`;
  - de `config/` no SharePoint;
  - de uma atualização sem erro.
- No Desktop, escolha a data de referência em `Param_Data_Referencia` e compare com a tabela acima.
- Diferenças aceitáveis: só as que vierem de a fonte oficial estar mais nova que a cópia local. Nesse caso, a aderência de fevereiro não deve mudar.

---

**Checklist da Fase 3 (`checklists/dax-checklist.md`, 06/12/2026):**

- [ ] 🔴 Todos os KPIs do brief têm medida documentada. **Parcial:** K1 a K4 e D-3 estão cobertos; K5 (Férias) aguarda a fórmula do dono (Artigo VIII, nada foi inventado).
- [ ] 🔴 Medidas validadas com o dono da métrica. **Pendente:** foram construídas pela decisão do usuário de 06/12/2026; falta a confirmação do dono R005.
- [x] 🔴 Nenhuma medida duplica outra. Notificação e PARE reusam `[Realizado]`; `[Meta Descontada]` e `[Meta Bruta]` compartilham a mesma base.
- [ ] 🔴 Catálogo preenchido e conferido com fonte independente. **Parcial:** catálogo preenchido e réplica Python feita; falta o esperado × obtido no Desktop.
- [x] 🟡 Pastas de exibição por tema: 1. Rotina; 2. Notificação e PARE; 3. Pessoas; 9. Apoio.
- [x] 🟡 VAR/RETURN em todas as fórmulas com mais de um passo.
- [x] 🟡 Iterações revisadas: a maior é pessoa × indicador, cerca de 286 pares.
- [x] 🟡 Sem colunas calculadas: tudo é feito em M ou em medida.
- [x] 🟡 Medidas constantes guardadas.

**Verdict atual:** **FAIL (pendente)**, até haver medida de Férias (K5) ou decisão de retirá-la, validação do dono R005 e conferência no Desktop. Reabrir este gate se a fonte ou a regra mudar.
