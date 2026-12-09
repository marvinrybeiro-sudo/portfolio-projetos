# Modelo de Dados — {{NOME_PROJETO}}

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
| {Param_Data_Referencia} | {data de referência escolhida; sem seleção = hoje} | nenhuma (desconectada) |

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

## Transformações de Power Query (M)

| Query | Transformação | Query folding? |
|---|---|---|
| {nome} | {ler da fonte uma vez; selecionar colunas; filtrar cedo; tipar; trava de cabeçalhos; `List.Buffer` + `List.Contains` em vez de join por linha} | {não — Excel} |

## Estratégia de Atualização

- Tipo: {refresh completo | incremental}
- Frequência planejada: {…} (fuso do agendamento: UTC−3; `TODAY()` no serviço é UTC — ver `templates/plano-publicacao-tmpl.md`)

---
**Status do desenho:** {Rascunho | Aprovado por … em …}
**Gate da Fase 2:** {Pendente | PASS em …} — validar no Desktop: {lista curta}
