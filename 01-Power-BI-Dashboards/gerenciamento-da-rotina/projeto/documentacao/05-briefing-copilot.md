# Briefing para o Copilot da empresa — Gerenciamento da Rotina

> **Como usar:** copie tudo a partir da linha "PROMPT" e cole no Microsoft 365 Copilot (ou Copilot do Teams/SharePoint). Se a resposta vier cortada, peça "continue a partir do bloco X". Traga a resposta de volta como arquivo `06-respostas-copilot.md` nesta pasta.
> Se o Copilot tiver limite de tamanho, envie um bloco por vez (A, B, C, D, E).

---

PROMPT

Você vai me ajudar a documentar o painel Power BI **"Gerenciamento da Rotina"** da EMPRESAX. Use tudo a que tem acesso (sites SharePoint, listas, planilhas, Teams, e-mails, procedimentos, apresentações) e **cite a fonte (nome do arquivo/lista/site e link) de cada resposta**. Quando não encontrar, escreva "NÃO ENCONTRADO" — não deduza nem invente. Quando houver mais de uma versão, mostre as duas e a data de cada uma.

**Contexto:** o painel mede, para cada responsável (Coordenadores, Planejadores e Analistas da Refinaria, Redução e Porto), quantos registros de rotina ele fez por dia/semana/mês e compara com uma meta por pessoa, descontando dias justificados. Indicadores: DDS, ATP, AST, Risco Crítico, CCFV, Notificação de Perigo, PARE, Tempos e Movimentos, Inova EmpresaX/Atitude, Treinamento, Férias.

Fontes usadas pelo painel:
- Site `contoso.sharepoint.com/teams/TIMEPLAN`: listas ATP, DDS, Inspeção de Atividades, Produtividade; planilhas "Controle de férias PC&S 2026", "Gerenciamento da Rotina.xlsx" (justificativas), planilha(s) de treinamento na pasta "TREINAMENTOS" (nome contendo "Perto").
- Site `contoso.sharepoint.com/teams/SITEPLANEJAMENTO`: arquivo "*safetyincidentselfreport*" (CCFV) e "REPORT_INOVEMPRESAX_-_CADASTRO_DE_INICIATIVAS_-_*".
- Site `contoso.sharepoint.com/teams/SITESEGURANCA`: "Notificação de Perigo e PARE 3.xlsx" (Microsoft Forms).

## Bloco A — Glossário

Para cada termo, responda em tabela: **Termo | Significado por extenso | Definição na EMPRESAX/EmpresaX (o que é, para que serve) | Quem faz e com que frequência | Onde é registrado (sistema/lista/formulário) | Documento de referência (procedimento/padrão, com link)**.

Termos: HS · EHS · DDS · ATP · AST · Risco Crítico (e "Inspeção de Riscos Críticos") · CCFV · Inspeção de Atividades · Notificação de Perigo · PARE · Tempos e Movimentos (T&M) · Inova EmpresaX · Atitude · PC&S · PCI (Planejamento e Controles Integrados) · TIMEPLAN · Contratada-C · Coordenador · Planejador · Analista · Refinaria · Redução · Porto · Gerenciamento da Rotina · Justificativa (de gerenciamento) · Aderência · Aderência ponderada · Visão Semanal · Safety Incident Self Report.

Inclua também qualquer outro termo/sigla que aparecer nos documentos dessas rotinas e não esteja na lista.

## Bloco B — Fontes de dados

1. Nome, descrição, dono (pessoa/área) e link de cada lista dos sites acima, especialmente as listas de **ATP, DDS, Inspeção de Atividades e Produtividade** do site TIMEPLAN. Liste as colunas de cada uma e o significado das colunas principais (ex.: "RISCO CRÍTICO IDENTIFICADO").
2. De onde vem o arquivo "*safetyincidentselfreport*" (CCFV): sistema de origem, quem exporta, com que frequência, se substitui ou acumula arquivos.
3. Mesmo para "REPORT_INOVEMPRESAX_-_CADASTRO_DE_INICIATIVAS" e para a planilha de treinamento ("Perto", aba "Export"): sistema de origem, frequência, dono.
4. "Notificação de Perigo e PARE 3.xlsx": qual Forms alimenta, quem é dono, se existe versão 1/2 ainda em uso, qual campo é a **data da ocorrência**.
5. "Gerenciamento da Rotina.xlsx": quem preenche as justificativas, o que vale como justificativa (férias, folga, treinamento, afastamento…), se existe legenda dos códigos usados nas células.
6. "Controle de férias PC&S": se existe uma versão por ano e como é criada a do ano seguinte.
7. Existe cadastro oficial (planilha/lista) dos responsáveis da rotina com função, área, empresa e datas de entrada/saída? Onde?
8. O painel publicado: em qual workspace/App está, quem é o dono, a frequência de atualização agendada e quem são os usuários.

