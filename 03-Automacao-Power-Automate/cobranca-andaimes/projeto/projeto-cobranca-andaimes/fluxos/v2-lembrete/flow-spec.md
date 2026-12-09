# Especificação do fluxo — v2-lembrete

> Fase 5. Fluxo **novo**, separado do envio, para que um erro aqui nunca chegue aos gerentes (ADR-002).
> Nome no serviço: `[REFINARIA 02] COBRANÇA DE ANDAIME Contratada-C v2 - LEMBRETE`. Rodada 2 (09/11/2026): revisão `qualidade/relatorios/2026-11-09-revisao-v2.md` (C2, O1, O4, O10) e R02/R05 atualizadas. Pacote: `saida/v2-lembrete-v2.zip` (o v1 continua guardado). Rodada 3: C4 e N1; pacote `saida/v2-lembrete-v3.zip`.

**Prévia aprovada:** `previas/v2-cobranca/previa.html` (mensagem 3), aprovada pelo dono em 09/11/2026. Calendário: dia 09 às 16:00 (ADR-002).
**Conexões:** as de Excel e Office 365 do fluxo atual. A de SharePoint foi tirada do pacote. **Não há nenhuma ação de envio a gerentes nem pela caixa compartilhada:** o fluxo só usa SendEmailV2 para `email_dono` (conferido em `qualidade/simulacao/cenarios.py`).

## Premissas

São as mesmas do `v2-envio`, inclusive a do **EMAIL DO ENVIO**:

- na tabela principal, ele é valor fixo, e a fórmula só existe nas linhas vazias;
- na REPORT_EMAIL, ele vai ser criado como coluna calculada;
- o lembrete lê o valor da REPORT_EMAIL.

## Gatilho

Recorrência mensal, `startTime` `2026-12-09T16:00:00` (sem `Z`), `timeZone` `E. South America Standard Time`.

## Passos

| # | Ação | Tipo | O que faz |
|---|---|---|---|
| 1 | `Configuracao` | Compose | `modo_teste` (true: `[TESTE]` no assunto) e `email_dono` |
| 2 | `Parametros_da_execucao` | Compose | Fechamento esperado = mês anterior (o mesmo que o envio do dia 10 vai usar); `data_envio` = 10/MM/AAAA |
| 3 | `Iniciar_linhas_por_area_html` | InitializeVariable | Acumula a tabela por área |
| 4 | `Executar_lembrete` | Scope (Try) | `Ler_REPORT_EMAIL` → **`Colunas_ausentes` / `Faltam_colunas` (C2)** → `Normalizar_linhas` → `Separar_fechamento` → `Validar_formatos` → `Classificar_linhas` (mesmas expressões do envio) → `Linhas_do_fechamento` → `Copia_foi_feita` |
| 4a | `Faltam_colunas` | If | Confere as mesmas 16 colunas do envio, incluindo as 11 da tabela do gerente (C4): o lembrete não usa todas, mas avisa um dia antes que o envio do dia 10 vai parar. Supõe que o Excel devolve as colunas vazias na 1ª linha (N1, validar no serviço 13). Se faltar coluna: envia "FALHA no lembrete … faltam colunas na aba REPORT EMAIL", com os nomes exatos, e termina como Failed |
| 4b | `Copia_foi_feita` = não | — | Envia "Copie o fechamento MM/AAAA para a aba REPORT EMAIL…" e a linha sobre a LISTS EMAILS |
| 4c | `Copia_foi_feita` = sim | — | Separa as linhas elegíveis, as sem análise, as ENVIAR com e-mail vazio ou inválido (R04) e, **novo (O10)**, as com STATUS COORDENAÇÃO fora da lista. `Ha_pendencia` só envia se houver uma das três |
| 4d | `Para_cada_area` | Foreach sequencial | Por área: sem análise, ENVIAR, NAO ENVIAR e as linhas sem análise (TAG · N° OS) |
| 4e | `Frases_sem_email` / `Identificar_status_fora_da_lista` | Select | "N linhas da ÁREA X estão com EMAIL DO ENVIO = …" e "TAG · OS ("valor")" |
| 5 | `Tratar_falha` | Scope (Catch) | Em falha ou tempo esgotado: envia "[Andaimes Contratada-C] FALHA no lembrete do fechamento MM/AAAA" ao dono e termina com `Terminate` Failed |

Padrões: `try-catch`, `agrupar-por-chave`, `retry-exponencial` e `conversao-segura`. As regras R02, R04 e R05 são aplicadas como no envio (ver a spec do envio).

**Elegível:** fechamento esperado (R05) e classificação diferente de FIXO, HH ou vazio (R03). A classificação desconhecida entra na contagem para ser analisada. No envio, se estiver marcada ENVIAR, ela vira "Precisa de ação" (a revisão recomenda aprovar).

## Mensagens (prévia, mensagem 3)

- **Cópia feita:**
  - Assunto: `[Andaimes Contratada-C] Fechamento MM/AAAA: N linhas sem análise. Envio em 10/MM/AAAA`. Se N = 0, o assunto fala das linhas ENVIAR sem e-mail válido; se esse número também for 0, das linhas com STATUS fora da lista.
  - Corpo, nesta ordem: faixa "FEITA", título, tabela por área, "Também precisa de atenção" (e-mails inválidos), **"STATUS COORDENAÇÃO fora da lista: N linhas não têm ENVIAR nem NAO ENVIAR e não serão enviadas: TAG · OS ("valor")"** e a linha da LISTS EMAILS.
- **Cópia não feita:** assunto e primeira frase da variação da prévia, mais a linha da LISTS EMAILS.
- **Textos fora da prévia (o dono precisa confirmar):**
  - o assunto e o título quando N = 0;
  - o parágrafo de STATUS fora da lista (O10);
  - os e-mails de FALHA e de colunas ausentes;
  - "Modo de teste ligado.".

## Revisão estática: `flowlint --config qualidade/flowlint.json` = 0 ERRO · 6 AVISO · 2 INFO

| Achado | Tratamento |
|---|---|
| PA117 ×4 (Para dos quatro e-mails ao dono) | **Aceito pelo construtor; falta o aceite do dono.** O Para é `email_dono` da Configuracao, não vem da planilha |
| PA202 (Excel fixo) | **Aceito pelo construtor; falta o dono.** É o mesmo arquivo do fluxo atual, fora de solução (ver a spec do envio) |
| PA205 (uma conta) | **Aceito com pendência.** Coproprietário e plano de conexões na Fase 7 |
| PA102, PA111 (INFO) | O fluxo tem aviso próprio; o calendário foi decidido pelo dono |

## Simulação offline

`python -I qualidade/simulacao/cenarios.py`, seção LEMBRETE (7 cenários, todos OK, nos modos normal e `--eager`; novo L7: coluna da tabela renomeada → FALHA):

- cópia feita com pendências, inclusive STATUS fora da lista;
- cópia não feita;
- sem pendência: nenhum e-mail;
- só STATUS fora da lista: o lembrete é enviado;
- coluna ausente: FALHA + Failed;
- Excel indisponível: FALHA + Failed.

O lembrete não tem nenhuma ação de envio a gerentes.
