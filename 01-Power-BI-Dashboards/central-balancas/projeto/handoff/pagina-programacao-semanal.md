# Página "Programação semanal"

Última atualização: 05/12/2026 · Id `a1c0b2a1ad0e5e1a0006` · 20 visuais · Fontes: `CLAUDE.md` (6k, 6m "Dicas das WOs", 6n, 6o, "Referência da Programação semanal", "Correção de 25/11"), `deneb/gerar_pagina.py` (`visuais_programacao`, `grava_indicadores_exportar`), `deneb/construir_programacao.py`, `templates/data-model-tmpl.md` (`Param_Semana`).

Voltar ao [índice](README.md) · Relacionadas: [Horizonte de Atividades](pagina-horizonte-atividades.md) (mesmas ocorrências e regras)

## Quando mudar algo, atualize aqui

| Se mudou... | Atualize |
|---|---|
| Regra de ocorrência/WO | [Horizonte](pagina-horizonte-atividades.md), seção 4 (a regra é a mesma) |
| Colunas da grade ou da exportação | Seções 2 e 3 |
| Indicadores (Hoje, Exportar) | Seção 2 |
| Números de referência | Seção 5 |

---

## 1. Objetivo

Responder **"o que o técnico faz em cada dia desta semana?"**: uma linha por serviço, barra de HH no dia (segunda a sábado), total e capacidade, e **exportação para Excel** da semana. Protótipos aprovados em 25/11/2026: `prototipos/v3-programacao/` e `prototipos/v3-programacao-semana/`.

## 2. Visuais

| Visual | Tipo | O que faz |
|---|---|---|
| Semana ISO (`…6025`) | segmentador nativo com pesquisa, `Param_Semana[Semana]` | Sem seleção = semana de hoje; seleção única por clique (várias com Ctrl); **sem** `strictSingleSelect` (obrigaria uma semana marcada) |
| Hoje (`…6026`) | botão nativo → indicador `a1c0b2a1ad0e5e1a6e03` "Programação: semana de hoje" | Limpa a semana escolhida (indicador só de dados desse segmentador) |
| Visão (`…6021`) | segmentador nativo, `Param_Visao` | Ideal × Planejado (como no Horizonte, mas **não sincroniza** com ele) |
| Diretoria (`…6022`), Área (`…6023`) | segmentadores nativos | Não sincronizam com o Horizonte; REFINARIA (atendimento semanal) aparece |
| Exportar (`…6031`) / Voltar à grade (`…6032`) | botões nativos → indicadores `…6e01` "Programação: tabela para exportar" e `…6e02` "Programação: grade da semana" | Alternam a visibilidade de 5 visuais (grade × instrução + tabela) |
| Texto da exportação (`…6024`) | cartão nativo `[Texto da Exportação]` | O que será exportado: semana, visão, filtros, linhas, HH |
| Grade (`…6030`) | **Deneb** `programacao-semanal.json` | Linhas de 40 px: WO (nº + departamento na 2ª linha, só no Planejado), ativo, área, recurso, descrição, dias; barras por dia; rodapé com total e capacidade; dica rica por linha. Sem seleção (`enableSelection` falso) |
| Instrução (`…6033`) e Tabela para exportar (`…6034`) | caixa de texto e `tableEx` nativos, ocultos até clicar em Exportar | Colunas: WO, Departamento da WO, Número do ativo, Área, Diretoria, Recurso, Descrição, Data, Semana ISO, HH, Origem/situação. Exportar pelo menu "…" › Exportar dados (.xlsx) |

`visualInteractions`: clicar numa linha da tabela **não** filtra a grade, o texto nem os segmentadores (`interacoes_programacao()`).

## 3. Medidas e campos

