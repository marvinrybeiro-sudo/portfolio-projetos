# Modelo de Dados — Gerenciamento da Rotina (v2 · RotinaV2)

> Fase 2, a partir de `templates/data-model-tmpl.md`. Regras de construção: decisões D-1 a D-8 (`decisoes/dashboard-brief.md` §13, aprovadas pelo usuário em 06/12/2026). Regras de negócio testáveis: R30–R46 em `qualidade/regras/regras.md` (réplica Python `qualidade/scripts/regras_v2.py`).
> O modelo antigo (`ProjetoPbipGR/`) não foi alterado e continua como referência; o que for superado aqui vai para `historico/`.

## Decisão de Conectividade

**Escolha:** Import.

**Justificativa:** as fontes são listas SharePoint e arquivos Excel/CSV exportados, que não oferecem DirectQuery. Não há requisito de tempo real (a rotina é acompanhada por dia, semana e mês). O volume é pequeno: cerca de 30 pessoas, cerca de 2,2 mil registros/ano e cerca de 33 mil cotas de meta/ano.

**Localização da fonte (oficial = servidor):**

| Parâmetro | Site | Pasta / lista | Situação |
|---|---|---|---|
| `Site_TIMEPLAN` | teams/TIMEPLAN | listas DDS, Inspeção, ATP, T&M (GUIDs do modelo antigo) | conhecido |
| `Pasta_Config` | TIMEPLAN | `…/1º Fase/Base de Dados/CONFIG_ROTINA` (sugerida) | **criar a pasta e subir `config/*.xlsx`** |
| `Pasta_Ferias` | TIMEPLAN | `…/1º Fase/Base de Dados/CONTROLE DE FERIAS` | conhecido (modelo antigo) |
| `Pasta_Justificativa` | TIMEPLAN | planilha "Gerenciamento da Rotina" | **A CONFIRMAR** |
| `Pasta_Treinamento` | TIMEPLAN | export de treinamentos (aba Export) | **A CONFIRMAR** |
| `Pasta_TreinamentoFotos` | TIMEPLAN | fotos mensais antigas (opcional) | `NENHUMA` = só a foto atual |
| `Pasta_CCFV` | `Site_PCI` | export `safetyincidentselfreport*` | **A CONFIRMAR** |
| `Pasta_Inova` | `Site_PCI` | export `REPORT_INOVEMPRESAX*` | **A CONFIRMAR** |
| `Pasta_NotifPare` | `Site_EHS` | Forms "Notificação de Perigo e PARE" | **A CONFIRMAR** |
| `AnoInicio` / `AnoFim` | — | período carregado | 2026 / 0 (= ano corrente) |

Cada consulta abre a pasta pelo caminho: `SharePoint.Contents` e depois os segmentos da pasta (`fnPasta`). Nunca usa `SharePoint.Files` do site inteiro. Em cada pasta lê **só o arquivo mais recente** cujo nome contém o padrão (`fnArquivoRecente`, regra R46). Enquanto um parâmetro estiver "A CONFIRMAR", a atualização para com uma mensagem que diz qual parâmetro preencher. Só as consultas `SP_*` e `Listas*` chamam a função de fonte, o que evita o Formula.Firewall. A cópia local em `ProjetoPbipGR/…/Base de Dados` serve só para análise e testes.

**Projeto Power BI em uso:** `RotinaV2/Rotina.pbip` (PBIP/PBIR + TMDL, compatibilityLevel 1606, data/hora automática desligada). O relatório é mínimo, com uma página vazia "Em construção" e **nenhum visual** (visuais são da Fase 4, com o `especialista-relatorio`).

## Contrato da planilha (trava de cabeçalhos)

Coluna obrigatória ausente faz a atualização falhar com `ColunasObrigatorias: <fonte>: faltam …` (`fnTrava`, regra R46). A trava nunca deixa a coluna vazia em silêncio.

