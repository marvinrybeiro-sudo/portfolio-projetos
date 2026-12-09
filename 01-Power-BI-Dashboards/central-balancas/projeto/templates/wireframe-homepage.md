# Wireframe simplificado — Central de Balanças

Rascunho visual para uma página inicial reproduzível prioritariamente com visuais nativos do Power BI. A composição usa Matriz nativa como hierarquia, quatro cartões de status e agenda compacta por semana ISO com lista de próximas calibrações.

- Protótipo HTML/CSS: [central-balancas-wireframe.html](./central-balancas-wireframe.html) e [central-balancas-wireframe.css](./central-balancas-wireframe.css).
- Design System: [design-system-empresax.md](./design-system-empresax.md).
- Todos os números e ativos do protótipo são ilustrativos.

## Composição selecionada

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│ [Assinatura EMPRESAX] | CENTRAL DE BALANÇAS               Atualização: [data]  │
├──────────────────────────────────────────────────────────────────────────────┤
│ Diretoria [Todas]  Área [Todas]  Cadastro dos pesos [Ativos]  Vínculo [Todos]│
├──────────────────────────────────────────────────────────────────────────────┤
│ SITUAÇÃO DAS CALIBRAÇÕES                         [valores demonstrativos]      │
│ ┌──────────────┐ ┌──────────────┐ ┌────────────┐ ┌────────────┐               │
│ │ VENCIDAS     │ │ ATÉ 30 DIAS  │ │ EM DIA     │ │ SEM DATA   │               │
│ │ Balança [n]  │ │ Balança [n]  │ │ Bal. [n]   │ │ Bal. [n]   │               │
│ │ Peso [n]     │ │ Peso [n]     │ │ Peso [n]   │ │ Peso [n]   │               │
│ └──────────────┘ └──────────────┘ └────────────┘ └────────────┘               │
├──────────────────────────────────────────────┬───────────────────────────────┤
│ ESTRUTURA DE ATIVOS                          │ AGENDA POR SEMANA ISO         │
│ Diretoria > Área > Balança > Peso            │ S42  S43  S44  S45  S46        │
│                                              ├───────────────────────────────┤
│ ▼ REDUÇÃO                                    │ PRÓXIMAS CALIBRAÇÕES           │
│   ▼ ELETRODOS                                │ Hoje até hoje + 30 dias        │
│     ▼ Balança SCAL-...   ● VENCE EM BREVE    │ [data] [TAG] [tipo] [área]    │
│       ├ Peso P-EL-001     ● EM DIA           │ [data] [TAG] [tipo] [área]    │
│       └ Peso P-EL-002     ● VENCIDO          │ [data] [TAG] [tipo] [área]    │
│   ▶ CALCINAÇÃO                                │ [Ver lista completa →]        │
│ ▶ REFINARIA                                   │                               │
└──────────────────────────────────────────────┴───────────────────────────────┘
```

## O que foi simplificado

- Removidos os cartões separados de total de balanças e pesos; os totais são menos prioritários que o estado de calibração.
- Mantidos quatro cartões de status com a divisão entre balanças e pesos para preservar os KPIs do Discovery.
- Agenda semanal ISO compacta reincluída a pedido do usuário, acima da lista de próximas calibrações. No Power BI, usar gráfico de colunas nativo agrupado por `AnoSemanaISO`, limitado aos próximos 30 dias.
- Removido o visual separado de ativo selecionado; selecionar uma linha da Matriz deve filtrar a lista e outros visuais. Detalhes extras podem usar tooltip nativo.
- Mantidos os filtros necessários; não é proposto um botão adicional de “limpar”, busca desenhada ou expansão customizada que não corresponda ao visual nativo.

## Mapeamento para Power BI

| Região | Visual nativo proposto | Campos/uso |
|---|---|---|
| Filtros do cabeçalho | Segmentação de dados | Diretoria, Área, `StatusCadastro` de pesos e `StatusVinculo` |
| Quatro cartões | Cartão (novo) ou Cartão | Medidas separadas por situação para balanças e pesos |
| Árvore | Matriz | Linhas: Diretoria > Área > ativo de balança > TAG do peso; formato escalonado, expandir/recolher e subtotais conforme avaliação |
| Agenda semanal | Gráfico de colunas clusterizado | Eixo: `AnoSemanaISO`; valor: quantidade de calibrações com próxima data entre hoje e hoje + 30 dias. Ordenar pelo campo de ordenação ISO. |
| Próximas calibrações | Matriz ou Tabela | Próxima data, TAG/descrição, tipo, Diretoria e Área; filtrar hoje até hoje + 30 dias e ordenar crescente |
| Detalhes adicionais | Tooltip de página nativo | Última calibração, periodicidade, certificado e vínculo, se aprovados para consulta |

## Viabilidade e dependências de modelo

- A matriz é preferida em vez de um visual customizado: não precisa de licença adicional, segue a governança corporativa e tem expansão/drill nativos.
- O modelo atual não foi provado para apresentar a hierarquia inteira num único visual. Embora as oito relações estejam carregadas, `Dim_Area_Diretoria`, `Dim_Asset_eAM` e duas tabelas fato continuam separadas; o campo de pai do eAM (`Parent Asset Number`) não é uma chave do fato de pesos.
- A matriz deve ser prototipada primeiro com campos da dimensão de área, a chave eAM da balança e a TAG do peso. Validar se a Matriz gera os níveis desejados e se o contexto filtra corretamente ambas as fatos.
- Para evitar listar os ~50 mil ativos eAM que não são balanças cadastradas, talvez seja necessário preparar uma consulta de hierarquia limitada aos ativos relevantes e incluir um ramo explícito para pesos sem vínculo. Isso requer transformação no Power Query/modelo; não alterar a dimensão existente sem validar impacto nas relações.
- Se a Matriz não representar bem o ramo de pesos não vinculados ou desempenho ficar inadequado, comparar uma tabela de hierarquia achatada no Power Query com um visual de decomposição nativo. Usar visual de terceiros apenas após aprovação de segurança/licença e mantendo alternativa nativa.
- A Matriz não é uma árvore gráfica de nós/arestas; a aparência será hierárquica, com recuo, níveis e controles `+`/`−`. É a opção mais viável para manter a experiência expansível e interativa sem custom visual.

## Regras visuais e de interação

- Azul EMPRESAX para títulos, filtros ativos e gráfico neutro; vermelho, âmbar, verde e cinza são cores semânticas do prazo, não cores institucionais.
- A seleção da hierarquia deve filtrar o gráfico semanal e a lista; a seleção de uma semana deve filtrar a lista de calibrações. Confirmar as interações na construção.
- Pesos começam filtrados como `Ativo`; o seletor permite `Todos` e `Desativado`.
- O campo da fonte de balanças não distingue ativos/desativados com confiabilidade; não exibir filtro de situação para balanças.
- A árvore diferencia explicitamente registros sem vínculo; não inferir nem inventar o pai ausente.

## Estado do framework

Esta revisão é apenas wireframe/especificação; o relatório ainda não foi construído no PBIP. A Fase 3 foi validada manualmente no PBIX em 15/10/2026, mas os resultados devem ser revalidados no PBIP após a atualização das fontes para SharePoint. A especificação formal da página inicial está em [report-spec-homepage.md](./report-spec-homepage.md). O início da construção depende de provar a hierarquia e as interações da Matriz nativa no modelo atual.

---
**Status:** Proposta de design simplificado; árvore nativa e interações ainda precisam de prova no PBIP.
