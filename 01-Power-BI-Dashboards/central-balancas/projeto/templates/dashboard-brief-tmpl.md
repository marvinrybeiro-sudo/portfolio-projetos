# Dashboard Brief — Central de Balanças: Calibração e Estrutura de Ativos

> Preenchido na Fase 1 (Discovery). Ver `agents/discovery-agent.md`.

## Pergunta(s) de Negócio

**Que decisão este dashboard apoia?**
Permitir que gestores e equipe operacional visualizem o cenário das balanças e pesos por Diretoria → Área → Balança → Pesos, localizem ativos e consultem seus dados de calibração. A primeira página deve destacar o resumo dos prazos e as próximas calibrações, além de oferecer uma árvore horizontal interativa com filtros de vínculo e situação do ativo.

## Público-Alvo

| Perfil | Quantidade | Nível de detalhe necessário |
|---|---|---|
| Gestores e equipe operacional | Até 10 pessoas no total | Visão consolidada por Diretoria/Área e consulta detalhada por balança e peso |

## Cadência

- Frequência de consulta: semanal
- Frequência de atualização de dados necessária: desejada diariamente; atualmente os arquivos são atualizados manualmente, sem periodicidade fixa. A cadência real de atualização dos dados permanece como ponto a resolver.

## KPIs Principais

| KPI | Definição oficial | Dono/validador da definição |
|---|---|---|
| Situação de calibração das balanças | Classificar pela data da próxima calibração: vencida (antes de hoje), vence em até 30 dias (hoje até hoje + 30), em dia (mais de 30 dias) ou sem data | Gestor da área de Calibração/Metrologia |
| Situação de calibração dos pesos | Mesma regra de prazo das balanças, calculada pela data da próxima calibração | Gestor da área de Calibração/Metrologia |
| Próximas calibrações | Lista de ativos cuja próxima calibração ocorre entre hoje e hoje + 30 dias | Gestor da área de Calibração/Metrologia |
| Total de balanças | Quantidade de balanças cadastradas; ativos por padrão, com opção para incluir desativados | Gestor da área de Calibração/Metrologia |
| Total de pesos | Quantidade de pesos cadastrados; ativos por padrão, com opção para incluir desativados | Gestor da área de Calibração/Metrologia |

## Fontes de Dados

| Fonte | Tipo | Acesso confirmado? |
|---|---|---|
| `Assets.xlsx` | Exportação Excel do eAM; cadastro de ativos e hierarquia por `Asset Number`/`Parent Asset Number` | Sim |
| `CONTROLE AUXILIAR DE PLANEJAMENTO rev1.xlsx` | Excel; controle de balanças e pesos, incluindo `Parent Asset` dos pesos e datas de calibração | Sim |
| `db_Balancas_Pesos.xlsx` | Excel; base de calibração, usada para os registros de balanças | Sim |

Os pesos serão lidos diretamente do controle, sem cruzamento com os registros de pesos de `db_Balancas_Pesos.xlsx` até haver identificador eAM confiável.

## Segmentação / Segurança (RLS)

Todos os usuários autorizados podem ver todos os dados. RLS não é necessária para esta versão.

## Volume de Dados (estimado)

`Assets.xlsx` contém aproximadamente 50 mil registros de ativos. A base tem cerca de 62 balanças e o controle contém aproximadamente 329 pesos ativos, além de abas separadas para desativados. O volume é compatível com o modo Import, mantendo apenas as colunas necessárias do cadastro eAM.

## Restrições

- Prazo: não definido
- Licenciamento: verificar licença disponível (Pro / Premium / Fabric)
- Compliance/segurança: nenhuma restrição adicional informada
- Atualização: arquivos alimentados manualmente, sem frequência fixa confirmada
- Evolução futura: integrar ordens de serviço de calibração e seus status; não faz parte desta versão

---
**Status:** Aprovado
**Aprovado por:** Gestor da área de Calibração/Metrologia (usuário; nome não informado), 14/10/2026
