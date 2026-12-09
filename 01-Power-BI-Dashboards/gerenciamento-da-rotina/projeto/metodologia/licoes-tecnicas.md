# Lições técnicas — armadilhas já pagas e como evitá-las

Extraídas de um projeto real (controle de calibração de ativos, Power BI + SharePoint + Deneb). Cada item: **o que acontece → o que fazer**. Os que dependem de versão estão marcados; confira na sua instalação. Dados e nomes do projeto de origem foram removidos.

## 1. Ambiente e arquivos

| Armadilha | O que fazer |
|---|---|
| O Power BI Desktop falha ao abrir PBIP em caminhos com **mais de 260 caracteres** (OneDrive/SharePoint sincronizado costuma estourar) | Trabalhar numa **cópia em pasta curta** (ex.: `C:\Projetos\<nome>`); nomes curtos de arquivos e pastas no PBIP; no fim, copiar de volta só o PBIP e os documentos alterados |
| O Desktop **salva por cima** do que o gerador/agente gravou | Desktop fechado para gravar (`tasklist | findstr /i PBIDesktop` vazio); backup antes; comparar com o backup depois |
| Edição feita no editor do Deneb dentro do Desktop some na próxima geração | A spec em `deneb/*.json` é a fonte da verdade; copie de volta o que mudou no editor |
| Ao salvar, o Deneb grava `vega.version = '6.4.0'` em cada visual | O gerador repõe esse valor |
| Python sem `openpyxl` / sem permissão para instalar | Leitor de `.xlsx` próprio com `zipfile` + `xml.etree` (`qualidade/scripts/xlsx_lite.py`); rodar com `python -I` |
| Node.js bloqueado pela TI | Não é pré-requisito: Deneb não precisa; testar specs com `vl-convert` (wheel Python) |

## 2. Power Query / fonte (SharePoint, Excel)

| Armadilha | O que fazer |
|---|---|
| `SharePoint.Files(site)` lista o **site inteiro** → atualização lentíssima | `SharePoint.Contents` navegando pelos segmentos da pasta (passos `SegmentosPasta` → `ConteudoPasta`), localizar o arquivo pelo nome |
| `Table.NestedJoin` + `Table.RowCount` por linha (fato carregando "linha por linha") | Calcular uma lista de chaves válidas uma vez (`List.Buffer` da interseção) e testar com `List.Contains` |
| Ler o mesmo arquivo grande várias vezes | Uma consulta-base por arquivo; as demais referenciam; selecionar colunas e filtrar linhas cedo; tipar logo |
| Cabeçalho renomeado na planilha chega como coluna vazia, sem erro | **Trava `ColunasObrigatorias`**: lista de cabeçalhos essenciais por aba; falta = erro claro na atualização. Aceitar sinônimos (`ÁREA`/`AREA`) e marcar colunas opcionais como tal |
| Duas abas para a mesma dimensão (renomeada e antiga) | A consulta exige **exatamente uma**; duas = erro (sem prioridade implícita) |
| Flag de exclusão digitada de vários jeitos (`0`, `0,0`, `Não`, `N`, `FALSE`, espaço, **NBSP**) | Função única `EhMantenivel`-like que trata número, texto, booleano, espaço e NBSP; vazio com chave preenchida = incluído (sugestão; confirme) |
| Chaves com espaço/NBSP nas bordas | Aparar (`Text.Trim` + trocar `#(00A0)`) ao carregar; contar duplicatas depois de aparar |
| Valor padrão calculado (ex.: HH = pessoas × duração) não preenchia | `Table.ReplaceValue` recebe valor, não função; use coluna calculada/`Table.TransformColumns` |
| Pai/filho com mais de um pai na mesma célula | Regra explícita: um pai único liga; múltiplos/vazios = "Não vinculado" (ou tabela de compartilhados, se o usuário decidir) — nunca duplicar linhas |
| Fonte sem histórico (planilha sobrescrita) | Todo "passado" exibido é **simulação** (rotule); histórico real só com uma fato de execução (ex.: relatório de ordens) |

## 3. Modelo / TMDL / DAX

