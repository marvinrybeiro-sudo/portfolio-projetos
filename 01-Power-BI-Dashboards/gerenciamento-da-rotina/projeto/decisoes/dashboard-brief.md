# Dashboard Brief — Gerenciamento da Rotina (EMPRESAX · PC&S) — versão nova, refeita do zero

> Fase 1 (Discovery), etapa 1. Preenchido em 06/12/2026 a partir de `templates/dashboard-brief-tmpl.md`. Nada de medida ou visual antes de este brief ser aprovado (Artigo I).
> **Documento interno EMPRESAX.** Fontes: `documentacao/00`–`07`, `contextocorporativo/` (R005, DMS, Projeto Gerencial, ROADMAP, bases de 02/12/2026), `qualidade/` (R01–R29, perfil de 02/12, reconciliações de fev e nov/2026). O PBIP atual (`ProjetoPbipGR/`) serve só como referência do que existe hoje.
> Convenção: **[R005]** = está na norma PR-0028 R005, aprovada em 30/03/2026. **[fato]** = conferido num arquivo do projeto. **[proposta]** = recomendação do Discovery que **precisa do aval do usuário/dono do processo**. **[D-n]** = decisão pendente (seção 11).

## 1. Pergunta(s) de negócio

**Que decisão este dashboard apoia?**
Na reunião semanal de gestão do PC&S, os gerentes e o coordenador decidem **quem precisa ser cobrado ou apoiado** para cumprir a rotina obrigatória da R005 (inspeções, CCFV, DDS, T&M, Inova/Atitude, treinamento, férias). Para isso, precisam ver, por pessoa e por indicador, o que foi feito, o que faltou e o que foi justificado.

**O que a pessoa faz diferente depois de olhar?**
- **Gerente (Refinaria, Redução, Porto, Gerente Sr.):** leva para a pauta do DMS a lista nominal de quem não atingiu a meta, cobra quem tem pendência sem justificativa e redistribui demanda quando a ausência é justificada (férias, restrição, PAS).
- **Coordenador, planejador ou analista:** vê o que ainda falta na semana ou no mês (por exemplo, "faltam 2 CCFV até sexta") e lança a justificativa quando não pode cumprir.
- **Quem cuida do painel (PCI):** vê quando uma fonte não atualizou ou quando uma pessoa ficou fora do cadastro.

**Evidência [fato]:**
- `Modelo Padrão DMS PC&S.pptx`, slide 4: o DMS Nível 2 tem o bloco "Gerenciamento da Rotina (5 min)". Pelo slide 6, participam os gerentes PC&S (Ref/Red/Por) e o Gerente Sr.
- O entregável do bloco inclui "**Meta não atingida nominal**", "Treinamentos a vencer", "InovEmpresaX do mês" e "Ações a vencer". A relação item × bloco foi lida pela ordem do texto do slide e precisa ser confirmada.
- `Pautas do Dia DMS.pptx`, slide 24 (novembro): "PARE: 01 pendente · NP: 02 pendentes · CCFV: todos, com exceção de um, pendentes · InovEmpresaX aprovados · Treinamentos a vencer em dez/jan/fev". Ou seja, **o uso real é uma lista nominal de pendências**, e não um velocímetro.

**Perguntas que a tela precisa responder em 10 segundos:**
1. Quem está abaixo da meta **nesta semana / neste mês**, em qual indicador, e quanto falta?
2. Dessas pendências, quais têm justificativa e quais não têm?
3. A equipe (por área: Refinaria, Redução, Porto) está melhor ou pior que na semana ou no mês anterior?
4. Quem tem treinamento vencido ou a vencer em até 30/60/90 dias, e quem tem férias pendentes de marcar ou gozar? Fórmula do "100%" em [D-7].
5. *(Apoio)* Os dados estão atualizados? Mostrar data de corte e data de atualização por fonte.

## 2. Público-alvo

