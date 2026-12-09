# Modelo de Dados — Controle de Andaimes (EMPRESAX)

> Fase 2 — **v2.3 de 05/12/2026**: regras decididas pelo usuário (`discovery/decisoes-colunas.md`) + decisões de 05/12 (Diretoria é a dimensão principal, lista fixa REFINARIA/PORTO/REDUÇÃO/PAE, sem OUTRAS; ALMOXARIFADO e OFICINA CENTRAL fora da Redução → REFINARIA; PAE sem linha em 2026; classificação de cobrança como categoria; pesquisa por TAG normalizada; "C.C" vira **Área**, com o nome exatamente como na fonte — sem renomear/unificar; `DeParaArea` só atribui Diretoria; Origem só técnica). Desenho completo, código M, DAX e riscos em `modelagem/proposta-modelo.md`; texto da página DOCUMENTAÇÃO em `modelagem/documentacao-regras.md`. Versões anteriores em `_backup/` (a v2.2 em `_backup/2026-12-05-pae-classificacao-tags/`).

## Decisão de Conectividade

**Escolha:** Import.

**Justificativa:** fontes Excel (sem DirectQuery); ≈ 3,1 mil linhas/ano + 9 mil históricas; atualização mensal após o fechamento (ciclo 21–20).

**Localização da fonte (oficial):** SharePoint `https://contoso.sharepoint.com/teams/TIMEPLAN` › `Shared Documents/PLAN-REF/Planejamento/Andaimes/Fechamento/Contratada-C 2026` (pasta e nomes exatos a confirmar com o dono dos arquivos). **Um arquivo atual por planta, por caminho fixo (parâmetro), substituído todo mês pela versão acumulada no ano — sem empilhar arquivos mensais:**

| Parâmetro | Arquivo | O que se lê |
|---|---|---|
| `ArquivoREF` | `PLANILHA FINANCEIRA ANDAIME REF. 2026.xlsm` | tabela `Financeira_Refinaria` |
| `ArquivoRED` | `PLANILHA FINANCEIRA ANDAIME REDUÇÃO - 2026.xlsm` (nome fixo recomendado; hoje vem com o mês no nome) | tabela `Financeira_Redução` |
| `ArquivoBaseGeral` | `Base geral de andaime 1.xlsx` | aba `Planilha2` (de/para SOLICITANTE → FUNCAO (Área) → DIRETORIA) |
| `ArquivoHistorico` | `Historico/Historico_BD_2023_2025.xlsx` (gerado 1× da aba BD) | histórico congelado, só tendência |

Navegação `SharePoint.Contents` + segmentos da pasta; cada arquivo aberto uma vez. Cópias em `db_box/` = só análise e testes. A crua é a fonte da verdade; a Base geral serve para comparação, de/para e histórico.

**Projeto Power BI em uso:** ainda não existe (nome curto sugerido: `C:\Projetos\Andaimes\Andaimes.pbip`).

## Contrato da planilha (trava de cabeçalhos `ColunasObrigatorias`)

| Tabela | Colunas obrigatórias | Opcionais |
|---|---|---|
| `Financeira_Refinaria` | FECHAMENTO, Tag, WO, TIPO DE SERVIÇO, TIPO DE ANDAIME, CLASSIFICAÇÃO, DATA INICIO, SOLICITANTE, ÁREA, DESCRIÇÃO DA ATIVIDADE, METRAGEM (ml), PREÇO (R$/ml), VALOR (R$) | — (peças só na conferência Python) |
| `Financeira_Redução` | FECHAMENTO, ID PROJETO, N° OS, TAG, WO, TIPO DE SERVIÇO, TIPO DE ANDAIME, CLASSIFICAÇÃO, DATA INICIO, SOLICITANTE, ÁREA, DESCRIÇÃO, METRAGEM (ml), PREÇO (R$/ml), VALOR (R$) | — |
| `Planilha2` (Base geral) | NOME, FUNCAO, DIRETORIA (cabeçalho localizado pela célula "NOME") | — |
| Histórico BD | FECHAMENTO, SOLICITANTE, C.C, TAG, WO, DESCRIÇÃO, DATA, TIPO, QUANT ml, Valor R$/ml, VALOR TOTAL, DIRETORIA | — |

