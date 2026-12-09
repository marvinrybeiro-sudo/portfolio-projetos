# Atualização v2.3 (05/12/2026) — só o necessário
- `dados.json` v2.3: diretorias REFINARIA, PORTO, REDUÇÃO, PAE (PAE com zero em 2026); não existe mais OUTRAS. `app.js`: DIRS/DIRN, textos da documentação e pendência P4 trocados; `regras_aplicadas.diretorias_outras` (inexistente) substituído por `remapeadas_para_refinaria`.
- Novo: campo "TAG" na barra de filtros (lista de autocompletar nativa, Enter) abre um painel com resumo da TAG (diretoria, áreas, valor, 11 meses, classificações, 6 linhas). Teste: `?tag=eq-100-tq-01`. A página de classificação e a lista completa de linhas ficam só no B.
- Rodar `python -I gera_dados.py` (dados.js tem 2,76 MB). Capturas novas em `capturas_v2/`.

# Protótipo — Controle de Andaimes (v2, 05/12/2026: Diretoria e Área)

**Situação:** aguardando aprovação do usuário. Nada foi gravado no Power BI (sem spec Deneb, sem PBIR).

Abrir `index.html` no navegador (funciona em `file://`; os dados estão embutidos em `dados.js`).
Parâmetros de teste na URL: `?pagina=mensal|perm|areas|doc`, `mes=2026-08`, `diretoria=PORTO`, `area=PORTO|MANUTENÇÃO` (chave Diretoria|Área), `cross=area:DIR|ÁREA` (ou `mes:2026-08`, `grupo:REC`, `gperm:FIXO`, `faixa:f4:RECOBRANÇA`), `aba=0..3`, `etiquetas=1`, `notas=1`, `rodape=0`.

## Arquivos

| Arquivo | Papel |
|---|---|
| `index.html` · `estilo.css` · `app.js` | página 1600 × 900 escalada para a janela; 4 páginas com menu |
| `dados.json` | saída da réplica das regras (`qualidade/scripts/replica_v2.py`, 03/12/2026 19:18) — **fonte única dos números** |
| `gera_dados.py` | `python -I gera_dados.py` → grava `dados.js` (`window.DADOS`) sem mudar nenhum número |
| `img/empresax-assinatura-cor-456.png` | cópia da assinatura oficial (`marca-empresax/templates/assets/`) |
| `capturas/*.png` | capturas do Edge headless (1600 × 960) usadas na conferência |

`dados.js` está no `.gitignore`; `dados.json` e `capturas/` também têm dados reais — não publicar fora do repositório privado.

## v2 — vocabulário Diretoria e Área (05/12/2026)

- Filtros: Mês, Diretoria (Todas, Refinaria, Porto, Redução, Outras), Área (lista agrupada por diretoria), Limpar. Saiu "Planta/Origem".
- "Refinaria × Redução" virou "Valor por diretoria" (4 barras, clique filtra). "Áreas e C.C" virou "Áreas"; "C.C" virou "Área" em todo texto, dica, rodapé e nota.
- Área = chave Diretoria|Área (OFICINA CENTRAL existe em REDUÇÃO e OUTRAS): a diretoria aparece como etiqueta/parênteses só nas homônimas.
- Nomes de área exatamente como em `dados.json`, sem padronização na interface; nomes longos são cortados e a dica traz o nome completo. (Decisão do usuário: nomes como na fonte; `dados.json` está sendo regerado para isso — regerar `dados.js` depois com `python -I gera_dados.py`.)
- Documentação: nova aba "Diretoria e Área" (documentacao-regras.md 6), abas Correções e Fontes/limites; sem tabela de unificação de nomes.
- Agora com dado (sem aviso): assets distintos por Área e por grupo isolado; assets em permanência por Total, diretoria, Área ou grupo; faixas de idade por diretoria e por Área; top assets acumulado até o mês selecionado (Total e por diretoria).

## Conferência (nov/26, `dados.json`)

Total R$ 154.353,43 (tela: R$ 0,42 mi) · permanência R$ 71.471,39 (R$ 71,5 mil, 46,3%) · 677 andaimes / 471 assets · REFINARIA R$ 112.037,22 · PORTO R$ 24.853,39 · REDUÇÃO R$ 16.674,42 · OUTRAS R$ 788,40 (soma = total).

## O que cada página mostra (nov/26, Todas)

| Página | Visuais | Números-chave de nov/26 |
|---|---|---|
| Visão Mensal | resumo · 4 KPIs (valor, permanência, ml montado, andaimes) · colunas empilhadas jan–nov por grupo · Valor por diretoria · maiores áreas | R$ 154.353,43 (−7,6% vs out; −16,5% vs média jan–nov R$ 0,50 mi) · permanência R$ 71.471,39 = 46,3% · 677 andaimes / 471 assets · 12.412 ml montados |
| Permanência | resumo · 4 KPIs · faixas de idade recobrança × fixo · recobrança × fixo por mês · top assets do ano | recobrança R$ 54.547,73 + fixo R$ 16.923,66 · 435 andaimes (336 + 99) · 24.487 ml · 49% do custo em andaimes com 12 meses ou mais |
| Áreas | resumo · Pareto jan–mês · mapa C.C × mês | jan–nov R$ 5,49 mi em 40 áreas · 10 áreas = 80% · ASSET INTEGRITY R$ 1,06 mi (19,3%) |
| Documentação | 4 abas: como calculamos · Diretoria e Área · correções · fontes, data de corte e limites | SPOT 2026 R$ 150.774,31 · correção C001/C002 (linha 6037) set/26 Refinaria R$ 191.407,89 → R$ 151.973,22 (−R$ 39.434,66) |