| Perfil | Quantidade | Nível de detalhe | Fonte |
|---|---|---|---|
| Gerente Sr. e gerentes PC&S (Ref/Red/Por) | ~4 | Visão da equipe por área; lista nominal de pendências; tendência semana a semana | slide 6 do Modelo DMS [fato]; quantidade **a confirmar** |
| Coordenadores de contrato (medidos) | 17 (Organograma) a 20 (cadastro do painel) | A própria linha: o que fez, o que falta, as justificativas | Organograma × `dResponsavel` divergem [fato] → [D-6] |
| Planejadores (Contratada-C/PCI) e analistas (medidos) | 7 no Organograma; 5 + 2 no cadastro | Só os indicadores que valem para a função ([D-6]) | idem |
| PCI / responsável pelo painel | 1–2 | Saúde das fontes, cadastro e metas | ROADMAP, aba Dashboards: "Responsável: Colocar HELENA" [fato] |

## 3. Cadência

- **Uso:**
  - Semanal, no DMS / reunião de gestão. O dia não foi confirmado. Na aba Agenda (Projeto Gerencial) há "Reunião de alinhamento coordenação" na segunda, "Reunião Gerentes PC&S" na quinta e DMS das áreas na sexta [fato]. Falta saber em qual delas a tela é projetada → [D-8].
  - Mensal: fechamento (Copa de Segurança, InovEmpresaX do mês).
  - Diário: consulta individual (o que falta hoje).
- **Atualização:**
  - Hoje, pela aba "Dashboards" do `ROADMAP PC&S - Ago.26.xlsx` [fato]: InovEmpresaX, CCFV, Inspeções via App, DDS, T&M e Notificação/PARE são **diários**; Treinamento e Férias são **quinzenais**.
  - **[proposta]** 1 atualização agendada por dia útil, cedo, antes das reuniões. Não há pedido de tempo real.

## 4. KPIs — definição operacional (alinhada à R005)

**Regra geral [proposta]:**
- Cada indicador é medido **na cadência nativa da norma** (diário, semanal ou mensal).
- A meta de um período maior é a **soma das metas** dos dias ou semanas dentro dele. Não se usa conversão fixa do tipo "1/dia = 20/mês".
- A meta é **por pessoa**, só para quem a norma cobra, descontada dos dias justificados ([D-5]).
- Aderência = realizado ÷ meta. A forma de exibição é decidida na Fase 4.

### 4.1 KPIs principais (3–5, como pede o template)

| # | KPI | Pergunta | Fórmula em português | Unidade | Dono da definição |
|---|---|---|---|---|---|
| K1 | **Pendências da rotina (nominal)** | Quem não cumpriu o quê? | Pares pessoa × indicador no período com realizado < meta descontada, separados em "sem justificativa" e "com justificativa" | nº de pessoas / lista | Dono do processo R005 [D-5] |
| K2 | **Aderência por indicador** | A equipe cumpre a norma em cada entrega? | Σ realizado ÷ Σ meta descontada, por indicador. Teto de 100% por pessoa antes de somar? → [D-5] | % | idem |
| K3 | **Realizado × meta por pessoa** | Quanto falta para cada um? | Realizado − meta (negativo = falta), mesmo sinal em todas as cadências | registros | idem |
| K4 | **Treinamento em dia** | Alguém está vencido? | Fórmula a definir → [D-7] (R005: 100% mensal, sem fórmula) | % e lista | Gestão de treinamento / dono R005 |
| K5 | **Férias em dia** | Alguém tem férias pendentes? | Fórmula a definir → [D-7] (R005: 100% anual, sem fórmula) | % e lista | idem |

**Índice consolidado (média ponderada de indicadores):** **não proposto** na v1. A R005 não define pesos (D21); hoje os pesos são 10% × 9 e viram média simples. Ver [D-5].

### 4.2 Catálogo de indicadores (alimentam K1–K3)

