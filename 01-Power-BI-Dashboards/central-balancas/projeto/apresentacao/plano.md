# Plano — Apresentação executiva da Central de Balanças (rascunho de 24/11/2026)

Status: **aguardando Gate 1** (usuário aprova plano e mensagem central). Esqueleto em `esqueleto.md`.

## 1. Briefing (tudo por padrão; reverter à vontade)

| Item | Padrão adotado | Pergunta ao usuário |
|---|---|---|
| Audiência | Gerente/diretor da área. Conhece o problema da calibração; não conhece Power BI nem eAM por dentro. Cético provável: "isso é mais uma planilha bonita?" e "quem mantém?" | Quem decide? Há alguém da TI/Comunicação na sala? |
| Tempo e formato | 15 min: ~10 de fala + ~5 de conversa; deck de 8 slides + apêndice | 15 está bom ou são 20? |
| Decisão pedida | **Duas opções (escolher uma):** (A) apoio para publicar via App (licença + TI) e adotar a Central como fonte oficial; (B) aval para aplicar o balanceamento v6 no eAM a partir de 14/12/2026. Recomendação: pedir A + B em sequência, com prazo | Qual pedido vale? Há prazo/recurso que posso citar? |
| Mensagem central | "Saímos de planilhas soltas e datas sem visão única para uma Central que mostra o que vence e uma carga de calibração nivelada em 35 HH/semana; falta publicar e aplicar." | Aprova a frase? |
| Posicionamento | Quem entregou e propõe o próximo passo | OK? |
| Estado real | Ver seção 4 (validado × pendente) | Confirmar o que já foi validado no Desktop e se o v6 foi aprovado/carregado no eAM |
| Restrições | Audiência interna, dados reais permitidos; **se o deck circular por e-mail ou sair da EMPRESAX: anonimizar e passar por `portfolio-revisor`/Comunicação**; sem nomes de pessoas, links do SharePoint/Orbit | Vai circular? Sala ou remoto? |

## 2. Suposições (listadas para reverter)

1. 15 min, gerente/diretor, interno. 2. Números de 23/11/2026 (Orbit). 3. "Antes" descrito a partir dos arquivos (planilha de controle, db_Balancas_Pesos, Assets, PBIX); **não há print real do antes** (só diagrama, print 01). 4. Nenhum ganho em horas/R$ é afirmado: não há medição nos arquivos. 5. A pasta `apresentacao/comparativo/` citada na retomada **não existe**; usei `balanceamento/comparativo_cenarios.md`.

## 3. Formato

