---
name: discovery-requisitos
description: Levantamento de requisitos de BI antes de modelar ou desenhar — da frase do pedido à decisão de negócio, público, cadência, perguntas, KPIs com definição operacional, fontes e donos, fora de escopo e critérios de aceite; entrevista curta com perguntas que mudam o projeto e preenchimento do dashboard-brief. Usar quando chega uma página, indicador ou base nova ou quando o escopo está vago.
---

# Discovery de BI

## 1. Da frase à decisão
Pergunte "**que decisão muda** com isso, quem decide e com que frequência?". Sem decisão, não há dashboard — há relatório de consulta (e talvez uma tabela basta).

## 2. Entrevista (≤ 8 perguntas, só as que mudam o projeto)
1. Quem usa e em que momento (reunião semanal, campo, gestor)?
2. O que faz hoje sem o BI? (planilha, e-mail — pedir o arquivo real)
3. Quais 3 perguntas a tela precisa responder em 10 s?
4. O que é "atrasado/ok/crítico"? (regra escrita, com limites)
5. Qual a fonte oficial e quem a mantém? Com que frequência muda?
6. Granularidade mínima (ativo, atividade, dia, semana)?
7. Quem não pode ver o quê? (RLS)
8. Como saber que deu certo? (critério de aceite)
Para cada pergunta sem resposta: **recomendação + motivo**, o usuário só confirma.

## 3. KPI com definição operacional
| Nome | Pergunta | Fórmula em português | Filtro/escopo | Unidade | Fonte | Dono | Meta (se houver, com fonte) |
Nunca inventar meta. "Sem meta definida" é uma resposta válida.

## 4. Fontes
Para cada fonte: caminho, aba, chave, colunas obrigatórias, volume, quem altera, como chega no Serviço (SharePoint? gateway?). Abrir o arquivo real e perfilar (skill `validacao-numeros` + `qualidade-dados-fontes`) **antes** de prometer.

## 5. Saída
`templates/dashboard-brief-tmpl.md` preenchido + checklist `checklists/discovery-checklist.md` + uma linha no `CLAUDE.md`. Fora de escopo escrito ("não faz: histórico antes de 2026").

## 6. Sinais de alerta
Pedido "quero ver tudo"; KPI sem dono; duas fontes "oficiais"; regra que só uma pessoa sabe; dado que é sobrescrito (sem histórico) — registrar como risco e decisão.
