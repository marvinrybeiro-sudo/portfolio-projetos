---
name: pa-mensagens
description: Como escrever e-mails, tabelas HTML e cartões enviados pelo Power Automate — estrutura, chamada à ação, HTML compatível com Outlook e prévia para aprovação. Usar ao criar ou revisar qualquer mensagem de uma automação.
---

# Mensagens

Regras de HTML são práticas de e-mail: confirme nos clientes usados (Outlook desktop, web, celular).

## Estrutura

1. **Assunto:** processo + período + o que fazer. Ex.: `[Ação até 16/03] Andaimes da área X`.
2. **Primeira frase:** o que a pessoa precisa fazer e até quando.
3. **Motivo:** uma ou duas frases.
4. **Dados:** só o necessário para agir.
5. **Como responder:** por onde, em que formato e quem lê.
6. **Contato** para dúvida.

## Texto

- Prazo com data, não só "dia 16".
- Regra citada precisa existir no fluxo ou na fonte (PA304).
- Se a falta de resposta tem consequência, diga qual, e confirme que o processo aplica.
- Não peça para "preencher uma coluna" em tabela de e-mail, a menos que alguém vá ler. Prefira um formulário, uma lista ou uma resposta com formato claro.

## HTML

Prefira estilo inline. O bloco `<style>` pode ser removido ou ignorado por alguns clientes:

```html
<table style="border-collapse:collapse;width:100%;font-family:Arial,sans-serif;font-size:14px">
  <tr>
    <th style="border:1px solid #666;background:#E6E6E6;padding:6px;text-align:left">Item</th>
    <th style="border:1px solid #666;background:#E6E6E6;padding:6px;text-align:right">Valor</th>
  </tr>
  <tr>
    <td style="border:1px solid #666;padding:6px">Exemplo</td>
    <td style="border:1px solid #666;padding:6px;text-align:right">R$ 169,01</td>
  </tr>
</table>
```

- A ação "Criar tabela HTML" gera tabela sem estilo. Para estilizar, monte as linhas com `Select`/`join`, ou trate o resultado com `replace` em `<td>` e `<th>`.
- Números à direita, texto à esquerda. Status com texto, além de cor.
- Tabela longa: considere resumo no e-mail e detalhe em link.
- Dado vazio: mostre `—`, nunca número inventado.

## Prévia

`previas/_modelo/email.html`: copie para `previas/<nome>/`. Mostre o caso normal, tabela longa, célula vazia e texto longo. Só dados fictícios ou anonimizados. Espere a aprovação.

## Destinatários

- Cada grupo vê só o que é dele: confira.
- Cc fixo vira configuração. Quantas mensagens cada um recebe por execução?
- Fora da empresa: decisão registrada.
