# Proposta de modelo — Controle de Andaimes (EMPRESAX)

> **Versão 2.3 — 05/12/2026**: diretorias fixas **REFINARIA, PORTO, REDUÇÃO e PAE** (sem OUTRAS); ALMOXARIFADO e OFICINA CENTRAL da Planilha2 vão para REFINARIA; **classificação de cobrança** como categoria própria e **pesquisa por TAG** (decisões do usuário de 05/12). Base anterior (v2.2): regras decididas pelo usuário (`discovery/decisoes-colunas.md`) + decisões de 05/12 depois do protótipo: **DIRETORIA é a dimensão principal** (Origem/arquivo vira coluna técnica oculta); o que se chamava **C.C passa a se chamar ÁREA**, e **a Área é exatamente o texto da fonte — nenhum nome é renomeado ou unificado** (a padronização da v2.1 foi desfeita por decisão do usuário). A tabela `DeParaArea` só atribui a Diretoria. Versões anteriores: `_backup/2026-12-03-regras-decididas/` (v1), `_backup/2026-12-05-diretoria-area/` (v2), `_backup/2026-12-05-areas-sem-renomear/` (v2.1), `_backup/2026-12-05-pae-classificacao-tags/` (v2.2). Ainda **não há PBIP**: nada foi gravado em modelo ou relatório. Itens **A CONFIRMAR** são só os que continuam em dúvida (12). Réplica das regras: `qualidade/scripts/replica_v2.py` (+ `regras_andaimes.py`, testes em `qualidade/regras/test_regras_andaimes.py`). Texto da página DOCUMENTAÇÃO: `modelagem/documentacao-regras.md`.

## 1. Decisões que o modelo implementa

| Tema | Regra no modelo | Onde |
|---|---|---|
| Fontes | Lê o **arquivo atual** da Refinaria (`Financeira_Refinaria`) e da Redução (`Financeira_Redução`) por **caminho fixo** (parâmetro). Cada arquivo é a versão acumulada do ano; **não há empilhamento de arquivos mensais**. A crua é a fonte da verdade. | 2, 6.2 |
| Diretoria | **Dimensão principal para o usuário**: lista fixa **REFINARIA, PORTO, REDUÇÃO, PAE** (não existe OUTRAS). REFINARIA/PORTO/PAE vêm da Planilha2; REDUÇÃO = arquivo da Redução inteiro. **ALMOXARIFADO e OFICINA CENTRAL** (fora do arquivo da Redução) pertencem à **REFINARIA** (decisão de 05/12; na Planilha2 estão como PAE). PAE fica na dimensão e nos filtros mesmo sem linhas em 2026 (só histórico 2023–2025). Refinaria e Redução somam no faturamento do mês. `Origem` (qual arquivo) fica só como coluna técnica oculta, para conferência. | `Dim_Area`, 5.6 |
| Ciclo | FECHAMENTO = mês medido; ciclo de 21 do mês anterior a 20 do mês. Mês fechado não é editado. | calendário, idade |
| SPOT | **Entra no valor** (grupo próprio SPOT); **fica fora** da contagem de andaimes e do ml físico. | `Dim_GrupoCobranca` |
| Linha 6037 (set/26) | METRAGEM 6.482 → 22,63 ml (soma das peças) e VALOR 106.953,49 → 1.008,98, pela **tabela `Correcoes`** do modelo (o arquivo cru não é editado; ele é substituído todo mês). | 5.4, 6.4 |
| Redução | Entra inteira; DIRETORIA = REDUÇÃO; **Área** = ÁREA crua, como está escrita. | 5.6, 6.5 |
| Refinaria/Porto | **Área** (= coluna FUNCAO) e DIRETORIA pelo de/para SOLICITANTE da aba **Planilha2** da Base geral (nome sem acento, maiúsculo, espaço único); sem de/para → ÁREA crua. **A Área exibida é o texto da fonte** ("CC: 0101 - MANUTENÇÃO" continua assim); só saem espaços invisíveis das bordas para casar chaves. A `DeParaArea` dá a Diretoria de cada Área. Nomes ambíguos → **A CONFIRMAR** (tabela `DeParaAjustes`). | 5.5, 6.5 |
| Base geral | Só para comparação, de/para (Planilha2) e **histórico 2023–2025 congelado** (tendência). | 2 |
| Andaime / Asset | Cada linha = um andaime cobrado de um asset (TAG). **Andaimes = linhas exceto SPOT.** Dimensão Asset = TAG. | medidas |
| Classificação de cobrança | A CLASSIFICAÇÃO da fonte, normalizada (HR NORMAL → HORA NORMAL, HR EXTRA → HORA EXTRA), é **categoria própria** de filtro e eixo, além do Grupo de cobrança (que junta classificação e tipo de serviço). Em 2026: HORA NORMAL, RECOBRANÇA, FIXO, SPOT, HORA EXTRA, HH NORMAL AUT, NOTURNO EX, NOTURNO. AJUSTE e DESMONTAGEM são TIPO DE SERVIÇO (aparecem no Grupo, não na Classificação). | 4, 5.7 |
| Pesquisa por TAG | Chave de busca = TAG normalizada (aparada, maiúscula, espaço único, sem NBSP); exibe o texto original da fonte (`TagFonte`). | 4, 5.3 |

## 2. Fontes e carga

```
SharePoint (site TIMEPLAN) › Shared Documents › PLAN-REF › Planejamento › Andaimes › Fechamento › Contratada-C 2026
  ├── PLANILHA FINANCEIRA ANDAIME REF. 2026.xlsm          → tabela Financeira_Refinaria (substituído todo mês, acumulado no ano)
  ├── PLANILHA FINANCEIRA ANDAIME REDUÇÃO - 2026.xlsm     → tabela Financeira_Redução   (idem; nome fixo — ver risco R2)
  ├── Base geral de andaime 1.xlsx                         → aba Planilha2 (de/para), só leitura
  └── Historico/Historico_BD_2023_2025.xlsx                → congelado, gerado 1× da aba BD (FECHAMENTO < 01/01/2026)
```

Pasta e nomes exatos: **configuração a confirmar com o dono dos arquivos** (a cópia local `db_box/` é só análise e testes). O caminho de cada arquivo é um **parâmetro** — trocar o arquivo não exige mexer nas consultas, e o parâmetro pode ser alterado no Serviço (Configurações do modelo semântico).

| Parâmetro (`expressions.tmdl`) | Valor proposto |
|---|---|
| `SiteUrl` | `https://contoso.sharepoint.com/teams/TIMEPLAN` |
| `ArquivoREF` | `Shared Documents/PLAN-REF/Planejamento/Andaimes/Fechamento/Contratada-C 2026/PLANILHA FINANCEIRA ANDAIME REF. 2026.xlsm` |
| `ArquivoRED` | `…/Contratada-C 2026/PLANILHA FINANCEIRA ANDAIME REDUÇÃO - 2026.xlsm` |
| `ArquivoBaseGeral` | `…/Contratada-C 2026/Base geral de andaime 1.xlsx` |
| `ArquivoHistorico` | `…/Contratada-C 2026/Historico/Historico_BD_2023_2025.xlsx` |
| `DataCorteHistorico` | 01/01/2026 (antes = histórico; a partir = arquivos crus) |

Princípios de carga (regra do projeto "otimizar sempre"):
- `SharePoint.Contents` navegando direto à pasta pelos segmentos do caminho (nunca `SharePoint.Files` do site).
- **Cada arquivo é aberto uma vez**, só pela consulta `Fato_Cobranca` (via consultas de staging sem carga). Dimensões **não** releem fonte: `Dim_Area` e `Dim_Asset` são tabelas DAX `DISTINCT` da fato; `Dim_GrupoCobranca`, `Dim_FaixaIdade`, `Correcoes`, `DeParaAjustes` e `DeParaArea` são tabelas fixas (`#table`) no modelo; `Dim_Calendario` é gerada por lista de datas.
- Lê a **tabela do Excel** (não a aba), **seleciona as colunas e filtra FECHAMENTO não nulo logo depois de abrir**, tipa cedo; buscas por `Record.FromList`/`List.Buffer` — nenhuma junção linha a linha (`Table.NestedJoin`).
- **Trava de cabeçalhos** (`ColunasObrigatorias`) por tabela: coluna essencial faltando = **erro na atualização** com a lista do que falta (nunca coluna vazia em silêncio).
- Import, atualização completa mensal (~3,1 mil linhas/ano + 9 mil históricas). Sem incremental.

