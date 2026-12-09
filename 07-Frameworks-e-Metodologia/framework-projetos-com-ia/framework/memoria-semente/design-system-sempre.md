---
name: design-system-sempre
description: Todo protótipo e visual deve seguir o design system do projeto (templates/design-system.md) e ser limpo, sem informação redundante
metadata:
  node_type: memory
  type: feedback
---

Todo protótipo HTML e todo visual do Power BI segue `templates/design-system.md` (tokens de cor, fonte, escala de texto, marca oficial, cores de status só como semântica) — e o prompt de qualquer agente que crie visual deve mandar ler esse arquivo e as skills `design-*` antes de começar.

Objetivo de design declarado pelo usuário: **intuitivo e limpo** — revisar e cortar informação redundante (o mesmo número em cartão, gráfico e texto; rótulos repetidos; legendas desnecessárias).

**Why:** pedido explícito do usuário no projeto de origem, depois de visuais saírem sem seguir o design system e com redundâncias.

**How to apply:** incluir nos prompts de agente: ler o design system, auditar redundâncias e contraste (`paleta.py`) antes de entregar, e listar o que foi cortado. Ver [[prototipo-antes-do-visual]] e [[usar-agentes]].
