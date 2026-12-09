# Modelo de Dados — Central Contratada-A

> Preenchido na Fase 2 (29/11/2026). **v2 (30/11/2026):** o SOI saiu do painel (pedido do usuário: foco em Tanques e Vasos e Troca de Tubos, com visão por tag); o Hidrojato continua até o usuário decidir. Ver `agents/data-modeling-agent.md` e `metodologia/licoes-tecnicas.md`.
> Mantenha este documento **vivo e curto**: o que foi superado vai para `historico/` (com data), não fica riscado aqui.

## Decisão de Conectividade

**Escolha:** Import.

**Justificativa:** a fonte é Excel (não tem DirectQuery), o uso é mensal (sem tempo real) e o volume é de dezenas de linhas por mês.

**Localização da fonte:** a planilha de coleta `Contratada-A - Fechamento Mensal.xlsx`. O SharePoint oficial ainda não foi definido (A8). Por isso a origem fica em parâmetros:

| Parâmetro | Valor hoje | Para quê |
|---|---|---|
| `Origem_Fonte` | `Local` | `Local` ou `SharePoint` |
| `Pasta_Local` | `C:\Users\usuario\Downloads\CentralContratada-A\Central-Contratada-A\coleta\` | cópia local (só para análise e testes) |
| `Arquivo_Fonte` | `Contratada-A - Fechamento Mensal.xlsx` | nome fixo, igual nos dois lugares |
| `SharePoint_Site` | `https://contoso.sharepoint.com/sites/SITE` (provisório) | site |
| `SharePoint_Pasta` | `Shared Documents/PASTA` (provisório) | segmentos da pasta, separados por `/` |

Para trocar para o SharePoint, preencha `SharePoint_Site` e `SharePoint_Pasta` e mude `Origem_Fonte` para `SharePoint`. A consulta `Fonte_Coleta` navega com `SharePoint.Contents` pelos segmentos da pasta e localiza o arquivo pelo nome. Nunca usa `SharePoint.Files` do site inteiro. Antes de publicar, confirme no Serviço que a fonte é reconhecida como estática (plano de publicação).

**Projeto Power BI em uso:** `pbi/CentralContratada-A.pbip`, no formato PBIP/PBIR com TMDL. O relatório está vazio por enquanto (regra 1: nenhum visual antes do protótipo aprovado).

## Contrato da planilha (trava de cabeçalhos)

A atualização para com erro claro `ColunasObrigatorias` se faltar algum cabeçalho essencial. Sem a trava, um cabeçalho renomeado chega vazio sem aviso.

Fonte nova (29/11/2026, rascunho): `coleta/Contratada-A - Fechamento Mensal.xlsx`, gerada por `coleta/gerar_planilha_coleta.py`. O modelo lê **por nome de tabela do Excel**, não por aba (nas abas de preenchimento a linha 1 é um aviso e a tabela começa na linha 2; cadastros e histórico começam na linha 1). Cada tabela de lançamento tem um **histórico oculto com as mesmas colunas** (`Hist_Execucao`, `Hist_TT`, `Hist_HJ`, `Hist_Medicao`; `Hist_SOI` existe na planilha mas não é lida desde a v2): a carga inicial e os meses arquivados por `--abrir-periodo` ficam lá; o visível só tem o(s) fechamento(s) aberto(s). No M: `Table.Combine ( { Hist_X, X } )` nesta ordem, uma vez por tipo, e a mesma trava de cabeçalhos nas duas. Colunas cinzas de consulta (Contrato, Tag, Área, Serviço, Tipo, previstos em `Execucao`; Área em `Fech_TT`; Contrato em `Fech_HJ`/`Medicao`) são fórmula, só para quem preenche: o modelo **não** as lê (usa os cadastros pelas chaves). Linha sem a chave = linha vazia, descartada. `Fechamento`/`Periodo_Fech` pode chegar como texto "AAAA-MM" ou como data (o Excel converte o que é digitado): normalizar no M.

