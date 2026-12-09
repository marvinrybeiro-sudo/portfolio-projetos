# Dashboard Brief — Central Contratada-A

> **Rev. 5 — v2, 30/11/2026.** Mudança de escopo pedida pelo usuário: só Tanques e Vasos (TV) e Troca de Tubos (TT), sem o SOI, com filtro por Tag e uma visão micro que abre ao clicar numa tag. Decisão registrada em `decisoes/ADR-003-v2-tv-tt-por-tag.md`. A rev. 4 (29/11/2026, 7 contratos) está em `_backup/2026-11-30-brief-v2/dashboard-brief.md`.
> Fontes: cópia de 16/11/2026 da planilha de controle (`db_produtividade/…Atualizado 16_11_26.xlsx`) e a planilha de coleta `coleta/Contratada-A - Fechamento Mensal.xlsx`, perfilada em 30/11/2026. Só está preenchido o que os dados mostram; o resto é **pergunta** (Artigo VIII). **Nenhum KPI novo** entrou na v2: a visão micro reusa os KPIs que já estavam no brief e no catálogo de medidas.

## Pergunta(s) de Negócio

**Que decisão este dashboard apoia?** Gerenciar os contratos Contratada-A × EmpresaX de Tanques e Vasos e de Troca de Tubos **tag a tag**: saber quais tags pedem atenção no fechamento (custo além do previsto, atraso, impacto em horas) e, em cada uma, o que aconteceu e por quê. Isso serve para conferir e cobrar da contratada. (Usuário, 29/11 e 30/11/2026.)

**O que a pessoa faz diferente depois de olhar?**
- escolhe as tags a discutir com a contratada no fechamento;
- confere, na tag, o que a contratada lançou (serviços, custos, datas, justificativas) e cobra a correção ou a explicação;
- acompanha o consumo do saldo das OCs de TV e TT (se continuar na v2: pergunta V4).

## Escopo da v2 (decisão do usuário, 30/11/2026)

| Contrato | Frente | Fornecedor | Recurso | Na v2? | Dado por tag? |
|---|---|---|---|---|---|
| TV-MON | Tanques e Vasos | Contratada-A | pessoas | **sim** | sim: serviços por tag (Programação + Execução) |
| TV-FER | Tanques e Vasos | CONTRATADA-B | equipamentos | **sim** | **não**: só medição (R$) por contrato |
| TT-MON | Troca de Tubos | Contratada-A | pessoas | **sim** | sim: tubos trocados por tag (`Fech_TT`), **ainda sem lançamento** |
| TT-FER | Troca de Tubos | CONTRATADA-B | equipamentos | **sim** | **não**: só medição (R$) por contrato |
| SOI-MON | SOI | Contratada-A | pessoas | **fora** (usuário, 30/11/2026) | — |
| HJ-MON, HJ-FER | Hidrojato | Contratada-A / CONTRATADA-B | pessoas / equipamentos | **pergunta V1** (recomendação: fora da v2) | — |

- O usuário disse "focar só em Tanques e Vasos e Troca de Tubos, pode tirar SOI". Ele não mencionou o Hidrojato; por isso o HJ fica como pergunta (V1).
- **Fora da v2 não quer dizer apagado.** As tabelas e medidas de HJ e SOI continuam no modelo e na planilha de coleta até haver decisão. Nenhum visual delas entra na v2.
- Regras de contrato que continuam valendo: CONTRATADA-B = equipamentos, Contratada-A = pessoas; saldo em R$ por contrato (o total por frente é soma); variação em dias previsto × realizado.

## Navegação: macro → micro por tag

Segue o mantra de Shneiderman: visão geral primeiro, depois filtro, depois o detalhe sob demanda.

### Visão macro: "quais tags pedem atenção?"

- **Filtros:** Tag (com busca), Frente (TV / TT), Área, Fechamento (21 a 20; o padrão é o último com lançamento).
- **Perguntas que responde:**
  1. Quais tags do fechamento (ou do ano) tiveram mais **custo adicional**? (TV)
  2. Quais tags tiveram **atraso** no término, e de quantos dias? (TV)
  3. Onde o **impacto em horas** foi da Contratada-A e onde foi da EmpresaX? (TV)
  4. Quantos **tubos** foram trocados por tag e área, e como está o total do contrato contra o objetivo de 1.300/mês? (TT; o objetivo é do total, não por tag: A1)
  5. Quais tags têm **justificativa** lançada?
  6. Como está o saldo das OCs de TV e TT? (só se V4 = sim)
