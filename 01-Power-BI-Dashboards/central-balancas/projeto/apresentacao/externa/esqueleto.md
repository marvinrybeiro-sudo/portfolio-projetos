# Esqueleto — Calibração programada: o que muda para as áreas

**Versão:** rascunho 1 (30/11/2026), aguardando aprovação. Ver `briefing.md`.
**Formato:** 5 slides com a capa; cerca de 5 min de fala. Um número-âncora e pouco texto por slide. Sem apêndice obrigatório.

| # | Min | Título-conclusão | Número-âncora | Texto no slide | Gráfico ou figura | Fonte |
|---|---|---|---|---|---|---|
| 1 | 0,5 | A partir de 14/12, a calibração passa a ser programada | **14/12/2026** | "Balanças e pesos: o que muda para a sua área" | Assinatura EMPRESAX | `../encarte/email.md` |
| 2 | 1 | Sob demanda, o trabalho vinha em ondas | **70 HH** numa semana (o dobro de 35) | "4 semanas acima de 35 HH em 12 meses." Rodapé: "Estimativa pelas datas de última calibração; não é registro de atendimentos e mostra só parte do trabalho." | Barras de HH por semana, 52 semanas, linha em 35 (cinza) | `dados/carga_semanal.csv`; `dados/carga_historica.py` |
| 3 | 1,25 | Com o plano, nenhuma semana passa de 35 HH | **35 HH** por semana, no máximo | "Programado no eAM. Plano de 52 semanas, ainda não executado." Rodapé: "Barras sem os 7 HH do atendimento semanal, como no gráfico anterior (pico 28; com ele, 35)." | Mesmo gráfico, mesma escala, barras azuis; entra abaixo do histórico | `dados/carga_antes_x_plano.png` (prévia); manual do plano em `final_balance/` |
| 4 | 1,5 | Para dar certo, a sua área precisa avisar e liberar o equipamento | **3 semanas** de antecedência | Três linhas: "Ajustes: avisar 3 semanas antes." "A calibração cai no dia de parada do equipamento: confira as WOs com o seu calendário." "A partir de 21/12, as WOs já vêm associadas ao seu departamento." | Linha do tempo de 3 semanas até o dia de parada | `../encarte/email.md`; informado em 30/11 |
| 5 | 0,75 | Acompanhe pelas WOs do seu departamento | **326** pesos com TAG (29/10) | "eAM: WOs do departamento. Central de Balanças: vencimentos e programação (em publicação). Dúvidas: [PREENCHER contatos por setor]." Fecho: repetir o pedido de 3 semanas | Nenhum | `CLAUDE.md`; `briefing.md`, perguntas 2 e 4 |

## Fala em uma frase por slide
1. "Vou mostrar como era, o que muda em 14/12 e o que precisamos de vocês."
2. "Não temos o registro completo, mas mesmo pela parte que sobrou há semanas com o dobro da carga."
3. "O trabalho foi distribuído ao longo do ano e já está no eAM."
4. "O plano depende do equipamento estar disponível no dia."
5. "Olhem as WOs do departamento e falem conosco antes, não no dia."

## Se perguntarem (não projetar)
| Pergunta | Resposta curta |
|---|---|
| Esse histórico é real? | Não é registro de atendimentos. São as datas que ficaram no controle, com as horas padrão de hoje |
| O trabalho aumentou? | Não dá para comparar os totais: o histórico mostra só parte |
| Quanto se ganha? | Ainda não foi medido |
| E se a minha área não puder no dia? | Avisar com 3 semanas de antecedência para reprogramar |
| Feriados e paradas não previstas? | Não estão no plano; tratados caso a caso |

## Antes de apresentar
- Aprovar a mensagem central e este esqueleto.
- Decidir se o relatório histórico do eAM vem a tempo (troca o slide 2).
- Preencher os contatos e reconferir os 326 pesos.
- Desenhar os gráficos no design system (a prévia em `dados/` não está no padrão final).