| Tabela (aba) | Colunas obrigatórias | Colunas opcionais |
|---|---|---|
| `Execucao` (aba Tanques e Vasos; histórico na aba oculta Hist_TV) | Fechamento, ID_Programacao, Início realizado, Término realizado, Custo real (R$), Origem | Impacto Contratada-A (h), Impacto EmpresaX (h), Justificativa, Incidentes (opcional), Motivo da correção |
| `Fech_TT` (Troca de Tubos) | Fechamento, Tag, ID_Contrato, Tubos trocados (und), Origem | Justificativa, Motivo da correção |
| `Fech_HJ` (Hidrojato) | Fechamento, Equipamento / equipe, ID_Contrato, Horas trabalhadas, Horas disponíveis, Origem | Justificativa, Motivo da correção |
| ~~`Fech_SOI`~~ (SOI) | **não lida desde a v2** (30/11/2026): renomear ou apagar a aba não quebra a atualização | — |
| `Medicao` (Medição) | Fechamento, ID_Contrato, Valor medido (R$), Origem | PAS (%), Motivo da correção |
| `Contratos` (oculta) | ID_Contrato, Frente, Fornecedor, Recurso, Valor_OC_R$, Inicio_Vigencia, Fim_Vigencia | Rotulo, Unidade_Recurso, Unidade_Execucao, Fonte (HH_Contratadas, só do SOI, não é mais lida) |
| `Tags` (oculta) | Tag, Frente, Area, Tipo_Tag | Descricao, Tag_Pai, Ativa, Fonte, Observacao |
| `Equipamentos` (oculta) | Equipamento, ID_Contrato | Descricao, Ativo, Fonte |
| `Programacao` (oculta) | ID_Programacao, ID_Contrato, Tag, Periodo_Previsto, Termino_Previsto | Servico, Tipo, Inicio_Previsto, Custo_Previsto, Fonte, Observacao |
| `Metas` (oculta) | Periodo_Fech, ID_Contrato, Indicador, Meta, Fonte_Meta | Unidade |

Regras da coleta que o modelo replica (a confirmar com o usuário onde indicado):
- Correção de mês fechado = linha nova com `Motivo da correção`; por chave (Fechamento + ID), **vale a última linha** na ordem Hist_X e depois X (premissa).
- Custo adicional = MAX(0, Custo real − Custo previsto), calculado no modelo: bate com a coluna "Custo Adicional" da GERAL nas 42 linhas. Variação de custo = real − previsto.
- Desvio em dias = Término realizado − Término previsto (com hora); disponibilidade HJ = trabalhadas ÷ disponíveis; saldo R$ = Valor_OC − soma de `Medicao`.
- **Frentes fora do painel (R15, v2):** a consulta `Frentes_Fora` (lista, hoje `{"SOI"}`) diz quais frentes não entram. `Dim_Contrato` e `Dim_Tag` filtram pela coluna Frente logo depois de ler; `Contratos_Fora` (IDs dessas frentes, lidos do cadastro) é usada por `fnLancamentos` (antes de ordenar), `Fato_Execucao` (depois da junção com a Programacao) e `Fato_Metas`. ID de contrato sem cadastro **não** é descartado. Para tirar outra frente (ex.: Hidrojato) basta acrescentar o nome na lista; nada é apagado da planilha.
- `Origem` começando por "Carga inicial" = histórico vindo da planilha de controle (cópia 16/11/2026).

A mesma lista alimenta `qualidade/config.json` (squad de qualidade) — mantenha as duas iguais.

Além da trava de cabeçalhos, há duas travas de dados:
- **cadastro com chave repetida** (`Contratos`, `Tags`, `Equipamentos`, `Programacao`, `Metas`): a atualização para com o erro `ChaveDuplicada`, mostrando a lista das chaves;
- **tabela do Excel ausente**: erro `TabelaAusente`. O modelo lê pelo nome da tabela, não da aba.

## Desenho (esquema estrela)

```
Dim_Contrato (6) ─┬─< Fato_Execucao >─┬─ Dim_Periodo
Dim_Tag ──────────┤   Fato_TT         │   (fechamento 21–20)
Dim_Equipamento ──┤   Fato_HJ         │
                  │   Fato_Medicao    │
                  └─< Fato_Metas >────┘
```