**Virada do ano (risco R1):** em jan/2027 o arquivo passa a ser "2027" e o 2026 sairia do modelo. Proposta: no fechamento de dez/2026, a versão final dos dois arquivos de 2026 vai para `Historico/` e entra como parâmetros `ArquivoREF_2026`/`ArquivoRED_2026` (ano fechado, mesma consulta), ou é congelada como o histórico da BD. Decidir até dez/2026.

## 3. Esquema estrela

```
                          Dim_Calendario (diária, tabela de datas)
                                 │ Data → Fechamento
Dim_Area ───────1───N─┐         │
 (ChaveArea = Diretoria|Área)        ▼
Dim_Asset (TAG) ─1─N── Fato_Cobranca ──N─1── Dim_GrupoCobranca (Grupo)
                       (1 linha = 1 andaime  ──N─1── Dim_FaixaIdade (Faixa)
                        cobrado no mês)
Tabelas soltas (sem relação): Correcoes, DeParaAjustes, DeParaArea, _Medidas
```

| De (1) | Para (N) | Cardinalidade | Filtro |
|---|---|---|---|
| `Dim_Calendario[Data]` | `Fato_Cobranca[Fechamento]` | 1:N | único |
| `Dim_Area[ChaveArea]` | `Fato_Cobranca[ChaveArea]` | 1:N | único |
| `Dim_Asset[TAG]` | `Fato_Cobranca[TAG]` | 1:N | único |
| `Dim_GrupoCobranca[Grupo]` | `Fato_Cobranca[Grupo]` | 1:N | único |
| `Dim_FaixaIdade[Faixa]` | `Fato_Cobranca[Faixa de Idade]` | 1:N | único |

Nenhum bidirecional. Data/hora automática desligada. Comentários de relacionamento ficam aqui, **não** no TMDL (`///` em relacionamento impede o Desktop de abrir).

## 4. Fato_Cobranca

**Grão:** uma linha da tabela de cobrança = **um andaime cobrado de um asset (TAG) num mês de FECHAMENTO**, numa linha de preço (grupo de cobrança). Recobrança e fixo são relançados todo mês enquanto o andaime está montado. Histórico 2023–2025 = linhas da aba BD com `Origem = "Histórico BD"` e `Grupo = "HISTÓRICO"`.

| Coluna | Tipo | Regra | Uso |
|---|---|---|---|
| Fechamento | data (dia 1) | FECHAMENTO | relação calendário |
| Origem (oculta) | texto | "Refinaria" / "Redução" / "Histórico BD" = arquivo de onde veio a linha | só conferência técnica (o usuário vê Diretoria) |
| ChaveArea (oculta) | texto | `Diretoria & "|" & Área` — Área = texto da fonte sem bordas invisíveis (6.5) | relação com `Dim_Area` |
| FonteArea (oculta) | texto | "De/para (solicitante)" / "De/para A CONFIRMAR" / "ÁREA crua (solicitante fora do de/para)" / "ÁREA crua (Redução)" / "Histórico BD" | `[Aviso]`, Documentação |
| TAG | texto | Tag/TAG aparada, maiúscula, espaço único, sem NBSP; vazia → "(SEM TAG)" (= chave de busca) | relação `Dim_Asset`, pesquisa |
| TagFonte | texto | Tag/TAG como na fonte, só sem bordas invisíveis (`fnBorda`) | exibição no detalhe da TAG |
| Grupo | texto | regra 5.1 | relação |
| Faixa de Idade | texto | 5.2 (só permanência; demais = vazio) | relação |
| Idade (meses) | inteiro | meses completos de DATA INICIO até o **dia 20** do mês de FECHAMENTO (fim do ciclo); só RECOBRANÇA/FIXO; negativo → 0 | medidas de idade |
| DataInicio | data | DATA INICIO (número ou texto dd/mm/aaaa; hora 03:00 descartada) | idade, detalhe |
| Metragem | decimal | METRAGEM (ml), **depois das correções** | ml |
| Valor | decimal | VALOR (R$), **depois das correções** | valor |
| MetragemOriginal, ValorOriginal (ocultas) | decimal | valor da fonte quando uma correção foi aplicada; senão vazio | conferência |
| Correcoes (oculta) | texto | ids aplicados, formato `;C001;C002;` | `[Status da Correção]` |
| Solicitante | texto | normalizado (aparado, maiúsculo) | detalhe |
| AreaCrua (oculta) | texto | ÁREA normalizada | conferência do de/para |
| WO, Classificacao, TipoServico, TipoAndaime, Descricao | texto | normalizados; `HR NORMAL`→HORA NORMAL, `HR EXTRA`→HORA EXTRA | detalhe/dica |
| Preco | decimal | PREÇO (R$/ml) | detalhe |
| NumeroOS, IdProjeto | texto | só Redução | detalhe |
| LinhaExcel (oculta) | inteiro | posição na tabela + linha do cabeçalho (hoje 6) | rastreio |

Descartadas: DATA FIM/HORAS (visão mensal), DIRETORIA crua (recalculada), peças (40 colunas — usadas só na conferência Python, 10), colunas `Coluna1..n`, QUANTIDADE DE TUBOS, DIAS DE MONTAGEM.

## 5. Dimensões e tabelas de regra

### 5.1 Dim_GrupoCobranca (tabela fixa `#table` — a regra de negócio vive aqui)

**Regra de atribuição (precedência, primeira que casar):**
1. CLASSIFICAÇÃO = SPOT → **SPOT**
2. TIPO DE SERVIÇO = HH ou HH EMERGÊNCIA, ou CLASSIFICAÇÃO = HH NORMAL AUT → **HH**
3. TIPO DE SERVIÇO = AJUSTE → **AJUSTE**
4. TIPO DE SERVIÇO = DESMONTAGEM → **DESMONTAGEM** (só existe na Redução)
5. CLASSIFICAÇÃO = RECOBRANÇA → **RECOBRANÇA**; CLASSIFICAÇÃO = FIXO → **FIXO** (a linha de preço cobrada manda; 22 linhas "MONTAGEM" com preço de recobrança/fixo caem aqui e aparecem no `[Aviso]`)
6. CLASSIFICAÇÃO = HORA NORMAL → **HORA NORMAL**; HORA EXTRA → **HORA EXTRA**; NOTURNO ou NOTURNO EX → **NOTURNO**
7. nada casou → **OUTRO** (aviso; hoje 0 linhas)

| Grupo | Ordem | Família | Linha do contrato / preço | Conta Andaime | Conta ml Físico | Tipo de ml | Permanência | 2026 (linhas / R$) |
|---|---:|---|---|---|---|---|---|---:|
| HORA NORMAL | 1 | Serviço no mês | linha 3 — R$ 10,00/ml (montagem/desmontagem) | sim | sim | Montado | não | 902 / 2.101.456,08 |
| HORA EXTRA | 2 | Serviço no mês | linha 4 — R$ 14,50/ml | sim | sim | Montado | não | 237 / 319.315,06 |
| NOTURNO | 3 | Serviço no mês | linhas 5/6 — R$ 11,20 (noturno) e R$ 16,80 (noturno extra) | sim | sim | Montado | não | 26 / 32.513,99 |
| AJUSTE | 4 | Serviço no mês | preço do turno da CLASSIFICAÇÃO | sim | sim | Montado | não | 114 / 51.919,30 |
| DESMONTAGEM | 5 | Serviço no mês | preço do turno da CLASSIFICAÇÃO | sim | sim | Desmontado | não | 12 / 10.828,62 |
| RECOBRANÇA | 6 | Permanência | linha 7 — R$ 1,85/ml a cada mês montado | sim | sim | Permanência | **sim** | 1.589 / 1.811.810,49 |
| FIXO | 7 | Permanência | linha 30 — R$ 4,60/ml a cada mês (andaime anterior ao contrato) | sim | sim | Permanência | **sim — A CONFIRMAR** (P1) | 476 / 611.768,01 |
| HH | 8 | Hora-homem | valor digitado (hora-homem), sem preço por ml | sim | **não — A CONFIRMAR** (metragem fictícia, 237,84 ml no ano) | — | não | 56 / 145.558,65 |
| SPOT | 9 | SPOT | valor global digitado | **não** | **não** | — | não | 5 / 407.498,14 |
| HISTÓRICO | 10 | Histórico | BD 2023–2025 (tipo não confiável: 2024 todo HORA NORMAL) | sim | sim | Histórico | não | — |
| OUTRO | 99 | Conferência | combinação desconhecida | sim | sim | — | não | 0 |

