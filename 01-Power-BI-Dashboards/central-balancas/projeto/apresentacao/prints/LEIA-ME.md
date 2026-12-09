# Acervo de prints para a apresentação da história da Central de Balanças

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
| 00 | `00-linha-do-tempo.png` | 19/10 a 23/11/2026 | todas | Linha do tempo com os 9 marcos do projeto | diagrama |  |
| 01 | `01-antes-planilhas-e-arquivos-soltos.png` | 19/10/2026 | 0 e 1 | O antes: planilha de controle, db_Balancas_Pesos e Assets alimentando um PBIX; visuais nativos previstos | diagrama | Redesenhado a partir do CLAUDE.md e do ADR-001; não existe print do relatório antigo nos arquivos. |
| 02 | `02-arquitetura-fontes-ao-relatorio.png` | estado de 23/11/2026 | 1 a 7 | Fluxo atual: planilha de controle e Orbit/eAM, Power Query, modelo, páginas Deneb e nativas, App pendente | diagrama |  |
| 03 | `03-modelo-semantico-tabelas-e-relacoes.png` | estado de 23/11/2026 | 2 | Tabelas e as 10 relações do modelo, lidas do relationships.tmdl | diagrama | Substitui o print do Modo Modelo do Desktop (ver LEIA-ME). |
| 04 | `04-arvore-de-ativos-render.png` | 19/10/2026 (spike); estado atual | 4 | Árvore Diretoria › Área › Balança › Peso em Vega (Deneb), estado inicial, 2x de 770 × 612 | render Deneb com dados reais | Dados: planilha de controle (cópia local de 19/11), referência 23/11/2026. |
| 05 | `05-arvore-expandida-peso-compartilhado.png` | 19/10/2026 (spike); estado atual | 4 e 6 | Árvore com REFINARIA › CALCINAÇÃO › A-1 aberta (pesos compartilhados com a A-2), 2x de 770 × 612 | render Deneb com dados reais | Estado forçado pelo sinal `alternados`; no Desktop equivale a clicar nos +. |
| 06 | `06-cartoes-de-situacao-render.png` | 19/10/2026 | 5 | Quatro cartões clicáveis: Vencidas, Esta semana, Até 30 dias, Em dia; 2x de 1552 × 132 | render Deneb com dados reais |  |
| 07 | `07-cartoes-cartao-vencidas-selecionado.png` | 20/10/2026 | 6 | Estado selecionado do cartão (fundo escuro na cor do status), 2x de 1552 × 132 | render Deneb com dados reais | Estado forçado pelo sinal `selecionada`. |
| 08 | `08-agenda-semanal-render.png` | 19/10/2026 | 5 e 6 | Agenda por semana ISO com coluna Atrasadas e marcador '+N sem.'; 2x de 754 × 220 | render Deneb com dados reais | O Desktop mostra rolagem lateral; o render é só o primeiro quadro. |
| 09 | `09-lista-de-calibracoes-render.png` | 19/10/2026 | 5 e 6 | Lista com atrasadas no topo e separador 'A VENCER'; 2x de 754 × 304 | render Deneb com dados reais | Possível defeito visual: o selo 'A VENCER' encosta no texto da última linha atrasada (ver relatório). |
| 10 | `10-pagina-visao-operacional-composicao.png` | 19/10 a 20/10/2026; estado de 23/11 | 5, 6 e 6b | Página Visão Operacional: renders Deneb nas posições do PBIP e segmentadores/botões nativos representados | composição (renders Deneb + nativos representados), não é print do Desktop | A página salva no PBIP não tem o menu do topo; segmentador 'Vínculo dos pesos' já foi retirado. |
| 11 | `11-prototipo-simulacao-12-semanas.png` | 21/10/2026 | 6d | Protótipo aprovado da Simulação: demanda × capacidade, 12 semanas (dados de 21/10) | protótipo HTML aprovado | Dados do protótipo são da cópia local de 21/10; capacidade com sábado de 5 h (hoje o padrão é 0). |
| 12 | `12-prototipo-simulacao-52-semanas.png` | 21/10/2026 | 6d | Mesmo protótipo com 52 semanas: semanas acima da capacidade marcadas com ▲ | protótipo HTML aprovado |  |
| 13 | `13-prototipo-simulacao-periodo-e-passado.png` | 22/10/2026 | 6e | Período 01/09 a 31/12: passado em cinza ('previsto, não executado') e linha 'hoje' | protótipo HTML aprovado |  |
| 14 | `14-prototipo-simulacao-semana-clicada.png` | 22/10/2026 | 6e | Semana clicada: resumo por dia contra a capacidade e atividades da semana | protótipo HTML aprovado |  |
| 15 | `15-prototipo-inicio-integradora.png` | 29/10/2026 | 6c | Protótipo aprovado da página Início: herói animado com balança integradora de correia | protótipo HTML aprovado | O totalizador '12.480 t' da ilustração é ilustrativo, não vem do modelo. |
| 16 | `16-inicio-render.png` | 21/10 a 29/10/2026; estado de 23/11 | 6c | Spec home.json renderizada com os números de 23/11/2026, 2x de 1552 × 756 | render Deneb com dados reais | Início mostra '3 ativos vencidos' com a cópia local de 19/11. |
| 17 | `17-inicio-quadro-da-animacao.png` | 21/10/2026 | 6c | Quadro intermediário da entrada animada (700 ms de 1.200 ms) | render Deneb com dados reais | Quadro calculado fixando os sinais t0/t; não é gravação do Desktop. |
| 18 | `18-pagina-inicio-composicao.png` | estado de 23/11/2026 | 6c | Página Início: cabeçalho e menu representados + render Deneb do corpo | composição (renders Deneb + nativos representados), não é print do Desktop |  |
| 19 | `19-pagina-como-usar-composicao.png` | 21/10/2026 | 6c | Página Como usar: três colunas, textos lidos do PBIP | composição (renders Deneb + nativos representados), não é print do Desktop | O texto ainda cita 'Vínculo dos pesos', segmentador que saiu da Visão Operacional. |
| 20 | `20-design-system-capa.png` | 23/10/2026 | design system | Capa do documento do design system EMPRESAX v0.3 | design system | Captura do HTML local. |
| 21 | `21-design-system-cores.png` | 23/10/2026 | design system | Cores institucionais: azul #0057A5, branco e preto | design system |  |
| 22 | `22-design-system-tipografia.png` | 23/10/2026 | design system | Tipografia: Helvetica, com Arial como substituta, e a escala | design system |  |
| 23 | `23-design-system-componentes.png` | 23/10/2026 | design system | Componentes (base shadcn/ui) e cabeçalho de relatório | design system |  |
| 24 | `24-design-system-decisoes-v03.png` | 23/10/2026 | design system | Registro das 16 decisões do usuário de 23/10 aplicadas na v0.3 | design system | A âncora #dashboards do HTML abre a seção de decisões. |
| 25 | `25-kit-powerpoint-capa.png` | 23/10/2026 | design system | Miniatura do modelo de apresentação (.potx) gerado pelo kit | design system | Miniatura local de 640 × 360, não é do Figma. |
| 26 | `26-kit-powerpoint-slide-3.png` | 23/10/2026 | design system | Outra miniatura do modelo de apresentação | design system | Miniatura local de 640 × 360. |
| 27 | `27-cabecalho-antes.png` | 27/10/2026 | 6f | Protótipo do cabeçalho: ANTES (assinatura 82 × 56, topo de 64 px) | protótipo HTML aprovado | Contém as anotações de medidas do protótipo. |
| 28 | `28-cabecalho-depois-visao-operacional.png` | 27/10/2026 | 6f | DEPOIS, variação A aprovada: assinatura 114 × 77, 'Central de / Balanças', conteúdo em y = 120 | protótipo HTML aprovado |  |
| 29 | `29-cabecalho-depois-inicio.png` | 27/10/2026 | 6f | DEPOIS na página Início | protótipo HTML aprovado |  |
| 30 | `30-cabecalho-depois-simulacao.png` | 27/10/2026 | 6f | DEPOIS na página Simulação (campos de 76 px) | protótipo HTML aprovado |  |
| 31 | `31-prototipo-arvore-como-hoje.png` | 05/11/2026 | rotas | Protótipo da árvore com a opção 'como abre no Power BI' (dados de 05/11) | protótipo HTML (aprovação não localizada nos arquivos) | Aprovação explícita não localizada (inventario.md). |
| 32 | `32-prototipo-arvore-com-rotas.png` | 05/11/2026 | rotas | Nova árvore Diretoria › Área › Balança › Rota › Peso, rota compartilhada A-1 e A-2 | protótipo HTML (aprovação não localizada nos arquivos) | Ainda não está no PBIP. |
| 33 | `33-prototipo-arvore-clique-na-rota.png` | 05/11/2026 | rotas | Clique numa rota seleciona os 42 pesos e filtra cartões, agenda e lista | protótipo HTML (aprovação não localizada nos arquivos) |  |
| 34 | `34-novo-fluxo-eam-orbit.png` | 23/11/2026 | 6g | Quasar e WOs do Orbit/eAM substituindo a aba ATIVIDADES; Ideal × Planejado | diagrama |  |
| 35 | `35-simulacao-12-semanas-render.png` | 23/11/2026 | 6g | Simulação sobre o eAM: 12 semanas, 35 HH por semana, 2x de 1120 × 668 | render Deneb com dados reais | Dados: replica Python do modelo sobre as bases do Orbit de 23/11 (visão Planejado). |
| 36 | `36-simulacao-52-semanas-render.png` | 23/11/2026 | 6g | Simulação com 52 semanas | render Deneb com dados reais |  |
| 37 | `37-simulacao-semana-clicada-render.png` | 23/11/2026 | 6g | Semana S51 selecionada (barra destacada), 2x | render Deneb com dados reais | Estado forçado pelo sinal `semanaInterna`. |
| 38 | `38-simulacao-lista-semana-render.png` | 23/11/2026 | 6g | Lista de ocorrências com o resumo por dia da semana selecionada, 2x de 420 × 756 | render Deneb com dados reais |  |
| 39 | `39-pagina-simulacao-composicao-12.png` | 23/11/2026 | 6g | Página Simulação: controles nativos representados + renders Deneb | composição (renders Deneb + nativos representados), não é print do Desktop |  |
| 40 | `40-pagina-simulacao-composicao-semana.png` | 23/11/2026 | 6g | Página Simulação com semana clicada | composição (renders Deneb + nativos representados), não é print do Desktop |  |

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
