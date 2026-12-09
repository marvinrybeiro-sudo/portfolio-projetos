# Discovery — Simulação dual: "lançado no eAM (WOs)" × "previsto pela periodicidade (Quasar)"

Data: 23/11/2026. Fase 1 (Discovery), `agents/discovery-agent.md`. Nada do PBIP, das specs (`deneb/`) nem do protótipo existente (`prototipos/simulacao/`) foi alterado.
Base lida: os 4 relatórios do Orbit em `basesorbit\` (todos com *Generated Date* 23-Nov-2026), `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` (cópia local de 19/11, só para cruzar), os `.md` de `balanceamento\auditoria_eam\` e as memórias do projeto.
Marcação: **FATO** = medido nos arquivos; **PROPOSTA** = minha sugestão, a confirmar (Artigo VIII: nenhum KPI nem meta foi inventado; metas e capacidade vêm de decisões já registradas do usuário).

---

## 0. Resumo em 10 linhas

1. A página Simulação hoje lê a aba `ATIVIDADES`. **FATO:** na cópia local (19/11) a `Próx. Serviço` de `ATIVIDADES` não bate com a `Próxima Execução` do Quasar em **0 de 94** atividades (o plano v6 foi carregado no eAM; a aba ficou com as datas antigas). A página "responde" sobre um plano que não é o do eAM. É o motivo mais forte para a mudança. (Conferir se o SharePoint tem o mesmo conteúdo da cópia local.)
2. **FATO:** as 95 atividades CS-CALIB têm WO (139 WOs, todas *Released*, todas criadas por RAFAELA CAMPOS em 19/11). Nenhuma foi concluída ainda (a 1ª execução é 14/12/2026). `Dt Último Serviço` do Quasar segue vazia em 95/95.
3. **Consequência:** não existe passado real para as 95 atividades até 14/12. O "passado simulado" da aprovação de 22/10 deixa de fazer sentido: o Quasar não tem `Dt Último Serviço`, então o passado só poderia ser inventado. Regra nova proposta: **passado = só execução real (WO concluída); sem WO concluída, o passado fica vazio e avisa.**
4. Os dois modos respondem perguntas diferentes e a diferença entre eles é, ela mesma, a informação mais útil: **"quanto falta lançar no eAM e até quando"**. Hoje: 106 ocorrências / 682,5 HH em 52 semanas ainda sem WO; a cobertura de WO é 100% só até 2027-S02.
5. **Apresentação recomendada (alternativa B):** uma só escala semanal, barra empilhada por origem (WO concluída / WO agendada / prevista sem WO), resumo com as duas colunas lado a lado, faixa de "cobertura de WO" sob o gráfico e um segmentador nativo "Camadas" (Tudo / Só WOs / Só periodicidade). Sem "linha do Cut Off" única: o Cut Off é por atividade.
6. Fontes: **Quasar = motor da periodicidade** (ativo, intervalo, HH, próxima execução); **Activities Routing = catálogo e conferência** (as 95, recurso, HH, ativa/inativa); **WOs = o que está lançado e executado**; `ATIVIDADES` vira conferência (ou sai).
7. Alertas que a dualidade passa a mostrar e que hoje só existem nos `.md` de auditoria: atividades sem WO, ciclos extras fora do Cut Off (40), WOs duplicadas (9 do Z26 nas balanças do projeto, pelo mesmo serviço da activity antiga; só 1 cai no mesmo dia da WO nova), WO com data diferente da prevista (0 hoje), balanças cuja calibração vence antes da 1ª WO (15 na cópia de 19/11).
8. O semanal (BLDG, 7 HH/semana) é 23% da demanda prevista e só tem 5 WOs (faltam as de 20/01 em diante). Não está em `ATIVIDADES`.
9. Capacidade: a decisão de 06/11 foi 35 HH/semana (7 h seg-sex, sem sábado); a página ainda traz 40 (7 h + 5 h sábado). Precisa decidir o padrão.
10. 8 perguntas em aberto na seção 6; a primeira (o eAM substitui a `ATIVIDADES`?) destrava o modelo.

Obs. de contexto: a memória `foco-balancear-rotas-eam` diz que o Power BI está em segundo plano desde 11/11. O pedido de hoje o recoloca em primeiro plano; assumo que vale e peço só que o usuário confirme a prioridade na pergunta 1.

---

## 1. Decisão de negócio, público e cadência

| | Modo A — "Lançado no eAM" (WOs) | Modo B — "Previsto pela periodicidade" (Quasar) |
|---|---|---|
| Pergunta | O que **já está agendado** (e o que já foi executado) cabe na capacidade? | Se a cadência do eAM (Próxima Execução + k × Intervalo) for cumprida, a demanda cabe? **O que ainda falta lançar?** |
| Decisão que o usuário toma | Mover/cancelar/antecipar WOs no eAM; decidir folga ou estouro das próximas semanas; resolver duplicatas | Quando rodar de novo o formulário *Generate Preventive Maintenance Work Orders* (Start/Cut Off), para quais atividades, e se o plano de longo prazo estoura (decide sobre balancear de novo, contratar, mudar período) |
| Horizonte natural | Curto (semanas já lançadas; hoje até 05/11/2027, mas só 100% coberto até 2027-S02) | Longo (12 a 52 semanas, como a página já faz) |
| Risco que evita | Semana estourar sem ninguém ver; WO duplicada; atividade sem WO | Esquecer de lançar; ficar sem WO a partir de uma semana; plano de longo prazo inviável |
| Quem decide / dono da definição | Gestor da área de Calibração/Metrologia (usuário). **FATO:** as 139 WOs foram criadas por uma pessoa só; confirmar se mais alguém lança WOs | Idem |
| Frequência | **PROPOSTA:** semanal, na segunda-feira (cadência do brief aprovado em 14/10: consulta semanal), e sempre depois de rodar o formulário no eAM | Idem; pode ser mensal para o longo prazo |
| Frescor do dado | Depende de alguém exportar o relatório do Orbit (manual). **PROPOSTA:** mostrar no cabeçalho "Dados do eAM de dd/mm/aaaa" (vem de `ReportDetails › Generated Date`) | Idem |

Público (herdado do brief aprovado em 14/10): gestores e equipe operacional, até 10 pessoas, todos veem tudo (sem RLS; nada muda). Esta página é principalmente do planejador de calibração; os demais só leem. **PROPOSTA:** a leitura rápida (resumo em duas colunas) serve ao gestor; a lista com selo de origem serve a quem executa/lança.

As duas perguntas se completam: A é o **realizado de planejamento**, B é o **alvo**; a diferença (B − A) é a **tarefa de lançamento**. Por isso o desenho recomendado mostra as duas ao mesmo tempo (seção 2).

---

## 2. O que os dados permitem e não permitem (FATOS de 23/11/2026)

| Fonte (relatório do Orbit) | Linhas | O que traz | Chave |
|---|---:|---|---|
| Activities Routing (`activitiesroutings_cscalib.xlsx`) | 95 | Activity (código `Y1Z...`), Item Desc ("84D ... BALANCA SCAL-..."), Resource Code CS-CALIB, Usage (= HH), Assigned Units, Assigned Department, Op Disable Date (vazia), Creation Date/By. **Não traz ativo nem data.** | `Activity` (95 únicas) |
| Quasar (`quasar_atividades_contratada_c_cs_calib.xlsx`) | 38.181 (95 com CS-CALIB) | Atividade, **Número do Ativo** (Asset Number da balança, ou `AR-...` da rota, ou o prédio do semanal), Intervalo em Dias, HH, Qtde Técnicos, **Próxima Execução** (08:30), Dt Último Serviço, Status, Schedule Name | `Atividade` (1 linha por Activity; a rota **não** expande por peso) |
| WOs (`WOs_contratada_c_cs_calib.xlsx`) | 79.591 (139 das 95 atividades) | Work Order No, Asset Activity, Asset Number, Status, Sched Start/Completion, Completion Date, Cycle Id, Total Estimated/Actual Hours, Work Order Type, Owning Department, WO Creator/Create Date | `Asset Activity` + `Asset Number`; **sem Recurso** (o vínculo com CS-CALIB é pela lista de atividades) |
| Asset Routes (`asset_routes_cs_calib.xlsx`) | 56.797 (326 vínculos nas 35 rotas) | Rota `AR-...` → peso (Associated Asset Number = Asset Number do peso) | `Asset Number` (rota) |

**O que o dado permite**
- Universo fechado de 95 atividades: 59 balanças (`SCAL`), 35 rotas de pesos (`ROUT`), 1 semanal (`BLDG`). Código Activity ↔ ativo vem direto do Quasar (`Número do Ativo`); não precisa interpretar descrição.
- 95/95 com WO (antes eram 88 em 19/11 de manhã e 7 sem WO; as 7 foram criadas). WOs por atividade: 54 com 1, 40 com 2 ciclos, 1 (semanal) com 5.
- **Consistência já medida (tudo FATO):** data da 1ª WO = Próxima Execução do Quasar em 95/95; ciclos k = Próxima + k × Intervalo, 0 desvios em 139; `Total Estimated Hours` = HH da atividade em 139/139; `Item Desc` (84D/168D/336D) = Intervalo em 95/95; Usage = HH em 95/95; as rotas 232-001/-002 já estão com intervalo 168 (corrigido pelo usuário desde 19/11).
- Status das WOs das 95: 139 *Released*, 0 concluídas, 0 canceladas.
- Cobertura: o formulário gera por atividade só 6 semanas a partir da 1ª execução (Cut Off = 1ª + 41 dias, `07_cutoff_form_wo_rotas.xlsx`). **O Cut Off é por atividade, não um dia único.** 99 WOs estão dentro do Cut Off da atividade; **40 estão fora** ("ciclos extras", 40 atividades; 84D/168D com 2º ciclo).
- Duplicatas formais (mesmo serviço de calibração 336D em outra activity do mesmo ativo): **9 WOs *Unreleased*** da activity antiga do Z26 (`Y1ZSCALE-IN-INSPSCALE-OFCEL001`) nas balanças Z26-BL-026, -028, -030, -033, -034, -036, -038, -039 e -040 (datas 23 a 25/12/2026, contra WO nova em 24/12/2026 a 26/04/2027; **só a da BL-040 cai no mesmo dia**). **Mudou desde 19/11:** a WO 95096652 (Z26-BL-006) agora está *Cancelled*; a lista de 10 da auditoria v3 virou 9 + a WO 98854675 da Z26-BL-031 (data 23/11/2026, balança fora do BI por Manutenível = 0, fora do universo). Outra WO antiga aberta no mesmo ativo e dia de uma nova: WO99788136 (Z17-BL-011, 04/01/2027), que não é de calibração. Além disso, 78 WOs abertas de calibração das activities antigas (7D/14D/28D) em 23 ativos continuam existindo (verificações recorrentes, não são a calibração formal).
- Cruzamento planilha × eAM (cópia local de 19/11; **a conferir com o SharePoint**): 15 das 59 balanças têm `PRÓX. CALIBRAÇÃO` da planilha **anterior** à data da 1ª WO (3 já vencidas hoje, a maior distância 108 dias na Z06-BL-008); 7 das 35 rotas têm algum peso vencendo antes da WO da rota (0 já vencidos). Isso só aparece quando se cruza WO com a situação do ativo.

**O que o dado NÃO permite**
- **Execução real das 95 atividades:** ainda não existe (0 concluídas; `Dt Último Serviço` vazia; a 1ª WO é de 14/12). Não existe história anterior para elas no eAM com o mesmo código.
- **Passado simulado confiável:** sem `Dt Último Serviço` o passado seria só `Próxima − Intervalo`, que no plano v6 é uma data **rebalanceada, não um fato** (auditoria Quasar/last_service: igual ao real em 1 caso de 54).
- **Histórico longo:** o relatório de WOs foi gerado com `Sched Start Date = 01/11/2026` (parâmetro). WOs com Sched anterior não vêm. Para guardar execução real é preciso ampliar o parâmetro (pergunta 7).
- **Horas por recurso e por peso:** o relatório de WOs não tem Recurso; a rota é 1 WO/1 atividade com HH da rota (coerente com a decisão de 05/11: nunca ocorrência por peso).
- **Execução "real" de calibração com as activities antigas:** há 19 WOs concluídas desde 01/11 nos mesmos ativos (verificações 7D/14D/28D e 3 corretivas de calibração, ex.: Z05-BL-003 em 05/11 e 12/11; Contratada-C na Z16-BL-021 em 11/11 com 28 HH reais). Não são das 95; **PROPOSTA:** não contar no HH, só como informação (pergunta 4).
- **O que o eAM fará com as datas depois de uma conclusão** (recalcula a Próxima a partir da execução ou mantém a cadência rígida?): não está nos relatórios. A projeção do modo B é rígida (`Próxima + k × Intervalo`); o `contexto-balanceamento.md` já avisa que o eAM "suaviza" a curva real.

---

## 3. Como a página deve apresentar a dualidade

Restrições respeitadas: só o que existe em Deneb/nativo; 1600 × 900; design system EMPRESAX (azul #0057A5, escala 14/16/20/40, status só como semântica, contraste ≥ 4,5:1, sem informação redundante); **protótipo HTML aprovado antes de qualquer visual no Power BI**. Deneb não tem preenchimento com hachura nativo: "hachurado" = **preenchimento claro + contorno tracejado** (alto contraste no contorno, funciona também em daltonismo); listras com gradiente de paradas duras ficam como teste opcional no protótipo.

### Alternativa A — dois modos alternados (segmentador "Fonte")
Um gráfico; o segmentador troca entre "Lançado no eAM" e "Previsto pela periodicidade"; resumo e lista mudam junto.
- Prós: o mais simples; reaproveita quase tudo do que foi aprovado; cada modo com KPIs próprios.
- Contras: **a informação principal (B − A, o que falta lançar) fica invisível**; o usuário precisa alternar e lembrar; custo de leitura.

### Alternativa B — camadas na mesma escala semanal (RECOMENDADA)
Um gráfico demanda × capacidade por semana ISO, com barras **empilhadas por origem**:
1. WO concluída (execução real) — cor sólida escura (tom do azul da série, token `serie-seq`).
2. WO agendada (aberta) — azul sólido #0057A5.
3. Prevista pela periodicidade **sem WO** — preenchimento claro + contorno tracejado azul.
Linha de capacidade em degraus (já aprovada), linha "hoje", "▲ +N" no excesso (somando as camadas visíveis).
- **Resumo no topo do gráfico em duas colunas fixas**, "Lançado no eAM" × "Previsto pela periodicidade", e uma terceira linha de ação: "A lançar: N ocorrências / X HH · cobertura de WO hoje até a semana S". Assim a dualidade aparece sempre, sem alternar.
- **Faixa de cobertura** logo abaixo do eixo: uma linha de células por semana sombreadas pela % de HH com WO (100% = cheio; 0% = vazio). Substitui a "linha do Cut Off": mostra onde a cobertura deixa de ser 100% (hoje: depois de 2027-S02; a lacuna constante em S03 a S16 é o semanal, 7 HH/semana).
- **Segmentador nativo "Camadas"** (tabela desconectada `Param_Visao`, 3 botões): *Tudo* (padrão) / *Só WOs* / *Só periodicidade*. Para quem quer o modo puro, sem perder a comparação do resumo.
- **Lista (420 px, Deneb) com selo de origem:** "WO 184807xx · Released" (azul sólido), "WO concluída" (escuro), "prevista · sem WO" (tracejado). Seções: Atrasadas (WO aberta com data < hoje), Próximas, Concluídas (quando existirem). O resumo da semana clicada (aprovado em 21/10 e gravado em 22/10) continua, com a carga por dia somando os três tipos.
- **Painel de alertas** (nova seção da lista, aberta por um botão nativo "Alertas" ou como seção no topo): atividades sem WO, ciclos extras, duplicatas, divergência de data, balança que vence antes da WO. Cada item clicável filtra a lista. **PROPOSTA:** começar só com os 4 primeiros (os que dependem apenas do eAM).
- Prós: mostra na mesma escala o que está lançado e o que falta; o excesso de capacidade aparece mesmo que a causa esteja na parte ainda não lançada; mantém 1 gráfico + 1 lista (cabem nos 1600 × 900 atuais); reaproveita as specs `simulacao.json` e `simulacao-lista.json` (novo dataset por origem).
- Contras: leitura exige legenda clara (3 camadas); a divergência de **data** de uma WO reagendada não aparece no empilhado (aparece na lista e nos alertas); com `empilharPorArea` o gráfico teria duas dimensões de empilhamento: **manter `empilharPorArea` desligado** (segue reservado; a área vira dica).
- Espaço no topo: o segmentador "Camadas" cabe na linha de controles (hoje Horizonte 132 + Período 300 + capacidade 360 + Diretoria 140 + Área 140 = 1.072 px de 1.552 úteis); **a conferir no protótipo** com a altura de 76 px já aprovada.

### Alternativa C — dois painéis lado a lado (WO | Periodicidade), mesma escala
- Prós: comparação direta, sem legenda complexa.
- Contras: dois gráficos de ~550 px de largura; 52 semanas ficam apertadas; a lista perde espaço ou some; **informação redundante** (a parte já lançada é desenhada duas vezes), contra a regra do design system.

**Recomendação: B.** Se o usuário preferir o modo puro, o segmentador "Camadas" entrega a alternativa A sem mudar o desenho.

Nome dos modos (PROPOSTA, evitar a palavra "simulado" para o que é WO): **"Lançado no eAM"** e **"Previsto pela periodicidade"**; "simulado" só no texto de apoio do modo B ("projeção rígida: Próxima Execução + k × Intervalo").

---

## 4. KPIs e comparações por modo

Todos os KPIs abaixo são **propostas** (o usuário valida; dono da definição: gestor de Calibração/Metrologia). Capacidade e referência seguem as medidas existentes (`[Data de Referência]`, técnicos, horas seg-sex, horas sábado, `Param_Horizonte`, `Param_Periodo`).

### 4.1 Definições

| KPI | Modo A (WOs) | Modo B (Quasar) |
|---|---|---|
| Demanda no horizonte (HH) | Σ `Total Estimated Hours` das WOs abertas (*Released*, *Unreleased*, *Draft*) com `Sched Start` no horizonte | Σ HH das ocorrências `Próxima + k × Intervalo` no horizonte |
| Ocorrências | nº de WOs | nº de ocorrências |
| Capacidade, saldo, semanas acima, pico | iguais às medidas atuais, sobre a demanda do modo | idem |
| Atrasadas | WO aberta com `Sched Start` < hoje (HH e nº). **Hoje: 0** | atividade com `Próxima Execução` < hoje, conta uma vez. **Hoje: 0** (menor Próxima = 14/12/2026) |
| Executado (passado real) | WO concluída (*Complete*, *Complete - No Charges*, *Closed*): nº e HH reais (`Total Actual Hours`) por semana de `Completion Date`. **Hoje: 0 nas 95** | não se aplica (sem `Dt Último Serviço`) |
| Aderência de HH (real × estimado) | `Total Actual Hours` ÷ `Total Estimated Hours` das concluídas (**só quando houver dado; definição a validar**) | — |
| Cobertura de WO por atividade | atividades cuja **próxima** ocorrência tem WO aberta ÷ 95. **Hoje: 95/95** | — |
| Cobertura de HH no horizonte | HH com WO ÷ HH previstos (ver tabela) | — |
| A lançar | HH e ocorrências previstas **sem WO** (B − A). Primeira semana com cobertura < 100% = data sugerida do próximo Cut Off | — |
| Divergência data WO × prevista | \|`Sched Start` − (Próxima + k × Intervalo)\| em dias; nº de WOs com diferença ≠ 0. **Hoje: 0 em 139** | — |
| Ciclos extras (fora do Cut Off) | WOs com `Sched Start` > 1ª + 41 dias: **40 WOs / 40 atividades**. Informativo (carga futura já lançada) | — |
| Duplicatas | WO aberta de activity antiga no mesmo ativo e mesmo dia de uma WO das 95: **9 (Z26, mesmo serviço em outra activity; 1 no mesmo dia)**; mais 78 WOs abertas de calibração antigas em 23 ativos (informativo) | — |
| Calibração vence antes da WO | balança/rota cuja `PRÓX. CALIBRAÇÃO` da planilha < data da 1ª WO aberta; dias de exposição = WO − vencimento. **Cópia de 19/11: 15 balanças (3 já vencidas), 7 rotas** | idem (por atividade) |
| Diretoria/Área | via `Hierarquia_Ativos` (já existente); **o semanal (BLDG) não tem área** | idem |

### 4.2 Valores de hoje (referência 23/11/2026, 1 técnico, sem feriados) — FATO calculado sobre os relatórios

| Horizonte | Modo | Ocorr. | HH | Pico semanal | Sem. acima da capacidade |
|---|---|---:|---:|---|---:|
| 12 sem. (23/11/2026 a 14/02/2027) | A — WOs | 48 | 243,5 | 2026-S51: 31,5 | 0 |
| | B — Quasar | 52 | 271,5 | 2027-S01: 31,5 | 0 |
| | A ÷ B (cobertura) | 48 de 52 | 243,5 de 271,5 = **89,7%** | | |
| 26 sem. (até 23/05/2027) | A | 100 | 550,0 | 2026-S51: 31,5 | 0 |
| | B | 122 | 697,0 | 2027-S09: 35 | 0 |
| | cobertura | 100 de 122 | **78,9%** | | |
| 52 sem. (até 21/11/2027) | A | 139 | 780,5 | 2026-S51: 31,5 | 0 |
| | B | 245 | 1.463,0 | 2027-S09 e S15: 35 | 0 |
| | cobertura / **a lançar** | 139 de 245; **106 sem WO** | **53,3%**; **682,5 HH a lançar** | | |

Capacidade do horizonte: 12 sem. = 420 HH (7 h seg-sex) ou 480 (+5 h sábado); 52 sem. = 1.820 ou 2.080. Com 35 HH/semana, saldo em 52 sem.: A +1.039,5; B +357,0 (com 40 HH: +1.299,5 e +617,0). "Semanas acima" é 0 nos dois modos porque o plano v6 foi balanceado com teto de 35 HH.
Do total a lançar (682,5 HH), 343 HH são do **semanal** (49 ocorrências; só 5 WOs, 35 HH) e 339,5 HH das demais (2º ciclo de 84D/168D e ciclos seguintes).
Contraste útil: a referência de 05/11 (base `ATIVIDADES`, 1.624 HH em 52 sem., 19 semanas acima de 40) não se repete no Quasar (1.463 HH, 0 acima). As referências são de datas e fontes diferentes, mas mostram o tamanho da diferença entre a aba e o eAM.

### 4.3 O passado passa a ter execução real (muda a regra de 22/10)
- **Onde houver WO concluída:** a semana passada mostra HH real (camada "concluída"), sem rótulo "simulado".
- **Onde não houver:** fica vazio, com o aviso "sem WO concluída no relatório (a partir de dd/mm/aaaa)". **Remover** o passado simulado (`Ordem < 0`, coluna `Natureza`, 1 ano para trás) do modo eAM: a cadência para trás sobre o plano v6 não é fato. A cor cinza `#7D8D99` do passado simulado pode ser aposentada.
- **Período opcional (`Param_Periodo`)**: continua, e passa a ser útil de verdade quando houver conclusões; o período no passado só mostra camada "concluída". Conclusão/saldo/capacidade seguem só da parte futura (regra P1 mantida).
- Um peso: o relatório de WOs de hoje só cobre `Sched Start` ≥ 01/11/2026; enquanto isso, o histórico real de calibração das atividades antigas (verificações 7D/14D/28D) não é das 95 e fica de fora (pergunta 4).

