# Balanceamento da Calibração de Balanças e Rotas de Pesos

> ▶ **Demo interativa (dados fictícios):** [abrir no navegador](https://marvinrybeiro-sudo.github.io/portfolio-projetos/01-Power-BI-Dashboards/central-balancas/projeto/balanceamento/auditoria_eam/grafico_horizonte_v6.html?apresentacao) · [todos os cases](https://marvinrybeiro-sudo.github.io/portfolio-projetos/)

> Estudo de cenários e plano mestre de 52 semanas que redistribui 95 atividades de calibração (59 balanças, 35 rotas de pesos e 1 rota semanal) para que nenhuma semana passe de 35 HH, respeitando o dia ideal, a precedência metrológica e a validade dos certificados.

- **Pasta original:** kit-brainstorm-2026-11-11 + PROJETO_BALANCEAMENTO_CALIBRACAO-v6 (agrupados: são etapas do mesmo trabalho)
- **Categoria:** 05-Planilhas-e-Processos
- **Período:** kit de brainstorm preparado em 11/11/2026 (situação de referência em 06/11/2026); pacote v6 de 17 e 18/11/2026; go-live do plano em **14/12/2026**, com horizonte até 12/12/2027.
- **Status:** concluído na etapa de planejamento (v6 com indicadores auditados). A carga no eAM depende de validação operacional e metrológica.

## Problema de negócio
Um único técnico (7 HH/dia, 35 HH/semana) precisa calibrar balanças e certificar os pesos-padrão. Isso tem várias restrições: periodicidades de 84, 168 e 336 dias, dias de parada fixos, dia ideal da semana, paridade de semana ISO, a rota de pesos tem que vir antes da balança vinculada (janela de 336 dias), certificado válido por 730 dias, e muitas atividades já estavam vencidas. As datas que existiam no eAM geravam semanas sobrecarregadas e atrasos.

## Solução
1. **Exploração de cenários (kit de brainstorm, 11/11):** comparação de 7 cenários. v5/A e v5b/B preservam as datas existentes; A0 usa as datas sem espalhamento; C, C2, C3 e C4 começam do zero (compactar, espalhar, otimizar ciclos recorrentes e teto rígido de 39 HH). Foi feito um recálculo com regra comum (recorrência rígida, divisão das atividades de 14 HH em campo e relatório), uma verificação independente da v5 e uma **auditoria de integridade** que achou C3 e C4 idênticos e um painel do "Simulador C4" com o rótulo C2. Inclui um briefing estruturado para continuar a análise com IA.
2. **Plano final v6 (17/11), recalculado sobre a base `v3 NOVAFOLHA`:**
   - `CONTROLE_DINAMICO_CALIBRACAO-v6.xlsx`: simulador pré-carga. O usuário lança as calibrações reais (colunas J e K) e escolhe o modo ("Manter Balanceado", "Seguir Data Real (+Period.)" ou "Alinhar Dia Ideal"). As datas são recalculadas e a planilha mostra um Gantt dinâmico de 366 dias, um painel de 52 semanas e um **Radar Automático de Pontos de Atenção**.
   - `CARGA_SISTEMA_LAST_SERVICE-v6.xlsx`: planilha enxuta de carga do *Last Service* no eAM, com as datas originais ao lado das sugeridas e o gap em dias.
   - `PLANILHAGANT_ATUALIZADA-v6.xlsx`: Gantt mestre balanceado, gráfico de horizonte e análise de gap das 59 balanças.
   - `COMPARATIVO_3_MARCOS_BALANCAS-v6.xlsx`: rastreabilidade de 1ª Base (TESTEATV), Base v2, Base v3 e v6.
   - `MANUAL_PROJETO_CALIBRACAO_v6.md` e um gráfico PNG de carga e gaps.

## Tecnologias e ferramentas
Excel avançado (simulador dinâmico, Gantt por fórmulas, painéis) · Python/IA para gerar cenários e auditar (CSVs de cenário citados no kit) · Oracle eAM (Last Service, PM) · semanas ISO e restrições de calendário · Markdown

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  E[eAM: datas atuais<br/>balanças + rotas de pesos] --> B[Base v3 NOVAFOLHA<br/>94 rotas + 1 semanal]
  B --> K[Kit brainstorm<br/>7 cenários + auditoria]
  K --> V6[Balanceamento v6<br/>≤ 35 HH/sem]
  V6 --> SIM[CONTROLE_DINAMICO<br/>pré-carga + radar]
  V6 --> G[Gantt 52 semanas]
  SIM --> CARGA[CARGA_SISTEMA_LAST_SERVICE]
  CARGA --> CAD[Planilha de Cadastro ATIVIDADE e PM<br/>CRIAR PM - ROTA]
  CAD --> EAM[(eAM)]
```

## Estrutura dos arquivos
- `projeto/kit-brainstorm-2026-11-11/00-leia-me.md`: contexto, premissas, cenários e alertas de integridade.
- `projeto/kit-brainstorm-2026-11-11/01-briefing-para-ia.md`: briefing para continuar a análise com IA.
- `projeto/kit-brainstorm-2026-11-11/02-dados-balanceamento.xlsx`: premissas, resumo original, recálculo comum, verificação da v5, cargas de 52 semanas e de 3 ciclos, dias críticos, uma aba por cenário e a auditoria de C3 e C4.
- `projeto/PROJETO_BALANCEAMENTO_CALIBRACAO-v6/.../01_Planilhas_Finais/`: os 4 entregáveis finais da v6.
- `projeto/PROJETO_BALANCEAMENTO_CALIBRACAO-v6/.../02_Bases_Dados/v3 NOVAFOLHA DE DADOS ATV.xlsx`: base de entrada.
- `projeto/PROJETO_BALANCEAMENTO_CALIBRACAO-v6/.../03_Visualizacao_e_Manual/`: manual e gráfico de 52 semanas.
- `projeto/dados-ficticios/gerar_dados_ficticios.py`: gera todas as planilhas fictícias (v6 e kit).

## Resultados e impacto (somente o que está documentado no manual v6)
- **0 semanas acima de 35 HH** no horizonte de 52 semanas. 50 das 52 semanas ficam entre 28,0 e 31,5 HH, e só S12 e S18 chegam a 35,0 HH.
- Média de **29,86 HH/semana** (85,3% de ocupação), com desvio-padrão de 1,79 HH, num total de 1.552,5 HH no ano.
- **0 violações** de dia útil, dia ideal ou paridade de semana ISO, e **0 violações** de precedência entre rota de pesos e balança (janela de 336 dias).
- Balanças: 42 antecipadas (71,2%, média de -99,8 dias), 17 postergadas (28,8%, média de +45,6 dias, máximo de +108). A média geral é de -57,9 dias.
- No kit, a auditoria encontrou inconsistências entre cenários (C3 e C4 idênticos, rótulo trocado no simulador e métricas de metodologias diferentes) e as documentou antes de qualquer decisão.

## Habilidades demonstradas
- Planejamento e programação de manutenção (nivelamento de capacidade, HH, periodicidade)
- Modelagem de restrições (dia ideal, semana ISO, precedência, validade de certificado)
- Análise de cenários e auditoria independente de resultados (rigor metodológico)
- Construção de simulador dinâmico e Gantt em Excel
- Preparação de carga de dados mestres no eAM (Last Service)
- Documentação técnica e uso responsável de IA (briefing, premissas explícitas, confidencialidade)

## Como apresentar em entrevista (STAR)
- **Situação:** 95 atividades de calibração de balanças e certificação de pesos, executadas por um único técnico, tinham datas desbalanceadas no eAM, com semanas sobrecarregadas e atividades vencidas.
- **Tarefa:** propor um plano de 52 semanas que respeitasse 35 HH/semana e as regras metrológicas e operacionais, pronto para carregar no sistema.
- **Ação:** comparei 7 cenários, auditei as inconsistências entre eles, recalculei o plano v6 sobre a base atualizada e entreguei um simulador pré-carga com radar de alertas, o Gantt mestre, a planilha de carga do Last Service e um manual.
- **Resultado:** o plano v6 tem 0 semanas acima de 35 HH, média de 29,86 HH/semana (85,3% de ocupação), 0 violações de dia ideal e de precedência, e 42 de 59 balanças antecipadas (média de -99,8 dias).

## Sobre os dados deste repositório
Todas as planilhas do pacote v6 (`v3 NOVAFOLHA DE DADOS ATV.xlsx`, `CONTROLE_DINAMICO_CALIBRACAO-v6.xlsx`, `CARGA_SISTEMA_LAST_SERVICE-v6.xlsx`, `PLANILHAGANT_ATUALIZADA-v6.xlsx`, `COMPARATIVO_3_MARCOS_BALANCAS-v6.xlsx`) e do kit (`02-dados-balanceamento.xlsx`) são **fictícias**, geradas por `projeto/dados-ficticios/gerar_dados_ficticios.py` (semente fixa), com as mesmas abas e colunas: 59 balanças `EQ-xxx-BAL-01`, 35 rotas de pesos `AR-PESO-xxx` e a rota semanal `ROTA-CALIB-SEM-001`, diretorias `DIRETORIA A–D`. As regras são as mesmas (1 técnico, 7 HH/dia, 35 HH/semana, recorrência no mesmo dia da semana, 14 HH = campo + relatório, rota de pesos antes da balança); o balanceamento é refeito por um algoritmo guloso simples, que também chega a 0 semanas acima de 35 HH. **Os indicadores citados neste README e no manual (29,86 HH/semana, 42 balanças antecipadas etc.) são do projeto real**; os dados fictícios reproduzem a estrutura, não esses números. O gráfico PNG original não foi publicado; os CSVs de cenário citados no kit nunca fizeram parte desta pasta.

Os binários originais (.pbix, .msapp, .pptx, .xlsb e as planilhas reais) **não foram publicados**. Nomes de pessoas, matrículas, e-mails, TAGs/Asset Numbers, códigos internos, valores e endereços internos foram substituídos por equivalentes fictícios (empresa = EmpresaX).
