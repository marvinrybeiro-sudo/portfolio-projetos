# Protótipo — Controle de Andaimes (v1, 03/12/2026)

**Situação:** aguardando aprovação do usuário. Nada foi gravado no Power BI (sem spec Deneb, sem PBIR).

Abrir `index.html` no navegador (funciona em `file://`; os dados estão embutidos em `dados.js`).
Parâmetros de teste na URL: `?pagina=mensal|perm|areas|doc`, `mes=2026-08`, `planta=Refinaria`, `diretoria=PORTO`, `cross=cc:ABC` (ou `mes:2026-08`, `grupo:REC`, `gperm:FIXO`, `faixa:f4:RECOBRANÇA`), `aba=0..2`, `etiquetas=1`, `notas=1`, `rodape=0`.

## Arquivos

| Arquivo | Papel |
|---|---|
| `index.html` · `estilo.css` · `app.js` | página 1600 × 900 escalada para a janela; 4 páginas com menu |
| `dados.json` | saída da réplica das regras (`qualidade/scripts/replica_v2.py`, 03/12/2026 19:18) — **fonte única dos números** |
| `gera_dados.py` | `python -I gera_dados.py` → grava `dados.js` (`window.DADOS`) sem mudar nenhum número |
| `img/empresax-assinatura-cor-456.png` | cópia da assinatura oficial (`marca-empresax/templates/assets/`) |
| `capturas/*.png` | capturas do Edge headless (1600 × 960) usadas na conferência |

`dados.js` está no `.gitignore`; `dados.json` e `capturas/` também têm dados reais — não publicar fora do repositório privado.

## O que cada página mostra (nov/26, Todas)

| Página | Visuais | Números-chave de nov/26 |
|---|---|---|
| Visão Mensal | resumo · 4 KPIs (valor, permanência, ml montado, andaimes) · colunas empilhadas jan–nov por grupo · Refinaria × Redução · maiores C.C | R$ 154.353,43 (−7,6% vs out; −16,5% vs média jan–nov R$ 0,50 mi) · permanência R$ 71.471,39 = 46,3% · 677 andaimes / 471 assets · 12.412 ml montados |
| Permanência | resumo · 4 KPIs · faixas de idade recobrança × fixo · recobrança × fixo por mês · top assets do ano | recobrança R$ 54.547,73 + fixo R$ 16.923,66 · 435 andaimes (336 + 99) · 24.487 ml · 49% do custo em andaimes com 12 meses ou mais |
| Áreas e C.C | resumo · Pareto jan–mês · mapa C.C × mês | jan–nov R$ 5,49 mi em 41 C.C · 10 C.C = 80% · ASSET INTEGRITY R$ 1,06 mi (19,3%) |
| Documentação | 3 abas: como calculamos · C.C e correções · fontes, data de corte e limites | SPOT 2026 R$ 150.774,31 · correção C001/C002 (linha 6037) set/26 Refinaria R$ 191.407,89 → R$ 151.973,22 (−R$ 39.434,66) |

Conferência: totais por mês e por planta batem com `modelagem/proposta-modelo.md` 8 (os KPIs usam o registro exato `kpis_mes`/`kpis_mes_diretoria`; recortes por C.C/grupo somam a tabela `mensal`).

## Decisões pendentes (marcadas no painel "Notas do protótipo")

| # | Pergunta | O protótipo assume | Efeito se mudar |
|---|---|---|---|
| P1 | FIXO entra na permanência? | **Sim**, sempre separado da recobrança (cor, painel, linha) | nov/26: permanência cai de R$ 71,5 mil para R$ 54,5 mil |
| P2 | C.C de Geraldo Amorim, Denis Lobo, José × José Sales | 1º da lista (C.C mais detalhado) | 11 linhas / R$ 2.023,61 mudam de C.C (Pareto, mapa) |
| P3 | HH fora do ml físico? | **Sim** | 237,84 ml no ano |

## Outras premissas

- Grupos no empilhamento (ordem fixa, base → topo): Montagem (HN + HE + noturno) · Recobrança · Fixo · HH, ajuste e desmontagem · SPOT.
- **ml montado** = HN + HE + noturno + ajuste (definição da réplica); desmontagem fica fora.
- Média = meses de jan até o mês selecionado (2026 não tem 12 meses).
- Faixas pedidas (até 3 / 3–6 / 6–12 / > 12) montadas das 6 faixas da réplica: < 3 = 0–2 meses completos; 3–5; 6–11; 12 ou mais. "Sem data de início" aparece só quando tem valor (mar e abr/26, 1 linha cada).
- KPIs sem cor de status: não há meta. ▲▼ indicam só direção.
- Clique num visual = filtro cruzado único (como no Power BI), aparece como etiqueta "Filtrado por … ✕" ao lado dos segmentadores e some ao trocar de página. Segmentadores (Mês, Planta, Diretoria) sincronizados entre páginas.
- Itens não selecionados ficam com 45% de opacidade (contexto). Isso baixa o contraste deles de propósito; o valor exato está na dica.

