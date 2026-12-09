# Especificação do fluxo — v2-envio

> Fase 5. Fluxo **novo**. O fluxo atual (`fluxos/REFINARIA-02-COBRANCA-DE-ANDAIME-CONTRATADA/`) continua como está.
> Nome no serviço: `[REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C v2 - ENVIO`. Decisões: ADR-001 e ADR-002. Regras: R01 a R05 (R02 e R05 atualizadas em 09/11/2026).

**Prévia aprovada:** `previas/v2-cobranca/previa.html`, aprovada pelo dono (Marvin Teixeira) em 09/11/2026.
**Fonte da verdade:** `definition.json` desta pasta. O `pacote/` é o contexto de importação: conexões e manifesto do fluxo atual, com ID novo e `suggestedCreationType: New`.
**Rodada 2 (09/11/2026):** correções da revisão `qualidade/relatorios/2026-11-09-revisao-v2.md` (C1, C2, O1, O4, O9, título) e alinhamento a R02 e R05. Pacote: `saida/v2-envio-v2.zip`; o v1 continua guardado.
**Rodada 3 (09/11/2026):** C3, C4 e N1 da Rodada 2 da revisão. Pacote: `saida/v2-envio-v3.zip` (v1 e v2 continuam guardados).

## Premissas

- A REPORT_EMAIL (ID {04A3F146-…}, a mesma tabela e o mesmo arquivo do fluxo atual) recebe a cópia do fechamento até o dia 09 (ADR-001 e ADR-002).
- **EMAIL DO ENVIO** (informação do dono, 09/11/2026): na tabela principal, a coluna `EMAIL DO ENVIO ` está gravada como **valor fixo**, e a fórmula só existe nas linhas vazias. Na REPORT_EMAIL, ela vai ser criada como **coluna calculada**. O fluxo lê o valor da REPORT_EMAIL e não muda por isso. Validar no serviço que o conector devolve o valor calculado (pendência "validar no serviço" 1).
- `STATUS COORDENAÇÃO` e `EMAIL DO ENVIO ` ainda serão criadas na REPORT_EMAIL. Os nomes precisam ser **exatos**: `EMAIL DO ENVIO ` tem um espaço no fim. Se faltar alguma coluna obrigatória, o fluxo para antes de enviar (C2, abaixo).
- A lista do registro de envios ainda não existe (pendência 5). Sem ela, a consulta ao registro falha, **nada é enviado** e o dono recebe o resumo de FALHA.

## Gatilho

Recorrência mensal, `startTime` `2026-12-10T09:00:00` (sem `Z`), `timeZone` `E. South America Standard Time`. A primeira execução é em 10/12/2026 às 09:00, horário de Brasília. Para rodar antes dessa data, use a execução manual.

## Passos