Conferência: totais por mês e por planta batem com `modelagem/proposta-modelo.md` 8 (os KPIs usam o registro exato `kpis_mes`/`kpis_mes_diretoria`; recortes por C.C/grupo somam a tabela `mensal`).

## Decisões pendentes (marcadas no painel "Notas do protótipo")

| # | Pergunta | O protótipo assume |
|---|---|---|
| P1 | FIXO entra na permanência? | **Sim**, separado da recobrança (nov/26: R$ 71,5 mil cai para R$ 54,5 mil sem fixo) |
| P2 | 3 nomes ambíguos (Geraldo Amorim, Denis Lobo, José × José Sales) | 1ª área da lista; 11 linhas / R$ 2.023,61 mudariam de área; diretoria não muda |
| P3 | HH fora do ml físico? | **Sim** (237,84 ml no ano) |
| P4 | PAE → OUTRAS | Sim (A CONFIRMAR): 10 linhas, R$ 1.824,03 |
| P5 | Áreas genéricas × detalhadas (PRECIPITAÇÃO × PRECIPITAÇÃO MANUTENÇÃO PROCESSO etc.) | Não unificadas |

## Outras premissas

- Grupos no empilhamento (ordem fixa, base → topo): Montagem (HN + HE + noturno) · Recobrança · Fixo · HH, ajuste e desmontagem · SPOT.
- **ml montado** = HN + HE + noturno + ajuste (definição da réplica); desmontagem fica fora.
- Média = meses de jan até o mês selecionado (2026 não tem 12 meses).
- Faixas pedidas (até 3 / 3–6 / 6–12 / > 12) montadas das 6 faixas da réplica: < 3 = 0–2 meses completos; 3–5; 6–11; 12 ou mais. "Sem data de início" aparece só quando tem valor (mar e abr/26, 1 linha cada).
- KPIs sem cor de status: não há meta. ▲▼ indicam só direção.
- Clique num visual = filtro cruzado único (como no Power BI), aparece como etiqueta "Filtrado por … ✕" ao lado dos segmentadores e some ao trocar de página. Segmentadores (Mês, Diretoria, Área) sincronizados entre páginas.
- Itens não selecionados ficam com 45% de opacidade (contexto). Isso baixa o contraste deles de propósito; o valor exato está na dica.

## Medida a gerar (o protótipo ainda avisa no visual)

- Assets distintos para **Área + grupo juntos** ou para **conjunto de grupos** (Montagem = 3 grupos): `dados.json` só tem Área, diretoria e grupo isolados.
- Assets em permanência para Área + grupo ou faixa de idade agrupada (menos de 3 meses, 12 meses ou mais).
- Top assets com recorte por Área ou por grupo saem das listas da réplica (30 Total, 15 por diretoria); no modelo é Top N.
- Textos dinâmicos (`[Texto Resumo Mês]`, `[Texto Resumo Permanência]`, `[Texto Resumo Áreas]`, `[Texto Data de Corte]`), `[Mês Selecionado?]`, `[% do Mês]`, `[% Acumulado Pareto]`, médias do ano de ml/andaimes/permanência, colunas `Grupo Visual` e `Faixa Visual`.

## Cores e contraste (paleta.py, sobre branco)

Séries: Montagem #0057A5 7,22:1 · Recobrança #A98C70 3,15:1 · Fixo #3795BE 3,38:1 · HH/ajuste/desm. #808284 3,86:1 · SPOT #1F3A4D 11,86:1. Pares vizinhos no empilhamento com ΔE ≥ 20 em todas as simulações, exceto Fixo × cinza (16,5–22,0, "atenção") → rótulo direto e borda branca entre camadas. SPOT #1F3A4D × Montagem: ΔE 14–18, mas nunca ficam vizinhos.
Texto: #163247 12,3:1 na página · #566978 5,69:1 branco / 5,28:1 página · #135B93 6,61:1 · selo "a confirmar" #8A5A00/#F5EBD9 5,01:1 · selo "aplicada" #17694F/#DCEFE9 5,54:1 · etiqueta de filtro #0057A5/#E6EEF6 6,17:1.
Mapa de calor: 5 faixas (10/20/40/60% do maior valor, regra "Percentual" da formatação condicional): #E6EEF6, #A9C6E8, #7FAEDD com texto #163247 (≥ 5,69:1); #0057A5, #092340 com texto branco (≥ 7,22:1). As 3 cores claras ficam < 3:1 com o branco, mas a célula traz o número escrito.

## Teste feito

Edge headless (sem Node no ambiente): 10 capturas e demais em `capturas/` (versão anterior em `_antes_vocab/`), incluindo filtro cruzado por mês (07), por C.C com "medida a gerar" (08), diretoria Porto (09), faixa ≥ 12 meses (10), Redução + C.C (11) e painel de notas + rodapé aberto (12). Sem erro de script (página renderiza nos 4 menus).

## Histórico

- v1 · 03/12/2026 — primeira versão para aprovação.
