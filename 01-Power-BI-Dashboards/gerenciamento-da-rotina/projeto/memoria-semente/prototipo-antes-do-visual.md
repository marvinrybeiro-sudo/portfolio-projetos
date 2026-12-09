---
name: prototipo-antes-do-visual
description: Antes de criar qualquer visual no Power BI, fazer protótipo HTML+CSS+JS e esperar aprovação do usuário
metadata:
  node_type: memory
  type: feedback
---

Todo visual novo (página, Deneb, cartão, gráfico) passa primeiro por um protótipo em HTML + CSS + JS (arquivos separados, em `prototipos/<nome>/`, partindo de `prototipos/_modelo/`, com dados reais da cópia local da planilha) para o usuário ver. Só depois da aprovação o visual é criado no Power BI (spec Deneb + `deneb/gerar_pagina.py`).

**Why:** no projeto de origem uma página e uma animação foram direto para o PBIP sem o usuário ver antes, e ele estabeleceu a regra.

**How to apply:** em qualquer pedido de visual, o agente entrega o protótipo e para; mudanças de modelo (M/DAX) não visuais podem seguir. O protótipo deve ser reproduzível no Deneb/nativo (mesmos tokens, escala de texto, interações possíveis) e ter rodapé dizendo o que vira Deneb e o que vira nativo. Ver [[usar-agentes]] e [[design-system-sempre]].
