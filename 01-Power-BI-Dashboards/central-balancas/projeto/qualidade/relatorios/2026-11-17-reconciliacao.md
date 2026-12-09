# Reconciliação BI × planilha — 17/11/2026

**Fonte:** `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` — cópia local de análise, **10/11/2026 08:19:04**. Fonte oficial: SharePoint.

**Semáforo do passo: ATENÇÃO** — a tabela "esperado" está pronta abaixo; o lado BI **não foi lido** (Desktop inacessível daqui). Nenhum número do Power BI foi informado pelo usuário nesta rodada.

`python -I kit-projeto-controle/qualidade/scripts/reconcilia.py ...` gerou relatório **vazio** (config de exemplo: abas `Ativos`/`Itens` inexistentes). Os números abaixo foram calculados direto na planilha com as funções de `nucleo.py`, replicando as regras do modelo: Manutenível = 0 fora, TAG/chave preenchida, `classificar_prazo` com 30 dias e "esta semana" até o domingo ISO.

## Referência 17/11/2026 — tabela "esperado" (preencher a coluna BI no Desktop)

| Data | Grupo | Total | Vencidas | Até 30 dias | Em dia | Sem data | Esta semana | BI (preencher) | Δ |
|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 17/11/2026 | Balanças | **60** | **7** | **1** | **52** | 0 | 0 | | |
| 17/11/2026 | Pesos — Ativo | **326** | **2** | **0** | **324** | 0 | 0 | | |
| 17/11/2026 | Pesos — Ativo + Desativado* | **403** | **66** | **0** | **325** | **12** | 0 | | |

\* contagem direta das abas `PESOS - GERAL` (328 com TAG) + `PESOS DESATIVADOS` (75 com TAG), sem aplicar Manutenível (os desativados não têm a coluna); 63 desativados vencidos e 12 sem data. Conferir como o modelo classifica a aba anexada (colunas normalizadas).

**Balanças por diretoria (17/11):** REDUÇÃO 27 (6 vencidas · 1 até 30 · 20 em dia) · REFINARIA 21 (1 · 0 · 20) · PORTO 8 (0 · 0 · 8) · PAE 4 (0 · 0 · 4).
**Pesos por diretoria (17/11):** PORTO 115 (todos em dia) · REFINARIA 173 (todos em dia) · REDUÇÃO 38 (2 vencidos · 36 em dia).

**Início (Home) com ref. 17/11:** "**9 ativos vencidos**" (7 balanças + 2 pesos); total 386; em dia 376 → **97,4 %**; barra empilhada 9 / 1 / 376.

## Referências anteriores recalculadas sobre a mesma cópia (regressão)

| Data | Balanças (total / venc / até30 / em dia) | Pesos ativos (total / venc / até30 / em dia) | Confronto com o `CLAUDE.md` |
|---|---|---|---|
| 15/10/2026 | 60 / 7 / 0 / 53 | 326 / 0 / 2 / 324 | Divergente: o bloco de 29/10 registra 7 / 0 / 53 e 0 / 59 / 267 para 15/10; a cópia agora dá 0 / 2 / 324 nos pesos. |
| 05/11/2026 | 60 / 7 / 0 / 53 | 326 / 2 / 0 / 324 | **Bate** com a referência vigente de 05/11: balanças 7 · 0 · 53 e pesos 2 · 0 · 324 ("59 vencidos" no bloco de 29/10 era para a data daquele dia). |

⚠️ **Achado de conteúdo:** os 57 pesos que venciam em 31/10 (RETROPORTO) aparecem hoje como **em dia** na cópia de 10/11, e não mais como vencidos. Isso é consistente com a própria referência de 05/11 ("Os 57 pesos que venciam em 31/10 seguem vencidos conforme a planilha") **só se** a planilha tiver sido atualizada entre 05/11 e 10/11 com novas calibrações desses pesos. A cópia de 10/11 não tem as datas antigas para provar. **Usuário:** confirmar se houve calibração desses 57 pesos; se não houve, a planilha pode ter tido as `PRÓX. CALIBRAÇÃO` alteradas indevidamente. Registrar como histórico; **a vigente é a de 17/11 acima**.

## Simulação (mesma cópia, 1 técnico, 7 h seg–sex, 5 h sáb, sem feriados)

| Horizonte (ref. 17/11) | Fim | Ocorr. | HH | Atrasadas (HH) | Capacidade | Saldo | Com atrasadas | Pico | Sem. acima |
|---|---|---:|---:|---|---:|---:|---:|---|---|
| 12 sem. | 08/02/2027 | 52 | 318,5 | 42 (304,5 ≈ 7,6 sem.) | 480 | +161,5 | **−143,0** | 2026-S48: 70 | 4 |
| 52 sem. | 15/11/2027 | 211 | 1.645,0 | 42 (304,5) | 2.080 | +435,0 | +130,5 | 2027-S36: 126 | 19 |

**HH por diretoria:** 12 sem. REDUÇÃO 147 · PORTO 112 · REFINARIA 42 · PAE 17,5; 52 sem. REDUÇÃO 745,5 · PORTO 483 · REFINARIA 294 · PAE 122,5.
**Semanas acima (12 sem.):** 2026-S48 70 · 2026-S53 42 · 2027-S01 63 · 2027-S05 49 (contra 40).
**Conferência:** `[Aviso da Simulação]` vazio — 0 divergências de Diretoria, 0 atividades sem balança, 0 rotas sem peso, 0 tipos desconhecidos, 0 datas inválidas.

### Comparação com a referência vigente de 05/11 (regressão do script)

| Horizonte (ref. 05/11) | Ocorr. | HH | Atrasadas (HH) | Saldo | Com atrasadas | Sem. acima |
|---|---:|---:|---|---:|---:|---:|
| 12 sem. (calculado agora) | 45 | 269,5 | 42 (304,5) | +210,5 | −94,0 | 3 (S48/S53/S01) |
| 12 sem. (CLAUDE.md 05/11) | 45 | 269,5 | **44 (318,5)** | +210,5 | **−108,0** | 3 (S48/S53/S01) |
| 52 sem. (calculado agora) | 209 | 1.624,0 | 42 (304,5) | +456,0 | +151,5 | 19 |
| 52 sem. (CLAUDE.md 05/11) | 209 | 1.624,0 | **44 (318,5)** | +456,0 | **+137,5** | 19 |

Demanda futura, HH e saldo **batem exatamente**; divergem só as atrasadas (2 atividades / 14 HH). O diagnóstico não encontrou atividade com `Próx. Serviço` em 05/11 nem entre 05/11 e 17/11, e não há cópia de 05/11 para comparação célula a célula. Hipótese: a planilha mudou entre a cópia de 05/11 09:49 e a de 10/11 08:19 (duas atividades reagendadas). **Não foi possível provar** — registrar como divergência a conferir, sem afirmar erro do modelo nem do usuário.

## O que depende do usuário

1. Abrir o Desktop, **Atualizar** e preencher a coluna "BI" com os números das tabelas acima (mesma data de referência: escolher 17/11/2026 em `Param_Data_Referencia`).
2. Calcular Δ e classificar: OK (Δ = 0) / EXPLICÁVEL (cópia mais antiga que o SharePoint, fuso UTC, referência diferente) / DIVERGE.
3. Confirmar se as 2 atrasadas a menos em relação a 05/11 vêm de reagendamento na planilha.
4. Ao aprovar, registrar o bloco de 17/11 como vigente (proposta no resumo; **não editei o CLAUDE.md**).