## Medida a gerar (pedir ao especialista-dados)

O visual mostra o selo "medida a gerar" quando o recorte não existe em `dados.json`:
- Assets distintos com filtro de C.C ou de grupo; assets em permanência para Todas/Refinaria (réplica só por diretoria; somar diretorias conta a mesma TAG 2× em jan–mar). No modelo: `[Assets Distintos]`, `[Assets em Permanência]`.
- Faixas de idade por diretoria (Refinaria/Porto/PAE) ou por C.C.
- Top assets até o mês selecionado (a réplica traz o ano todo).

Medidas/colunas que o relatório vai precisar e não estão em `proposta-modelo.md` 7: `[Texto Resumo Mês]`, `[Texto Resumo Permanência]`, `[Texto Resumo Áreas]`, `[Mês Selecionado?]`, `[% do Mês]`, `[% Acumulado Pareto]`, médias do ano para ml/andaimes/permanência, meses em permanência por asset, `[Texto Data de Corte]`, coluna `Grupo Visual` em `Dim_GrupoCobranca` e `Faixa Visual` em `Dim_FaixaIdade`.

## Achados nos dados (para o especialista-dados)

- ÁREA crua da Redução tem grafias diferentes do mesmo C.C: "ELETRODOS CHUMBAMENTO**S** DE ANODOS" × "ELETRODOS CHUMBAMENTO DE ANODOS"; "ELETRODOS MPR/ MANUTENÇÃO" × "ELETRODOS MPR/MANUTENÇÃO". Aparecem como 2 C.C no Pareto.
- "OFICINA CENTRAL" existe na Redução e no PAE (mesmo nome, diretorias diferentes); o protótipo junta pelo nome.

## Cortado por redundância (vs BI atual)

Barra "Total pago por Diretoria" (repetia cartão e segmentador) · linha de ml no histórico (eixo duplo) · 20 rótulos com centavos (ficou o total só no mês selecionado, no máximo e no mínimo) · legenda separada (rótulo direto) · tabela de linhas na página principal (vai para o detalhe) · segmentadores TAG/Área/Tipo · idade média/mediana (faixas mostram a distribuição) · Δ por C.C em barras divergentes (o Δ está na tabela de C.C) · eixo de % acumulado do Pareto (vira texto + linha dos 80%).

## Cores e contraste (paleta.py, sobre branco)

Séries: Montagem #0057A5 7,22:1 · Recobrança #A98C70 3,15:1 · Fixo #3795BE 3,38:1 · HH/ajuste/desm. #808284 3,86:1 · SPOT #1F3A4D 11,86:1. Pares vizinhos no empilhamento com ΔE ≥ 20 em todas as simulações, exceto Fixo × cinza (16,5–22,0, "atenção") → rótulo direto e borda branca entre camadas. SPOT #1F3A4D × Montagem: ΔE 14–18, mas nunca ficam vizinhos.
Texto: #163247 12,3:1 na página · #566978 5,69:1 branco / 5,28:1 página · #135B93 6,61:1 · selo "a confirmar" #8A5A00/#F5EBD9 5,01:1 · selo "aplicada" #17694F/#DCEFE9 5,54:1 · etiqueta de filtro #0057A5/#E6EEF6 6,17:1.
Mapa de calor: 5 faixas (10/20/40/60% do maior valor, regra "Percentual" da formatação condicional): #E6EEF6, #A9C6E8, #7FAEDD com texto #163247 (≥ 5,69:1); #0057A5, #092340 com texto branco (≥ 7,22:1). As 3 cores claras ficam < 3:1 com o branco, mas a célula traz o número escrito.

## Teste feito

Edge headless (sem Node no ambiente): 12 capturas em `capturas/`, incluindo filtro cruzado por mês (07), por C.C com "medida a gerar" (08), diretoria Porto (09), faixa ≥ 12 meses (10), Redução + C.C (11) e painel de notas + rodapé aberto (12). Sem erro de script (página renderiza nos 4 menus).

## Histórico

- v1 · 03/12/2026 — primeira versão para aprovação.
