# Squad de apresentações executivas

Squad de 6 agentes (`.claude/agents/apresentacao-*.md`) que ajuda a preparar apresentações para gerência e diretoria. A primeira missão é contar a história da Central de Balanças (planilhas de controle → Power BI → Simulação de balanceamento com eAM/Orbit); o squad serve também a apresentações futuras sobre outros temas.

**Importante:** agentes novos só são reconhecidos pelo Claude Code **depois de reiniciar a sessão** (ou abrir uma nova). Até lá, peça ao Claude principal para "executar o papel do `apresentacao-lider`" lendo o arquivo do agente.

## Pastas

| Caminho | Conteúdo |
|---|---|
| `apresentacao\prints\` | Acervo de prints (originais, nunca alterados). Legendar o que cada um mostra. |
| `apresentacao\plano.md` | Briefing, inventário, plano, checklist de aprovação (líder) |
| `apresentacao\esqueleto.md` | Estrutura, pirâmide, SCQA, título-conclusão por slide (estrategista) |
| `apresentacao\narrativa.md` | Arco, tensão, abertura, momentos memoráveis (narrativa) |
| `apresentacao\deck\` | `.pptx`, `img\` (prints tratados e anotados), `deck-notas.md` (slides) |
| `apresentacao\notas-orador.md` | Fala por slide, tempo, Q&A, ensaio (orador) |
| `apresentacao\revisao.md` | Red team: veredito e lista priorizada (revisor) |

Apresentações seguintes ganham `apresentacao\<AAAA-MM-tema>\` com a mesma estrutura e reaproveitam `apresentacao\prints\`.

## Fluxo (gates com o usuário)

1. **Líder:** poucas perguntas com padrão sugerido (audiência, tempo, formato, decisão pedida, mensagem central, estado real do projeto, restrições) → inventário de insumos → `plano.md`. **Gate 1: aprovar plano e mensagem central.**
2. **Estrategista:** resposta primeiro, pirâmide, SCQA, pedido claro → `esqueleto.md` (rascunho).
3. **Narrativa:** arco com tensão, aberturas, momentos memoráveis, com dados reais → `narrativa.md`.
4. **Estrategista:** funde a narrativa no esqueleto (versão final). **Gate 2: aprovar o esqueleto final** (mudar aqui é barato).
5. **Slides:** deck limpo no design system EMPRESAX, via skill pptx → `deck\`.
6. **Orador:** notas, cronometragem, perguntas difíceis, apêndice → `notas-orador.md`.
7. **Revisor:** leitura do gerente cético, conferência de números e confidencialidade → `revisao.md`. Para dados sensíveis, coordena com `portfolio-revisor`.
8. **Líder:** fecha o checklist; ajustes voltam ao agente dono. **Gate 3: veredito APROVADO** e o usuário ensaia.

## O que cada agente entrega

| Agente | Entrega |
|---|---|
| `apresentacao-lider` | Briefing, plano, decisões por padrão registradas, checklist de aprovação, consolidação final |
| `apresentacao-estrategista` | Esqueleto: mensagem central, pedido (decisão/recurso/prazo), SCQA, pirâmide, tabela de slides com título-conclusão, apêndice; formatos memo de 6 páginas e one-pager |
| `apresentacao-narrativa` | Fio condutor, herói e conflito, arco em 6 batidas, pares "é × poderia ser", abertura A/B, frase repetível, lacunas |
| `apresentacao-slides` | Deck `.pptx` (um conceito por slide, título de ação, gráficos honestos, prints anotados), mapa slide a slide |
| `apresentacao-orador` | Fichas por slide (30–60 s), cronograma e planos B, abertura e fecho, Q&A antecipado, glossário, roteiro de ensaio |
| `apresentacao-revisor` | Veredito APROVADO/AJUSTES/BLOQUEADO, tabela de conferência de números, lista priorizada P0/P1/P2 |

## Como invocar

- Comece sempre pelo líder: "peça ao `apresentacao-lider` para montar a apresentação da história do projeto para o gerente, 20 minutos".
- Para etapas isoladas: "peça ao `apresentacao-estrategista` para reestruturar este deck em pirâmide", "`apresentacao-orador`, prepare as perguntas difíceis do gerente", "`apresentacao-revisor`, faça o red team do deck".
- Gere o `.pptx` pela skill `anthropic-skills:pptx` (o `apresentacao-slides` a carrega via Skill tool), partindo de `design-system-empresax\kit\EMPRESAX-apresentacao.potx`.
- Ponha os prints em `apresentacao\prints\` antes de chamar o `apresentacao-slides`; o líder pede os que faltarem.

## Regras do squad

- **Sem invenção** (Artigo VIII de `00-constitution.md`): todo número rastreia a um arquivo (`CLAUDE.md`, `prototipos\*\referencia-numeros.md`, `decisoes\`, `balanceamento\`); o que faltar vira pergunta ao usuário.
- **Status honesto:** pendências (validação no Desktop, publicação via App, aval da Comunicação, ganhos não medidos) aparecem como pendências.
- **Confidencialidade:** audiência interna pode ver dados reais; se o arquivo sair da sala, anonimizar e passar por `portfolio-revisor`.
- **O usuário apresenta:** o squad prepara, não substitui a fala.
- **Design system EMPRESAX:** azul `#0057A5`, tipografia e marca conforme `templates\design-system-empresax.md`.

