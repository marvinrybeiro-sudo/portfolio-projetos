# Contexto corporativo — o que o negócio respondeu e o que ainda falta

> Consolidação de 02/12/2026 a partir da pasta `contextocorporativo/`: resposta do Copilot (`EMPRESAX_Documentacao_Gerenciamento_da_Rotina 1.pdf`), **procedimento PR-0028 R005** (lido direto no arquivo), bases exportadas e materiais de DMS. Documento interno — a pasta `contextocorporativo/` tem dados reais e fica fora do Git.

## 1. Resumo em 5 linhas

1. **A norma existe:** procedimento **PR-0028 R005 — Coordenação/Fiscalização do PC&S**, aprovado em **30/03/2026**, traz a tabela "Indicadores da rotina" (por produto, frequência e responsável). É a fonte oficial das metas.
2. **ATP, AST e Risco Crítico são três entregas distintas** na norma (1 inspeção/dia cada). O painel calcula os três com a mesma fórmula → **erro confirmado** (D02).
3. **CCFV diverge:** norma = **2 registros/semana**; painel = 1/dia, 5/semana, 20/mês (D04).
4. **Notificação e PARE não têm meta na norma** — o "1/mês" do painel é configuração, não regra aprovada.
5. Continuam **sem regra escrita**: dia útil, semana, justificativa, status, sinal da variação, pesos, teto, exclusões de pessoas e histórico (2027). Precisam de decisão do dono do processo.

## 2. Glossário

Fonte: resposta do Copilot (F01–F26 do PDF) e R005. "—" = não encontrado em documento oficial.

| Termo | Por extenso | O que é na rotina | Quem / frequência (R005) |
|---|---|---|---|
| HS | — (uso local: Saúde e Segurança) | Grupo de indicadores de segurança do painel: DDS, ATP, AST, Risco Crítico, CCFV, Notificação, PARE | — |
| EHS | Environment, Health and Safety | Saúde, segurança, higiene ocupacional, emergência e meio ambiente | — |
| DDS | Diálogo Diário de Segurança | O indicador mede **participação** do coordenador no DDS da contratada (não condução) | Coordenador, **3/semana** |
| ATP / ATP/W | Autorização para Prosseguir (com trabalho) | Liberação de serviço. Contratada lança na plataforma; coordenador valida semanalmente (proc. PR-0005) e **inspeciona** | Inspeção de ATP: Coordenador, **1/dia** |
| AST | Análise de Segurança da Tarefa | Análise prévia disponível na frente de serviço; preencher ≠ inspecionar | Inspeção de AST: Coordenador, **1/dia** |
| Risco Crítico | — | Inspeção focada em riscos críticos; na lista Inspeção de Atividades há o campo `RISCO CRÍTICO IDENTIFICADO` (SIM/NÃO/NA) | Inspeção de Riscos Críticos: Coordenador, **1/dia** |
| CCFV | Critical Control Field Verification (rótulo do export) | Verificação em campo de controles críticos, registrada no sistema de EHS e exportada como `safetyincidentselfreport` | Coordenador, **2/semana** |
| Inspeção de Atividades | — | Lista do TIMEPLAN: inspeção de campo com oportunidades (CPT, ATP, checklist, procedimento, treinamento, liberações, EPI), TARD, risco crítico e plano de ação | — |
| TARD | Tarefa de Alto Risco do Dia | Atividade crítica acompanhada nas inspeções/liberações e tema do DDS | Coordenação |
| Notificação de Perigo | — | Reporte de perigo pelo colaborador (Forms/EHS) | Meta oficial: — |
| PARE | Pare e Busque Ajuda | Direito de recusa quando não há condição segura | Meta oficial: — |
| T&M | Tempos e Movimentos | Auditoria da frente de serviço mapeando tempos e movimentos, no app | Registro: Coordenador, **1/semana** |
| Inova EmpresaX | — | Programa de ideias/melhorias (cadastro no portal; export `REPORT_INOVEMPRESAX`) | **Todos, 2/mês** (Inova/Atitude) |
| Atitude | Programa Atitude | Ideias das contratadas; a coordenação valida e, se aprovada, cadastra como Inova | Junto com Inova |
| DMS | Daily Management System | Reuniões de gestão da área e do PC&S | Coordenador, DMS da área ≥ 2/semana |
| PC&S | — (expansão oficial não encontrada) | Estrutura de coordenação de contratos na Refinaria, Redução e Porto | — |
| TIMEPLAN | PC&S TECH | Site SharePoint das listas da rotina | — |
| PCI | Planejamento e Controles Integrados | Site SharePoint dos exports (CCFV, Inova) e da pasta Dashboards | — |
| Contratada-C | — | Empresa dos 5 planejadores no cadastro do modelo; significado formal não encontrado | — |
| Coordenador | Coordenador de contratos | Acompanha contratadas, inspeciona frentes, valida ATP/W, participa de DDS, registra T&M | Tem meta em todos os indicadores HS |
| Planejador | — | Participa da tratativa do plano de ação de T&M | Matriz individual não encontrada |
| Justificativa | Justificativa de gerenciamento | Lançamento por pessoa e data na planilha `Gerenciamento da Rotina.xlsx` | Efeito oficial na meta: — |
| Aderência | — | Realizado ÷ meta por período | Fórmula oficial: — |
| RDO / RSO | Relatório Diário / Semanal de Obra | Evidência de execução e medição | Validação toda quarta-feira |
| APR | Análise Prevencionista de Riscos | Avaliação de riscos | — |
| LPR / ARO | Levantamento de Perigos e Riscos / Análise de Risco Operacional | Mapeamento de perigos (proc. R037) | — |
| FSI | Fatal and Serious Injury (lesões graves e fatais) | Classificação de potencial; não equivale a CCFV | — |
| TEL | Trabalho Essencial do Líder | Forms de planejado × realizado; vínculo com este BI não comprovado | — |
| CPT / ARP / CR / AOR | — | Siglas em campos das listas ATP e Inspeção; significado não encontrado | — |

