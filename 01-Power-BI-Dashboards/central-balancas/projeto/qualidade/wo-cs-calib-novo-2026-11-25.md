# Novo relatório de WOs (CS-CALIB), perfil e desenho de mudança, 25/11/2026

Somente leitura: nada do PBIP, specs ou protótipos foi alterado. Scripts em `scratchpad\p2.py` a `p6.py`. Fontes: `basesorbit\WOs_contratada_c_cs_calib.xlsx` (25/11 09:23, 47 KB), `quasar_atividades_contratada_c_cs_calib.xlsx` (extração 23/11), `expressions.tmdl` (`WOs_Base`), `Fato_WO.tmdl`, `Atividade_Ocorrencia.tmdl`.

## 1. Veredito (leia primeiro)

1. **O mesmo nome esconde outro relatório e outro layout.** `ReportDetails` diz "XXEAM Work Order Operation Resources - New", com parâmetro `Resource Code = CS-CALIB` e os demais em branco. A consulta `WOs_Base` **vai falhar** no Atualizar com `ColunasObrigatorias`: faltam 10 das 15 colunas obrigatórias.
2. **O conteúdo é o mesmo.** Mesmas 139 WOs, 95 atividades, 95/95 com WO. Só 1 diferença de dado (HH de uma WO, item 2.4).
3. **O arquivo é bem melhor para a carga:** 22 MB / 79,6 mil linhas / 61 colunas para 47 KB / 139 linhas / 64 colunas (-99,8 % em bytes e em linhas).
4. **Perdas reais:** `Cycle Id`, `Work Order Type`, `Activity Type`, e as WOs da activity antiga do Z26 (`Fato_WO_Duplicata` não é derivável).
5. **Cuidado semântico:** `Completion Date` agora é a data **programada** (igual ao fim programado nas 139 WOs), não a conclusão. Se o nome for mapeado direto, `Conclusao` ficaria preenchida em toda WO.

## 2. Perfil do arquivo novo

### 2.1 Estrutura

| Item | Antigo (23/11) | Novo (25/11) |
|---|---|---|
| Relatório | WOs gerais do eAM (sem recurso) | "XXEAM Work Order Operation Resources - New", **uma linha por WO x operação x recurso** |
| Abas | `ReportDetails`, `ReportOutput` | iguais |
| Tamanho / linhas / colunas | 22 MB / ~79.600 / 61 | **47 KB / 139 / 64** |
| Parâmetros (ReportDetails) | n/d | Responsibility, Organization `Y1Z`, `Resource Code = CS-CALIB`; Status, departamentos, datas, Asset Number, Asset Activity, WO Number, categoria em branco (aceitam filtro de servidor) |
| Generated Date | 23-Nov-2026 | **25-Nov-2026** (formato `dd-MMM-yyyy`, o M atual lê) |
| Recurso | não tinha | `Resource Code` (nível operação/recurso); só `CS-CALIB` (139/139) |
| Linhas por WO | 1 | **1** (139 WOs únicas, `Operation` = 10 e `Res Seq` = 10 em todas; hoje o grão WO = linha) |

### 2.2 Mapa de colunas (antigo para novo)

| Coluna usada no modelo (`WOs_Base`) | No arquivo novo | Situação |
|---|---|---|
| `Work Order No` | `Work Order Number` | renomeada |
| `Asset Activity`, `Asset Number`, `Status`, `Owning Department` | iguais | ok |
| `Sched Start Date` | `WO Scheduled Start Date` (= `Start Date` = `OP Scheduled Start Date` nas 139) | renomeada |
| `Sched Completion Date` | `WO Scheduled Completion Date` | renomeada |
| `Completion Date` (conclusão real) | `Completion Date` existe, mas é a **programada**; a real seria `Operation Actual Comp Date` (vazia hoje) | **semântica trocada** |
| `Total Estimated Hours` | `Qty Required` (= `Value` = `Qty Open`), horas do recurso na operação (`Uom` HUR) | renomeada |
| `Total Actual Hours` | `Applied Resource Units` (vazia; **não validado**, nenhuma WO concluída) | a confirmar |
| `Cycle Id` | **ausente** | perdida |
| `WO Create Date` / `WO Creator` | `Creation Date` / `Created By` | renomeadas (conferir que é da WO e não da operação; hoje coincidem) |
| `Work Order Type` | **ausente** | perdida |
| `Activity Type` | **ausente** (`Activity` está vazia) | perdida |