- **Ordem da lista e destaque:** a definir (V3). Nenhum semáforo nem limiar será criado sem regra do usuário.
- **Clique numa tag** abre a visão micro (drill-through) com o filtro daquela tag.

### Visão micro: "o que aconteceu nesta tag?"

| Bloco | TV (TV-MON) | TT (TT-MON) | KPI/medida existente |
|---|---|---|---|
| Cabeçalho da tag | tag, descrição, área, tipo (equipamento ou bancada), tag-pai | idem | atributos de `Dim_Tag` |
| Serviços | serviço, tipo (PPU / adicional), período previsto | — | `[Serviços Concluídos]` |
| Custo | previsto × real × adicional, por serviço | — | `[Custo Previsto]`, `[Custo Real]`, `[Variação de Custo]`, `[Custo Adicional]` |
| Prazo | variação em dias no término, por serviço; situação (atrasado / no prazo / adiantado) | variação em dias **só se A2 for respondida** | `[Variação em Dias]`, `[Serviços Atrasados]`, `[Serviços no Prazo]`, `[Serviços Adiantados]` |
| Impacto em horas | Contratada-A × EmpresaX | — | `[Impacto Contratada-A (h)]`, `[Impacto EmpresaX (h)]` |
| Tubos trocados | — | und por fechamento | `[Tubos Trocados]` |
| Justificativas | texto por extenso, por serviço e fechamento | texto por fechamento | `[Justificativas TV]`, `[Justificativas TT]` |
| Histórico por fechamento | os mesmos números por fechamento (21 a 20) | tubos por fechamento | mesmas medidas, por `Dim_Periodo` |

Na micro **não** aparecem saldo, PAS nem objetivo de tubos, porque são indicadores do contrato e não da tag (a medida `[Meta de Tubos]` já fica vazia com filtro de tag, pela premissa A1).

## O que os dados mostram para a v2 (planilha de coleta, perfil de 30/11/2026)

- **Cadastro de tags (`Tags`): 44 tags, todas de Tanques e Vasos** (42 equipamentos e 2 bancadas). Áreas: Digestão 32, Clarificação 12. **Não há nenhuma tag de Troca de Tubos cadastrada** e `Fech_TT`/`Hist_TT` estão vazias. Hoje a macro e a micro de TT só podem ser um esqueleto (como o protótipo v1 `frentes`). O primeiro passo é cadastrar as tags de TT, com área.
- **Execução TV (`Hist_Execucao`): 42 serviços, 34 tags com serviço**, de 2026-03 a 2026-10, todos do contrato TV-MON.
  - 32 tags têm **1 serviço** só, 1 tag tem 2 (`Z37-VA-022`) e 1 tem 8 (`Z07-PI-001`).
  - **Só 2 tags aparecem em mais de um fechamento.** Hoje o "histórico por fechamento" da micro quase sempre terá um ponto só. A micro deve funcionar bem com 1 serviço (ficha da tag) e não depender de série temporal.
  - As 10 tags filhas das bancadas (`Z37-RE-011` a `015` e `Z37-RE-021` a `025`) não têm serviço: a execução está lançada na tag da bancada (`Z37-RE-011 ao 015`, `Z37-RE-021 ao 25`). Se o usuário filtrar uma tag filha, a lista vem vazia. Recomendação: a lista de tags da macro mostra só as tags com lançamento, e a micro mostra a bancada-pai.
- **Contratos CONTRATADA-B (TV-FER, TT-FER) não têm dado por tag**, só a medição em R$ por contrato. O filtro por tag não muda nada nesses contratos.
- **Dados para escolher o critério de atenção (V3), base TV, ano até 2026-10:**
  - custo adicional > 0 em **15 das 34** tags; soma R$ 1.516.363,22 (bate com `[Custo Adicional]`, D7);
  - concentração: a maior tag (`Z31-EP-012`) tem R$ 0,95 Mi, ≈ 62 % do adicional do ano;
  - algum serviço atrasado (término > previsto) em **27 das 34** tags. Sozinho, "teve atraso" marca quase todas e separa pouco;
  - maior atraso por tag: `Z31-EP-012` +36,2 d, `Z14-TQ-001` +28,1 d, `Z14-TQ-002` +25,0 d;
  - das 5 maiores em adicional e das 5 maiores em atraso, **2 coincidem** (`Z31-EP-012`, `Z23-EP-021`).
