# Aprovação de Hora Extra de Contratadas (diagnóstico e correção de fluxo)
> Diagnóstico de incidente e correção do fluxo de aprovação de hora extra de contratadas da EMPRESAX (Forms → SharePoint → Power Automate em três etapas), que explicou por que contratadas aprovadas não recebiam o e-mail final e entregou um pacote corrigido, listas de cadastro higienizadas e a proposta de um fluxo único.

- **Pasta original:** Downloads\FluxoHoraExtra
- **Categoria:** 03-Automacao-Power-Automate
- **Período:** relatório de incidente de 23/11/2026; pacotes Rev2, apresentações e handoff de 24/11/2026
- **Status:** em andamento. Diagnóstico concluído; pacote `Rev2_Otimizado` gerado e validado offline (0 ERRO, 5 AVISO, 3 INFO); parte das correções (ramo `REENVIAR EMAIL`, troca de aprovador) já foi feita à mão pelo usuário no portal; casos individuais ainda a destravar; fluxo único em brief e arquitetura (rascunho, não aprovado) (`HANDOFF-Continuacao-Outra-IA.md`, `saida/brief-fluxo-unico.md`).

## Problema de negócio
As solicitações de hora extra das contratadas entram por um Microsoft Forms, viram itens de uma lista do SharePoint e passam por três aprovações (Gerente Jr → Gerente Sr → Coordenação PC&S). Depois das três aprovações, algumas contratadas não recebiam o e-mail de confirmação, e ninguém era avisado. Sem esse e-mail, a contratada não sabe que pode executar a hora extra, e o controle passa a depender de aprovações "forçadas" editadas à mão na lista.

## Solução
Trabalho feito com o framework agêntico de Power Automate (agentes de diagnóstico e qualidade, linter e ferramentas offline em Python):
1. **Diagnóstico de dois fluxos e dos dados**, cruzando as definições JSON, a exportação da lista principal (cerca de 1 mil solicitações), os cadastros de contratadas (Planilha1) e de aprovadores (RED) e uma exportação de 100 execuções.
2. **Causas encontradas no fluxo:** e-mail final dentro de laço sobre as respostas (0 ou N envios); comparação com o valor `'Finalizado'`, que nunca existe, gravando aprovados como reprovados; texto de rejeição do Jr diferente entre os dois fluxos (`GER` × `GR`, com espaço sobrando); falha do e-mail inicial impedindo a criação da aprovação do Jr; gatilho sem condição; nenhum tratamento de erro e alerta de falha desligado.
3. **Causas encontradas nos dados:** e-mail de contratada `0`, `-` ou com `<br>` colado; contratadas e áreas do Forms ausentes ou com nome diferente nos cadastros; domínios digitados errado; espaços e duplicados nas células.
4. **Causa nas execuções:** falhas intermitentes do conector de e-mail quando várias aprovações eram clicadas no mesmo segundo (rajada), com sucesso e falha no mesmo segundo.
5. **Entregas:** pacote `Rev2_Otimizado` com 6 melhorias (condição no gatilho, concorrência 3, e-mails fora de laço, correção dos dois bugs de texto, limpeza de endereços + retry exponencial, comando `REENVIAR EMAIL` com Catch, registro de erro, término como Failed e alerta ligado); CSVs de correção das listas; três apresentações em PDF; relatório técnico do incidente; handoff para continuidade; brief e arquitetura de um **fluxo único** JR → SR → PC&S com estado fora do campo de texto.

## Tecnologias e ferramentas
Microsoft Forms, SharePoint (listas, consulta .iqy), Power Automate (gatilhos do SharePoint, Approvals, Office 365 Outlook/Send mail, condições de gatilho, concorrência, retry, Try/Catch, Terminate), Excel/CSV, Python (`flowlint`, `flowdoc`, `flowdiff`, `pacote`, `sanitizar`, `xlsx_lite`, testes), Mermaid, Claude Code com agentes e skills.

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  F[Microsoft Forms<br/>solicitação de HE] --> L[(Lista SharePoint<br/>Controle de Hora Extra)]
  P1[(Planilha1<br/>e-mail da contratada)] --> L
  RED[(RED<br/>gerentes por área)] --> L
  L -->|item criado| F0[Fluxo 0 ROTA_GR_JR<br/>aprovação Gerente Jr]
  F0 -->|grava ETAPA-GER SR| L
  L -->|item modificado| F1[Fluxo 1 GR SR + PC&S<br/>aprovação Sr e Coordenação]
  F1 -->|aprovado| EM[E-mail final à contratada<br/>e ao solicitante]
  F1 -->|reprovado| ER[E-mail de rejeição]
