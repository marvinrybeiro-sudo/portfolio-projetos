# Referência de validação — Gerenciamento da Rotina (v2)

> Números calculados **direto na planilha** (script em `qualidade/scripts/reconcilia.py` ou equivalente), por data de referência e por cópia local. O Power BI tem que bater com estas tabelas. **A vigente é a mais recente**; ao calcular uma nova, marque a anterior como "superada" (não apague). Quem aprova o bloco novo é o usuário.

## Referência vigente — {data} (cópia local de {dd/mm/aaaa hh:mm}, referência {data})

Regras replicadas: {flag de exclusão, regra de chave, janela de "atenção" em dias, definição de "esta semana", …}.

| Data de referência | Grupo | Total | Vencidas | Até N dias | Em dia | Sem data | Esta semana |
|---|---|---:|---:|---:|---:|---:|---:|
| {aaaa-mm-dd} | {ex.: ativos tipo A} | | | | | | |

Quebras por dimensão: {ex.: por diretoria/área}.

**Status da conferência no Desktop:** {pendente | OK em dd/mm | diverge: …}

## Referência PROPOSTA — MODELO NOVO (RotinaV2), 06/12/2026 (cópias locais de 02/12/2026 14:50) — AGUARDANDO APROVAÇÃO DO USUÁRIO

Script: `python -I qualidade/scripts/reconcilia_v2.py --saida qualidade/relatorios/reconciliacao-v2-2026-12-06.md` (regras R30–R46 de `qualidade/scripts/regras_v2.py`; configuração = sementes em `config/`, antes da revisão do usuário). Detalhe por pessoa (por código) no relatório.

Regras replicadas: dia útil seg–sex sem feriado confirmado (249 em 2026); semana ISO; metas R005 desde 01/01/2026 com cota por dia útil (semana partida entre meses proporcional — premissa P1) e corte na data de referência (P2); dia útil justificado sai da meta (de-para semente, P5); só participantes do cadastro semente (26), dentro da vigência; AST = toda inspeção, RC = inspeção com risco crítico = SIM; Inova exclui Cancelado/Rascunho; status OK > Justificado > Pendente; aderência com teto por pessoa. "s/ base" = a cópia local não cobre o período (DDS até 13/04, Inspeção até 11/03, sem export de ATP e T&M); Notificação/PARE de jun/2026 vêm de um extrato **proxy** (aba Export, não a tabela do Forms).

| Período (ref.) | Indicador | Realizado | Meta bruta | Meta descontada | Variação | Aderência | OK | Justificado | Pendente |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| fev/2026 (28/02) | ATP | s/ base | 324,00 | 324,00 | — | — | — | — | — |
| fev/2026 (28/02) | AST | 61 | 324,00 | 324,00 | -263,00 | 15,1% | 1 | 0 | 17 |
| fev/2026 (28/02) | RC | 21 | 324,00 | 324,00 | -303,00 | 6,5% | 0 | 0 | 18 |
| fev/2026 (28/02) | CCFV | 7 | 144,00 | 144,00 | -137,00 | 4,9% | 0 | 0 | 18 |
| fev/2026 (28/02) | DDS | 81 | 216,00 | 216,00 | -135,00 | 31,0% | 0 | 0 | 18 |
| fev/2026 (28/02) | TM | s/ base | 72,00 | 72,00 | — | — | — | — | — |
| fev/2026 (28/02) | INOVA | 7 | 52,00 | 52,00 | -45,00 | 13,5% | 1 | 0 | 25 |
| nov/2026 (30/11) | ATP | s/ base | 342,00 | 250,00 | — | — | — | — | — |
| nov/2026 (30/11) | AST | s/ base | 342,00 | 250,00 | — | — | — | — | — |
| nov/2026 (30/11) | RC | s/ base | 342,00 | 250,00 | — | — | — | — | — |
| nov/2026 (30/11) | CCFV | 262 | 151,20 | 109,70 | 152,30 | 84,7% | 13 | 3 | 2 |
| nov/2026 (30/11) | DDS | s/ base | 226,80 | 164,55 | — | — | — | — | — |
| nov/2026 (30/11) | TM | s/ base | 75,60 | 54,85 | — | — | — | — | — |
| nov/2026 (30/11) | INOVA | 14 | 52,00 | 40,95 | -26,95 | 27,8% | 5 | 18 | 3 |
| 2026-S48 (23–29/11) (30/11) | CCFV | 82 | 36,00 | 28,00 | 54,00 | 78,6% | 11 | 4 | 3 |
| 2026-S48 (23–29/11) (30/11) | INOVA | 6 | 13,68 | 11,05 | -5,05 | 19,0% | 4 | 5 | 17 |
| jun/2026 (30/06) | NOTIF | 5 | — | — | — | — | — | — | — |
| jun/2026 (30/06) | PARE | 13 | — | — | — | — | — | — | — |

**% Treinamento** (foto = cópia local de 02/12/2026): participantes ativos 26; com linha no export 20; com vencido 0 → **100,0%**. Situações das 291 linhas: OK 284, A Vencer 90 dias 3, A Vencer 60 dias 2, A Vencer 30 dias 1, A Vencer 7 dias 1.