## 3. Matriz oficial (R005) × painel

Texto da tabela "Indicadores da rotina" extraído de `contextocorporativo/Procedimentos/PR-0028.doc`.

| Grupo | Indicador (R005) | Norma | Painel hoje (dia / sem / mês) | Situação |
|---|---|---|---|---|
| EHS | Inspeção de ATP | 1 · diário · Coordenador | 1 / 5 / 20 | 🔴 Meta ok; **fórmula errada** (= Inspeções + CCFV) |
| EHS | Inspeção de AST | 1 · diário · Coordenador | 1 / 5 / 20 | 🔴 Meta ok; **fórmula errada** |
| EHS | Inspeção de Riscos Críticos | 1 · diário · Coordenador | 1 / 5 / 20 | 🔴 Meta ok; **fórmula errada** |
| EHS | Registro de CCFV | **2 · semanal** · Coordenador | 1 / 5 / 20 | 🔴 **Meta diverge** |
| EHS | Participação em DDS | 3 · semanal · Coordenador | — / 3 / 12 | 🟢 Coerente |
| EHS | Notificação de Perigo / PARE | não consta | — / — / 1 | 🟠 Sem base normativa |
| Produtividade | Registro de tempos e movimentos | 1 · semanal · Coordenador | — / 1 / 4 | 🟠 Valor coerente, **público diverge**: norma = Coordenador; painel cobra todas as funções (regra R05 em `qualidade/regras`) |
| Pessoas | Inova / Atitude | 2 · mensal · Todos | — / — / 2 | 🟠 Valor coerente, **público diverge**: norma = Todos; painel cobra só Coordenador (regra R06). Status elegível não definido |
| Pessoas | Controle de Férias | 100% · anual · Todos | `%Ferias` | 🟠 Fórmula não definida |
| Pessoas | Controle de treinamento | 100% · mensal · Todos | `%Treinamento` (OK ÷ Vencidos) | 🟠 Fórmula atual não mede "100%"; definir |

**Indicadores da R005 que o painel não acompanha** (candidatos a escopo futuro): auditar rotina de entregáveis da contratada (1/dia), momento ronda (2/mês), lançamento de prontos (1/dia), paradão de EHS (1/mês), ver e agir (2/semana), ministrar treinamento à contratada (1/trimestre), clube do livro (1/mês), voluntariado (1/semestre), melhoria de produtividade estruturada (1/bimestre), liberação de recursos compartilhados (100%/dia), plano de ação do PAS (100%/mês), plano de ação de T&M (1/semana), glosas de T&M (mensal), régua de contratação e desmobilização (100%/mês), iniciativa de redução de custo (1/bimestre), validação de RDO/RSO e headcount (toda quarta), diagnóstico de contratos (1/bimestre).

## 4. Situação das dúvidas do documento 01

| Dúvida | Situação | O que se sabe agora |
|---|---|---|
| D02 ATP/AST/RC iguais | 🟢 **Respondida em parte** | Norma: 3 entregas distintas, 1/dia cada. **Falta:** de qual lista/campo vem cada uma e o que conta como 1 registro. Hipótese a validar: ATP = lista ATP; AST e RC = Inspeção de Atividades (RC quando `RISCO CRÍTICO IDENTIFICADO` = SIM). |
| D04 metas por cadência | 🟢 **Respondida em parte** | Metas oficiais na seção 3. CCFV deve ser 2/semana. Equivalentes diário/mensal das metas semanais **não estão na norma**. |
| D09 % Treinamento | 🟡 Parcial | Meta oficial: 100% mensal. Fórmula não definida. Base real tem `Situação` e `Elegível` → sugestão: OK ÷ elegíveis. |
| D13/D12 exclusões de pessoas | 🟡 Parcial | O **Organograma** (`Projeto Gerencial PC&S.xlsx`) tem 24 pessoas (17 Coordenadores, 7 Planejadores): 23 casam com o cadastro do modelo, 1 não está no modelo e 3 têm área ou função diferente (uma é erro de digitação "Refnaria"). Candidato a cadastro mestre. |
| D21 pesos | 🔴 Aberta | Norma não define ponderação. |
| D01 dia útil · D07 semana | 🔴 Aberta | Não há regra escrita. |
| D05/D06 justificativa e status | 🔴 Aberta | Planilha existe; legenda e efeito na meta não documentados. |
| D08 sinal da variação · D24 teto | 🔴 Aberta | — |
| D15 data de Notificação/PARE | 🔴 Aberta | A base real (aba `Export`) tem `Data` e `Hora` separadas da hora de envio — avaliar usar `Data` (ocorrência). |
| D17 histórico e 2027 | 🔴 Aberta | — |