Falta = erro na atualização com a lista. Tabela não encontrada = erro. Nome ambíguo na Planilha2 sem linha em `DeParaAjustes` = erro. Pendente: levar a mesma lista para `qualidade/config.json`.

## Tabelas Fato

### Fato: Fato_Cobranca

- **Fonte:** `Financeira_Refinaria` + `Financeira_Redução` (2026, arquivo atual) e Histórico BD (2023–2025, `Origem = "Histórico BD"`, `Grupo = "HISTÓRICO"`).
- **Granularidade:** uma linha = **um andaime cobrado de um asset (TAG) num mês de FECHAMENTO**, numa linha de preço. Recobrança/fixo se repetem a cada mês montado.
- **Colunas:** Fechamento, Origem (oculta, técnica), ChaveArea, FonteArea, AreaForaDePara, TAG, TagFonte, Grupo, Faixa de Idade, Idade (meses), DataInicio, Metragem, Valor, MetragemOriginal, ValorOriginal, Correcoes, Solicitante, AreaCrua, WO, Classificacao, TipoServico, TipoAndaime, Descricao, Preco, NumeroOS, IdProjeto, LinhaExcel.
- **Volume:** 2026: 2.925 REF + 565 RED; histórico 8.885.
- **Regras:** FECHAMENTO não nulo; textos aparados/maiúsculos/sem NBSP; HR→HORA; correções da tabela `Correcoes` (chave + guarda pelo valor original); grupo de cobrança por precedência (SPOT > HH > AJUSTE > DESMONTAGEM > RECOBRANÇA/FIXO > HORA NORMAL/HORA EXTRA/NOTURNO > OUTRO); Redução → DIRETORIA REDUÇÃO, Área = ÁREA crua; Refinaria/Porto → Área = FUNCAO do de/para Planilha2 (nome sem acento), fallback ÁREA crua; Área = texto da fonte (só bordas invisíveis saem); Diretoria da Área pela `DeParaArea`; diretoria = a da fonte (REFINARIA/PORTO/PAE/REDUÇÃO), exceto ALMOXARIFADO e OFICINA CENTRAL fora da Redução → REFINARIA; CAPEX só no histórico (A CONFIRMAR); TAG = chave normalizada, TagFonte = texto original; idade = meses completos de DATA INICIO ao dia 20 do mês de FECHAMENTO (só RECOBRANÇA/FIXO).

## Tabelas Dimensão

| Tabela | Como é feita | Chave / atributos |
|---|---|---|
| `Dim_Calendario` | M, lista de datas 01/01/2023 → 31/12 do ano corrente (UTC−3); tabela de datas | Data; Ano, Mês, Ano-Mês (+ Nº), Início/Fim do Ciclo (21–20), Mês Fechado? |
| `Dim_Area` | DAX `DISTINCT(Fato_Cobranca[ChaveArea])` + `PATHITEM` | ChaveArea; **Diretoria** (REFINARIA, PORTO, REDUÇÃO, PAE; ordenada) › Área (texto da fonte) |
| `Dim_Asset` | DAX `DISTINCT(Fato_Cobranca[TAG])` + "TAG (fonte)" | TAG normalizada (chave de busca; vazia = "(SEM TAG)"), TAG (fonte) para exibir |
| `Dim_GrupoCobranca` | `#table` fixa (regra de negócio) | Grupo; Ordem, Família, linha do contrato/preço, Conta Andaime, Conta ml Físico, Tipo de ml, Permanência |
| `Dim_FaixaIdade` | `#table` fixa | Faixa; Ordem, De/Até (meses) |