Colunas novas úteis: `Resource Code`, `Qty Required`/`Qty Open`/`Applied Resource Units`, `Assigned Units` (1 em 139), `Operation Actual Comp Date`, `Operation Status`, `Res Usage Start/Completion Date`, `Work Order Desc`, `Asset Owning Department (Desc)`, `Last Update Date`/`Last Updated By`, `Schedule Sequence`, `Planned Duration (hours)`, `Budget Category`.

### 2.3 Números

| Medida | Valor |
|---|---:|
| Linhas / WOs únicas / faixa de nº | 139 / 139 / 90443147 a 98615458 |
| Recursos | `CS-CALIB` 139 (100 %) |
| Status | `Released` 139 (nenhuma Complete, Cancelled, Unreleased) |
| Atividades distintas / dentro das 95 da Quasar / fora | 95 / 95 / **0** |
| Atividades da Quasar sem WO | 0 |
| WOs por atividade | 54 com 1, 40 com 2, 1 com 5 (a semanal) = 139 |
| Asset Number da WO = ativo da Quasar | 139/139 |
| Sched Start da WO = grade da Quasar (Próxima + (n-1) x Intervalo, WOs ordenadas por data) | 139/139, desvio 0 |
| Faixa de Sched Start | 14/12/2026 08:30 a 05/11/2027 08:30 |
| Janela da WO | início 08:30, duração = HH (7 h em 96 WOs) |
| `Operation Actual Comp Date`, `Applied Resource Units`, `Operation Status` | vazios em 139/139 |
| Criador / criação | `RAFAELA CAMPOS,` 139/139, tudo em 19/11 |
| Tipo, departamento dono da WO | `Owning Department` T801-CIVIL 136 e 010A-MANUT 3 (os 3 do padrão anterior); `Assigned Department` T801-CIVIL 139 |
| HH (`Qty Required`) soma | **784,0** (Quasar: 780,5) |
| Última edição | 25/11 08:26 (96921039, semanal 16/12) e 08:30 (97409549); as duas com `Planned Duration` 1 e `Budget Category` preenchidos (as únicas) |

### 2.4 O que mudou desde 23/11

| Item | Antes | Agora |
|---|---|---|
| WOs / atividades | 139 / 95 | 139 / 95 (mesma contagem por atividade) |
| Status | todas `Released` | todas `Released` (nada concluído ou cancelado) |
| HH da WO = HH da atividade | 139/139 | **138/139** |
| Exceção | n/a | **WO 97409549** (`Y1ZSCAL-CA-CONTRATADAC-RED-INST017`, SCAL-LC21-Z34-BL-002, 14/12/2026): **7 HH** na WO contra **3,5 HH** na Quasar; editada hoje 08:30. A 2ª WO da atividade (92099948, 31/05/2027) segue com 3,5 |
| Primeira WO | 16/12/2026 | **14/12/2026** (é a 97409549; nenhuma outra WO antes de 16/12 além da 99712065, rota 254-005) |

Efeito no Horizonte (réplica Python, referência 25/11, mesma janela de 23/11, 1 técnico, 35 HH/semana):

| Horizonte | Visão | HH | Capacidade | Folga | Pico semanal | Semanas > 35 |
|---|---|---:|---:|---:|---|---:|
| 12 sem. (até 14/02/2027) | Ideal | 271,5 | 420 | +148,5 | 31,5 | 0 |
| 12 sem. | **Planejado** | **275,0** (WO 48 = 247,0 + a lançar 4 = 28,0) | 420 | +145,0 | 35 (2026-S51) | 0 |
| 52 sem. (até 21/11/2027) | Ideal | 1.463,0 | 1.820 | +357,0 | 35 | 0 |
| 52 sem. | **Planejado** | **1.466,5** (WO 139 = 784,0 + a lançar 106 = 682,5) | 1.820 | +353,5 | 35 (2026-S51) | 0 |

