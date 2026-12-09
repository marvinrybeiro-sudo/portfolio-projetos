---
name: design-percepcao
description: Percepção visual aplicada a gráficos — escolha do tipo de gráfico, escalas e eixos, cor (categórica, sequencial, divergente, semântica), atributos pré-atentivos e Gestalt. Baseada em Bertin, Cleveland & McGill, Mackinlay, Ware, Treisman, Healey, Zacks & Tversky, Brewer e Correll. Usar ao escolher ou criticar um visual, uma escala ou uma paleta.
---

# Percepção visual — como o olho lê um gráfico

Cada regra traz a fonte. Ao citar numa análise, aplicar ao caso concreto ("o PAS vai de 0–100% e os dados ficam em 83–93%"), nunca só o nome do autor.

## 1. Variáveis visuais (Bertin, *Sémiologie graphique*, 1967)

Posição (x, y), tamanho, valor (claro/escuro), textura, cor (matiz), orientação e forma. Cada uma serve para um tipo de dado:

| Variável | Quantitativo | Ordem | Categoria | Seletiva (separa grupos de relance) |
|---|:-:|:-:|:-:|:-:|
| Posição | ✔ | ✔ | ✔ | ✔ |
| Tamanho | ✔ (aprox.) | ✔ | — | ✔ |
| Valor (claro/escuro) | — | ✔ | — | ✔ |
| Matiz | — | — | ✔ | ✔ |
| Forma | — | — | ✔ | fraca |
| Orientação | — | — | ✔ (poucas) | ✔ |

**Erro típico:** matiz para quantidade (arco-íris), forma para ordem.

## 2. Precisão da leitura (Cleveland & McGill, JASA 1984; replicado por Heer & Bostock, CHI 2010)

Da mais precisa para a menos precisa:
1. Posição numa **escala comum** (barras alinhadas, pontos, linhas no mesmo eixo)
2. Posição em escalas **não alinhadas** (pequenos múltiplos com eixos iguais)
3. Comprimento, direção, ângulo
4. Área
5. Volume, curvatura
6. Saturação e intensidade de cor

Consequências:
- Pizza/rosca (ângulo/área) perde para barra. Só tolerável com 2–3 fatias e mensagem "parte do todo".
- Barras empilhadas: só a primeira série tem base comum; comparar as do meio é difícil.
- Mapa de calor serve para padrão, não para valor exato — acompanhar de rótulo ou dica.

**Mackinlay (1986)** completou a ordem por tipo de dado: para categorias, **matiz** e posição vêm antes de comprimento; para quantidades, posição e comprimento vêm antes de cor. Princípios dele: **expressividade** (o gráfico mostra todos os fatos e só eles) e **eficácia** (usa o canal mais preciso para o dado mais importante). Munzner (2014) usa os mesmos dois princípios.

## 3. Escolha do gráfico

| Pergunta | Gráfico | Evitar |
|---|---|---|
| Comparar categorias | Barras **horizontais** se os rótulos forem longos, ordenadas | Pizza, 3D, barras verticais com rótulos quebrados |
| Tendência no tempo | Linha (Zacks & Tversky, 1999: linha sugere continuidade; barra sugere valores discretos) | Barras para série longa; linha ligando categorias sem ordem |
| Valor × meta | **Bullet graph** (Few), barra + marcador de meta, número + Δ | Velocímetro/gauge (gasta espaço e lê mal) |
| Parte do todo | Barra 100% ou barra única segmentada | Pizza com mais de 3 fatias |
| Distribuição | Histograma, box plot, pontos | Média sozinha |
| Relação entre 2 medidas | Dispersão | Duas linhas com eixos Y duplos |
| Muitas séries | **Pequenos múltiplos** (Tufte) | Linhas sobrepostas formando um emaranhado |
| Hierarquia | Árvore recolhível, treemap (só para tamanho aproximado) | Sunburst para leitura exata |
| Ranking | Barras ordenadas, slope chart (antes × depois) | Tabela sem ordem |

## 4. Escalas e eixos