| # | Ação | Tipo | O que faz | Se falhar |
|---|---|---|---|---|
| 1 | `Configuracao` | Compose | Ponto único de configuração (ver a seção Configuração) | — |
| 2 | `Parametros_da_execucao` | Compose | Modo de teste, prefixo `[TESTE] `, data e hora em Brasília, fechamento esperado (mês anterior, `yyyy-MM` e `MM/yyyy`) e link da execução | — |
| 3 | `Iniciar_*` (8) | InitializeVariable | enviados, linhas_enviadas, falhas_html, linhas_com_falha, registros_pendentes, ja_enviados, nao_enviados_html, etapa | — |
| 4 | `Executar_envio` | Scope (Try) | Lê, confere, seleciona e envia | Resumo de FALHA |
| 4.1 | `Ler_REPORT_EMAIL` | Excel GetItems | Paginação até 1.850; `dateTimeFormat` ISO 8601; retry exponencial | Try falha |
| 4.2 | `Colunas_ausentes`, `Faltam_colunas` | Query / If | **C2 + C4:** confere as chaves da 1ª linha lida contra 16 colunas: as obrigatórias do contrato (FECHAMENTO, AREA, TAG, CLASSIFICAÇÃO, `EMAIL DO ENVIO `), `STATUS COORDENAÇÃO` e as 11 da tabela do e-mail ao gerente (AREA, TAG, TIPO DE ANDAIME, DATA DE MONTAGEM 2, VIGÊNCIA, RECORRÊNCIA, SOLICITANTE, DESCRIÇÃO, STATUS, METRAGEM (ml), VALOR (R$)). **Supõe que o Excel devolve as colunas vazias na 1ª linha (N1, validar no serviço 13): se não devolver, dá FALHA falsa — segura, porque nada sai e o dono é avisado.** Se faltar alguma, manda ao dono a FALHA "faltam colunas na aba REPORT EMAIL", com os nomes exatos entre aspas, e termina como **Failed** (`Encerrar_por_colunas_ausentes`). Nada é enviado | Termina Failed assim mesmo |
| 4.3 | `Normalizar_linhas` → `Separar_fechamento` → `Validar_formatos` → `Classificar_linhas` | Select | R02, formatos do FECHAMENTO (R05), VALOR e RECORRÊNCIA numéricos (O4), situação da classificação (R03), do status (R01) e e-mail vazio. São quatro etapas para nenhuma expressão passar de 3.031 caracteres | Try falha |
| 4.4 | `Linhas_do_fechamento`, `Linhas_de_outro_fechamento`, `Identificar_ignoradas`, `Montar_secao_de_ignoradas` | Query / Select / Compose | R05: separa o mês anterior das sobras | — |
| 4.5 | `Fechamento_esta_na_aba` | If | **Trava R05:** se não houver linha do fechamento esperado, não envia nada | — |
| 4.6 | `Linhas_elegiveis` … `Linhas_para_envio` | Query / Select | Classificação diferente de "fora" (R03), ENVIAR (R01) e e-mail válido (R04, sem laço) | — |
| 4.7 | `Montar_precisa_de_acao`, `Linhas_com_status_fora_da_lista`, `Linhas_com_numero_invalido`, `Para_cada_area_nao_enviada` | Select / Query / Foreach (1) | Linhas de "Precisa de ação", contagem para o título, valores não numéricos e tabela "Não enviados" | — |
| 4.8 | `Para_cada_grupo` | Foreach **sequencial** | Um grupo por ÁREA + EMAIL normalizados (`union`). Consulta o registro; se não houver, monta a tabela, envia e grava o registro. `Fim_do_grupo` é a única ação terminal do ramo (C1). A cadeia da falha roda também se o envio foi pulado por falha na montagem (C3) e termina em `Contar_grupo_com_falha` | Ver "Erros" |
| 5 | `Enviar_resumo` | Scope | Resumo ao dono (normal ou "fechamento ausente"). **Conferência de grupos (C3):** total de `Grupos_unicos` = enviados + pulados (já enviados) + grupos com falha; se não bater, aparece a seção "Grupos sem resultado" e o assunto diz FALHA. Se houve falha de envio, de registro ou de conferência, termina como Failed **depois** do resumo | `Tratar_falha` |
| 6 | `Tratar_falha` | Scope (Catch) | Roda se `Enviar_resumo` falhar, expirar ou for pulado (porque o Try falhou). Manda a FALHA ao dono e termina como Failed | Termina Failed assim mesmo |

Padrões usados (`padroes/`): `try-catch`, `agrupar-por-chave`, `idempotencia-log`, `filtro-odata-seguro`, `retry-exponencial`, `conversao-segura` e `consulta-vazia` (a trava R05).

## Seleção (ordem)

1. **R02:**
   - NBSP e tab viram espaço, espaços repetidos viram um (7 passadas: até 128 seguidos), as bordas são cortadas, e tudo vai para maiúsculas.
   - A quebra de linha **não** é normalizada: o valor recebe a marca `¬` e cai em "desconhecido", como na `normalizar()` de referência.
   - Vale para ÁREA, CLASSIFICAÇÃO, STATUS COORDENAÇÃO e EMAIL DO ENVIO; o e-mail vai para minúsculas.
