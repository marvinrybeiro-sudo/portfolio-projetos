# Controle de Materiais da Central de Lubrificação (App + Dashboard)

> ▶ **Demo interativa (dados fictícios):** [abrir no navegador](https://marvinrybeiro-sudo.github.io/portfolio-projetos/02-Power-Apps/controle-materiais-central-lub/projeto/dashboard/Arquivos/prototipo-retirada-oleo-graxa.html?apresentacao) · [todos os cases](https://marvinrybeiro-sudo.github.io/portfolio-projetos/)

> App em Power Apps para registrar retiradas de materiais na Central de Lubrificação, com um dashboard Power BI que transforma esses registros em consumo por área, equipamento e retirante.

- **Pasta original:** App Controle Materiais Central (app) + Dashboard Controle de Materiais (dashboard)
- **Categoria:** 02-Power-Apps (o entregável principal é o app; o dashboard consome a base dele)
- **Período:** de abril a setembro de 2026, segundo os arquivos. O piloto do app "Materiais" começou em 14/07/2026 (doc 02); as especificações do dashboard foram aprovadas em 22/07/2026; o backup do app é de 25/08/2026; o .pbix mais recente é de 11/09/2026. A base tem retiradas registradas de 09/04/2026 a 10/09/2026.
- **Status:** em uso, como piloto. O app tem backup e a base está ativa, mas a spec da aba "Retirada de Óleo e Graxa" diz "Aprovado (spec): não implementado no .pbix ainda".

## Problema de negócio
A Central de Lubrificação não tinha um registro estruturado de quem retirava cada material (filtros, respiros, acessórios, químicos), em que quantidade e para qual equipamento ou área. Por isso, não havia como acompanhar o consumo nem encontrar equipamentos com consumo fora do padrão, que podem indicar vazamento ou desperdício.

## Solução
1. **App (Power Apps, canvas):** o usuário registra a retirada no celular ("Registro via App Mobile") e escolhe retirante, material, quantidade e ativo/TAG. A fonte de dados é um Excel no OneDrive/SharePoint, acessado pelo conector Excel Online (Business), com tabelas nomeadas: `tbMateriais`, `tbRetirantes`, `tbAtivos`, `tbRetiradas`, `tbItensRetirados` e `Areas`.
2. **Dashboard (Power BI):** relatório "CONTROLE DE RETIRADA DE MATERIAIS", com modelo estrela (`fItensRetirados`, `dCalendario`, `dAreas`, `dRetirantes`, `dAtivos`) e medidas na tabela `_Medidas`.
3. **Extensão especificada:** nova aba "Retirada de Óleo e Graxa", alimentada por um Microsoft Forms em fato separado (`fRetiradaLubrificante`), com brief, modelo de dados, catálogo DAX, layout pixel a pixel (1280x900) e um protótipo HTML. A documentação segue um fluxo em fases (Discovery, Modelagem, DAX, Design de relatório) com aprovação formal em cada uma.

## Tecnologias e ferramentas
Power Apps (canvas, .msapp) · Excel Online (Business) como banco · Power BI Desktop (Power Query M, DAX, modelo estrela) · SharePoint (`SharePoint.Files`) · Microsoft Forms · HTML/CSS/JS (protótipo) · Markdown (specs)

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  U[Técnico / Central de Lub.] -->|registra retirada| A[Power Apps<br/>Registro Materiais Central]
  A -->|Excel Online Business| X[(Controle_Retiradas_Lubrificacao.xlsx<br/>tbRetiradas, tbItensRetirados...)]
  F[MS Forms óleo/graxa] --> S[(Excel no SharePoint)]
  X --> PQ[Power Query]
  S --> PQ
  PQ --> M[Modelo estrela<br/>fItensRetirados / fRetiradaLubrificante]
  M --> R[Dashboard Power BI<br/>CONTROLE DE RETIRADA DE MATERIAIS]
```

## Estrutura dos arquivos
- `projeto/app/Controle_Retiradas_Lubrificacao.xlsx.xlsx`: base do app, com as abas Materiais, Retirantes, Retiradas, Ativos, ItensRetirados, Areas e README. A extensão está duplicada no nome do arquivo.
- `projeto/app/Preçoslub.xlsx`: tabela de 19 lubrificantes com unidade e "Valor de Referência".
- `projeto/app/LEIA-ME.txt`: instruções de recuperação do app.
- `projeto/dashboard/Arquivos/pbifiles/01` a `05-*.md`: brief, modelo de dados, catálogo de medidas, report spec e guia de implementação da aba Óleo e Graxa.
- `projeto/dashboard/Arquivos/prototipo-retirada-oleo-graxa.html` e `pbifiles/prototipo-retirada-oleo-graxa (1).html`: protótipo visual da aba. A versão "(1)" é a revisada (1280x900, com caixa de busca).
- `projeto/dados-ficticios/gerar_dados_ficticios.py`: gera as planilhas fictícias da base do app.
- Não publicados: `Registro Materiais Central.msapp`, os três `.pbix` e `pbifiles.zip`.

## Resultados e impacto (somente o que está documentado)
- A base do app tem 126 retiradas e 197 itens retirados (de 09/04 a 10/09/2026), 151 materiais cadastrados e cerca de 407 ativos.
- Na extração do Forms de óleo e graxa, o aproveitamento passou de 818 linhas válidas em 876 (93%) para 901 em 901 (100%), depois que a Área virou campo controlado (doc 02).
- Foi achado e documentado um bug que já existia no modelo: a `dCalendario` estava órfã e quebrava a medida `Itens Retirados YTD`. O guia (Passo 0) traz a correção.
- Foram especificadas 7 medidas DAX novas (óleo em L, graxa em kg, quantidades e médias por retirada), todas validadas pelo Marvin em 22/07/2026.

## Habilidades demonstradas
- Desenvolvimento de app low-code (Power Apps canvas) com fonte em Excel Online
- Modelagem dimensional (esquema estrela, granularidade de fato, dimensões degeneradas)
- DAX (CALCULATE, DIVIDE, medidas por unidade) e Power Query M (função de limpeza, `SharePoint.Files`)
- Data quality: tratamento de texto livre, padronização de domínio e sinalização de registros de teste
- Documentação técnica e governança (brief, spec, catálogo de medidas, aprovação por fase)
- Prototipação de UI em HTML antes de construir no Power BI

## Como apresentar em entrevista (STAR)
- **Situação:** a Central de Lubrificação não controlava de forma estruturada as retiradas de materiais e lubrificantes. O consumo por área e por equipamento era invisível.
- **Tarefa:** criar um registro simples de usar em campo e uma visão gerencial do consumo.
- **Ação:** desenvolvi um app em Power Apps com base em tabelas Excel, modelei um dashboard Power BI em esquema estrela e especifiquei, em fases documentadas, uma nova aba de óleo e graxa alimentada por Forms (modelo, DAX, layout e protótipo HTML).
- **Resultado:** o app está em piloto, com 126 retiradas e 197 itens registrados entre abril e setembro de 2026. A limpeza da base do Forms subiu o aproveitamento de 93% para 100%, e um bug de calendário que já existia no relatório foi corrigido.

## Sobre os dados deste repositório
As planilhas `projeto/app/Controle_Retiradas_Lubrificacao.xlsx.xlsx` (tabelas tbMateriais, tbRetirantes, tbRetiradas, tbAtivos, tbItensRetirados e tbAreas, mais o README) e `projeto/app/Preçoslub.xlsx` contêm **dados fictícios** gerados por `projeto/dados-ficticios/gerar_dados_ficticios.py` (semente fixa, `python -I`), com as mesmas abas, colunas, tabelas nomeadas e formatos da base real: 14 retirantes fictícios (matrículas F0001…), 60 ativos `EQ-xxx`, 120 retiradas e cerca de 200 itens entre abr e set/2026, e preços de referência em outra escala. Nos documentos de especificação, as TAGs reais foram trocadas por `EQ-2xx-LUB-01` e o site do SharePoint por `SITE-LUBRIFICACAO`. O app (.msapp) e os dashboards (.pbix) não foram publicados.

Os binários originais (.pbix, .msapp, .pptx, .xlsb e as planilhas reais) **não foram publicados**. Nomes de pessoas, matrículas, e-mails, TAGs/Asset Numbers, códigos internos, valores e endereços internos foram substituídos por equivalentes fictícios (empresa = EmpresaX).
