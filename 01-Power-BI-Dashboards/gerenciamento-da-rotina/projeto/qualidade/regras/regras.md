# Catálogo de regras de negócio — Gerenciamento da Rotina

> Mantido pelo `qualidade-regras`. Revisado em **06/12/2026** (decisões D-1…D-7 do brief aplicadas ao modelo novo).
> Testes: `python -I qualidade/regras/test_regras.py` · Réplicas: `qualidade/scripts/regras_rotina.py` (modelo ANTIGO, `ProjetoPbipGR`) e `qualidade/scripts/regras_v2.py` (modelo NOVO, `RotinaV2`).
> R01–R29 descrevem o modelo antigo (continuam valendo como documentação dele). R30–R46 descrevem o modelo novo. Os `test_convergencia` de R03, R04, R05, R06, R08 e R22 agora comparam o **modelo novo** com a regra decidida e passam (critério de aceite 2 do brief).
> Fontes: `documentacao/01-regras-de-negocio.md` (RN/D = o que o modelo faz hoje), `documentacao/06-contexto-corporativo.md` (matriz oficial do **procedimento PR-0028 R005**, aprovado em 30/03/2026) e o PBIP (`SM/` = `ProjetoPbipGR/Gerenciamento da Rotina.SemanticModel/definition/`), lido em 02/12/2026.
> Regra mudou? Catálogo, réplica e teste mudam **no mesmo passo**, com a data. Divergência é reportada, não resolvida aqui.

**Estado:** **OFICIAL** = consta na R005 e o modelo faz igual · **MODELO** = como o BI faz hoje, sem norma escrita · **DIVERGENTE** = modelo ≠ norma. Testes DIVERGENTES documentam os dois comportamentos (`test_atual_*` e `test_norma_*`, ambos passam) e têm um `test_convergencia` em **skip "AGUARDANDO DECISÃO"** — não falham a suíte.

## Catálogo

