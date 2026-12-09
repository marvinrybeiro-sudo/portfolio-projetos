# Plano de publicação via App: Central de Balanças (Etapa 7)

**Data:** 26/10/2026 · **Status:** Rascunho. A publicação está bloqueada até o gate de QA (etapa 6) passar e a TI responder sobre o Deneb e a licença.
**Escopo:** semantic model + relatório `testepbip` (4 páginas: Início, Visão Operacional, Simulação, Como usar), fonte única `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` no SharePoint Online, visuais Deneb (AppSource).
**Nada foi publicado, compartilhado nem alterado.** Este documento só prepara a publicação.

Legenda: **[F#]** = fato conferido na documentação oficial (fontes no fim). **[S#]** = suposição ou comportamento a confirmar num teste. **[P#]** = fato conferido nos arquivos do projeto em 26/10.

## 0. O que foi conferido no projeto (26/10)

| # | Achado | Consequência |
|---|---|---|
| P1 | As 4 consultas de dados (`Fato_Balanca_Calibracao`, `Fato_Peso_Calibracao`, `Dim_Area_Diretoria`, `Fato_Atividade`) usam só `SharePoint.Contents("https://contoso.sharepoint.com/teams/CentralBalancasEmpX")`. Não há `File.Contents`, `Web.Contents` nem banco local | Fonte 100% nuvem, com **uma credencial só** (o site). |
| P2 | `TODAY()` aparece em `[Data de Referência]` (medida, `_Medidas.tmdl`), em `Atividade_Ocorrencia` (tabela calculada: `Limite` e `Historico`) e em `Param_Periodo` (tabela calculada). `DateTime.LocalNow()` aparece em `Dim_Calendario` (M) | Ver D8 (fuso). |
| P3 | `pages.json` está com `activePageName` = `a1c0b2a1ad0e5e1a0004` (**Simulação**), não Início. O Desktop gravou a última página aberta | Antes de publicar: deixar **Início** ativa (passo 1.3). |
| P4 | `report.json` › `settings`: não há configuração de filtros persistentes (vale o padrão do serviço: usuário **salva** os próprios filtros [F9]); `exportDataMode` = `AllowSummarized` | Ver D9. |
| P5 | O indicador **"Estado Inicial"** existe (`bookmarks/6f75e45197e60d500e25`), foi gravado na Visão Operacional (`activeSection` …0001), com opções padrão | Validar no serviço (seção 3.9). |
| P6 | Nenhuma página tem segmentador de `Param_Data_Referencia` | Não há risco de o relatório publicado "congelar" numa data. |
| P7 | `publicCustomVisuals` = `deneb7E15AEF80B9E4D4F8E12924291ECE89A` (Deneb do AppSource, não visual organizacional). As specs não carregam URL externa: o único `http` é o `$schema` | Bom argumento para a TI: o Deneb é certificado e não chama serviços externos [F2]. |
| P8 | Sem RLS: o brief aprovado em 14/10 diz que todos os usuários autorizados veem tudo | O item de RLS do checklist fica "não se aplica". |
| P9 | Público do brief: **até 10 pessoas** (gestores e equipe operacional), consulta semanal, atualização desejada diária | Define a licença (D1) e o agendamento (D7). |

## 1. Decisões (usuário e TI)

### D1. Licença: **depende da TI e do usuário**

| Opção | O que exige | Custo (preço de lista, US$, plano anual [F5]) | Impacto |
|---|---|---|---|
| **A. Pro por usuário** (workspace compartilhado) | Autor **e todos os leitores** com Pro ou PPU [F4] | US$ 14/usuário/mês. 10 pessoas ≈ US$ 140/mês. **Pode custar zero** se a EmpresaX já tiver Microsoft 365 **E5** (que inclui o Pro [F5]) | Até 8 atualizações agendadas/dia, até 2 h cada [F6] (o modelo é pequeno). Atende. |
| B. PPU (Premium por usuário) | **Todos**, leitores inclusive, com PPU [F3] | US$ 24/usuário/mês ≈ US$ 240/mês | 48 atualizações/dia [F7]. Não há ganho real neste projeto. |
| C. Workspace numa capacidade **Premium P ou Fabric F64+ já existente** | A TI atribuir o workspace à capacidade. O autor continua precisando de Pro/PPU | Custo marginal zero se a capacidade já existe. Comprar uma F64 para 10 pessoas é desproporcional (milhares de US$/mês; ver preços do Fabric) | Leitores **sem licença** podem ver o App [F4]. 48 atualizações/dia. Capacidade **abaixo de F64** não libera leitor gratuito [F3][F4]. |

**Recomendação:** **A** se o autor e os leitores já tiverem Pro/E5 (é o caso mais comum em tenant corporativo, **[S1] a confirmar**). Usar **C** só se a TI já tiver capacidade e preferir hospedar lá. B não compensa.

### D2. Workspaces: **usuário decide; a TI pode precisar criar**

| Opção | Prós | Contras |
|---|---|---|
| A. Um workspace + App | Simples. O App só muda quando alguém clica "Atualizar app" [F8] | O **modelo semântico é o mesmo**: republicar o modelo com erro afeta o App na hora [S2] |
| **B. Dois workspaces: `Central de Balanças [Dev]` (só o autor) e `Central de Balanças` (produção + App)** | Testa modelo e visuais no serviço antes dos usuários (Artigo VII). Sem custo extra | Publicar duas vezes (Desktop › Publicar em cada um) e configurar credencial e agendamento em cada um |
| C. Deployment Pipeline (Dev › Test › Prod) | Promoção controlada | Mais configuração. Requisito de licença/capacidade **a confirmar** com a TI [S3]. Exagero para 10 usuários |

**Recomendação:** **B**. No `[Dev]`, agendamento desligado (atualizar só sob demanda).

### D3. Quem acessa: **usuário decide; a TI cria o grupo**

- **Recomendação:** um **grupo de segurança do Entra ID** (ex.: `PBI-CentralBalancas-Leitores`) como público do App. Ninguém do público como membro do workspace.
- Workspace de produção: **Administrador** = dono + 1 reserva (para assumir credencial e agendamento). Sem Membro nem Colaborador por enquanto.
- No App: **desligar** "Permitir que os usuários façam uma cópia", "compartilhar semantic model", "criar conteúdo com o semantic model" e "acesso a conteúdo oculto" [F8]. Sem instalação automática (depende de permissão do admin [F8]); enviar o link.
- Não é preciso dar aos leitores acesso ao SharePoint: em Import os dados vêm com a credencial do modelo ([S4], conferir no piloto).

### D4. Política de visuais do AppSource (Deneb) no tenant: **depende da TI (bloqueante)**

Fatos [F1]:
- A configuração de locatário **"Permitir visuais criados usando o SDK do Power BI"** controla os `.pbiviz` e os visuais do **AppSource**. Ela vem **desabilitada por padrão** e não afeta o **repositório organizacional**.
- **"Adicionar e usar apenas visuais certificados"**: com ela ligada, só renderizam visuais certificados. O Deneb é certificado [F2] e continuaria funcionando enquanto mantiver a certificação.
- Essas configurações valem **só no serviço**. No Desktop quem manda é a política de grupo (`EnableCustomVisuals`, padrão 1). **O Deneb ter funcionado no Desktop em 20/10 não prova que ele roda no serviço.**
- O admin pode pôr o Deneb no **repositório organizacional** (Visuais organizacionais › Adicionar › Do AppSource). Isso vale mesmo com a configuração de SDK desligada, e o visual se atualiza sozinho.

| Opção para a TI | Impacto |
|---|---|
| A. Configuração de SDK já ligada (organização toda ou grupo que inclua autor e leitores) | Nada a fazer |
| **B. Pôr só o Deneb no repositório organizacional** | Libera **um** visual certificado, sem abrir o AppSource inteiro. **[S5]:** confirmar que o relatório, que referencia o Deneb público (`publicCustomVisuals`), renderiza com a versão do repositório **sem trocar o visual** (teste no `[Dev]`) |
| C. Bloqueado e sem exceção | Plano B da seção 4 (refazer os visuais em nativo) |

**Recomendação:** pedir **A ou B**. Se a TI escolher B, fazer o teste [S5] antes de qualquer outra coisa. As demais configurações de visuais não são necessárias e podem ficar como estão: downloads de visuais, SSO do AppSource, armazenamento local.

### D5. Gateway: **não precisa**

O SharePoint Online é fonte de nuvem: modelos com fonte de nuvem não exigem gateway quando o serviço alcança a fonte diretamente, e a credencial vai em **Credenciais da fonte de dados** [F6]. O projeto não tem fonte local [P1]. Só passaria a precisar se alguma consulta voltasse a ler arquivo local ou se uma política de rede/acesso condicional da TI impedisse o serviço de chegar ao SharePoint. Isso é raro; perguntar no e-mail ([S6]).

### D6. Credencial da fonte (OAuth2): **usuário decide; a TI opina**

- No serviço: semantic model › Configurações › **Credenciais da fonte de dados** › site `https://contoso.sharepoint.com/teams/CentralBalancasEmpX` › **OAuth2** (conta organizacional), nível de privacidade **Organizacional**.
- A credencial fica guardada no modelo, do dono que a configurou [F7]. Se ela ficar inválida (senha trocada, conta desativada, sessão revogada), o serviço **desliga o agendamento** na primeira falha desse tipo [F7].

| Opção | Prós | Contras |
|---|---|---|
| **A. Conta do dono (usuário)** + 1 administrador reserva que pode "assumir" o modelo | Imediato | A atualização para se a conta mudar ou o dono sair |
| B. Conta de serviço da TI com leitura no site | Não depende de pessoa | Muitas empresas não liberam conta compartilhada. Precisa de aprovação |
| C. Entidade de serviço (service principal) | Ideal em empresa grande | **[S7] Suporte do conector SharePoint a service principal não confirmado.** Perguntar à TI |

**Recomendação:** **A** agora, B se a TI oferecer. Em qualquer caso, pôr um 2º e-mail em "Enviar e-mail a estes contatos quando a atualização falhar" [F6].

### D7. Atualização agendada e horários: **usuário decide**

Fatos: no Pro são até 8 horários/dia, no fuso escolhido na própria tela de agendamento [F6]. A atualização começa até 15 min depois do horário, às vezes até 1 h, e pode começar 5 min antes [F7]. **Quatro falhas seguidas desligam o agendamento** [F7]. **Dois meses sem ninguém abrir o relatório pausam o agendamento** [F7].

- **Recomendação:** fuso **(UTC−03:00) Brasília** (ou "Cayenne, Fortaleza"; os dois são UTC−3 sem horário de verão [S8]). Atualizar **todo dia às 06:00 e às 12:00**; acrescentar **17:00** se a planilha costuma ser editada à tarde. Nunca agendar **entre 21:00 e 23:59** enquanto D8 não for aplicada.
- As medidas de prazo usam `TODAY()` na hora da consulta: a situação muda de dia mesmo sem atualização. Já as tabelas calculadas (`Atividade_Ocorrencia`, `Param_Periodo`) e o `Dim_Calendario` são recalculados **só na atualização**. A margem de `Atividade_Ocorrencia` (+371 dias contra horizonte de 364) aguenta cerca de **7 dias sem atualização** antes de a Simulação de 52 semanas perder as últimas ocorrências [P2].
- Uma falha esperada: cabeçalho alterado na planilha (`ColunasObrigatorias`) ou duas abas de áreas. A notificação por e-mail avisa. Corrigir a planilha e clicar **Atualizar agora**.

### D8. Fuso UTC: **usuário aprova; correção NÃO aplicada**

**Fato [F10]:** no serviço, `NOW()` (e portanto `TODAY()`) devolve **UTC**. `DateTime.LocalNow()` no M devolve a hora do sistema que roda a consulta, e no serviço isso também é UTC ([S9], o mesmo comportamento é amplamente relatado; confirmar no teste 3.9). São Luís fica em UTC−3, então **das 21:00 às 23:59 locais o serviço já está no dia seguinte**.

| Onde | Quando pesa | Efeito entre 21:00 e 23:59 (hora de São Luís) |
|---|---|---|
| `[Data de Referência]` (medida, toda consulta) | Uso à noite. **A EMPRESAX opera 24 h**: turnos noturnos são plausíveis | Ativo que vence **hoje** já conta como **Vencido**; "Dias até" mostra −1 em vez de 0; domingo à noite "Esta semana" passa para a semana seguinte; `[Fim do Horizonte]` e `[Início do Futuro]` avançam 1 dia; ocorrência de hoje vira "Atrasada" na Simulação. **Desktop e serviço mostram números diferentes** |
| `Atividade_Ocorrencia`, `Param_Periodo` (tabelas calculadas, na atualização) | Só se a atualização rodar das 21:00 às 23:59 | Janela de passado/futuro deslocada 1 dia (impacto baixo) |
| `Dim_Calendario` (M, na atualização) | Idem | "Hoje" incluído 1 dia adiantado (inofensivo) |

**Correção proposta** (São Luís não tem horário de verão [S8], então um deslocamento fixo de −3 h resolve). O resultado é o mesmo no Desktop e no serviço, porque `UTCNOW()` é UTC nos dois:

```dax
/// Hoje em São Luís (UTC−3, sem horário de verão). Igual no Desktop e no serviço.
measure 'Hoje' =
    VAR AgoraLocal = UTCNOW() - 3 / 24
    RETURN DATE(YEAR(AgoraLocal), MONTH(AgoraLocal), DAY(AgoraLocal))

measure 'Data de Referência' =
    VAR DataSelecionada = SELECTEDVALUE(Param_Data_Referencia[Data])
    RETURN COALESCE(DataSelecionada, [Hoje])
```

- `Atividade_Ocorrencia` e `Param_Periodo`: trocar `TODAY()` pela mesma expressão em linha (`VAR AgoraLocal = UTCNOW() - 3/24 VAR Hoje = DATE(YEAR(AgoraLocal), MONTH(AgoraLocal), DAY(AgoraLocal))`). Não referenciar a medida dentro da tabela calculada.
- `Dim_Calendario` (M): `Hoje = DateTime.Date(DateTimeZone.RemoveZone(DateTimeZone.UtcNow()) - #duration(0, 3, 0, 0))`. Evitar `Date.From(datetimezone)`, que converte para o fuso local do sistema (no serviço, UTC).
- Implementação: agente de modelo, com backup em `_backup/<data>-fuso-utc3/` e o Desktop fechado. Atualizar `templates/measures-catalog-tmpl.md`. A conferência às 21:00 e às 09:00 está em 3.9.
- Recomendação: **aplicar antes da publicação**. São três pontos no modelo, sem impacto em visual.

### D9. Página inicial, filtros persistentes e opções do relatório: **usuário decide**

- **Abrir na Início:** o relatório abre na página que estava ativa ao salvar ([S10], comportamento padrão; conferir no piloto). Hoje essa página é a Simulação [P3]. Antes de publicar: abrir **Início** no Desktop e salvar, ou rodar `python -I deneb/gerar_pagina.py` com o Desktop fechado (o gerador grava `activePageName` = Início).
- **Filtros persistentes:** por padrão o serviço guarda os filtros e segmentadores de cada usuário e os reaplica na volta; isso faz pessoas diferentes verem estados diferentes [F9]. **Recomendação: desligar** ("Não permitir que os usuários finais salvem filtros neste relatório": Desktop › Arquivo › Opções › Configurações do relatório › Filtros persistentes). Assim todos abrem no **Estado Inicial** e a Simulação volta a 12 sem. / 1 técnico / 7 h / 5 h. O botão "Limpar filtros" continua valendo. Alternativa: manter ligado, se o usuário quiser que cada um reabra onde parou.
- **Exportar dados:** hoje é "dados resumidos" [P4]. Manter (lista de TAGs para planejamento), ou "nenhum" se a área não quiser exportação.
- **Copilot no App:** vem ligado por padrão [F8]. Recomendação: **desligar** em Configurações avançadas › "Mostrar Copilot na navegação do app" até haver decisão de uso.
- **Rótulo de sensibilidade (Purview):** perguntar à TI se é obrigatório. Sugestão: "Interno/Uso interno".

## 2. Mensagem para a TI (pronta)

> **Assunto:** Power BI: liberação do visual Deneb e publicação de um App (Central de Balanças, EMPRESAX)
>
> Olá, equipe de TI,
>
> Vou publicar no Power BI Service um relatório de controle de calibração de balanças e pesos (até 10 usuários da EMPRESAX, fonte: um Excel no SharePoint `teams/CentralBalancasEmpX`). Antes, preciso confirmar:
>
> 1. **Visual Deneb (AppSource):** o relatório usa o visual **Deneb** (certificado pela Microsoft, código aberto MIT, ID `deneb7E15AEF80B9E4D4F8E12924291ECE89A`). Visuais certificados não acessam serviços externos. A configuração de locatário "Permitir visuais criados usando o SDK do Power BI" está habilitada para nós? Se não estiver, é possível **adicionar só o Deneb ao repositório de visuais organizacionais** (Do AppSource)? "Somente visuais certificados" não atrapalha.
> 2. **Licença:** eu e os leitores temos Power BI **Pro** (ou M365 E5)? Existe capacidade **Premium/Fabric F64+** onde o workspace possa ficar?
> 3. **Workspace e grupo:** posso criar dois workspaces (`Central de Balanças [Dev]` e `Central de Balanças`), ou vocês criam? Podem criar o grupo de segurança `PBI-CentralBalancas-Leitores` para o público do App?
> 4. **Atualização:** a atualização agendada vai usar OAuth2 no SharePoint Online, sem gateway. Pode ser com a minha conta, ou há conta de serviço/entidade de serviço recomendada? Alguma política impede o serviço do Power BI de ler o site?
> 5. **Rótulo de sensibilidade:** é obrigatório? Qual usar?
>
> Obrigado,
> {nome}, Calibração/Metrologia

## 3. Passo a passo da publicação (quando o gate passar)

**Pré-condições (todas):** checklist de QA com PASS ou CONCERNS aceito; resposta da TI em D1/D4; D8 aplicada (ou o risco aceito por escrito); itens "A validar no Desktop" das etapas 6b–6e fechados; backup em `_backup/<data>-publicacao/`.

1. **Desktop**
   1. Abrir `testepbip`, **Página Inicial › Atualizar** (pelo SharePoint) e conferir os números da seção 3.9 no próprio Desktop.
   2. Confirmar que nenhum segmentador ficou com valor de teste (data de referência, período). Segmentadores da Simulação em 12/1/7/5 e indicador "Estado Inicial" gravado com a página limpa.
   3. Deixar a página **Início** ativa [P3] e aplicar a decisão de filtros persistentes (D9). **Salvar.**
   4. **Arquivo › Publicar** › workspace **`Central de Balanças [Dev]`**.
2. **Serviço, `[Dev]`:** semantic model › Configurações › Credenciais › SharePoint › **OAuth2**, privacidade Organizacional › **Atualizar agora** › conferir o **Histórico de atualizações** (sem erro nem aviso).
3. **Validar no `[Dev]`** (lista da seção 3.9). Se o Deneb não renderizar, parar e voltar à TI (D4).
4. **Desktop › Publicar** de novo, agora em **`Central de Balanças`** (produção).
5. **Produção:** credencial OAuth2 (repetir: cada modelo tem a sua), **Atualizar agora**, **agendamento** (D7: fuso UTC−3, 06:00 e 12:00, notificação para o dono + reserva). Atribuir rótulo de sensibilidade, se a TI exigir.
6. **Criar o App** (workspace › Criar app):
   - *Configuração:* nome "Central de Balanças", descrição de 1 linha, logo EMPRESAX, cor `#0057A5` (azul EMPRESAX do tema; decisão 3 do design system, 23/10/2026), contato do dono e link de suporte (canal do Teams). Configurações avançadas: sem cópia de relatórios, sem acesso a conteúdo oculto, Copilot conforme D9.
   - *Conteúdo:* só o relatório. Não há painéis nem links.
   - *Público:* um público com o grupo de D3. Em Avançado: **sem** compartilhar e **sem** criar conteúdo.
   - **Publicar app** › copiar o link.
7. **Piloto:** 1 ou 2 usuários do público, que **não** sejam membros do workspace, abrem pelo link (seção 3.9).
8. **Comunicação:** mensagem curta no canal do Teams da equipe (link do App, o que cada página responde, quem procurar). Apontar a página "Como usar".
9. **Depois de publicar, conferir:**

| Teste | Como | Esperado |
|---|---|---|
| Números | Comparar o serviço com o Desktop **no mesmo dia, após a mesma atualização** (a planilha muda). Referência de 22/10 em `CLAUDE.md`: 60 balanças e 328 pesos ativos; ref. 22/10: balanças 12 venc. / 4 até 30 / 44 em dia, pesos 13 / 57 / 258 | Serviço = Desktop. Diferença só se a planilha mudou |
| Simulação | 12 semanas, 1 técnico, 7 h / 5 h | Os números de `CLAUDE.md` para a referência do dia (22/10: 173 HH, capacidade 480, saldo +307, atrasadas 37/193 HH, 0 semanas acima) |
| Deneb carrega | Abrir as 4 páginas pelo App, num navegador comum | Nenhum "visual não permitido / não disponível". Animações de entrada terminam (se o timer não rodar: `DURACAO_*` = 0, ver `CLAUDE.md`) |
| Filtro cruzado | Cartão "Vencidas" › árvore, agenda e lista; clique numa balança da árvore; Ctrl+clique; área REFINARIA (mais de 50 pontos, `{limit: 2500}`); 2º clique limpa | Igual ao Desktop. Segmentador de período filtra só agenda e lista |
| Busca por TAG e compartilhados | TAG de balança | Balança + pesos, inclusive os "(compartilhado)" |
| "Limpar filtros" / Estado Inicial | Filtrar tudo › botão | Volta ao estado gravado (vai para a Visão Operacional [P5]) |
| Navegação | Menus, cartões da Início, logo › Início | Navega. Botões transparentes alinhados |
| Página inicial | Abrir o App num navegador anônimo | Abre na **Início** |
| Filtros persistentes | Filtrar, fechar, reabrir | Conforme D9 (desligado = volta ao estado inicial) |
| **Fuso UTC** | Abrir às **21:00–23:59** (hora de São Luís) e de novo às 09:00. Comparar a data dos cartões (intervalo a partir de `[Data de Referência]`) e "Dias até" de um ativo conhecido | **Sem D8:** à noite, data +1 (confirma F10/S9). **Com D8:** mesma data nos dois horários |
| Agendamento | Dia seguinte, histórico de atualizações | Rodou nos horários (tolerância de até 1 h [F7]), sem erro |
| Desempenho | Abrir cada página (cache frio) | Abre em poucos segundos. A Início com animação em loop não trava o navegador |
| Acesso | Usuário fora do grupo abre o link | Pedido de acesso (fluxo padrão do App [F8]) |

**Atualizações futuras:** publicar no `[Dev]`, validar, publicar na produção e então **Atualizar app**. Conteúdo novo entra **oculto** para o público até ser marcado [F8]. Remover o relatório do App apaga os indicadores pessoais dos usuários [F8].

## 4. Riscos e plano B

| Risco | Prob. | Impacto | Mitigação / plano B |
|---|---|---|---|
| **Tenant bloqueia o Deneb** (o padrão da configuração de SDK é desabilitado [F1]) | Média | Alto: as 4 páginas usam Deneb | **B1:** pedir só o Deneb no repositório organizacional (D4-B) e testar [S5] no `[Dev]`. **B2 (fallback do ADR-001):** refazer em nativo com o **mesmo modelo** e as mesmas medidas: árvore › Matriz com `Hierarquia_Ativos`; cartões › cartões nativos + botões/indicadores para filtrar por situação (`Situacao_Prazo`); agenda › colunas empilhadas por semana; lista › tabela com formatação condicional; Simulação › colunas + linha de capacidade; Início › cartões e botões. Perde-se animação, marca "(compartilhado)", rolagem lateral e parte do destaque de seleção. **Exige protótipo HTML aprovado antes** (regra de 21/10). **B3:** distribuir PBIX ou HTML solto foi **rejeitado** (Artigo VII) |
| Licença indisponível | Média | Bloqueia | Sem licença não há App: aguardar a TI. Não usar "Publicar na Web" (dados públicos) |
| Credencial OAuth2 inválida (senha, saída do dono, sessão revogada) | Média | Atualização para e o agendamento desliga [F7] | Administrador reserva, 2º e-mail de notificação, conta de serviço se a TI oferecer (D6) |
| Planilha alterada (cabeçalho, aba duplicada `Dim_Area_Diretoria`/`ÁREAS E DIRETORIAS`) | Média | Atualização falha (intencional: `ColunasObrigatorias`); 4 falhas desligam o agendamento [F7] | Avisar quem edita a planilha. Corrigir e clicar "Atualizar agora". Reativar o agendamento |
| Inatividade de 2 meses | Baixa | Agendamento pausado [F7] | O dono abre o App ao menos 1 vez por mês. O e-mail de aviso chega ao dono |
| Fuso UTC (D8 não aplicada) | Alta (à noite) | Médio: números do serviço diferentes do Desktop entre 21 e 24 h | Aplicar D8. Até lá, não agendar entre 21 e 24 h |
| Atualização automática do Deneb no AppSource muda comportamento | Baixa | Médio | Specs versionadas em `deneb/` e testes com `vl-convert`. Conferir o relatório após avisos de versão |
| Timer do Vega ou animação em loop no serviço | Baixa/Média | Visual parado ou lento | Constantes `DURACAO_ENTRADA`, `DURACAO_HOME`, `ANIMAR_ILUSTRACAO` no gerador (zerar e regerar) |
| `__selected__` / filtro cruzado diferente no serviço | Baixa | Médio | Validado no Desktop em 20/10. Repetir no `[Dev]` antes da produção |
| Filtros persistentes mostram estado antigo | Média | Confusão ("os números não batem") | D9 (desligar), botão "Limpar filtros", "Redefinir para o padrão" do serviço |
| Relatório abre na Simulação | Alta se não corrigido [P3] | Baixo | Passo 1.3 |
| Divergência OneDrive × cópia de trabalho | Média | Versão errada publicada | Publicar a partir da cópia validada e copiar o `testepbip` de volta para o OneDrive (regra do `CLAUDE.md`) |

## 5. Plano de governança (template preenchido) e checklist

### Workspaces

| Workspace | Estágio | Acesso de edição |
|---|---|---|
| `Central de Balanças [Dev]` | Dev/Test | Dono (+ reserva) |
| `Central de Balanças` | Produção + App | Administradores: dono + reserva |

Deployment Pipeline: **não** (D2-B, publicação manual em dois workspaces).

### Distribuição

- Nome do App: **Central de Balanças**
- Quem recebe: grupo Entra `PBI-CentralBalancas-Leitores` (até 10 pessoas: gestores e equipe operacional). **Pendente:** lista de nomes (usuário) e criação do grupo (TI).
- Nível de acesso: **somente visualização** (sem build, sem cópia, sem compartilhamento).

### Gateway

- Fonte: SharePoint Online (nuvem) [P1]. **Não se aplica**: sem gateway [F6].

### Agendamento de atualização

- Frequência proposta: diária, 06:00 e 12:00 (UTC−3), +17:00 opcional. **Pendente:** confirmar horários (usuário). Teste no serviço ainda não feito.

### RLS

| Papel | Usuários/Grupos |
|---|---|
| Não se aplica (brief de 14/10: todos os autorizados veem tudo) | — |

### Certificação do dataset

Não: o modelo não será reutilizado por outros relatórios. Rever se surgir o relatório de WOs.

### Comunicação

- Público: os leitores do grupo · Canal: Teams da equipe (`CentralBalancasEmpX`) · Onde: link do App (após publicar) + página "Como usar".

### Responsável pela manutenção

- Dono: usuário (Gestor da área de Calibração/Metrologia; **nome a informar**). Reserva: **a definir**. Contato: canal do Teams.

**Status:** Draft · **Data de publicação:** a definir.

### Checklist de governança (gate da etapa 7), estado em 26/10/2026

| Item | Status | Depende de | Evidência / o que falta |
|---|---|---|---|
| 🔴 Workspaces por estágio | **Pendente** | Usuário (aprovar D2) + TI (criar, se o usuário não puder) | Proposta: `[Dev]` + produção |
| 🔴 Distribuição via App | **Pendente** | Licença (TI, D1) + grupo (TI, D3) + gate de QA | Passo a passo pronto (seção 3) |
| 🔴 Gateway, se houver fonte local | **Não se aplica** | — | Só SharePoint Online [P1][F6] |
| 🔴 Agendamento definido e validado | **Definido (proposta); não validado** | Usuário (horários) + publicação | Teste no histórico do serviço após publicar |
| 🔴 RLS mapeada no serviço | **Não se aplica** | — | Brief de 14/10 [P8] |
| 🔴 Dono definido | **Parcial** | Usuário | Dono = usuário. Falta o nome e um reserva |
| 🔴 Plano de governança preenchido | **Feito (rascunho)** | Usuário (aprovar) | Este documento |
| 🟡 Dataset certificado/promovido | **Não se aplica agora** | — | Sem reutilização |
| 🟡 Plano de comunicação | **Rascunho** | Usuário | Seção 3, passo 8 |

**Pré-requisitos de fora do checklist, mas bloqueantes:** gate de QA (`checklists/qa-checklist.md` ainda não formalizado), **política do Deneb (TI)**, **licença (TI)**, D8 (fuso) e D9 (página Início + filtros persistentes).

**Verdict atual: FAIL**, esperado: nada foi publicado. Passa a PASS quando a TI responder D1/D4, os workspaces e o App forem criados, o agendamento rodar sem erro e o dono e o reserva estiverem nomeados.

## Fontes oficiais (consultadas em 26/10/2026)

- **[F1]** Microsoft Learn: *Organizational visuals* (Fabric admin; atualizado em 01/09/2026). <https://learn.microsoft.com/fabric/admin/organizational-visuals>
- **[F2]** Microsoft Learn: *Certified Power BI visuals* (testes garantem que o visual não acessa serviços externos). <https://learn.microsoft.com/power-bi/developer/visuals/power-bi-custom-visuals-certified> · Deneb no AppSource: <https://appsource.microsoft.com/product/PowerBIVisuals/coacervolimited1596856650797.deneb>
- **[F3]** Microsoft Learn: *Power BI service features by license type* (24/08/2026). <https://learn.microsoft.com/power-bi/fundamentals/service-features-license-type>
- **[F4]** Microsoft Learn: *Publish a workspace app*, seção "Licenses for apps" (24/09/2026). <https://learn.microsoft.com/power-bi/collaborate-share/service-create-distribute-apps>
- **[F5]** Microsoft: *Power BI pricing* (Pro US$ 14, PPU US$ 24, usuário/mês, anual; Pro incluído no M365/O365 E5; preço de lista, o real aparece na compra). <https://www.microsoft.com/power-platform/products/power-bi/pricing>
- **[F6]** Microsoft Learn: *Data refresh in Power BI* (18/09/2026): fontes de nuvem sem gateway, 8 atualizações/dia no compartilhado, fuso local na tela de agendamento, 2 h de limite, notificações. <https://learn.microsoft.com/power-bi/connect-data/refresh-data>
- **[F7]** Microsoft Learn: *Configure scheduled refresh* (13/02/2026): 48/dia em PPU/capacidade, início em até 15 min (até 1 h), 4 falhas seguidas ou credencial inválida desligam o agendamento, pausa após 2 meses sem acesso. <https://learn.microsoft.com/power-bi/connect-data/refresh-scheduled-refresh>
- **[F8]** = [F4]: públicos, opções avançadas, Copilot ligado por padrão, conteúdo novo oculto, "Atualizar app", remoção apaga personalizações.
- **[F9]** Microsoft Learn: *Troubleshoot visualizations* (filtros persistentes ligados por padrão) e *Filters pane* (Redefinir para o padrão). <https://learn.microsoft.com/power-bi/visuals/power-bi-visualization-troubleshoot> · <https://learn.microsoft.com/power-bi/consumer/end-user-report-filter>
- **[F10]** Microsoft Learn: *NOW function (DAX)*: "In the Power BI Service, the result of the NOW function is always in the UTC timezone". <https://learn.microsoft.com/dax/now-function-dax>

**Suposições a confirmar:** S1 (licenças existentes), S2 (modelo compartilhado entre workspace e App), S3 (requisito de licença das pipelines), S4 (leitor não precisa de acesso ao SharePoint em Import), S5 (Deneb do repositório organizacional atende ao relatório sem trocar o visual), S6 (nenhuma política de rede bloqueia o serviço), S7 (service principal no conector SharePoint), S8 (São Luís em UTC−3 fixo, sem horário de verão), S9 (`DateTime.LocalNow()` = UTC no serviço), S10 (relatório abre na página ativa ao salvar).