Preços: linhas do contrato observadas na fórmula do PREÇO e na aba LINHAS CONTRATO (brief H4). Se o contrato mudar de preço, só a documentação muda — o modelo soma o VALOR de cada linha, não recalcula preço.

### 5.2 Dim_FaixaIdade (`#table`)

| Faixa | Ordem | De (meses) | Até (meses) |
|---|---:|---:|---:|
| < 1 mês | 1 | 0 | 0 |
| 1 a 2 meses | 2 | 1 | 2 |
| 3 a 5 meses | 3 | 3 | 5 |
| 6 a 11 meses | 4 | 6 | 11 |
| 12 a 23 meses | 5 | 12 | 23 |
| 24 meses ou mais | 6 | 24 | — |
| Sem data | 7 | — | — |

Faixas são proposta de leitura (ajustáveis sem mexer em medida). "Idade" = meses completos de DATA INICIO até o dia 20 do mês de FECHAMENTO (ex.: início 21/10 → nov/26 = 0 mês; início 20/10 → 1 mês).

### 5.3 Dim_Calendario (M), Dim_Area e Dim_Asset (DAX)

- **Dim_Calendario**: diária de 01/01/2023 a 31/12 do ano corrente (hoje em UTC−3, `DateTimeZone.SwitchZone(DateTimeZone.UtcNow(), -3)`); colunas Data, Ano, Mês Nº, Mês (jan…dez, ordenado por Mês Nº), Ano-Mês ("2026-10"), Ano-Mês Nº (202610, ordena Ano-Mês), Início do Ciclo (dia 21 do mês anterior), Fim do Ciclo (dia 20), Mês Fechado? (Fim do Ciclo < hoje). Marcada como tabela de datas.
- **Dim_Area** (tabela calculada, não relê fonte) — **a Diretoria mora aqui** e é o primeiro nível de tudo:
  ```dax
  Dim_Area =
  ADDCOLUMNS (
      DISTINCT ( Fato_Cobranca[ChaveArea] ),
      "Diretoria", PATHITEM ( [ChaveArea], 1 ),
      "Área", PATHITEM ( [ChaveArea], 2 ),
      "Ordem Diretoria", SWITCH ( PATHITEM ( [ChaveArea], 1 ), "REFINARIA", 1, "PORTO", 2, "REDUÇÃO", 3, "PAE", 4, 9 )
  )
  ```
  Hierarquia **Diretoria › Área**; Diretoria ordenada por "Ordem Diretoria". `DISTINCT` (não `VALUES`) evita dependência da linha em branco. Hoje (2026): REFINARIA 22 áreas, PORTO 4, REDUÇÃO 17 (detalhe em `qualidade/referencia-validacao.md` B.2); PAE e CAPEX só com áreas do histórico 2023–2025. **PAE sem linha em 2026**: como `Dim_Area` nasce da fato, PAE só aparece no filtro porque o histórico entra na fato; se o filtro tiver de mostrar PAE mesmo com o ano 2026 selecionado, marcar "Mostrar itens sem dados" no segmentador (descrito para o `especialista-relatorio`). Nenhuma Área contém "|" (pré-requisito do `PATHITEM`; se surgir, trocar o separador).
- **Dim_Asset** = `ADDCOLUMNS ( DISTINCT ( Fato_Cobranca[TAG] ), "TAG (fonte)", CALCULATE ( MAX ( Fato_Cobranca[TagFonte] ) ) )` (TAG vazia já virou "(SEM TAG)" no M, para a chave nunca ser vazia). A pesquisa usa `TAG` (normalizada); "TAG (fonte)" é a grafia exibida (em 2026 só EQ-818-FL-35 tem duas grafias: "EQ-818-FL-35" e "035-Fl-032"). Plano B se o Desktop acusar dependência circular: TAG só na fato.

### 5.4 Correcoes (`#table`, carregada, sem relação — aparece na Documentação)

| Id | Origem | Fechamento | TAG | WO | DataInicio | TipoServico | Campo | ValorOriginal | ValorCorrigido | Motivo | DecididoEm | DecididoPor |
|---|---|---|---|---|---|---|---|---:|---:|---|---|---|
| C001 | Refinaria | 01/09/2026 | EQ-704-PI-67 | WO91349125 | 01/09/2026 | AJUSTE | METRAGEM | 6.482,03 | 22,63 | METRAGEM digitada no lugar da soma das peças (soma das peças × comprimento = 22,63 ml) | 03/12/2026 | usuário |
| C002 | Refinaria | 01/09/2026 | EQ-704-PI-67 | WO91349125 | 01/09/2026 | AJUSTE | VALOR | 106.953,49 | 373,32 | 22,63 ml × R$ 10,00 (HORA NORMAL) | 03/12/2026 | usuário |

Como funciona (o arquivo cru é substituído todo mês, então a correção **não** depende do número da linha):
- **Chave** = Origem | Fechamento (aaaa-mm) | TAG | WO | DataInicio | TipoServico — hoje casa exatamente 1 linha (linha 6037 do Excel).
- Só aplica se a chave casar **uma** linha **e** o valor atual for igual ao ValorOriginal (tolerância R$/ml 0,005). Se a origem já tiver sido corrigida, a correção para sozinha ("Não aplicada — conferir"), sem dupla correção.
- Efeito: set/26 Refinaria −R$ 39.434,66 e −6.459,40 ml. A medida `[Status da Correção]` e o `[Aviso]` mostram correções não aplicadas.
- Correção nova = nova linha na tabela (Power Query › "Inserir dados", no Desktop), com motivo e data — e corrigir também na origem.

### 5.5 DeParaAjustes (`#table`, carregada, sem relação)

Precede a Planilha2 para os nomes que ficam **ambíguos** depois da normalização (mesmo nome → áreas/FUNCAO diferentes). Adotada a 1ª ocorrência da Planilha2 (a área mais detalhada, que é a que o PROCV acha para a grafia mais usada) e marcada **A CONFIRMAR** (P2):

| Nome (normalizado) | Área adotada | Diretoria | Alternativa na Planilha2 | Linhas 2026 | R$ 750 | Linhas que mudam vs. PROCV exato |
|---|---|---|---|---:|---:|---|
| GERALDO AMORIM | CALCINAÇÃO MANUTENÇÃO | REFINARIA | "GERALDO AMORIM " → CALCINAÇÃO | 215 | 110.302,10 | 5 / R$ 1.123,82 |
| DENIS LOBO | DIGESTÃO PROCESSO | REFINARIA | "DENIS LOBO " → DIGESTÃO | 300 | 224.129,91 | 5 / R$ 502,51 |
| JOSE SALES | DIGESTÃO MANUTENÇÃO | REFINARIA | "JOSÉ SALES" → DIGESTÃO OPERAÇÃO (colide só porque o acento é removido; pode ser outra pessoa) | 16 | 13.505,49 | 1 / R$ 397,29 |

Os três estão na diretoria REFINARIA nas duas opções → **o total por diretoria não muda**; muda só a Área de 11 linhas (R$ 2.023,61). MOISÉS/MOISES colidem mas apontam para a mesma Área (sem conflito).

### 5.6 DeParaArea (`#table`, editável, carregada, sem relação) — Área → Diretoria

**Decisão do usuário (05/12/2026): não mudar o nome das Áreas.** A Área exibida é exatamente o texto da fonte (FUNCAO da Planilha2 para Refinaria/Porto; ÁREA crua na Redução e nas linhas sem de/para). Só saem espaços e caracteres invisíveis das bordas (espaço, NBSP, tabulação, quebra de linha), para casar chaves. Maiúsculas/minúsculas, acentos, prefixos "CC: nnnn -" e grafias variantes ficam como estão. A v2.1 (padronização, unificação e código separado) foi desfeita.

A `DeParaArea` serve **só para atribuir a DIRETORIA** a cada Área. Uma linha por Área de cada fonte:

