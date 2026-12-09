# 00 — Visão geral do projeto Central de Balanças

Última atualização: 05/12/2026 · Fonte principal: `CLAUDE.md` (diário do projeto, tabela "Fluxo (etapas com gate)").

Voltar ao [índice](README.md) · Próximo: [01 — Arquitetura e fontes](01-arquitetura-e-fontes.md)

---

## 1. O que é

Um relatório do Power BI (projeto PBIP `pbip-dual/`) para **controlar a calibração das balanças e dos pesos-padrão da EMPRESAX** e **planejar o trabalho de calibração** do recurso CS-CALIB (técnicos de calibração) no eAM.

São 6 páginas, nesta ordem no menu lateral:

| Página | Pergunta que responde | Arquivo do kit |
|---|---|---|
| Início | "Como está a calibração hoje, em um olhar?" | [pagina-inicio.md](pagina-inicio.md) |
| Visão Operacional | "Que balanças e pesos estão vencidos ou vencem logo, e onde estão?" | [pagina-visao-operacional.md](pagina-visao-operacional.md) |
| Horizonte de Atividades | "A demanda de HH das atividades cabe na capacidade da equipe?" | [pagina-horizonte-atividades.md](pagina-horizonte-atividades.md) |
| Programação semanal | "O que o técnico faz em cada dia desta semana?" (com exportação para Excel) | [pagina-programacao-semanal.md](pagina-programacao-semanal.md) |
| Certificados | "Onde está o certificado vigente de cada ativo e qual falta arquivar?" | [certificados.md](certificados.md) |
| Como usar | Ajuda de um minuto: cliques, filtros e busca | [pagina-como-usar.md](pagina-como-usar.md) |

## 2. Para quem

- **Planejamento e Calibração (PC&S / CS-CALIB):** dono do processo; usa tudo, principalmente Horizonte e Programação.
- **Gestores e equipe operacional:** Visão Operacional e Início. O brief de 14/10/2026 fala em até 10 pessoas, consulta semanal (`decisoes/plano-publicacao.md`, P9).
- **Toda a fábrica ("Todos da EMPRESAX"):** só a página Certificados (decisão P6 de 02/12/2026). Isso muda a licença e as permissões da publicação (ver [04](04-pendencias-e-contatos.md)).

Não há RLS: todos os autorizados veem tudo (brief de 14/10).

## 3. Problema resolvido

Antes: controle em planilhas (`CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx`) e um PBIX antigo (`db_Balancas_Pesos.xlsx`, descontinuado), com prazos calculados à mão, vínculo peso–balança frágil e carga de trabalho sem visão de capacidade. O "antes" usado na apresentação gerencial é o print do BI antigo com 9 semanas acima de 40 HH e pico de 77 HH (memória do usuário, 25/11/2026).

Depois:
1. **Prazos calculados no modelo** a partir de uma data de referência (hoje), com a mesma regra em todas as páginas.
2. **Hierarquia única** Diretoria › Área › Balança › Peso, com pesos compartilhados e não vinculados tratados.
3. **Carga × capacidade** sobre o que está no eAM (atividades da Quasar e WOs), em duas visões: **Ideal** (grade pura da periodicidade) e **Planejado** (WOs lançadas + o que falta lançar).
4. **Programação diária** da semana, exportável.
5. **Certificados** ligados ao ativo, com conferência "pendente de arquivar".

Contexto de negócio que explica o desenho atual: o plano de balanceamento v6 (35 HH/semana, 1 técnico, 7 h por dia de segunda a sexta) foi carregado no eAM; **14/12/2026 é quando começa no sistema** (memória do usuário, 25/11). A história do método está em `final_balance/`.

## 4. Histórico por etapa (com datas)

Etapas do `CLAUDE.md`. A coluna "Estado" diz o que foi **conferido pelo usuário no Power BI Desktop** (validado) e o que só foi gravado ou calculado por réplica (pendente).