---

## 5. Fontes e regras

### 5.1 O que usar de cada relatório

| Relatório | Papel | Regra |
|---|---|---|
| **Activities Routing** | Catálogo: define o **universo de atividades do projeto** (95) e valida (ativa = `Op Disable Date` vazia; recurso CS-CALIB; Usage = HH) | Chave `Activity`. Filtra os outros relatórios (Quasar 38 mil e WOs 79 mil linhas). Tipo = prefixo (`SCAL`/`ROUT`/`BLDG`) |
| **Quasar** | **Motor do modo B**: `Número do Ativo` (= `ChaveAtivo` do modelo: Asset Number de balança ou `AR-...` da rota), `Intervalo em Dias`, `HH`, `Qtde Técnicos` (→ Pessoas), `Próxima Execução`, `Dt Último Serviço` (hoje vazia; quando o eAM preencher, vira informação, não passado simulado) | Substitui as colunas equivalentes de `ATIVIDADES` (`Period.`, `Pessoas`, `HH`, `Próx. Serviço`). Cadência rígida como já aprovado em 21/10: Ordem 0 antes da referência = atrasada, conta uma vez; repetições antes da referência ignoradas |
| **WOs** | **Modo A**: o que está lançado e executado. Status → grupos: *aberta* (Released, Unreleased, Draft), *concluída* (Complete, Complete - No Charges, Closed), *fora* (Cancelled, Cancelled By PM) | Escopo = `Asset Activity` ∈ lista do Activities Routing. Data da ocorrência = `Sched Start Date` (aberta) ou `Completion Date` (concluída). HH = `Total Estimated Hours` (aberta) ou `Total Actual Hours` (concluída). Ligar à atividade por `Asset Activity`; conferir por `Asset Number` = `Número do Ativo` |
| **Asset Routes** | Conferência rota → pesos (326 vínculos). Hoje a planilha (`PESOS - GERAL[Asset Route]`) já faz o vínculo e o modelo usa isso | Não entra no modelo agora; só em testes de conferência |

