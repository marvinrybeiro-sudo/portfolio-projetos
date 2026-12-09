# Tokens do design system EMPRESAX (resumo de uso)

- `tokens.json` — fonte única de tokens no formato W3C Design Tokens (DTCG): `primitivo` (marca, cinzas, status, séries), `tema` (claro/escuro com nomes semânticos), `empresax` (aliases), `tipografia`, `marca` (assinatura, traço, nome da área), `espaco`, `raio`, `sombra`, `meio` (pptx, dashboard, powerbi, word). Valores de cor em HEX sRGB; origem de cada decisão marcada (`[manual p. N]`, `[medido]`, `[decisão 23/10]`, `[dashboard]`…).
- `tokens.css` — as mesmas variáveis em CSS (`--brand-primary` etc.) para protótipos HTML.
- Uso em Power BI: o tema JSON está em `templates/tema-powerbi.json`; os tokens de dashboard estão em `meio.dashboard` / `meio.powerbi` do `tokens.json`.
- O design system completo (site HTML, geradores Tailwind/shadcn, kits Office, Figma) fica na pasta `design-system-empresax\` do projeto de origem; este kit leva só o necessário para dashboards. Mudou um token? Mude no `tokens.json`, no `templates/design-system.md`, no tema e nas specs **no mesmo passo**.