| Fonte › aba | Colunas obrigatórias | Opcionais (lidas se existirem) |
|---|---|---|
| Pessoas.xlsx › Pessoas | Matricula, Nome, Email, Area, Funcao, Empresa, ParticipaRotina, DataEntrada, DataSaida | Origem, Conferir |
| Pessoas.xlsx › AliasATP | TextoDigitado, Email | NomeNoCadastro, Observacao |
| Metas.xlsx › Indicadores | Indicador, Nome, Grupo, Tipo, Ordem | FonteRealizado, RegraContagem, Observacao |
| Metas.xlsx › Metas | Indicador, Quantidade, Cadencia, Publico, VigenciaInicio, VigenciaFim | Fonte, Observacao |
| Feriados.xlsx › Feriados | Data, Nome, Abrangencia, Situacao | Fonte |
| Motivos.xlsx › Motivos | CodMotivo, Motivo, DescontaMeta, Ordem | Descricao |
| Motivos.xlsx › DePara | TextoNormalizado, CodMotivo | Exemplo, Ocorrencias, Observacao |
| Lista DDS | Created By, DATA DO DDS | — |
| Lista Inspeção de Atividades | Created By, DATA DA INSPECAO, RISCO CRÍTICO IDENTIFICADO | — |
| Lista ATP | Created, Aprovador | — |
| Lista Produtividade (T&M) | Created By, Data de Inicio | — |
| Export CCFV › Sheet1 | CreatedBy, DateOccurred, Event Report Type | — |
| Export Inova › Sheet1 | Remetente, Data Envio, Status | — |
| Forms Notificação/PARE › OfficeForms.Table | Start time, ID1, Ferramenta | — |
| Treinamentos › Export | ID, Treinamentos, "Dia, Mês e Ano", Situação | — |
| Férias › Férias | ID, Saída, Dias, Retorno | — |
| Planilha de justificativas › Gerenciamento da Rotina | coluna Email + ao menos uma coluna com data no cabeçalho | qualquer ano (sem lista fixa de datas) |

Os travas também recusam e-mail ou matrícula duplicados em Pessoas, e indicador desconhecido em Metas. `qualidade/config.json` continua com o contrato das cópias locais do modelo antigo. **Pendência:** alinhar `config.json` a esta tabela quando as pastas oficiais forem confirmadas.

## Tabelas Fato

### Fato: fRegistroRotina (empilha todas as fontes de realizado)

- **Fonte:** listas DDS, Inspeção, ATP, T&M; exports CCFV, Inova, Notificação/PARE. Cada uma tem a sua consulta de staging (`stg*`) e todas são combinadas com `Table.Combine`.
- **Granularidade:** uma linha por registro de rotina (pessoa × data × indicador × origem).
- **Colunas:** ChavePessoa (e-mail minúsculo), Data, Indicador (código), Origem, DataArquivo.
- **Volume:** cerca de 2,2 mil linhas em 2026 nas cópias locais (sem ATP e T&M, que não têm export local).
- **Regras:**
  - **ATP** (R37): pessoa = Aprovador, via `AliasATP`, com texto comparado sem acentos.
  - **AST e RC** (D-2, transição, R37): toda inspeção conta 1 em AST. Se `RISCO CRÍTICO IDENTIFICADO` = SIM, conta também 1 em RC. Quando o app tiver o campo "tipo de inspeção", ele substitui esta regra.
  - **CCFV:** linhas com Event Report Type = CCFV.
  - **Inova:** remetente; exclui Cancelado e Rascunho (R44).
  - **Notificação e PARE:** pela coluna Ferramenta, pessoa por matrícula (ID1); data = Start time.
  - Só entram participantes dentro da vigência na data (`fnAtivo`, R43) e datas do período `AnoInicio`…`AnoFim` (R46).

### Fato: fMetaDia (cota diária de meta)