- **Barra e área começam em zero.** O comprimento é o dado; cortar a base mente (Tufte: *lie factor* = efeito no gráfico ÷ efeito nos dados, ideal = 1).
- **Linha não precisa começar em zero.** Correll, Bertini & Franconeri (CHI 2020): cortar o eixo **aumenta** a percepção do efeito em qualquer caso. Então a escolha é de **propósito**: zerar quando o tamanho absoluto importa; ajustar a faixa quando a variação é a notícia (ex.: nota 83–93%). Em qualquer caso, deixar a faixa visível.
- **Pequenos múltiplos usam o mesmo eixo** (X e Y), senão a comparação engana.
- **Eixo de tempo contínuo:** mês sem dado aparece como lacuna, nunca como ligação direta (ABR→JUN unidos esconde a falta de MAI).
- **Eixo Y duplo:** evitar. A escala do segundo eixo é arbitrária e cria correlações falsas.
- **Escala log:** só para público que a entende, e dizendo isso no título.

## 5. Atributos pré-atentivos (Treisman, 1980; Healey & Enns, 2012; Ware)

O olho percebe, em menos de ~250 ms e sem busca: **matiz, intensidade, tamanho, orientação, forma simples, contorno/moldura, movimento e posição espacial**.
- Funciona com **um** atributo diferente. A **combinação** (vermelho E quadrado) exige busca serial.
- Destaque funciona por contraste: se tudo está em destaque, nada está. Regra prática: **cinza ou neutro para o contexto, uma cor de destaque para a exceção** (Few, Knaflic).
- Use pré-atentivos para **o que pede ação** (vencido, abaixo da meta), não para enfeite.

## 6. Gestalt (Wertheimer, Koffka, Köhler; Ware)

- **Proximidade:** o que está perto parece do mesmo grupo. Valor e meta lado a lado; rótulo junto da linha (legenda direta) em vez de legenda separada.
- **Semelhança:** mesma cor ou forma = mesma coisa. Uma cor representa **uma** categoria em **todas** as páginas.
- **Moldura (região comum):** cartões agrupam, mas borda + fundo + sombra juntos são redundantes.
- **Conexão:** a linha une pontos, por isso só deve unir o que tem ordem (tempo).
- **Continuidade e fechamento:** alinhar elementos numa grade; desalinhamentos de poucos pixels parecem erro.
- **Figura e fundo:** dado na frente, grade e fundo bem apagados.

## 7. Cor

**Tipos de paleta (Brewer, ColorBrewer):**
- **Categórica:** matizes diferentes com luminosidade parecida; **até ~6–8 cores**. Acima disso, agrupar em "Outros" ou usar rótulo direto.
- **Sequencial:** uma cor indo do claro ao escuro (mais escuro = mais). Para escala contínua, preferir paletas de luminosidade uniforme (viridis — Smith & van der Walt, 2015). **Nunca arco-íris (jet)**: cria degraus falsos e falha para daltônicos.
- **Divergente:** duas cores a partir de um centro com significado (meta, zero, média).
- **Semântica:** status (vencido/atenção/ok). Reservar essas cores **só** para status; não usar o vermelho do status como cor de série.

**Regras:**
- A luminosidade (claro/escuro) carrega a ordem; o matiz carrega a identidade (Ware).
- **Daltonismo:** ~8% dos homens e ~0,5% das mulheres (deuteranomalia é a mais comum). Vermelho × verde de mesma luminosidade se confundem. Sempre **cor + forma, texto ou posição**.
- Marca é identidade, não dado: o azul institucional pode ser a cor "neutra" das séries, mas não deve brigar com as cores de status.
- Fundo escuro reduz o contraste percebido de cores saturadas e falha em projetor e impressão; avaliar o meio de uso.
- Conferir números com o script da skill `design-auditoria` (`scripts/paleta.py`): contraste WCAG e distância de cor (ΔE2000) simulando protanopia, deuteranopia e tritanopia.

## 8. Checklist rápido de um visual

- [ ] O tipo de gráfico responde à pergunta (tabela da seção 3)?
- [ ] O dado mais importante usa o canal mais preciso (posição/comprimento)?
- [ ] Barras começam em zero; a faixa da linha foi escolhida de propósito?
- [ ] Mesmo eixo entre gráficos que serão comparados?
- [ ] Lacunas de dado aparecem como lacunas?
- [ ] Cor: tipo de paleta certo, ≤ 8 categorias, status com redundância (forma/texto)?
- [ ] Destaque pré-atentivo só no que pede atenção?
- [ ] Legenda direta quando possível?
