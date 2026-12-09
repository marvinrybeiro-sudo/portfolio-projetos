---
name: falha-visivel
description: Tratamento de erro, aviso a um responsável e reexecução segura são requisitos de todo fluxo, mesmo sem pedido
metadata:
  type: feedback
---

Todo fluxo avisa um responsável quando falha, termina como Failed, trata consulta vazia e diz o que acontece ao reexecutar.

**Why:** Artigos II e III do framework: o pior defeito de uma automação é parar sem ninguém perceber, ou duplicar envio ao ser reexecutada.

**How to apply:** usar `padroes/` e checar com `flowlint`. Se o usuário dispensar algum item, registrar em ADR. Ver [[usar-agentes]] e [[sem-inventar-regras]].