| Indicador | Meta e público na R005 | Painel atual | Divergência | Fonte do realizado (o que conta como 1) | Data que conta |
|---|---|---|---|---|---|
| Inspeção de ATP | **1 por dia** · Coordenador | 1/5/20; fórmula = Inspeções + CCFV | 🔴 **Fórmula errada.** ATP, AST e RC mostram o mesmo número; a lista ATP não é contada; o total soma Inspeções 4× e CCFV 3× (R03, R21) | **[D-2]** | [D-2] |
| Inspeção de AST | **1 por dia** · Coordenador | idem | 🔴 idem | **[D-2]** | [D-2] |
| Inspeção de Riscos Críticos | **1 por dia** · Coordenador | idem | 🔴 idem | **[D-2]** | [D-2] |
| Registro de CCFV | **2 por semana** · Coordenador | 1/dia · 5/semana · 20/mês | 🔴 **Meta diverge** (R04). A planilha `Rotina PMO Contratos.xlsx` (modificada em 23/11/2026) também diz **5/semana**, enquanto o `Projeto Gerencial PC&S.xlsx` (24/08/2026) diz 2 → **duas matrizes "oficiais"** [D-1] | Export `safetyincidentselfreport`, `Event Report Type` = "CCFV - Critical Control Field Verification", autor = `CreatedBy` (e-mail) | `DateOccurred` |
| Participação em DDS | **3 por semana** · Coordenador | —/3/12 | 🟢 Meta coerente; a meta mensal fixa de 12 some com a regra geral | Lista DDS (TIMEPLAN), autor = `Created By.email` | `DATA DO DDS` |
| Registro de tempos e movimentos | **1 por semana** · Coordenador | 1/semana para **todas as funções**; mês = nº de semanas do mês (5–6), não 4 | 🟠 **Público diverge** (R05). A matriz PMO tem uma linha à parte, "Lançamento de T&M por planejador, 1/semana, PCI" → [D-6] | Lista Produtividade (TIMEPLAN). **Sem export local** (não reconciliável hoje) | a confirmar (Created × data do registro) |
| Inova / Atitude | **2 por mês** · **Todos** | 2/mês só para Coordenador | 🟠 **Público diverge** (R06). A matriz PMO diz **3/mês** [D-1]. Status elegível e crédito (remetente × participante) indefinidos (M1 do perfil) → [D-6] | Export `REPORT_INOVEMPRESAX` (o mais recente), `Remetente`; status a decidir | `Data Envio` |
| Notificação de Perigo | **Não consta** | 1/mês por pessoa (sem multiplicar pelo nº de meses) | 🟠 **Sem base normativa** (R07) → [D-3] | Forms EHS "Notificação de Perigo e PARE", `Ferramenta` = Notificação, vínculo por matrícula `ID` | `Data` da ocorrência × `Start time` (D15) |
| PARE | **Não consta** | idem | 🟠 idem → [D-3] | idem, `Ferramenta` = PARE | idem |
| Controle de treinamento | **100% · mensal** · Todos | `%Treinamento` = OK ÷ Vencidos (pode passar de 100%) | 🟠 Fórmula não mede "100%" (R22) → [D-7] | "Tabela de Treinamentos Vencidos ou Perto do Vencimento", **1 arquivo** (hoje empilha 3 cópias, B2) | situação na data do export |
| Controle de férias | **100% · anual** · Todos | `%Ferias` (a consulta está quebrada: o layout mudou, B1) | 🟠 Fórmula indefinida → [D-7] | "Controle de férias PC&S 2026" (2 cópias no site) | Saída/Retorno |

**Calendário (afeta todas as metas diárias e semanais):**
- O painel atual conta feriado como dia útil: 262 dias úteis em 2026, contra 249 pela leitura usual (R08).
- A meta diária conta sábado e domingo (R10).
- A "semana do mês" funde semanas de meses diferentes (R09).
- A R005 não define dia útil nem semana → [D-4].

**Divergências em uma linha:**
1. ATP, AST e RC devem ser **3 entregas distintas** (hoje é a mesma fórmula).
2. CCFV vale **2/semana** pela R005 (hoje 1/dia, 5/semana, 20/mês).
3. Notificação e PARE **não têm meta** na norma.
4. Feriado conta como dia útil e a meta diária conta fim de semana.
5. O público de T&M e Inova é diferente da norma.
6. Treinamento e Férias têm "100%" sem fórmula.
7. Há duas matrizes de metas internas divergentes (PMO × Projeto Gerencial/R005).

## 5. Fontes de dados