Chaves: atividade = `Activity` (única, estável); ativo = `ChaveAtivo` (Asset Number / `AR-...`); WO = `Work Order No`. Relação proposta: `Dim_Atividade_eAM[Activity]` 1 → * `Fato_WO[Asset Activity]`; `ChaveAtivo` → `Hierarquia_Ativos` (como em `Fato_Atividade`, reaproveitando a lógica de rota/diretoria já validada). A rota herda a área da balança (decisão de 05/11); o semanal (`BLDG-LC17-T801-PE-001`) não tem balança: entra como "Sem área" e **cai nos filtros de Diretoria/Área**: decisão na pergunta 6.

### 5.2 O que acontece com `ATIVIDADES`
- A memória diz que o relatório do sistema substituirá a aba. **FATO:** o Quasar já tem as colunas essenciais, com os mesmos nomes de conceito, **mas não tem**: `Diretoria` (vem do modelo), `tipo atividade` (vem do prefixo), `Dia de parada ideal` e `Rota dos pesos` (já estão em `BALANÇAS - GERAL`).
- **PROPOSTA:** `Fato_Atividade` passa a ser lido do Quasar ∩ Activities Routing; a aba `ATIVIDADES` fica só como **conferência** (medida de aviso: "N atividades com Próx. Serviço diferente do eAM") e depois sai. Isso preserva a trava `ColunasObrigatorias` e o aviso da Simulação existentes, trocando o texto.
- Consequências: `Base do ciclo (sistema)` e `Rota dos pesos` (colunas opcionais de 11/11 em `ATIVIDADES`) deixam de ser necessárias para a simulação.

