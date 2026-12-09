# Plano de publicação via App — Dashboard Consumo Pintura

> Etapa 7. Preencha com o usuário e a TI; complementa `templates/governance-plan-tmpl.md` (que é o resumo final). **Nada é publicado, compartilhado ou alterado enquanto o gate de QA e as respostas da TI não chegarem.**
> Legenda: **[F#]** fato conferido na documentação oficial (cite a fonte no fim) · **[S#]** suposição a confirmar num teste · **[P#]** fato conferido nos arquivos do projeto.

## 0. O que foi conferido no projeto

| # | Achado | Consequência |
|---|---|---|
| P1 | {fontes das consultas: só SharePoint Online? algum arquivo local?} | {uma credencial só? precisa de gateway?} |
| P2 | {onde aparecem `TODAY()` / `DateTime.LocalNow()`} | {ver D8 (fuso UTC)} |
| P3 | {`pages.json` › `activePageName`} | {deixar a página inicial ativa antes de publicar} |
| P4 | {configurações do relatório: filtros persistentes, exportação} | {D9} |
| P5 | {indicador "Estado Inicial" existe?} | {validar no serviço} |
| P6 | {algum segmentador de data de referência de teste ficou nas páginas?} | {risco de o relatório "congelar" numa data} |
| P7 | {`publicCustomVisuals` e visuais de terceiros usados} | {argumento para a TI: certificado, sem chamadas externas} |
| P8 | {RLS?} | {não se aplica / mapear papéis} |
| P9 | {público e cadência do brief} | {define licença e agendamento} |

## 1. Decisões (usuário e TI)

### D1. Licença
Opções: **A** Pro por usuário (autor e leitores com Pro/PPU; pode custar zero se o tenant tem M365 E5) · **B** PPU (todos com PPU; raramente compensa) · **C** workspace em capacidade Premium P/Fabric F64+ já existente (leitor sem licença; capacidade abaixo de F64 não libera leitor gratuito). Recomendação *(sugestão)*: A se autor e leitores já têm Pro/E5; C só se a TI já tem capacidade. **Decisão:** {…}

### D2. Workspaces
**A** um só + App · **B** dois: `Dashboard Consumo Pintura [Dev]` (só o autor, agendamento desligado) e produção (+ App) *(sugestão)* · **C** Deployment Pipeline (exagero para poucos usuários). **Decisão:** {…}

### D3. Quem acessa
Grupo de segurança do Entra ID como público do App *(sugestão)*; administrador = dono + 1 reserva; no App desligar cópia, compartilhamento do modelo e criação de conteúdo. **Decisão:** {grupo / quem cria}

### D4. Política de visuais do AppSource (Deneb) — **bloqueante**
Fatos: a configuração de locatário "Permitir visuais criados usando o SDK do Power BI" controla `.pbiviz` e AppSource e vem **desabilitada** por padrão; "Adicionar e usar apenas visuais certificados" admite o Deneb (certificado); valem **só no serviço** (o Deneb funcionar no Desktop não prova que roda no serviço); o admin pode pôr só o Deneb no **repositório organizacional**. Opções para a TI: **A** configuração já ligada · **B** só o Deneb no repositório organizacional (testar que o relatório renderiza com a versão do repositório) · **C** bloqueado → plano B (visuais nativos). **Decisão:** {…}

### D5. Gateway
Fonte 100% nuvem (SharePoint Online) = sem gateway; fonte local ou política de rede restritiva = precisa. **Decisão:** {…}

### D6. Credencial da fonte (OAuth2)
Semantic model › Configurações › Credenciais da fonte de dados › OAuth2, privacidade Organizacional. **A** conta do dono + administrador reserva · **B** conta de serviço da TI · **C** entidade de serviço (suporte do conector a confirmar). Credencial inválida desliga o agendamento na primeira falha desse tipo. **Decisão:** {…}

### D7. Atualização agendada
Pro: até 8 horários/dia, no fuso escolhido na tela de agendamento; início até 15 min (às vezes 1 h) depois do horário; **4 falhas seguidas desligam** o agendamento; **2 meses sem ninguém abrir o relatório pausam**. Notificação de falha para o dono + reserva. Tabelas calculadas com `TODAY()` só recalculam na atualização. **Decisão:** {horários, fuso}

### D8. Fuso UTC
No serviço `NOW()`/`TODAY()`/`DateTime.LocalNow()` devolvem **UTC**: em UTC−3, das 21:00 às 23:59 locais o serviço já está no dia seguinte (itens que vencem "hoje" já contam como vencidos; Desktop e serviço divergem). Correção *(sugestão)* para fuso fixo sem horário de verão:

```dax
Hoje =
VAR AgoraLocal = UTCNOW() - 3 / 24
RETURN DATE(YEAR(AgoraLocal), MONTH(AgoraLocal), DAY(AgoraLocal))
```
Use `[Hoje]` na data de referência; em tabelas calculadas repita a expressão em linha; no M: `DateTime.Date(DateTimeZone.RemoveZone(DateTimeZone.UtcNow()) - #duration(0,3,0,0))`. Teste às 21:00 e às 09:00. **Decisão:** {aplicar antes de publicar | aceitar o risco por escrito}

### D9. Página inicial, filtros persistentes e opções
Abrir na página inicial (salvar o Desktop nela ou regerar); filtros persistentes: desligar para todos abrirem no estado inicial *(sugestão)*; exportação de dados: resumida/nenhuma; Copilot no App: desligar até haver decisão; rótulo de sensibilidade: perguntar à TI. **Decisão:** {…}

## 2. Mensagem para a TI (pronta)

> **Assunto:** Power BI: liberação do visual Deneb e publicação de um App (Dashboard Consumo Pintura)
>
> Olá, equipe de TI,
>
> Vou publicar no Power BI Service um relatório (Dashboard Consumo Pintura; até {n} usuários; fonte: um Excel no SharePoint). Preciso confirmar:
> 1. **Visual Deneb (AppSource):** certificado pela Microsoft, código aberto (MIT), sem acesso a serviços externos. A configuração "Permitir visuais criados usando o SDK do Power BI" está habilitada? Se não, é possível adicionar só o Deneb ao repositório de visuais organizacionais?
> 2. **Licença:** eu e os leitores temos Power BI Pro (ou M365 E5)? Existe capacidade Premium/Fabric F64+?
> 3. **Workspace e grupo:** posso criar dois workspaces ([Dev] e produção) e o grupo de segurança do público do App?
> 4. **Atualização:** OAuth2 no SharePoint Online, sem gateway; com a minha conta ou há conta de serviço recomendada? Alguma política impede o serviço de ler o site?
> 5. **Rótulo de sensibilidade:** é obrigatório? Qual?
>
> Obrigado, {nome}

## 3. Passo a passo (quando o gate passar)

**Pré-condições:** QA com PASS ou CONCERNS aceito; respostas da TI em D1/D4; D8 resolvida; pendências "validar no Desktop" fechadas; backup em `_backup/<data>-publicacao/`.

1. **Desktop:** Atualizar (pela fonte oficial) e conferir os números de `qualidade/referencia-validacao.md`; nenhum segmentador de teste salvo; indicador "Estado Inicial" gravado com a página limpa; página inicial ativa; decisão de filtros persistentes; Salvar; Publicar no `[Dev]`.
2. **Serviço `[Dev]`:** credencial OAuth2 → Atualizar agora → histórico sem erro.
3. **Validar no `[Dev]`** (tabela 3.9). Se o Deneb não renderizar, parar e voltar à TI.
4. Publicar em **produção**; repetir credencial (cada modelo tem a sua), Atualizar agora, agendamento (D7), rótulo de sensibilidade.
5. **Criar o App:** nome, descrição de 1 linha, logo, cor da marca, contato e suporte; só o relatório; público = grupo de D3; sem cópia/compartilhamento/criação; Publicar app; copiar o link.
6. **Piloto** com 1–2 usuários que não são membros do workspace; **comunicação** curta no canal da equipe (link, o que cada página responde, a quem perguntar).
7. **Atualizações futuras:** `[Dev]` → validar → produção → **Atualizar app** (conteúdo novo entra oculto até ser marcado).

### 3.9 Testes no serviço

| Teste | Esperado |
|---|---|
| Números = Desktop no mesmo dia, após a mesma atualização | Iguais (diferença só se a fonte mudou) |
| Deneb carrega nas páginas, num navegador comum | Sem "visual não permitido"; animações terminam |
| Filtro cruzado, Ctrl+clique, 2º clique limpa | Igual ao Desktop |
| "Limpar filtros" / Estado Inicial | Volta ao estado gravado |
| Navegação (menu, cartões, logo) | Navega |
| Abrir o App em janela anônima | Abre na página inicial |
| Fuso: abrir às 21:00–23:59 e às 09:00 | Mesma data nos dois (com D8 aplicada) |
| Agendamento no dia seguinte | Rodou, sem erro |
| Usuário fora do grupo | Pedido de acesso |

## 4. Riscos e plano B

| Risco | Mitigação / plano B |
|---|---|
| Tenant bloqueia o Deneb | B1: só o Deneb no repositório organizacional. B2: refazer em nativo com o mesmo modelo (exige protótipo aprovado). Distribuir PBIX solto foi rejeitado (Artigo VII) |
| Licença indisponível | Aguardar a TI; não usar "Publicar na Web" |
| Credencial inválida | Administrador reserva, 2º e-mail de notificação, conta de serviço |
| Cabeçalho da planilha alterado | Avisar quem edita; corrigir e Atualizar agora; reativar o agendamento |
| Inatividade de 2 meses | O dono abre o App ao menos 1× por mês |
| Fuso UTC sem D8 | Aplicar D8; não agendar entre 21:00 e 24:00 |
| Timer do Vega/animação no serviço | Zerar as constantes de duração no gerador e regerar |
| Filtros persistentes confundem | Desligar; botão "Limpar filtros" |

## Fontes oficiais consultadas

{liste as páginas da documentação Microsoft com a data de consulta — uma por [F#]}
