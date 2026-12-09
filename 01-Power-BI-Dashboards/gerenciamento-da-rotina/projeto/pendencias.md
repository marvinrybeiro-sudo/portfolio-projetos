# Pendências — Gerenciamento da Rotina (v2)

> Uma linha por pendência, **com dono e data**. Concluída: mova para a seção "Concluídas" com a data (não apague). O `CLAUDE.md` só aponta para este arquivo.

## Abertas

| # | Pendência | Dono | Desde | Bloqueia | Estado |
|---|---|---|---|---|---|
| 1 | Confirmação formal das decisões D-1 a D-7 do brief pelo responsável e pela aprovadora da R005 | usuário → dono do processo | 06/12/2026 | publicação | aberta |
| 2 | Qual meta valia antes de 30/03/2026 e destino da planilha `Rotina PMO Contratos.xlsx` (CCFV 5/sem, Inova 3/mês) | usuário → dono do processo | 06/12/2026 | histórico jan–mar | aberta |
| 3 | Pedir ao dono do app de Inspeção o campo "tipo de inspeção" (ATP/AST/RC) | usuário → dono do app | 06/12/2026 | fim da regra de transição D-2 | aberta |
| 4 | Status do Inova que conta e se participante também conta | usuário → dono do processo | 06/12/2026 | — | aberta |
| 5 | Exportar listas ATP, Produtividade (T&M) e Notificação/PARE do ano inteiro; reexportar DDS e Inspeção | usuário | 06/12/2026 | reconciliação (etapa 6) | aberta |
| 6 | Matrícula que falta no cadastro; conferir Organograma × cadastro atual (17 × 20 coordenadores) | usuário | 06/12/2026 | etapa 2 (dPessoa) | aberta |
| 7 | Em qual reunião a tela é projetada; prazo; dono no Power BI Service; tempo de carga aceitável | usuário | 06/12/2026 | etapa 7 | aberta |
| 8 | Confirmar com a TI a política de visuais do AppSource (Deneb) e a licença | usuário → TI | 06/12/2026 | etapa 7 / ADR de visuais | aberta |
| 9 | Subir ao SharePoint as tabelas de configuração (pessoas, metas, feriados, motivos) quando o modelo estiver pronto | usuário | 06/12/2026 | publicação | aberta |
| 10 | Aprovar a proposta em `qualidade/referencia-validacao.md` (agora com o bloco do modelo novo RotinaV2) | usuário | 02/12/2026 | etapa 6 | aberta |
| 11 | Preencher os parâmetros `Pasta_Justificativa`, `Pasta_Treinamento`, `Pasta_CCFV`, `Pasta_Inova`, `Pasta_NotifPare` (caminho da pasta no site) e confirmar `Pasta_Config` | usuário | 06/12/2026 | primeira atualização do RotinaV2 | aberta |
| 12 | Premissas P1–P8 de `decisoes/data-model.md` (cota por dia útil, corte na data de referência, ATP creditada ao Aprovador, vínculo por matrícula, de-para de motivos com FIM_SEMANA = NÃO recomendado, DataEntrada real, Função do Prates, feriados "a confirmar") | usuário → dono do processo | 06/12/2026 | validação dos números | aberta |
| 13 | Revisar `config/` antes de subir: Pessoas (coluna Conferir, 5 só do painel antigo, Osvaldo sem matrícula), AliasATP (3 aprovadores fora do cadastro), Motivos › DePara (68 textos), Feriados (4 "A confirmar": 29/06, 28/07, 08/09, 08/12) | usuário | 06/12/2026 | publicação | aberta |
| 14 | Fórmula de "Férias em dia" (K5): R005 diz 100% anual, sem fórmula — recomendação: pessoas sem período aquisitivo vencido ÷ participantes, na foto mensal | usuário → dono do processo | 06/12/2026 | medida K5 / gate Fase 3 | aberta |
| 15 | CCFV vem em `.xls`: pedir export `.xlsx` (evita driver ACE / gateway no Serviço) | usuário | 06/12/2026 | atualização no Serviço | aberta |

## Validar no Desktop

| # | O que conferir | Etapa | Roteiro |
|---|---|---|---|
| 1 | PBIP antigo com consultas otimizadas (doc 07), se continuar em uso até a v2 | — | `documentacao/07-otimizacao-consultas.md` |
| 2 | Abrir `RotinaV2/Rotina.pbip` (Desktop recém-aberto, sem outro projeto): abre sem erro de TMDL; 13 tabelas, 21 medidas, 14 relações; data/hora automática desligada | 2 | `decisoes/data-model.md` |
| 3 | Transformar dados › Parâmetros: preencher os `Pasta_*`; níveis de privacidade Organizacional nos 3 sites; atualizar — erro `ColunasObrigatorias`/`Pasta_*` deve dizer o que falta | 2 | `decisoes/data-model.md` › Contrato |
| 4 | Conferir datas das listas SharePoint (UTC × local) em 2–3 registros feitos à noite | 2 | `decisoes/data-model.md` › Riscos |
| 5 | Escolher a data em `Param_Data_Referencia` (28/02, 30/11/2026) e comparar Realizado, Meta Descontada, Aderência e Status com o bloco v2 de `qualidade/referencia-validacao.md`; depois limpar a seleção e salvar | 3 | `decisoes/measures-catalog.md` › Validação |
| 6 | Medida `[Aviso]` vazia (ou só com casos conhecidos) após subir `config/` revisada | 3 | `decisoes/measures-catalog.md` |

## Concluídas

| # | Pendência | Concluída em | Resultado |
|---|---|---|---|
| 0 | Aprovar o `dashboard-brief` (regra de construção) | 06/12/2026 | usuário aceitou as recomendações D-1…D-8 |
