# Página "Horizonte de Atividades"

Última atualização: 05/12/2026 · Id `a1c0b2a1ad0e5e1a0004` · 20 visuais · Nome interno "Simulação" (ids, `simulacao*.json`, tabelas e medidas mantêm esse nome) · Fontes: `CLAUDE.md` (6g, 6i, 6m "Dicas das WOs", 6n, 6o), `deneb/gerar_pagina.py` (`visuais_simulacao`), `deneb/construir_simulacao_dual.py`, `prototipos/simulacao-dual/referencia-numeros.md`, `templates/data-model-tmpl.md` (`Atividade_Ocorrencia`), memória do usuário (simulação dual).

Voltar ao [índice](README.md) · Relacionadas: [Programação semanal](pagina-programacao-semanal.md) (mesmo modelo de ocorrências), [Rotinas: WOs e feriados](02-rotinas-de-operacao.md)

## Quando mudar algo, atualize aqui

| Se mudou... | Atualize |
|---|---|
| Regra de ocorrência, WO, "a lançar", cancelada, reagendada | Seção 4 (e a mesma seção da Programação) |
| Capacidade, feriados, parâmetros padrão | Seções 2 e 4 |
| Spec ou construtor | Seção 2 |
| Extração nova do eAM ou nova data de referência | Seção 5 |

---

## 1. Objetivo

Responder **"a demanda de HH das atividades de calibração cabe na capacidade da equipe?"** no horizonte escolhido, em duas visões:
- **Ideal:** a grade pura da periodicidade da Quasar (o que deveria acontecer).
- **Planejado:** as WOs já lançadas no eAM + o que ainda falta lançar ("a lançar").

Renomeada de "Simulação" para "Horizonte de Atividades" em 23/11/2026 a pedido do usuário ("não é mais simulado").

## 2. Visuais

| Visual | Tipo | O que faz |
|---|---|---|
| Visão (`…4020`) | segmentador nativo, `Param_Visao[Visao]`, lista horizontal, seleção única | Ideal × Planejado; salvo = Planejado; sem seleção = Planejado |
| Horizonte (`…4021`) | segmentador de valor único, `Param_Horizonte[Semanas]` | 1 a 52 semanas; salvo = 12 |
| Período (só futuro) (`…4028`) | segmentador de data Entre, `Param_Periodo[Data]` | **Substitui o horizonte** quando preenchido; vale em semanas ISO inteiras; o gerador salva início = 14/12/2026 (`PERIODO_INICIO`) |
| Bloco de capacidade (`…4024`) + Técnicos (`…4025`), Horas seg–sex (`…4026`), Horas sábado (`…4027`) | segmentadores de valor único sobre fundo azul-claro | Salvos 1 / 7 / 0 = 35 HH/semana. 76 px de altura (com menos o Desktop mostra só o funil) |
| Diretoria (`…4022`), Área (`…4023`) | segmentadores nativos no cabeçalho | Aqui a área virtual **REFINARIA** (atendimento semanal) aparece |
| Gráfico (`…4031`, 900 px) | **Deneb** `simulacao.json` | Resumo (demanda, capacidade, folga, cobertura de WO) e barras por semana empilhadas por periodicidade (336/168/84/7 d em tons de azul); WO sólida × "a lançar" com 42 % de opacidade e contorno tracejado; linha de capacidade em degraus com a folga; coluna Atrasadas só com N > 0; selo âmbar de alertas; rodapé com a data da extração do eAM. Clique numa semana filtra a lista |
| Lista (`…4032`, 420 px) | **Deneb** `simulacao-lista.json` | Atrasadas no topo, faixas por semana com folga/▲; selo com o nº da WO / "a lançar" / "sem WO"; "reagendada de dd/mm"; departamento da WO em cinza; resumo da semana clicada com HH por dia; dica rica por linha (`dica_wo()`) |
| Cabeçalho e menu lateral | nativos | Como em todas as páginas |