| Armadilha | O que fazer |
|---|---|
| **TMDL**: `///` (descrição) em **relacionamento** → o Desktop não abre ("A propriedade 'description' é desconhecida") | `///` só em tabela, coluna e medida; comentário de relacionamento vai para a documentação |
| Preservar IDs, fim de linha e codificação ao editar TMDL à mão | Backup, editar o mínimo, abrir no Desktop para validar |
| **Medida constante** (sem coluna de linha) numa lista **multiplica as linhas** | Guardar a constante com a medida de valor (`IF([HH] > 0, [Constante])`); sufixo `(Linha)` para medidas feitas para linhas |
| Segmentador/filtro de uma tabela desconectada não afeta medidas | `KEEPFILTERS` / `SELECTEDVALUE` / `TREATAS` conforme o caso; medidas de prazo com `KEEPFILTERS` respeitam filtros de página |
| **Dependência circular** ao criar coluna calculada que usa dimensão ligada por relacionamento novo | Usar medida com `REMOVEFILTERS()`/`LOOKUPVALUE`, ou calcular a coluna no M |
| Coluna calculada de chave (`ChaveAtivo`) | Chave técnica estável para relacionar fatos × hierarquia; não relacionar fatos entre si |
| `TODAY()` em tabela calculada só recalcula na atualização | Margem na janela (ex.: +371 dias) e/ou atualização diária; medidas recalculam a cada consulta |
| Calendário fixo 2020–2028 | Calendário **dinâmico** (menor data da fonte até a maior, incluindo hoje) + parâmetros derivados dele |
| Parâmetro "data de referência" salvo num segmentador publicado | Congela o relatório numa data. Nunca salvar segmentador de teste; usar só em página de QA |
| Bidirecional "para garantir que filtra" | Só com justificativa (ex.: busca por TAG filtrando a hierarquia); documentar |
| Filtro de área que passa por duas fatos | Passar pela hierarquia (dimensão achatada) em vez de relacionar fato × dimensão duas vezes |

## 4. Visuais Deneb / Vega