Fatos não se relacionam entre si. Frente e Fornecedor são atributos de `Dim_Contrato`, com a hierarquia Frente › Contrato. Não ganharam tabela própria, para evitar floco de neve (Artigo II): com 6 contratos, segmentar por `Dim_Contrato[Frente]` ou `[Fornecedor]` dá o mesmo resultado.

## Tabelas Fato

Regras comuns às fatos de lançamento:
- lê `Hist_X` e depois `X`, juntos com `Table.Combine`;
- chaves aparadas e em maiúsculas;
- `Periodo_Fech` normalizado para `AAAA-MM` (texto ou data);
- linha sem a chave é descartada;
- por `Periodo_Fech` + chave **vale a última linha** (correção; premissa P6).

| Fato | Grão (1 linha =) | Fonte | Colunas (ocultas em itálico) | Linhas hoje |
|---|---|---|---|---:|
| `Fato_Execucao` | item programado num fechamento | `Hist_Execucao` + `Execucao`, unida a `Programacao` (Table.Join em memória) | *Periodo_Fech, ID_Contrato, Tag_Chave*, ID_Programacao, Servico, Tipo, Inicio_Real, Termino_Previsto, Termino_Real, *Variacao_Dias*, Situacao_Prazo, *Custo_Previsto, Custo_Real, Custo_Adicional, Impacto_Contratada-A_h, Impacto_EmpresaX_h*, Justificativa | 42 (TV-MON) |
| `Fato_TT` | tag num fechamento | `Hist_TT` + `Fech_TT` | *Periodo_Fech, ID_Contrato, Tag_Chave, Tubos_Trocados*, Justificativa | 0 |
| `Fato_HJ` | equipamento/equipe num fechamento | `Hist_HJ` + `Fech_HJ` (RDO) | *Periodo_Fech, ID_Contrato, Equipamento_Chave, Horas_Trabalhadas, Horas_Disponiveis*, Justificativa | 0 |
| `Fato_Medicao` | contrato num fechamento | `Hist_Medicao` + `Medicao` | *Periodo_Fech, ID_Contrato, Valor_Medido, PAS_Percentual* | 52 (46 com valor; sem o SOI) |
| `Fato_Metas` | contrato × indicador × fechamento | `Metas` | *Periodo_Fech, ID_Contrato*, Indicador, Unidade, *Meta*, Fonte_Meta | 1 (TT-MON 2026-11 = 1.300) |

Colunas calculadas no M de `Fato_Execucao`, por linha:
- `Custo_Previsto` = custo previsto da Programacao **só quando a linha tem custo real** (P3: o previsto não conta duas vezes se o serviço passar para outro fechamento);
- `Custo_Adicional` = MAX(0, real − previsto);
- `Variacao_Dias` = término realizado − término previsto, em dias com hora (4 casas);
- `Situacao_Prazo`: Atrasado (> 0), No prazo (= 0), Adiantado (< 0), Em aberto (sem término realizado) ou Sem previsto (P2).

Tipo, serviço e previstos vêm da Programacao, nunca das colunas cinzas da aba. Início previsto não é carregado: na GERAL ele era igual ao realizado.

## Tabelas Dimensão

| Dimensão | Chave | Atributos | Linhas hoje |
|---|---|---|---:|
| `Dim_Contrato` | ID_Contrato | Contrato (rótulo), Frente, Fornecedor, Recurso, Unidade_Recurso, Unidade_Execucao, *Valor_OC*, Inicio/Fim_Vigencia, *Contrato_Ordem, Frente_Ordem*; hierarquia Frente › Contrato | 6 (sem SOI-MON) |
| `Dim_Tag` | *Tag_Chave* (maiúsculas) | Tag, Descricao, Frente, Area, Tipo_Tag, Tag_Pai, Ativa; hierarquia Área › Tag | 44 (todas de Tanques e Vasos; nenhuma de TT; Descricao vazia nas 44) |
| `Dim_Equipamento` | *Equipamento_Chave* | Equipamento, Descricao, Contrato_Equipamento (informativo), Ativo | 0 (cadastro vazio) |
| `Dim_Periodo` | Periodo_Fech (AAAA-MM) | Rotulo (nov/2026), Ano, Mes, Mes_Nome, Data_Inicio (dia 21 anterior), Data_Fim (dia 20), *Periodo_Ordem*; hierarquia Ano › Fechamento | 2026-02 a 2026-12 hoje |