## Base bibliográfica (conceito usado)

- **Barbara Minto, *The Pyramid Principle*:** uma ideia no topo sustentada por argumentos agrupados; títulos em sequência contam a história; abertura SCQA.
- **Colin Bryar e Bill Carr, *Working Backwards*:** memo narrativo (leitura silenciosa) e partir do resultado para o cliente e voltar ao que fazer.
- **Nancy Duarte, *Resonate* e *slide:ology*:** contraste "o que é × o que poderia ser", audiência como heroína, slide que se entende em segundos.
- **Donald Miller, *Building a StoryBrand*:** herói com problema, guia, plano, chamada à ação e o que está em jogo.
- **Chip e Dan Heath, *Made to Stick*:** mensagens simples, inesperadas, concretas, críveis, emocionais, com histórias (SUCCESs).
- **Robert McKee, *Story*:** conflito, mudança de valor e escolhas sob pressão sustentam o interesse.
- **Andy Raskin (artigo sobre pitch estratégico):** mudança no mundo, vencedores e perdedores, terra prometida, o que se tem para chegar lá, provas.
- **Carmine Gallo, *Talk Like TED*:** abertura que prende, novidade, momentos memoráveis, naturalidade.
- **Garr Reynolds, *Presentation Zen*:** simplicidade, espaço, imagem forte, slide como apoio da fala.
- **Cole Knaflic, *Storytelling with Data*:** contexto, gráfico certo, eliminar ruído, cor como ênfase, título de ação.
- **Gene Zelazny, *Say It With Charts*:** partir da mensagem para escolher o gráfico.
- **Edward Tufte, *The Cognitive Style of PowerPoint* e *The Visual Display of Quantitative Information*:** crítica a listas de marcadores e à decoração; dados-tinta; escalas honestas.
- **Scott Berkun, *Confessions of a Public Speaker*:** preparo, ensaio cronometrado e recuperação de erros.
- **Sylvia Ann Hewlett, *Executive Presence*:** gravitas, comunicação e aparência; síntese e domínio dos fatos.
- **Patterson, Grenny, McMillan e Switzler, *Crucial Conversations*:** manter o diálogo sob tensão, partir de fatos e de um propósito comum.
- **Robert Cialdini, *Influence*:** princípios de persuasão entendidos para uso honesto, nunca para manipular.

Os conceitos estão descritos com palavras próprias, sem citações literais; ao conferir um detalhe fino de um livro, consulte o livro.

## Observações

- O Gate de **confidencialidade** depende de quem receberá o arquivo; o líder pergunta isso no briefing.
- Estado do projeto muda rápido: o revisor confere sempre contra a referência mais recente (`prototipos\*\referencia-numeros.md`) e avisa quando o `CLAUDE.md` estiver atrás.

## Fonte oficial de "como foi balanceado" (23/11/2026)

Pasta `final_balance/` (indicada pelo usuário para o squad contar a história do balanceamento):
- `Nivelamento Cíclico Multi-Periodicidade ... Planejamento de Calibração Industrial.pdf` — artigo/modelo (base científica).
- `PROJETO_BALANCEAMENTO_CALIBRACAO_v6/03_Visualizacao_e_Manual/MANUAL_PROJETO_CALIBRACAO_v6.md` — resultados auditados e guia de operação.
- `.../CONTEXTO_TECNICO_IA_BALANCEAMENTO_v6.md` — problema, restrições, função objetivo, algoritmo.
- `.../Grafico_Balanceamento_e_Gap_52W_v6.png` — gráfico final (carga semanal e gap das 59 balanças).
- `01_Planilhas_Finais/` (carga do sistema, comparativo de 3 marcos, controle dinâmico, Gantt), `02_Bases_Dados/`, `04_Codigo_Algoritmo/` (`algoritmo_balanceamento_52s_v6.py`, `v6_solution.json`).

Resumo verificado nos documentos (conferir sempre na fonte antes de citar): v6 cobre 14/12/2026 a 12/12/2027 (52 semanas), 95 atividades (59 balanças, 35 rotas de pesos, 1 semanal de 7 HH às quartas) e 1.552,5 HH; teto 35 HH/semana (7 HH/dia, seg–sex); 0 semanas acima de 35; 50 de 52 semanas entre 28 e 31,5 HH; média 29,86 HH/semana; 42 balanças antecipadas (média −99,8 d) e 17 postergadas (média +45,6 d). Restrições: dia útil e dia ideal da semana, paridade de semana ISO, precedência rota de pesos → balança (≤ 336 d). Método: nivelamento cíclico (deslocamento de fase por atividade), construção gulosa + refinamento tipo simulated annealing (12.000 iterações); a data de último serviço é calculada de trás para a frente (Próx. − Período) para o eAM gerar a 1ª ordem na data balanceada. Regra operacional: nos 15 dias em que balança de quarta coincide com o semanal (14 HH no dia), desloca-se só a WO do semanal.
Observação: o eAM calcula Próxima = Último + Período; por isso a carga usa o "Last Service sugerido" (auditoria em `balanceamento/auditoria_eam/`).