### Parâmetros / tabelas desconectadas

| Tabela | Para quê | Relação |
|---|---|---|
| `Correcoes` | correções de linhas da fonte (chave + campo + valor original + corrigido + motivo + data + quem decidiu); visível na DOCUMENTAÇÃO | nenhuma (aplicada no M; status por medida) |
| `DeParaAjustes` | resolve nomes ambíguos do de/para (A CONFIRMAR) | nenhuma (aplicada no M) |
| `DeParaArea` | fonte + Área (texto da fonte) → Diretoria (editável; 55 linhas iniciais; não renomeia) | nenhuma (aplicada no M) |
| `_Medidas` | medidas | — |

## Relacionamentos

| De | Para | Cardinalidade | Direção do filtro |
|---|---|---|---|
| Dim_Calendario[Data] | Fato_Cobranca[Fechamento] | 1:N | Única |
| Dim_Area[ChaveArea] | Fato_Cobranca[ChaveArea] | 1:N | Única |
| Dim_Asset[TAG] | Fato_Cobranca[TAG] | 1:N | Única |
| Dim_GrupoCobranca[Grupo] | Fato_Cobranca[Grupo] | 1:N | Única |
| Dim_FaixaIdade[Faixa] | Fato_Cobranca[Faixa de Idade] | 1:N | Única |

## Exceções de qualidade conhecidas

L6037 corrigida pela tabela `Correcoes`; 66 linhas da Refinaria com solicitante fora do de/para (Área pela ÁREA crua; R$ 57.850,00 delas são SPOT de um único solicitante); 3 nomes ambíguos no de/para (531 linhas, A CONFIRMAR); 22 linhas MONTAGEM com preço de recobrança/fixo (grupo pela classificação); 2 linhas de permanência sem DATA INICIO; 33 linhas com METRAGEM ≠ soma das peças (L5830 a conferir); histórico 2024 sem tipo confiável e dez/2025 em texto.

## RLS (Row-Level Security)

**Tipo:** Não aplicável nesta versão — A CONFIRMAR (brief 7).

## Transformações de Power Query (M)

| Query | Transformação | Query folding? |
|---|---|---|
| `Stg_REF`, `Stg_RED` (sem carga) | `fnArquivo` (caminho fixo) → `fnLerTabela` (tabela, trava, seleciona, filtra FECHAMENTO, renomeia) | não (Excel) |
| `Stg_DePara` (sem carga) | Planilha2: localiza cabeçalho, normaliza nome sem acento, aplica `DeParaAjustes`, erro se ambíguo | não |
| `Stg_Historico` (sem carga) | arquivo congelado; `fnNumero` para texto pt-BR; FECHAMENTO < 01/01/2026 | não |
| `Fato_Cobranca` | une; normaliza; correções (`List.Buffer` + `Record.FromList`, sem junção); grupo; Área/Diretoria por `Record.FromList` (de/para + `DeParaArea`); idade e faixa; chaves; tipa | não |
| `Dim_Calendario`, `Dim_GrupoCobranca`, `Dim_FaixaIdade`, `Correcoes`, `DeParaAjustes`, `DeParaArea` | lista de datas e `#table` — não releem fonte | — |

## Estratégia de Atualização

- Tipo: refresh completo.
- Frequência: mensal, depois do fechamento (dia 20) e da publicação dos dois arquivos (fuso do agendamento: UTC−3).
- Virada do ano: arquivos finais de 2026 viram "ano fechado" (parâmetro próprio ou congelamento) antes do primeiro fechamento de 2027.

---
**Status do desenho:** v2.3 (05/12/2026); pendentes P1, P2, P3, P5 (P4 decidida: PAE diretoria própria) em `modelagem/proposta-modelo.md` 13.
**Gate da Fase 2:** Pendente — brief ainda não aprovado; modelo não implementado (sem PBIP).
