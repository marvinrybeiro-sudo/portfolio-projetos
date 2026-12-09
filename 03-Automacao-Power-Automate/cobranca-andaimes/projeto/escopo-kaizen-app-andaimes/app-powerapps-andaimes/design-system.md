# Design System — Gestão de Andaimes

> Fase 2 — proposta baseada no Design System EMPRESAX existente. Não duplica nem altera os tokens originais. A aplicação aos controles nativos do Power Apps e o gate de acessibilidade ainda precisam de validação no protótipo.

## Fonte de Identidade Visual

- Referência: [Design System EMPRESAX](../../design-system-empresax/index.html), versão 0.3.
- Tokens: `../../design-system-empresax/tokens/tokens.css`; estilos de referência: `../../design-system-empresax/estilos.css`.
- O protótipo web existente em `../mvp-html/` já usa os mesmos tokens e fornece referência de cabeçalho, navegação, cartões, filtros e listas responsivas.
- A versão 0.3 indica que a aprovação final da Comunicação ainda está pendente. O app reutiliza a identidade institucional existente, sujeito à governança de marca da empresa.
- Os arquivos CSS não serão tratados como importação direta do Canvas App; cores, tipografia e medidas serão configuradas nos temas/controles e componentes suportados pelo Power Apps.

## Paleta de Cores

Contraste calculado segundo a fórmula WCAG para texto normal (AA: mínimo 4,5:1).

| Uso | Cor (hex) | Fundo | Contraste | AA |
|---|---|---|---:|---|
| Primária / informação | `#0057A5` | `#FFFFFF` | 7,22:1 | Sim |
| Sucesso | `#17694F` | `#DCEFE9` | 5,54:1 | Sim |
| Erro | `#B83740` | `#F9E2E3` | 4,65:1 | Sim |
| Aviso | `#8A5A00` | `#F5EBD9` | 5,01:1 | Sim |
| Fundo de informação | `#E6EEF6` | — | — | — |
| Fundo principal | `#FFFFFF` | — | — | — |
| Fundo secundário | `#F1F2F2` | — | — | — |
| Texto principal | `#221F1F` | `#FFFFFF` | 16,36:1 | Sim |
| Texto secundário | `#57585A` | `#FFFFFF` | 7,12:1 | Sim |

| Uso | Cor do texto | Fundo | Contraste | AA |
|---|---|---|---:|---|
| Texto em fundo de informação | `#0057A5` | `#E6EEF6` | 6,17:1 | Sim |

As cores de status sempre acompanham texto/ícone; cor sozinha não comunica estado. Os valores vêm de `tokens/tokens.json` por meio dos arquivos gerados do Design System; não editar os tokens gerados.

## Tipografia

| Hierarquia | Fonte | Tamanho de referência | Peso |
|---|---|---:|---|
| Título de tela | Arial (fallback da pilha Helvetica/Arial) | 24 px | Negrito |
| Subtítulo | Arial | 18 px | Negrito |
| Corpo/controle | Arial | 16 px | Regular |
| Legenda/ajuda | Arial | 14 px | Regular |

As medidas partem do protótipo do app e devem ser ajustadas apenas se os controles nativos ou a legibilidade no dispositivo exigirem.

## Padrão de Navegação

- Cabeçalho com assinatura institucional, nome do app e identidade do usuário.
- Desktop: navegação lateral persistente.
- Celular: navegação inferior, com área de conteúdo rolável e ações primárias fáceis de alcançar.
- Navegação e ações variam por perfil; a ocultação de uma tela não substitui autorização de dados.

## Inventário de Componentes Reutilizáveis (Canvas Components)

| Componente | Descrição | Usado em |
|---|---|---|
| Cabeçalho do app | Marca, título e usuário atual | Todas as telas |
| Navegação responsiva | Menu lateral no desktop e inferior no celular | Todas as telas |
| Cartão/linha de andaime | Identificação, área, projeto, classificação, prazo e decisão vigente | Painel do gerente, coordenação e contratada |
| Selo de status | Estado com texto e ícone: pendente, manter, desmontar, remontar, em execução, concluído, erro | Listas, detalhe e painel |
| Indicador/KPI | Totais e pendências do ciclo | Painel da coordenação/gestão |
| Filtro e busca | Fechamento, área, status e projeto | Painéis e filas |
| Progresso mensal por gerente | Nome do gerente, Pendente/Parcial/Completo/Sem itens elegíveis e itens decididos / elegíveis | Painel mensal da coordenação |
| Formulário de decisão | Ação, justificativa e data prevista quando aplicável | Gerente |
| Cartão de aprovação | Solicitação de remontagem, decisão da coordenação e comentário | Coordenação/PC&S |
| Histórico de eventos | Autor, data/hora, ação e mudança de estado | Detalhe do andaime |
| Alerta/feedback | Sucesso, validação, falha de sincronização ou falta de conexão | Todas as telas |
| Confirmação de execução | Confirmação da contratada e data real | Contratada |

## Responsividade e Acessibilidade

- Dispositivos alvo: celular e computador; uso offline é requisito e será validado na arquitetura e nos testes.
- Tamanho mínimo planejado para alvo tocável: 44 × 44 px (o protótipo web tem alguns controles menores e não é prova de conformidade do Canvas).
- Manter foco visível, rótulos associados, ordem de leitura, feedback textual e estados que não dependam só de cor.
- Testes em tamanhos reais de celular e desktop ainda não executados.

## Gate da Fase 2

- Paleta, tipografia, navegação e componentes propostos: registrados.
- Contrastes de texto apresentados: calculados e conformes a AA.
- Aprovação do solicitante: concluída. A validação de 44 × 44 px nos controles nativos e os testes responsivos permanecem recomendados para a construção/QA.
- **Status:** Aprovado pelo solicitante para orientar a construção, sujeito à governança da marca EMPRESAX e validação no protótipo Canvas.