- **Origem:** pessoas participantes × metas vigentes × dias úteis.
- **Granularidade:** pessoa × dia útil × indicador com meta.
- **Colunas:** ChavePessoa, Data, Indicador, Cota, Justificado (0/1).
- **Volume:** 33.366 linhas em 2026.
- **Regra (R34, premissa P1):**
  - **Diária:** Q por dia útil.
  - **Semanal:** Q ÷ dias úteis da semana ISO. A contagem considera os 6 dias antes e depois do período, para que uma semana que cruza a virada do ano fique proporcional.
  - **Mensal:** Q ÷ dias úteis do mês.
  - **Anual:** Q ÷ dias úteis do ano.
  - Público por função (R005: ATP/AST/RC/CCFV/DDS/T&M só Coordenador; Inova, Treinamento e Férias para Todos).
  - Meta vigente na data (D-1, R32); público por função (R33).
  - `Justificado = 1` quando há justificativa cujo motivo desconta naquele dia útil (D-5, R35).

### Fato: fJustificativa

- **Fonte:** planilha de justificativas, em grade pessoa × dia. Lê qualquer coluna de data, de qualquer ano.
- **Granularidade:** pessoa × dia útil × motivo. Se houver duplicata pessoa/dia, fica a primeira.
- **Colunas:** ChavePessoa, Data, CodMotivo.
- **Regra (R36):** o texto livre é normalizado (sem acento, minúsculo, espaços colapsados) e mapeado pela aba `DePara`. Texto desconhecido vira `NAO_MAPEADO`, que desconta e aparece na medida `[Aviso]`.

### Fato: fTreinamentoFoto

- **Fonte:** export atual de treinamentos (foto = data de modificação do arquivo). Opcionalmente, também a pasta de fotos mensais.
- **Granularidade:** foto × pessoa × treinamento.
- **Colunas:** DataFoto, ChavePessoa (via matrícula), Treinamento, Vencimento, Situacao.

### Fato: fFeriasFoto

- **Fonte:** controle de férias.
- **Granularidade:** foto × pessoa × período de férias.
- **Colunas:** DataFoto, ChavePessoa, Saida, Dias, Retorno.
- **Sem medida:** a fórmula de "Férias em dia" (K5) não foi definida no D-7 e é pergunta aberta.

## Tabelas Dimensão

### Dimensão: dPessoa

- **Fonte:** `Pessoas.xlsx`, cadastro mestre com base no Organograma (D-6).
- **Atributos:** ChavePessoa (e-mail), Nome, Matricula, Area, Funcao, Empresa, ParticipaRotina (Sim/Não), DataEntrada, DataSaida.
- A vigência (entrada/saída) define em que dias a pessoa recebe meta e registro (R43).

### Dimensão: dIndicador

- **Fonte:** `Metas.xlsx › Indicadores`.
- **Indicadores (11):** ATP, AST, RC, CCFV, DDS, TM, INOVA, NOTIF, PARE, TREIN, FERIAS.
- **Atributos:** Grupo, Tipo (Contagem/Percentual), Ordem, FonteRealizado, RegraContagem, MetaVigente (texto), TemMeta.
- A tabela auxiliar **Metas** (vigência, cadência, público) fica ligada a dIndicador, só para consulta e tela.

### Dimensão: dMotivoJustificativa

- **Fonte:** `Motivos.xlsx`.
- **Motivos (13):** FERIAS, SAUDE, RESTRITO, PAS, RDO, REUNIAO, TREINAMENTO, APOIO, FOLGA, FERIADO, FIM_SEMANA, OUTROS e NAO_MAPEADO (este é acrescentado pelo modelo).
- **Atributos:** DescontaMeta e Ordem.

### Dimensão: dCalendario

