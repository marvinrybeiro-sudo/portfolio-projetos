# Página "Visão Operacional"

Última atualização: 05/12/2026 · Id `a1c0b2a1ad0e5e1a0001` · 19 visuais · Fontes: `CLAUDE.md` (etapas 2 a 6b e 6l, observações técnicas), `deneb/gerar_pagina.py` (`visuais()`), specs `deneb/cartoes-situacao.json`, `arvore-ativos.json`, `agenda-semanal.json`, `proximas-calibracoes.json`, `templates/measures-catalog-tmpl.md`.

Voltar ao [índice](README.md) · Relacionadas: [Início](pagina-inicio.md), [Certificados](certificados.md)

## Quando mudar algo, atualize aqui

| Se mudou... | Atualize |
|---|---|
| Regra de prazo, janela (30 dias) ou Manutenível | Seção 4 e também [Início](pagina-inicio.md) e [Certificados](certificados.md), que herdam a regra |
| Spec Deneb ou projeção | Seção 2 |
| Números de referência | Seção 5 |

---

## 1. Objetivo

Responder "que balanças e pesos estão vencidos ou vencem logo, onde estão e quando calibrar". É a página mais antiga e a única **validada pelo usuário no Desktop** (20/10/2026 e 21/10/2026, com a fonte já no SharePoint).

## 2. Visuais

| Visual | Tipo | O que faz |
|---|---|---|
| Diretoria (`…0103`), Área (`…0104`) | segmentadores nativos | Filtro de visual `Dim_Area_Diretoria[AreaVirtual] = 'Não'`: a área virtual REFINARIA (atendimento semanal) não aparece aqui |
| Buscar TAG (`…0107`) | segmentador nativo com pesquisa sobre `Busca_Tag[Tag]` | TAG de balança traz a balança e os pesos dela (inclusive compartilhados) |
| Limpar filtros (`…0108`) | botão nativo | Aplica o indicador **"Estado Inicial"** (gravado pelo usuário no Desktop). Sem o indicador, volta a `ClearAllSlicers` |
| Cartões (`…0201`) | **Deneb** `cartoes-situacao.json` | 4 cartões num visual só: Vencidas › Esta semana › Até 30 dias › Em dia, com "de N balanças / de N pesos" (totais do modelo) e intervalo de datas a partir de `[Data de Referência]`. Clique filtra a página por `Situacao_Prazo`; 2º clique limpa |
| Árvore (`…0301`) | **Deneb** `arvore-ativos.json` | Diretoria › Área › Balança › Peso, com + / −, "N venc.", selos, "(compartilhado)", nó "Pesos não vinculados" com selo âmbar "CORRIGIR NO eAM"; dica com rota e descrição |
| Bloco do período (`…0110`) + segmentador "Próxima calibração entre" (`…0109`, `Dim_Calendario[Data]`, Entre) | nativos | Filtra **só a agenda e a lista** (`visualInteractions` NoFilter para cartões e árvore). Abre vazio (sem horizonte fixo, decisão de 19/10) |
| Agenda (`…0302`) | **Deneb** `agenda-semanal.json` | Coluna "Atrasadas" + uma coluna por semana ISO (balanças `#0057A5`, pesos `#9A7CC9`), rolagem lateral, "+N sem." nas semanas puladas; dica com "N em K rotas" |
| Lista (`…0303`) | **Deneb** `proximas-calibracoes.json` | Atrasadas no topo, depois por data; 2ª linha com a rota do peso; indicador de rolagem |
| Cabeçalho e menu lateral | nativos | Como em todas as páginas; o logo volta para a Início |

Interações: clique em cartão, linha da árvore, semana ou linha filtra os outros visuais (filtro cruzado avançado `datum.X` com `{limit: 2500}`; Ctrl/Shift + clique = vários).

## 3. Medidas e campos

- **Cartões:** `Situacao_Prazo[Situacao]`, `[Ordem]`, `[Balanças na Situação]`, `[Pesos na Situação]`, `[Total de Balanças]`, `[Total de Pesos]`, `[Data de Referência]`.
- **Árvore:** `Dim_Area_Diretoria[Diretoria]`, `[Area]`; `Hierarquia_Ativos[ChaveBalanca]`, `[Balanca]`, `[Peso]`, `[TipoAtivo]`, `[ChaveAtivo]`, `[Compartilhada]`, `[CompartilhadaTexto]`, `[AssetDescricao]`, `[Rota]`, `[RotaTexto]`, `[RotaServicoTexto]`; `[Ativos no Filtro de Situação]`, `[Situação do Prazo]`, `[Próxima Calibração Texto]`, `[Última Calibração Texto]`.
- **Agenda:** `Dim_Calendario[AnoSemanaISO]`, `[AnoSemanaISOOrdem]`; `[Balanças na Agenda]`, `[Pesos na Agenda]`, `[Balanças Atrasadas na Agenda]`, `[Pesos Atrasados na Agenda]`, `[Rotas na Agenda]`, `[Rotas Atrasadas na Agenda]`.
- **Lista:** como a árvore, mais `[Dias até a Calibração]`.
- Reservas sem uso no visual: `[Pesos Sem Balança]`, `[TAGs de Pesos Sem Balança]`, `[Aviso de Pesos Sem Balança]` (aviso de cabeçalho exigiria protótipo).

