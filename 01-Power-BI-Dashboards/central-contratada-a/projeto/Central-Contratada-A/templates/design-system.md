# Design System — Central Contratada-A

> Esqueleto. Se o projeto usa a marca EMPRESAX, o `iniciar-projeto.py --marca empresax` substitui este arquivo pelo design system EMPRESAX. Para outra marca, preencha as tabelas abaixo com o manual do cliente. Regra do usuário: **todo protótipo e todo visual segue este arquivo, limpo e sem informação redundante.**

## Marca e aplicação

- Arquivo da marca: {caminho em `templates/assets/`}; tamanho mínimo em tela: {px}; versão em fundo claro/escuro: {…}
- Vedações (não distorcer, recolorir, recortar, recompor): {do manual da marca}
- Nome da área/relatório ao lado da marca: {texto, cor, peso}

## Tipografia

- Família institucional: {…}; substituta no Power BI/web: {Arial}
- Escala (página 1600 × 900): **14 px** metadados (mínimo; 10,5 pt nativo) · **16 px** conteúdo principal (12 pt) · **20 px** títulos (15 pt) · **40 px** números de destaque *(sugestão herdada do projeto de origem; confirme com o usuário)*
- Caixa alta só em rótulos curtos.

## Cor

| Token | Uso | Valor |
|---|---|---|
| `brand-primary` | marca, títulos, selecionado | {#……} |
| `surface-page` | fundo da página | {#……} |
| `surface-card` | cartões | {#FFFFFF} |
| `text-primary` | texto principal | {#……} |
| `text-secondary` | rótulos e metadados (≥ 4,5:1 sobre os fundos usados) | {#……} |
| `border-subtle` | separadores | {#……} |
| `status-*` | semântica de dados (ex.: crítico, atenção, ok, sem dado) — **não** é cor de marca | {#……} |
| `status-*-text` | texto de status em tons escuros (≥ 4,5:1) | {#……} |

Meça toda cor com `.claude/skills/design-auditoria/scripts/paleta.py` (texto ≥ 4,5:1; marcas gráficas ≥ 3:1; ΔE ≥ 10 entre séries também em daltonismo). Status sempre com texto ou ícone, nunca só cor.

## Layout e componentes

- Página 1600 × 900, margem {24} px, espaço entre blocos {12} px; conteúdo abaixo do topo/cabeçalho.
- Raios: selo {2} · botão/campo {4} · cartão {6} · painel {10}.
- Cartões: superfície branca, borda discreta. Clicável deve parecer clicável (cursor + estado selecionado visível).
- Gráficos: cor da marca para séries neutras; cores semânticas só para categorias de status.
- Visuais nativos do Power BI primeiro; Deneb (Vega) quando o nativo não resolve — registre a decisão em ADR.

## Aplicação no Power BI e no protótipo

- Tema: `templates/tema-powerbi.json` (se houver).
- Protótipos HTML partem de `prototipos/_modelo/` (mesmos tokens em variáveis CSS).
- Valores de demonstração em protótipo não são KPIs oficiais.

---
**Status:** Draft — validar com o responsável pela marca antes de publicar.