- **Marcada como Date Table:** sim (`dataCategory: Time`, chave `Data`).
- **Intervalo:** dinâmico, de 01/01/`AnoInicio` a 31/12 do ano corrente (ou de `AnoFim`). É multiano e o ano não fica fixo no código (D-7).
- **Colunas:** Ano, MesNum, Mes, MesAno, AnoMes, Trimestre, DiaSemanaNum, DiaSemana, Feriado, DiaUtil, AnoISO, SemanaISO, AnoSemanaISO, InicioSemanaISO, SemanaRotulo.
- **Dia útil:** segunda a sexta, exceto feriados com Situacao = Confirmado (D-4, R30).
- **Semana ISO:** de segunda a domingo, pela regra da quinta-feira (R31).
- **Hierarquias:** não criadas no TMDL. As colunas Ano > Trimestre > MesAno > Data e AnoISO > AnoSemanaISO já permitem montá-las. Fica como ajuste recomendado (🟡).

### Parâmetros / tabelas desconectadas

| Tabela | Para quê | Relação |
|---|---|---|
| Param_Data_Referencia | data de referência para QA; sem seleção = hoje (UTC−3) | nenhuma (desconectada) |
| Atualizacao | data e hora da última atualização | nenhuma |
| _Medidas | tabela das medidas (catálogo) | nenhuma |

## Relacionamentos

Todos são N:1, da fato para a dimensão, com filtro em direção **única**. Não há relacionamento entre fatos nem relacionamento bidirecional.

| De | Para | Cardinalidade | Direção do filtro |
|---|---|---|---|
| fRegistroRotina[ChavePessoa] / [Data] / [Indicador] | dPessoa / dCalendario / dIndicador | N:1 | Única |
| fMetaDia[ChavePessoa] / [Data] / [Indicador] | dPessoa / dCalendario / dIndicador | N:1 | Única |
| fJustificativa[ChavePessoa] / [Data] / [CodMotivo] | dPessoa / dCalendario / dMotivoJustificativa | N:1 | Única |
| fTreinamentoFoto[ChavePessoa] / [DataFoto] | dPessoa / dCalendario | N:1 | Única |
| fFeriasFoto[ChavePessoa] / [DataFoto] | dPessoa / dCalendario | N:1 | Única |
| Metas[Indicador] | dIndicador[Indicador] | N:1 | Única |

`relationships.tmdl` não tem `///` (o Desktop não abriria).

## Exceções de qualidade conhecidas

- 3 pessoas no cadastro com ParticipaRotina = NÃO.
- 1 pessoa sem e-mail.
- 1 pessoa sem matrícula (Osvaldo): não vincula Notificação/PARE nem Treinamento; a medida `[Aviso]` mostra o caso.
- AliasATP: 3 aprovadores não estão no cadastro, e a ATP deles não conta.
- 68 textos distintos de justificativa, com mapeamento proposto e pendente de revisão.
- CCFV é `.xls` (ver Riscos).
- Detalhes: `qualidade/relatorios/reconciliacao-v2-2026-12-06.md`.

## RLS (Row-Level Security)

**Tipo:** não se aplica (D-8: coordenadores veem os colegas). O controle de acesso fica no workspace e no app do Serviço.

| Papel | Regra de filtro | Usuários/grupos mapeados |
|---|---|---|
| — | — | — |

## Transformações de Power Query (M)

| Query | Transformação | Query folding? |
|---|---|---|
| SP_TIMEPLAN / SP_PCI / SP_EHS | uma consulta-base por site (`SharePoint.Contents`); as demais referenciam | não |
| Listas_TIMEPLAN (2.0) / ListasATP_TIMEPLAN (1.0) | listas por GUID; só as colunas usadas | parcial (OData) |
| cfg* / stg config | um livro por arquivo, lido uma vez; trava; tipagem; duplicatas recusadas | não (Excel) |
| stgDDS / stgInspecao / stgATP / stgTM | trava, `Table.SelectColumns` cedo, `Table.FromColumns` + `List.Transform` (sem linha a linha), filtro de período e participante | parcial |
| stgCCFV / stgInova / stgNotifPare / stgJustificativa | só o arquivo mais recente, lido uma vez; trava; filtro cedo | não (Excel/CSV) |
| PessoasVigencia / MatriculaParaChave / stgDeParaMotivo / AliasATP | `List.Buffer` / `Record.FromList` como dicionário O(1), sem `Table.NestedJoin` | — |
| fMetaDia | dias úteis contados uma vez por semana e por mês (dicionário); expansão pessoa × meta × dia útil | — |
| dCalendario | `List.Dates` do período; feriados confirmados em dicionário | — |