## 5. Fontes de dados — o que mudou no mapa (doc 02)

| Fonte | Novidade | Impacto |
|---|---|---|
| CCFV (`safetyincidentselfreport`) | Os exports são **numerados e se acumulam** — `(50)` de 01/12 e `(51)` de 02/12/2026 coexistem no site. Arquivo `.xls` de 16 MB | Confirma o risco: o modelo pega o **primeiro** que casar (`{0}`), não o mais recente |
| Treinamento | Há **3 cópias** da "Tabela de Treinamentos Vencidos ou Perto do Vencimento" (02/07, "(3)" de 30/09, 03/11). Base: aba `Export`, ~75 mil linhas, colunas `Situação`, `Elegível`, `Gestor`, `Realização` | Confirma o risco: o modelo **junta todas** as cópias → linhas duplicadas |
| Férias | Duas cópias de "Controle de férias PC&S 2026" (criadas em 12/2025 e 02/2026). Base: aba `Férias`, ~80 linhas, colunas por mês | Definir a cópia oficial e como nasce a de 2027 |
| Justificativas | `Gerenciamento da Rotina.xlsx`: 25 pessoas × 365 colunas; cabeçalhos são datas (46023 = 01/01/2026) | Confirma a quebra em 2027 |
| Notificação/PARE | `PARE e NOTIFICAÇÃO .xlsx`, aba `Export`: ~24,7 mil linhas da planta inteira, com `Ferramenta`, `Data`, `Hora`, `Perigo de Fatalidade`, `ID`, `Nome` | Filtrar pelo cadastro continua necessário |
| Inova | Export de 01/01 a 30/11/2026: ~4 mil iniciativas (`Sheet1`) e ~6 mil participações (`Sheet2`) | `Status` elegível a definir |
| Programa Atitude | `PROGRAMA ATITUDE 2026.xlsx` — ideias de contratadas com validação e nº de cadastro Inova | Fonte não usada no modelo hoje |
| Listas DDS / Inspeção | Exports locais: 736 DDS e 452 inspeções. A Inspeção tem `DATA DA INSPECAO`, mas o calendário usa `Created` | Avaliar usar a data da inspeção |
| Publicação | Modelo no workspace **MI - SLU - Lead Team Operation Reports**; caminho citado: PCI → Dashboards → Gerenciamento da Rotina | App, dono no Serviço e agenda ainda não confirmados |
| Outro painel | `Gerenciamento da Rotina - Contratadas.pbix` (25/11/2026) | Artefato distinto; fora do escopo atual |

## 6. Perguntas que restam (levar ao dono do processo)

A R005 tem como **responsável Caio Andrade** e **aprovadora Celina Arruda**; o dono formal do painel não foi encontrado.

1. **CCFV:** a meta do painel passa a ser 2/semana (como na R005)? Qual o equivalente mensal?
2. **ATP, AST e Risco Crítico:** de qual lista e campo vem cada inspeção, e o que conta como 1 registro?
3. **Notificação e PARE:** têm meta? Se sim, quem aprova (não estão na R005)?
4. **Dia útil e semana:** seg–sex sem feriados? Semana ISO ou semana do mês?
5. **Justificativa:** o que vale como justificativa e como ela desconta a meta?
6. **Status e variação:** quem bateu a meta e tem justificativa aparece OK? Variação = Realizado − Meta?
7. **Pesos:** todos os indicadores pesam igual?
8. **Cadastro:** o Organograma do Projeto Gerencial PC&S pode ser o cadastro oficial (com datas de entrada e saída)?
9. **Treinamento e Férias:** qual a fórmula do "100%"? Qual a cópia oficial de cada arquivo?
10. **2027:** o painel deve guardar histórico de 2026?

## 7. Próximos passos possíveis com o material recebido

- **Reconciliação:** as bases locais permitem calcular por fora (Python) os números que o painel deveria mostrar e compará-los com o Desktop (`qualidade-reconciliador`).
- **Perfil de qualidade:** vazios, duplicatas e datas fora de 2026 nas bases (`qualidade-perfilador`).
- **Testes de regra:** transformar a matriz da R005 em casos de teste (`qualidade-regras`).
- **Correção** dos itens 🔴 depois das respostas 1 e 2 acima.
