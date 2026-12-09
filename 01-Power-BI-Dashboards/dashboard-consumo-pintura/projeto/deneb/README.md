# Deneb — Visão geral (página única)

Fonte da verdade dos visuais: as specs `deneb/*.json`. Para mudar um visual: editar a spec, **fechar o Power BI Desktop**, fazer backup de `.Report` em `_backup/` e rodar `python -I deneb/gerar_pagina.py` (regrava a página `overview` inteira, com nomes fixos). Edição feita no editor do Deneb dentro do Desktop precisa ser copiada de volta para a spec. Contrato de dados: `contrato-dados-visao-geral.md`.

## O que existe (versão dos segmentadores, 30/10/2026; gravada no PBIP em 03/11/2026)

| Arquivo | Visual | Posição (x, y, l × a) | Interação |
|---|---|---|---|
| `frase-resumo.json` | Frase-resumo (prefixo em negrito azul) | 24, 112, 1552 × 26 | nenhuma |
| `cartoes-kpi.json` | 4 cartões KPI (um visual, uma linha de dados); cartões 2 a 4 só dizem "área/tag filtrada(s)" | 24, 146, 1552 × 120 | nenhuma |
| `colunas-mes.json` | Colunas mensais do período + linha da média + faixa neutra + anotação | 24, 274, 1000 × 232 | clique filtra o mês (vira o mês de referência; a tabela mostra só ele); 2º clique ou clique no vazio limpa |
| `barras-area.json` | Barras por área, top 8 + "Demais áreas"; eixo `p_area[AreaRotulo]` (apelido `Area`), destaque por `[Flag Area Selecionada]` | 1036, 274, 540 × 232 | **sem clique** (`enableSelection = false`); recebe o segmentador de Área (destaca) |
| `rodape.json` | Fonte e regra do consumo | 24, 838, 1552 × 40 | nenhuma |
| `PintorAnimado.svg` | Pintor (imagem nativa, SMIL, toca uma vez) | 384, 24, 77 × 77 | nenhuma |

Nativos (gerados por `gerar_pagina.py`, sem spec): assinatura (`EmpresaXLogo.png`), pintor, descritor, traço, segmentadores **Período** (`d_calendario[Data]`, estilo Entre, 650, 31, 270 × 70), **Área** (`d_area[AreaRotulo]`, lista suspensa, 932, 31, 210 × 70) e **Tag** (`f_os_fechamento[Tag]`, lista suspensa com pesquisa, 1154, 31, 280 × 70), botão "Limpar filtros" (1446, 61, 130 × 40) e a **tabela com todos os fechamentos** (`tableEx`, 24, 514, 1552 × 318: OS, WO (`WOExibicao`), Mês, Área (`d_area[AreaRotulo]`), Tag, Descrição do orçamento, Executado, m², Custo por m²; ordenada por executado decrescente; sem total e sem status financeiro; título `[Titulo Tabela]`, subtítulo `[Subtitulo Tabela]`; colunas em `COLUNAS_TABELA` do gerador). Nenhum segmentador tem seleção salva. Interações de página: só a tabela → todos = nenhuma; o resto é o padrão (filtrar). A spec `tabela-fechamentos.json` (10 maiores, Deneb) saiu; cópia em `_backup/2026-10-30-visuais-segmentadores/deneb/`. O gerador confere os campos usados contra o TMDL antes de gravar.

## Como o relatório referencia o Deneb

