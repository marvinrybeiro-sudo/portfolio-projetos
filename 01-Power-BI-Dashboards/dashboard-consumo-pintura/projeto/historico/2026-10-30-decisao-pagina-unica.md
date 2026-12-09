# 30/10/2026 — Decisão: dashboard de página única + animações

**Decisão do usuário:** o dashboard terá SÓ a Visão geral. A capa (`prototipos/capa/`, `prototipos/capa-kpis/`) e as demais páginas ficam descontinuadas (protótipos mantidos, marcados como descontinuados). **Pendente confirmar no relatório:** "Itens por OS" e "Conferência" ainda existem no PBIP; nada foi alterado/gravado no Power BI.

**Protótipo `prototipos/visao-geral/`:** menu de páginas e título "Visão geral" removidos (o descritor já nomeia o painel); pintor animado (SVG de `prototipos/capa/animacao/`, gerado por `gerar_svg.py`, inline a 77 px = altura da assinatura) no espaço vazio do topo, com botão Pausar e congelamento em prefers-reduced-motion (`pintor.js`). Linha do topo de 96 para 80 px.

**Animação de entrada (`entrada.js` + final de `estilo.css`):** ~1,7 s, uma vez; cartões/painéis surgem escalonados, colunas crescem da base, barras por área se estendem, números dos KPIs contam, pintor entra. Clique/tecla/rolagem pula; sem prefers-reduced-motion não anima; não bloqueia interação. Captura do quadro de 800 ms: `capturas/visao-geral-entrada-t800ms.png` (`?e=800`).

## Viabilidade no Power BI (honesta)
| Efeito | Classe | Nota |
|---|---|---|
| Colunas crescendo / barras por área estendendo | a testar | Deneb: transição de entrada das marcas por signal/timer do Vega, só no 1º render; o Deneb pode recriar a view no filtro cruzado |
| Pintor animado (SVG/SMIL no visual Imagem ou data URI em medida) | a testar | Plano B: GIF ou quadro final |
| Imagem SVG animada sobreposta que roda ao carregar e termina transparente | a testar | única forma de simular entrada de cartões/painéis |
| Cartões e painéis surgindo escalonados | só no protótipo | visuais nativos não animam |
| Números dos KPIs contando | só no protótipo | cartão nativo não anima |
| Pular com clique/tecla | só no protótipo | |
| Efeito garantido | nenhum | |

## Correção: tudo toca UMA vez por carga (sem loop)
- Pintor: `python -I prototipos/capa/animacao/gerar_svg.py --unico` gera `pintor-unico.svg` (+ `.dax.txt`, 5,4 KB) com SMIL `repeatCount=1` e `fill=freeze` (8,25 s, termina com a parede pintada e o pintor parado) e o injeta na Visão geral. As capas e seus arquivos não são alterados.
- Entrada dos blocos: também uma vez por carga. `prefers-reduced-motion` mostra o quadro final direto.
- Botão Pausar removido (animação curta e única). O "Repetir" do protótipo também foi removido a pedido do usuário; para rever, recarregar a página.
- **Power BI (a testar no Desktop):** o SVG roda ao ser renderizado. Para tocar de novo depois de atualizar os dados, a ideia é gerar o SVG/data URI por medida DAX que inclua a data/hora da última atualização (o visual é recriado a cada atualização). Não confirmado.
