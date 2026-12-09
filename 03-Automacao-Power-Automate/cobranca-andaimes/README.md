# Cobrança Automatizada de Andaimes (Power Automate + escopo de app Kaizen)

> ▶ **Demo interativa (dados fictícios):** [abrir no navegador](https://marvinrybeiro-sudo.github.io/portfolio-projetos/03-Automacao-Power-Automate/cobranca-andaimes/projeto/projeto-cobranca-andaimes/documentos/fluxograma-melhoria-antes-depois.html?apresentacao) · [todos os cases](https://marvinrybeiro-sudo.github.io/portfolio-projetos/)

> Redesenho do fluxo mensal do Power Automate que cobra dos gerentes da EMPRESAX a decisão de desmontar ou manter os andaimes alugados da contratada Contratada-C, com envio filtrado pela coordenação, proteção contra envio duplicado, falha visível e relatório ao dono, além do escopo de um app Power Apps para registrar a decisão de cada gerente.

- **Pasta original:** Downloads\Fluxo Automatizado Cobrança Andaimes
- **Categoria:** 03-Automacao-Power-Automate (o entregável principal são os fluxos v2; o app Power Apps está só em escopo e protótipo HTML)
- **Período:** projeto iniciado em 09/11/2026; decisões, prévia, construção e revisão da v2 em 09/11/2026; melhoria "relatório de envio" no fluxo atual em 10/11/2026; escopo do Kaizen v0.2 de 09/11/2026
- **Status:** em andamento. Fluxos v2 (`v2-envio` e `v2-lembrete`) construídos (pacotes v3), com 0 ERRO no linter; o gate da Fase 5 ainda não fechou porque faltam o aceite dos AVISOs pelo dono, o repositório Git e a importação em modo teste (`qualidade/relatorios/2026-11-09-revisao-v2.md`, Rodada 2). Fases 6 a 8 (testes no serviço, publicação, operação) pendentes. App Kaizen: escopo em rascunho e protótipo HTML.

## Problema de negócio
Todo mês, cerca de 600 linhas de andaimes alugados precisam de uma decisão: desmontar ou manter. O processo dependia de cópia manual da planilha para a aba REPORT EMAIL, de um fluxo do Power Automate que mandava tudo para todos (sem filtro, reenviando tudo se executado de novo, sem tratamento de erro e com o alerta de falha desligado) e de respostas por e-mail sem rastreio. No extrato de 08/2026, 26% das linhas (160 de 618) ficariam sem destinatário por cadastro incompleto. Andaime que não é mais necessário continua montado e continua sendo pago (recobrança).

## Solução
Trabalho conduzido com um framework agêntico próprio para Power Automate (constituição, fases com gate, 15 agentes, 7 skills, ferramentas Python offline e ganchos de segurança):
1. **Diagnóstico do fluxo atual** (`diagnostico-fluxo-atual/`): exportação do pacote, documentação automática (diagrama Mermaid) e revisão estática com o linter próprio: 0 ERRO, 14 AVISO, 7 INFO (sem tratamento de erro, envio em laço sem idempotência, filtro OData frágil com apóstrofo, fuso do gatilho ambíguo, endereços fixos).
2. **Decisões registradas em ADR:** ADR-001 (só sai o que a coordenação marcar ENVIAR, um e-mail por área e destinatário, só para o gerente jr) e ADR-002 (lista "Registro de envios" no SharePoint com chave `mês | área | e-mail` para não reenviar, resumo ao dono mesmo em falha e lembrete separado no dia 09).
3. **Contrato de dados e regras** (`qualidade/contrato-dados.json`, `qualidade/regras/regras.md` com R01 a R05 e testes), prévia HTML das mensagens aprovada pelo dono antes de construir.
4. **Fluxos v2** (`fluxos/v2-envio`, `fluxos/v2-lembrete`): definição JSON, `flow-spec.md`, documentação gerada, modo teste e pacotes de importação versionados em `saida/`; simulação offline dos cenários em Python (`qualidade/simulacao/`).
5. **Melhoria de transição no fluxo atual** (`fluxos/atual-com-relatorio`, `documentos/gerar_documento.py` (o .docx gerado não foi publicado), fluxograma antes/depois em A3): registro de cada envio e relatório ao dono, com os e-mails aos gerentes inalterados.
6. **Escopo do Kaizen de um app Power Apps** (`escopo-kaizen-app-andaimes/`): A3, as-is/to-be, requisitos do MVP (F01 a F18), segurança com licenças básicas, indicadores, plano do evento, layout fixo da planilha da Contratada-C, protótipo HTML responsivo (MVP) e duas apresentações geradas por Python (escopo e business case de Code Apps).

## Tecnologias e ferramentas
Power Automate (definição de fluxo em JSON, Excel Online Business, SharePoint, Office 365 Outlook com caixa compartilhada, Recurrence, Try/Catch, retry), SharePoint (listas), Excel e Power Query (tabela RED), Python (linter `flowlint` com regras próprias, `flowdoc`, `flowdiff`, `contrato`, `pacote`, `sanitizar`, simulador de cenários, testes unitários; geração de .docx, .pptx e PDF), HTML/CSS/JS (prévias de e-mail e protótipo do app), Mermaid, Power Apps (escopo), Claude Code com agentes e skills, Design System EMPRESAX.

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  Contratada-C[Contratada-C lança o fechamento<br/>na planilha financeira] --> COPIA[Dia 09: fechamento copiado<br/>para a tabela REPORT_EMAIL]
  COPIA --> COORD[Coordenação marca<br/>STATUS COORDENAÇÃO]
  RED[(Tabela RED<br/>responsáveis por área)] --> COPIA
  COORD --> LEMB[v2-lembrete, dia 09 16h<br/>aviso ao dono: linhas sem análise]
  COORD --> ENV[v2-envio, dia 10 9h<br/>filtra ENVIAR + mês anterior + classificação]
  ENV --> REG[(Lista SharePoint<br/>Registro de envios)]
  REG -->|já enviado no mês? pula| ENV
  ENV --> GER[E-mail por área<br/>ao gerente jr]
  ENV --> RES[Resumo ao dono<br/>também em falha]
```
Futuro (escopo Kaizen): a Contratada-C entrega a planilha num layout fixo, o administrador importa com validação e trava de duplicidade, os gerentes jr e sr decidem Liberar/Manter no app, e o fluxo passa a mandar só a notificação com link e os lembretes.

## Estrutura dos arquivos
- `projeto/projeto-cobranca-andaimes/`: o projeto em si (CLAUDE.md, pendências, ADRs, fluxos, qualidade, prévias, documentos, pacotes em `saida/`).
- `projeto/projeto-cobranca-andaimes/fluxos/`: fluxo atual exportado, fluxo atual com relatório e os novos `v2-envio` e `v2-lembrete`.
- `projeto/projeto-cobranca-andaimes/ferramentas/`: linter, documentador, diff, contrato, empacotador e testes.
- `projeto/projeto-cobranca-andaimes/qualidade/`: contrato de dados, regras e testes, simulação e relatórios (perfil de dados, lint, revisão da v2).
- `projeto/diagnostico-fluxo-atual/`: documentação, fluxograma e revisão do fluxo original.
- `projeto/escopo-kaizen-app-andaimes/`: ESCOPO.md, brief e modelo de dados do app, protótipo `mvp-html`, layout da planilha da Contratada-C, geradores das apresentações (os .pptx e PNG não foram publicados) e um framework de Power Apps.
- `projeto/kit-power-automate/`: o framework agêntico reutilizável usado aqui (é um produto à parte).
- `projeto/kit-projeto-controle/`: versão anterior do framework de BI (o mesmo do projeto Controle de Andaimes).
- `projeto/design-system-empresax/`: cópia idêntica do design system que também está no Controle de Andaimes.
- `projeto/FluxoAtual/`: export original do fluxo; idêntico a `fluxos/REFINARIA-02-COBRANCA-DE-ANDAIME-CONTRATADA/pacote`.
- `projeto/PLANILHA FINANCEIRA ANDAIME.xlsx`: planilha fictícia, cópia da que está em `projeto-cobranca-andaimes/dados-locais/`.
- `projeto/dados-ficticios/gerar_dados_ficticios.py`: gera as planilhas fictícias.
- Pastas `_backup/` não foram copiadas, conforme a regra do squad.

## Resultados e impacto
Somente o que está documentado:
- Diagnóstico do fluxo atual: 0 ERRO, 14 AVISO, 7 INFO, com cada aviso ligado a um padrão de correção.
- Fluxos v2 construídos e revisados em duas rodadas: 0 ERRO no linter nos dois fluxos; achados C1 a C4 e N1 corrigidos até o pacote v3; testes no serviço ainda não feitos.
- Linha de base de qualidade de cadastro medida: 26% das linhas do extrato de 08/2026 sem destinatário; 8 áreas usadas sem cadastro na lista de responsáveis; 497 TAGs repetidas na tabela principal.
- Escopo do Kaizen com indicadores e metas propostas (por exemplo, ≥ 90% dos andaimes com decisão registrada até o dia 16 no 2º ciclo do app; 0% de linhas sem responsável antes do piloto). As demais linhas de base estão como "medir na semana 0".
- Não há resultado em produção documentado (nem economia de recobrança medida).

## Habilidades demonstradas
- Power Automate avançado: definição JSON, idempotência, Try/Catch, retry, modo teste, ALM por pacote
- Diagnóstico e revisão estática de fluxos com ferramenta própria (linter em Python com regras e correções sugeridas)
- Contrato de dados, catálogo de regras de negócio e testes automatizados
- Arquitetura de soluções na Power Platform com licenças básicas (SharePoint, Excel, Outlook, Power Apps)
- Registro de decisões (ADR) e gestão de pendências com dono e data
- Melhoria contínua (Kaizen, A3, as-is/to-be, indicadores) e comunicação com a gestão (documento, fluxograma, apresentações)
- Orquestração de agentes de IA (Claude Code) com guarda-corpos de segurança

## Como apresentar em entrevista
- **Situação:** a cobrança mensal da desmontagem de andaimes alugados dependia de cópia manual e de um fluxo que mandava tudo, podia reenviar tudo e falhava em silêncio; um quarto das linhas nem tinha destinatário.
- **Tarefa:** tornar o envio confiável e controlado pela coordenação, sem quebrar o processo do mês, e preparar o passo seguinte: registrar a decisão do gerente.
- **Ação:** diagnostiquei o fluxo com um linter próprio, registrei as decisões em ADRs, escrevi contrato de dados e regras com testes, aprovei a prévia das mensagens, construí dois fluxos novos com idempotência, falha visível e modo teste, e escrevi o escopo de um Kaizen para um app Power Apps.
- **Resultado:** fluxos v2 com 0 erro no linter, prontos para importação em teste, linha de base de qualidade de cadastro medida e um escopo de app com metas propostas; os ganhos em produção ainda não foram medidos.

## Sobre os dados deste repositório
- **Todos os dados são fictícios.** `projeto/projeto-cobranca-andaimes/dados-locais/PLANILHA FINANCEIRA ANDAIME.xlsx` (com a cópia em `projeto/`) e `projeto/escopo-kaizen-app-andaimes/layout-planilha-contratada/modelo-planilha-contratada.xlsx` foram gerados por `projeto/dados-ficticios/gerar_dados_ficticios.py` (Python + openpyxl, semente fixa; rodar com `python -I`). As tabelas `Financeira_Redução`, `REPORT_EMAIL`, `tb_areaatual` e `RED` mantêm os nomes, colunas e formatos das originais, com linhas sem destinatário de propósito para os testes de regra.
- E-mails fixos, IDs de arquivo, drive, lista e conexões nos `definition.json`/`manifest.json` dos fluxos foram trocados por valores de exemplo (`usuario@exemplo.com`, GUIDs fictícios). A empresa aparece como EmpresaX e a contratada do contrato de andaimes como Contratada-C.
- O relatório de perfil de dados de 09/11/2026 foi substituído por um resumo; o contrato de dados foi regerado a partir da planilha fictícia. As contagens citadas nos ADRs e no escopo (por exemplo, 26% das linhas sem destinatário) são as do diagnóstico original, sem dados por trás.
- Os binários originais (.zip de pacotes, .pptx, .docx, .pdf, prévias PNG e logotipos da marca) **não foram publicados**; os scripts que os geram continuam no repositório.

## Relação com o projeto "Controle de Andaimes"
Os dois projetos tratam do **mesmo contrato de aluguel de andaimes da contratada Contratada-C na EMPRESAX** e se complementam:
- **Este projeto age sobre o presente:** todo mês, leva aos gerentes das áreas os andaimes que a coordenação quer desmontar e (no futuro app) registra quem decidiu liberar ou manter, para que andaime ocioso deixe de ser pago.
- **O Controle de Andaimes (Power BI) mostra o dinheiro e a tendência:** quanto foi faturado por mês, por diretoria, área e TAG, e quanto é custo de permanência (RECOBRANÇA e FIXO), justamente o custo que esta cobrança tenta reduzir.
- **Mesmo domínio de dados:** os dois usam planilhas financeiras de andaime da Contratada-C com FECHAMENTO mensal (o andaime que continua montado volta como linha nova a cada mês), TAG, CLASSIFICAÇÃO, RECOBRANÇA, ÁREA, SOLICITANTE e DIRETORIA, e os dois esbarram nos mesmos problemas de cadastro: grafias de área diferentes, de/para de responsáveis incompleto e classificações duplicadas como "HR NORMAL" e "HORA NORMAL".
- **Mesma base de método:** o `kit-power-automate` foi "inspirado no kit de projeto de controle (Power BI)", que é o framework do Controle de Andaimes (uma versão anterior dele está em `kit-projeto-controle/`), e os dois carregam o mesmo `design-system-empresax`.
- **Ligação possível (não documentada como feita):** o indicador do Kaizen "custo de recobrança evitado" poderia ser medido pelo BI do Controle de Andaimes.