Ou seja, **Ideal e Planejado deixam de ser iguais em total** (+3,5 HH); a diferença vem só da WO 97409549. Para refletir o Ideal, a Quasar precisa passar a 7 HH, ou a WO voltar a 3,5. Decisão do usuário (D5).

## 3. Como isso ajuda o projeto

| # | Tema | Antes | Com o arquivo novo |
|---|---|---|---|
| a | Carga | 22 MB / 79,6 mil linhas lidas e filtradas por `List.Contains` (A4: 2 a 3 leituras por Atualizar) | 47 KB / 139 linhas: as leituras repetidas de `WOs_Base` passam a custar quase nada (custo de rede e parse ~ 0,2 % do anterior). O gargalo restante é a **Quasar** (2,6 MB, 38.181 linhas, 95 delas CS-CALIB) e o `Dim_Atividade_eAM` |
| a1 | Limite de 5.000 itens | `Web.Contents` direto na URL (SharePoint.Contents dá HTTP 500) | **o problema persiste** (é a biblioteca `Shared Documents` do RelatoriosEAM, não o arquivo). Manter `Web.Contents`. Se o refresh agendado recusar a URL montada (A3): base literal + `RelativePath = "SOA-PROD/EAM/WOs_contratada_c_cs_calib.xlsx"`; com 47 KB o teste no Serviço fica barato |
| a2 | Firewall (A2) | `WOs_Base` usava `Dim_Atividade_eAM[Atividade]` (outra fonte, outro site) | se o escopo passar a ser o recurso, `WOs_Base` **não precisa mais de `Dim_Atividade_eAM`**: some a mistura de fontes no lado das WOs (a Quasar e a planilha de controle seguem em `Dim_Atividade_eAM`) |
| b | Escopo | lista das 95 atividades (relatório sem recurso) | escopo vem do **servidor** (`Resource Code = CS-CALIB`). Mantenha a trava de recurso no M (`Resource Code = "CS-CALIB"`, defesa se o parâmetro for limpo) e **troque o filtro por lista por um aviso**; não filtre por lista |
| c | WOs de CS-CALIB fora da lista | risco declarado | hoje **0** (todas 139 nas 95 atividades; 0 sem `Asset Activity`; 0 WOs manuais). Passam a poder entrar (WO manual, activity antiga com CS-CALIB). Proposta: manter na `Fato_WO`, com coluna `NaGrade` (Sim/Não) e medida de aviso `[WOs CS-CALIB Fora da Quasar]` |
| d | Duplicatas do Z26 | 10 abertas (9 + 1) | **não estão no arquivo** (a activity antiga não tem recurso CS-CALIB nas WOs). `Fato_WO_Duplicata` ficaria **vazia e o alerta diria 0, o que seria falso**. Ver D2 |
| e | HH por recurso | `Total Estimated Hours` (WO) | `Qty Required` = HH do recurso CS-CALIB, `Assigned Units` = 1 (técnicos por WO). Já detectou a 97409549 (7 contra 3,5). `[WOs com HH Diferente]` passa a valer 1 (hoje 0) |
| f | Passado real | n/a (nenhuma WO concluída) | **ainda não há passado**: 0 concluída, 0 `Operation Actual Comp Date`; a 1ª WO vence em 14/12/2026. A partir de 15/12 as concluídas darão passado real e `Applied Resource Units` dará HH real. Regra "sem passado" **inalterada hoje**; só proposta (D6) |
| g | Conferência WO x Quasar | já existe (`WOs com Ativo Diferente`, `Reagendadas`, `Atrasadas`, `Atividades sem WO`) | segue válida com o arquivo novo: ativo 139/139, data 139/139, atividade sem WO 0. Novidade: HH 138/139 |
| h | Métricas novas | n/d | ver item 5 |