### Visão por tag (v2, 30/11/2026)

Página macro com a lista de tags de TV e TT (filtrável por tag, área, frente da tag e fechamento) → clique/detalhamento abre a visão micro da tag. Desenho:
- **Filtro:** `Dim_Tag[Tag]` (campo de detalhamento da página micro). `Dim_Tag` filtra `Fato_Execucao` (TV, pela tag da Programacao) e `Fato_TT` (TT) em 1:N de direção única. Conferido: as tags de todas as 42 execuções existem no cadastro (`[Aviso de Dados]` vazio).
- **Atributos da tag:** colunas de `Dim_Tag` (Tag, Frente, Area, Tipo_Tag, Tag_Pai, Ativa, Descricao). Descricao está vazia nas 44 tags (pendência de cadastro).
- **Serviços/execuções da tag:** tabela com `Fato_Execucao[ID_Programacao]`, `Servico`, `Tipo`, `Inicio_Real`, `Termino_Previsto`, `Termino_Real`, `Situacao_Prazo`, `Justificativa` + medidas de custo e prazo (uma linha = um serviço).
- **Custo previsto × real × adicional, variação em dias, impacto em horas, justificativas:** medidas já existentes respondem por tag (são somas/contagens da fato filtrada). Medidas novas para a micro: `[Serviços Lançados]`, `[Serviços em Aberto]`, `[Último Término Realizado]`, `[Último Fechamento com Lançamento]`, `[Tag Selecionada]` (catálogo).
- **Tubos trocados por tag e período:** `[Tubos Trocados]` com `Dim_Tag` × `Dim_Periodo`. Hoje vazio: não há tags de TT cadastradas nem lançamentos em `Fech_TT`.
- **Não muda com a tag:** OC, medição, saldo e PAS são por contrato (`Fato_Medicao` não tem tag); `[Meta de Tubos]` fica vazia com filtro em `Dim_Tag` (A1).
- **Bancadas:** os serviços estão na tag da bancada (`Z37-RE-011 ao 015`, `Z37-RE-021 ao 25`); as filhas (Tag_Pai) não têm lançamento. Somar filhas na bancada ou abrir a bancada nas filhas depende de regra do usuário (pergunta T1).

### Dimensão: Dim_Periodo (calendário de fechamento)

- Fechamento de 21 a 20. O rótulo é o mês do dia 20: `2026-11` = 21/10 a 20/11 (confirmado).
- Intervalo **dinâmico**: do menor ao maior fechamento encontrado nas fatos, incluindo o fechamento de hoje (UTC−3; depois do dia 20 já é o mês seguinte). Sem lacunas.
- **Não** é marcada como tabela de datas: o grão é mensal, e o Desktop exige datas diárias contínuas. Nenhuma medida usa inteligência de tempo; o acumulado usa `Periodo_Ordem`. Se um dia precisar de datas diárias, crie uma `Dim_Data` separada.
- Data/hora automática **desligada** (`__PBI_TimeIntelligenceEnabled = 0`).

### Parâmetros / tabelas desconectadas

Nenhuma por enquanto: não há data de referência (o painel é por fechamento). `_Medidas` é só a tabela das medidas.

## Relacionamentos

Todos 1:N (dimensão → fato), filtro em direção única e ativos. São 13 (v2: saíram os 2 do `Fato_SOI`):

| De (1) | Para (N) |
|---|---|
| `Dim_Contrato[ID_Contrato]` | `Fato_Execucao`, `Fato_TT`, `Fato_HJ`, `Fato_Medicao`, `Fato_Metas` |
| `Dim_Periodo[Periodo_Fech]` | `Fato_Execucao`, `Fato_TT`, `Fato_HJ`, `Fato_Medicao`, `Fato_Metas` |
| `Dim_Tag[Tag_Chave]` | `Fato_Execucao`, `Fato_TT` |
| `Dim_Equipamento[Equipamento_Chave]` | `Fato_HJ` |

