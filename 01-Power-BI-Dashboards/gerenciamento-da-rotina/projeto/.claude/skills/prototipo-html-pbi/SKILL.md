---
name: prototipo-html-pbi
description: Como fazer o protótipo HTML + CSS + JS que o usuário aprova antes de qualquer visual entrar no Power BI — 1600×900 escalando para a janela, dados reais das planilhas locais, só o que o Deneb/nativo consegue reproduzir, variações A/B, rodapé "vira Deneb / vira nativo", notas do protótipo e registro da aprovação. Usar sempre que um visual ou página novo/alterado for pedido.
---

# Protótipo antes do visual

**Regra do usuário:** nenhum visual é criado no Power BI antes de o protótipo ser aprovado. Modelo (consultas, medidas) pode vir antes.

## 1. Estrutura
```
prototipos/<pagina>/
  index.html     página 1600×900
  estilos.css    tokens do design system (copiar de templates/design-system.md / tokens.css)
  app.js         render + interações
  dados.js       dados reais extraídos (gera_dados.py)
  gera_dados.py  lê as planilhas de dados-locais/ e grava dados.js (python -I)
  NOTAS.md       decisões, perguntas abertas, o que mudou entre versões
```
Partir de `prototipos/_modelo/`.

## 2. Requisitos
- **1600 × 900** fixo, escalado com `transform: scale()` para caber na janela (sem barras).
- **Dados reais** da cópia local, com data de referência explícita no rodapé. Nunca inventar número; se faltar dado, mostrar "a confirmar" e perguntar.
- **Só o possível no Power BI**: tudo que for Deneb deve ser desenhável em Vega (SVG simples, sem CSS de layout dentro do gráfico); o que for nativo (segmentador, botão, cartão) deve parecer o nativo — tamanho, raio, estados.
- Interações simuladas: clique filtra, hover, estado selecionado, "limpar".
- Design system: cores, tipografia, raios, espaçamentos, mínimo 14 px.
- **Rodapé do protótipo** com a tabela "Elemento → Deneb (spec) | Nativo (tipo) | Medidas/campos".
- Painel "Notas do protótipo" (recolhível) com perguntas e variações.

## 3. Variações
Quando houver dúvida real, entregar **A/B (no máximo 3)** na mesma página com seletor, cada uma com 1 linha de prós/contras e uma recomendação. Não pedir aprovação de detalhe que tem padrão óbvio.

## 4. Conferência antes de mostrar
- [ ] Números batem com a réplica Python (mesmo script de referência do QA).
- [ ] Nada < 14 px, nada cortado, contraste ok (`design-auditoria/scripts/paleta.py`).
- [ ] Captura de tela conferida (Edge headless: `msedge --headless --screenshot=… --window-size=1600,900 index.html`).
- [ ] Sem redundância (mesmo número em dois lugares sem motivo).

## 5. Aprovação
Registrar no `CLAUDE.md` (linha da etapa): "Protótipo `prototipos/<pagina>/` aprovado em DD/MM (variação X)". Ajustes pedidos depois da aprovação vão em `NOTAS.md` e no protótipo **antes** da spec. Só então: specs em `deneb/` + gerador.
