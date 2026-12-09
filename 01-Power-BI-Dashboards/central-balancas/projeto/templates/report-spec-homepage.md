# Report Spec — Visão Operacional

> Fase 4 — especificação da página inicial da Central de Balanças, baseada no wireframe aprovado.

## Pergunta de Negócio que Esta Página Responde

Qual é a situação das calibrações por Diretoria, Área, balança e peso, quais calibrações vencem em até 30 dias e onde há registros sem vínculo ou sem próxima data?

## Público desta Página

Gestores e equipe operacional de Calibração/Metrologia. A página combina resumo gerencial e consulta operacional.

## Visuais

| Visual | Tipo de gráfico | Medida(s) / campos | Posição/destaque |
|---|---|---|---|
| Vencidas | Cartão (novo) | `Balanças Vencidas`; `Pesos Vencidos` | Primeiro cartão da faixa superior |
| Vencendo em até 30 dias | Cartão (novo) | `Balanças Vencendo em Até 30 Dias`; `Pesos Vencendo em Até 30 Dias` | Segundo cartão da faixa superior |
| Em dia | Cartão (novo) | `Balanças em Dia`; `Pesos em Dia` | Terceiro cartão da faixa superior |
| Sem data | Cartão (novo) | `Balanças sem Data de Próxima Calibração`; `Pesos sem Data de Próxima Calibração` | Quarto cartão da faixa superior; exibir zero quando não houver ocorrências, se suportado pelo formato do visual |
| Árvore de ativos | Matriz nativa expansível | Hierarquia desejada: Diretoria > Área > balança > peso; exibir status de prazo e identificação do vínculo | Área principal à esquerda; visual dominante |
| Agenda por semana | Gráfico de colunas clusterizado | Eixo `Dim_Calendario[AnoSemanaISO]`; séries `Balanças Vencendo em Até 30 Dias` e `Pesos Vencendo em Até 30 Dias`; limitar o calendário aos próximos 30 dias | Coluna superior à direita; semanas ISO ordenadas pela chave ISO |
| Próximas calibrações | Tabela ou Matriz compacta | Próxima calibração, TAG/descrição, tipo de ativo, Diretoria e Área; intervalo hoje até hoje + 30 dias | Abaixo da agenda; ordenar por próxima data crescente |

## Filtros / Slicers

| Filtro | Campo | Padrão (default) |
|---|---|---|
| Diretoria | Campo de Diretoria aprovado no modelo | Todas |
| Área | `Dim_Area_Diretoria[Area]` | Todas |
| Cadastro dos pesos | `Fato_Peso_Calibracao[StatusCadastro]` | `Ativo` |
| Vínculo dos pesos | `Fato_Peso_Calibracao[StatusVinculo]` | Todos |

O filtro de cadastro dos pesos não deve excluir nem alterar as medidas de balanças.

## Navegação

- Drill-through: não requerido na primeira página; avaliar detalhe de ativo depois da validação da Matriz.
- Bookmarks: não requeridos.
- Selecionar uma linha da Matriz filtra agenda e próximas calibrações. Selecionar semana na agenda filtra a lista.

## Cores

- Aplicar o Design System EMPRESAX: azul institucional para estrutura e elementos neutros.
- Situação vencida: vermelho; até 30 dias: âmbar; em dia: verde; sem data/não vinculado: cinza.
- Usar a mesma cor semântica nas quatro medidas, na Matriz e na legenda.

## Versão Mobile

Necessária? Não definida para esta versão. O wireframe HTML responsivo não equivale ao layout mobile do Power BI; criar layout mobile se o público confirmar uso em celular.

## Dependências e critérios de aceite

- Provar no PBIP se a Matriz nativa consegue representar os dois fatos na hierarquia sem listar os aproximadamente 50 mil ativos eAM irrelevantes.
- Exibir explicitamente um ramo de pesos não vinculados, sem inferir pais ausentes.
- Validar interações de filtro entre Matriz, agenda e tabela, e conferir ordenação ISO e data crescente.
- A agenda e a lista devem respeitar o intervalo inclusivo de hoje até hoje + 30 dias.
- Valores de medidas devem permanecer os validados no catálogo para 15/10/2026, respeitando o filtro de pesos.
- Esta página contém sete visuais principais; slicers e cabeçalho não contam como visuais de análise.

## Próximo passo — prova manual da Matriz no PBIP

O PBIP convertido em `testepbip/Central de Balanças.pbip` é o artefato de trabalho atual e preserva os visuais exportados do PBIX. No momento da conversão, a página continha apenas uma tabela de medidas e um segmentador de `StatusCadastro`; a página operacional completa especificada acima ainda precisa ser construída. O PBIX existente e o PBIP anterior na raiz são arquivos separados e não são atualizados pelas alterações neste projeto. Abrir o PBIP convertido no Power BI Desktop e fazer o teste numa página temporária, sem alterar ou excluir relações do modelo.

1. Inserir um visual Matriz.
2. Em Linhas, nesta ordem: `Dim_Area_Diretoria[Diretoria]`, `Dim_Area_Diretoria[Area]`, `Dim_Asset_eAM[Asset Number]`, `Fato_Peso_Calibracao[Tag]`.
3. Em Valores: `Total de Balanças` e `Total de Pesos`.
4. Deixar `StatusCadastro` sem filtro e desligar “Mostrar itens sem dados” nos níveis.
5. Expandir uma Diretoria, uma Área e uma balança conhecida. Conferir se os pesos aparecem somente sob a balança cujo `ParentAssetKey` corresponde ao ativo.
6. Observar se há ativos sem calibração em excesso e se pesos sem vínculo aparecem num ramo em branco/independente. Não atribuir pais aos pesos sem vínculo.

Registrar por captura: níveis exibidos, balanças/ativos sem registros indevidos, localização dos pesos não vinculados, totais por nó e qualquer repetição ou caminho de filtro inesperado. Se a Matriz mostrar ativos eAM irrelevantes ou não conseguir combinar os fatos, parar o teste e avaliar uma tabela-ponte/hierarquia auxiliar antes de adicionar os outros visuais.

---
**Status:** Draft — especificada; Matriz e interações ainda precisam de prova no PBIP.