| Id | Regra (negócio) | Estado | Onde vive no modelo | Fonte | Caso mínimo → esperado | Bordas testadas | Teste |
|---|---|---|---|---|---|---|---|
| R01 | DDS: 3 por semana, por Coordenador | OFICIAL | `dIndicador` (DDS Semanal=3); `HSMetaSemanal` | RN17, RN22; R005 | 1 Coordenador, semana seg–dom → 3 | Planejador → 0 | `R01_MetaDDS` |
| R02 | Inspeção de ATP, AST e Riscos Críticos: 1 por dia, Coordenador (valor da meta) | OFICIAL | `dIndicador` (Diário=1); `HSMetaDiária` | RN17, RN21; R005 | 1 Coordenador, 1 dia, ATP → 1 | — | `R02_MetaInspecoesDiarias` |
| R03 | Realizado de ATP, AST e Risco Crítico | DIVERGENTE | medidas `ATP`, `InspecaoAST`, `InspecaoRiscosCriticos` = `[InspecaoAtividade]+[ccfv]` | RN31, D02; R005 (3 entregas distintas) | Insp=10, CCFV=4 → **atual** 14/14/14; **norma (hipótese da fonte)** ATP=lista ATP 7, AST=Insp 10, RC=Insp com RISCO CRÍTICO=SIM 3 | lista ATP ignorada; só CCFV | `R03_FormulaATP_AST_RC` |
| R04 | Meta de CCFV | DIVERGENTE | `dIndicador` (CCFV 1/5/20) | RN17, D04; R005 = **2/semana** | 1 Coordenador, 1 semana → **atual** 5; **norma** 2 | equivalente mensal não está na norma | `R04_MetaCCFV` |
| R05 | Tempos e Movimentos: 1 por semana | DIVERGENTE (público) | `HSMetaSemanal` (ramo T&M = todas as funções); `HSMetaMensal` devolve `[HSMetaSemanal]` | RN22, RN39, D04; R005 = 1/semana, **Coordenador** | Planejador, 1 semana → **atual** 1; **norma** 0 | mensal = nº de semanas do mês (mar/26 → 6, jan → 5), tabela diz 4 e não é usada | `R05_MetaTemposMovimentos` |
| R06 | Inova / Atitude: 2 por mês | DIVERGENTE (público) | `HSMetaMensal` (`vPropInova` = só Coordenador) | RN42; R005 = 2/mês, **Todos** | Planejador, julho → **atual** 0; **norma** 2. Coordenador → 2 | — | `R06_MetaInova` |
| R07 | Notificação de Perigo e PARE: 1 por pessoa por mês, qualquer função | MODELO (sem meta na R005) | `HSMetaMensal`/`HSMetaSemanal` = `COUNTROWS(dResponsavel)`; `MetaNotificao/Pare` = meses × pessoas | RN37, D04 | 3 pessoas, 3 meses → `HSMetaMensal` 3; `MetaNotificao/Pare` 9 | semanal também = nº de pessoas | `R07_MetaNotificacaoPARE` |
| R08 | Dia útil | DIVERGENTE | `Dcalendario[DiaUtil]` = seg–sex **ou** feriado | RN13, D01. R005 não define; "norma" = leitura usual/recomendação D01 | 2026 → **atual** 262; **proposta** 249 | Tiradentes (terça) útil; 15/11 domingo vira útil; sábado comum 0; tabela por mês | `R08_DiaUtil` |
| R09 | Semana do mês: começa na segunda; S1 = dia 1 até o 1º domingo; rótulo sem mês | MODELO | `Dcalendario[Semana do Mês]` | RN14, D07 | 01/02/2026 (domingo) → S1; 02/02 → S2 | mês começando na segunda; 31/03 → S6; mar/ago/nov com 6 semanas; 63 no ano; jan+fev fundem em 5 rótulos | `R09_SemanaDoMes` |
| R10 | Meta diária = (dias do filtro − datas justificadas) × Σ Diário, só Coordenador, todos os dias corridos | MODELO | `HSMetaDiária` | RN21, D04 | 1 Coordenador, jan/26, ATP → 31 | justificativa duplicada conta 1 (EXCEPT); sem indicador = 4/dia; Planejador 0; período vazio 0 | `R10_MetaDiaria` |
| R11 | Meta semanal: Semanal × Σ semanas (dias − **linhas** justificadas)/dias; semana partida vale inteira | MODELO | `HSMetaSemanal` | RN22, D05, D07 | DDS, fev/26 → 15 | S1 de 1 dia justificada → 12; 2 linhas na mesma data → 3×5/7; jan+fev → 15 (não 30) | `R11_MetaSemanalJustificativa` |
| R12 | Meta mensal com desconto de justificativa: Mensal × Σ mês (dias úteis − linhas justificadas)/dias úteis | MODELO | `HSMetaMensal` | RN19, RN23, D05 | ATP, nov/26, sem justificativa → 20 | justificativa no sábado desconta (20×21/22); mais justificativas que dias úteis → negativa; 2 meses DDS → 24; Planejador 0 | `R12_MetaMensalJustificativa` |
| R13 | Meta mensal alternativa: todas as funções, dias corridos, datas justificadas distintas | MODELO | `HSMensal`, `HSProporcao` | RN24, D03 | Planejador, nov/26, 1 sábado justificado (2 linhas) → 20×29/30 | difere de `HSMetaMensal` no mesmo caso | `R13_MetaMensalAlternativa` |
| R14 | Justificativa = qualquer célula não vazia da grade pessoa × dia | MODELO | `JustificativaGerenciamento` (Unpivot) | RN18, D05 | "Férias" → conta; vazio → não | célula " " conta; sábado conta | `R14_JustificativaValida` |
| R15 | Ícones e precedência | MODELO | `IconMensal`, `IconSemanal`, `IconDia`, `CorHS*` | RN27, RN30, D06 | Real=meta=20 com justificativa → Mensal **OK**, Dia/Semana **JUSTIFICADO** | real = meta é OK; Planejador sem justificativa → DESCONSIDERAR; com justificativa → JUSTIFICADO; >1 função no contexto → PENDENTE; 1 dia justificado marca o mês; cor 5/5 verde, 4,99/5 vermelho | `R15_IconesPrecedencia` |
| R16 | Meta Dinâmica: semanas selecionadas < semanas do mês → semanal; senão mensal | MODELO | `Meta Dinâmica`, `Variação Dinâmica` | RN25 | 2 de 5 → semanal | 5 de 5 → mensal; 5 de 6 → semanal | `R16_MetaDinamica` |
| R17 | Sinal da variação | MODELO | `VariaçãoMensal` = real − meta; `VariaçãoDiario`/`VariaçãoSemanal` = meta − real | RN29, D08 | real 3, meta 5 → mensal −2; diário/semanal +2 | sobra; zero igual nos dois | `R17_SinalVariacao` |
| R18 | % de aderência por cadência, sem teto | MODELO | `%HSDiário`, `%HSSemanal` (DIVIDE, alt 0); `%HSMês` (divisão `/`) | RN28 | 30/20 → 150% | meta 0: diário 0; mês +∞ (3/0) e NaN (0/0) | `R18_PercentuaisHS` |
| R19 | Teto de 100% | MODELO | `%Aderencia Indicador` (MIN(...,1)); `%AderenciaNOTIFICAO` sem teto; `%AderenciaPARE` teto só na média | RN28, D24 | 30/20 → 100% | meta 0 → 0% (DIVIDE→BLANK, MIN(BLANK,1)=0); Notif [5,0,0,0] → 125%; PARE → 100% (por pessoa seria 25%) | `R19_Teto` |
| R20 | Aderência ponderada = Σ peso × MIN(real/meta,1) ÷ Σ peso; pesos todos 10% (soma 90%) | MODELO | `%Aderencia Ponderada`; `dIndicador[Peso]` | RN28, D21 | DDS 12/12 + CCFV 10/20 → 75% | teto antes de ponderar (24/12 + 0/20 → 50%); indicador com meta 0 entra como 0 | `R20_AderenciaPonderada` |
| R21 | Realizado sem indicador = 4×Inspeções + 3×CCFV + DDS + T&M (dupla contagem) | MODELO | `HSRealizado` (ramo padrão) | RN26, D02, D22 | Insp 10, CCFV 4, DDS 3, TM 2 → 57 (não 19) | tudo zero → 0 | `R21_RealizadoSemIndicador` |
| R22 | % Treinamento | DIVERGENTE | `%Treinamento` = COALESCE(DIVIDE(OK, Vencidos), 1) | RN45, D09; R005 = 100% mensal, fórmula não definida | 3 OK + 1 Vencido → **atual** 300%; **candidata** OK ÷ total 75% | sem vencido → 100%; vazio → 100%; só vencidos → 0%; "A vencer" ignorado | `R22_PctTreinamento` |
| R23 | Férias concluídas: hoje > Fim e Status ≠ "Marcar"; % = concluídas ÷ linhas | MODELO (R005: 100% anual, fórmula não definida) | `Ferias[Status 2]`, `%Ferias` | RN49, RN50 | fim ontem → Concluido | fim = hoje → Pendente; "marcar" → Pendente; **fim vazio → Concluido** (ver achado A1); nome vazio não conta no numerador | `R23_Ferias` |
| R24 | Exclusões de pessoas: M remove "Cardim, Mauro (Contratada-C)" e "Falcão, Iara S"; relatório remove vazio e "Camargo, Igor B" | MODELO | `dResponsavel` (M); filtro de relatório | RN03, RN06, D12, D13 | "Falcão, Iara S" → fora | M sensível a caixa; "Camargo" fica no cadastro e sai no relatório; vazio/None fora. **Exclusões por página (RN09) não estão na réplica** | `R24_ExclusoesDePessoas` |
| R25 | Vínculo registro → pessoa (e-mail do autor; matrícula em Notificação/PARE); órfão fica fora | MODELO | M de CCFV e Inova; relacionamentos; `notificacao/pare[ID]` | RN02, RN03, D19 | CCFV "usuario@exemplo.com" → usuario@exemplo.com | CCFV com espaço → órfão; Inova com maiúscula → descartado (D19); relacionamento ignora caixa; matrícula inexistente → fora | `R25_VinculoRegistroPessoa` |
| R26 | Filtros de ano: [Ano]=2026 em ATP, CCFV, DDS, Inspeção, T&M, Notificação/PARE; Inova e Treinamento sem filtro; calendário = anos da ATP | MODELO | passos M `Linhas Filtradas`; `Dcalendario` | RN01, RN11, D16, D17 | 01/01/2026 → entra | 31/12/2025 e 01/01/2027 → fora; data vazia → fora; Inova 2025 entra; ATP só 2026 → 365 dias; 2025+2026 → 730; ATP vazia → erro | `R26_FiltrosDeAno` |
| R27 | Notificação = Ferramenta "Notificação de Perigo"; PARE = "Pare" | MODELO | `InspecaoNOTIFICACAO`, `InspecaoPARE` | RN36 | "Pare" → PARE | "PARE" também conta (DAX sem caixa); vazio não conta | `R27_FerramentaNotificacaoPARE` |
| R28 | Inova exclui Status "Cancelado" e "Rascunho" | MODELO (status elegível não definido) | M `InovEmpresaX/Atitude` | RN40 | "Cancelado" → fora | "cancelado" fica (M sensível a caixa); status vazio fica | `R28_StatusInova` |
| R29 | De-para de contratada (Notificação/PARE) e aparo | MODELO | M `notificacao/pare` | RN36 | "CONTRATADA-D" → "CONTRATADA-D" | " CONTRATADA-I " → "CONTRATADA-I"; troca de trecho ("CONTRATADA-G LTDA" → "CONTRATADA-G LTDA"); minúscula não troca | `R29_ContratadaDePara` |

