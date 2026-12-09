# Referência de números — Simulação dual (Ideal × Planejado)

Gerada em 23/11/2026 por réplica em Python (`python -I`) das regras do modelo, sobre as bases do Orbit de 23/11/2026 (`basesorbit\`: Quasar, WOs; extração 23/11/2026) e o controle local de 19/11 (só para TAG, área e diretoria). Referência 23/11/2026 (segunda-feira), 1 técnico, 7 h seg–sex, sábado 0 = **35 HH/semana**, sem feriados. Dados semanais: `dados-semanais.json` (mesma pasta).

**Esta versão substitui a anterior** (com o semanal preenchendo até 35 HH/semana e casamento WO × plano): os números mudaram. O semanal volta a ser **7 HH por semana**, como a Quasar diz.

## Regras

1. **Último serviço** = `Dt Ultimo Serviço` da Quasar; vazio (95 de 95 hoje) = `Próxima Execução − Intervalo em Dias` (origem "Estimado"; semanal: Próxima − 7).
2. **Grade da Quasar** = último serviço + k × Intervalo, k ≥ 1 (a 1ª coincide com a Próxima Execução enquanto o último é estimado), até o fim do horizonte dinâmico.
3. **Ideal** = a grade pura; ignora as WOs.
4. **Planejado** = as WOs do eAM como estão (data Sched e HH da própria WO; 139, nenhuma cancelada ou concluída) **+ "a lançar"**: a parte da grade com data **depois da cobertura por WO** da atividade (maior, entre as WOs, de `max(Sched, Próxima Execução + (Ciclo − 1) × Intervalo)`; Ciclo vazio = só a Sched; comparação só por data; sem casamento, sem tolerância; a WO nunca desloca a grade). **"A lançar" está pendente de confirmação do usuário**; sem ele o Planejado é só WOs (48 ocorrências / 243,5 HH em 12 semanas) e o "a lançar" vira medida separada.
5. **Atendimento semanal** (`BLDG-LC17-T801-PE-001`): 7 HH por semana (7 D), Diretoria REFINARIA (Área `REFINARIA` na `Dim_Area_Diretoria`, linha reservada). A decisão de quais WOs editar é do usuário, olhando a folga.
6. **Atrasada** = WO aberta com Sched antes da referência, ou grade com Ordem 0 antes da referência. **Hoje: 0** (a menor Próxima Execução é 14/12/2026). Sem passado (a Quasar não tem `Dt Ultimo Serviço`; o último é estimado).
7. Folga da semana = capacidade da semana − HH da semana.

## Resumo por horizonte (referência 23/11/2026)

| Horizonte | Fim | Visão | Ocorr. | HH | Capacidade | Saldo (folga) | Pico semanal | Semanas acima de 35 |
|---|---|---|---:|---:|---:|---:|---|---:|
| 12 sem. | 14/02/2027 | Ideal | 52 | 271,5 | 420 | +148,5 | 31,5 (2026-S51, 2027-S01, 2027-S03) | 0 |
| 12 sem. | 14/02/2027 | Planejado | 52 (48 WO + 4 a lançar) | 271,5 (243,5 WO + 28 a lançar) | 420 | +148,5 | idem | 0 |
| 26 sem. | 23/05/2027 | Ideal | 122 | 697,0 | 910 | +213,0 | 35 (2027-S09, 2027-S15) | 0 |
| 26 sem. | 23/05/2027 | Planejado | 122 (100 WO + 22 a lançar) | 697,0 (550,0 WO + 147,0 a lançar) | 910 | +213,0 | 35 (2027-S09, 2027-S15) | 0 |
| 52 sem. | 21/11/2027 | Ideal | 245 | 1.463,0 | 1.820 | +357,0 | 35 (2027-S09, 2027-S15) | 0 |
| 52 sem. | 21/11/2027 | Planejado | 245 (139 WO + 106 a lançar) | 1.463,0 (780,5 WO + 682,5 a lançar) | 1.820 | +357,0 | 35 (2027-S09, 2027-S15) | 0 |

Atrasadas: 0 ocorrências / 0 HH nos dois modos; saldo com atrasadas = saldo. Os totais do Ideal e do Planejado coincidem porque as 139 WOs já estão na grade da Quasar (0 desvios de data); o que muda entre as visões é a **origem** (WO × a lançar). Cobertura de WO em 52 semanas: 53,3% do HH (139 de 245 ocorrências); o 1º "a lançar" é a semana de 20/01/2027 (2027-S03).

## HH por diretoria (REDUÇÃO · REFINARIA · PORTO · PAE) — igual nos dois modos

| Horizonte | REDUÇÃO | REFINARIA (inclui o semanal) | PORTO | PAE |
|---|---:|---:|---:|---:|
| 12 sem. | 137,0 | 85,5 | 49,0 | 0 |
| 26 sem. | 273,5 | 259,0 | 133,0 | 31,5 |
| 52 sem. | 609,0 | 532,0 | 259,0 | 63,0 |

O semanal soma 63 / 161 / 343 HH em 12 / 26 / 52 semanas (9 / 23 / 49 ocorrências), das quais 5 WOs (16/12/2026 a 13/01/2027 = 35 HH já lançados) e 4 / 18 / 44 a lançar (28 / 126 / 308 HH); a primeira ocorrência de outra atividade a lançar é 29/04/2027.

## HH por periodicidade (dias) — igual nos dois modos

| Horizonte | 7 d (semanal) | 84 d | 168 d | 336 d |
|---|---:|---:|---:|---:|
| 12 sem. | 63,0 | 94,5 | 66,5 | 47,5 |
| 26 sem. | 161,0 | 266,0 | 175,0 | 95,0 |
| 52 sem. | 343,0 | 567,0 | 367,5 | 185,5 |

(O semanal é a linha de 7 d: 63 HH em 12 semanas = 5 WOs + 4 a lançar.)

## HH por origem no Planejado

| Horizonte | WO | A lançar |
|---|---:|---:|
| 12 sem. | 243,5 (48) | 28,0 (4, só o semanal) |
| 26 sem. | 550,0 (100) | 147,0 (22) |
| 52 sem. | 780,5 (139) | 682,5 (106: 44 do semanal = 308 HH; 62 das demais = 374,5 HH) |

## Primeiras semanas (HH, igual nos dois modos)

2026-S48 a S50: 0 · S51 31,5 · S52 29,0 · S53 29,0 · 2027-S01 31,5 · S02 30,5 · S03 31,5 · S04 30,5 · S05 29,0 · S06 29,0 · S07 29,0 · S08 31,5. Nenhuma semana passa de 35 HH em 52 semanas (o plano v6 foi balanceado com esse teto); a folga mínima é 0 (2027-S09 e S15).

## Conferência da base (23/11/2026)

95 atividades (59 balanças `SCAL`, 35 rotas `ROUT`, 1 semanal `BLDG`); último serviço estimado em 95 de 95; 0 sem área ou diretoria; sigla do código (RED/REF/POR/PAE) = diretoria do modelo em 95 de 95; 0 atividades sem balança/rota/peso no modelo; 0 sem WO; 139 WOs, 0 canceladas, 0 fora da grade, 0 duplicadas na mesma data, HH da WO = HH da atividade em 139 de 139, ativo da WO = ativo da atividade em 139 de 139. Regressão com a análise anterior (grade pura e WOs, sem regra de preenchimento): 52 sem. 245 ocorr. / 1.463 HH; 12 sem. 52 / 271,5; WOs 139 / 780,5 e 48 / 243,5; a lançar 106 / 682,5 — todos batem.

Premissas a confirmar: (1) "a lançar" dentro do Planejado; (2) área/diretoria pelo controle local de 19/11 (o SharePoint pode diferir); (3) calendário sem feriados.

## Ajustes de 23/11/2026 (aprovação do protótipo) — números não mudam

Área do semanal = REFINARIA (Diretoria e Área); `[Cobertura de WO]` travada em 100% (12 sem. 89,7%; 52 sem. 53,3%); alertas `[WOs Reagendadas]` (hoje 0) e WO aberta vencida contando como atrasada (hoje 0). Réplica em Python: 12 sem. 52 ocorr. / 271,5 HH / capacidade 420 / folga +148,5; 52 sem. 245 / 1.463 / 1.820 / +357; WOs 139 / 780,5; a lançar 106 / 682,5 — todos batem. Cenários simulados: WO reagendada (2 WOs: 1 e 2 dias de diferença) → 2 alertas, totais iguais; WO aberta vencida (20/11) → Planejado com 1 atrasada / 3,5 HH, horizonte −3,5 HH, HH previsto igual ao anterior (sem dupla contagem), Ideal com 0; Próxima Execução vencida sem WO → 1 atrasada (7 HH) nos dois modos; WOs duplicadas → cobertura sem trava 179% (12 sem.), com trava 100%. Scripts em `_backup/2026-11-23-ajustes-aprovacao/scripts/`.

## Alinhamento protótipo × modelo (23/11/2026, alinha-regras) — números não mudam

Regra do protótipo adotada no modelo: a série é coberta por WO até `max(Sched, data esperada do ciclo)` por WO; o "a lançar" só entra depois da maior dessas datas por atividade. Réplica (`_backup/2026-11-23-alinha-regras/scripts/`): 12 sem. 52 ocorr. / 271,5 HH / folga +148,5; 52 sem. 245 / 1.463 / +357; WOs 139 / 780,5; a lançar 106 / 682,5; cobertura 89,7% e 53,3% — todos batem. **Cenário S6 (WO atrasada única, rota de 336 d, Sched 10/11 contra esperada 02/03/2027):** regra nova → 52 sem. Planejado 244 ocorr. / 1.456 HH, 1 atrasada (7 HH), 02/03/2027 coberta (não vira "a lançar"); regra antiga → 245 / 1.463 + 1 atrasada (serviço contado duas vezes). Reagendada por data, cobertura e atrasada no Ideal: mantidas.