Nenhuma fonte nova foi encontrada depois de 02/12/2026: todas as cópias locais são de 02/12, 14:50. Duas planilhas de apoio ainda não estavam documentadas e entraram neste brief: **`Rotina PMO Contratos.xlsx`** (matriz de metas divergente) e a aba **Agenda** do `Projeto Gerencial PC&S.xlsx`.

| Fonte | Tipo / onde | Volume (cópia de 02/12) | Quem mantém | Acesso confirmado? |
|---|---|---|---|---|
| Lista DDS | Lista SharePoint TIMEPLAN | 736 itens (352 de 2026) | Coordenadores (lançamento) | Sim no modelo atual; export local só até 13/04/2026 |
| Lista Inspeção de Atividades | Lista SharePoint TIMEPLAN | 452 itens (147 de 2026) | Coordenadores (app) | idem; export local só até 11/03/2026 |
| Lista ATP | Lista SharePoint TIMEPLAN | **sem export local** | Contratada lança; coordenador valida | Sim no modelo; **pedir export** |
| Lista Produtividade (T&M) | Lista SharePoint TIMEPLAN | **sem export local** | Coordenadores (app) | idem; **pedir export** |
| CCFV `safetyincidentselfreport` | Excel `.xls` (16 MB), site PCI | 53 181 linhas da planta em 2026; **1 674** do cadastro | Export do sistema EHS (numerado: `(50)`, `(51)`…, que se acumulam) | Sim |
| Inova `REPORT_INOVEMPRESAX_…` | Excel, site PCI | ~4 mil iniciativas (Sheet1) e ~6 mil participações (Sheet2); 89 do cadastro | Export do portal Inova | Sim |
| Notificação de Perigo / PARE | Excel do Forms, site SITESEGURANCA | Export local = **outro extrato, só junho/2026** (24 663 linhas da planta) | EHS | Sim no modelo; **pedir cópia da fonte real (ano inteiro)** |
| Treinamentos Vencidos/Perto | Excel (aba `Export`), pasta TREINAMENTOS, TIMEPLAN | ~75 mil linhas da planta; 359 no escopo; **3 cópias** no site | Export (sistema de treinamento — dono a confirmar) | Sim |
| Controle de férias PC&S 2026 | Excel, TIMEPLAN | 79 linhas (2 por pessoa) + 365 colunas de calendário; **2 cópias** | PC&S (manual) | Sim; layout ≠ consulta atual |
| Justificativas `Gerenciamento da Rotina.xlsx` | Excel, TIMEPLAN | 25 pessoas × 365 colunas de data (2026), 1 306 células, **texto livre** (68 motivos distintos depois de normalizar) | Cada pessoa / PC&S (manual, diária) | Sim |
| Cadastro de pessoas (`dResponsavel`) | **Digitado dentro do modelo** | 27 ativos (+2 excluídos por nome) | Autor do PBIP | — → [D-6]: migrar para planilha (Organograma?) |
| Metas (`dIndicador`) | **Digitado dentro do modelo** | 9 indicadores | Autor do PBIP | — → [D-1]: planilha com vigência |
| Feriados | Digitado no M (13 nacionais 2026) | — | Autor do PBIP | — → [D-4] |
| Organograma (`Projeto Gerencial PC&S.xlsx`) | Excel, DMS | 24 pessoas (17 coord., 7 plan.) | Gestão PC&S | Sim (local); candidato a cadastro mestre |

**Regras de fonte [proposta]:**
- A fonte oficial é o SharePoint. As cópias em `contextocorporativo/` servem só para análise e reconciliação (somente leitura).
- Cada fonte de arquivo lê **1 arquivo definido**, o mais recente por data, e nunca `{0}` nem empilhamento de cópias.
- Navegação direta à pasta, trava de colunas obrigatórias e ano parametrizado.
- **Não cruzar** o painel "Gerenciamento da Rotina - Contratadas" (artefato distinto).