- **Justificativas:** 33 das 34 tags com serviço têm texto. O texto da carga inicial junta prazo, impacto e custo num campo só ("Prazo: … | Impacto EmpresaX: … | Custo: …") e pode ser longo: na micro ele precisa de espaço, ou de quebra por rótulo.

## KPIs da v2 (somente os que já existiam; nenhuma meta nova)

| Contrato(s) | KPI | Onde aparece | Meta | Falta definir |
|---|---|---|---|---|
| TV-MON, TV-FER, TT-MON, TT-FER | Saldo = Valor da OC − acumulado medido; consumo mês a mês | macro, se V4 = sim | — | V4 |
| TV-MON | Custo previsto × real; custo adicional = Σ MAX(0, real − previsto) por serviço | macro (por tag) e micro | — | — |
| TV-MON | Variação em dias no término; atrasado / no prazo / adiantado | macro e micro | sem meta informada | tolerância (A4) |
| TT | Variação em dias | micro | sem meta informada | o que tem data prevista em TT (A2) |
| TV-MON | Impacto em horas, Contratada-A × EmpresaX | macro e micro | — | — |
| TT-MON | Tubos trocados (und), por tag e área | macro e micro | **1.300 tubos/mês** no **total** do contrato (usuário, 29/11/2026; A1), não por tag | A1 |
| TV, TT | Justificativas (texto livre; visual de termos) | macro (termos) e micro (texto) | — | — |
| TV, TT | PAS (indicador de performance, por frente) | macro, se V4 = sim | sem meta (A7) | A7, V4 |

Referência de conferência que continua valendo: custo real − previsto em TV ≈ R$ 1,30 Mi no ano (áudio, 02:42).

## Público-Alvo e Cadência (sem mudança na v2)

- **Quem preenche:** a contratada, a cada fechamento.
- **Quem confere:** o gestor do contrato, comparando com o relatório semanal da contratada.
- **Quem vê o painel:** coordenadores e os gerentes acima deles, uso **mensal**. A contratada não vê.
- **Cadência:** fechamento de 21 a 20; rótulo = mês do dia 20 ("2026-11" = 21/10 a 20/11).

## Fontes de Dados

| Fonte | Tipo | Acesso confirmado? |
|---|---|---|
| Planilha de coleta `Contratada-A - Fechamento Mensal.xlsx` (lida pelo modelo; carga inicial de TV vinda da GERAL) | Excel numa pasta do SharePoint, com espelho local | Usuário confirmou em 29/11/2026; caminho exato a informar (A8) |

Regras de fonte: o SharePoint é a fonte oficial; o espelho local é só para análise. Fechamento encerrado não se edita; a correção entra como linha nova e **vale a última** (P6). O previsto fica em `Programacao` e não é sobrescrito.

**O que a fonte não permite (relevante para a v2):**
- Aderência de **início** em TV: o início previsto não existe na carga inicial (na GERAL era igual ao realizado, sobrescrito). A micro mostra só a variação no **término**.
- Histórico de TV antes da carga inicial: a GERAL era sobrescrita, então não dá para saber como o previsto mudou.
- Dado de CONTRATADA-B por tag (só há medição por contrato).
- TT por tag até a contratada cadastrar as tags e lançar o primeiro fechamento.
- Indicador de segurança (incidentes todos 0, sem descrição; A5).

**Inconsistências conhecidas da origem (perfil de 16/11/2026, ainda válidas):** cabeçalhos duplicados na GERAL; Headcount/HH vazios; `Tanque` não era chave única e havia faixas de tags ("Z37-RE-011 ao 015", hoje cadastradas como bancadas com `Observacao` "confirmar código oficial"); 2 linhas com Custo Adicional ≠ Real − Previsto; justificativas com grafias diferentes.

## Segmentação / Segurança (RLS)

**RLS não necessária nesta versão**: só gerência e coordenação veem; todos veem tudo (usuário, 29/11/2026).

## Volume de Dados (estimado)

Dezenas de linhas por tabela (44 tags, 42 serviços TV, 53 medições); cresce algumas dezenas por fechamento. Import sem problema.

## Restrições

- Prazo: a definir (A8).
- Licença/tenant (Deneb): a confirmar com a TI (pendência 2). O drill-through da tag é nativo do Power BI e não depende do Deneb.
- Compliance: dados financeiros de contrato. Repositório privado, sem `.xlsx` no Git; a transcrição em `historico/` contém nomes e valores (A9).
- **Fora da v2:** SOI (decisão do usuário); Hidrojato (pergunta V1); incidentes/"CBCD" (A5); unidade física de CONTRATADA-B (A6).

