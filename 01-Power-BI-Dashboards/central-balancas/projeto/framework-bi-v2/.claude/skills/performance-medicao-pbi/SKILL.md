---
name: performance-medicao-pbi
description: Medir antes de otimizar no Power BI — Performance Analyzer (roteiro para o usuário e leitura do JSON exportado), DAX Studio com Server Timings (FE × SE), VertiPaq Analyzer, tempo de atualização por consulta (Diagnóstico de consulta), orçamentos por página/visual, linha de base e comparação antes/depois. Usar em qualquer queixa de lentidão e antes/depois de cada otimização.
---

# Medição de desempenho

## 1. Regra
Sem linha de base medida, não há otimização — só opinião. Toda proposta registra **antes**, **depois** e **ganho**.

## 2. Orçamentos sugeridos
| Item | Meta | Alerta |
|---|---|---|
| Página abrir (todos os visuais) | < 3 s | > 5 s |
| Consulta DAX de um visual | < 500 ms | > 1 s |
| Render Deneb (após dados) | < 300 ms | > 800 ms |
| Clique de filtro cruzado | < 1 s | > 2 s |
| Atualização do modelo | definir com o usuário | 2× a linha de base |

## 3. Performance Analyzer (roteiro ao usuário)
1. Exibir › Performance Analyzer › Iniciar gravação.
2. **Atualizar visuais** (botão do painel) com a página de interesse; depois 3 cliques típicos.
3. Parar › Exportar → `performance/dados/AAAA-MM-DD-<pagina>.json`.
4. Repetir 3× (cache frio e quente) — usar a mediana.

Leitura do JSON: por visual, somar `Query`, `Visual display`, `Other`; ordenar; separar nativo × Deneb. "Other" alto = visual esperando outros (muitos visuais na página).

## 4. DAX Studio
Copiar a consulta do visual (Performance Analyzer › Copiar consulta) → DAX Studio, Server Timings ligado, cache limpo. **SE** alto = varredura/cardinalidade; **FE** alto = iteração/`CALLBACKDATAID` (medida chamada por linha, `IF` em iterador). VertiPaq Analyzer: tamanho por tabela/coluna, cardinalidade, colunas que podem sair.

## 5. Atualização
Ferramentas › Diagnóstico de consulta (Power Query) ou cronometrar "Atualizar" por tabela no Serviço (Histórico de atualizações). Procurar: mesmo arquivo lido várias vezes, passos por linha.

## 6. Registro
`performance/linha-de-base.md`: data, versão (commit), máquina, página, métrica, valor; `performance/propostas/NN-<tema>.md` com hipótese, mudança, resultado medido. Ganho < 10 % e risco alto → não vale.
