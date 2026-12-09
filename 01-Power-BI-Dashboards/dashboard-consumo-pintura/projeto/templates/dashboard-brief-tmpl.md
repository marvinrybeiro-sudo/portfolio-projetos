# Dashboard Brief — Dashboard Consumo Pintura

> Preenchido na Fase 1 (Discovery). Ver `agents/discovery-agent.md`. Nada de medida ou visual antes de este brief estar aprovado (Artigo I).
> Os textos entre `{...}` são para você substituir. Não invente KPI, meta nem número (Artigo VIII): o que não souber vira pergunta ao usuário.

## Pergunta(s) de Negócio

**Que decisão este dashboard apoia?**
{ex.: permitir que gestores vejam, por área, o que vence nas próximas semanas e decidam o que programar — em uma frase, sem mencionar gráficos}

**O que a pessoa faz diferente depois de olhar?**
{ação concreta}

## Público-Alvo

| Perfil | Quantidade | Nível de detalhe necessário |
|---|---|---|
| {ex.: gestores} | {ex.: até 10} | {visão consolidada por área} |
| {ex.: equipe operacional} | {n} | {consulta item a item} |

## Cadência

- Frequência de consulta: {diária / semanal / mensal}
- Frequência de atualização de dados necessária: {desejada} — hoje: {como a fonte é atualizada e por quem}

## KPIs Principais (3–5)

| KPI | Definição oficial | Dono/validador da definição |
|---|---|---|
| {nome} | {regra exata: o que conta, o que não conta, data de corte} | {cargo/pessoa} |

## Fontes de Dados

| Fonte | Tipo | Acesso confirmado? |
|---|---|---|
| {arquivo / sistema} | {Excel no SharePoint / banco / API} | {sim / solicitado em dd/mm} |

Regras de fonte: {qual é a fonte oficial; qual é só cópia de análise; o que NÃO deve ser cruzado}.

**O que a fonte não permite** (ex.: planilha sobrescrita não guarda histórico de execução): {listar}

## Segmentação / Segurança (RLS)

{Todos veem tudo → "RLS não necessária nesta versão" | Dinâmica por usuário/área → descrever}

## Volume de Dados (estimado)

{ordem de grandeza por tabela; compatível com Import?}

## Restrições

- Prazo: {…}
- Licenciamento: {Pro / PPU / Premium / Fabric — a confirmar com a TI}
- Compliance/segurança: {…}
- Tenant: {política de visuais do AppSource (Deneb) — a confirmar com a TI}
- Evolução futura (fora desta versão): {…}

---
**Status:** Rascunho / Aprovado
**Aprovado por:** {nome ou cargo}, {data}
