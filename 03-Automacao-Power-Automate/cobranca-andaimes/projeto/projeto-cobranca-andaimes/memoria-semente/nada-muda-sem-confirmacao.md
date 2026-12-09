---
name: nada-muda-sem-confirmacao
description: Agente não importa, liga, desliga, exclui, compartilha nem envia mensagem real sem pedido explícito para aquela ação naquele ambiente
metadata:
  type: feedback
---

O padrão é preparar o pacote e deixar a importação com o usuário. Testes usam destinatários de teste. Aprovação de um passo não vale para o próximo.

**Why:** Artigo VII do framework: um fluxo errado envia centenas de mensagens em segundos, e isso não se desfaz.

**How to apply:** antes de ação que altera o serviço, dizer ambiente, fluxo e efeito, e esperar confirmação. O gancho `gancho_guarda.py` reforça isso no Nível 1. Não usar modos de aprovação automática neste projeto. Ver [[usar-agentes]].
