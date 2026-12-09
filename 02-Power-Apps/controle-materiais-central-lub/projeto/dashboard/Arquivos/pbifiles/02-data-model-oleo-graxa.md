# Modelo de Dados — Retirada de Óleo e Graxa

> Preenchido na Fase 2, como **integração pontual** a um modelo estrela já existente e aprovado (relatório "Materiais"). Ver `agents/data-modeling-agent.md`.

## Decisão de Conectividade

**Escolha:** Import

**Justificativa:** ~818 linhas válidas (milhares de linhas, ordem de grandeza baixa), sem necessidade de dado em tempo real, refresh agendado é suficiente. Segue a árvore de decisão padrão — nem chega a ser uma discussão, é o caso claro de Import.

## Tabelas Fato

### Fato: `fRetiradaLubrificante` (nova)

- **Granularidade:** uma linha = uma retirada de lubrificante em volume (litros ou quilos), registrada no formulário.
- **Colunas principais:**
  - `DataRetirada` (FK → `dCalendario`)
  - `CodigoArea` (FK → `dAreas`, existente — agora vem de campo controlado no formulário, 7 valores fixos)
  - `NomeRetirante` (FK → `dRetirantes`, existente, por nome — sujeito a variação de grafia, ver observações)
  - `TAGBruta` (texto livre do formulário — **não** é FK para `dAtivos`; decisão explícita do time, ver observações)
  - `IDLubrificante` (FK → `dLubrificantes`, nova)
  - `Quantidade` (decimal)
  - `MotivoRetirada` (texto livre, degenerada — preenchimento baixo hoje, ~0,2%, mas é o campo que carrega valores como "Vazamento"; candidato a virar filtro se o preenchimento crescer)
  - `Observacao` (texto livre, degenerada — preenchimento baixo, sem uso analítico previsto por ora)
- **Volume estimado:** 901 linhas válidas na base corrigida (jan–jul/2026), **100% de aproveitamento** — melhoria grande frente aos ~818 de 876 (93%) da primeira extração, porque Área virou campo controlado e Quantidade quase não tem mais texto livre.

> ⚠️ Por que não reaproveitar `fItensRetiradas`: aquele fato tem grão de "1 linha = 1 item retirado" (contagem). Misturar um grão de contagem com um grão de volume na mesma tabela fato viola o Artigo II (esquema estrela bem definido) e geraria medidas que não batem dependendo do contexto de filtro.

## Tabelas Dimensão

### Dimensão: `dLubrificantes` (nova)

| Coluna | Tipo | Hierarquia? |
|---|---|---|
| `IDLubrificante` | Chave | — |
| `NomeLubrificante` | Texto | — |
| `TipoLubrificante` | Texto (Óleo / Graxa) | — |
| `Unidade` | Texto (L / kg) | — |

### Dimensões reaproveitadas (já existentes no modelo)

- `dCalendario` — **⚠️ tabela calculada existente (`CALENDAR(2026-01-01, 2027-12-31)`), mas hoje órfã**: não tem nenhum relacionamento ativo com `fItensRetirados` nem está marcada como Date Table. Isso já deixa a medida `Itens Retirados YTD` do relatório "Materiais" quebrada, independente do nosso trabalho. Vamos corrigir isso junto (ver Passo 4 do guia de implementação) — depois de corrigido, reaproveitamos normalmente. Coluna de data chama-se `Date` (inglês), não `Data`.
- `dAreas` — sem alteração de estrutura. **Domínio real confirmado no modelo**: apenas 7 valores fixos — `PRECIPITAÇÃO, MOAGEM, DIGESTÃO, CALCINAÇÃO, UTILIDADES, CLARIFICAÇÃO, NÃO INFORMADA`. **"Porto" (2 registros na base de óleo) não existe nesse domínio** — decisão pendente: criar como 8ª área ou mapear para "Não Informada" na limpeza.
- `dRetirantes` — sem alteração de estrutura; mesmo cuidado de padronização de nome (variações de grafia observadas no export, ex. mesma pessoa digitada de formas diferentes).