| Coluna | Conteúdo |
|---|---|
| Fonte | "Planilha2" (FUNCAO do de/para) / "Refinaria (ÁREA crua)" (solicitante fora do de/para) / "Redução" |
| Área | texto da fonte, sem bordas invisíveis (é também o que aparece no relatório) |
| Diretoria original | Planilha2: a DIRETORIA da linha; Refinaria (ÁREA crua): a diretoria da mesma Área na Planilha2, senão PORTO se contém "PORTO" (sem distinguir maiúsculas), senão REFINARIA; Redução: REDUÇÃO |
| Diretoria | exibida: REFINARIA / PORTO / REDUÇÃO / PAE (= a da fonte), **exceto ALMOXARIFADO e OFICINA CENTRAL fora da Redução → REFINARIA** (decisão de 05/12). No histórico aparece ainda CAPEX (A CONFIRMAR). |

Carga inicial gerada pela réplica: 55 linhas (`dados.json › depara_area`). Área que não estiver na tabela recebe a Diretoria pela mesma regra de "Diretoria original" e entra no `[Aviso]` ("área nova fora da DeParaArea"); a correção é acrescentar a linha (Power Query › Inserir dados).

**Áreas com grafia quase igual — só informação, NÃO unidas** (mesma diretoria; comparação sem acento/maiúsculas, sem "/ " e sem plural):

| Diretoria | Grafias (linhas / R$ 750) |
|---|---|
| PORTO | "PORTO" (16 / 25.114,40) × "porto" (3 / 1.962,15) |
| REDUÇÃO | "ELETRODOS CHUMBAMENTO DE ANODOS" (32 / 17.994,56) × "ELETRODOS CHUMBAMENTOS DE ANODOS" (31 / 22.047,27) |
| REDUÇÃO | "ELETRODOS MPR/MANUTENÇÃO" (12 / 7.866,47) × "ELETRODOS MPR/ MANUTENÇÃO" (28 / 20.090,96) |

Também convivem áreas de nível diferente (PRECIPITAÇÃO × PRECIPITAÇÃO MANUTENÇÃO PROCESSO, DIGESTÃO × DIGESTÃO PROCESSO, "PORTO" × "CC: 0101 - MANUTENÇÃO"…), como vêm da fonte. Na Redução, as áreas PAE, OFICINA CENTRAL e ALMOXARIFADO CENTRAL ficam em REDUÇÃO (a Redução entra inteira). **Remapeado para REFINARIA (05/12):** 2026 — ALMOXARIFADO 6 linhas / R$ 726,12 e OFICINA CENTRAL 4 linhas / R$ 1.097,91 (jun–nov), total 10 linhas / R$ 1.824,03; histórico 2023–2025 — 11 linhas / R$ 1.661,32 (só as que eram PAE; as da Redução ficam REDUÇÃO). Depois disso **PAE não tem nenhuma linha em 2026**.

### 5.7 Classificação de cobrança

Coluna `Fato_Cobranca[Classificacao]` (normalizada) usada direto como segmentador/eixo (8 valores em 2026, baixa cardinalidade; não precisa de dimensão). Ordem sugerida por valor: HORA NORMAL, RECOBRANÇA, FIXO, SPOT, HORA EXTRA, HH NORMAL AUT, NOTURNO EX, NOTURNO, (VAZIA). Linhas sem classificação (histórico) → "(VAZIA)". As medidas existentes (`[Valor (R$)]`, `[Andaimes]`, `[ml Físico]`) funcionam por classificação sem medida nova. Se o usuário quiser juntar grafias no futuro, o lugar é corrigir na fonte (Planilha2/planilha da Redução), não no modelo.

## 6. Power Query (M) — esqueleto

### 6.1 Funções

```m
// fnTexto — aparar, maiúsculas, sem NBSP/controle, espaço único; vazio -> null
(v as any) as nullable text =>
    if v = null then null else
    let t = Text.Upper(Text.Clean(Text.Replace(Text.From(v, "pt-BR"), "#(00A0)", " "))),
        u = Text.Combine(List.Select(Text.Split(t, " "), each _ <> ""), " ")
    in if u = "" then null else u

// fnBorda — só tira espaços/caracteres invisíveis das BORDAS (Área: o texto da fonte não é renomeado — decisão 05/12/2026)
(v as any) as text =>
    if v = null then "" else Text.Trim(Text.From(v, "pt-BR"), {" ", "#(00A0)", "#(tab)", "#(cr)", "#(lf)", "#(200B)", "#(FEFF)"})

// fnChaveNome — fnTexto + sem acento (chave do de/para de SOLICITANTE; não se aplica à Área)
(v as any) as nullable text =>
    let t = fnTexto(v),
        Pares = {{"Á","A"},{"À","A"},{"Â","A"},{"Ã","A"},{"Ä","A"},{"É","E"},{"Ê","E"},{"È","E"},{"Í","I"},{"Ì","I"},
                 {"Ó","O"},{"Ô","O"},{"Õ","O"},{"Ò","O"},{"Ú","U"},{"Ü","U"},{"Ù","U"},{"Ç","C"}}
    in if t = null then null else List.Accumulate(Pares, t, (s, p) => Text.Replace(s, p{0}, p{1}))

// fnNumero — número, ou texto pt-BR ("R$ 1.003,04", "16,5")
(v as any) as nullable number =>
    if v = null then null else if Value.Is(v, type number) then v else
    try Number.FromText(Text.Remove(Text.From(v), {"R", "$", " ", "#(00A0)"}), "pt-BR") otherwise null

// fnData — data, data+hora (03:00 de importação), número de série ou texto dd/mm/aaaa
(v as any) as nullable date =>
    if v = null then null
    else if Value.Is(v, type date) then v
    else if Value.Is(v, type datetime) then Date.From(v)
    else if Value.Is(v, type number) then Date.From(v)
    else try Date.FromText(Text.Start(Text.Trim(Text.From(v)), 10), [Culture = "pt-BR"]) otherwise null

// fnArquivo — binário de um arquivo pelo caminho fixo, navegando pasta a pasta (sem SharePoint.Files)
(Caminho as text) as binary =>
    let Partes = Text.Split(Caminho, "/"),
        Pasta  = List.Accumulate(List.RemoveLastN(Partes, 1), SharePoint.Contents(SiteUrl, [ApiVersion = 15]),
                                 (t, s) => t{[Name = s]}[Content])
    in Pasta{[Name = List.Last(Partes)]}[Content]

// fnLerTabela — abre a TABELA, trava de cabeçalhos, seleciona, filtra e renomeia cedo
(Arquivo as binary, NomeTabela as text, Mapa as list, Origem as text, LinhaCabecalho as number) as table =>
let
    Livro    = Excel.Workbook(Arquivo, true, true),
    Achada   = Table.SelectRows(Livro, each [Kind] = "Table" and [Name] = NomeTabela),
    Dados    = if Table.RowCount(Achada) = 1 then Achada{0}[Data]
               else error Error.Record("Fonte", Origem & ": tabela " & NomeTabela & " não encontrada no arquivo"),
    Obrig    = List.Transform(Mapa, each _{0}),
    Faltando = List.Difference(Obrig, Table.ColumnNames(Dados)),
    Checado  = if List.IsEmpty(Faltando) then Dados
               else error Error.Record("ColunasObrigatorias", Origem & " — faltam: " & Text.Combine(Faltando, ", ")),
    Sel      = Table.SelectColumns(Checado, Obrig),
    ComLinha = Table.AddIndexColumn(Sel, "LinhaExcel", LinhaCabecalho + 1, 1, Int64.Type),
    ComFech  = Table.SelectRows(ComLinha, each [FECHAMENTO] <> null),       // linhas vazias do fim da tabela saem aqui
    Ren      = Table.RenameColumns(ComFech, List.Select(Mapa, each _{0} <> _{1})),
    ComOrig  = Table.AddColumn(Ren, "Origem", each Origem, type text)
in
    ComOrig
```

### 6.2 Staging (sem carga) — trava `ColunasObrigatorias`

| Consulta | Tabela | Colunas obrigatórias → nome no modelo |
|---|---|---|
| `Stg_REF` | `Financeira_Refinaria` (`ArquivoREF`) | FECHAMENTO→Fechamento, Tag→TAG, WO, TIPO DE SERVIÇO→TipoServico, TIPO DE ANDAIME→TipoAndaime, CLASSIFICAÇÃO→Classificacao, DATA INICIO→DataInicio, SOLICITANTE→Solicitante, ÁREA→AreaCrua, DESCRIÇÃO DA ATIVIDADE→Descricao, METRAGEM (ml)→Metragem, PREÇO (R$/ml)→Preco, VALOR (R$)→Valor |
| `Stg_RED` | `Financeira_Redução` (`ArquivoRED`) | idem, com TAG→TAG, DESCRIÇÃO→Descricao, N° OS→NumeroOS, ID PROJETO→IdProjeto |
| `Stg_DePara` | aba `Planilha2` (`ArquivoBaseGeral`) | NOME, FUNCAO (= Área), DIRETORIA — cabeçalho localizado pela célula "NOME" (hoje E5); nome duplicado depois de normalizar com áreas diferentes e **sem** linha em `DeParaAjustes` = erro na atualização |
| `Stg_Historico` | tabela do arquivo congelado | FECHAMENTO, SOLICITANTE, C.C, TAG, WO, DESCRIÇÃO, DATA, TIPO, QUANT ml, Valor R$/ml, VALOR TOTAL, DIRETORIA; filtra FECHAMENTO < `DataCorteHistorico` |