- Grade: colunas de `Atividade_Ocorrencia` (`Atividade`, `AssetNumber`, `TagAtivo`, `Recurso`, `PeriodicidadeDias`, `Origem`, `WorkOrder`, `StatusWO`, `Data`, `Visao`, `Pessoas`, `DescricaoLegivel`, `Localizacao`, `DepartamentoWO`, `HorarioWO`) e as medidas `[HH da Semana]`, `[Situação da Ocorrência]`, `[Ocorrência Atrasada]`, `[Área da Ocorrência]`, `[Diretoria da Ocorrência]`, `[Descrição da Atividade]`, `[Início da Semana Ativa (Linha)]`, `[Total da Semana (HH)]`, `[Capacidade da Semana Ativa (HH)]`, `[Capacidade do Dia Útil (HH)]`, `[Capacidade do Sábado (HH)]`, `[Atrasadas em Outras Semanas]`, `[HH Atrasado em Outras Semanas]`, `[Semana da Atrasada Mais Antiga]`, `[Próxima Semana com Atividades]`.
- Pasta de medidas `Programação semanal` (24 medidas em 05/12).
- `Param_Semana`: desconectada, uma linha por semana ISO, da atrasada mais antiga (ou 8 semanas antes de hoje) até a última semana de `Atividade_Ocorrencia`.

## 4. Regras de negócio

1. Ocorrências, Ideal × Planejado, WO cancelada, reagendada e atrasada: iguais ao [Horizonte](pagina-horizonte-atividades.md#4-regras-de-negócio).
2. A semana é **independente** do horizonte e do período do Horizonte.
3. **Filtros:** as medidas usam `REMOVEFILTERS` das **27 colunas** de `Atividade_Ocorrencia`, nunca `REMOVEFILTERS(Atividade_Ocorrencia)` (que apagaria também os filtros de Diretoria/Área vindos das dimensões; correção de 25/11). Ao criar coluna nova em `Atividade_Ocorrencia`, inclua-a nesses `REMOVEFILTERS`.
4. **Capacidade da semana** (`Cap`) já desconta feriados e pontes; a capacidade **por dia** (`CapU`, `CapS`) ainda é nominal até o protótipo dos feriados ser aprovado.
5. HH lançado todo na data do serviço (14 HH = 1 pessoa por 2 dias).
6. Departamento da WO é informativo (muda com frequência no eAM).

## 5. Números de referência

**Vigente: eAM de 02/12/2026, ref. 03/12/2026, 1 técnico × 7 h, sábado 0** (`CLAUDE.md` 6n e 6o). Não conferido no Desktop.

| Semana | Ideal (HH) | Planejado (HH) | Capacidade com feriados | Folga Planejado |
|---|---:|---:|---:|---:|
| 2026-S50 | — | 0 | 21 | +21 |
| 2026-S51 | 31,5 | 28,0 | — | — |
| 2026-S52 | 29,0 | 21,0 | 21 | 0 |
| 2026-S53 | — | 29 | 21 | −8 |
| 2027-S06 | — | 29 | 14 | −15 |

Na S52 saem do Planejado (WO cancelada): Z26-BL-006 (22/12), AR-LC04-INST-Z10-001 (24/12), Z26-BL-030/-039/-042 (24/12) e Z26-BL-040 (25/12); ficam as WOs 94076834, 93487028 (reagendada 25 → 21/12), 97773220 e 92675467. `[Feriados da Semana Ativa]` na S52 = "2026-12-24|0|Ponte|Véspera de Natal;2026-12-25|0|Feriado|Natal". Traço (—) = valor não registrado nos arquivos.

Histórico: referência de 25/11 (base 23/11): 12 sem. = 52 ocorrências / 271,5 HH nos dois modos; 2026-S51 31,5, S52 29, S53 29.

## 6. Como testar

1. `Param_Data_Referencia` = 03/12/2026, Visão Planejado, Semana = 2026-S52: 21,0 HH, capacidade 21, folga 0, sem as 6 linhas "a lançar" acima. Ideal: 29,0.
2. S51 = 28,0 (Planejado). S53: capacidade 21, folga −8. 2027-S06: capacidade 14.
3. Filtrar Diretoria PAE: a grade pode ficar vazia e "próxima semana" aponta outra semana (comportamento esperado da correção de 25/11).
4. Exportar → tabela aparece; "… › Exportar dados" gera .xlsx com "Departamento da WO" depois de "WO"; Voltar à grade.
5. Hoje limpa a semana.
6. **Antes de publicar:** clicar em Hoje e salvar (o Desktop guarda a semana marcada).

## 7. Pendências

- Validar no Desktop: 6k (página), 6m (departamento e dicas), 6n (WO cancelada), 6o (feriados).
- Protótipo do rodapé com feriados por dia: `prototipos/rodape-programacao/` (03/12), **sem aprovação registrada**.
- Atualizar no Serviço (Orbit com URL fixa, 27/11).