### Escopo confirmado — sem ambiguidade

O app "Materiais" (piloto desde 14/07/2026, ainda pequeno — 81 linhas, 10 materiais distintos de acessórios/filtros/químicos/limpeza) e a aba de consumo de lubrificantes **são e continuam sendo sistemas separados por definição de escopo**: Materiais é "tudo, exceto óleo e graxa"; a aba de lubrificantes é alimentada exclusivamente pelo Forms. Não há plano de unificação — a arquitetura de fato separado (`fRetiradaLubrificante`) está confirmada como definitiva, não como decisão temporária.

### `dAtivos` — decisão: não relacionar

O campo de equipamento no formulário é texto livre (não é possível usar lista suspensa no Microsoft Forms atual), então a TAG bruta **não é confiável para casar** com `dAtivos[TAG]`/`dAtivos[TAGAtivo]`. Fica como atributo de texto dentro do próprio fato (dimensão degenerada), sem relacionamento. Se no futuro o formulário passar a usar lista suspensa, essa decisão deve ser revisitada.

## Relacionamentos

| De | Para | Cardinalidade | Direção do filtro |
|---|---|---|---|
| `dCalendario` | `fRetiradaLubrificante` | 1:N | Única |
| `dAreas` | `fRetiradaLubrificante` | 1:N | Única |
| `dRetirantes` | `fRetiradaLubrificante` | 1:N | Única |
| `dLubrificantes` | `fRetiradaLubrificante` | 1:N | Única |

Nenhum relacionamento bidirecional necessário.

## Tabela Calendário

- Marcada como Date Table? Sim (já existe e está marcada no modelo atual — reaproveitada sem alteração).
- Intervalo coberto: precisa cobrir jan/2026 em diante (confirmar se `dCalendario` atual já cobre esse intervalo).
- Hierarquia: Ano > Trimestre > Mês > Semana (já existente).

## RLS (Row-Level Security)

**Tipo:** Não aplicável (conforme `dashboard-brief`, sem necessidade identificada neste escopo).

## Transformações de Power Query (M)

| Query | Transformação | Query folding? |
|---|---|---|
| `fRetiradaLubrificante` | Remover linhas sem lubrificante, sem quantidade ou sem data (6,6% do export bruto) | Não (fonte é planilha) |
| `fRetiradaLubrificante` | Parsear `Quantidade` de texto livre para decimal — a maioria já é numérica; ~10% vem como texto (ex: "6 litris", "Foi utilizado 60 no torpedo") e precisa de extração do primeiro número via expressão regular/`Text.Select` | Não |
| `fRetiradaLubrificante` | Padronizar `CodigoArea` para bater com `dAreas[NomeArea]` (o formulário tem ~30 registros com valor de área inconsistente — parecem ser tags de equipamento digitadas no campo errado); linhas não mapeadas caem em "Não classificado" | Não |
| `dLubrificantes` | Derivar `TipoLubrificante` e `Unidade` a partir do nome do lubrificante (`GRAXA` → Graxa/kg, `ÓLEO` → Óleo/L) | Não |
| `fRetiradaLubrificante` | Sinalizar (coluna `Suspeito`) registros como o TAG "TESTE" (250 kg) — claramente um teste do formulário, não uma retirada real. Recomendo excluir antes de publicar, não só sinalizar. | Não |

## Estratégia de Atualização

- Tipo: Refresh completo (volume baixo, não justifica incremental)
- Frequência planejada: diária (confirmado por Marvin Teixeira). **Resolvido:** o arquivo já está numa pasta do SharePoint (`SITE-LUBRIFICACAO/Shared Documents/LUBRIFICAÇÃO/`), então a consulta lê direto de lá via `SharePoint.Files` — o mesmo padrão que as outras tabelas do modelo já usam. O refresh diário agendado no serviço Power BI funciona sem depender de reexportação manual, desde que o Forms continue salvando as respostas nesse mesmo arquivo/pasta.

---
**Status:** Aprovado
**Aprovado por:** Marvin Teixeira, 2026-07-22