## Bloco C — Regras de negócio (o painel faz assim hoje; preciso saber a regra oficial)

Para cada pergunta, responda: **Regra oficial | Fonte | Quem decidiu/data | Observação**.

1. **ATP, AST e Risco Crítico**: o que conta como 1 registro de cada um, e de qual lista/formulário vem cada um? (Hoje o painel usa "Inspeções de Atividades + CCFV" para os três.) CCFV é um indicador à parte ou compõe algum deles?
2. **Metas por pessoa** de cada indicador por dia, semana e mês (hoje: ATP/AST/Risco Crítico/CCFV 1/dia, 5/semana, 20/mês; DDS 3/semana, 12/mês; T&M 1/semana, 4/mês; Inova 2/mês; Notificação e PARE 1/mês). Estão corretas? Existe documento oficial de metas?
3. **Quem tem meta** em cada indicador: só Coordenadores? Planejadores e Analistas participam de quais?
4. **Dia útil**: segunda a sexta excluindo feriados? Quais feriados (nacionais, estaduais, municipais de a cidade-sede, paradas da planta)? A meta diária vale em fim de semana?
5. **Semana de gestão**: semana ISO (seg–dom, cruzando meses) ou semana dentro do mês? Começa na segunda ou no domingo?
6. **Justificativa**: como desconta a meta (proporcional aos dias justificados?), vale em fim de semana/feriado, e quando um mês deve aparecer como "JUSTIFICADO" em vez de "PENDENTE"?
7. **Ordem dos status**: se a pessoa bateu a meta e também tem justificativa, aparece OK ou JUSTIFICADO? O que significa "DESCONSIDERAR"?
8. **Variação**: deve ser mostrada como Realizado − Meta (negativo = falta) ou Meta − Realizado?
9. **% Treinamento**: é treinamentos OK ÷ total, ou outra fórmula? Conta treinamentos ou pessoas?
10. **Aderência ponderada**: os pesos dos indicadores são todos iguais (10%) ou há pesos oficiais diferentes?
11. **Teto de 100%**: uma pessoa que faz mais que a meta compensa outra que não fez? (Ex.: 5 PARE no mês.)
12. **Data que conta** para Notificação/PARE: data em que o Forms foi aberto ou data da ocorrência informada?
13. **Exclusões**: há pessoas que não devem ser medidas (desligadas, afastadas, novas, de outra função)? Qual é a regra, para não depender de nomes fixos? O painel deve mostrar histórico de pessoas desligadas?
14. **Histórico**: o painel deve mostrar só o ano corrente ou mais de um ano? O que acontece em janeiro de 2027?
15. **Férias e Treinamento** devem responder ao filtro de pessoa/área e período como os demais?

## Bloco D — Pessoas e processo

1. Quem é o dono do processo "Gerenciamento da Rotina" e quem aprova mudanças nas metas e regras?
2. Quem usa o painel, em quais reuniões (diária/semanal/mensal) e que decisões são tomadas com ele?
3. Existe procedimento, apresentação ou ata que descreva a rotina e os indicadores? Liste com link.
4. Há reclamações, pedidos de mudança ou números contestados registrados (e-mail/Teams) sobre o painel? Resuma com data.

## Bloco E — Formato da resposta

Responda em português, em Markdown, com um título por bloco (A a E) e tabelas onde pedido. No fim, liste **"Fontes consultadas"** (nome + link) e **"Perguntas sem resposta"**.

FIM DO PROMPT