2. **R05:**
   - O `mes` é o `yyyy-MM` do FECHAMENTO.
   - Formatos aceitos:
     - número de série como texto, `\d+(\.\d+)?` (por exemplo "46266" ou "46266.5"), convertido por `addDays('1899-12-30', parte inteira)`;
     - ISO 8601 `aaaa-mm-dd[Thh:mm[:ss[.fração]]][Z]` com data válida (mês de 1 a 12 e dia até o último dia do mês).
   - `dd/mm/aaaa`, ISO incompleto ou inválido (por exemplo "2026-09", "2026-09-01T" ou "2026-13-01") e vazio caem em "Ignoradas", com o rótulo.
3. **R03:**
   - `fora` (FIXO, HH, vazio): só conta no rodapé.
   - `entra`: as 4 opções e as 4 equivalências.
   - `desconhecido`: não é enviado.
4. **R01:** `enviar`, `nao enviar`, `sem analise` (vazio) e `desconhecido`.
5. **R04:** o valor tem pelo menos um e-mail, e cada parte separada por `;` cumpre todas estas condições:
   - tem exatamente um `@`;
   - o trecho antes do `@` não é vazio;
   - não tem espaço, vírgula nem tab;
   - o domínio tem um `.` fora das bordas.

| Situação (classificação diferente de "fora") | Destino |
|---|---|
| ENVIAR + `entra` + e-mail válido | Envio, no grupo ÁREA + EMAIL |
| ENVIAR + classificação desconhecida | Precisa de ação |
| ENVIAR + `entra` + e-mail vazio ou inválido | Precisa de ação, com o motivo e o que fazer |
| STATUS COORDENAÇÃO fora da lista (ex.: "NÃO ENVIAR") | Precisa de ação. O título conta essas linhas **à parte** |
| NAO ENVIAR ou vazio | Não enviados, por área; vazio = "sem análise", com TAG · N° OS |
| Falha do Outlook num grupo | Precisa de ação, uma linha por linha do grupo |
| VALOR ou RECORRÊNCIA não numérico (O4) | A linha segue o destino normal; na tabela o campo mostra "—", e a linha aparece na seção "Valor ou recorrência não numérico" do resumo |

O STATUS (Montado/Desmontado) não filtra: só aparece na tabela.

## Expressões críticas