**O que as fontes NÃO permitem (riscos a aceitar ou tratar):**
- **Treinamento e Férias não guardam histórico:** cada export ou planilha mostra a situação *atual* e é sobrescrito. Não dá para reconstruir "% em dia em outubro" sem guardar uma foto por mês → [D-7].
- **O cadastro não tem data de entrada nem de saída:** quem sai é apagado ou filtrado por nome (exemplo: uma pessoa excluída de todo o relatório), e o histórico dessa pessoa some dos totais do passado → [D-6].
- **As metas não têm vigência:** trocar CCFV de 5 para 2 por semana reescreve todo o passado. Também não se sabe que meta valia antes de 30/03/2026 → [D-1].
- **As justificativas são uma grade de 365 colunas de 2026, em texto livre e sem trilha de alteração:** qualquer célula pode ser editada depois da reunião. Em janeiro/2027 a grade quebra (cabeçalhos mudam) → [D-5]/[D-7].
- **O status das listas e do Inova muda com o tempo** (Pendente → Aprovado/Devolvido): a contagem de um mês fechado pode mudar depois.
- **A lista de Inspeção não tem campo "tipo de inspeção" (ATP/AST/RC):**
  - `OPORTUNIDADE ATP` (SIM 150/452) indica uma *oportunidade encontrada*, e não "inspeção de ATP".
  - `RISCO CRÍTICO IDENTIFICADO` está vazio em 352 de 452 itens (campo provavelmente novo).
  - Não existe campo de AST.
  - A matriz PMO marca Riscos Críticos como "Criar App/List" (sem base) → [D-2].
- **Sem export local de ATP e T&M:** não há como reconciliar esses dois em Python até chegar uma cópia.
- **O vínculo registro → pessoa** é por e-mail (CCFV, Inova, listas) e por matrícula (Notificação/PARE). Uma pessoa ativa está sem matrícula, e uma pessoa do Organograma está fora do cadastro (perfil A3/A4).

## 6. Segmentação / segurança (RLS)

**[proposta] RLS não necessária na v1.** O painel é usado por uma equipe pequena e interna (gerentes PC&S + pessoas medidas), e a pauta do DMS já expõe a lista nominal entre os participantes.

Ressalvas:
- **Minimizar dados:** carregar só registros das pessoas do cadastro (os exports trazem a planta inteira) e só colunas usadas. Texto de justificativa médica ("Atestado", "Restrição médica") deve virar **categoria**, sem texto livre.
- **Distribuição só pelo App** para o grupo PC&S.

Confirmar em [D-8] se coordenadores devem ver os colegas.

## 7. Volume de dados (estimado)

**Import** sem dificuldade, se as consultas filtrarem cedo.

| Fonte | Linhas brutas por ano | Linhas depois do filtro (cadastro) |
|---|---|---|
| CCFV | ~55 mil (`.xls` de 16 MB) | ~2 mil |
| Notificação/PARE | ~25 mil **por mês** → ~300 mil/ano | centenas |
| Treinamento | ~75 mil | ~360 |
| Inova | ~4 mil + 6 mil | ~100 |
| DDS, Inspeção, ATP, T&M | centenas a poucos milhares | — |
| Justificativas | 25 × 365 | — |

O custo está na **leitura** (SharePoint.Files varre sites inteiros; TIMEPLAN é lido 3×), e não no modelo.

## 8. Restrições

- **Prazo:** não informado → [D-8].
- **Licenciamento:** o modelo atual já está publicado no workspace "MI - SLU - Lead Team Operation Reports" (Pro ou superior, provavelmente). A **confirmar com a TI**, junto com quem é o dono no Serviço e se existe App.
- **Compliance:** dados internos EMPRESAX, com nomes, matrículas e motivos de ausência. Nada sai da máquina ou do tenant; repositório privado; `*.xlsx` e `_backup/` fora do Git.
- **Tenant:** política de visuais do AppSource (Deneb) a confirmar com a TI (ADR-001 é de outro projeto e precisa de ADR próprio aqui).
- **Não alterar** `ProjetoPbipGR/`, `_backup/` nem `contextocorporativo/`. A versão nova nasce em pasta própria (decisão da etapa 0).

## 9. Fora de escopo (v1)