## Estratégia de Atualização

- **Tipo:** atualização completa. O volume é pequeno e o modelo deve importar em segundos ou poucos minutos. Atualização incremental não se aplica a fontes de arquivo.
- **Frequência planejada:** diária, de manhã (fuso UTC−3). As medidas usam `UTCNOW() − 3h` como "hoje", então funcionam no Serviço.
- **Níveis de privacidade:** Organizacional nos três sites.
- **Gateway:** não é necessário para SharePoint Online. Só seria necessário se o `.xls` do CCFV exigir o driver ACE.

## Premissas a confirmar (adotadas até resposta)

| # | Premissa | Recomendação |
|---|---|---|
| P1 | Meta semanal ou mensal vira cota por dia útil. A semana que cruza meses ou anos é proporcional. | manter |
| P2 | A meta do período corta na data de referência (mês corrente = meta até hoje). | manter |
| P3 | A ATP é creditada ao Aprovador, pelo apelido em AliasATP. | confirmar com o dono R005 |
| P4 | Pessoas, Notificação/PARE, Treinamento e Férias são vinculados por matrícula; listas e exports por e-mail. | manter |
| P5 | De-para dos motivos como proposto. FIM_SEMANA hoje desconta, mas o recomendado é NÃO (não é dia útil). | revisar a aba DePara |
| P6 | DataEntrada = 01/01/2026 para todos (não há data real). | informar entradas e saídas reais |
| P7 | Área e Função vêm do Organograma. Prates passa de Coordenador para Planejador, o que tira dele as metas de Coordenador. | confirmar |
| P8 | Feriados estaduais e municipais "a confirmar" não entram no cálculo: 29/06, 28/07, 08/09, 08/12. | confirmar |

## Riscos

- **CCFV em `.xls`:** pode exigir o driver ACE ou um gateway no Serviço. Recomendação: exportar em `.xlsx`.
- **Datas das listas SharePoint:** podem vir em UTC, e um registro feito à noite pode cair no dia seguinte. Conferir no Desktop.
- **Regra de transição D-2:** RC conta inspeções com risco crítico, não "inspeções de RC". Os números de RC mudam quando o app tiver o campo de tipo.
- **`returnErrorValuesAsNull`:** está mantido. Erro de célula vira vazio, mas erro de tabela (trava, pasta) falha a atualização, que é o comportamento desejado.

---
**Status do desenho:** Rascunho completo, pronto para validar no Desktop. Construído pelas decisões D-1 a D-8 aprovadas pelo usuário em 06/12/2026. Dono R005: pendente.

**Checklist da Fase 2 (`checklists/data-model-checklist.md`, 06/12/2026):**
- [x] 🔴 Fato e dimensões em estrela
- [x] 🔴 Relacionamentos, cardinalidade e direção
- [x] 🔴 Import justificado
- [x] 🔴 Calendário marcado como Date Table
- [x] 🔴 RLS resolvida (não se aplica)
- [x] 🔴 Template preenchido
- [x] 🟡 Folding avaliado (fontes Excel e listas, sem folding relevante)
- [ ] 🟡 Hierarquias explícitas (colunas prontas, hierarquia não criada)
- [x] 🟡 Estratégia de atualização

**Gate da Fase 2:** PASS no desenho, condicionado à validação no Desktop:
1. preencher os parâmetros `Pasta_*`;
2. subir `config/` para o SharePoint;
3. atualizar sem erro;
4. conferir os números de `qualidade/referencia-validacao.md` (bloco v2).
