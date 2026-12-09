---
name: design-auditoria
description: Roteiro para auditar um dashboard, página de Power BI, captura de tela, protótipo HTML ou spec Vega/Deneb — passo a passo, escala de severidade, checagem de consistência dos dados e modelo de relatório. Inclui scripts/paleta.py (contraste WCAG e simulação de daltonismo com ΔE2000). Usar sempre que pedirem análise, crítica, revisão ou nota de um visual.
---

# Auditoria de design de dashboards

Usar junto com `design-percepcao`, `design-dashboards` e `design-usabilidade` (os princípios) — esta skill é o **procedimento**.

## 1. Preparar

1. **Ver o material de verdade.** Imagem: abrir com Read e olhar cada cartão. Página Power BI (PBIP): ler `visual.json` e as specs Deneb. Protótipo: abrir o HTML/CSS.
2. **Contexto:** quem lê, que decisão toma, em que meio (monitor, projetor, impressão, celular). Se não souber, dizer qual suposição foi usada.
3. **Inventário:** listar cada cartão/visual com: pergunta que responde, medida, período, referência (meta/ano anterior), tipo de gráfico.

## 2. Checar os dados ANTES do design (Cairo: primeiro "verdadeiro")

Fazer as contas que a tela permite. Erros de dado custam mais credibilidade que erros de estética.

- [ ] Partes somam o todo (percentuais = 100%, subtotais = total)?
- [ ] Médias/acumulados batem com a série mostrada? (ex.: média dos meses = acumulado exibido)
- [ ] Período de cada cartão = período do cabeçalho? Defasagem explicada?
- [ ] Série temporal completa? Mês faltando aparece como lacuna?
- [ ] Contadores de tempo ("dias sem…") usam a mesma data de corte do resto?
- [ ] Indicadores que medem a mesma coisa em lugares diferentes concordam (ou a diferença de definição está escrita)?
- [ ] Unidades e siglas com definição única (a sigla e o subtítulo não se contradizem)?
- [ ] Denominador presente ("3º de quantos?", "75 de quantos pontos?")?
- [ ] Status coerente com o valor (verde no limite da meta merece "atenção")?

Calcular e mostrar a conta no relatório ("78+7+6+6 = 97%").

## 3. Passar pelas camadas

| Camada | Pergunta-guia | Skill |
|---|---|---|
| A. Propósito | Cada visual responde a uma pergunta de negócio? Algo sobra ou falta? | design-dashboards 1 |
| B. Hierarquia e layout | O mais importante está na área nobre e maior? A grade está alinhada? | design-dashboards 7 |
| C. Contexto dos KPIs | Valor + período + referência + Δ + status? | design-dashboards 2 |
| D. Gráficos | Tipo certo, canal certo, eixos honestos, mesma escala onde se compara? | design-percepcao 2–4 |
| E. Cor e destaque | A cor diz algo? Exceções saltam? Paleta acessível? | design-percepcao 5, 7 |
| F. Dados-tinta | O que é redundante ou decorativo? | design-dashboards 3 |
| G. Texto | Títulos com conclusão? Siglas? Caixa alta? Tamanhos? | design-dashboards 5, design-usabilidade 4 |
| H. Interação | Clicáveis óbvios, feedback, filtros visíveis, voltar ao início? | design-usabilidade 2, 6 |
| I. Acessibilidade | Contraste medido, cor não é o único meio, alvos ≥ 24 px? | design-usabilidade 5 |
| J. Narrativa | Que ligações entre cartões a tela esconde? | design-dashboards 8 |

Para contraste e cores, **medir** — não estimar a olho (ver seção 6). Em imagem, as cores amostradas são aproximadas (compressão, antisserrilhamento); dizer isso no relatório.

## 4. Severidade (Nielsen, adaptada)

| Nível | Nome | Critério |
|---|---|---|
| 4 | Crítico | Dado errado ou leitura que leva a decisão errada |
| 3 | Grave | A mensagem principal não aparece, ou exige esforço alto para ser entendida |
| 2 | Moderado | Inconsistência, ruído ou acessibilidade abaixo do mínimo |
| 1 | Cosmético | Acabamento |

## 5. Modelo de relatório (em português)

```
## Veredito
2–3 frases: o que funciona, o problema central, o efeito no leitor.

## O que funciona (manter)
Tabela princípio → onde aparece.

## Problemas por princípio
### <princípio> (<autor, obra/ano>)
Fato observado com números → por que importa → correção concreta.

## Inconsistências de dados
Tabela: # · achado (com a conta) · por que é problema.

## Histórias escondidas
Ligações entre cartões que o painel não mostra.

## Proposta
Wireframe ASCII (opcional) + lista priorizada (dados → mensagem/cor → layout → limpeza → acessibilidade).
```

**Regras de redação:**
- Todo achado tem **localização** (cartão/visual), **evidência** (número, cor medida) e **correção**.
- Citar o autor só quando o princípio sustenta a correção; nada de lista de nomes.
- Separar fato observado de suposição ("se o custo menor é melhor…").
- Reconhecer onde a evidência é discutida (zero no eixo de linha; "chartjunk" × memorização).
- Não inventar KPIs (Artigo VIII da constituição): sugerir métrica nova só como pergunta ao usuário.

## 6. Script `scripts/paleta.py`

Sem dependências (Python 3.8+), rodar a partir da raiz do projeto com `python -I`:

- `paleta.py contraste COR1 COR2` — razão de contraste WCAG e se passa em 4,5:1 (texto) e 3:1 (texto grande / elementos gráficos).
- `paleta.py paleta COR COR ... [--fundo COR]` — contraste de cada cor com o fundo (WCAG 1.4.11) e distância ΔE2000 entre cada par em visão normal, protanopia, deuteranopia e tritanopia (matrizes de Machado, Oliveira & Fernandes, 2009, severidade 1,0).

Exemplo: `python -I .claude/skills/design-auditoria/scripts/paleta.py paleta "#D84A52" "#E6A52C" "#239874" "#8898A4" --fundo "#FFFFFF"`

Limiares de ΔE2000 (heurísticos, para marcas pequenas de gráfico): < 10 = difícil distinguir; 10–20 = só em áreas grandes ou com reforço (texto/forma); ≥ 20 = bom.
