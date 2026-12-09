# Glossário

Última atualização: 05/12/2026 · Voltar ao [índice](README.md)

## Ativos e cadastro

- **Balança:** ativo pesado/calibrado; no cadastro, aba `BALANÇAS - GERAL`. Código eAM começa com `SCAL-`.
- **Peso (peso-padrão):** massa de referência usada para calibrar balanças; aba `PESOS - GERAL` (ativos) e `PESOS DESATIVADOS`.
- **TAG:** nome do ativo na planilha (ex.: TAG do procedimento da balança, "B-17"). Na pasta de certificados, a coluna `TAGs` traz o Asset Number da balança ou a TAG da rota.
- **Asset Number:** identificador do ativo no eAM. Para a balança vira `Tag_eAM` no modelo; para o peso, desde 28/10/2026, é a própria `Tag`.
- **Parent Asset:** pai do peso no eAM. Igual ao Asset Number de uma balança = peso vinculado. Igual a um **prédio** = peso compartilhado de propósito.
- **Peso compartilhado:** usado por mais de uma balança; aparece sob cada balança citada em OBSERVAÇÕES e conta uma vez.
- **Pesos não vinculados:** sem Parent Asset e sem balança nas observações (hoje os 13 de LINGOTAMENTO).
- **Rota (Asset Route, `AR-...`):** grupo de pesos calibrados juntos; é uma atividade no eAM. "Rota" é sempre dos pesos, nunca da balança.
- **Manutenível:** coluna da planilha; 0 tira o ativo do BI inteiro; vazio = 1.
- **ChaveAtivo:** chave técnica do modelo (`B-n` balança, `P-n` peso), gerada a cada atualização; liga hierarquia, fatos, busca e certificados.
- **Diretoria / Área:** REDUÇÃO, REFINARIA, PORTO, PAE e suas áreas (aba `ÁREAS E DIRETORIAS`).
- **Área virtual REFINARIA:** linha reservada para o atendimento semanal (sem balança nem peso); só aparece no Horizonte e na Programação.

## Prazos (Visão Operacional, Início, Certificados)

- **ÚLT. CALIBRAÇÃO / PRÓX. CALIBRAÇÃO:** datas digitadas na planilha. A planilha não guarda histórico: a data é sobrescrita a cada calibração.
- **PERIOD.:** periodicidade da calibração na planilha, em dias.
- **Data de referência:** o "hoje" dos cálculos (`[Data de Referência]`); escolhível em `Param_Data_Referencia` para reproduzir um dia.
- **Vencida / Até 30 dias / Em dia / Sem data:** faixas da situação do prazo. Nos Certificados: Vencido / Vence em breve / Em dia.
- **Esta semana:** vence até o domingo da semana da referência.

## Planejamento (Horizonte e Programação)