| Armadilha | O que fazer |
|---|---|
| Filtro cruzado: `@Campo` não funciona; limite de 50 pontos | `pbiCrossFilterApply(event, 'datum.Campo == _{Campo}_', {limit: 2500})` com `vega.selectionMode = 'advanced'` e `enableSelection = true`; `_{x}_` é trocado pelo valor do datum clicado; Ctrl/Shift+clique = seleção múltipla (conferido no código do Deneb 2.0.1) |
| Estado selecionado some ou fica errado (o Deneb pode **recriar a view** a cada filtro cruzado — issue #504 do Deneb) | Destaque a partir de `datum.__selected__ == 'on'`, com sinal interno só como reserva; segundo clique no mesmo item limpa; confirmar no Desktop |
| Animação de entrada repetindo a cada clique ou visual "invisível" se o timer do Vega não rodar | Sinais `t0`/`t` com timer de ~40 ms e `duracaoEntrada` (ms; **0 = estado final, sem animação**); constantes de duração no gerador para zerar e regerar; validar no Desktop **e** no serviço |
| Re-render a 25 quadros/s em ilustração em loop pesa | Limitar a uma página; constante `ANIMAR_ILUSTRACAO`; medir |
| Formato de número pt-BR no Deneb | d3-format com a localidade do Power BI; conferir separadores no Desktop |
| GUID do visual Deneb | `deneb7E15AEF80B9E4D4F8E12924291ECE89A`; propriedades válidas de `vega`: jsonSpec, jsonConfig, provider, version, logLevel, renderMode, enableTooltips, enableContextMenu, enableContextMenuSelector, enableHighlight, enableSelection, selectionMode, selectionMaxDataPoints, tooltipDelay |
| Deneb não navega entre páginas | Botões **nativos transparentes** por cima do desenho (fill 100% transparente; hover colorido a 92%), alinhados à geometria do desenho (uma só geometria no gerador) |
| Árvore expansível, rolagem e filtro cruzado | Em Vega (Deneb), não HTML Content; spike (etapa 4) antes de prometer |
| Testar sem Desktop | `vl-convert` (Python) renderiza o estado final e quadros intermediários (t0/t fixos) |

## 5. PBIR / PBIP / páginas

| Armadilha | O que fazer |
|---|---|
| Schemas do PBIR | Validar contra o schema publicado (a versão mais nova pode não estar publicada ainda; o projeto de origem usou o 2.13.0 para validar) |
| Página inicial errada no App | `pages.json` › `activePageName` = página inicial (o Desktop grava a última aberta); o gerador define |
| **Segmentador de valor único** só mostra caixa ou funil | Altura ≥ ~76 px (64 px mostrou o funil; ~100 px mostra o controle deslizante); parâmetros como **campo numérico**, sem slider |
| Texto do botão sumindo / botão não limpa | `show` fica fora do estado `default` nos objetos do `actionButton`; botão "Limpar filtros" = indicador **"Estado Inicial"** gravado no Desktop com a página limpa (o gerador procura o indicador pelo nome e liga o botão; sem ele, ação ClearAllSlicers) |
| Segmentador de período deve afetar só alguns visuais | `visualInteractions` NoFilter nos demais |
| Raio dos cantos em botão | Gravar em `shape` (`tileShape` + `roundEdge`); confirmar no Desktop se não foi descartado |
| Imagem da marca nítida | PNG a 4× do tamanho de uso, fundo transparente, caixa sem preenchimento interno |
| Gerador regrava a página inteira com nomes fixos | Rodar de novo sobrescreve; por isso specs são a fonte da verdade e há backup |

## 6. Serviço / publicação

| Armadilha | O que fazer |
|---|---|
| **Fuso UTC:** `TODAY()`/`NOW()`/`DateTime.LocalNow()` devolvem UTC no serviço → das 21:00 às 23:59 (UTC−3) o relatório já está no dia seguinte | Medida `[Hoje]` com `UTCNOW() - 3/24` (fuso fixo sem horário de verão), usada em todo lugar; tabelas calculadas e M com a mesma expressão; testar às 21:00 e às 09:00 |
| Visual do AppSource (Deneb) no tenant | Funcionar no Desktop **não prova** que roda no serviço; a política de locatário vale só no serviço; pedir à TI "SDK do Power BI" habilitado ou só o Deneb no repositório organizacional; plano B = nativo (ADR) |
| Licença para o App | Pro (todos) ou capacidade Premium/Fabric F64+; confirmar com a TI antes de prometer |
| Credencial OAuth2 inválida desliga o agendamento; 4 falhas seguidas desligam; 2 meses sem acesso pausam | Administrador reserva, 2º e-mail de notificação, abrir o App todo mês |
| Filtros persistentes mostram o estado antigo a cada usuário | Desligar (Configurações do relatório) e manter o botão "Limpar filtros" |
| Compartilhar `.pbix` por e-mail | Nunca (Artigo VII): sempre App |

## 7. Marca e design

| Armadilha | O que fazer |
|---|---|
| Contraste: cinza secundário e cores de status claras reprovam em 4,5:1 | Medir com `paleta.py`; escurecer; texto de status em tons escuros |
| Status só por cor | Texto ou ícone junto |
| Escala de texto pequena demais para 1600 × 900 | Mínimo 14 px (10,5 pt nativo) |
| Cor azul "quase igual" entre versões do design system | Fazer uma troca única e global (tema, specs, gerador, protótipos, skills) com backup |
| Marca fora do manual | Não recolorir/recortar/recompor; nome de área e traço divergentes do manual precisam de aval da Comunicação **antes de publicar** |
| Informação redundante (mesmo número em cartão, gráfico e texto) | Auditar e listar o que foi cortado em cada entrega |

## 8. Processo

| Armadilha | O que fazer |
|---|---|
| CLAUDE.md gigante (passou de 49 KB) vira ruído e custa contexto | Manter só contexto + regras + estado atual; resto em `pendencias.md`, `historico/`, `qualidade/relatorios/`, ADRs |
| Visual criado sem o usuário ver | Protótipo → aprovação → spec → gerador (regra do usuário) |
| Números "parecem certos" | Referência calculada direto na planilha, por data; conferir no Desktop; registrar |
| Referência de validação ficou velha sem aviso | Marcar como "superada" com o motivo; a vigente é a mais recente |
| Agentes novos não aparecem como `subagent_type` na sessão em curso | Reiniciar a sessão; até lá, usar um fork dizendo qual especialista ele representa |

## Lições novas (30/10 a 29/11/2026 — v2)

- **Nunca deixar alterações pendentes no Power Query.** `SemanticModel/.pbi/unappliedChanges.json` guarda consultas não aplicadas e o Desktop as reaplica ao abrir, anulando correções feitas nos `.tmdl`. Sempre "Fechar e aplicar" ou "Descartar"; ao editar TMDL por fora, conferir se esse arquivo existe.
- **SharePoint em outro site:** `Web.Contents` com base + `RelativePath` pode falhar como "credencial inválida" quando a base é a raiz do tenant. O que funcionou: URL completa e literal do arquivo (estática para o Serviço) ou `SharePoint.Contents` navegando por pasta. Um site diferente = um login diferente no Desktop.
- **`REMOVEFILTERS(Fato)` remove também os filtros das dimensões** (tabela expandida N:1). Para ignorar só o filtro de semana/data da fato, usar `REMOVEFILTERS` das colunas da fato, não da tabela.
- **`ISFILTERED` numa lista:** se a coluna testada está na consulta do visual, vale 1 em toda linha. Não pôr no visual a coluna usada como "há seleção?".
- **Segmentador numérico de valor único:** com altura < ~76 px mostra só o funil; ~76 px = título + caixa; ~100 px = com controle deslizante. Valores salvos como `7D`, não `7.0D`.
- **Deneb:** filtro cruzado `datum.X` + `{limit: 2500}`; o Deneb pode recriar a view a cada filtro (animação de entrada repete); clicar dentro de um Deneb para navegar semana desfaz a seleção — navegador de período vai em segmentador nativo.
- **Menu lateral:** imagem de fundo por página (gerada por script) + botões nativos transparentes por cima; é mais leve que um visual por botão.
- **Fonte JSON da spec é a verdade:** construtores (`construir_*.py`) gravam as specs, o gerador grava o PBIR, o validador (`validar_pbir.py`) confere schema, `altText`/`tabOrder` únicos e indicadores sem visuais inexistentes.