Extração: WOs em 25/11 e Quasar em 23/11. `[Data da Extração eAM]` já avisa quando as datas diferem (medida na linha 534 do `_Medidas`); pedir nova Quasar para o mesmo dia (o 97409549 já pode ter mudado de HH).

## 4. Desenho da mudança no modelo (não aplicado)

### 4.1 Consultas

| Consulta | Mudança |
|---|---|
| `WOs_Base` (expressão não carregada) | (1) Lê `WOs_contratada_c_cs_calib.xlsx` com `Web.Contents` (igual). (2) Nova `ColunasObrigatorias`: `Work Order Number`, `Asset Activity`, `Asset Number`, `Status`, `WO Scheduled Start Date`, `WO Scheduled Completion Date`, `Operation Actual Comp Date`, `Qty Required`, `Resource Code`, `Creation Date`, `Created By`, `Owning Department`. Opcionais (usadas se existirem): `Cycle Id`, `Work Order Type`, `Activity Type`, `Applied Resource Units`, `Assigned Units`. (3) Filtro: `Resource Code = "CS-CALIB"` (remove `List.Contains` e a referência a `Dim_Atividade_eAM`; a `Orbit_Atividade_Antiga` sai daqui). (4) **Grão WO**: `Table.Group` por `Work Order Number` somando `Qty Required` e `Assigned Units` (hoje 1 linha por WO; protege contra uma 2ª operação ou recurso). (5) Renomeia para os nomes de hoje (`WorkOrder`, `SchedInicio`, `SchedFim`, `HHEstimado`, `Criacao`, `Criador`, `Conclusao` = `Operation Actual Comp Date`, `HHReal` = `Applied Resource Units`). (6) `TipoWO`, `TipoAtividadeWO`, `Ciclo` viram **nulos** quando a coluna não existir (`Table.HasColumns`), não erro. (7) `CicloNumero` = `Cycle Id` se existir; senão **posição da WO por data dentro da atividade** (ordenar por `SchedInicio`, ignorar canceladas; nas 139 equivale à grade: 0 desvios). `CicloExtra` mantém a regra (`CicloNumero > 1` e família diferente de BLDG; hoje 40). (8) `Table.Buffer` no fim. |
| `Fato_WO` | filtro `List.Contains` removido: passa tudo de `WOs_Base`. Nova coluna `NaQuasar` (Sim/Não: `Atividade` está em `Dim_Atividade_eAM`). Colunas novas opcionais: `RecursoWO`, `TecnicosWO`. |
| `Fato_WO_Duplicata` | depende de D2. Padrão: segunda consulta pequena sobre o **mesmo relatório** com `Asset Activity = Y1ZSCALE-IN-INSPSCALE-OFCEL001` e `Resource Code` em branco (arquivo `WOs_duplicatas_146r.xlsx`, mesma trava); se o arquivo não existir, a tabela fica vazia **e** `[Duplicatas Z26 Abertas]` mostra "sem dado" (BLANK, não 0). |
| `Atividade_Ocorrencia` (M) | **não muda**: lê `Fato_WO` com `Ciclo`. Com `Ciclo` nulo, `CobertoAte` = `SchedInicio` (WO atrasada única voltaria a poder reaparecer como "a lançar"). Por isso a coluna `Ciclo` deve ser **preenchida** pela posição (item 7 acima), em texto, para a regra de 23/11 continuar valendo. Hoje sem WO atrasada: números iguais. |
| Parâmetros | `Orbit_Atividade_Antiga` fica (se o D2 for "sim"). Novo: `Orbit_Recurso` = "CS-CALIB" (a trava). |

### 4.2 Medidas e visuais afetados