```m
// Stg_REF
fnLerTabela(fnArquivo(ArquivoREF), "Financeira_Refinaria", MapaREF, "Refinaria", 6)

// Stg_DePara — de/para SOLICITANTE -> FUNCAO (Área) -> DIRETORIA (Planilha2), com DeParaAjustes por cima
let
    Aba     = Excel.Workbook(fnArquivo(ArquivoBaseGeral), false, true){[Item = "Planilha2", Kind = "Sheet"]}[Data],
    Pos     = List.PositionOf(List.Transform(Table.ToRecords(Aba), each List.Contains(Record.ToList(_), "NOME"))  , true),
    Corpo   = Table.PromoteHeaders(Table.Skip(Aba, Pos), [PromoteAllScalars = true]),
    Faltam  = List.Difference({"NOME", "FUNCAO", "DIRETORIA"}, Table.ColumnNames(Corpo)),
    Checado = if List.IsEmpty(Faltam) then Table.SelectColumns(Corpo, {"NOME", "FUNCAO", "DIRETORIA"})
              else error Error.Record("ColunasObrigatorias", "Planilha2 — faltam: " & Text.Combine(Faltam, ", ")),
    Norm    = Table.SelectRows(Table.TransformColumns(Checado, {{"NOME", fnChaveNome}, {"FUNCAO", fnBorda}, {"DIRETORIA", fnTexto}}), each [NOME] <> null),
    Unicos  = Table.Distinct(Norm, {"NOME", "FUNCAO", "DIRETORIA"}),
    Ajustes = List.Buffer(DeParaAjustes[Nome]),
    SemAj   = Table.SelectRows(Unicos, each not List.Contains(Ajustes, [NOME])),
    Conflito = List.Select(List.Distinct(SemAj[NOME]), (n) => List.Count(List.Select(SemAj[NOME], each _ = n)) > 1),
    Base    = if List.IsEmpty(Conflito) then Table.AddColumn(SemAj, "Status", each "Planilha2", type text)
              else error Error.Record("DeParaAmbiguo", "Nome com duas áreas (FUNCAO) na Planilha2 — resolver em DeParaAjustes: " & Text.Combine(Conflito, ", ")),
    Aj      = Table.RenameColumns(Table.SelectColumns(DeParaAjustes, {"Nome", "CC", "Diretoria", "Status"}), {{"Nome", "NOME"}, {"CC", "FUNCAO"}, {"Diretoria", "DIRETORIA"}})
in
    Table.Combine({Base, Aj})
```

### 6.3 Fato_Cobranca — normalização

```m
let
    Crua  = Table.DuplicateColumn(Table.Combine({Stg_REF, Stg_RED}), "TAG", "TagFonte"),   // grafia original para exibir
    Norm  = Table.TransformColumns(Crua, {
              {"TagFonte", each fnBorda(_) ?? "(SEM TAG)", type text},
              {"Fechamento", fnData, type date}, {"DataInicio", fnData, type date},
              {"TAG", each fnTexto(_) ?? "(SEM TAG)", type text}, {"WO", fnTexto, type text},
              {"TipoServico", fnTexto, type text}, {"TipoAndaime", fnTexto, type text},
              {"Classificacao", each let c = fnTexto(_) in if c = "HR NORMAL" then "HORA NORMAL" else if c = "HR EXTRA" then "HORA EXTRA" else c, type text},
              {"Solicitante", fnTexto, type text}, {"AreaCrua", fnBorda, type text},   // Área: texto da fonte
              {"Metragem", fnNumero, type number}, {"Preco", fnNumero, type number}, {"Valor", fnNumero, type number}}),
```

### 6.4 Correções (sem junção)

```m
    Chave    = (r as record) as text => Text.Combine({r[Origem], Date.ToText(r[Fechamento], "yyyy-MM"), r[TAG] ?? "", r[WO] ?? "",
                   if r[DataInicio] = null then "" else Date.ToText(r[DataInicio], "yyyy-MM-dd"), r[TipoServico] ?? ""}, "|"),
    ComChave = Table.AddColumn(Norm, "ChaveLinha", each Chave(_), type text),
    ChavesC  = List.Buffer(List.Distinct(Correcoes[Chave])),               // Correcoes já tem a coluna Chave no mesmo formato
    Achadas  = List.Buffer(List.Select(ComChave[ChaveLinha], each List.Contains(ChavesC, _))),
    Unicas   = List.Buffer(List.Select(ChavesC, (k) => List.Count(List.Select(Achadas, each _ = k)) = 1)),
    PorCampo = Record.FromList(Table.ToRecords(Correcoes), List.Transform(Table.ToRecords(Correcoes), each [Chave] & "|" & [Campo])),
    Aplicada = Table.AddColumn(ComChave, "Corr", each
        if not List.Contains(Unicas, [ChaveLinha]) then [M = [Metragem], V = [Valor], MO = null, VO = null, Ids = null]
        else let
            cm  = Record.FieldOrDefault(PorCampo, [ChaveLinha] & "|METRAGEM", null),
            cv  = Record.FieldOrDefault(PorCampo, [ChaveLinha] & "|VALOR", null),
            okM = cm <> null and [Metragem] <> null and Number.Abs([Metragem] - cm[ValorOriginal]) < 0.005,
            okV = cv <> null and [Valor] <> null and Number.Abs([Valor] - cv[ValorOriginal]) < 0.005,
            ids = List.RemoveNulls({if okM then cm[Id] else null, if okV then cv[Id] else null})
        in [M = if okM then cm[ValorCorrigido] else [Metragem], V = if okV then cv[ValorCorrigido] else [Valor],
            MO = if okM then [Metragem] else null, VO = if okV then [Valor] else null,
            Ids = if List.IsEmpty(ids) then null else ";" & Text.Combine(ids, ";") & ";"]),
    Exp      = Table.ExpandRecordColumn(Table.RemoveColumns(Aplicada, {"Metragem", "Valor", "ChaveLinha"}), "Corr",
                   {"M", "V", "MO", "VO", "Ids"}, {"Metragem", "Valor", "MetragemOriginal", "ValorOriginal", "Correcoes"}),
```

### 6.5 Grupo, Área/Diretoria, idade

