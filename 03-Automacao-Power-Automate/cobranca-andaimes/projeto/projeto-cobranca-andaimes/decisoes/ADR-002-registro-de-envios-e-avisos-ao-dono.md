# ADR-002 — Registro de envios, resumo e lembrete ao dono

**Data:** 09/11/2026
**Status:** Aceita (falta decidir os dias do lembrete)
**Decisor:** Marvin Teixeira, dono do projeto

## Contexto
Hoje, se o fluxo for executado de novo no mesmo mês, todos os e-mails saem outra vez. Também não há aviso quando algo falha, e o alerta de falha do fluxo está desligado. Linhas que a coordenação não analisou somem do envio sem que ninguém saiba.

## Opções avaliadas

| Opção | Resumo | Motivo |
|---|---|---|
| A. Gravar "enviado" na planilha | Uma coluna ENVIADO EM | Rejeitada: o fluxo escreveria no arquivo que a Contratada-C está editando, e o conector do Excel bloqueia o arquivo e não aceita escrita concorrente |
| **B. Lista "Registro de envios" no SharePoint** | Chave `mês \| área \| e-mail` | **Escolhida:** o fluxo só lê a planilha, e reexecutar no mesmo mês não duplica |

## Decisão
- Cada e-mail enviado gera um registro com a chave `AAAA-MM | ÁREA | EMAIL`. Antes de enviar, o fluxo consulta a lista e pula o que já foi enviado no mês.
- No dia do envio, depois dos e-mails, o **resumo** vai para usuario@exemplo.com, mesmo quando o fluxo falha.
- Um **lembrete**, antes do envio, vai para usuario@exemplo.com com as linhas ainda sem análise. Ele fica num fluxo separado, que só envia para o dono, para que um erro nele nunca envie e-mail aos gerentes.

## Consequências
- É preciso criar no site do SharePoint uma lista com as colunas Título (chave), Mês, Área, Email, Linhas, Enviado em e Execução.
- No mês seguinte a chave muda, então o andaime que continua montado pode ser cobrado de novo, se a coordenação marcar ENVIAR.
- **Plano B:** se não for possível criar a lista, o resumo informa os envios e a proteção contra duplicidade fica desligada. Seria preciso registrar essa aceitação em ADR.

## Pendências para fechar
- [x] Calendário (dono, 09/11/2026):
  - A Contratada-C preenche até o dia 09.
  - No **dia 09** o fechamento é copiado para a REPORT EMAIL.
  - **Lembrete no dia 09 às 16:00** (Brasília), só quando a cópia faltar ou houver linha sem análise.
  - **Envio no dia 10 às 09:00** (Brasília), seguido do resumo.
  - A proposta anterior (lembrete nos dias úteis 6 a 9) foi descartada.
- [x] Prévia das três mensagens aprovada pelo dono em 09/11/2026 (`previas/v2-cobranca/previa.html`)
- [x] "Informe a diretoria": a correção é preencher a DIRETORIA na linha da REPORT EMAIL (dono, 09/11/2026)
- [ ] Criar a lista de registro e informar o site — dono: Marvin
