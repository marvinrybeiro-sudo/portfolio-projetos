# Briefing do case — Central de Balanças

**Status:** Etapa 1 do fluxo do squad de portfólio — **AGUARDANDO O USUÁRIO**.
**Regra de leitura:** tudo abaixo são **perguntas abertas**. Nenhuma resposta foi presumida, nenhum público, tom ou escopo foi escolhido pelo agente. Onde há `(sugestão)`, é apenas uma opção rotulada — não é decisão.
**Gate:** a Etapa 3 (`portfolio/plano.md`) só começa depois que o usuário responder aos blocos A–D. O bloco E pode ser respondido depois.
**Fontes consultadas até aqui:** `CLAUDE.md`, `decisoes/ADR-001-visuais-html-deneb.md`, `decisoes/ADR-002-distribuicao-design-system.md`, `decisoes/plano-publicacao.md` (referenciado), `deneb/`, `prototipos/`, `git log`. Inventário detalhado em `portfolio/inventario.md`.

---

## Princípios que já valem (não são perguntas)

1. **Anonimizar por padrão.** O projeto usa dados internos da EMPRESAX. Nenhuma peça pública sai com TAGs reais, nomes de pessoas, endereços do SharePoint/Teams, valores operacionais ou marca sem o usuário liberar **por escrito neste arquivo** o que pode aparecer.
2. **Sem invenção (Artigo VIII da `00-constitution.md`).** Número, prazo, ganho, depoimento ou resultado que não esteja nos arquivos do projeto **não entra** no case; vira pergunta ao usuário.
3. **Honestidade de status.** Validações pendentes no Desktop, confirmação da TI, aval da Comunicação e publicação via App aparecem como **pendências**, nunca como concluídas.
4. **Tudo em português**, com o tom que o usuário definir na pergunta C1.
5. **Nada é publicado nesta rodada**, nem posts, newsletter ou commits.

---

## Perguntas abertas ao usuário

### A. Público

| # | Pergunta | Opções / "(sugestão)" |
|---|---|---|
| A1 | Para quem é este portfólio? | Recrutadores / pares de BI / gestores de BI / Comunicação EMPRESAX / público misto / outro. **(sugestão, se for para vagas):** recrutadores e pares de BI, com uma versão interna para a Comunicação. |
| A2 | Qual vaga ou posicionamento você quer associar ao case? | Ex.: analista de BI, especialista Power BI, analista de dados com foco em visualização. Se não houver vaga específica: o que você quer que o leitor conclua ao fim? |
| A3 | Quem **não** deve ter acesso ao material? | Colegas da EMPRESAX, outras áreas do tenant, concorrência, clientes, ninguém. Isso define o nível de anonimização. |

### B. Objetivo e mensagem

| # | Pergunta | Opções / "(sugestão)" |
|---|---|---|
| B1 | Qual é o objetivo principal do case? | Conseguir entrevista / demonstrar domínio técnico / ensinar outros analistas / divulgar internamente o design system / portfólio de longo prazo / outro. |
| B2 | Qual é a mensagem central que você quer passar? | Escreva com suas palavras. **(sugestão, só se fizer sentido):** "como uma planilha de controle virou um relatório Power BI governado, validado e com design system" — ajuste ou descarte. |
| B3 | Há uma data-alvo, evento ou contexto para publicar? | Não há prazo nos arquivos; se existir, informe. **Não vamos assumir prazo.** |

### C. Tom e profundidade

| # | Pergunta | Opções / "(sugestão)" |
|---|---|---|
| C1 | Qual tom predominante? | Técnico / executivo / didático / misto. **(sugestão, se o público for técnico):** didático-técnico. |
| C2 | Quanto da "cozinha" técnica pode aparecer em peça pública? | Medidas DAX, consultas M, specs Vega/Deneb, gerador Python, ADRs, nomes de tabelas, nada disso. Marque item por item. |
| C3 | As pendências reais devem aparecer nas peças públicas? | Sim, como "em validação" / não, só no material interno. **(sugestão):** sim, como pendência — é honesto e evita afirmar o que não foi validado. |

### D. O que pode ser público (confidencialidade — responder item por item)

| # | Item | Pergunta | "(sugestão)" |
|---|---|---|---|
| D1 | Nome do projeto | "Central de Balanças" pode aparecer? | — |
| D2 | Marca | Nome **EMPRESAX**, assinatura/logo e menção a **EmpresaX** (tenant citado nos ADRs) podem aparecer? | Manter anônimo até autorização por escrito. |
| D3 | Números operacionais | Contagens de balanças/pesos, HH, capacidade, saldos, datas de referência — podem aparecer exatos, arredondados ou de forma nenhuma? | Arredondar ou omitir. |
| D4 | TAGs de ativos | Códigos reais de balanças e pesos (ex.: os citados no `CLAUDE.md`) podem aparecer? | **Não.** Substituir por "Balança A", "Peso 1". |
| D5 | Diretorias e áreas | Nomes reais (REDUÇÃO, REFINARIA, PORTO, PAE, RETROPORTO, UTILIDADES, CALCINAÇÃO etc.) podem aparecer? | Substituir por rótulos genéricos. |
| D6 | Pessoas e equipes | Nomes de pessoas, equipes internas ou times citados podem aparecer? | Não usar nomes. |
| D7 | Caminhos e links | Caminhos de SharePoint/Teams, links internos, link do Figma, e-mails — pode algum aparecer? | **Nenhum.** |
| D8 | Imagens | Quais capturas podem ser usadas: protótipos HTML, tela do Power BI Desktop, design system/Figma, nenhuma? | Só após autorização; ver E3. |
| D9 | Autorização da empresa | Existe autorização por escrito para publicar? Se sim, cobre exatamente o quê? | Sem autorização → 100% anonimizado. |
| D10 | Plano B anônimo | Se nada for liberado, topa um case 100% anônimo ("indústria de processos", "frota de instrumentos de medição", sem marca e sem números reais)? | Topar: o case continua viável com decisões e processo, não com dados. |

### E. Peças e canais — apoio ao plano da Etapa 3 (pode responder depois)

| # | Pergunta | Opções / "(sugestão)" |
|---|---|---|
| E1 | Quais peças você quer no portfólio? | Documentação didática / página de portfólio / storytelling / posts LinkedIn / carrossel / newsletter ou blog / todas. |
| E2 | Onde o portfólio será publicado? | GitHub Pages (público/privado), Notion, site próprio, LinkedIn, outro. Isso muda o que é seguro mostrar. |
| E3 | Você tem capturas de tela do relatório final no Power BI? | Nos arquivos há capturas **dos protótipos**, não do PBIP final. Se puder gerar/fornecer, ajuda muito o case. |
| E4 | Há material de "antes/depois" que você queira usar? | Televe alguma tela antiga, planilha semana (anonimizada) ou captura do estado inicial? |

---

## Como responder

Responda em português citando os números (ex.: "A1: recrutadores; A2: analista de BI sênior; D4: não; D5: não"). O Claude registra as respostas aqui com a data, mantém `(sugestão)` separado de decisão e só então habilita a Etapa 3.

- "Não sei" é resposta válida: vira sugestão explícita ou pendência — nunca é preenchido com palpite.
- Se quiser liberar apenas parte de um item (ex.: "números arredondados, sem datas"), escreva exatamente esse limite.
- Qualquer resposta aqui pode ser revisada depois; o que não pode é publicar sem ela.