### 5.3 O que acontece com o botão/segmentador de modo
- Novo segmentador nativo **"Camadas"** (Tudo / Só WOs / Só periodicidade) sobre tabela desconectada `Param_Visao`. As medidas do resumo ignoram o segmentador (sempre os dois lados); só o gráfico e a lista reagem.
- Segmentadores existentes mantidos: Horizonte, Período, capacidade (técnicos, horas seg-sex, horas sábado), Diretoria, Área. O padrão de capacidade vira pergunta 5.
- Botão "Alertas": opcional (seção da lista), definido no protótipo.

### 5.4 Carga e risco técnico (para o `especialista-dados`)
- O relatório de WOs tem 22 MB / 79,6 mil linhas / 61 colunas: filtrar cedo pelas 95 activities (lista do Activities Routing em `List.Buffer`), manter ~15 colunas, ler cada arquivo uma vez. **PROPOSTA:** pedir no Orbit o parâmetro `Asset Activity` (ou outro filtro) para exportar só as 95, se o relatório aceitar; reduz peso e risco de erro. (Não verificado se aceita curinga.)
- Hoje os relatórios são arquivos soltos em `basesorbit\`. Precisam de pasta fixa no SharePoint, nomes estáveis (sobrescritos a cada exportação) e leitura por `SharePoint.Contents`, como nas outras consultas. Trava de cabeçalhos para os 4 relatórios.
- `ReportDetails` (Generated Date) vira a "data dos dados" na página.
- Status do WO é texto; tratar desconhecido como "outro" e avisar, em vez de quebrar.
- O eAM pode recriar/recalcular WOs (já aconteceu: 10 WOs canceladas e 120 concluídas em 19/11 entre duas exportações). Por isso a lista deve mostrar a data do relatório.

---

## 6. Perguntas em aberto (prioridade, com minha recomendação padrão)

1. **O eAM (Activities Routing + Quasar + WOs) passa a ser a fonte oficial da Simulação e a aba `ATIVIDADES` vira só conferência?** Confirma também que o foco volta ao Power BI agora. *Recomendação:* sim; manter `ATIVIDADES` só para o aviso de divergência. (Evidência: 0 de 94 datas iguais; conferir se o SharePoint tem o mesmo que a cópia local.)
2. **Aprova a alternativa B (camadas na mesma escala, resumo em duas colunas, segmentador "Camadas")?** *Recomendação:* B; se quiser o modo puro, é só o segmentador. A, só se preferir simplicidade máxima; C não.
3. **Depois da primeira execução, a projeção do modo B continua rígida (`Próxima + k × Intervalo`) ou deve recalcular a partir da data concluída?** *Recomendação:* rígida na versão 1, com nota "o eAM pode recalcular"; passar a recalcular só quando houver WOs concluídas para validar a regra do eAM. Reagendou uma WO: a WO manda (modo A) e a divergência aparece nos alertas.
4. **Quais WOs entram?** Só as 95 atividades do projeto, ou também as WOs abertas/concluídas de calibração das activities antigas nos mesmos ativos (78 abertas, 19 concluídas desde 01/11)? E as 9 duplicatas do Z26 (a 10ª, da BL-006, o usuário já cancelou), fora da conta? *Recomendação:* só as 95 no HH; as antigas e as duplicatas como alerta informativo (sem somar); WOs canceladas ficam fora, de modo que, quando o usuário cancelar as duplicatas, a página acompanha sozinha.
5. **Capacidade padrão da página:** 35 HH/semana (1 técnico, 7 h seg-sex, sem sábado, decisão de 06/11) ou 40 (a atual, com 5 h no sábado)? *Recomendação:* 35 (muda os padrões de `Param_Horas_Sabado` para 0 e o valor salvo no segmentador). Feriados continuam fora até haver calendário oficial.
6. **O atendimento semanal (7 HH/semana, 343 HH em 52 sem.) entra na demanda?** Tem só 5 WOs e hoje é invisível na `ATIVIDADES`; não tem área/diretoria. *Recomendação:* entra como tipo próprio "Atendimento semanal" na Diretoria e na Área REFINARIA (decisão de 23/11: não some com o filtro de Área REFINARIA); o alerta "a lançar" mostra a próxima semana sem WO (20/01/2027).
7. **Histórico e frescor:** quem exporta os relatórios, com que frequência e onde gravar? Ampliar o parâmetro do relatório de WOs (hoje `Sched Start` ≥ 01/11/2026) para guardar execução real? *Recomendação:* exportação semanal (segunda-feira) e sempre após rodar o formulário, em pasta fixa do SharePoint com nomes estáveis; `Sched Start` desde 01/01/2026 se o Orbit permitir, filtrado às 95 activities; "Dados do eAM de dd/mm" visível.
8. **Alertas e regras de execução:** (a) concluída = *Complete*, *Complete - No Charges* e *Closed*? (b) ciclos extras fora do Cut Off e a data de exposição ("calibração vence antes da WO") entram na v1 ou ficam para depois? *Recomendação:* (a) sim; (b) ciclos extras como informativo, "vence antes da WO" na v1 se a cópia do SharePoint confirmar os 15 casos.

Itens que não são perguntas (deixados como estão): RLS (nenhuma), volume (WOs 79,6 mil linhas, modo Import, filtradas às 95), licença (pendente desde a etapa 1).

---

## 7. Próximos passos e divisão do trabalho

Ordem: **responder as perguntas 1 a 6 (7 e 8 podem ir junto da v1) → modelo → protótipo → aprovação → specs e gerador**. Nenhum visual no Power BI antes da aprovação do protótipo.

| # | Passo | Dono | Saída |
|---|---|---|---|
| 1 | Respostas às perguntas (esta sessão) | usuário | decisões registradas (ADR curto, `decisoes/`) |
| 2 | Modelo: consultas dos 4 relatórios (filtro cedo, pasta SharePoint, trava de cabeçalhos), `Dim_Atividade_eAM`, `Fato_WO`, `Atividade_Ocorrencia` reescrita (união WO + projeção rígida da parte sem WO; sem `Ordem < 0`), `Param_Visao`; medidas por modo (demanda, capacidade, saldo, acima, atrasadas, executado, cobertura, a lançar, divergência, ciclos extras, duplicatas, vence antes da WO); `[Data dos dados do eAM]`; conferência com os números da seção 4.2 e com a referência de 23/11 | **especialista-dados** (Desktop fechado; backup em `_backup/`; atualizar `templates/data-model-tmpl.md` e `templates/measures-catalog-tmpl.md`; registrar a tabela de referência no `CLAUDE.md`) | modelo validado em Python contra os relatórios; passo a passo de validação no Desktop |
| 3 | Protótipo `prototipos/simulacao-dual/` (HTML + CSS + JS, 1600 × 900, dados reais da cópia local, só o que dá em Deneb/nativo, rodapé com o que vira nativo e o que vira Deneb): alternativa B, resumo em duas colunas, camadas, faixa de cobertura, lista com selo de origem, alertas, aviso de dados antigos, estado "sem execução registrada"; opção de listras no preenchimento tracejado como teste | **especialista-relatorio** (com `especialista-design` na auditoria de contraste e paleta com `paleta.py`) | protótipo e notas; **pausa para aprovação do usuário** |
| 4 | Aprovação do protótipo | usuário | aprovado ou ajustes |
| 5 | Specs Deneb (`simulacao.json`, `simulacao-lista.json`) e `gerar_pagina.py` (segmentador "Camadas", capacidade padrão, textos), teste com `vl-convert` | **especialista-relatorio** | página gerada; backup |
| 6 | QA (`checklists/qa-checklist.md`) e validação no Desktop com a referência de 23/11 | **especialista-qa** + usuário | gate de QA |

Dependências cruzadas: o `especialista-relatorio` precisa das medidas do passo 2 (nomes e campos) antes das specs; o protótipo (passo 3) pode começar em paralelo ao modelo com os números da seção 4.2, que já são reais.

---

## 8. Apêndice — como os números foram obtidos

- Python 3, `openpyxl` em `read_only`, sobre os 4 arquivos de `basesorbit\` (Generated Date 23-Nov-2026): escopo = as 95 `Activity` do Activities Routing; Quasar filtrado pela coluna `Atividade` (95 linhas, todas CS-CALIB, Status "No Prazo"); WOs filtradas por `Asset Activity` (139 linhas).
- Modo B: para cada atividade, ocorrências `Próxima Execução + k × Intervalo em Dias` (k ≥ 0) com data de 23/11/2026 até o fim do horizonte (referência + 7 × semanas, exclusivo); modo A: WOs com `Sched Start` no mesmo intervalo; semana ISO; capacidade = dias úteis × 7 h (+ sábados × 5 h), sem feriados.
- Cobertura: ocorrência prevista coberta se existe WO da mesma atividade na mesma data (casamento por dia).
- Cut Off por atividade = `Próxima Execução` + 41 dias (regra de `07_cutoff_form_wo_rotas.xlsx`).
- Cruzamento de vencimento: `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` local (19/11 10:53), balanças com `Manutenível` verdadeiro (59) pelo `Asset Number`; rotas pelo mínimo de `PRÓX. CALIBRAÇÃO` dos pesos manuteníveis com `Asset Route` preenchida. **Pode diferir do SharePoint.**
- Divergência a conferir: a referência de 05/11 do BI fala em 60 balanças; o eAM tem 59 `SCAL` + 1 semanal, e a `ATIVIDADES` local tem 59 balanças + 35 rotas (94 linhas, sem o semanal).
- Auditorias de origem: `balanceamento\auditoria_eam\auditoria_eam_{quasar,activities_routings,asset_routes,last_service,wos_v2,wos_v3}.md` e `correcoes_eam\00_RESUMO.md` (v3 de 19/11: 139 WOs, 0 concluídas, 10 duplicatas Z26, 40 ciclos extras; **nesta exportação de 23/11 mudaram só**: intervalo 168 corrigido nas rotas 232 e WO 95096652 cancelada (duplicatas 10 → 9); as 139 WOs das 95 atividades seguem todas *Released*).