- Os indicadores da R005 que o painel não acompanha: ronda, prontos, paradão, ver e agir, ministrar treinamento, clube do livro, voluntariado, melhoria estruturada, recursos compartilhados, PAS, plano de ação e glosas de T&M, régua de contratação, redução de custo, RDO/RSO/headcount, diagnóstico de contratos. Hoje não têm base de dados; a matriz PMO diz "criar".
- Metas dos gerentes (Feedback, You Make a Difference etc.).
- O painel "Gerenciamento da Rotina - Contratadas".
- Histórico anterior a 2026. As listas têm itens de 2025 (ex.: 384 DDS), mas não havia norma de metas → confirmar em [D-7].
- Correção das fontes pelo time do BI. Ajustes de planilha (lista suspensa de justificativa, matrícula faltante) são **pedidos ao dono**.

## 10. Critérios de aceite [proposta — confirmar com o usuário]

1. **Números:**
   - Para uma data de referência aprovada, cada pessoa × indicador × período (dia, semana, mês) bate **exatamente** com a réplica Python (`qualidade/scripts/regras_rotina.py`, atualizada para as regras novas).
   - As divergências são listadas por chave em `checklists/qa-desktop-AAAA-MM-DD.md`.
2. **Regras:** os testes `test_convergencia` de R03, R04, R05, R06, R08 e R22 deixam de estar em *skip* e passam com a regra decidida.
3. **Uma definição por KPI (Artigo IV):** sem duas "metas mensais"; mesmo sinal de variação em todas as cadências; sem exclusão de pessoa por nome em filtro de página.
4. **Virada de ano:** atualizar com datas de 2027 simuladas não quebra nenhuma consulta. O ano não está cravado em nenhum ponto.
5. **Robustez:** uma cópia nova de arquivo no site não duplica nem troca a base. Coluna obrigatória ausente → erro claro na atualização.
6. **Uso:** um gerente responde às perguntas 1–3 da seção 1 em até 10 s, no protótipo HTML e depois no Power BI.
7. **Desempenho:** limite de tempo de abertura e de clique **a definir com o usuário** (Artigo VI). A linha de base é medida no painel atual.
8. **Publicação:** distribuído por App, com atualização agendada sem falha por 2 semanas seguidas.

## 11. Decisões pendentes (fecham o gate) — ver resumo na resposta do Discovery

| # | Decisão | Recomendação | Quem decide |
|---|---|---|---|
| D-1 | Qual matriz de metas vale (R005 × `Rotina PMO Contratos.xlsx` × painel) e desde quando | R005, em planilha de metas com vigência (de/até) | Responsável/aprovadora da R005 |
| D-2 | De onde vem cada inspeção (ATP, AST, RC) e o que conta como 1 | Campo "tipo de inspeção" no app + regra de transição | idem + dono do app |
| D-3 | Notificação/PARE têm meta? | Só acompanhamento (contagem, sem status) até haver meta aprovada | idem |
| D-4 | Dia útil, feriados e semana | Seg–sex exceto feriados (lista em planilha); semana ISO seg–dom | idem |
| D-5 | Justificativa: motivos válidos, efeito na meta, status, teto e consolidado | Lista fechada; dia justificado sai da meta; OK > Justificado > Pendente; teto por pessoa; sem índice ponderado na v1 | idem |
| D-6 | Quem é medido em cada indicador (cadastro mestre, funções, datas) | Organograma como cadastro, com "participa da rotina" e datas de entrada/saída; público conforme a R005 | Gestão PC&S |
| D-7 | Treinamento e Férias: fórmula do 100%, arquivo oficial e histórico (2027) | Pessoas sem vencido ÷ pessoas do cadastro; foto mensal guardada; painel multiano | idem |
| D-8 | Reunião, público, acesso, prazo e aprovador do brief | DMS semanal; sem RLS; aprovador = dono do processo | Usuário |

## 12. Divisão do trabalho depois do gate

Sequência: os **dados vêm primeiro**; o protótipo HTML pode correr em paralelo, depois das decisões D-1, D-4 e D-5.

