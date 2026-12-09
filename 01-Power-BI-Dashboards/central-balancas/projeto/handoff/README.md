# Kit de handoff — Central de Balanças (EMPRESAX)

Última atualização: 05/12/2026

Para quem vai **assumir, usar e manter** o relatório Power BI de calibração de balanças e pesos da EMPRESAX sem ter acompanhado a construção. O `CLAUDE.md` da raiz é o **diário** (tudo, em ordem cronológica); este kit é o **manual** (o que vale hoje, por assunto).

## Ordem de leitura

| # | Arquivo | Para quê | Tempo |
|---|---|---|---|
| 1 | [00-visao-geral.md](00-visao-geral.md) | O que é, para quem, histórico das etapas e o que está validado | 10 min |
| 2 | [01-arquitetura-e-fontes.md](01-arquitetura-e-fontes.md) | Fontes, URLs, credenciais, `pbip-dual` × `testepbip`, modelo, Deneb | 20 min |
| 3 | [02-rotinas-de-operacao.md](02-rotinas-de-operacao.md) | Atualizar, conferir números, data de referência, planilha, certificados, feriados, WOs | 15 min |
| 4 | [03-como-manter.md](03-como-manter.md) | Fluxo obrigatório, alterar visual e modelo, armadilhas, design system, agentes, Git | 20 min |
| 5 | [04-pendencias-e-contatos.md](04-pendencias-e-contatos.md) | O que falta, em ordem de prioridade, e que área resolve | 10 min |
| 6 | Páginas (abaixo) | Uma por vez, quando for mexer nela | 10 min cada |
| 7 | [05-mapa-de-pastas.md](05-mapa-de-pastas.md) e [glossario.md](glossario.md) | Consulta | — |

## Páginas do relatório

| Página | Arquivo | Estado em 05/12/2026 |
|---|---|---|
| Início | [pagina-inicio.md](pagina-inicio.md) | Gerada; animação e cartões a validar no Desktop |
| Visão Operacional | [pagina-visao-operacional.md](pagina-visao-operacional.md) | Validada em 20/10; acréscimos de 01/12 (rota) a validar |
| Horizonte de Atividades | [pagina-horizonte-atividades.md](pagina-horizonte-atividades.md) | Gerada; regras de 03/12 (WO cancelada, feriados) a validar |
| Programação semanal | [pagina-programacao-semanal.md](pagina-programacao-semanal.md) | Gerada; a validar |
| Certificados | [certificados.md](certificados.md) | Gerada e confirmada pelo usuário em 05/12; auditoria com diferença 0 |
| Como usar | [pagina-como-usar.md](pagina-como-usar.md) | Gerada; texto não cobre Horizonte nem Certificados |

Página retirada: **Atividades eAM** (29/11/2026), arquivada em `prototipos/atividades-eam/`.

## Primeiros passos de quem assume

1. Ler os arquivos 00 a 04.
2. Garantir acesso aos 3 sites do SharePoint (CentralBalancasEmpX, RelatoriosEAM, TIMEPLAN) e ao repositório Git; receber a pasta `_backup/` (não está no Git).
3. Abrir `pbip-dual/Central de Balanças.pbip`, **Atualizar** e rodar a prioridade 1 de [04](04-pendencias-e-contatos.md).
4. Combinar com o dono do processo quem aprova protótipos e decisões de negócio.

## Regras que não podem ser quebradas

1. **Protótipo HTML aprovado antes de qualquer visual** no Power BI (regra do usuário, 21/10/2026). Modelo pode vir antes.
2. **Design system EMPRESAX** (`templates/design-system-empresax.md`), visual limpo e sem redundância.
3. **Desktop fechado** ao gerar páginas ou aplicar scripts no modelo; **backup** em `_backup/AAAA-MM-DD-assunto/` antes.
4. **Nada pendente no Power Query** (Fechar e aplicar ou Descartar).
5. Fonte da verdade dos visuais = `deneb/*.json` + `deneb/gerar_pagina.py`; editar no Desktop não vale.
6. Números só de réplica, com data de referência, e só "valem" depois de conferidos no Desktop.
7. `pbip-dual/` é o projeto vivo; `testepbip/` só muda se pedido.
8. Português em tudo; dados internos não saem da empresa sem revisão.
9. **Kit atualizado a cada etapa** (regra do usuário, 04/12/2026): cada arquivo de página tem a tabela "Quando mudar algo, atualize aqui" e a data no topo. Etapa concluída sem atualizar o kit = etapa não concluída. Atualize também a linha da etapa no `CLAUDE.md`. Se o kit e o `CLAUDE.md` divergirem, vale o mais recente e o outro é corrigido.

## Lacunas do kit

O que não foi possível confirmar nos arquivos em 05/12/2026:

1. **Nível da credencial do Orbit** que funciona no Desktop do dono (site `sites/RelatoriosEAM` ou outro); só se sabe que a raiz falhou em 26/11.
2. **Estado da TI e da licença:** a memória do usuário (25/11, deck) diz "licença/TI/donos liberados"; `CLAUDE.md` e ADR-001 dizem pendente.
3. **Validação no Desktop** das etapas 6g a 6o: nenhum registro de conferência número a número; o `CLAUDE.md` confirma só a página Certificados (05/12) e a atualização pelo SharePoint da planilha (21/10).
4. **Números atuais da Visão Operacional e da Início:** a referência mais recente (04/12) vem da réplica dos Certificados; "Esta semana" e o % em dia não foram calculados.
5. **Comando usado para regravar uma página só** (sem `main()`); o exemplo em [03](03-como-manter.md#3-como-alterar-um-visual) não foi testado.
6. **Protótipos sem registro de aprovação:** `gantt-semanal/`, `depto-wo/`, `rodape-programacao/` (feriados; o `CLAUDE.md` diz que o protótipo do visual de feriados está pendente).
7. **13 pesos de LINGOTAMENTO:** "corretos" (deck, 25/11) × selo "CORRIGIR NO eAM" (01/12).
8. **Quem regera e com que frequência** os relatórios do Orbit (Quasar, WOs, Routing).
9. **Scripts do squad de qualidade** (`qualidade/scripts/`, `regras/`, `snapshots/`) citados no README da pasta e ausentes.
10. **Divergências entre documentos:** `templates/data-model-tmpl.md` (Cinzas 0,5; 30 feriados; capacidade 367,5) × `CLAUDE.md` (dia inteiro; 31; 357,0). O kit segue o `CLAUDE.md`.
11. **Ambiente Python:** não há `requirements.txt`; os pacotes listados em [03](03-como-manter.md#2-ferramentas-e-ambiente) foram deduzidos dos scripts.
12. **Nomes dos responsáveis:** omitidos de propósito; o kit cita só áreas e papéis.