## Divergências do modelo antigo — decididas em 06/12/2026 (brief §13; confirmação formal do dono R005 pendente)

| Regra | Modelo antigo | Norma / referência | Decisão → regra do modelo novo |
|---|---|---|---|
| R03 | ATP = AST = RC = Inspeções + CCFV | R005: 3 entregas distintas, 1/dia cada | D-2 (transição) → R37 |
| R04 | CCFV 1/dia, 5/semana, 20/mês | R005: 2/semana | D-1: 2/semana → R32, R34 |
| R05 | T&M cobrado de todas as funções | R005: Coordenador | D-6: só Coordenador → R33 |
| R06 | Inova cobrado só de Coordenador | R005: Todos | D-6: Todos → R33 |
| R08 | Feriado conta como dia útil (262 em 2026) | leitura usual / D01: 249 (R005 não define) | D-4: 249 em 2026 → R30 |
| R22 | OK ÷ Vencidos (pode passar de 100%) | R005: 100% mensal, fórmula não definida | D-7: pessoas sem vencido ÷ pessoas → R42 |

## Achados desta revisão (02/12/2026)

- **A1 — Documento × modelo (R23):** o doc 01 (RN49) diz que férias sem data de fim ficam "Pendente". Pela semântica do DAX, `TODAY() > BLANK` é verdadeiro, então a coluna `Status 2` deve dar **"Concluido"** quando `Fim` está vazio e o Status ≠ "Marcar". Conferir no Desktop antes de corrigir o documento.
- **A2 — Doc 06 × modelo (R05, R06):** o doc 06 marca T&M e Inova como "Coerente" com a R005. O **valor** da meta coincide, mas o **público** não: o modelo cobra T&M de todas as funções (R005: Coordenador) e Inova só de Coordenador (R005: Todos). Classificados como DIVERGENTE (público).
- **A3 — Fora da réplica:** listas de exclusão por página (RN09/D12), formatação de medidores (D11) e as medidas legadas (D23) não estão testadas.
- Bordas que dependem da semântica do DAX (MIN com BLANK em R19/R20; `/` com zero em R18; comparação sem caixa em R25/R27) estão rotuladas na réplica e devem ser conferidas no Desktop.

