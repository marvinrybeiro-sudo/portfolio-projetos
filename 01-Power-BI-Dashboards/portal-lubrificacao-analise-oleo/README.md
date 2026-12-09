# Portal da Lubrificação: Controle de Análise de Óleo
> Portal em Power BI que consolida o programa de análise de óleo (coletas, laudos, criticidade, custos) e a gestão de vazamentos de lubrificante, a partir das planilhas de controle de 2024 a 2026.

- **Pasta original:** Controle de Análise 2026
- **Categoria:** 01-Power-BI-Dashboards (o entregável visível é o "Portal da Lubrificação"; as planilhas são as fontes de dados)
- **Período:** as planilhas cobrem de 2024 a 2026 (a aba Relatório de 2024 traz custos desde dez/2022). O `Portal da Lubrificação 2026.pbix` é de 26/09/2025 e o `2025.pbix`, de 07/10/2025. A planilha 2026 foi alterada pela última vez em 05/11/2026.
- **Status:** em andamento e em uso operacional (planilha 2026 ativa, com abas de relatório por ano, mês e semana).

## Problema de negócio
O programa de análise preditiva de óleo envolve centenas de pontos de coleta, envio de amostras ao laboratório, laudos (Aceitável, Alerta baixo, Alerta alto, Crítico), WOs e EDAPs. Sem uma visão consolidada, é difícil acompanhar pendências, criticidade por área, custos de análise e reposições ou vazamentos de lubrificante.

## Solução
- **Planilhas de controle anuais** (`Controle de análise de óleo 2024/2025/2026.xlsx`):
  - `BD`: registro de cada amostra (data da coleta, TAG/ponto, área, rota, lubrificante, pacote de exame, status, datas de envio e resultado, viscosidade, acidez, água, metais, partículas, oxidação, laudo, WO).
  - `Informações do Tag` / `Pendencias Blindagem`: cadastro de cerca de 830 pontos de coleta, com ativo eAM, intervalo, custo, exame, placa de lubrificação, lubrificante, volume e criticidade.
  - `Relatório`: contagem de resultados por área e laudo, por ano, mês e semana.
  - `Exame de Óleo`, `ProcedimentoPlanilha` (comparativo com óleo novo, por AML) e `Papeis e responsabilidades` (fluxo do técnico analista e do técnico de laboratório).
  - Na versão 2024 também há `Calendário de coleta`, `Consumo de óleo`, `Revisão plano LUB`, `AML de lubrificante` e um relatório de custos por área.
- **Formulário de gestão de vazamento** (export do Microsoft Forms): TAG, data, ponto de vazamento, volume usado para completar o nível e lubrificante.
- **Portal da Lubrificação (.pbix 2025 e 2026)**: dashboard Power BI que consome essas fontes.

## Tecnologias e ferramentas
Power BI Desktop · Excel avançado (fórmulas como NETWORKDAYS, validações, relatórios dinâmicos) · Microsoft Forms · Oracle eAM (WOs e rotas) · laboratório de análise de lubrificantes

## Arquitetura e fluxo de dados
```mermaid
flowchart LR
  C[Coleta em campo<br/>rotas de inspeção] --> BD[Planilha Controle de análise de óleo<br/>BD / Informações do Tag]
  L[Laboratório: resultados e laudos] --> BD
  F[MS Forms: vazamento de lubrificante] --> FX[FORMULARIO_GESTAO DE VAZAMENTO.xlsx]
  BD --> R[Aba Relatório<br/>ano / mês / semana]
  BD --> PB[Portal da Lubrificação .pbix]
  FX --> PB
```

## Estrutura dos arquivos
- `projeto/Controle de análise de óleo 2026.xlsx`: controle vigente, com as abas BD, Pendencias Blindagem, Informações do Tag, Relatório, Exame de Óleo, ProcedimentoPlanilha e Papeis e responsabilidades.
- `projeto/FORMULARIO_GESTAO DE VAZAMENTO DE LUBRIFICANTE.xlsx`: cerca de 294 respostas do Forms, desde abr/2024.
- `projeto/dados-ficticios/gerar_dados_ficticios.py`: gera as planilhas fictícias.
- Não publicados: os `.pbix` do Portal (2025 e 2026) e os controles de 2024 e 2025.

## Resultados e impacto (somente o que está documentado)
- A planilha 2026 tem cerca de 2.560 linhas no `BD` e cerca de 830 pontos de coleta cadastrados.
- O deck "Projetos do Estágio" lista um "Dashboard Autônomo de Controle de Blindagem", que provavelmente corresponde à aba `Pendencias Blindagem` e ao Portal. A relação precisa ser confirmada.
- Os arquivos não trazem números de impacto (por exemplo, falhas evitadas ou redução de custo).

## Habilidades demonstradas
- Gestão de dados de manutenção preditiva (análise de óleo, laudos, criticidade)
- Modelagem de controles em Excel com várias abas e relatórios por período
- Integração de formulário (Forms) com análise de vazamentos
- Dashboard Power BI para acompanhar o programa de lubrificação
- Conhecimento de lubrificação industrial (AML, viscosidade, acidez, contaminação, blindagem de pontos)

## Como apresentar em entrevista (STAR)
- **Situação:** o programa de análise de óleo da refinaria tem centenas de pontos de coleta e o controle estava espalhado em planilhas anuais.
- **Tarefa:** consolidar as informações de coleta, laudo, pendência e vazamento para dar visibilidade à equipe e à gestão.
- **Ação:** estruturei e mantive as planilhas de controle (BD, cadastro de TAGs, relatórios por período), integrei o formulário de vazamentos e construí o Portal da Lubrificação no Power BI.
- **Resultado:** o portal está em uso nas versões 2025 e 2026, com cerca de 830 pontos e cerca de 2.560 registros de amostra em 2026. Resultados quantitativos de negócio ainda precisam ser confirmados com o Marvin.

## Sobre os dados deste repositório
`projeto/Controle de análise de óleo 2026.xlsx` e `projeto/FORMULARIO_GESTAO DE VAZAMENTO DE LUBRIFICANTE.xlsx` são **fictícias**, geradas por `projeto/dados-ficticios/gerar_dados_ficticios.py` (semente fixa): 60 pontos de coleta `EQ-xxx`, 160 amostras de 2026, lubrificantes genéricos (ISO VG), custos de análise em outra escala, analistas e respondentes fictícios, nas mesmas abas e colunas principais da planilha real. As planilhas de 2024 e 2025 (mesma estrutura, anos anteriores) não foram recriadas. Os dois `.pbix` do Portal não foram publicados. Os números citados neste README descrevem a base real.

Os binários originais (.pbix, .msapp, .pptx, .xlsb e as planilhas reais) **não foram publicados**. Nomes de pessoas, matrículas, e-mails, TAGs/Asset Numbers, códigos internos, valores e endereços internos foram substituídos por equivalentes fictícios (empresa = EmpresaX).