## Perguntas que mudam a v2 (30/11/2026)

| # | Pergunta | Recomendação |
|---|---|---|
| V1 | O **Hidrojato** sai da v2, como o SOI? | **Sim, fora da v2.** O usuário disse "só TV e TT", e o HJ ainda não tem cadastro de equipamentos nem lançamento (pendência 6). O modelo continua com as tabelas e o HJ volta numa versão seguinte. |
| V2 | Na macro, TV e TT ficam **numa lista só** de tags ou **separados**? | **Separados por frente** (seletor TV / TT na mesma página), com a mesma anatomia. A tag de TV se mede em R$, dias e horas; a de TT, em tubos. Numa lista só, metade das colunas ficaria vazia para cada tag. A micro também fica uma por frente (ficha TV, ficha TT), as duas abertas pelo clique na tag. |
| V3 | O que faz uma tag **"pedir atenção"** na macro? Opções a partir dos dados: (a) ordenar pelo maior custo adicional; (b) ordenar pelo maior atraso em dias; (c) destacar tags com adicional > 0 **ou** atraso > 0; (d) um limite em R$ ou em dias dado pelo usuário | **(a), mostrando o atraso ao lado e sem semáforo.** O adicional separa bem (15 de 34 tags, uma tag com ≈ 62 % do total). O atraso sozinho marca 27 de 34 tags. (c) destacaria quase tudo. (d) só com um número informado pelo usuário. Em TT, ordenar por tubos trocados, sem destaque, até haver critério por tag. |
| V4 | **Saldo das OCs** (e PAS) continua na macro da v2? | **Sim, numa faixa discreta no topo da macro**, com os 4 contratos (TV-MON, TV-FER, TT-MON, TT-FER) e a indicação "por contrato, não muda com a tag". É o único lugar em que TV-FER e TT-FER aparecem. Fica fora da micro. |
| V5 | Os protótipos v1 (`visao-geral`, `frentes`, `tanques-vasos`) ficam **arquivados**? | **Sim:** mover para `prototipos/_arquivo/v1/` sem apagar (há decisões de design neles). Reaproveitar em v2 os componentes de `tanques-vasos` (linha de serviço, termos das justificativas) e a faixa de saldo de `visao-geral`. A v2 parte de dois protótipos novos: `macro-tags` e `micro-tag`. |

## Perguntas da rev. 4 que continuam abertas (na v2)

| # | Pergunta | Recomendação |
|---|---|---|
| A1 | Os 1.300 tubos/mês são o total do TT-MON no mês e valem igual todo mês? | Sim aos dois (premissa já usada no modelo). |
| A2 | Em TT, o que tem data prevista × realizada para dar a variação em dias? | Pré-cadastrar em `Programacao` um item por tag de TT por fechamento, como em TV. (HJ/SOI: sai da v2.) |
| A4 | Tolerância para "atrasado" | > 0 dia = atrasado, até haver outra regra. |
| A5 | Incidentes e "CBCD" | Fora do painel até haver definição e fonte. |
| A6 | TV-FER e TT-FER: unidade física além de R$ e dias? | Não nesta versão. |
| A7 | PAS: meta e fórmula escritas? | Mostrar sem meta até ela vir com fonte. |
| A8 | Pasta do SharePoint, responsável na contratada, prazo após o dia 20 | Até o 5º dia útil; o usuário informa a pasta e o responsável. |
| A9 | `*.m4a` e transcrições no `.gitignore` | Sim (dado interno). |

A3 (HH contratadas do SOI) deixa de valer para a v2, porque o SOI saiu.

## Respondidas

- **30/11/2026 (v2):** escopo só TV + TT; SOI fora; filtro por Tag; visão micro por tag aberta com clique.
- **29/11/2026 (rev. 4):** meta de tubos 1.300/mês; horas do HJ e regra da disponibilidade; saldo do SOI em HH; consumo em R$ em todos os contratos; público mensal (coordenadores e gerentes); variação em dias em todos os contratos; justificativa em texto livre com visual de termos; PAS mantido; sem RLS; rótulo do fechamento.

---
**Status:** Rascunho v2 (não aprovado; depende de V1–V5)
**Aprovado por:** —