```m
    Grupo    = (ts, cl) => if cl = "SPOT" then "SPOT"
                   else if List.Contains({"HH", "HH EMERGÊNCIA"}, ts) or cl = "HH NORMAL AUT" then "HH"
                   else if ts = "AJUSTE" then "AJUSTE" else if ts = "DESMONTAGEM" then "DESMONTAGEM"
                   else if cl = "RECOBRANÇA" then "RECOBRANÇA" else if cl = "FIXO" then "FIXO"
                   else if cl = "HORA NORMAL" then "HORA NORMAL" else if cl = "HORA EXTRA" then "HORA EXTRA"
                   else if List.Contains({"NOTURNO", "NOTURNO EX"}, cl) then "NOTURNO" else "OUTRO",
    ComGrupo = Table.AddColumn(Exp, "Grupo", each Grupo([TipoServico], [Classificacao]), type text),

    Sol      = Record.FromList(Table.ToRecords(Stg_DePara), Stg_DePara[NOME]),          // nomes únicos (garantido no staging)
    // DeParaArea: chave = Fonte & "|" & Área (texto da fonte sem bordas invisíveis) -> Diretoria. NÃO renomeia a Área.
    DPA      = Record.FromList(Table.ToRecords(DeParaArea), List.Transform(Table.ToRecords(DeParaArea), each [Fonte] & "|" & fnBorda([Area]))),
    AreasDaRefinaria = {"ALMOXARIFADO", "OFICINA CENTRAL"},                         // decisão 05/12: fora da Redução -> REFINARIA
    fnArea   = (fonte as text, bruto as any, dirP2 as nullable text) as record =>
        let a = let t = fnBorda(bruto) in if t = "" then "(SEM ÁREA)" else t,
            d = Record.FieldOrDefault(DPA, fonte & "|" & a, null),
            dirFb = if dirP2 <> null then dirP2 else if fonte = "Redução" then "REDUÇÃO"
                    else Record.FieldOrDefault(DirAreaP2, a, if Text.Contains(Text.Upper(a), "PORTO") then "PORTO" else "REFINARIA"),
            dirO = if d <> null then d[DiretoriaOriginal] else dirFb
        in [Area = a, DirOrig = dirO, ForaTabela = d = null,
            Dir = if dirO <> "REDUÇÃO" and List.Contains(AreasDaRefinaria, Text.Upper(a)) then "REFINARIA" else dirO],
    DirAreaP2 = Record.FromList(List.Transform(Table.ToRecords(Table.Distinct(Stg_DePara, {"FUNCAO"})), each [DIRETORIA]),
                                List.Transform(Table.Distinct(Stg_DePara, {"FUNCAO"})[FUNCAO], fnBorda)),
    ComArea  = Table.AddColumn(ComGrupo, "AreaInfo", each
        if [Origem] = "Redução" then fnArea("Redução", [AreaCrua], null) & [Fonte = "ÁREA crua (Redução)"]
        else let s = Record.FieldOrDefault(Sol, fnChaveNome([Solicitante]) ?? "#", null) in
             if s <> null then fnArea("Planilha2", s[FUNCAO], s[DIRETORIA])
                               & [Fonte = if s[Status] = "A CONFIRMAR" then "De/para A CONFIRMAR" else "De/para (solicitante)"]
             else fnArea("Refinaria (ÁREA crua)", [AreaCrua], null) & [Fonte = "ÁREA crua (solicitante fora do de/para)"]),
    ComChave = Table.AddColumn(ComArea, "ChaveArea", each [AreaInfo][Dir] & "|" & [AreaInfo][Area], type text),
    ComFonte = Table.AddColumn(ComChave, "FonteArea", each [AreaInfo][Fonte], type text),
    ComFora  = Table.AddColumn(ComFonte, "AreaForaDePara", each [AreaInfo][ForaTabela], type logical),

    Perm     = {"RECOBRANÇA", "FIXO"},
    ComIdade = Table.AddColumn(ComFora, "Idade (meses)", each
        if List.Contains(Perm, [Grupo]) and [DataInicio] <> null then
            let f = #date(Date.Year([Fechamento]), Date.Month([Fechamento]), 20), i = [DataInicio],
                m = (Date.Year(f) - Date.Year(i)) * 12 + Date.Month(f) - Date.Month(i) - (if Date.Day(f) < Date.Day(i) then 1 else 0)
            in List.Max({m, 0})
        else null, Int64.Type),
    ComFaixa = Table.AddColumn(ComIdade, "Faixa de Idade", each
        if not List.Contains(Perm, [Grupo]) then null else let m = [#"Idade (meses)"] in
        if m = null then "Sem data" else if m < 1 then "< 1 mês" else if m < 3 then "1 a 2 meses" else if m < 6 then "3 a 5 meses"
        else if m < 12 then "6 a 11 meses" else if m < 24 then "12 a 23 meses" else "24 meses ou mais", type text),
    Ano2026  = Table.RemoveColumns(ComFaixa, {"AreaInfo"}),

    Hist     = Table.AddColumn(Table.AddColumn(Table.AddColumn(Stg_Historico_Prep,             // mapeado para os mesmos nomes
                   "Grupo", each "HISTÓRICO", type text), "FonteArea", each "Histórico BD", type text),
                   "ChaveArea", each let r = fnArea("Histórico", [CC_Hist], [Diretoria_Hist]) in r[Dir] & "|" & r[Area], type text),   // PAE e CAPEX mantidos; ALMOXARIFADO/OFICINA CENTRAL -> REFINARIA
    Tudo     = Table.Combine({Ano2026, Table.RemoveColumns(Hist, {"Diretoria_Hist", "CC_Hist"})})
in
    Tudo
```

O histórico congelado (`Historico_BD_2023_2025.xlsx`) é gerado **uma vez** por script a partir da aba BD (valores, sem fórmula; dez/2025 convertido de texto "R$ 1.003,04"), sob aprovação do usuário — assim a Base geral de 8,6 MB não é varrida inteira a cada atualização (só a Planilha2 é lida).

## 7. Medidas (tabela `_Medidas`)

Todas com descrição `///` no TMDL. Filtros de dimensão dentro de `CALCULATE` com `KEEPFILTERS` (intersectam a seleção do usuário). Nada usa `TODAY()` espalhado.