- **eAM:** sistema de manutenção (ativos, atividades, WOs).
- **Orbit (RelatoriosEAM):** site do SharePoint onde o eAM publica relatórios em Excel.
- **Quasar:** relatório de atividades do eAM (`quasar_atividades_contratada_c_cs_calib.xlsx`), filtrado por recurso.
- **CS-CALIB:** recurso (equipe técnica de calibração) das atividades.
- **Atividade:** serviço recorrente do eAM (código `Y1Z...`), por balança, rota ou atendimento semanal (`BLDG`); 95 em 23/11/2026.
- **Activity Routing:** relatório com operação e departamento atribuído das atividades.
- **WO (Work Order):** ordem de trabalho do eAM. Status: Released (aberta), Cancelled, Complete/Closed (concluída; ainda inexistente nos dados).
- **Sched (Scheduled Start Date):** data programada da WO.
- **Pm Suggested Start Date:** data da grade sugerida pelo eAM para a WO; usada para a WO cancelada.
- **Cycle Id / ciclo extra:** número do ciclo da WO; ciclo extra = WO de um ciclo seguinte já liberada.
- **Grade:** datas `último serviço + k × intervalo` de cada atividade.
- **Ideal:** a grade pura. **Planejado:** WOs lançadas + "a lançar".
- **A lançar:** data da grade depois da cobertura das WOs, ainda sem WO no eAM.
- **Cobertura de WO:** parte da grade já coberta por WO (`[Cobertura de WO]` = HH lançado ÷ HH da grade, no máximo 1).
- **WO reagendada:** WO aberta cuja data não cai numa data da grade.
- **Atrasada:** WO aberta ou 1ª data da grade antes da data de referência.
- **Último serviço estimado:** Próxima Execução − Intervalo, enquanto a Quasar não trouxer a data real.
- **HH (homem-hora):** horas de trabalho; 14 HH com 1 pessoa = 1 pessoa por 2 dias, lançado todo na data do serviço.
- **Capacidade:** técnicos × horas por dia × fator do dia; padrão 35 HH/semana (1 técnico, 7 h seg–sex, sábado 0).
- **Folga:** capacidade − demanda (negativa = acima da capacidade).
- **Horizonte:** número de semanas a partir da referência (1 a 52, padrão 12). **Período:** intervalo de datas que substitui o horizonte (só futuro).
- **Semana ISO:** semana de segunda a domingo, numerada pela ISO 8601 (ex.: 2026-S52; um ano pode ter S53).
- **Feriado / Ponte:** dia sem expediente (`Dim_Feriado`); ponte = "Compensação" no calendário EMPRESAX. **Fator de capacidade:** 0 (sem expediente) ou 0,5 (meio expediente).
- **Atendimento semanal:** atividade administrativa/laudos no prédio (BLDG), 7 HH por semana.
- **Balanceamento v6:** plano que distribuiu as atividades em 35 HH/semana, carregado no eAM (começa em 14/12/2026).

## Certificados

- **Certificado / Relatório / Laudo de verificação:** tipos de documento aceitos (coluna `TipoDocumento`); emissor Contratada-C do Brasil.
- **Último certificado:** maior `DataCalibracao` do ativo.
- **Unidade:** linha da lista de certificados: a balança ou a rota (um certificado vale para a rota inteira).
- **Pendente de arquivar:** último PDF mais antigo que a ÚLT. CALIBRAÇÃO da planilha (calibração lançada, certificado não arquivado).
- **Arquivos para completar:** PDFs sem TAGs ou sem data.
- **TAGs fora do cadastro:** TAG de certificado sem ativo manutenível correspondente.
- **Validade auxiliar:** data-base + frequência; informação de conferência, fora da página.

## Ferramentas

- **Power BI Desktop / Serviço / App:** editor local / nuvem / pacote publicado para os leitores.
- **PBIP:** formato de projeto do Power BI em pastas e texto (versionável). **PBIR:** formato JSON do relatório dentro do PBIP. **TMDL:** formato texto do modelo semântico.
- **Power Query (M):** linguagem das consultas de carga. **DAX:** linguagem das medidas e tabelas calculadas.
- **Import:** modo em que os dados são copiados para o modelo na atualização.
- **Deneb:** visual do AppSource que desenha specs **Vega**/Vega-Lite (gramática de gráficos em JSON) com os dados do modelo.
- **Spec:** arquivo JSON de um visual Deneb (`deneb/*.json`). **Construtor:** script que escreve uma spec. **Gerador:** `deneb/gerar_pagina.py`, que grava as páginas no PBIR.
- **Filtro cruzado:** clique num visual que filtra os outros. **Indicador (bookmark):** estado salvo da página (ex.: "Estado Inicial", botões Hoje/Exportar).
- **Segmentador (slicer):** filtro nativo na página. **Tabela desconectada / parâmetro:** tabela sem relacionamento lida por medidas.
- **Réplica:** script Python que calcula fora do Power BI os números esperados.
- **`ColunasObrigatorias`:** erro proposital que para a atualização quando falta uma coluna essencial.
- **Claude Code / agente / squad:** assistente de IA usado pelo dono; agentes especialistas em `.claude/agents/`; squad = grupo de agentes com líder e revisor.
- **Dataload:** ferramenta de lançamento em massa no eAM (fora do relatório).