| Item | Efeito sem ajuste | Ajuste |
|---|---|---|
| `[WOs com Tipo Fora do Padrão]` e relacionadas (linhas ~1387 a 1442), `[Tipo de WO Padrão]`, `[% de WOs no Padrão]`, `[WOs no Padrão]` | com `TipoWO` nulo, **139 WOs "fora do padrão"** e `[WOs no Padrão]` = 0 (alarme falso na página Atividades eAM) | guardar: se `TipoWO` é todo nulo, devolver BLANK, e a spec `eam-config`/`eam-conferir` mostrar "tipo não vem no relatório novo" (descrever à `especialista-relatorio`) |
| `[Ciclos Extras]`, `[Atividades com Ciclo Extra]` | corretos se `CicloNumero` for preenchido pela posição | validar: 40 |
| `[WOs com HH Diferente]` | passa de 0 para 1 | esperado (é o dado novo); mostrar o caso no aviso |
| `[Duplicatas Z26 ...]` (5 medidas, linhas 1480 a 1522), `eam-conferir` | 0 falso | ver D2 |
| `[Data da Extração eAM]` | WOs 25/11, Quasar 23/11 | já trata |
| `[WOs Reagendadas]`, `[Atividades sem WO]`, `[WOs com Ativo Diferente]` | iguais (0, 0, 0) | nenhum |
| Documentação | `templates\data-model-tmpl.md` (linhas 73 e 83, 204) e `measures-catalog-tmpl.md` | atualizar após aplicar |

### 4.3 Medidas novas (propostas)

| Medida | Para quê |
|---|---|
| `[WOs CS-CALIB Fora da Quasar]` e `[TAGs/Atividades Fora da Quasar]` | escopo por recurso: WO com CS-CALIB cuja activity não está na Quasar (hoje 0), aviso no `[Aviso da Simulação]` ou na conferência |
| `[HH Real (WO)]`, `[Desvio de HH (WO)]` | `Applied Resource Units` contra `Qty Required` quando houver concluídas (hoje BLANK) |
| `[WOs Concluídas]`, `[% Concluída no Prazo]`, `[Atraso Médio (dias)]` | execução real: `Operation Actual Comp Date` contra `SchedInicio` (hoje BLANK) |
| `[WOs Abertas no Horizonte]`, `[Técnicos nas WOs]` | `Assigned Units` (hoje 1 em toda WO); carga por técnico **não existe** (só o recurso CS-CALIB e o departamento T801-CIVIL) |
| `[Dias de Antecedência da WO]` | `Sched` menos `Creation Date`: quanto à frente se lançou (hoje, as 139 foram criadas em 19/11) |

### 4.4 Ordem dos passos

