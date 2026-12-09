# Kit de brainstorm — balanceamento de calibrações

**Preparado em:** 11/11/2026  
**Atualizado em:** 12/11/2026  
**Objetivo:** levar o contexto e os dados de planejamento para uma nova rodada de análise e brainstorm.  
**Unidade de esforço:** horas-homem (HH).

## Conteúdo do kit

- `01-briefing-para-ia.md`: contexto, premissas, perguntas abertas e instruções para a próxima IA.
- `02-dados-balanceamento.xlsx`: comparativos, premissas, indicadores de verificação, cargas semanais e dados detalhados das propostas.
- `cenario_35_maximizar_semanas.csv`: proposta de agenda com o objetivo de maximizar semanas em exatamente 35 HH, validada por verificação independente.

O Excel inclui as propostas por atividade dos cenários disponíveis. **Não inclui a planilha-mestre completa de controle**, que contém outras abas e dados não necessários para o brainstorm.

## Contexto operacional

O trabalho busca distribuir a calibração de balanças e as rotas de calibração/certificação de pesos sem exceder a capacidade semanal, respeitando dias de parada e validade dos certificados. O plano deve equilibrar:

1. segurança e validade metrológica;
2. carga de HH por dia e semana;
3. atraso acumulado e tempo para regularizar as atividades vencidas;
4. proximidade das datas propostas às datas existentes;
5. sequência entre rota de pesos e calibração da balança;
6. duração do primeiro ciclo e sustentabilidade dos ciclos seguintes.

A base representada nos arquivos tem **95 atividades: 60 balanças e 35 rotas de pesos**, somando **644 HH no primeiro ciclo**.

## Cenário 35 HH — resultado mais recente

Foi criado um modelo MILP que inclui as 60 balanças e as 35 rotas, usando a periodicidade própria de cada atividade. A proposta auditada tem **37 das primeiras 52 semanas com exatamente 35 HH**, pico de 35 HH, nenhuma semana acima desse limite e nenhum dia acima de 7 HH. O solver terminou com status ótimo no objetivo de 52 semanas; portanto, **37 é o máximo dentro do modelo e das premissas atuais**. A checagem independente do CSV não encontrou erros.

Não é possível preencher as 52 semanas em 35 HH com a demanda atual: no primeiro horizonte há 1.669,5 HH, enquanto 52 × 35 exigiria 1.820 HH (diferença de 150,5 HH). As restrições de periodicidade, parada, calendário e certificados limitam o máximo viável a 37 semanas cheias.

Na projeção de 154 semanas, a proposta resultante do estágio de otimização anual tem 102 semanas exatamente em 35 HH e nenhuma acima de 35. **Esse total da projeção não foi maximizado nem teve otimalidade provada:** o segundo estágio atingiu o limite de tempo sem obter solução, e o CSV preserva a solução ótima de 52 semanas. Como a etapa longa não concluiu, a etapa secundária que minimizaria deslocamentos também não foi executada; portanto, não se afirma que a proposta minimize mudanças em relação às datas atuais.

Regras específicas do cenário: campo em dia útil; dia de parada e paridade ISO respeitados; atividade acima de 7 HH dividida em blocos diários de até 7 HH, com o relatório no próximo dia útil; recorrências calculadas pela data proposta mais a periodicidade própria, com ajuste de ocorrências que caem em dia não útil; certificado de rota conferido para cada calibração vinculada. A lista de feriados é uma premissa fixa dos scripts, não um calendário oficial validado.

Como referência diagnóstica, C3 resulta em 4 semanas cheias, 8 semanas acima de 35 HH, pico de 63 HH e 21 dias acima de 7 HH quando recalculado pelas regras do novo verificador. Além disso, 11 datas âncora de C3 ficam fora do primeiro período próprio da atividade; portanto C3 não é uma comparação perfeitamente equivalente e seu CSV não deve ser tomado como plano validado. A proposta v5 também não atende à regra estrita do relatório no próximo dia útil e não deve ser comparada sem ressalva.

O Excel traz a proposta detalhada, cargas semanais e a auditoria. Antes de usar operacionalmente, confirmar o calendário oficial de feriados, as regras de recorrência após a execução real e a aceitação de deslocamentos com responsáveis operacionais/metrológicos.

## Premissas comuns documentadas

