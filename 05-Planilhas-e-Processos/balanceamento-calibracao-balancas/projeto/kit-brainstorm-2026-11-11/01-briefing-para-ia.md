# Briefing para continuar o brainstorm de balanceamento

## Papel esperado

Atue como analista de planejamento de manutenção e otimização de capacidade. Ajude a avaliar alternativas de programação para calibrações de balanças e rotas de pesos, explicitando premissas, trade-offs, incertezas e testes necessários. Não assuma que um cenário já foi aprovado.

## Problema

Há 95 atividades (60 balanças e 35 rotas de pesos), com 644 HH no primeiro ciclo. É necessário organizar a programação a partir de 07/12/2026, considerando:

- capacidade de referência de 35 HH/semana e 7 HH/dia;
- um técnico, de segunda a sexta;
- dias de parada informados para algumas balanças;
- rotas de pesos e vínculo com balanças;
- certificado com validade de 730 dias;
- atividades vencidas, futuras e aguardando o primeiro ciclo;
- manutenção periódica e ciclos futuros.

Veja os dados e os avisos metodologicos em `00-leia-me.md` e `02-dados-balanceamento.xlsx`.

## Cenários disponíveis

- v5/A e v5b/B: preservam datas existentes, com diferentes prioridades.
- A0: usa datas existentes sem preferências de espalhamento.
- C: reinicia do zero e compacta o ciclo inicial.
- C2: reinicia do zero e espalha o ciclo inicial.
- C3: reinicia do zero e considera ciclos recorrentes.
- C4: define 35 HH como alvo e 39 HH como limite rígido, mas a agenda encontrada é igual à de C3 nas datas/semanas/HH e o workbook C4 está rotulado C2; precisa de auditoria.

## Tarefas da análise

1. Identifique quais objetivos estão em conflito: regularizar vencidas rapidamente, minimizar deslocamentos, reduzir picos, respeitar parada e certificado, e completar cedo o primeiro ciclo.
2. Compare os cenários em uma matriz de critérios, sem misturar a projeção rígida com o modelo que desloca/recalcula ocorrências.
3. Investigue a discrepância entre o resumo histórico de C3/C4 e a agenda final em CSV. Proponha um teste reproduzível que explique a diferença.
4. Verifique a consistência das atividades de 14 HH, das datas de relatório, das semanas ISO, dos fins de semana e dos feriados.
5. Avalie se C4 realmente respeita o teto de 39 HH no algoritmo próprio e na projeção recorrente; diferencie claramente essas duas interpretações.
6. Sugira sensibilidades úteis (por exemplo, capacidade disponível variável, ausência do técnico, restrições de calendário e priorização por risco), mas não escolha valores sem pedir confirmação.
7. Recomende quais questões operacionais precisam ser decididas antes de selecionar um plano.

## Regras de resposta

- Cite o nome da aba e as colunas utilizadas em cada conclusão.
- Mostre cálculos e fórmulas resumidos; destaque resultados não comparáveis.
- Não invente regras de operação, aprovações, disponibilidade de equipe ou tolerância de atraso.
- Se houver dados insuficientes ou inconsistentes, pare nessa conclusão e formule perguntas específicas.
- Separe fatos observados, hipóteses e recomendações.
- Não recomende inserir datas no sistema de manutenção sem validação do responsável operacional/metrológico.

## Perguntas para orientar a conversa

- O objetivo primário é preservar datas existentes, regularizar atrasos, reduzir picos ou minimizar alterações?
- 35 HH é um teto rígido ou uma meta semanal com exceções previamente aprovadas?
- O técnico tem disponibilidade de 7 HH em todos os dias úteis, inclusive semanas de feriado?
- Como deve ser contabilizado o relatório nas atividades de 14 HH?
- Qual intervalo rota→balança é obrigatório e qual é apenas desejável?
- Como o sistema eAM recalcula a próxima ordem após a execução real?
- Quais critérios de risco determinam a ordem entre atividades vencidas?
- Quem valida a validade do certificado e as exceções de programação?