**Justificativas que descontam meta em 2026 (participantes, dia útil, por motivo):** PAS 359, RESTRITO 154, FERIAS 139, SAUDE 88, REUNIAO 62, APOIO 29, RDO 22, TREINAMENTO 19, FOLGA 7, OUTROS 4, FERIADO 3, FIM_SEMANA 2 (total 888).

**Diferenças esperadas em relação ao painel antigo** (não são erro): CCFV com meta 2/semana (antes 20/mês); ATP, AST e RC deixam de ser iguais; dia útil sem feriado; Inova cobrado de todos; metas descontam só dias úteis justificados; pessoas pelo cadastro semente (base Organograma: 1 coordenador do painel antigo vira Planejador — ver `config/Pessoas.xlsx`, coluna Conferir).

**Status da conferência no Desktop:** pendente — depende de subir `config/` ao SharePoint, informar as pastas (parâmetros `Pasta_*`) e atualizar. Roteiro em `pendencias.md` (Validar no Desktop).

## Referência PROPOSTA — 30/11/2026 — MODELO ANTIGO (ProjetoPbipGR) (cópias locais de 02/12/2026 14:50) — AGUARDANDO APROVAÇÃO DO USUÁRIO (não vigente)

Script: `python -I qualidade/scripts/reconcilia_rotina.py --data 2026-11-30 --semana 2026-11-23 --dia 2026-11-27` (regras de `qualidade/scripts/regras_rotina.py`; modelo de referência = `_backup/SemanticModel-2026-12-02/definition`). Detalhe por pessoa e roteiro: `qualidade/relatorios/reconciliacao-2026-11.md`.

Regras replicadas: Ano = 2026; cadastro de 27 pessoas (sem Falcão), Camargo fora pelo filtro de relatório; escopos das páginas lidos do relatório; DiaUtil do modelo (feriado conta, 22 em nov); meta proporcional às linhas de justificativa (fim de semana inclusive); ATP = AST = RC = Inspeções + CCFV; "Semana do Mês" S5 = 23–29/11. "s/ base" = cópia local não cobre o período (DDS até 13/04/2026, Inspeção até 11/03/2026, Notificação/PARE só jun/2026, sem export de ATP e T&M).

| Data de referência | Página / escopo | Indicador | Realizado | Meta | % / medidor | Pela norma R005 |
|---|---|---|---:|---:|---:|---|
| nov/2026 | Mês (22 pessoas) | CCFV | 262 | 206,36 | 100% (127% sem teto) | meta 82,55 (2/sem → 8/mês, hipótese) |
| nov/2026 | Mês | Inova / Atitude | 14 | 20,64 | 67,8% | = modelo |
| nov/2026 | Mês | DDS | s/ base | 123,82 | — | = modelo |
| nov/2026 | Mês | ATP = AST = RC | 262 + Inspeções | 206,36 cada | — | AST/RC = só Inspeções (s/ base); ATP = lista ATP (s/ base) |
| nov/2026 | Mês | T&M · Notificação · PARE | s/ base | 102,57 · 22 · 22 | — | Notificação/PARE sem meta na norma |
| nov/2026 | Mês — cartões | sem indicador | 786 (parcela CCFV) + 4×Insp. + DDS + T&M | 1452 | — | — |
| nov/2026 | ATP / AST / RC — cartões | Prevista (HSMetaDiária) | 262 + Insp. | 363 cada | — | — |
| nov/2026 | DDS — cartão | Previsto (HSMetaSemanal) | s/ base | 219,86 | — | — |
| nov/2026 | INOVA/ATITUDE (Área limpa) | cartões / medidor | 14 / 12 | 24,64 / 27,81 | 56,8% / 43,2% | = modelo |
| S5 23–29/11 | Semanal (23 pessoas) | CCFV | 82 | 65 | 126,2% | meta 26 → 315,4% |
| S5 | Semanal | DDS · ATP/AST/RC · T&M | s/ base · 82 + Insp. · s/ base | 39 · 65 · 18 | — | — |
| S5 | DDS — cartão | Previsto | s/ base | 36 | — | — |
| 27/11/2026 | Diário (17 coord.) | CCFV · ATP/AST/RC | 13 · 13 + Insp. | 12 · 12 | 108,3% · — | CCFV sem meta diária na norma |
| nov/2026 | PESSOAS — Treinamento | %Treinamento | OK 0 · Vencidos 0 (2 linhas) | — | 100% | OK÷total = 0% |
| — | Gestão de Treinamento (Gerência PC&S) | %Treinamento | OK 203 · Vencidos 0 (208 linhas) | — | 100% | 97,6% |
| — | Férias | %Ferias | não reproduzível (layout da cópia ≠ consulta M) | | | |

Suplementar (bases cobertas): `qualidade/relatorios/reconciliacao-2026-02.md` (fev/2026: DDS 81/204, ATP=AST=RC 68/340, AST R005 61, RC R005 21, CCFV 7/340) e seção 5 do relatório de nov (Notificação jun/2026 5/21 = 23,8%; PARE 11/21 = 52,4%).

**Status da conferência no Desktop:** pendente (roteiro na seção 8 do relatório).

## Histórico (superadas)

| Data | Motivo da superação |
|---|---|