## 4. Regras de negócio

1. **Fonte:** só a planilha de controle no SharePoint CentralBalancasEmpX, abas `BALANÇAS - GERAL` e `PESOS - GERAL` (a página **não** mostra desativados; caixa "Incluir desativados" retirada em 20/10).
2. **Manutenível = 0** tira o ativo de tudo.
3. **Prazo:** balança pela `PRÓX. CALIBRAÇÃO`; peso pela `ÚLT. CALIBRAÇÃO + 730 dias` (`ValidadeCertificado`). Vencida < referência; Até 30 dias; Em dia; Sem data (exceção nas medidas e na árvore). **Esta semana** = vence até o domingo da semana da referência (subconjunto de "Até 30 dias").
4. **Hierarquia:** peso vinculado aparece na área **da balança** (19/10). Balança nunca é "não vinculada" ("sem pesos" quando ninguém aponta para ela).
5. **Compartilhados:** pesos com Parent Asset = prédio e balanças citadas em OBSERVAÇÕES aparecem sob cada balança citada, contam uma vez. É intencional, **não corrigir** (regra do usuário, 19/11).
6. **Pesos não vinculados:** Parent vazio e nenhuma balança nas observações. Hoje são os 13 de LINGOTAMENTO; selo "CORRIGIR NO eAM" (01/12). Observação: em 25/11, para o deck, o usuário disse que esses 13 são independentes e estão corretos; o selo de 01/12 é posterior. Confirmar com o dono do processo qual leitura vale.
7. **Rota:** só na dica da árvore, 2ª linha/dica da lista e dica da agenda; a árvore não tem nível de rota (05/11 e 01/12).
8. **Cores:** balanças `#0057A5`, pesos `#9A7CC9`; "Esta semana" em âmbar `#8A5A00`; vermelhos/verdes só como status (design system).

## 5. Números de referência

| Data de ref. | Origem | Balanças | Pesos ativos |
|---|---|---|---|
| 05/11/2026 | `CLAUDE.md`, "Referência de 05/11/2026" (cópia de 05/11 09:49) | 60 = 7 vencidas · 0 até 30 · 53 em dia · esta semana 0 | 326 = 59 · 0 · 267 · esta semana 0 |
| 01/12/2026 | `CLAUDE.md` 6l (rotas) | — | 326 com rota, 35 rotas (maior AR-LC01-INST-Z01-001 com 42), 13 sem balança, 2026-S51 = 24 pesos em 1 rota, 0 rotas atrasadas |
| 04/12/2026 | Réplica dos Certificados (mesma regra), planilha de 03/12 | 57 = 1 vencida (SCAL-LC04-Z30-BL-001, próx. 09/10/2026) · 1 até 30 · 55 em dia | 326 = 0 · 24 · 302 |

Vínculo (cópia de 29/10, ainda citado como vigente): 287 vinculados · 26 "Indicado nas observações" · 13 não vinculados = 326. As referências de 20/10 a 29/10 do `CLAUDE.md` são histórico.

## 6. Como testar

1. Atualizar no Desktop; sem erro `ColunasObrigatorias`.
2. Com `Param_Data_Referencia` vazio (hoje), comparar os cartões com a réplica do dia (squad de qualidade, ver [02](02-rotinas-de-operacao.md#3-conferir-números)).
3. Clicar em cada cartão: árvore, agenda e lista filtram; 2º clique limpa; o cartão selecionado fica escuro com texto branco.
4. Buscar uma TAG de balança: aparecem a balança e os pesos (com os compartilhados).
5. Escolher um período: só agenda e lista mudam.
6. Limpar filtros volta ao Estado Inicial.
7. LINGOTAMENTO › Pesos não vinculados: selo e dica com as 13 TAGs (ver se a dica corta o texto).

## 7. Pendências

- Validar no Desktop o que entrou em 01/12 (rota nas dicas, 2ª linha da lista, selo dos não vinculados, desempenho com 3 colunas a mais).
- Validar detalhes da 6b (datas dos cartões, alt text) e da 6f (cabeçalho, cantos dos botões).
- Confirmar se os 13 pesos de LINGOTAMENTO são aviso ("CORRIGIR NO eAM") ou situação correta (ver regra 6).
- Decidir se a validade dos pesos fica em 730 dias (regra vigente; a auditoria de 05/12 registra que o usuário manteve a situação pela planilha, item B1).