| Onde | O que garante | Vazio ou inválido dá |
|---|---|---|
| `Normalizar_linhas` | `if(equals(x, null), '', string(x))` em toda coluna; R02 | `''`, sem erro |
| `Separar_fechamento` / `Validar_formatos` | Série e ISO validados sem regex. `int()` só recebe dígitos; `substring` trabalha sobre texto com enchimento; `addToTime` só recebe um ano e mês válidos (`'2000-01'` de reserva) | `''`, e a linha vai para Ignoradas |
| `Separar_fechamento.valor_ok/rec_ok` + `Classificar_linhas.valor/recorrencia` | `-?\d+(\.\d+)?` sem regex; `float(if(ok, t, '0'))` | `—`, e a linha vai para o resumo. Não derruba mais a execução (O4) |
| `Partes_invalidas` | `substring(concat(d,'xx'), 1, max(0, len-2))` não estoura | Parte inválida |
| `Colunas_ausentes` | `contains(primeira linha, coluna)`; com a tabela vazia, `json('{}')` evita o erro e a conferência é pulada (a trava trata) | Lista das colunas que faltam |
| `Buscar_registro_do_envio.$filter` | `Title eq '…'` com `replace` do apóstrofo (D'ÁGUA) | — |
| `Dados_do_grupo.chave` | `[TESTE | ]AAAA-MM | ÁREA normalizada | EMAIL normalizado` | — |

Todas as expressões continuam seguras mesmo se o `if` avaliar as duas pontas: conferido no simulador com `--eager`. A maior tem 1.499 caracteres (`Separar_fechamento`).

## Destinatários

| Campo | Produção (`modo_teste` = false) | Teste (`modo_teste` = true, padrão) |
|---|---|---|
| Para (gerente) | EMAIL DO ENVIO do grupo, sem repetição, separado por `;` | `email_dono` |
| Cc (gerente) | As 8 cópias atuais (`copias`) | vazio |
| Caixa | `caixa_envio` (a mesma de hoje), pela mesma ação SharedMailboxSendEmailV2 | igual |
| Resumo, FALHA e colunas ausentes | `email_dono`, por SendEmailV2, um canal independente da caixa compartilhada | igual, com `[TESTE] ` |

O assunto e o corpo do e-mail ao gerente são **copiados por programa** do fluxo atual, inclusive os dois espaços depois de "Contratada-C -". Só a tabela mudou: as mesmas 12 colunas e o mesmo estilo do `<style>` de hoje, agora inline, com o texto escapado em HTML. O texto cita 20 dias, 30 dias e o dia 16 (divergência registrada em `regras.md`, PA304).

**Cópias para fora do domínio (O9):** 2 das 8 cópias são da contratada (domínio externo). **Aceito, igual a hoje:** o fluxo atual já envia para elas. Desde esta rodada, o `qualidade/flowlint.json` tem `dominios_internos: ["empresax.com"]`, e o lint acusa o PA209 no fluxo atual ("2 endereços fora de empresax.com"). Na v2 o PA209 não aparece porque os endereços estão no Compose `Configuracao`, que o lint não lê. Esse ponto cego fica registrado aqui.

## Configuração (`Configuracao`, editável no designer)

| Item | Valor | Quem altera |
|---|---|---|
| `modo_teste` | `true`. Para produção, `false`, sem aspas; qualquer outro valor mantém o teste | Dono, no gate de publicação |
| `email_dono` | usuario@exemplo.com | Dono |
| `copias` | As 8 cópias do fluxo atual | Dono |
| `caixa_envio` | A caixa do fluxo atual (pendência 9: confirmar se é caixa compartilhada do M365) | Dono |
| `site_registro` | O mesmo site do SharePoint do fluxo atual | Dono |
| `lista_registro` | "Registro de envios cobrança andaimes" (**a confirmar**, pendência 5) | Dono |

Colunas obrigatórias conferidas (vêm do contrato; não ficam na Configuracao): FECHAMENTO, AREA, TAG, CLASSIFICAÇÃO, `EMAIL DO ENVIO ` e STATUS COORDENAÇÃO. Se o contrato mudar, gere de novo com `qualidade/simulacao/gerar_v2.py`.

Lista de registro (ADR-002): crie as colunas **sem acento** e só depois troque o nome de exibição: `Title` (a chave), `Mes`, `Area`, `Email`, `Linhas` (número), `EnviadoEm` (data e hora) e `Execucao` (texto). Indexe `Title`.

## Reexecução (Artigo III)

- Antes de enviar, cada grupo consulta o registro pela chave. Se a chave já existir, o grupo é pulado e entra em "Já enviados antes neste mês e pulados".
- No modo de teste, a chave começa com `TESTE | `, e o teste não bloqueia o envio real do mesmo mês.
- Se o e-mail sair e o registro falhar, o grupo aparece em "Enviados sem registro" com o Título a criar à mão. Nesse caso o assunto diz FALHA e a execução termina como Failed.
- Risco que continua: um 504 do Outlook (repetição documentada), uma queda entre o envio e o registro, ou uma execução manual junto com a agendada. Tratar no runbook (revisão, O5).

## Erros e resumo (prévia, mensagem 2)

- **Normal:** `[Andaimes Contratada-C] Fechamento MM/AAAA: N e-mails enviados, Y linhas precisam de ação`. Seções: título, contexto, Precisa de ação, Enviados, Não enviados, Valor ou recorrência não numérico, Ignoradas e rodapé com o link.
- **Título:**
  - "Y linhas … marcadas ENVIAR não foram enviadas.": conta só as linhas ENVIAR e as falhas do Outlook.
  - "S linhas … estão com STATUS COORDENAÇÃO fora da lista e não foram enviadas.": acrescentado quando houver.
  - Depois: "Corrija conforme Precisa de ação…".
- **Fechamento ausente:** `… Fechamento MM/AAAA não está na aba REPORT EMAIL: nada enviado`. Traz a orientação da ADR-001 e as linhas ignoradas. Termina como Succeeded, porque o dono foi avisado (recomendação da revisão: aprovar).
- **Coluna ausente (C2):** `… FALHA no fechamento MM/AAAA: faltam colunas na aba REPORT EMAIL`, com os nomes exatos entre aspas. Termina como Failed.
- **FALHA:** `[Andaimes Contratada-C] FALHA no fechamento MM/AAAA`, com a etapa, as ações com falha e o que já foi enviado. Depois, `Terminate` Failed.
- **Falha antes do envio, dentro do grupo (C3):** se a montagem da tabela falhar, o envio fica Skipped e `Montar_linhas_da_falha` (runAfter `[Failed, TimedOut, Skipped]`) põe as linhas do grupo em "Precisa de ação" como "Falha ao montar o e-mail para …"; a execução termina Failed. Se a própria cadeia da falha falhar, a conferência de grupos acusa o grupo sem resultado (FALHA + Failed). Nenhum grupo some em silêncio.
- **Falha do Outlook num grupo (C1):** o ramo `Ainda_nao_enviado` tem duas cadeias:
  - a do envio, que termina em `Guardar_registro_pendente`;
  - a da falha, que termina em `Somar_linhas_com_falha`.

  Agora as duas convergem em `Fim_do_grupo`, com runAfter `Guardar_registro_pendente: [Succeeded, Skipped, Failed, TimedOut]` e `Somar_linhas_com_falha: [Succeeded, Skipped]`. Com isso, a falha tratada não derruba o Try. Os outros grupos seguem, o resumo normal sai com "Falha no envio para …" em "Precisa de ação", e `Encerrar_com_falha_no_envio` termina a execução como Failed.

### Textos que não estão na prévia (o dono precisa confirmar)

1. Os títulos "Todas as linhas … marcadas ENVIAR foram enviadas.", "Nenhuma linha … está marcada ENVIAR." e a frase de STATUS fora da lista.
2. Os motivos e ações para EMAIL DO ENVIO vazio ou `#N/D` ("Conferir a fórmula do EMAIL DO ENVIO…") e para STATUS COORDENAÇÃO fora da lista ("Marcar ENVIAR ou NAO ENVIAR…").
3. As seções "Enviados sem registro" e "Valor ou recorrência não numérico", e a linha "Modo de teste ligado…" (só aparece em teste).
4. O e-mail de colunas ausentes, o motivo "Falha ao montar o e-mail para …" e a seção "Grupos sem resultado".
5. Em linhas repetidas, o texto inteiro aparece de novo, no lugar de "Mesma correção da linha acima" (a revisão recomenda aceitar).

## Revisão estática: `flowlint --config qualidade/flowlint.json` = 0 ERRO · 6 AVISO · 3 INFO

| Achado | Tratamento |
|---|---|
| PA117 ×4 (Para do resumo, do aviso sem fechamento, das colunas ausentes e da FALHA) | **Aceito pelo construtor; falta o aceite do dono** (pendências). É falso positivo: o Para é `email_dono` da Configuracao, não vem da planilha. O Para do gerente tem proteção (R04 + `if`) |
| PA202 (`Ler_REPORT_EMAIL`: source, drive, file, table) | **Aceito pelo construtor; falta o dono.** É o mesmo arquivo do fluxo atual. Fora de solução não há variável de ambiente, e trocar por expressão faz o designer perder o esquema. Fica registrado no runbook |
| PA205 (todas as conexões numa conta) | **Aceito com pendência.** É herança do fluxo atual. Exige coproprietário e plano de conexões (Artigo IX, Fase 7) |
| PA102, PA111, PA304 (INFO) | Alerta nativo desligado, mas o fluxo tem aviso próprio. O calendário foi decidido pelo dono (ADR-002). Os 20/30 dias e o dia 16 são a divergência registrada |
| PA201, PA206 e PA209 não aparecem | Ponto cego (O9): os endereços estão no Compose. Os riscos continuam (caixa pessoal: pendência 9; Cc externos: aceito, igual a hoje) |

## Simulação offline (reproduzível; não substitui o serviço)

- **Comandos:** `python -I qualidade/simulacao/cenarios.py [--eager] [--detalhe]` e `python -I qualidade/simulacao/conferir_regras.py [--eager]`.
- **O simulador:** `qualidade/simulacao/simular.py` interpreta as expressões e ações usadas. O estado do escopo é calculado pelas ações terminais: uma terminal pulada por causa de uma falha anterior conta como falha (o mecanismo descrito no C1).
- **Cenários (rodada 3):** 40 verificações em 22 cenários, todas OK nos modos normal e `--eager`; `conferir_regras.py`: 88 casos, 0 divergência. Novos: B1 (falha na montagem do e-mail: todas as linhas em "Precisa de ação", 0 envio, Failed), B2 (Outlook e a cadeia da falha falham: "Grupos sem resultado 1 de 5", FALHA, Failed), E10 e L7 (coluna da tabela renomeada, "VALOR (R$)": FALHA, nada enviado). Também cobrem:
  - caso feliz em teste;
  - reexecução sem reenvio;
  - produção com falha do Outlook (resumo normal + Failed);
  - lista de registro inexistente, registro com falha e Excel com falha;
  - coluna renomeada ou ausente (FALHA com os nomes, nada enviado);
  - tabela vazia e virada do ano;
  - cópia real sem as colunas novas (FALHA C2), cópia real 08/2026 em 10/11 (trava) e cópia real em 10/09 (17 e-mails, 324 linhas);
  - os 6 cenários do lembrete.
- **C1 reproduzido:** com a definição da rodada 1, o mesmo cenário do Outlook dava "FALHA no fechamento"; com a rodada 2, dá o resumo normal + Failed.
- **Regras:** 88 casos contra `qualidade/regras/test_regras.py` (45 testes, R02 e R05 atualizados), **0 divergência** nos dois modos. Inclui:
  - R02: tab, NBSP, 10 e 40 espaços, quebra de linha;
  - R05: série em texto, as 6 formas ISO do teste, `2026-13-01`, `2026-09-01T`, `2026-09`, `2026/09/01`, `2026-09-31`, 29/02 em ano comum e em ano bissexto, `dd/mm/aaaa`;
  - R04: 20 valores.
- O lembrete usa expressões idênticas, conferido por programa.

## Mudanças em relação à versão anterior

O fluxo atual não muda: a v2 é um fluxo novo, importado como "Create as New".

Rodada 2 contra rodada 1 (`flowdiff`):

- **Adicionadas (12):**
  - `Colunas_ausentes` e `Faltam_colunas`, com 4 ações dentro;
  - `Separar_fechamento` e `Validar_formatos`;
  - `Linhas_com_status_fora_da_lista`, `Linhas_com_numero_invalido` e `Identificar_numero_invalido`;
  - `Fim_do_grupo`.
- **Alteradas:**
  - `Normalizar_linhas`: R02 e texto cru de VALOR e RECORRÊNCIA;
  - `Classificar_linhas`: R05, O4;
  - `Montar_secoes_do_resumo`: título e seção de números;
  - `Montar_resumo`;
  - a ordem de execução em duas ações.