As duas specs são **escritas por `deneb/construir_simulacao_dual.py`**: ao mudar, rode o construtor e depois o gerador (ver [03](03-como-manter.md#3-como-alterar-um-visual)).

## 3. Medidas e campos

Projeções completas em `visuais_simulacao()`. Principais:
- Colunas de `Atividade_Ocorrencia`: `SemanaISO`, `SemanaISOOrdem`, `PeriodicidadeDias`, `Origem` (WO / Simulada), `Data`, `AssetNumber`, `TagAtivo`, `WorkOrder`, `StatusWO`, `Visao`, `Pessoas`, `DescricaoLegivel`, `Localizacao`, `DepartamentoWO`, `HorarioWO`.
- Medidas: `[Visão Selecionada]`, `[HH no Horizonte]`, `[HH Atrasado]`, `[Ocorrências no Horizonte]`, `[Atividades Atrasadas]`, `[Horizonte (Semanas)]`, `[Início da Análise]`, `[Fim da Análise]`, `[Técnicos]`, `[Horas Seg-Sex]`, `[Horas Sábado]`, `[Aviso da Simulação]`, `[WOs Reagendadas]`, `[TAGs com WO Reagendada]`, `[Cobertura de WO]`, `[HH Lançado (WO)]`, `[HH da Grade]`, `[Data da Extração eAM]`, `[Dias até a Ocorrência]`, `[Filtro de Semana Ativo]` e as versões "(Linha)" dos parâmetros.
- Capacidade (pasta Simulação - Capacidade): `[Capacidade no Horizonte (HH)]`, `[Capacidade da Semana (HH)]`, `[Folga até a Capacidade (HH)]`, `[Semanas Acima da Capacidade]`, `[Saldo no Horizonte (HH)]`, `[Saldo com Atrasadas (HH)]`, todas com feriados desde 03/12.
- Fórmulas: `templates/measures-catalog-tmpl.md`, seção "Simulação do horizonte".

## 4. Regras de negócio

1. **Fonte:** só o eAM (Quasar `Recurso = CS-CALIB` + relatório de WOs). A aba `ATIVIDADES` foi descontinuada em 23/11.
2. **Atividades:** 95 em 23/11 (59 balanças, 35 rotas de pesos, 1 atendimento semanal). Pesos entram **só por rota** (1 atividade por rota, nunca por peso).
3. **Grade (Ideal):** `UltimoServico + k × Intervalo`. Enquanto a Quasar não traz `Dt Ultimo Serviço`, o último serviço é **estimado** = Próxima Execução − Intervalo (95 de 95 em 23/11).
4. **Planejado:** WOs não canceladas (data = Sched Start, HH = `Total Estimated Hours` da WO) + grade "a lançar" depois da cobertura das WOs da atividade (cobertura = maior entre a Sched e `Próxima + (Ciclo − 1) × Intervalo`). A WO **nunca desloca** a grade.
5. **WO cancelada sem substituta** = serviço cancelado naquela data: some do Planejado, fica no Ideal; o ciclo seguinte volta como "a lançar" (03/12). Data da grade da cancelada = `Pm Suggested Start Date` (coluna opcional).
6. **WO reagendada:** WO aberta cuja Sched não cai numa data da grade (regra por data, não por `Cycle Id`). Vira alerta. Mudar data e departamento de WO no eAM é **rotina**, não erro (29/11): departamento é só informação.
7. **Atrasada:** WO aberta com Sched antes da referência (Planejado) ou 1ª data da grade antes da referência (os dois modos). Conta uma vez, na coluna Atrasadas.
8. **Sem passado:** a fonte eAM não tem execução; o período só vale para o futuro.
9. **Atendimento semanal** (BLDG, 7 HH/semana) fica na área virtual `REFINARIA`, Diretoria REFINARIA.
10. **Capacidade:** técnicos × horas do dia (seg–sex; sábado) × fator do dia em `Dim_Feriado` (0 = sem expediente). Padrão 35 HH/semana. **Atenção:** o gráfico ainda calcula a capacidade **na própria spec** (35 por semana, sem feriado); as medidas já têm feriado. Até o protótipo do visual ser aprovado, o número do gráfico e o das medidas divergem nas semanas com feriado.
11. **14 HH com 1 pessoa** = 1 pessoa por 2 dias; o modelo lança todo o HH na data do serviço.

## 5. Números de referência

**Vigente: eAM de 02/12/2026, referência 03/12/2026, regra da WO cancelada e feriados, 1 técnico × 7 h, sábado 0** (`CLAUDE.md`, 6n e 6o; réplicas em `_backup/2026-12-03-wo-cancelada/preparado/replica.py` e `_backup/2026-12-03-feriados/preparado/replica.py`). **Não conferido no Desktop.**

| Horizonte | Visão | HH | Capacidade (com feriados) | Folga | Semanas acima |
|---|---|---:|---:|---:|---|
| 12 sem. (até 24/02/2027) | Ideal | 318,0 | 357,0 | +39,0 | 3 (2026-S52, S53, 2027-S06) |
| 12 sem. | Planejado | 306,5 (47 WO 264,5 HH + 6 a lançar 42 HH) | 357,0 | +50,5 | 2 (2026-S53, 2027-S06) |
| 52 sem. (até 01/12/2027) | Ideal | 1.513,0 | 1.645,0 | +132,0 | 12 |
| 52 sem. | Planejado | 1.501,5 (131 WO + 120 a lançar) | 1.645,0 | +143,5 | 11 |

Atrasadas: 0. Sem feriados a capacidade seria 420 (12 sem.) e 1.820 (52 sem.). Na semana 2026-S52 o Planejado tem 21,0 HH contra capacidade 21 (folga 0); o Ideal, 29,0. 20 ocorrências do Planejado em 52 semanas caem em dia sem expediente (o modelo não move ocorrência). Tabela por semana completa na linha 6o do `CLAUDE.md`.

Histórico: a referência de 23/11 (extração 23/11, sem feriados: 12 sem. 271,5 HH, folga +148,5; 52 sem. 1.463,0, folga +357,0) está em `prototipos/simulacao-dual/referencia-numeros.md`. As de 21/10 a 05/11 (base ATIVIDADES) não valem mais.

Observação de divergência entre documentos: `templates/data-model-tmpl.md` cita capacidade 367,5 / 1.655,5 e Quarta-feira de Cinzas = 0,5; o `CLAUDE.md` (mais recente) registra Cinzas = dia inteiro, 07/12 como ponte, 31 linhas e 357,0 / 1.645,0. Vale o `CLAUDE.md`.

## 6. Como testar

1. `Param_Data_Referencia` = 03/12/2026 (ou o dia da réplica nova), **limpar o Período** (o valor salvo de 14/12/2026 substitui o horizonte) e Horizonte = 12.
2. Numa tabela temporária: `Atividade_Ocorrencia[SemanaISO]` com `[Capacidade da Semana (HH)]` e `[HH no Horizonte]`; comparar com a seção 5. `Dim_Feriado` com 31 linhas.
3. Alternar Ideal e Planejado: Ideal inalterado pela regra da WO cancelada.
4. Clicar numa semana: a lista filtra e o resumo mostra HH por dia; clicar de novo limpa. Clicar na coluna Atrasadas só quando houver atrasadas (o filtro `datum.HHAtraso > 0` é suposição não testada).
5. Dica de uma linha com WO, "a lançar" e Ideal ("já lançada no eAM").
6. Desempenho: o gráfico consulta 22 medidas por linha; medir no Performance Analyzer.
7. Ao salvar, o Desktop grava os segmentadores como estão (ex.: Horizonte = 5, Período limpo). Volte aos valores padrão antes de salvar ou o próximo `gerar_pagina.py` os restaura.

## 7. Pendências

- Validar no Desktop as etapas 6g, 6i, 6m (dicas), 6n e 6o (roteiros na linha de cada etapa do `CLAUDE.md`).
- **Protótipo do visual de feriados** (marcar o dia, capacidade por dia, rodapé "sem feriados"): há um protótipo em `prototipos/rodape-programacao/` (03/12) **sem aprovação registrada**.
- Confirmar com o usuário o "a lançar" no Planejado (data-model: "pendente de confirmação") e a interpretação do atendimento semanal.
- Z26: "nada muda por enquanto" (o usuário vai explicar; 03/12).
- `Dim_Feriado` termina em 31/12/2027: carregar o calendário de 2028.
- Empilhar por ÁREA: decisão futura reservada pelo usuário (21/10). A chave `EMPILHAR_POR_AREA` era da spec antiga e **não existe** no gerador e no construtor atuais (conferido em 05/12); se o assunto voltar, começa por protótipo e paleta validada.
