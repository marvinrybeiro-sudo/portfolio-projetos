# Briefing para continuar o brainstorm de balanceamento

> **Atualização de 12/11/2026:** consulte primeiro as abas `Auditoria 35 HH` e `Proposta 35 HH` no Excel e o CSV `cenario_35_maximizar_semanas.csv`. O MILP provou que 37/52 semanas exatamente em 35 HH é o máximo dentro das premissas do modelo. A agenda passou na auditoria independente, mas requer validação operacional/metrológica.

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

## Cenários históricos

- v5/A e v5b/B: preservam datas existentes, com diferentes prioridades.
- A0: usa datas existentes sem preferências de espalhamento.
- C: reinicia do zero e compacta o ciclo inicial.
- C2: reinicia do zero e espalha o ciclo inicial.
- C3: reinicia do zero e considera ciclos recorrentes.
- C4: define 35 HH como alvo e 39 HH como limite rígido, mas a agenda encontrada é igual à de C3 nas datas/semanas/HH e o workbook C4 está rotulado C2; precisa de auditoria.

Esses cenários históricos não substituem a nova proposta 35 HH. No novo modelo todas as 95 atividades (incluindo as 35 rotas) são otimizadas em conjunto, a periodicidade própria de cada atividade é respeitada, e a capacidade e o próximo dia útil do relatório são verificados.

## Proposta 35 HH (resultado atual)

- 37 das primeiras 52 semanas têm exatamente 35 HH; o solver provou a otimalidade desse objetivo no modelo atual.
- A demanda no ano é 1.669,5 HH, abaixo das 1.820 HH necessárias para preencher todas as 52 semanas em 35 HH; faltam 150,5 HH.
- Pico semanal: 35 HH; nenhuma data tem mais de 7 HH.
- Na projeção de 154 semanas: a solução anual contém 102 semanas em 35 HH, nenhuma acima de 35. Esse número não é um máximo provado.
- Certificados, dias de parada, paridade ISO e relatório no próximo dia útil passaram na auditoria independente.
- O estágio de projeção longa atingiu o limite de tempo sem obter uma solução própria; o CSV conserva a solução ótima do primeiro ano. Logo, só o máximo de 37 semanas nas primeiras 52 foi provado.
- A etapa secundária que minimizaria deslocamentos não foi executada; não assuma que as datas propostas são as mais próximas possíveis das datas atuais.
- A agenda pode deslocar datas existentes; não é ordem de serviço nem plano aprovado.
- A lista fixa de feriados precisa ser comparada com o calendário oficial/local. A cadência depois da execução real precisa ser confirmada com a regra do eAM.

Como diagnóstico, o C3 recalculado pelo novo verificador apresenta 4 semanas cheias, 8 semanas acima de 35 HH, pico de 63 HH e 21 dias acima de 7 HH. Onze âncoras de C3 estão fora do primeiro período próprio da atividade. O v5 não cumpre sempre a regra estrita de relatório no próximo dia útil. Os resultados históricos, portanto, não são equivalentes à nova proposta.

## Tarefas da análise

1. Identifique quais objetivos estão em conflito: regularizar vencidas rapidamente, minimizar deslocamentos, reduzir picos, respeitar parada e certificado, e completar cedo o primeiro ciclo.
2. Compare os cenários em uma matriz de critérios, sem misturar a projeção rígida com o modelo que desloca/recalcula ocorrências.
3. Investigue a discrepância entre o resumo histórico de C3/C4 e a agenda final em CSV. Proponha um teste reproduzível que explique a diferença.
4. Verifique a consistência das atividades de 14 HH, das datas de relatório no próximo dia útil, das semanas ISO, dos fins de semana e dos feriados.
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
- A regra de 14 HH divididas entre campo e relatório no próximo dia útil foi confirmada pela operação?
- Qual intervalo rota→balança é obrigatório e qual é apenas desejável?
- Como o sistema eAM recalcula a próxima ordem após a execução real?
- Quais critérios de risco determinam a ordem entre atividades vencidas?
- Quem valida a validade do certificado e as exceções de programação?