1. Backup `_backup\<data>-wo-cs-calib\` e confirmar Desktop fechado.
2. Decidir D1 a D6 e, se for o caso, pedir ao Orbit as colunas `Cycle Id`, `Work Order Type`, `Activity Type` e o relatório das duplicatas.
3. Reescrever `WOs_Base` (e `Fato_WO`, `Fato_WO_Duplicata`) e criar o parâmetro `Orbit_Recurso`.
4. Guardar as medidas de tipo/duplicata; adicionar as novas.
5. Subir o arquivo ao SharePoint (a cópia local não é a fonte), Atualizar no Desktop, validar (4.5).
6. Atualizar `CLAUDE.md` (referência de 25/11), `data-model-tmpl.md`, `measures-catalog-tmpl.md`. Mudanças de visual só pela `especialista-relatorio`, depois de protótipo.

### 4.5 Validação (o que muda)

| Item | Esperado com o arquivo novo |
|---|---|
| `Fato_WO` | 139 linhas, 95 atividades, 0 fora da Quasar, extração 25/11 |
| WOs 12 e 52 sem. (Planejado) | 48 WO / **247,0 HH** + 4 a lançar / 28 = **275,0**; 139 WO / **784,0** + 106 / 682,5 = **1.466,5** (antes 243,5 / 271,5 e 780,5 / 1.463) |
| Ideal | inalterado: 271,5 e 1.463,0 |
| Cobertura de WO 12 sem. | 247,0 / 271,5 = 91,0 % (antes 89,7 %) |
| Pico semanal Planejado | 35 em 2026-S51 (a WO de 7 HH em 14/12); 0 semanas acima de 35 |
| `[WOs com HH Diferente]` | 1 (WO 97409549) |
| `[Ciclos Extras]` | 40 (por posição, se `Cycle Id` não vier) |
| `[Duplicatas Z26 Abertas]` | 10 só se D2 = sim; senão BLANK/"sem dado" |
| `[WOs Reagendadas]`, `[Atividades sem WO]`, `[WOs Atrasadas]` | 0, 0, 0 |
| Carga | `WOs_Base` lida < 1 s; medir o refresh completo e comparar com o de 23/11 |

## 5. Métricas úteis para as páginas (só proposta)

| Página | Ideia | Disponível hoje? |
|---|---|---|
| Atividades eAM | selo "WO com HH diferente da Quasar" (97409549); linha "Escopo: recurso CS-CALIB, 139 WOs, 0 fora da Quasar"; confirmação da data de extração das duas fontes | sim |
| Atividades eAM | aviso de duplicatas com origem clara ("não vem no relatório de WOs") | sim, depende de D2 |
| Horizonte | cobertura de WO por semana e "a lançar" (já existe); marca "WO editada em 25/11" não é necessária | sim |
| Horizonte | execução real (concluídas por semana, atraso médio, HH real contra previsto) | **só depois de 14/12/2026** |
| Horizonte | carga por técnico/recurso | **não** (1 recurso, `Assigned Units` = 1, 1 departamento) |

## 6. Riscos

| # | Risco | Mitigação |
|---|---|---|
| R1 | Subir o arquivo novo ao SharePoint **sem** mudar o M: Atualizar falha (`ColunasObrigatorias`) | não trocar o arquivo no SharePoint antes de aplicar a mudança (ou aplicar junto) |
| R2 | `Completion Date` lida como conclusão: todas as WOs parecem concluídas (`Pendente` = 0) | mapear só `Operation Actual Comp Date` para `Conclusao`; o status define o grupo |
| R3 | `Total Actual Hours` / `Applied Resource Units` não validado | conferir na 1ª WO concluída |
| R4 | `Cycle Id` por posição pode divergir do eAM se uma WO do meio for cancelada ou criada fora de ordem | só tem efeito na cobertura de WO atrasada; preferir pedir a coluna ao Orbit |
| R5 | Duplicatas somem em silêncio | D2 + BLANK explícito |
| R6 | Dois relatórios com datas de extração diferentes (23 e 25/11) | refazer a Quasar de 25/11 |
| R7 | O relatório novo é de um **usuário**; se o parâmetro `Resource Code` for editado, o escopo muda | trava de recurso no M + aviso de WOs fora da Quasar |
| R8 | M não testado no Desktop (já era o caso) e Firewall | manter o plano de A2/A3 do `qualidade\verificacao-2026-11-23.md` |

## 7. Decisões que dependem do usuário

| # | Decisão | Padrão sugerido |
|---|---|---|
| D1 | Pedir ao Orbit que o relatório novo traga `Cycle Id`, `Work Order Type` e `Activity Type` (e `Applied Resource Units` já validada) | Sim, `Cycle Id` e `Work Order Type`. Enquanto não vier: ciclo por posição e checagem de tipo desligada (BLANK) |
| D2 | Duplicatas do Z26 (9 + 1) | gerar um 2º arquivo pequeno (mesmo relatório, `Asset Activity` = activity antiga, sem recurso) e manter `Fato_WO_Duplicata`; sem ele, alerta "sem dado" |
| D3 | Escopo: filtrar por recurso e **avisar** WOs fora da Quasar (em vez de filtrar pela lista) | Sim, `Fato_WO` inclui tudo de CS-CALIB com coluna `NaQuasar` |
| D4 | Pedir ao Orbit o mesmo parâmetro na Quasar (Recurso = CS-CALIB, 95 linhas em vez de 38 mil) para fechar o ganho de carga | Sim, pedir; o M atual continua filtrando por `Recurso` |
| D5 | HH da WO 97409549 (7) contra a Quasar (3,5): qual vale? | A WO vale no Planejado (regra atual: HH da WO), e a Quasar deve ser corrigida no eAM; o aviso mostra o caso |
| D6 | Passado real quando houver concluídas (a partir de 15/12): trocar "sem passado" por execução real | Manter "sem passado" até existirem concluídas; depois, protótipo e aprovação antes de qualquer visual |