Não há relacionamento bidirecional nem relacionamento entre fatos. `Dim_Tag` não filtra `Fato_Metas`, porque a meta é do total do contrato (A1). Por isso a medida `[Meta de Tubos]` fica vazia quando há filtro de tag ou área. Atenção: `///` (descrição) **não** vale em relacionamento TMDL.

## Exceções de qualidade conhecidas

A medida `[Aviso de Dados]` (pasta Conferência) mostra estas contagens, todas zeradas em 29/11/2026:
- execução sem item na Programacao;
- fechamento inválido;
- tag lançada sem cadastro;
- equipamento sem cadastro;
- linha do Hidrojato com horas trabalhadas acima das disponíveis.

Outros pontos da fonte:
- `Equipamentos` está vazio: o Hidrojato não tem linhas pré-criadas até o cadastro existir;
- PAS não veio na carga inicial.

## RLS (Row-Level Security)

**Tipo:** Não aplicável. Só gerência e coordenação veem o painel, e todos veem tudo (usuário, 29/11/2026).

## Transformações de Power Query (M)

| Consulta | Transformação | Query folding? |
|---|---|---|
| `Fonte_Coleta` (sem carga) | abre o arquivo **uma vez** (local ou SharePoint, conforme o parâmetro) e lista só as tabelas do Excel | não (Excel) |
| `fnTabela` | lê a tabela pelo nome, apara cabeçalhos, aplica a **trava de cabeçalhos**, cria as opcionais ausentes e seleciona só as colunas usadas, logo no início | não |
| `fnLancamentos` | `Table.Combine({Hist_X, X})`, chaves normalizadas, `fnPeriodo`, descarta linha sem chave e linha de contrato em `Contratos_Fora` (antes de ordenar), vale a última por chave (`Table.Buffer` + `Table.Distinct`) | não |
| `fnTexto`/`fnChave`/`fnNumero`/`fnDataHora`/`fnPeriodo` | limpeza única: NBSP, controle, maiúsculas na chave, número pt-BR, data de série ou texto | não |
| `fnUnica` | trava de chave única dos cadastros | não |
| `Frentes_Fora` (sem carga) | lista das frentes fora do painel (hoje `{"SOI"}`) | — |
| `Contratos_Fora` (sem carga) | IDs dos contratos dessas frentes, lendo só 2 colunas do cadastro `Contratos`; `List.Buffer` | não |
| `Programacao_Base` (sem carga) | Programacao tipada em memória (`Table.Buffer`); `Fato_Execucao` faz `Table.Join` (hash, nada de consulta por linha) | não |
| `Dim_Periodo` | sequência min–max dos fechamentos das fatos + o de hoje | não |

As fatos e as dimensões referenciam `Fonte_Coleta`. Na mesma atualização o arquivo é lido uma vez, pelo cache da fonte. Colunas cinzas (fórmulas de consulta) não são lidas. Desde a v2 as tabelas do SOI (`Fech_SOI`, `Hist_SOI`) e a coluna `HH_Contratadas` não são lidas, e as linhas do SOI saem antes da ordenação/deduplicação.

## Estratégia de Atualização

- Tipo: refresh completo (volume pequeno).
- Frequência planejada: a definir com o usuário. A recomendação é uma atualização diária e uma logo depois do prazo de preenchimento (5º dia útil, A8). Fuso do agendamento: UTC−3. `Dim_Periodo` já usa UTC−3 (ver `templates/plano-publicacao-tmpl.md`).

---
**Status do desenho:** Rascunho, criado em 29/11/2026; v2 (sem SOI, visão por tag) em 30/11/2026. Ainda não aprovado pelo usuário. Backup da v1: `_backup/2026-11-30-v2-tag-sem-soi/`.
**Gate da Fase 2:** Pendente. Falta validar no Desktop: abrir o projeto, Atualizar sem erro, conferir os 13 relacionamentos e o modo de exibição do modelo, ver `[Aviso de Dados]` vazio e conferir os números de `qualidade/referencia-validacao.md` (roteiro em `pendencias.md` › Validar no Desktop).