O visual Deneb é um visual público do AppSource; o PBIP o referencia só por GUID: `report.json › publicCustomVisuals` contém `deneb7E15AEF80B9E4D4F8E12924291ECE89A` (o gerador acrescenta) e cada `visual.json` usa `visualType` = esse GUID. O arquivo do visual **não** vai dentro do PBIP. Ao abrir o projeto, o Desktop procura o visual: se não estiver instalado, mostra "visual não encontrado" nos 5 visuais Deneb. Instalar: Desktop › Inserir › Mais visuais › Obter mais visuais › "Deneb" (Daniel Marsh-Patrick), ou importar o `.pbiviz` da organização. Licença/política do tenant: **Deneb liberado** (informado pelo usuário em 03/11/2026; `pendencias.md` #2). Conferir no serviço na publicação, como qualquer visual.

## Decisões aplicadas (agente de dados)

D-1 revertida (segmentador de Período + clique na coluna como escolha do mês dentro dele); D-2 barras por área em Deneb com eixo `p_area[AreaRotulo]` e destaque por `[Flag Area Selecionada]` ("Demais áreas" somada no Vega, sem a área destacada); D-3 sem a frase "detalhe completo na página de detalhe" (também retirada do protótipo); D-4 resolvida no modelo em 03/11/2026: o texto de área já sai em Title Case com siglas (`d_area[AreaRotulo]`, `p_area[AreaRotulo]` e as medidas de texto); as specs **não** convertem mais a caixa (pendência #15); as chaves `d_area[Area]` / `p_area[Area]` continuam em MAIÚSCULAS no modelo.

## Decisões de implementação que vale saber

- **Formato pt-BR dentro do Vega sem depender de locale:** milhar com ponto e decimal com vírgula são montados por fórmulas (`*_c`, `*_mi`, `*_mil`). O Deneb pode aplicar a cultura do Power BI no `format()`; por isso a spec não usa `format()` para números exibidos.
- **Negrito da frase-resumo:** o Vega não mistura pesos num texto; o prefixo e o resto são dois textos, e a largura do prefixo vem de uma tabela de larguras Arial Bold (dataset `larg`). Se a fonte do Deneb não for Arial/Liberation, o espaço entre prefixo e resto pode variar uns pixels.
- **Tabela (nativa):** OS + Mês identificam o fechamento (646 combinações únicas na cópia local). Os rótulos "Executado" e "Custo por m²" não repetem "R$" porque o formato das medidas já põe "R$" em cada célula; m² com 0 casas (`labelPrecision`). WO vem de `f_os_fechamento[WOExibicao]` (sem o apóstrofo inicial; vazio onde a planilha tem "-", "—" ou nada).
- **Mês selecionado:** vem de `datum.__selected__ == 'on'` (Deneb, seleção avançada). Sem seleção, a coluna destacada é o último mês do período (`[Flag Ultimo Mes]`). **Área destacada:** `[Flag Area Selecionada]` (1/0/vazio), não `__selected__`.
- **Cores:** só os tokens do `templates/design-system.md`; única cor extra, a tinta clara de série `#6791C0` (3,29:1 sobre branco) e `#E6EEF6`/`#F1F6F9` (moldura/faixa neutras), como no protótipo. A faixa acima da média é neutra (não é alerta: não há regra de segurar/liberar).

## Entrada animada: o que é viável e o que está "a testar no Desktop"

| Item | Estado |
|---|---|
| Colunas crescendo da base, barras se estendendo, cartões e tabela surgindo escalonados (sinais `duracaoEntrada` / `t0` / `t`; 0 = estado final) | **a testar no Desktop** (e no serviço). Renderizado com `vl-convert` nos quadros 0 ms e 350 ms e no estado final |
| O Deneb pode **recriar a view** a cada filtro cruzado: a animação de colunas e barras **repete a cada clique**. Se incomodar: `DURACAO` em `deneb/gerar_pagina.py` (colunas-mes e barras-area = 0) e rodar de novo | **a testar** |
| Pintor SVG com SMIL (`PintorAnimado.svg`, 8,25 s, `repeatCount=1`, `fill=freeze`) como imagem nativa | **a testar**: o visual Imagem precisa aceitar SVG animado; plano B: `prototipos/capa/animacao/pintor-capa.gif` ou `pintor-capa-final.svg` (quadro final). O guia "logo EmpresaX" do protótipo foi retirado do SVG (a moldura branca fica vazia até chegar o arquivo oficial da logo) |
| Logo EMPRESAX na placa do pintor (pedido de 03/11/2026) | **protótipo aguardando aprovação**: PNG oficial embutido no SVG (`prototipos/capa/animacao/pintor-relatorio.svg`, 14,5 KB); `deneb/PintorAnimado.svg` (no Report) **ainda é o da placa vazia** até a aprovação. Depois: copiar `pintor-relatorio.svg` para `deneb/PintorAnimado.svg` e rodar o gerador |
| Contagem dos números dos KPIs, troca suave de mês/área, entrada escalonada do HTML | **só no protótipo** (não reproduzível/justificável no Power BI) |
| Botão "Limpar filtros" | Sem o indicador "Estado inicial" limpa os 3 segmentadores, não o clique na coluna. **Para limpar também o mês clicado:** no Desktop, deixe a página sem filtros (período inteiro, todas as áreas e tags, nenhuma coluna clicada), Exibir › Indicadores › Adicionar › renomear para **Estado inicial**, salvar, fechar e rodar o gerador (ele liga o botão ao indicador). Enquanto isso, o 2º clique na coluna ou o clique no vazio do gráfico limpa |

## Testes sem o Desktop

`python -I deneb/testes/renderizar_specs.py [--de AAAA-MM] [--ate AAAA-MM] [--clique-mes AAAA-MM] [--area NOME] [--tag TAG] [--t MS] [--saida pasta] [--rotulo=sufixo]` renderiza as 5 specs com dados reais da cópia local (reproduz em Python o que as medidas devolvem) e grava as linhas da tabela nativa; `python -I deneb/testes/compor_pagina.py --entrada pasta --rotulo=sufixo` monta a página 1600 × 900 (segmentadores e tabela nativa só como aproximação de layout). Capturas em `capturas/visao-geral-segmentadores-pbi/`. Ressalva: o `vl-convert` desenha linhas de 1 px em coordenada inteira mais escuras que o navegador (por isso as linhas horizontais estão em y + 0,5). Não substitui conferir no Desktop.
