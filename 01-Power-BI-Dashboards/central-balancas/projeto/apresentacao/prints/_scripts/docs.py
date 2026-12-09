import json, html, pathlib, shutil
AQUI = pathlib.Path(__file__).resolve().parent
DEST = pathlib.Path("C:/Users/usuario/Downloads/CentralBalancas/apresentacao/prints")
inv = json.loads((AQUI / "inventario.json").read_text(encoding="utf-8"))
COR = {"render Deneb com dados reais": "#0057A5", "diagrama": "#566978", "design system": "#17694F"}
def cor(o):
    if o.startswith("composição"): return "#8A5A00"
    if o.startswith("protótipo HTML aprovado"): return "#123E60"
    if o.startswith("protótipo HTML ("): return "#B83740"
    return COR.get(o, "#566978")

# ---------------- contato.html ----------------
cards = ""
for i in inv:
    n = i["arquivo"][:2]
    obs = f'<div class="o">{html.escape(i["obs"])}</div>' if i["obs"] else ""
    cards += f'''<figure><a href="{i["arquivo"]}" target="_blank"><img loading="lazy" src="{i["arquivo"]}" alt="{html.escape(i["descricao"])}"></a>
<figcaption><b>{html.escape(i["arquivo"])}</b><span class="tag" style="background:{cor(i["origem"])}">{html.escape(i["origem"])}</span>
<div>{html.escape(i["descricao"])}</div><div class="m">{html.escape(i["data"])} · etapa {html.escape(i["etapa"])} · {i["w"]} × {i["h"]} px</div>{obs}</figcaption></figure>'''
pagina = f'''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Contato: acervo de prints da Central de Balanças</title>
<style>body{{margin:0;font-family:Arial,Helvetica,sans-serif;background:#F3F7F9;color:#163247}}
header{{padding:20px 28px;background:#fff;border-bottom:1px solid #C5D8EA}} h1{{margin:0 0 6px;font-size:24px;color:#0057A5}}
.av{{margin:12px 0 0;padding:10px 14px;background:#FBEFD9;border-left:4px solid #8A5A00;font-size:16px;line-height:22px}}
.leg{{margin-top:10px;font-size:14px;color:#566978}} main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:18px;padding:22px 28px}}
figure{{margin:0;background:#fff;border:1px solid #E3EBF0;border-radius:6px;padding:10px}} img{{width:100%;height:240px;object-fit:contain;background:#F3F7F9;display:block;border-radius:4px}}
figcaption{{font-size:14px;line-height:20px;margin-top:8px}} .tag{{display:inline-block;margin-left:8px;padding:1px 8px;border-radius:10px;color:#fff;font-size:14px}}
.m{{color:#566978}} .o{{color:#8A5A00;margin-top:2px}}</style>
<header><h1>Central de Balanças: acervo de prints para a apresentação</h1>
<div>{len(inv)} imagens em ordem cronológica da história do projeto. Clique numa miniatura para abrir a imagem no tamanho original.</div>
<div class="av"><b>Confidencialidade:</b> as imagens contêm dados reais da EMPRESAX (TAGs, datas, diretorias, contagens). Antes de apresentar fora da empresa, passar pelo portfolio-revisor e pela Comunicação (portfolio/briefing.md).</div>
<div class="leg"><b>Nenhuma imagem é print do Power BI Desktop.</b> Etiquetas: render Deneb com dados reais (specs do PBIP) · composição (renders + nativos representados) · protótipo HTML · diagrama · design system.</div></header>
<main>{cards}</main></html>'''
(DEST / "contato.html").write_text(pagina, encoding="utf-8")

