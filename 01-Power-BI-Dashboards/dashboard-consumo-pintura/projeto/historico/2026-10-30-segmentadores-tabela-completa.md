# 30/10/2026 — Protótipo da Visão geral: Período, Área, Tag e tabela completa

Responsável: `especialista-relatorio`. Pedido do usuário: "período, área e tag na segmentação, inclua também uma tabela com todas as linhas". **Só o protótipo mudou**: PBIP e `deneb/` intactos. Fica **aguardando aprovação**.

## O que mudou (`prototipos/visao-geral/`)
- Backup antes: `_backup/2026-10-30-prototipo-segmentadores/visao-geral/`.
- `gera_dados.py`: registros ganham `t` (TAG, 257 distintas; 14 numéricas viram texto sem ".0") e `os` (N° OS). Conferência: 646 / R$ 3.358.918,81 / 93.342,92 m².
- Topo: **Período** de–até (padrão Jan/2026–Out/2026, filtra tudo, inclusive as colunas), **Área** (lista; destaca nas barras e filtra o resto), **Tag** (lista com busca, restrita ao período e à área), Limpar. O select "Mês de referência" saiu.
- Mês de referência (cartões, frase, barras) = último mês do período com fechamento do contrato, ou a coluna clicada (2º clique limpa; as outras colunas esmaecem). O cartão 1 ignora área e tag.
- **Tabela com todos os fechamentos** no lugar dos "10 maiores": período inteiro (ou mês clicado) × área × tag; executado desc; rolagem vertical; cabeçalho fixo; ordenação pelo cabeçalho; "N fechamentos". Colunas fixas: OS, WO, Mês, Área, Tag, Descrição do orçamento, Executado (R$), m², R$/m².
- Layout 1600 × 900: gráfico mensal de 218 para 186 px, tabela com ~318 px (cerca de 11 linhas de 22 px). Sem cor nova; contrastes medidos (`paleta.py`): 5,69, 5,28, 4,86, 7,22 e 11,34:1.
- Cartões 2 a 4 mostram só "área/tag filtrada(s)" (os nomes ficam na frase e nos segmentadores). Sem fechamento no mês anterior: uma linha só. Tag sem fechamento no mês: a frase aponta o último mês com fechamento.
- Rodapé: segmentadores e tabela completa viram **nativos**; o restante continua Deneb.

## Capturas
`capturas/visao-geral-segmentadores.png` (padrão), `-area-tag.png`, `-periodo-clique.png`, `-busca-tag.png`, `-tag-sem-mes.png`. Atalhos: `index.html?e=5000&t=9#de=2026-04&ate=2026-09&mes=2026-07&area=...&tag=...&busca=...`.

## Em aberto (para o usuário)
Barras por área: mês de referência (atual) ou período inteiro? · Segmentador de período nativo "Entre" mostra datas; se não aceitar mês/ano, usar lista de meses · Dados aparecem como estão na planilha (WO "'WO90007030", "-", OS "1361.1", "659.").