```dax
// ── Pasta: 1 Valor ───────────────────────────────────────────────
/// Soma de VALOR (R$) das linhas do mês, já com as correções da tabela Correcoes. Inclui SPOT e HH.
Valor (R$) = SUM ( Fato_Cobranca[Valor] )

/// Valor do mês de FECHAMENTO anterior ao do contexto.
Valor M-1 (R$) =
CALCULATE ( [Valor (R$)], DATEADD ( Dim_Calendario[Data], -1, MONTH ) )

/// Variação do valor contra o mês anterior; vazio se um dos dois meses não tem valor.
Variação M-1 (%) =
VAR Atual = [Valor (R$)]
VAR Anterior = [Valor M-1 (R$)]
RETURN
    IF ( NOT ISBLANK ( Atual ) && NOT ISBLANK ( Anterior ), DIVIDE ( Atual - Anterior, Anterior ) )

/// Média mensal do ano até o mês do contexto (só meses com valor).
Média Mensal do Ano (R$) =
CALCULATE (
    AVERAGEX ( VALUES ( Dim_Calendario[Ano-Mês] ), [Valor (R$)] ),
    DATESYTD ( Dim_Calendario[Data] )
)

/// Valor dos serviços SPOT (valor global digitado). Entra no Valor, fica fora de Andaimes e ml físico.
Valor SPOT (R$) =
CALCULATE ( [Valor (R$)], KEEPFILTERS ( Dim_GrupoCobranca[Grupo] = "SPOT" ) )

// ── Pasta: 2 Quantidade ──────────────────────────────────────────
/// Andaimes cobrados = linhas da tabela de cobrança exceto SPOT (cada linha = um andaime de um asset no mês).
Andaimes =
CALCULATE ( COUNTROWS ( Fato_Cobranca ), KEEPFILTERS ( Dim_GrupoCobranca[Conta Andaime] = TRUE () ) )

/// Assets (TAG) distintos com andaime cobrado, exceto SPOT e linhas sem TAG.
Assets Distintos =
CALCULATE (
    DISTINCTCOUNT ( Fato_Cobranca[TAG] ),
    KEEPFILTERS ( Dim_GrupoCobranca[Conta Andaime] = TRUE () ),
    KEEPFILTERS ( Fato_Cobranca[TAG] <> "(SEM TAG)" )
)

// ── Pasta: 3 Metragem ────────────────────────────────────────────
/// ml físico = METRAGEM sem SPOT e sem HH (metragem fictícia).
ml Físico =
CALCULATE ( SUM ( Fato_Cobranca[Metragem] ), KEEPFILTERS ( Dim_GrupoCobranca[Conta ml Físico] = TRUE () ) )

/// ml montados no mês: HORA NORMAL, HORA EXTRA, NOTURNO e AJUSTE.
ml Montado no Mês =
CALCULATE ( [ml Físico], KEEPFILTERS ( Dim_GrupoCobranca[Tipo de ml] = "Montado" ) )

/// ml desmontados cobrados à parte (só Redução).
ml Desmontado =
CALCULATE ( [ml Físico], KEEPFILTERS ( Dim_GrupoCobranca[Tipo de ml] = "Desmontado" ) )

/// ml que continuam montados e são cobrados de novo no mês (RECOBRANÇA e FIXO).
ml em Permanência =
CALCULATE ( [ml Físico], KEEPFILTERS ( Dim_GrupoCobranca[Tipo de ml] = "Permanência" ) )

// ── Pasta: 4 Permanência ─────────────────────────────────────────
/// Valor dos andaimes que continuam montados (grupos com Permanência = sim: RECOBRANÇA e FIXO).
Custo de Permanência (R$) =
CALCULATE ( [Valor (R$)], KEEPFILTERS ( Dim_GrupoCobranca[Permanência] = TRUE () ) )

/// Custo de permanência ÷ valor total do contexto (todos os grupos, com SPOT).
% Custo de Permanência =
VAR Perm = [Custo de Permanência (R$)]
VAR Total = CALCULATE ( [Valor (R$)], REMOVEFILTERS ( Dim_GrupoCobranca ) )
RETURN DIVIDE ( Perm, Total )

/// Idade (meses completos de DATA INICIO até o dia 20 do mês de FECHAMENTO) do andaime em permanência mais antigo do contexto.
Idade em Permanência (meses) =
CALCULATE ( MAX ( Fato_Cobranca[Idade (meses)] ), KEEPFILTERS ( Dim_GrupoCobranca[Permanência] = TRUE () ) )

/// Idade média das linhas em permanência do contexto.
Idade Média em Permanência (meses) =
CALCULATE ( AVERAGE ( Fato_Cobranca[Idade (meses)] ), KEEPFILTERS ( Dim_GrupoCobranca[Permanência] = TRUE () ) )

/// Nº de meses de FECHAMENTO em que o asset foi cobrado por permanência (usar por TAG).
Meses Recobrados =
CALCULATE ( DISTINCTCOUNT ( Fato_Cobranca[Fechamento] ), KEEPFILTERS ( Dim_GrupoCobranca[Permanência] = TRUE () ) )

/// DATA INICIO mais antiga das linhas em permanência do contexto (usar por TAG).
Data de Início em Permanência =
CALCULATE ( MIN ( Fato_Cobranca[DataInicio] ), KEEPFILTERS ( Dim_GrupoCobranca[Permanência] = TRUE () ) )

/// Assets (TAG) distintos com cobrança de permanência.
Assets em Permanência =
CALCULATE ( [Assets Distintos], KEEPFILTERS ( Dim_GrupoCobranca[Permanência] = TRUE () ) )

// ── Pasta: 9 Conferência ─────────────────────────────────────────
/// Efeito das correções no valor (corrigido − original). Hoje: −106.580,17 em set/26.
Efeito das Correções (R$) =
CALCULATE (
    SUM ( Fato_Cobranca[Valor] ) - SUM ( Fato_Cobranca[ValorOriginal] ),
    KEEPFILTERS ( NOT ISBLANK ( Fato_Cobranca[ValorOriginal] ) )
)

/// Por linha da tabela Correcoes: "Aplicada" se casou exatamente uma linha da fonte.
Status da Correção =
VAR Id = SELECTEDVALUE ( Correcoes[Id] )
VAR Linhas =
    CALCULATE (
        COUNTROWS ( Fato_Cobranca ),
        REMOVEFILTERS (),
        CONTAINSSTRING ( Fato_Cobranca[Correcoes], ";" & Id & ";" )
    )
RETURN
    IF ( NOT ISBLANK ( Id ), IF ( Linhas = 1, "Aplicada", "Não aplicada — conferir na fonte" ) )

/// Valor total sem nenhum filtro (conferência com a referência).
Valor sem Filtros (R$) = CALCULATE ( [Valor (R$)], REMOVEFILTERS () )

/// Texto com os problemas de dados do contexto; vazio quando está tudo certo.
Aviso =
VAR SemDePara = CALCULATE ( COUNTROWS ( Fato_Cobranca ), KEEPFILTERS ( Fato_Cobranca[FonteArea] = "ÁREA crua (solicitante fora do de/para)" ) )
VAR AConfirmar = CALCULATE ( COUNTROWS ( Fato_Cobranca ), KEEPFILTERS ( Fato_Cobranca[FonteArea] = "De/para A CONFIRMAR" ) )
VAR AreaNova = CALCULATE ( COUNTROWS ( Fato_Cobranca ), KEEPFILTERS ( Fato_Cobranca[AreaForaDePara] = TRUE () ) )
VAR Outro = CALCULATE ( COUNTROWS ( Fato_Cobranca ), KEEPFILTERS ( Dim_GrupoCobranca[Grupo] = "OUTRO" ) )
VAR CorrPend = COUNTROWS ( FILTER ( ALL ( Correcoes[Id] ), [Status da Correção] <> "Aplicada" ) )
VAR Txt =
    IF ( SemDePara > 0, SemDePara & " linha(s) da Refinaria/Porto com solicitante fora do de/para (área pela ÁREA crua); " )
        & IF ( AConfirmar > 0, AConfirmar & " linha(s) com área a confirmar (nome ambíguo no de/para); " )
        & IF ( AreaNova > 0, AreaNova & " linha(s) com área nova fora da DeParaArea; " )
        & IF ( Outro > 0, Outro & " linha(s) com grupo de cobrança desconhecido; " )
        & IF ( CorrPend > 0, CorrPend & " correção(ões) não aplicada(s); " )
RETURN IF ( Txt <> "", LEFT ( Txt, LEN ( Txt ) - 2 ) )
```

Formatos: valores `"R$" #,0.00`; ml `#,0.0`; percentuais `0.0%`; idades `#,0`. Medidas novas não colidem com nome de coluna (colunas da fato não usam os mesmos nomes).

Não propostas (Artigo VIII): meta de faturamento (não existe na fonte), custo evitado (dependia da OS, ausente na crua), produtividade (sem encarregado/efetivo), "andaimes montados hoje" (não há status de desmontagem).

## 8. Números de referência

Fonte da verdade para o QA: `qualidade/referencia-validacao.md`, **bloco B v2.3** (05/12/2026). Valor por mês × **Diretoria** (R$):

| Mês | REFINARIA | PORTO | REDUÇÃO | PAE | Total |
|---|---:|---:|---:|---:|---:|
| 2026-01 | 497.086,65 | 73.092,93 | 46.009,76 | 0,00 | 616.189,33 |
| 2026-02 | 365.025,49 | 69.964,82 | 43.491,32 | 0,00 | 478.481,63 |
| 2026-03 | 539.213,99 | 78.893,85 | 35.267,52 | 0,00 | 653.375,36 |
| 2026-04 | 390.632,38 | 83.591,62 | 47.024,86 | 0,00 | 521.248,86 |
| 2026-05 | 342.520,92 | 54.749,80 | 40.983,74 | 0,00 | 438.254,46 |
| 2026-06 | 362.755,63 | 52.800,13 | 38.912,41 | 0,00 | 454.468,17 |
| 2026-07 | 369.297,82 | 68.701,93 | 34.279,22 | 0,00 | 472.278,97 |
| 2026-08 | 427.168,44 | 66.516,69 | 45.845,43 | 0,00 | 539.530,56 |
| 2026-09 | 335.881,43 | 74.857,02 | 39.509,57 | 0,00 | 450.248,01 |
| 2026-10 | 340.891,10 | 65.897,95 | 44.632,50 | 0,00 | 451.421,55 |
| 2026-11 | 304.934,12 | 67.171,32 | 45.066,00 | 0,00 | 417.171,44 |
| **2026** | 4.275.407,95 | 756.238,06 | 461.022,32 | 0,00 | 5.492.668,34 |

SPOT incluído em jan (REFINARIA 177.970,00; PORTO 18.777,99), mar (REFINARIA 151.087,65) e abr (REFINARIA 59.662,50). Set já com a correção C001/C002 (REFINARIA −106.580,17). Conferência técnica por arquivo (Origem oculta) em B.3 da referência. SERVIÇOS TÉCNICOS (1 linha de out/26 só na Base geral) **não existe** em 2026 pelas regras novas: aquela linha é ALMOXARIFADO (agora REFINARIA). **PAE: zero em 2026** (nenhuma linha depois do remapeamento); no histórico 2023–2025 PAE soma R$ 14.804,91 (43 linhas) e CAPEX R$ 7.914,50 (19 linhas, nome mantido, A CONFIRMAR).

Valor 2026 por **Classificação** (R$): HORA NORMAL 2.227.347,39 (955 linhas) · RECOBRANÇA 1.811.810,49 (1.589) · FIXO 611.768,01 (476) · SPOT 407.498,14 (5) · HORA EXTRA 331.545,20 (247) · HH NORMAL AUT 70.035,89 (30) · NOTURNO EX 18.877,57 (9) · NOTURNO 13.785,63 (18). TAGs distintas em 2026: 678 (incluindo "(SEM TAG)").

## 9. Riscos