- início não anterior a **07/12/2026**;
- referência operacional informada na base: situação em **06/11/2026**;
- 1 técnico;
- capacidade de referência de **35 HH por semana**;
- limite diário de **7 HH**, de segunda a sexta;
- dia de parada obrigatório quando há um dia fixo informado;
- certificado dos pesos com validade de **730 dias**;
- no novo cenário, quando uma atividade exige 14 HH, a operação de campo e o relatório são representados em dias úteis separados, com o relatório no próximo dia útil;
- feriados, férias e paradas extraordinárias não estão incorporados uniformemente em todas as projeções e precisam ser tratados como restrições/ajustes explícitos.

Confirme essas premissas antes de usar os resultados para decisão. Em particular, 35 HH é o limite de planejamento, não necessariamente a capacidade efetivamente disponível em todas as semanas.

## Cenários e leituras

- **v5 / A:** parte das datas existentes e busca reduzir a mudança no calendário.
- **v5b / B:** alternativa do v5 com outra priorização.
- **A0:** base de datas existentes, sem preferências de espalhamento.
- **C:** inicia do zero e compacta o primeiro ciclo.
- **C2:** inicia do zero e espalha o primeiro ciclo.
- **C3:** inicia do zero e tenta otimizar ciclos recorrentes.
- **C4:** algoritmo declarado como semelhante ao C3, com 35 HH como limite desejado e 39 HH como limite rígido. A saída C4 encontrada requer nova validação antes de se considerar que cumpre esse limite.

## Atenção: há métricas de metodologias diferentes

O arquivo histórico `comparativo_cenarios.csv` registra uma **projeção rígida de ciclos** e reporta, por exemplo, para C3, 10 semanas acima de 35 HH e pico de 63 HH em três ciclos. Já a verificação independente executada sobre a proposta v5 usa o plano final, separa as operações de campo e relatório e reporta 0 semanas acima de 35 HH. Esses resultados não devem ser colocados lado a lado como se fossem a mesma medida sem harmonizar:

- como as datas recorrentes são geradas;
- como atividades de 14 HH são divididas entre campo e relatório;
- se o relatório pode cair fora do horizonte, embora a atividade de campo esteja dentro dele;
- como dias de parada, feriados e deslocamentos de data são aplicados.

No Excel, as abas `Resumo original` e `Recalculo comum` mantêm essas leituras separadas.

## Alertas de integridade encontrados ao preparar o kit

1. **C3 e C4:** os arquivos `cenario_C3.csv` e `cenario_C4.csv` têm as mesmas datas propostas, semanas ISO e HH por atividade. O fato de o algoritmo C4 declarar limites diferentes não produziu uma agenda distinta nesses campos.
2. **Simulador C4.xlsx:** o painel interno está rotulado como **C2**, não C4. Não usar esse painel como resultado validado de C4.
3. **Comparativo de C4:** sob a projeção rígida comum `data proposta + k × período`, dividindo 14 HH em campo + relatório no próximo dia útil quando não há data explícita, C4 supera 35 e 39 HH em **9 semanas no horizonte de 52 semanas** e **37 semanas na projeção de 3 ciclos**, com pico de **56 HH**. Essa análise não desloca ocorrências recorrentes para dias úteis/paradas e não substitui a reprodução do algoritmo próprio do C4. Ela evidencia que a saída final precisa ser reconciliada com o algoritmo e verificada de forma independente.
4. **C3 também diverge entre leituras:** o resumo histórico informa pico de 63 HH e 10 semanas acima de 35 HH em 3 ciclos; o recálculo uniforme dos CSVs de C3/C4 resulta em pico de 56 HH e 37 semanas acima de 35 HH. Não usar os dois resultados como equivalentes sem descobrir a diferença de regra/implementação.
5. A referência dos CSVs de cenário indica situação em 06/11. A base e os arquivos foram atualizados em datas posteriores; antes de qualquer decisão, confirmar se não há uma extração mais recente dos dados operacionais.

## Como continuar o brainstorm

1. Leia `01-briefing-para-ia.md`.
2. Consulte `Auditoria 35 HH` e `Proposta 35 HH` para o cenário mais recente; as abas históricas continuam úteis para entender cenários anteriores.
3. Use as abas dos cenários para comparar datas por atividade, sem misturar metodologias.
4. Não trate a simulação como plano aprovado nem altere dados de origem sem confirmar as regras com a equipe.
5. Solicite validação independente das regras, calendário e cenário antes de recomendar implementação.

## Confidencialidade

O arquivo de dados contém identificadores de ativos/rotas, áreas, diretorias, datas e programação operacional. Compartilhe-o somente com serviços e pessoas cobertos pela autorização aplicável, verificando antes os controles de retenção e uso de dados do serviço de IA escolhido. Este kit foi apenas criado localmente; nenhum arquivo foi enviado a um serviço externo.