| # | Etapa | Data | Estado em 05/12/2026 |
|---|---|---|---|
| 0 | Organização (cópia de trabalho fora do OneDrive, data/hora automática removida) | 19/10 | Concluída |
| 1 | Arquitetura: Deneb dentro do Power BI (ADR-001) | 19/10 | Decisão tomada; **pendente** a confirmação da TI sobre a política do tenant e a licença |
| 2 | Modelo: `ChaveAtivo`, `Hierarquia_Ativos`, `Param_Data_Referencia` | 19/10 | **Validado** no Desktop em 20/10 |
| 3 | Contrato de dados (medidas por ativo, campos de cada spec) | 19/10 | Concluída |
| 4 | Spike da árvore em Vega | 19/10 | Concluída |
| 5 | Visuais da Visão Operacional (cartões, agenda, lista, árvore) | 19/10 | **Validado** em 20/10 |
| 6 | Interações (cartões clicáveis, busca por TAG, Limpar filtros) | 19–20/10 | **Validado** pelo usuário em 20/10; gate formal de QA ainda aberto |
| 6b | Auditoria de design | 20/10 | Aplicada; validação de detalhes no Desktop pendente |
| 6c | Início, menu e animação; ilustração da integradora (29/10) | 21/10 e 29/10 | **Pendente** validar (timer do Vega, desempenho a 25 q/s) |
| 6d | Simulação do horizonte (base ATIVIDADES) | 21/10 | **Superada** pela 6g |
| 6e | Período, passado simulado, coluna Manutenível | 22/10 | Manutenível vigente; passado retirado em 23/11 |
| 6f | Cabeçalho EMPRESAX e azul `#0057A5` | 27/10 | **Pendente** validar e aval da Comunicação |
| 6g | Simulação dual Ideal × Planejado sobre o eAM/Orbit; novo projeto `pbip-dual`; renomeada "Horizonte de Atividades" | 23/11 | **Pendente** validar no Desktop |
| 6h | Página Atividades eAM | 23/11 | **Retirada** em 29/11 (arquivada como protótipo) |
| 6i | Correções do Horizonte (resumo da semana, cobertura, selo da WO) | 23–25/11 | **Pendente** validar |
| 6k | Menu lateral e página Programação semanal; URL fixa do Orbit | 25–27/11 | Página gerada; causa do erro do Orbit achada em 27/11 (`unappliedChanges.json`); **pendente** Atualizar no Desktop e no Serviço e validar |
| 6l | Rota do peso na Visão Operacional | 01/12 | **Pendente** validar |
| 6m | Dicas das WOs (Horizonte e Programação) | 02/12 | **Pendente** validar |
| 6m | Certificados de calibração | 02–05/12 | **Página validada pelo usuário em 05/12** ("funciona"); auditoria 05/12 sem diferença nos números |
| 6n | WO cancelada no Planejado | 03/12 | **Pendente** validar (roteiro na linha 6n do `CLAUDE.md`) |
| 6o | Calendário EMPRESAX (feriados e pontes) na capacidade | 03/12 | Modelo aplicado; **pendente** protótipo do visual e validação |
| 7 | Publicação via App | — | Não iniciada |

Observações: o `CLAUDE.md` tem duas linhas "6g" e duas "6m" (assuntos diferentes); aqui elas aparecem separadas.

## 5. O que muda para quem assume

1. O projeto vivo é o **`pbip-dual/`**. O `testepbip/` é a versão anterior (base ATIVIDADES, 4 páginas) e só muda se for pedido.
2. **Nenhum visual é criado no Power BI sem protótipo HTML aprovado** pelo dono do processo (regra de 21/10/2026). Modelo pode vir antes. Ver [03 — Como manter](03-como-manter.md).
3. Há muita coisa **gravada mas não validada no Desktop**. A primeira tarefa recomendada é rodar os roteiros de validação em ordem (ver [04 — Pendências](04-pendencias-e-contatos.md), prioridade 1).
4. O `CLAUDE.md` é o diário; este kit é o manual. Se os dois divergirem, vale o mais recente e o outro deve ser corrigido.
5. A pasta original fica no OneDrive (caminho longo demais para o Desktop); a cópia de trabalho é esta. Regra do `CLAUDE.md`: ao final, copiar de volta o PBIP e os documentos alterados.
