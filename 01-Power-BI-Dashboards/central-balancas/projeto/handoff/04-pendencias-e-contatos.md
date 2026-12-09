# 04 — Pendências e quem resolve

Última atualização: 05/12/2026 · Fonte: todas as linhas "Pendente" do `CLAUDE.md`, `checklists/qa-checklist.md`, `checklists/qa-certificados-2026-12-05.md`, `decisoes/ADR-001`, `decisoes/plano-publicacao.md`, `design-system-empresax/`, memória do usuário.

Voltar ao [índice](README.md) · Anterior: [03](03-como-manter.md) · Próximo: [05 — Mapa de pastas](05-mapa-de-pastas.md)

Sem nomes pessoais: os responsáveis são **áreas ou papéis**. "Dono do processo" = responsável pela calibração e pelo planejamento (PC&S / CS-CALIB), que hoje também é o dono do relatório.

---

## Prioridade 1 — Validar no Power BI Desktop o que já está gravado

Sem isso os números do relatório não têm conferência. Fazer **na ordem** (cada item tem o roteiro na linha da etapa do `CLAUDE.md` ou no arquivo da página).

| # | O que validar | Onde está o roteiro | Quem |
|---|---|---|---|
| 1.1 | **Atualizar** o `pbip-dual` sem erro, com as 3 credenciais (CentralBalancasEmpX, RelatoriosEAM, TIMEPLAN); sem `unappliedChanges.json` | [02, seção 1](02-rotinas-de-operacao.md#1-atualizar-os-dados-no-desktop); `CLAUDE.md` 6k | Dono do processo (ou quem assumir) |
| 1.2 | WO cancelada no Planejado (S52 = 21,0; 12 sem. 306,5; 52 sem. 1.501,5) | `CLAUDE.md` 6n; [Horizonte](pagina-horizonte-atividades.md#6-como-testar) | idem, com `especialista-qa` |
| 1.3 | Feriados na capacidade (`Dim_Feriado` 31 linhas; S52 capacidade 21; 12 sem. 357,0) | `CLAUDE.md` 6o; [Programação](pagina-programacao-semanal.md#6-como-testar) | idem |
| 1.4 | Dicas das WOs (lista do Horizonte, grade e exportação da Programação) | `CLAUDE.md` 6m (Dicas) | idem |
| 1.5 | Rota do peso na Visão Operacional e selo dos pesos sem balança | `CLAUDE.md` 6l; [Visão Operacional](pagina-visao-operacional.md#6-como-testar) | idem |
| 1.6 | Horizonte: clique na semana e na coluna Atrasadas, segmentador Visão, filtro AreaVirtual, desempenho (22 medidas por linha) | `CLAUDE.md` 6g e 6i | idem |
| 1.7 | Programação semanal: semana por segmentador, Hoje, Exportar | `CLAUDE.md` 6k | idem |
| 1.8 | Certificados: conferência número a número (seção 8), `href` do PDF no Deneb, datas, dica por linha; altura da faixa de Conferência | [certificados.md](certificados.md), seção 8 | idem |
| 1.9 | Início: timer do Vega, desempenho a 25 q/s, totalizador pt-BR, 5 cartões alinhados | `CLAUDE.md` 6c; [Início](pagina-inicio.md#6-como-testar) | idem |
| 1.10 | Cabeçalho (6f): assinatura 114 px, traço de 1 px, cantos dos botões | `CLAUDE.md`, "Validar no Desktop (27/10, cabeçalho)" | idem |
| 1.11 | Fechar o **gate de QA** (etapa 6): página ativa = Início (hoje o `pages.json` está na Programação), valores padrão salvos, alt text, sessão com usuário real | `checklists/qa-checklist.md` | `especialista-qa` + dono do processo |
| 1.12 | Pendência antiga: confirmar se a conferência com `Param_Data_Referencia` = 15/10/2026 bateu | `CLAUDE.md`, "Pendências do usuário" | Dono do processo |

## Prioridade 2 — Bloqueios da publicação (etapa 7)

| # | Pendência | Quem resolve |
|---|---|---|
| 2.1 | **Política do tenant para o Deneb (AppSource) no Serviço**: configuração "visuais criados com o SDK" ou só o Deneb no repositório organizacional. Sem isso, as páginas não renderizam publicadas | TI (administração do Power BI) |
| 2.2 | **Licença** dos leitores: Pro/PPU por usuário ou workspace Premium/Fabric F64+. A página Certificados tem público "Todos da EMPRESAX", o que pesa na escolha | TI + gestão da área |
| 2.3 | Workspaces (Dev e Produção), grupo de segurança do público do App, rótulo de sensibilidade | TI + dono do processo |
| 2.4 | Credenciais OAuth2 dos **3 sites** no Serviço e agendamento (plano escrito para 1 site) | `especialista-governanca` + dono |
| 2.5 | Fuso UTC (`TODAY()` no Serviço): aplicar a correção UTC−3 do plano (D8) ou aceitar o risco | `especialista-dados` + dono |
| 2.6 | **Leitura da pasta de certificados para toda a fábrica** ("Todos exceto usuários externos" com Leitura, ou grupo indicado) | Dono do site TIMEPLAN / TI |
| 2.7 | **Aval da Comunicação** para o cabeçalho e a marca (decisões 6–8 do design system) e as 7 perguntas da seção 15 do design system | Comunicação corporativa |
| 2.8 | Revisar `decisoes/plano-publicacao.md` (26/10): ainda fala de `testepbip`, 4 páginas, 1 site e da Simulação antiga | `especialista-governanca` |
| 2.9 | Filtros persistentes, Copilot no App, exportação de dados (plano D9) | Dono do processo |

Observação: a memória do usuário de 25/11 (decisões do deck) registra "licença/TI/donos liberados; o usuário publica no workspace e atualiza". O `CLAUDE.md` e o ADR-001 continuam com a confirmação da TI **pendente**. Confirmar com o dono atual qual é o estado real antes de pedir à TI de novo.

## Prioridade 3 — Decisões de negócio em aberto

| # | Decisão | Contexto | Quem decide |
|---|---|---|---|
| 3.1 | **Dono que valida os KPIs** dos Certificados e ok final da pergunta de negócio | `discovery/brief-certificados.md`, seção 1 | Gestão da área |
| 3.2 | Validade do certificado: 1 ano (decisão de 04/12) × planilha (mantida na auditoria de 05/12) × 730 dias do peso na Visão Operacional | [certificados.md](certificados.md), B1 da auditoria | Dono do processo |
| 3.3 | Tolerância do "pendente de arquivar" (0 dia) e situação da rota = pior peso | Padrões revisáveis de 05/12 | Dono do processo |
| 3.4 | "A lançar" no Planejado e interpretação do atendimento semanal (35 − demais) | `templates/data-model-tmpl.md`; memória "simulação dual" | Dono do processo |
| 3.5 | Z26: regra das WOs duplicadas ("nada muda por enquanto; o usuário vai explicar") | `CLAUDE.md` 6n | Dono do processo |
| 3.6 | 13 pesos de LINGOTAMENTO sem Parent Asset: aviso "CORRIGIR NO eAM" (01/12) ou situação correta (deck de 25/11) | [Visão Operacional](pagina-visao-operacional.md#4-regras-de-negócio), regra 6 | Dono do processo |
| 3.7 | Fonte da WO **concluída** (o relatório atual só tem Released e Cancelled) e quando usar na validade | [certificados.md](certificados.md), regra WO concluída | Dono do processo + responsáveis pelos relatórios do Orbit |
| 3.8 | Protótipo do visual de feriados (`prototipos/rodape-programacao/`, sem aprovação registrada) | `CLAUDE.md` 6o | Dono do processo |
| 3.9 | Ampliar a página Como usar (Horizonte e Certificados) | [Como usar](pagina-como-usar.md) | Dono do processo (aprova protótipo) |

## Prioridade 4 — Dados e operação

| # | Pendência | Quem |
|---|---|---|
| 4.1 | 212 ativos (29 itens) pendentes de arquivar: subir os PDFs novos | Planejamento e Calibração |
| 4.2 | 8 TAGs fora do cadastro nos certificados (Manutenível 0): corrigir ou aceitar | Planejamento e Calibração |
| 4.3 | 7 pesos sem certificado na carga de 03/12 (MOAGEM B-23 P/02; PORTO A6A P31–P36) | Planejamento e Calibração |
| 4.4 | Biblioteca de certificados: um exemplo e instrução para quem sobe arquivos; ajustar `certificados-sharepoint/PASSO-A-PASSO-SHAREPOINT.md` (cita colunas não criadas) | Planejamento e Calibração |
| 4.5 | `Dim_Feriado` termina em 31/12/2027: incluir 2028 | Quem mantém o modelo |
| 4.6 | Medir se o arquivo de WOs (22 MB) é lido 1 ou 2 vezes na atualização | `performance-carga` |

## Prioridade 5 — Organização

| # | Pendência | Quem |
|---|---|---|
| 5.1 | Copiar de volta para a pasta original do OneDrive o PBIP e os documentos alterados; lá, apagar as duplicatas `-SOA-EbSq7EynlDO`, o PBIP antigo da raiz e o PBIX (já há cópia em `_arquivo/`) | Dono do processo |
| 5.2 | `templates/report-spec-homepage.md` desatualizado | `especialista-relatorio` |
| 5.3 | Divergências entre documentos: `data-model-tmpl.md` com Cinzas = 0,5 e 30 feriados (o `CLAUDE.md` diz dia inteiro e 31) | `especialista-dados` |
| 5.4 | Objetos sem uso no modelo desde a retirada da página Atividades eAM: `Busca_Atividade`, `Fato_WO_Duplicata`, pasta de medidas `Atividades eAM`; medidas de reserva dos Certificados (auditoria O2) | Decidir manter ou arquivar |
| 5.5 | Figma do design system: tela escura e templates de Dashboard e Slides aguardando cota do MCP | `CLAUDE.md`, seção Figma |
| 5.6 | `requirements.txt` com os pacotes Python usados | Quem mantém |

## Quem é quem (por área)

| Área / papel | Assuntos |
|---|---|
| Dono do processo (Planejamento e Calibração, recurso CS-CALIB) | Regras de negócio, aprovação de protótipos, planilha de controle, eAM, certificados, validação no Desktop |
| TI / administração do Power BI | Deneb no tenant, licenças, workspaces, grupos de segurança, credenciais de serviço |
| Donos dos sites do SharePoint (CentralBalancasEmpX, TIMEPLAN) | Permissões da planilha e da pasta de certificados |
| Responsáveis pelos relatórios do Orbit (RelatoriosEAM) | Layout e atualização dos relatórios Quasar, WOs e Routing |
| Comunicação corporativa | Uso da marca EMPRESAX e aprovação do design system |
| Contratada-C do Brasil (fornecedor) | Emite os certificados (o BI usa só os metadados) |
