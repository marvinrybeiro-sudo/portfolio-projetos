# Tema EMPRESAX para shadcn/ui (v0.3)

Cores, raios e fontes do design system EMPRESAX com os nomes de token do [shadcn/ui](https://ui.shadcn.com). **Os arquivos desta pasta são gerados.** Não edite à mão: edite `../tokens/tokens.json` e rode

```
python -I design-system-empresax/tokens/gerar.py
```

O script valida o contraste (texto ≥ 4,5:1; séries, tons 1–3 da escala sequencial e bordas de controle ≥ 3:1) e o daltonismo, e só grava se tudo passar.

| Arquivo | Para quê |
|---|---|
| `empresax.css` | shadcn/ui atual (Tailwind CSS v4): `:root`, `.dark`, `@theme inline`; cores em OKLCH, com o HEX no comentário |
| `empresax-tailwind-v3.css` | Projetos antigos (Tailwind v3): HSL sem `hsl()`; a barra lateral usa `--sidebar-background` |
| `registry/empresax-theme.json` | Item de registry (`registry:theme`) para `npx shadcn add` |
| `../tokens/tokens.css` | As mesmas variáveis em HEX, para HTML/CSS sem Tailwind |

## Com shadcn/ui (Tailwind v4)

Opção 1, pelo registry (o projeto precisa já ter rodado `npx shadcn@latest init`):

```
npx shadcn@latest add ./design-system-empresax/shadcn/registry/empresax-theme.json
```

Se o arquivo for publicado num servidor interno, use a URL no lugar do caminho. O comando grava as variáveis em `:root` e `.dark` e os mapeamentos em `@theme inline` do `globals.css`.

Opção 2, à mão: no `globals.css`, depois de `@import "tailwindcss";`, troque os blocos `:root`, `.dark` e `@theme inline` pelo conteúdo de `empresax.css`.

Depois disso os componentes do shadcn/ui (`Button`, `Card`, `Badge`…) já saem com o azul EMPRESAX, os cinzas K e o raio de 6 px. As extensões EMPRESAX viram classes do Tailwind:

```html
<span class="bg-status-vencida-fundo text-status-vencida-texto">▲ Vencida</span>
<div class="border-l-4 border-warning text-warning">Passado previsto, não executado</div>
<rect class="fill-serie-seq-1" />  <!-- série com ordem: serie-seq-1 (maior) … serie-seq-4 (menor, com contorno) -->
```

## Com Tailwind v3

Importe `empresax-tailwind-v3.css` no CSS global e, no `tailwind.config.js`, mapeie as cores como o shadcn/ui fazia no v3:

```js
colors: {
  border: "hsl(var(--border))", input: "hsl(var(--input))", ring: "hsl(var(--ring))",
  background: "hsl(var(--background))", foreground: "hsl(var(--foreground))",
  primary: { DEFAULT: "hsl(var(--primary))", foreground: "hsl(var(--primary-foreground))" },
  // secondary, destructive, muted, accent, popover, card: mesmo padrão
  chart: { 1: "hsl(var(--chart-1))", 2: "hsl(var(--chart-2))", 3: "hsl(var(--chart-3))", 4: "hsl(var(--chart-4))", 5: "hsl(var(--chart-5))", 6: "hsl(var(--chart-6))" },
  "serie-seq": { 1: "hsl(var(--serie-seq-1))", 2: "hsl(var(--serie-seq-2))", 3: "hsl(var(--serie-seq-3))", 4: "hsl(var(--serie-seq-4))" },
  "status-vencida": "hsl(var(--status-vencida))", // e as demais --status-*, --success, --warning, --info
},
borderRadius: { lg: "var(--radius)", md: "calc(var(--radius) - 2px)", sm: "calc(var(--radius) - 4px)" },
```

## Sem shadcn/ui (HTML/CSS puro)

Inclua `../tokens/tokens.css` antes do seu CSS e use as variáveis: `background: var(--primary); color: var(--primary-foreground);`. O modo escuro vale para qualquer elemento com a classe `dark` (só na tela; na impressão fica claro). Exemplos de cada componente estão na seção 10 de `../index.html`.

## Regras que o tema sozinho não garante

- **Status** (`--status-*`) só com texto ou forma (▲ ■ □ ● ○), nunca só a cor; e nunca como cor de série.
- **Séries** de gráfico: `chart-1` para série única; categorias sem ordem na ordem chart-1…6 (até 6; `chart-6` é extensão EMPRESAX); séries com ordem (anos, faixas) em `serie-seq-1…4`, com contorno ou rótulo no tom 4 (abaixo de 3:1).
- **Texto e fundo:** preto/K80 sobre branco (web corporativa). O azul-escuro `#163247` e a página `#F3F7F9` são só do dashboard (`meio.dashboard` no `tokens.json`).
- **Fonte:** `Helvetica, Arial, sans-serif` — Helvetica onde existir, Arial como substituta declarada.
- **Marca:** a assinatura EMPRESAX é sempre o arquivo oficial (`../img/`); no fundo escuro, a versão negativa. O azul claro do modo escuro (`#7FB0EA`) é de interface, não substitui o azul da marca.
- **Modo escuro** (`.dark`): fundo cinza azulado `#17202A`, cartão `#1F2A36`. Só na web/tela; slides, documentos, impressão e Power BI usam o claro.
- O azul `#0057A5` foi fixado em 23/10/2026 (conversão ICC do CMYK do manual); falta o RGB/Pantone oficial da Comunicação.

## Limites

- Node/npm não estava disponível onde estes arquivos foram gerados: o `npx shadcn add` com este item **não foi executado** aqui. O item segue o esquema publicado em `https://ui.shadcn.com/schema/registry-item.json`; teste num projeto antes de distribuir.
- `--destructive-foreground` não é mais usado pelos componentes do shadcn/ui v4; foi mantido para o v3 e para os meios Office.

## Licença e atribuição

Os nomes dos tokens, o formato do tema e a anatomia dos componentes seguem o **shadcn/ui**, distribuído sob a licença MIT. Esta pasta não contém código-fonte do shadcn/ui, só valores EMPRESAX nos nomes dele. Aviso de licença do shadcn/ui:

```
MIT License

Copyright (c) 2023 shadcn

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

A marca EMPRESAX e as marcas EmpresaX, Parceira-A e Parceira-B **não** estão sob licença MIT: seguem o Manual de Identidade Visual EMPRESAX e a Comunicação EMPRESAX.
