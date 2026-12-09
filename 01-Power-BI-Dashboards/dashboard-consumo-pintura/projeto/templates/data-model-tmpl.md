# Modelo de Dados — Dashboard Consumo Pintura

> Preenchido na Fase 2. Ver `agents/data-modeling-agent.md` e `metodologia/licoes-tecnicas.md`.
> Mantenha este documento **vivo e curto**: o que foi superado vai para `historico/` (com data), não fica riscado aqui.

## Decisão de Conectividade

**Escolha:** {Import | DirectQuery | Composite}

**Justificativa:** {fonte Excel não oferece DirectQuery; sem requisito de tempo real; volume pequeno …}

**Localização da fonte:** {site / pasta / arquivo oficial}. As consultas navegam direto até a pasta (`SharePoint.Contents` + segmentos da pasta) e localizam o arquivo pelo nome — nunca `SharePoint.Files` do site inteiro. Cópia local = só para análise e testes.

**Projeto Power BI em uso:** `{pasta}/{nome}.pbip` (formato PBIP/PBIR + TMDL). Nomes curtos (limite de 260 caracteres no caminho).

## Contrato da planilha (trava de cabeçalhos)

A atualização para com erro claro `ColunasObrigatorias` se faltar algum cabeçalho essencial. Sem a trava, um cabeçalho renomeado chega vazio sem aviso.

| Aba | Colunas obrigatórias | Colunas opcionais |
|---|---|---|
| {aba} | {colunas} | {colunas} |

A mesma lista alimenta `qualidade/config.json` (squad de qualidade) — mantenha as duas iguais.

## Tabelas Fato

### Fato: {Fato_Nome}

- **Fonte:** {arquivo › aba}
- **Granularidade:** uma linha por {o quê}
- **Colunas principais:** {…}
- **Volume:** {n}
- **Chave:** {coluna única; como é tratada — espaços aparados, NBSP, vazio}
- **Regras:** {filtros de linha (ex.: flag de exclusão), tipagem, valores especiais}

## Tabelas Dimensão

### Dimensão: {Dim_Nome}

- **Fonte / origem:** {…}
- **Atributos / hierarquias:** {…}

### Dimensão: Dim_Calendario

- Marcada como Date Table: {sim}
- Intervalo: {dinâmico: da menor data da fonte à maior, incluindo hoje | fixo}
- Hierarquias: Ano > Trimestre > Mês > Dia; Ano ISO > AnoSemanaISO (segunda-feira, ISO 8601)

### Parâmetros / tabelas desconectadas

| Tabela | Para quê | Relação |
|---|---|---|
| `p_area` (calculada DAX a partir de `d_area`: `Area` oculta + `AreaRotulo`; 30/10/2026, `AreaRotulo` em 03/11/2026) | eixo das barras por área (`p_area[AreaRotulo]`): todas as áreas visíveis com o segmentador de área ativo; destaque por `[Flag Area Selecionada]`. Não usar em segmentador | nenhuma (desconectada) |

Sem tabela desconectada de mês: o segmentador de período usa `d_calendario[Data]` (Entre) e filtra tudo; o mês de referência é calculado em DAX (`[AnoMes Referencia]`). TAG = dimensão degenerada `f_os_fechamento[Tag]` (só a fato de cabeçalhos tem TAG; 257 valores, sem atributos próprios; a lista do segmentador encolhe com período e área). `d_calendario[MesRotulo]` = "Out/2026" (M fixo). `f_os_fechamento[StatusFinanceiro]` (30/10/2026) para a tabela de todas as linhas.

**Colunas de exibição (03/11/2026):** `f_os_fechamento[WOExibicao]` = WO sem o apóstrofo inicial e vazio onde a planilha tem "-", "—" ou nada (a `WO` original fica; nada mais é normalizado; N° OS não é normalizado, regra de 30/10/2026). `d_area[AreaRotulo]` = nome da área em Title Case com siglas (CVI, PC&S) e "de" minúsculo, por mapa explícito das 16 áreas no M (`MapaRotulo`; área fora do mapa = como na planilha), `sortByColumn: Area`; a chave dos relacionamentos continua `d_area[Area]` (MAIÚSCULAS). Segmentador e tabela usam `d_area[AreaRotulo]`; as medidas aceitam filtro em qualquer das duas colunas.

## Relacionamentos

| De | Para | Cardinalidade | Direção do filtro |
|---|---|---|---|
| {Dim[Chave]} | {Fato[Chave]} | 1:N | Única |

Sem relacionamento direto entre fatos. Bidirecional só com justificativa escrita. Atenção: `///` (descrição) **não** vale em relacionamento TMDL.

## Exceções de qualidade conhecidas

{contagens e chaves problemáticas da fonte, com quem corrige — resultado do squad `qualidade-*`}

## RLS (Row-Level Security)

**Tipo:** {Não aplicável | Estática | Dinâmica}

| Papel | Regra de filtro | Usuários/grupos mapeados |
|---|---|---|
| — | — | — |

## Medidas da Visão geral (30/10/2026)

48 medidas em `f_os_fechamento`, pasta `03 Visao Geral` (revisão 30/10/2026, ajustada em 03/11/2026: segmentadores Período `d_calendario[Data]`, Área `d_area[AreaRotulo]`, TAG `f_os_fechamento[Tag]`; tabela nativa com todas as linhas). Mês de referência = último mês com fechamento no período (todas as áreas e TAGs) ou a coluna clicada. Cartão 1 e contorno das colunas ignoram área e TAG. Barras com eixo `p_area[AreaRotulo]` (ou `p_area[Area]`). 03/11/2026: `AreaRotulo` criada (D-4 resolvida) e 4 medidas sem uso removidas → **48 medidas** na pasta. Contrato: `deneb/contrato-dados-visao-geral.md`.

## Transformações de Power Query (M)

| Query | Transformação | Query folding? |
|---|---|---|
| {nome} | {ler da fonte uma vez; selecionar colunas; filtrar cedo; tipar; trava de cabeçalhos; `List.Buffer` + `List.Contains` em vez de join por linha} | {não — Excel} |
| `f_os_fechamento` (03/11/2026) | passo `WOLimpo`: coluna `WOExibicao` calculada sobre o WO já expandido do cabeçalho (sem reler a planilha, sem join) | não — Excel |
| `d_area` (03/11/2026) | `MapaRotulo` (registro M com as 16 áreas) + `Record.FieldOrDefault` → `AreaRotulo`; sobre as ≤ 16 linhas distintas, custo desprezível. Atenção: `d_area` referencia a consulta `f_os_fechamento` (já era assim); no refresh isso pode reavaliar a cadeia até `stg_pintura` | não — Excel |

## Estratégia de Atualização

- Tipo: {refresh completo | incremental}
- Frequência planejada: {…} (fuso do agendamento: UTC−3; `TODAY()` no serviço é UTC — ver `templates/plano-publicacao-tmpl.md`)

---
**Status do desenho:** {Rascunho | Aprovado por … em …}
**Gate da Fase 2:** {Pendente | PASS em …} — validar no Desktop: {lista curta}