```
O estado da solicitação passa de um fluxo ao outro pelo texto gravado na coluna `ID DO COLABORADOR`; a proposta de fluxo único tira o estado desse campo.

## Estrutura dos arquivos
- `projeto/HANDOFF-Continuacao-Outra-IA.md` (o PDF equivalente não foi publicado): resumo completo do diagnóstico, entregas, estado e próximos passos.
- Três apresentações em PDF (diagnóstico, proposta e melhorias do Rev2) fizeram parte da entrega, mas não foram publicadas.
- `projeto/qualidade/relatorios/2026-11-23-incidente.md`: relatório técnico com adendos.
- `projeto/solucao_atual/`: fluxos exportados (`fluxo_0` e `Fluxo_1`).
- `projeto/saida/`: pacotes Rev2 e Rev2 otimizado, Fluxo 1 com rótulos corrigidos, código HTML dos e-mails (`codigo_acoes/`), documentação, brief e arquitetura do fluxo único.
- `projeto/correcao_listas/`: CSVs para corrigir Planilha1 e RED.
- `projeto/db_forms/`, `projeto/db_lists/`: versões fictícias das exportações da lista e dos cadastros.
- `projeto/dados-ficticios/gerar_dados_ficticios.py`: gera os dados fictícios.
- `projeto/ferramentas/`, `padroes/`, `.claude/`, `metodologia/`, `checklists/`, `templates/`: o kit de Power Automate.
- Pasta `_backup/` (Rev1 original) não foi copiada, conforme a regra do squad.

## Resultados e impacto
Somente o que está documentado:
- Causa raiz identificada em três frentes (fluxo, dados de cadastro e limite do conector em rajada), com casos individuais rastreados por ID.
- Bug do valor `'Finalizado'`: 964 itens aprovados gravados como `REPROVADO ETAPA-COORD CONTRATOS`.
- 78 de 100 execuções exportadas eram `Skipped` por falta de condição no gatilho; a condição nova corta essas execuções inúteis.
- 157 linhas com e-mail de contratada inválido (`0`, `-` ou `<br>`) em 7 contratadas; erros de domínio corrigidos nos CSVs de cadastro.
- Pacote `Rev2_Otimizado` validado offline com 0 ERRO, 5 AVISO, 3 INFO no linter (o Rev1 tinha 0 ERRO, 7 AVISO, 5 INFO).
- Não há medição em produção depois da correção documentada na pasta.

## Habilidades demonstradas
- Diagnóstico de incidentes em Power Automate (definições, histórico de execuções, dados de origem)
- Análise de dados com Python e higienização de cadastros mestres
- Confiabilidade de fluxos: condição de gatilho, concorrência, retry exponencial, Try/Catch, falha visível, reenvio seguro
- Modelagem de máquina de estados de aprovação e proposta de arquitetura (fluxo único)
- Comunicação técnica para gestão (apresentações de diagnóstico e de proposta) e documentação de handoff
- Uso de agentes de IA (Claude Code) com regras de segurança: reportar antes de corrigir, nada muda sem confirmação

## Como apresentar em entrevista
- **Situação:** contratadas aprovadas nas três etapas de hora extra não recebiam o e-mail de confirmação, e as falhas passavam sem aviso.
- **Tarefa:** descobrir a causa raiz e corrigir sem perder solicitações em andamento nem disparar e-mails indevidos.
- **Ação:** cruzei as definições dos dois fluxos, cerca de 1 mil solicitações, os cadastros e 100 execuções; encontrei bugs de comparação de texto, e-mail dentro de laço, cadastros inválidos e falha do conector em rajada; entreguei um pacote corrigido com condição de gatilho, retry, tratamento de erro e reenvio seguro, além de listas higienizadas.
- **Resultado:** causas documentadas com números (964 itens gravados com status errado, 78% de execuções inúteis, 157 linhas com e-mail inválido) e pacote validado com 0 erro no linter; o efeito em produção ainda precisa ser medido.

## Sobre os dados deste repositório
- **Todos os dados são fictícios.** `projeto/db_lists/` (lista de solicitações em CSV e XLSX, Planilha1 e RED), `projeto/db_forms/Solicitações de HE.xlsx` e os CSVs de `projeto/correcao_listas/` foram gerados por `projeto/dados-ficticios/gerar_dados_ficticios.py` (Python + openpyxl, semente fixa; rodar com `python -I`). Os arquivos mantêm colunas, ordem, codificação e formatos das exportações originais e reproduzem os defeitos diagnosticados (e-mail de contratada `0`, `-` ou com `<br>`, contratada ausente do cadastro, área ausente da RED, bug do `'Finalizado'`), em escala menor.
- Pessoas, aprovadores, contratadas, IDs de solicitação e de execução, GUIDs de lista e conexões e e-mails foram trocados por exemplos (pessoas por nomes fictícios ou por papel, contratadas por Contratada-A, B, C...). Os números do diagnóstico (964 itens, 157 linhas, 78 de 100 execuções) são os do trabalho original e não saem dos dados fictícios.
- Os binários originais (.zip dos pacotes e as apresentações/handoff em PDF) **não foram publicados**; o conteúdo do handoff está em `projeto/HANDOFF-Continuacao-Outra-IA.md`.