| # | Risco | Mitigação |
|---|---|---|
| R1 | Virada do ano: o arquivo 2027 substitui o 2026 e o ano some | 2: parâmetros do ano fechado ou congelamento em dez/2026 |
| R2 | Nome do arquivo da Redução muda todo mês (hoje "… - 2026 - Novembro.xlsm") | Salvar com nome fixo; senão, atualizar `ArquivoRED` no Serviço a cada mês (erro claro "arquivo não encontrado" se esquecer) |
| R3 | Cabeçalho renomeado / tabela renomeada | Trava `ColunasObrigatorias` e erro "tabela não encontrada" |
| R4 | Mês fechado editado no arquivo novo | Vale o arquivo atual (fonte da verdade); `drift.py` compara o total de cada mês fechado com o snapshot anterior e gera aviso |
| R5 | Solicitante novo fora do de/para / área nova | Fallback pela ÁREA crua + `[Aviso]`; dono do de/para atualiza a Planilha2; área nova vira linha da `DeParaArea` |
| R6 | Nome novo ambíguo na Planilha2 | Erro "DeParaAmbiguo" na atualização até ganhar linha em `DeParaAjustes` |
| R7 | Correção deixa de casar (linha alterada na origem) | Guarda pelo valor original; `[Status da Correção]` e `[Aviso]` |
| R8 | Base geral (8,6 MB) lida a cada atualização só pela Planilha2 | Uma leitura; se pesar, mover o de/para para arquivo próprio |
| R9 | `Dim_Area`/`Dim_Asset` calculadas → dependência circular | `DISTINCT`; plano B: colunas na fato |
| R10 | Excel aberto em edição no SharePoint durante a atualização | Atualizar depois do fechamento (dia 20) e da publicação dos arquivos |

## 10. Conferências fora do modelo (Python)

`qualidade/scripts/replica_v2.py` também lista, sem alterar nada: METRAGEM × soma das peças (40 colunas após VALOR × comprimento da linha 5): 33 linhas com diferença em 2026 — 4 na Refinaria (L6037 corrigida; **L5830** ago/26 RECOBRANÇA EQ-751-CA-79 com 1.347,82 ml digitados × 448 nas peças, R$ 3.989,54 — igual na BD, não corrigida, conferir com a contratada; L5952 e L6236 pequenas) e 29 na Redução (22 FIXO com 138,22 ml contra 326,84 nas peças — metragem fixa recorrente). Vira candidata a correção só com decisão do usuário.

## 11. Mudanças de visual decorrentes (para o `especialista-relatorio`, só depois de protótipo aprovado)

Não criar/alterar visual a partir deste documento. Descrição do que o modelo passa a permitir:
- Cartão "Total de Andaimes" → `[Andaimes]` (linhas sem SPOT; mesmo conceito do BI atual) e, ao lado, `[Assets Distintos]`.
- Cartão "Total de ml" → `[ml Físico]` (sem SPOT/HH); quebra `[ml Montado no Mês]` × `[ml em Permanência]`.
- Valor do mês com `[Valor M-1 (R$)]`, `[Variação M-1 (%)]` e `[Média Mensal do Ano (R$)]`; barras mensais empilhadas por `Dim_GrupoCobranca[Grupo]` (ordem pela coluna Ordem).
- **Diretoria é o primeiro corte de tudo** (cartões, barras, tabelas, segmentador principal), com os valores REFINARIA, PORTO, REDUÇÃO e PAE (PAE com "Mostrar itens sem dados", pois não tem linha em 2026). **Nenhum visual mostra "Planta" ou "Origem"** (a coluna `Origem` fica oculta). O antigo "Refinaria × Redução" passa a ser "por Diretoria".
- Segmentadores: Diretoria › Área (`Dim_Area`), Grupo/Família (`Dim_GrupoCobranca`), Ano-Mês (`Dim_Calendario`). O título do eixo passa de "C.C" para "Área", mas **os nomes das Áreas aparecem exatamente como na fonte** (ex.: "CC: 0101 - MANUTENÇÃO"); o protótipo não deve encurtar nem juntar nomes.
- Permanência: `[Custo de Permanência (R$)]`, `[% Custo de Permanência]`, barras por `Dim_FaixaIdade[Faixa]`, tabela top assets acumulada até o mês selecionado (TAG, Diretoria, Área, `[Meses Recobrados]`, `[Custo de Permanência (R$)]` no ano, `[Data de Início em Permanência]`, `[Idade em Permanência (meses)]`).
- Página/aba **DOCUMENTAÇÃO** com o texto de `modelagem/documentacao-regras.md`, a tabela `Correcoes` (com `[Status da Correção]`), a tabela `DeParaAjustes` e o `[Aviso]`.
- **Classificação de cobrança** como segmentador/eixo próprio (`Fato_Cobranca[Classificacao]`), ao lado do Grupo.
- **Pesquisa por TAG**: caixa de busca sobre `Dim_Asset[TAG]` (chave normalizada) exibindo "TAG (fonte)"; ao clicar, detalhe com as linhas da TAG (mês, WO, classificação, ml, preço, valor, descrição).
- Dados do protótipo: `prototipos/visao-mensal/dados.json` (novos: `mensal_classificacao`, `classificacoes`, `tags`, `linhas_tag`; a chave `diretoria` não tem mais OUTRAS e tem PAE com zero em `kpis_mes`). O `app.js` do protótipo precisa ser adaptado pelo `especialista-relatorio`.

## 12. Validação no Desktop (quando houver PBIP)

1. Desktop **fechado** (`tasklist | grep -i PBIDesktop`); backup em `_backup/AAAA-MM-DD-modelo/`; mover `unappliedChanges.json`, se existir.
2. Abrir, **Atualizar**; nenhuma consulta com erro de `ColunasObrigatorias`, `DeParaAmbiguo` ou "tabela não encontrada".
3. Tabela temporária Ano-Mês × Diretoria com `[Valor (R$)]`, `[Andaimes]`, `[Assets Distintos]`, `[ml Físico]`, `[ml Montado no Mês]`, `[ml em Permanência]`, `[Custo de Permanência (R$)]`: comparar com o bloco B de `qualidade/referencia-validacao.md` (tolerância R$ 0,00 de arredondamento: out/26 soma exata 451.058,245).
4. Set/26: `[Efeito das Correções (R$)]` = −106.580,17; tabela `Correcoes` com as duas linhas "Aplicada".
5. Out/26, Diretoria = REFINARIA: 561 andaimes / R$ 126.129,71 / 31.410,54 ml físico (inclui OFICINA CENTRAL 327,08; o BI atual mostra 340.068,10 — diferença explicada na reconciliação 5).
6. `[Aviso]` total: "66 linha(s) da Refinaria/Porto com solicitante fora do de/para…; 531 linha(s) com área a confirmar…" (até P2 ser respondida); nenhuma "área nova fora da DeParaArea".
6b. Tabela temporária Diretoria × Área com `[Valor (R$)]` e `[Assets Distintos]` (ano 2026): comparar com B.2 (43 áreas: REFINARIA 22 / PORTO 4 / REDUÇÃO 17); segmentador de Diretoria com REFINARIA, PORTO, REDUÇÃO e PAE; Classificação: soma igual ao total do ano.
7. Registrar em `checklists/qa-desktop-AAAA-MM-DD.md`.

## 13. Perguntas ainda pendentes (com recomendação)

| # | Pergunta | Recomendação | Impacto |
|---|---|---|---|
| P1 | FIXO (andaime anterior ao contrato, R$ 4,60/ml/mês) entra no **custo de permanência**, na idade e no top de assets? | **Sim**, mostrando RECOBRANÇA e FIXO separados (1 flag em `Dim_GrupoCobranca`) | 2026: FIXO R$ 226.354,16 de R$ 896.724,05 de permanência; o 1º do top é um FIXO da Redução |
| P2 | Área de GERALDO AMORIM, DENIS LOBO e JOSE SALES × JOSÉ SALES (mesma pessoa?) | Manter a 1ª ocorrência (área mais detalhada) | 11 linhas / R$ 2.023,61 mudam de área; diretoria não muda |
| P5 | CAPEX (só no histórico 2023–2025, 19 linhas / R$ 7.914,50) continua com esse nome ou entra em alguma das 4 diretorias? | Manter "CAPEX" só no histórico (não aparece em 2026) | só tendência histórica |
| P3 | HH fica fora do ml físico? | **Sim** (metragem de HH é fictícia: 1,0 ou calculada de trás para frente) | 237,84 ml no ano |
