# Gerenciamento da Rotina — Resumo executivo da documentação

> Levantamento feito em 02/12/2026 só por leitura do projeto PBIP (nenhum arquivo do Power BI foi alterado). Documento interno — contém endereços SharePoint e nomes do cadastro: **não publicar fora da EMPRESAX**.

## O que é o painel

Para cada **responsável** (27 pessoas: 20 Coordenadores, 5 Planejadores Contratada-C, 2 Analistas — Refinaria, Redução, Porto), o painel conta os registros de rotina feitos no período e compara com uma **meta por pessoa** (por dia, semana ou mês), **descontando os dias justificados**. Resultado: realizado × meta, % de aderência e ícone OK / JUSTIFICADO / PENDENTE.

| Tema | Indicadores | Meta por pessoa (tabela `dIndicador`) |
|---|---|---|
| HS (Saúde e Segurança) | DDS, ATP, AST, Risco Crítico, CCFV, Notificação de Perigo, PARE | ATP/AST/RC/CCFV 1/dia · 5/sem · 20/mês; DDS 3/sem · 12/mês; Notificação e PARE 1/mês |
| Produtividade | Tempos e Movimentos | 1/sem · 4/mês |
| Pessoas | Inova/Atitude, Treinamento, Férias | Inova 2/mês; Treinamento e Férias = acompanhamento |

## Documentos

| # | Arquivo | Conteúdo |
|---|---|---|
| 01 | [01-regras-de-negocio.md](01-regras-de-negocio.md) | 51 regras (RN01–RN51), 72 medidas, relacionamentos, 25 dúvidas (D01–D25) |
| 02 | [02-mapa-fontes-de-dados.md](02-mapa-fontes-de-dados.md) | 20 fontes (F01–F20), linhagem, diagrama, riscos de atualização (R1–R16) |
| 03 | [03-melhorias-modelo.md](03-melhorias-modelo.md) | 32 melhorias do modelo/DAX (M01–M32) |
| 04 | [04-melhorias-relatorio.md](04-melhorias-relatorio.md) | Inventário das 17 páginas e 20+ melhorias do relatório (V01…) |
| 05 | [05-briefing-copilot.md](05-briefing-copilot.md) | Prompt para o Copilot da empresa: glossário e perguntas que só o negócio responde |
| 06 | [06-contexto-corporativo.md](06-contexto-corporativo.md) | Resposta do Copilot + procedimento R005: glossário, matriz oficial × painel, dúvidas resolvidas e abertas |
| 07 | [07-otimizacao-consultas.md](07-otimizacao-consultas.md) | Otimização das consultas Power Query aplicada no PBIP (12 arquivos): antes/depois, riscos, como conferir e reverter |

## Fontes de dados (resumo)

| Site SharePoint | O que vem de lá |
|---|---|
| TIMEPLAN | Listas ATP, DDS, Inspeção de Atividades, Produtividade (T&M); Excel de Férias, Justificativas (`Gerenciamento da Rotina.xlsx`), Treinamento |
| SITEPLANEJAMENTO | Excel CCFV (`*safetyincidentselfreport*`), Excel Inova EmpresaX |
| SITESEGURANCA | Excel do Forms "Notificação de Perigo e PARE" |
| Digitado dentro do modelo | Cadastro de responsáveis, metas por indicador, de-para de aprovadores ATP, feriados 2026 |

## Achados críticos (número errado ou quebra iminente)

| Prioridade | Achado | Ref. |
|---|---|---|
| 🔴 1 | **ATP, AST e Risco Crítico têm a mesma fórmula** (Inspeções + CCFV); a lista ATP não é contada; o total geral conta Inspeções 4× e CCFV 3×. *Conferido no arquivo.* A R005 confirma que são **3 entregas distintas** (1/dia cada). | D02 · M17/M18 · doc 06 |
| 🔴 1b | **Meta de CCFV diverge da norma:** R005 = 2/semana; painel = 1/dia, 5/semana, 20/mês. | D04 · doc 06 |
| 🔴 2 | **Velocímetros AST e ATP do painel HS filtrados em "RISCO CRÍTICO"**. *Conferido no arquivo.* | V01 · D11 |
| 🔴 3 | **Ano 2026 cravado** em 9 consultas, feriados, calendário e nas 365 colunas da planilha de justificativas → para de atualizar em jan/2027. | D17 · M23/M24 · R |
| 🔴 4 | **Feriado conta como dia útil** (`DiaUtil` usa OU): 262 dias úteis em vez de 249. *Conferido no arquivo.* | D01 · M19 |
| 🟠 5 | Metas incoerentes: duas metas mensais diferentes, meta diária conta fins de semana, denominador mensal errado com vários meses. | D03/D04 · M20 |
| 🟠 6 | Sinal da variação invertido entre cadências; ícones com precedência diferente; % Treinamento = OK ÷ Vencidos. | D06/D08/D09 · M03/M04/M21 |
| 🟠 7 | CCFV e Férias com erro na última avaliação no Desktop; arquivos escolhidos por posição (`{0}`). | R · D18 |
| 🟠 8 | Páginas Diário e Semanal inalcançáveis; 11 botões para páginas inexistentes; 48 links para "Meu workspace". | V02/V03/V07 |
| 🟡 9 | Exclusões de pessoas por nome, diferentes em cada página (soma das páginas ≠ Mês). | D12/D13 |
| 🟡 10 | Desempenho: SharePoint.Files varre sites inteiros (TIMEPLAN 3×), ~200 consultas DAX, 78 segmentadores, data/hora automática ligada. | R · V08–V10 · M06 |

## Próximos passos sugeridos

1. **Levar as 10 perguntas do doc 06 ao dono do processo** (R005: responsável Caio Andrade, aprovadora Celina Arruda) — a norma resolveu metas e a distinção ATP/AST/RC; dia útil, semana, justificativa, pesos e histórico continuam abertos.
2. **Tirar a linha de base** antes de mexer em número: exportar as matrizes das páginas Mês, Semanal e Diário com data de referência fixa.
3. **Corrigir os 🔴** (1 → 4) com teste em `qualidade/regras/` e conferência antes/depois.
4. **Ano parametrizado** e cadastro de responsáveis/metas em planilha no SharePoint (sai do código).
5. Limpeza (medidas/tabelas sem uso, data/hora automática, páginas e botões quebrados) e depois o redesenho com protótipo aprovado.