# ---------------- LEIA-ME.md ----------------
linhas = "\n".join(f"| {i['arquivo'][:2]} | `{i['arquivo']}` | {i['data']} | {i['etapa']} | {i['descricao']} | {i['origem']} | {i['obs']} |" for i in inv)
leia = f'''# Acervo de prints para a apresentação da história da Central de Balanças

Pasta gerada em 23/11/2026, **antes de qualquer edição de visual no PBIP**. Nada foi alterado em `testepbip/`, `deneb/`, `prototipos/` ou no gerador, e nenhum commit foi feito.

## Aviso de confidencialidade

As imagens têm **dados reais da EMPRESAX**: TAGs de balanças e pesos, datas de calibração, nomes de diretorias e áreas, contagens e HH, além da assinatura da marca. **Antes de apresentar fora da empresa, passar pelo `portfolio-revisor` e pela Comunicação EMPRESAX** (regras D1 a D10 em `portfolio/briefing.md`; as respostas A a E do briefing ainda estão em aberto). Dentro da empresa, conferir a quem a apresentação será exibida. Os diagramas (00 a 03 e 34) não têm dado operacional; os demais têm.

## Importante: nenhuma imagem desta pasta é print do Power BI Desktop

O Desktop não pôde ser aberto nem controlado. Cada imagem declara a origem:

| Origem | Como foi feita | Fidelidade |
|---|---|---|
| **render Deneb com dados reais** | `jsonSpec` gravado em cada `visual.json` do PBIP (idêntico a `deneb/*.json`, exceto `home.json`, ver observações) renderizado com `vl-convert` 1.9 e dataset montado a partir das planilhas locais | Alta para o desenho do visual; o Desktop pode diferir em fonte, dica de contexto, rolagem e animação |
| **composição** | renders Deneb colocados nas posições e tamanhos do `visual.json` + segmentadores, botões, assinatura e textos nativos **desenhados em HTML** | Boa para o layout; os controles nativos são aproximações (não têm o visual exato do Desktop) |
| **protótipo HTML aprovado** | captura do palco 1600 × 900 (Edge headless) dos protótipos de `prototipos/` | É o protótipo, com os dados da época dele |
| **diagrama** | HTML + SVG no estilo EMPRESAX (azul #0057A5), lido dos `.tmdl` e do `CLAUDE.md` | Redesenho, não captura |
| **design system** | captura (Edge headless) do `design-system-empresax/index.html` e miniaturas do kit | Captura do documento local |

## Linha do tempo (uma linha por imagem)

| Nº | Arquivo | Data | Etapa | O que mostra | Origem | Observação |
|---|---|---|---|---|---|---|
{linhas}

Etapas conforme a tabela do `CLAUDE.md`. Imagens com sufixo "2x" nas descrições foram renderizadas com o dobro da resolução do visual (por exemplo, 3104 × 264 para um visual de 1552 × 132); as demais têm 1600 × 900.

## Premissas dos renders (leia antes de usar números)

- **Data de referência: 23/11/2026** (hoje). No Desktop, `[Data de Referência]` é "hoje" por padrão; os valores mudam com a data.
- **Cartões, árvore, agenda, lista e Início:** cópia local de `CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx` (modificada em 19/11/2026), com as regras do modelo replicadas por `prototipos/arvore-rotas/gera_dados.py` (cópia ajustada só para a data): Manutenível, TAG do peso = Asset Number, vínculo por Parent Asset, compartilhados por OBSERVAÇÕES. Resultado: **59 balanças** (3 vencidas, 1 até 30 dias, 55 em dia) e **326 pesos ativos** (0 vencidos, 24 até 30 dias, 302 em dia), "Esta semana" = 0. **Não foi conferido contra o Desktop** (o SharePoint pode ter versão mais nova da planilha).
- **Simulação:** réplica em Python do modelo (Dim_Atividade_eAM, Fato_WO, Atividade_Ocorrencia, visão **Planejado**, 1 técnico × 7 h seg–sex, sábado 0 = 35 HH por semana) sobre as bases do Orbit locais de 23/11/2026 (`basesorbit/`). A réplica (`replica.py`) é de outro agente da sessão, em andamento; os totais (12 semanas: 52 ocorrências, 271,5 HH, saldo +148,5 em 420 HH; 52 semanas: 245 ocorrências, 1.463 HH) coincidem com a saída dela. As semanas S48 a S50 aparecem vazias porque a visão Planejado ainda não tem WO nelas. O aviso de conferência (`Aviso da Simulação`) **não foi replicado**: no Desktop pode aparecer texto no rodapé do gráfico. `Fato_WO`/M não foram testados no Desktop (pendência do CLAUDE.md).
- **Estados forçados:** o cartão "Vencidas" selecionado, a árvore expandida, a semana S51 selecionada e o quadro de 700 ms da animação foram obtidos fixando sinais do Vega (`selecionada`, `alternados`, `semanaInterna`, `t0`/`t`); equivalem a cliques no Desktop, mas não são gravações dele.
- **Animação:** os renders usam `duracaoEntrada = 0` (estado final), exceto a imagem 17.
- **Ilustração da Início:** o "TOTAL ACUMULADO 12.480 t" é decorativo (não vem do modelo), conforme o protótipo aprovado de 29/10.

## Observações encontradas durante a captura (para decidir antes da regeneração)

1. **Visão Operacional sem menu no PBIP salvo:** a página `a1c0b2a1ad0e5e1a0001` do PBIP tem logo, traço, descritor, nome da página, 4 segmentadores e o botão Limpar filtros, mas **não tem os botões do menu** que `gerar_pagina.py` cria no topo. A regeneração vai alterar a página (conferir com o usuário se o menu é esperado).
2. **Estado salvo do relatório:** `pages.json` tem `activePageName` = "Como usar" (o Desktop gravou assim); o gerador define Início.
3. **Texto de "Como usar" defasado:** cita "Diretoria, Área e Vínculo dos pesos" mas o segmentador de vínculo não existe mais na Visão Operacional.
4. **Lista de calibrações (spec `proximas-calibracoes.json`):** no render, o selo "A VENCER ↓" encosta no texto da última linha atrasada (imagem 09 e 10). Pode ser efeito do render; vale conferir no Desktop.
5. **`deneb/home.json` × PBIP:** o sinal `cartoesA` é 204 no arquivo e 184 no PBIP (o gerador sobrescreve com a altura do topo de 27/10); as demais 6 specs são idênticas.
6. **Logo:** a assinatura usada hoje (114 × 77) mostra "EmpresaX · Parceira-A" dentro do quadro EMPRESAX; a comparação antes/depois do cabeçalho está nas imagens 27 a 30.

## Prints que só você pode tirar no Power BI Desktop

Objetivo: o estado **atual** das 4 páginas e do modelo, **antes** de rodar `python -I deneb/gerar_pagina.py`. Salve em `apresentacao/prints/desktop/` com os nomes sugeridos.

**Preparação (uma vez)**

1. Fechar o Desktop, se aberto, e abrir `testepbip/Central de Balanças.pbip`. **Não rodar o gerador e não salvar o arquivo** (o Desktop regrava páginas e specs ao salvar; ao fechar, escolher "Não salvar").
2. Windows com escala de tela em 100%. Em **Exibir › Tamanho real** (ou Exibir › Ajustar à página, se a tela for 1920 × 1080 ou maior) e o painel de Filtros recolhido; fechar os painéis Seleção e Marcadores.
3. **Página Inicial › Atualizar** uma vez, para os números de hoje (a data de referência é hoje). Se a atualização pedir login do site do Orbit, é esperado (é outro site do SharePoint).
4. Captura com **Win+Shift+S**, retângulo cobrindo só a área da página (1600 × 900 no zoom 100%); colar no Paint ou usar a notificação para salvar como PNG.
5. Antes de capturar, **esconder dados sensíveis só se a apresentação for externa**: caso contrário, capturar como está e passar pela revisão.

**Lista de capturas**

| Nº | Página / tela | Estado ou seleção | Nome sugerido | Observação |
|---|---|---|---|---|
| D01 | Início | Ao abrir, esperar 3 s (animação do herói termina; ilustração segue em loop) | `D01-inicio-estado-atual.png` | Se a página abrir em branco ou parada no primeiro quadro, capturar mesmo assim e registrar: é o teste do timer do Deneb |
| D02 | Início | Passar o mouse sobre o cartão "Simulação" (hover azul) | `D02-inicio-hover-cartao.png` | Mostra a navegação por botão transparente |
| D03 | Visão Operacional | Sem nenhum filtro (Limpar filtros antes) | `D03-visao-operacional-inicial.png` | Conferir se o menu do topo aparece (observação 1) |
| D04 | Visão Operacional | Clicar no cartão "Vencidas" | `D04-vo-cartao-vencidas.png` | Cartão escuro, árvore/agenda/lista filtradas |
| D05 | Visão Operacional | Árvore: abrir REFINARIA › CALCINAÇÃO › balança A-1 (clicar nos +); clicar no nome da balança | `D05-vo-arvore-expandida.png` | Pesos "(compartilhado)" e filtro cruzado |
| D06 | Visão Operacional | Buscar TAG: digitar o TAG de uma balança | `D06-vo-busca-tag.png` | A balança e os pesos dela |
| D07 | Visão Operacional | Passar o mouse sobre uma barra da agenda e sobre uma linha da lista | `D07-vo-dica-agenda.png`, `D07b-vo-dica-lista.png` | Dicas de contexto (detalhe sob demanda) |
| D08 | Visão Operacional | Clicar numa semana da agenda; rolar a agenda para a direita antes | `D08-vo-semana-clicada.png` | |
| D09 | Visão Operacional | Preencher "Próxima calibração entre" (bloco azul-claro) | `D09-vo-periodo.png` | Cartões e árvore não mudam, agenda e lista sim |
| D10 | Simulação | Estado ao abrir (Horizonte 12, Técnicos 1, Horas 7 e 0) | `D10-simulacao-inicial.png` | Conferir se os 4 campos mostram título + caixa (sem funil) e se o gráfico cabe |
| D11 | Simulação | Horizonte = 52 | `D11-simulacao-52-semanas.png` | |
| D12 | Simulação | Clicar numa semana do gráfico | `D12-simulacao-semana-clicada.png` | Resumo da semana no topo da lista |
| D13 | Simulação | Período no futuro (de hoje a +30 dias) | `D13-simulacao-periodo.png` | O passado simulado não existe mais na visão atual |
| D14 | Como usar | Ao abrir | `D14-como-usar.png` | Registrar o texto defasado (observação 3) |
| D15 | Modo Modelo (ícone da esquerda) | Diagrama com todas as tabelas, Exibir › Ajustar à tela | `D15-modelo-diagrama.png` | Sem selecionar nada; tabelas desconectadas à parte |
| D16 | Modo Modelo | Clicar na tabela `Hierarquia_Ativos` (relações destacadas) | `D16-modelo-hierarquia.png` | |
| D17 | Modo Modelo | Painel Propriedades com a relação `Busca_Tag` ↔ `Hierarquia_Ativos` (bidirecional) | `D17-modelo-relacao-busca.png` | |
| D18 | Power Query (Transformar dados) | Consulta `Dim_Atividade_eAM`, painel Etapas aplicadas | `D18-pq-dim-atividade.png` | **Sensível:** esconder ou borrar as URLs dos parâmetros `Orbit_Site` e `Orbit_Pasta` |
| D19 | Painel Dados | Pastas de medidas (Simulação, Interação por situação, Capacidade) | `D19-dados-medidas.png` | Mostra a organização das medidas |
| D20 | Editar visual do Deneb (um visual) | Editor com a spec JSON e a aba de dados | `D20-deneb-editor.png` | Não alterar nada; sair sem aplicar |

## Itens que já existem em `prototipos/simulacao-dual/` (não refeitos)

Outro agente está ajustando esta pasta; ela será incluída depois. Existem hoje: `captura/` (11 PNGs: `exemplo-12-atrasadas-quebra`, `exemplo-12-atrasadas-reagendadas`, `exemplo-12-dica-atrasadas`, `exemplo-12-dica-reagendadas`, `exemplo-12-lista-atrasadas`, `exemplo-52-semana`, `ideal-26-refinaria`, `planejado-12-area-refinaria`, `planejado-12-semana`, `planejado-12`, `planejado-26-exemplo`), `DISCOVERY.md` e `referencia-numeros.md`. Ficam entre as imagens 34 e 35 na ordem da história (protótipo Ideal × Planejado de 23/11).

## O que não foi aproveitado

- `prototipos/arvore-rotas/captura/*.png` (1660 × 1040, com a barra do protótipo) e `prototipos/home/captura/inicio.png` (1700 × 1180): foram refeitas em 1600 × 900 sem a barra; os arquivos originais seguem no lugar.
- **Figma:** não há imagem exportada local do Figma (só as miniaturas do kit PowerPoint, imagens 25 e 26). A cota do MCP acabou e não foi chamado. Dashboard e Slides do Figma não foram iniciados (CLAUDE.md).
- **Imagem do "antes" real:** não há print do relatório antigo nos arquivos; o antes é um diagrama (imagem 01) e o antes/depois do cabeçalho vem do protótipo (27 a 30). Se o PBIX antigo existir em `_arquivo/` do OneDrive, vale um print dele.

## Como refazer

Scripts em `_scripts/` (Python 3, `python -I`; `vl-convert-python`, `Pillow`; Edge headless). Dependem de `replica.py` e do cache do Orbit, que ficaram no scratchpad da sessão e não foram copiados (contêm dados). A ordem: `extrai_specs.py` › `dados_deneb.py` (testa) › `run_deneb.py` e `run_deneb2.py` › `compose.py` › `cap_proto.py`/`run_proto.py` › `diag/gera.py` › `monta.py` › `docs.py`.
'''
(DEST / "LEIA-ME.md").write_text(leia, encoding="utf-8")
# scripts
sc = DEST / "_scripts"; sc.mkdir(exist_ok=True)
for f in ["extrai_specs.py", "dados_deneb.py", "render_deneb.py", "run_deneb.py", "run_deneb2.py", "compose.py", "cap_proto.py", "run_proto.py", "shot.py", "monta.py", "docs.py"]:
    shutil.copyfile(AQUI / f, sc / f)
(sc / "diag").mkdir(exist_ok=True)
for f in ["diag.py", "gera.py"]:
    shutil.copyfile(AQUI / "diag" / f, sc / "diag" / f)
print("ok")