Deck de 8 slides de conteúdo (~1,5 min cada = 12 min máx.) + apêndice (modelo, regras, método de balanceamento, perguntas difíceis). Design system EMPRESAX (#0057A5). Ordem de execução: estrategista (esqueleto final) -> narrativa -> slides -> orador -> revisor.

## 4. Tabela de números e fonte

| Número | Valor | Fonte | Status |
|---|---|---|---|
| Balanças no BI | 60 (59 com atividade na Quasar) | CLAUDE.md (29/10); referência 23/11 (59 balanças `SCAL`) | **Divergência:** 60 no BI × 59 nas atividades eAM (v6 excluiu a SCAL-LC21-Z34-BL-001; BI exclui 3 por Manutenível = 0). Explicar ou usar "~60" |
| Pesos ativos | 326 (vinculados 287, indicados nas observações 26, não vinculados 13) | CLAUDE.md (28-29/10) | Pendente conferir no Desktop |
| Pesos nas rotas do eAM | 326 | `qualidade/verificacao-2026-11-23.md` | OK (bate com pesos ativos) |
| Atividades eAM | 95 (59 balanças, 35 rotas de pesos, 1 semanal de 7 HH) | `prototipos/simulacao-dual/referencia-numeros.md` | Réplica Python; pendente no Desktop |
| WOs | 139, nenhuma cancelada; 95 de 95 atividades com WO | idem; `qualidade/verificacao-2026-11-23.md` | Idem |
| HH por ciclo | 500,5 | `qualidade/verificacao-2026-11-23.md` | **Divergência a explicar:** v5 cita 644 HH (1º ciclo) e v6 cita 1.552,5 HH em 52 sem.; o modelo mostra 1.463 HH em 52 sem. (janela 23/11 a 21/11/2027 × 14/12/2026 a 12/12/2027). Usar uma só base por slide |
| Horizonte 52 sem. | 245 ocorrências, 1.463 HH, capacidade 1.820, folga +357, pico 35, 0 semanas acima | `referencia-numeros.md` | Réplica |
| Horizonte 12 sem. | 52 ocorr., 271,5 HH, capacidade 420, folga +148,5 | idem | Réplica |
| Planejado 52 sem. | 139 WO (780,5 HH) + 106 a lançar (682,5 HH); cobertura de WO 53,3% | idem | **"A lançar" pendente de confirmação** |
| Capacidade | 35 HH/semana (1 técnico, 7 h, seg-sex) | idem; ver `balanceamento/contexto-balanceamento.md` | Premissa; sem feriados |
| Atrasadas hoje | 0 | idem | Réplica |
| Balanceamento v6 | 0 semanas acima de 35; 50 de 52 entre 28 e 31,5 HH; média 29,86; 42 balanças antecipadas (-99,8 d), 17 postergadas (+45,6 d) | `final_balance/.../MANUAL_PROJETO_CALIBRACAO_v6.md` | Resultado do algoritmo; **não é execução real** |
| Antes (balanceamento) | Partindo das datas existentes (v5): 18 semanas acima de 35 HH, pico 42 HH (projeção rígida); sem preferências (A0) 11 | `balanceamento/comparativo_cenarios.md` | Projeção rígida; nota do arquivo: o eAM recalcula e suaviza. Usar com a ressalva |
| Antes (situação) | Controle em planilha + PBIX com `db_Balancas_Pesos` (62/30/6/26 em 15/10, superada) | CLAUDE.md; print 01 | Sem número de "tempo gasto": **não existe medição** |
| Situação de prazo (render 23/11, cópia de 19/11) | 59 balanças: 3 vencidas, 1 até 30 d, 55 em dia; 326 pesos: 0 vencidos, 24 até 30 d, 302 em dia | `apresentacao/prints/LEIA-ME.md` | Não conferido no Desktop; o SharePoint pode ter versão nova |
| Fluxo | Início, Visão Operacional, Horizonte de Atividades, Atividades eAM, Como usar (5 páginas) | CLAUDE.md 6h | Pendente validar no Desktop |

## 5. Inventário de insumos

Há: prints 00-40 em `apresentacao/prints/` (úteis: 01 antes, 02 arquitetura, 34 fluxo eAM/Orbit, 35-36 horizonte, 38 lista da semana, 05 árvore com compartilhado, 16 Início); gráfico `final_balance/.../Grafico_Balanceamento_e_Gap_52W_v6.png`; ADR-001/002.
Faltam: print real do antes (planilha); capturas do Desktop (D01-D20 em LEIA-ME); medição de tempo economizado; decisão sobre "a lançar"; prazo do pedido. Todos os prints são render/composição, **nenhum é do Desktop**: declarar.

## 6. Riscos

Números de réplica ainda sem validar no Desktop; divergências 59/60 e 500,5/644/1.552,5/1.463; "ganho" não medido (não prometer); publicação via App sem licença/TI confirmada; v6 ainda não aplicado no eAM (confirmar).

## 7. Checklist de aprovação

- [ ] Mensagem central no slide 1-2 · [ ] Pedido no começo e no fim · [ ] 1 mensagem por slide · [ ] Tempo com folga · [ ] Números rastreados, pendências visíveis · [ ] Prints legíveis · [ ] Design system · [ ] Notas do orador · [ ] Revisor APROVADO

## 8. Perguntas em aberto (com recomendação)

1. Qual pedido: A (publicar o App), B (aplicar o v6 no eAM) ou ambos? Rec.: ambos, com prazo.
2. Audiência e tempo: 15 min para gerente/diretor? Rec.: sim.
3. O v6 já foi aprovado/carregado no eAM? Muda o slide 6 de "proposta" para "resultado".
4. Confirma "a lançar" dentro do Planejado? Rec.: confirmar; senão cai para 48 ocorr./243,5 HH em 12 sem.
5. Existe alguma medida de tempo gasto antes (horas/semana controlando)? Rec.: se não, descrever qualitativamente.
6. Posso mostrar TAGs, diretorias e números reais? O deck circula? Rec.: interno sem TAGs.
7. Tem print/arquivo do antes (planilha, PBIX antigo)? Rec.: 1 print com dados borrados.
8. Quais capturas do Desktop você consegue tirar (D01, D10, D11)? Rec.: no mínimo Início e Horizonte.
