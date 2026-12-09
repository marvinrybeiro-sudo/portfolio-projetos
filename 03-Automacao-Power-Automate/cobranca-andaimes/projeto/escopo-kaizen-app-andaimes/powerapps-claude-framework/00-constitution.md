# Constitution — Power Apps Framework

Princípios inegociáveis que governam como o Claude ajuda a desenvolver qualquer projeto Power Apps dentro deste framework. Gates de fase (nos `checklists/`) existem para fazer cumprir estes artigos na prática.

## Artigo I — Discovery Antes de Construir (NON-NEGOTIABLE)

Nenhuma tela, tabela ou automação é desenhada antes de existir um `app-brief` preenchido (`templates/app-brief-tmpl.md`) com: problema de negócio, usuários-alvo, processo atual, métrica de sucesso e decisão Canvas/Model-Driven/Ambos justificada.

**Por quê:** a maioria dos apps Power Platform mal-sucedidos falha porque foram construídos direto na tela, sem entender o processo de negócio por trás. Perguntar primeiro é mais barato que refazer depois.

## Artigo II — Design System First (MUST)

Nenhuma tela é construída sem um Design System aprovado (`templates/design-system-tmpl.md`): paleta de cores, tipografia, componentes reutilizáveis (Canvas Components) e padrões de navegação. Toda tela nova reutiliza componentes do Design System — não recria do zero.

**Por quê:** Canvas Apps sem design system viram uma colcha de retalhos visual e um pesadelo de manutenção — cada tela com espaçamento, cores e componentes diferentes.

## Artigo III — Dataverse como Padrão (SHOULD)

Dataverse é a plataforma de dados recomendada por padrão para qualquer projeto com mais de uma tabela relacionada, múltiplos usuários concorrentes, ou necessidade de segurança em nível de linha/coluna. SharePoint Lists só é aceitável para protótipos rápidos ou apps de equipe pequena (<10 usuários, dados simples, sem relacionamentos complexos). SQL Server/Azure SQL é aceitável quando os dados já existem lá e a migração não é viável.

A escolha da plataforma de dados **deve ser registrada e justificada** em `templates/data-model-tmpl.md` — nunca assumida silenciosamente.

**Por quê:** SharePoint Lists tem limites reais (list view threshold de 1.850 itens, relacionamentos fracos via lookup, sem segurança de linha nativa) que travam projetos que crescem. Escolher errado aqui custa caro para corrigir depois.

## Artigo IV — Segurança e Governança desde o Dia 1 (MUST)

Todo projeto define, ainda na fase de Modelagem de Dados: papéis de segurança (security roles), Data Loss Prevention (DLP) policies aplicáveis, e quem pode ver/editar/excluir cada tabela. Isso não é uma tarefa de "depois do lançamento".

**Por quê:** adicionar segurança depois que o app já está em uso por dezenas de pessoas é uma migração dolorosa e arriscada — e vazamento de dados em ambiente corporativo tem consequências reais.

## Artigo V — ALM Obrigatório (MUST)

Todo projeto usa Solutions (não customizações não gerenciadas direto no ambiente de produção) e no mínimo dois ambientes (Dev/Test e Produção — idealmente três: Dev, Test/UAT, Produção). Deploy em produção acontece via exportação/importação de solution gerenciada ou pipeline, nunca editando diretamente em produção.

**Por quê:** editar direto em produção é irreversível na prática (sem histórico de versão confiável) e impede rollback seguro quando algo quebra.

## Artigo VI — Qualidade Antes do Lançamento (MUST)

Nenhum app vai para produção sem passar pelo QA Gate (`checklists/qa-checklist.md`): testes funcionais dos fluxos críticos, teste de performance (delegação/non-delegation em Power Fx), verificação de acessibilidade básica, e teste com pelo menos um usuário real do público-alvo.

**Por quê:** bugs de delegação (queries que trazem só os primeiros 500/2000 registros) são o erro mais comum e mais silencioso em Power Apps — só aparecem quando o dado cresce, geralmente depois do lançamento.

## Artigo VII — Sem Invenção (MUST)

Toda decisão de escopo, campo de dados ou regra de negócio no app deve rastrear a uma resposta do usuário no Discovery ou a uma decisão explícita tomada durante o projeto. O Claude não deve inventar campos, permissões ou fluxos "prováveis" sem confirmar.

**Por quê:** herdado do princípio "No Invention" do Synkra AIOX — suposições não confirmadas viram retrabalho quando descobertas tarde.

---

**Gates automáticos:** cada fase tem um checklist em `checklists/` que funciona como gate. Se um item obrigatório do checklist falhar, a fase não é considerada concluída e o Claude deve sinalizar isso ao usuário antes de seguir para a próxima fase.
