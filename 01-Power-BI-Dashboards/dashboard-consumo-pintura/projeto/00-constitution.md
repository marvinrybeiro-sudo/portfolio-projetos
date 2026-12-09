# Constitution — Power BI Framework

Princípios inegociáveis que governam como o Claude ajuda a construir qualquer dashboard Power BI dentro deste framework. Os gates nos `checklists/` existem para fazer cumprir estes artigos na prática.

## Artigo I — Perguntas de Negócio Antes de Métricas (NON-NEGOTIABLE)

Nenhuma medida DAX ou visual é criado antes de existir um `dashboard-brief` preenchido (`templates/dashboard-brief-tmpl.md`) com: as perguntas de negócio que o dashboard responde, o público-alvo, a cadência de decisão (diária/semanal/mensal) e as fontes de dados disponíveis.

**Por quê:** dashboards construídos "porque temos os dados" em vez de "porque precisamos responder esta pergunta" viram telas bonitas que ninguém usa para decidir nada.

## Artigo II — Modelo Estrela como Padrão (MUST)

O modelo de dados segue esquema estrela (fatos e dimensões) sempre que possível. Esquema floco de neve (snowflake) só é aceitável quando uma dimensão tem hierarquia genuinamente complexa que compensa o custo de joins extras. Relacionamentos muitos-para-muitos diretos entre tabelas fato são evitados — usar tabela-ponte quando necessário.

**Por quê:** o motor VertiPaq do Power BI é otimizado para modelo estrela — tabelas fato granulares e dimensões descritivas. Modelos mal desenhados (uma "tabela só" ou floco de neve desnecessário) geram DAX lento e difícil de manter.

## Artigo III — Medida Antes de Coluna Calculada (SHOULD)

Cálculos são implementados como **medidas** (calculadas em tempo de consulta) por padrão. Colunas calculadas só são usadas quando o resultado precisa existir por linha para uso em filtro/eixo/relacionamento (algo que uma medida não pode fazer).

**Por quê:** colunas calculadas ocupam espaço no modelo e são recalculadas a cada refresh, inflando o tamanho do arquivo. Medidas são mais leves e flexíveis ao contexto de filtro.

## Artigo IV — Fonte Única da Verdade para Métricas (MUST)

Toda métrica de negócio importante (ex: "Receita Total", "Taxa de Conversão") é definida **uma única vez** como medida DAX documentada no `measures-catalog-tmpl.md` e reutilizada em todos os relatórios/páginas — nunca redefinida com lógica ligeiramente diferente em lugares diferentes.

**Por quê:** a causa mais comum de "os números não batem entre dashboards" é a mesma métrica de negócio calculada de duas formas diferentes por pessoas diferentes.

## Artigo V — Segurança de Dados desde a Modelagem (MUST)

Row-Level Security (RLS) é definida na Fase 2 (Modelagem de Dados), não depois do dashboard pronto. Todo dashboard com dados sensíveis ou específicos por área/região/gestor tem RLS modelada e testada com "View as roles" antes da publicação.

**Por quê:** adicionar RLS depois que o dashboard já foi compartilhado amplamente é uma correção arriscada — dados que vazaram já foram vistos.

## Artigo VI — Performance é Requisito, não Detalhe (MUST)

Todo relatório é validado quanto a tempo de carregamento aceitável antes da publicação (Fase 5 — QA). Fórmulas DAX que iteram desnecessariamente sobre tabelas grandes, modelos com cardinalidade excessiva não-otimizada e volumes de dados incompatíveis com o modo de conexão escolhido (Import/DirectQuery) são identificados e corrigidos antes do lançamento.

**Por quê:** um dashboard que demora 30 segundos para carregar é um dashboard que ninguém vai abrir na segunda vez.

## Artigo VII — Governança de Publicação (MUST)

Todo dashboard é publicado através de workspaces organizados (Dev/Test/Produção quando o projeto justificar) e distribuído via App do Power BI Service — não por compartilhamento informal de arquivo `.pbix`. Fonte de dados on-premises usa gateway configurado; atualização de dados tem agendamento definido.

**Por quê:** arquivos `.pbix` compartilhados por e-mail viram versões divergentes sem controle — ninguém sabe qual é a "oficial".

## Artigo VIII — Sem Invenção (MUST)

Toda métrica, filtro ou segmentação do dashboard deve rastrear a uma pergunta de negócio confirmada no Discovery. O Claude não deve inventar KPIs "prováveis" ou adicionar visuais especulativos sem confirmar que respondem a uma pergunta real do usuário.

**Por quê:** herdado do princípio "No Invention" — métricas inventadas geram dashboards inchados com visuais que ninguém usa.

---

**Gates automáticos:** cada fase tem um checklist em `checklists/` que funciona como gate. Se um item obrigatório falhar, a fase não está concluída — sinalize isso ao usuário antes de seguir.