## Modelo v2 (RotinaV2) — regras decididas (06/12/2026)

Implementação: M/DAX em `RotinaV2/Rotina.SemanticModel` (ver `decisoes/data-model.md` e `decisoes/measures-catalog.md`); réplica `qualidade/scripts/regras_v2.py`; testes `R30_*`…`R46_*`. **PREMISSA** = escolha técnica do especialista-dados que o usuário precisa confirmar (lista em `decisoes/data-model.md` §Premissas).

| Id | Regra | Decisão | Onde vive no modelo novo | Caso mínimo → esperado | Bordas testadas | Substitui |
|---|---|---|---|---|---|---|
| R30 | Dia útil = seg–sex e não feriado **confirmado** da tabela `Feriados` | D-4 | `dCalendario[DiaUtil]` (M) | 2026 → 249 | Tiradentes; feriado no domingo; candidato "A confirmar" não conta; 2027 (Carnaval, Sexta Santa, Corpus Christi); por mês | R08 |
| R31 | Semana ISO 8601 (seg–dom; ano da quinta-feira) | D-4 | `dCalendario[AnoSemanaISO]` (M) | 23–29/11/2026 → 2026-S48 | 01/01/2027 = 2026-S53; bate com `isocalendar` de dez/2025 a jan/2028 | R09 |
| R32 | Metas da R005 em tabela com vigência (de/até); desde 01/01/2026 | D-1 | `config/Metas.xlsx` › `stgMetas` → `fMetaDia` | CCFV 2/sem; Inova 2/mês Todos; sem meta para Notificação/PARE | troca de vigência no meio do ano não reescreve o passado | R02, R04, R07 |
| R33 | Público por função (`Coordenador`, `Todos`, lista com `;`) | D-6 | `fMetaDia` (M) | T&M: Planejador sem meta; Inova: Planejador 2/mês | caixa/espaço; público vazio | R05, R06 |
| R34 | Cota por dia útil (Diária = Q; Semanal = Q ÷ dias úteis da semana ISO; Mensal = Q ÷ dias úteis do mês); meta do período = Σ cotas até a data de referência | D-1/D-4 + **PREMISSA P1/P2** | `fMetaDia[Cota]`; `[Meta Bruta]`, `[Meta Descontada]` | ATP nov/26 → 19 | semana com feriado ainda vale 3 DDS; semana partida nov/dez (0,4 + 1,6); corte na data de referência; entrada/saída/participa | R10, R11, R12, R13, R16 |
| R35 | Dia útil justificado (motivo com `DescontaMeta` = SIM) sai da meta; fim de semana/feriado sem efeito | D-5 | `fMetaDia[Justificado]` (M) | 1 dia de férias em nov → ATP 18 | motivo que não desconta; duplicata; semana toda justificada → 0 | R10–R12, R14 |
| R36 | Texto livre → categoria (aparar, NBSP, minúsculas, sem acento, espaços, ponto final); texto novo = `NAO_MAPEADO` (desconta e avisa) | D-5 + **PREMISSA P5** (de-para proposto) | `fnDobra` + `config/Motivos.xlsx` › `stgJustificativa` | "Atestado Médico" → SAUDE | "Férias de Celina" → APOIO; texto novo; célula em branco | R14 |
| R37 | Realizado: ATP = lista ATP (crédito ao Aprovador); AST = toda inspeção; RC = inspeção com risco crítico = SIM; Notificação/PARE pela Ferramenta | D-2/D-3 + **PREMISSA P3** (Aprovador) | `fRegistroRotina` (M) | 10 inspeções, 3 SIM → AST 10, RC 3 | " sim "; NÃO/NA/vazio; "PARE"/"Pare"; apelido do aprovador | R03, R21, R27 |
| R38 | Status OK > Justificado > Pendente por pessoa × indicador; sem meta = vazio | D-5 | `[Status]` | real = meta → OK | bateu com justificativa → OK; tudo justificado e nada feito → Justificado; 1,99 de 2 → Pendente | R15 |
| R39 | Variação = Realizado − Meta descontada (negativo = falta) em todas as cadências | D-5/K3 | `[Variação]` | 3 − 5 → −2 | realizado vazio; sem meta | R17 |
| R40 | Aderência de um indicador = Σ MIN(real, meta) ÷ Σ meta (teto por pessoa); sem índice consolidado | D-5 | `[Aderência]` | 30/20 → 100% | sobra de um não cobre falta de outro; meta 0 → vazio | R18, R19, R20 |
| R41 | Notificação e PARE: só contagem, sem meta nem status | D-3 | `dIndicador` sem linha em `Metas` | — | nenhuma cota gerada | R07 |
| R42 | % Treinamento = pessoas sem vencido ÷ participantes ativos na data da foto; foto = mais recente ≤ fim do período | D-7 | `[% Treinamento]`, `fTreinamentoFoto` | 4 pessoas, 1 vencida → 75% | não participa; saiu antes da foto; sem foto; `data_pt` | R22 |
| R43 | Só participantes, dentro de [entrada, saída]; sem exclusão por nome | D-6 | `stgPessoasRotina` → todas as fatos | registro antes da entrada → fora | fronteiras; pessoa fora do cadastro; `fnSim` | R24 |
| R44 | Inova: remetente; exclui Cancelado/Rascunho sem diferenciar caixa | D-6 (status elegível a confirmar) | `fRegistroRotina` (ramo Inova) | "cancelado" → fora | status vazio conta | R28 |
| R45 | Chave da pessoa = e-mail aparado em minúsculas; matrícula como texto | D-6 | `fnChave`, `fnTexto` | " usuario@exemplo.com" → usuario@exemplo.com | NBSP; número F0001.0 → "F0001" | R25 |
| R46 | 1 arquivo (o mais recente) por fonte; trava de colunas; período = AnoInicio..AnoFim (0 = ano atual) | D-7 | `fnArquivoRecente`, `fnTrava`, parâmetros | (50) e (51) → (51) | arquivo `~$`; nenhum arquivo; virada para 2027 | R26 |

R27 e R29 (de-para de contratadas) não têm equivalente: o modelo novo não carrega a contratada de Notificação/PARE (coluna sem pergunta de negócio na v1).