**`especialista-dados`** (modelo novo, em pasta nova; nunca em `ProjetoPbipGR/`):
1. **Etapa 0:** pasta curta e backup.
2. **Etapa 2 — modelo estrela:**
   - **Dimensões:** `dPessoa` (cadastro mestre com vigência e "participa da rotina"), `dIndicador` (metas com vigência, cadência nativa e público por função), `dCalendario` (dinâmico, dia útil sem feriado, semana conforme D-4, sem data/hora automática), `dMotivoJustificativa`.
   - **Fatos:** `fRegistroRotina` (grão: 1 registro de rotina × pessoa × indicador × data, empilhando DDS, inspeções, CCFV, T&M, Inova, Notificação/PARE); `fJustificativa` (pessoa × data útil × motivo); `fTreinamentoFoto` e `fFerias` (foto por data de export).
   - **Consultas M otimizadas:** navegação direta, 1 arquivo mais recente, trava de colunas, `Text.Lower(Text.Trim())` antes de todo vínculo, ano parametrizado.
3. **Etapa 3:** catálogo de medidas (`templates/measures-catalog-tmpl.md`) — Realizado, Meta descontada, Variação, Aderência e Status: uma definição cada.
4. **Testes e réplica:** junto com `qualidade-regras` e `qualidade-reconciliador`, atualizar `qualidade/regras/` (R01–R29) e a réplica no mesmo passo de cada regra.

**`especialista-relatorio`** (protótipo HTML **antes** de qualquer visual):
1. `prototipos/rotina-visao-geral/`, partindo de `prototipos/_modelo/`, com dados reais da cópia local:
   - grade pessoa × indicador da semana/mês com status em texto + cor;
   - lista "meta não atingida nominal";
   - tendência por área;
   - data de corte por fonte.
2. Depois: página de detalhe por indicador (drill-through único, no lugar das 8 páginas iguais), página da pessoa, página Pessoas (Treinamento/Férias) e "Sobre os dados" (metas e fontes).
3. Rodapé de cada protótipo dizendo o que vira Deneb e o que vira nativo. Crítica do `especialista-design`.
4. Só depois da aprovação: specs e gerador.
5. ADR de visuais deste projeto (Deneb × nativo), após a resposta da TI.

## 13. Decisões tomadas (06/12/2026)

O usuário aceitou todas as recomendações da seção 11 em 06/12/2026 ("aceito as recomendações, pode seguir"). Elas valem como **regra de construção da v1**. A confirmação formal pelo responsável e pela aprovadora da R005 continua pendente (`pendencias.md`), e regra que o dono mudar volta como alteração.

| # | Decidido | Ponto em aberto (padrão adotado até resposta) |
|---|---|---|
| D-1 | Metas da R005, em tabela de metas com vigência (de/até). CCFV 2/semana; Inova 2/mês para todos | Meta antes de 30/03/2026: usar R005 desde 01/01/2026 e marcar na tela |
| D-2 | ATP = lista ATP; AST = lista de Inspeção; RC = Inspeção com risco crítico = SIM (transição, marcada na tela). Pedir campo "tipo de inspeção" no app | Quando o campo existir, ele substitui a regra de transição |
| D-3 | Notificação e PARE: só contagem, sem meta nem status | — |
| D-4 | Dia útil = seg–sex exceto feriados (lista em tabela); semana ISO seg–dom | Feriados: nacionais + estaduais (MA) + municipais (a cidade-sede) na tabela, editável |
| D-5 | Motivos em lista fechada; dia útil justificado sai da meta; OK > Justificado > Pendente; teto de 100% por pessoa; sem índice ponderado | Mapeamento texto livre → motivo: proposto pelo dados, revisado pelo usuário |
| D-6 | Cadastro mestre (base Organograma) com "participa da rotina" e datas de entrada/saída; público conforme R005 (T&M só Coordenador; Inova todos) | Inova conta o remetente; status elegível a confirmar |
| D-7 | Treinamento = pessoas sem vencido ÷ pessoas do cadastro; 1 arquivo oficial por fonte; foto mensal; modelo multiano | v1 começa em 2026 (2025 fora); ano não fixo no código |
| D-8 | Coordenadores veem os colegas, sem RLS | Reunião, prazo, aprovador formal e dono no Serviço: em `pendencias.md` |

---
**Status:** Aprovado pelo usuário para construção (06/12/2026). Confirmação formal do dono do processo R005 pendente.
**Aprovado por:** usuário (06/12/2026) · dono do processo: pendente
