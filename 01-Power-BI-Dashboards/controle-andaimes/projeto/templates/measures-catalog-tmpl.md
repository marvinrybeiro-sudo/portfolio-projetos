# Catálogo de Medidas — Controle de Andaimes (EMPRESAX)

> Fase 3 — **catálogo final proposto (v2.3, 05/12/2026)**: regras decididas + Diretoria como corte principal (REFINARIA, PORTO, REDUÇÃO, PAE) e Área (antigo C.C) com o nome exatamente como na fonte. Medidas não mudam de fórmula; o corte vem de `Dim_Area` (Diretoria › Área). Cada medida existe uma única vez (Artigo IV), na tabela `_Medidas`, com descrição `///`. Fórmulas DAX completas em `modelagem/proposta-modelo.md` 7. Números esperados em `qualidade/referencia-validacao.md` (bloco B v2.3). Classificação de cobrança (`Fato_Cobranca[Classificacao]`) e TAG (`Dim_Asset`) usam as mesmas medidas, sem medida nova. Versão anterior em `_backup/2026-12-03-regras-decididas/templates/`.

## Medidas do projeto

| Pasta | Medida | Regra (português) | Unidade | Equivale no BI atual | Out/26 total (referência) | Status |
|---|---|---|---|---|---:|---|
| 1 Valor | Valor (R$) | soma de VALOR, com SPOT e HH, depois das correções | R$ | "Valor Total" (sem SPOT e só REFINARIA) | 451.421,55 | decidida |
| 1 Valor | Valor M-1 (R$) | Valor do mês de FECHAMENTO anterior (`DATEADD −1 MONTH`) | R$ | — | 450.248,01 | decidida |
| 1 Valor | Variação M-1 (%) | (Valor − Valor M-1) ÷ Valor M-1; vazio se faltar um dos meses | % | — | +0,3 % | decidida |
| 1 Valor | Média Mensal do Ano (R$) | média dos meses com valor, de janeiro até o mês do contexto | R$ | — | 507.549,69 | decidida |
| 1 Valor | Valor SPOT (R$) | Valor do grupo SPOT | R$ | — (SPOT ficava fora) | 0,00 | decidida |
| 2 Quantidade | Andaimes | linhas exceto SPOT (1 linha = 1 andaime de um asset no mês) | andaimes | "Total de Andaimes" | 745 | decidida |
| 2 Quantidade | Assets Distintos | TAG distintas, exceto SPOT e "(SEM TAG)" | assets | — | 510 | decidida |
| 3 Metragem | ml Físico | METRAGEM sem SPOT e HH | ml | "Total de ml" (incluía HH) | 40.531,89 | SPOT decidido; HH A CONFIRMAR (P3) |
| 3 Metragem | ml Montado no Mês | HORA NORMAL + HORA EXTRA + NOTURNO + AJUSTE | ml | — | 12.748,89 | decidida |
| 3 Metragem | ml Desmontado | DESMONTAGEM (só Redução) | ml | — | 115,74 | decidida |
| 3 Metragem | ml em Permanência | RECOBRANÇA + FIXO | ml | — | 27.667,26 | decidida |
| 4 Permanência | Custo de Permanência (R$) | Valor dos grupos com Permanência = sim (RECOBRANÇA + FIXO) | R$ | barras RECOBRANÇA + FIXO | 218.537,83 | FIXO A CONFIRMAR (P1) |
| 4 Permanência | % Custo de Permanência | Custo de Permanência ÷ Valor de todos os grupos (com SPOT) | % | — | 48,4 % | idem |
| 4 Permanência | Idade em Permanência (meses) | maior idade (meses completos de DATA INICIO ao dia 20 do mês de FECHAMENTO) | meses | — | — | decidida |
| 4 Permanência | Idade Média em Permanência (meses) | média da idade das linhas em permanência | meses | — | — | decidida |
| 4 Permanência | Meses Recobrados | meses de FECHAMENTO distintos com cobrança de permanência (por TAG) | meses | — | — | decidida |
| 4 Permanência | Data de Início em Permanência | menor DATA INICIO das linhas em permanência (por TAG) | data | — | — | decidida |
| 4 Permanência | Assets em Permanência | Assets Distintos com cobrança de permanência | assets | — | — | decidida |
| 9 Conferência | Efeito das Correções (R$) | Σ (valor corrigido − original) das linhas corrigidas | R$ | — | set/26: −106.580,17 | decidida |
| 9 Conferência | Status da Correção | por linha de `Correcoes`: "Aplicada" se casou 1 linha da fonte | texto | — | C001/C002 Aplicada | decidida |
| 9 Conferência | Valor sem Filtros (R$) | Valor com `REMOVEFILTERS()` | R$ | — | — | decidida |
| 9 Conferência | Aviso | texto: solicitante fora do de/para, área a confirmar, área nova fora da DeParaArea, grupo desconhecido, correção não aplicada; vazio quando ok | texto | — | — | decidida |

Formatos: R$ `"R$" #,0.00`; ml `#,0.0`; % `0.0%`; meses `#,0`.

Não propostas (Artigo VIII): meta de faturamento (não existe nas fontes), custo evitado, produtividade, andaimes montados hoje (sem status de desmontagem).

## Regras e limitações

- Filtros de dimensão dentro de `CALCULATE` com `KEEPFILTERS`; o % de permanência tira só o filtro de `Dim_GrupoCobranca` do denominador (`REMOVEFILTERS` de dimensão, não da fato).
- `Andaimes` conta linhas cobradas: o mesmo andaime físico aparece em vários meses (recobrança/fixo); HH conta como linha.
- `Assets Distintos` não soma entre meses/diretorias/áreas (contagem distinta).
- Out/26 por diretoria (Valor / Andaimes / Assets): REFINARIA 340.891,10 / 561 / 396 · PORTO 65.897,95 / 123 / 69 · REDUÇÃO 44.632,50 / 61 / 45 · PAE 0,00 / 0 / 0.
- Medida constante em lista multiplica linhas: guardar com `[Valor (R$)]` quando usada em tabela por TAG.
- Histórico 2023–2025 (`Grupo = HISTÓRICO`) entra em Valor, Andaimes e ml Físico; fica fora de permanência e idade (tipo não confiável).

## Validação manual

Referência vigente: `qualidade/referencia-validacao.md`, bloco B v2.3 (05/12/2026). Roteiro em `modelagem/proposta-modelo.md` 12.
