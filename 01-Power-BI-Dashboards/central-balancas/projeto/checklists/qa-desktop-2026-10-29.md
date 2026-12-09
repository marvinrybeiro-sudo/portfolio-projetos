# Roteiro de validação no Power BI Desktop — 29/10/2026

Consolida todos os itens "Pendente: validar no Desktop" / "A validar" do `CLAUDE.md` (etapas 6b, 6c, 6d, 6e, 6f, TAG provisória, Tag = Asset Number, `AssetDescricao`, referência de 29/10). Execute **na ordem**: uma falha nas seções 0–1 invalida o resto.

Regras do roteiro
- Quem executa: usuário (Desktop). QA não altera modelo, specs nem visuais; falhas vão para **DADOS** (`especialista-dados`) ou **RELATORIO** (`especialista-relatorio`).
- Marcar `[x]` ao passar; em falha, anotar o que apareceu ao lado do item e seguir o "Se falhar".
- Marca **(SP)** = número que depende do SharePoint (pode diferir da cópia local de 29/10 10:05; se divergir, comparar com a planilha do SharePoint antes de acusar defeito).
- Referência numérica: seção "Referência de 29/10/2026" do `CLAUDE.md` (a única vigente para situação; as tabelas de 20/10, 21/10 e 22/10 são histórico).

Contagens-chave (cópia local de 29/10)

| Item | Valor |
|---|---|
| Balanças no BI | 60 (63 − Z21-BL-003, Z26-BL-031, Z26-BL-037 com Manutenível = 0) |
| Pesos ativos no BI | 326 (− Z21-S2-001, Z21-S2-002) |
| Atividades (simulação) | 60 (62 − 2 atividades das balanças excluídas) |
| TAGs de pesos duplicadas | 0 |
| Vínculo dos pesos | 287 vinculados · 26 "Indicado nas observações" · 13 não vinculados (LINGOTAMENTO) = 326 |
| Situação, ref. 29/10, balanças | 7 vencidas · 0 até 30 dias · 53 em dia |
| Situação, ref. 29/10, pesos ativos | 2 vencidas · 57 até 30 dias · 267 em dia; "Esta semana" = 57 (vencem 31/10) |
| Ref. 15/10, balanças / pesos | 7·0·53 / 0·59·267 |
| Ref. 20 a 22/10, balanças / pesos | 7·0·53 / 2·57·267 |
| Ativos vencidos na Início (29/10) | 7 + 2 = 9 |
| % em dia (calculado: 320 de 386) | 82,9 % |
| Aviso da Simulação (calculado 29/10) | vazio (0 divergências de Diretoria, 0 sem balança) |

Pontos de atenção do QA: (a) os valores da Simulação abaixo foram **recalculados em 29/10 (origem: cópia local 29/10 10:05, replicando as medidas; ver "Referência de 29/10/2026 — Simulação" no `CLAUDE.md`)**; antes eram os de 22/10. (b) "Esta semana" das balanças em 29/10 = **0** (calculado; 15/10 também 0). (c) Pesos "Esta semana" 29/10 = 57; 15/10 = 2. Valores do SharePoint (SP) podem diferir.

---

## 0. Preparação

- [ ] **0.1 Fechar o Desktop e confirmar versão dos arquivos.** Passo: fechar o Power BI Desktop; conferir que `testepbip` é a cópia local (caminho curto) e que as specs/gerador não foram alterados depois do último `python -I deneb/gerar_pagina.py`. Esperado: Desktop fechado antes de qualquer regeração; nenhuma instância aberta. Se falhar: não editar páginas com o Desktop aberto (o gerador regrava a página inteira); fechar sem salvar e reabrir.
- [ ] **0.2 Abrir o `testepbip`.** Passo: abrir o `.pbip`. Esperado: abre **sem aviso** de propriedade desconhecida nem erro de TMDL; tema com azul `#0057A5`. Se falhar: anotar a mensagem literal -> DADOS (modelo) ou RELATORIO (tema/páginas).
- [ ] **0.3 Atualizar.** Passo: Página Inicial › Atualizar. Esperado: termina **sem erro** (sem `ColunasObrigatorias`, sem "duas abas" de áreas, sem dependência circular); carga de `Fato_Peso_Calibracao` rápida (sem "linha por linha"). Se falhar: copiar o erro -> DADOS; conferir que existe **uma só** aba entre `Dim_Area_Diretoria` e `ÁREAS E DIRETORIAS`. **(SP)** testar também a credencial do SharePoint.
- [ ] **0.4 Fixar a referência de data.** Passo: ir à Visão Operacional, segmentador/parâmetro `Param_Data_Referencia[Data]`. Esperado: abre com **hoje (29/10/2026)** por padrão; conseguir selecionar 15/10/2026 e voltar. Anotar a data usada em cada seção abaixo. Se falhar: o calendário dinâmico não cobre a data -> DADOS.
- [ ] **0.5 Estado inicial.** Passo: em cada página, verificar que nenhum filtro está aplicado (Buscar TAG vazio, sem período, sem cartão selecionado). Esperado: tudo limpo. Se falhar: usar "Limpar filtros"; se persistir (ex.: pesquisa "254" salva) -> RELATORIO (regerar a página/indicador).

## 1. Carga e modelo

Conferir numa tabela temporária ou em cartões de teste **descartáveis** (não salvar no relatório) ou pelo Modo de exibição de Tabela.

- [ ] **1.1 `Fato_Balanca_Calibracao`.** Esperado: **60 linhas**; ausentes Z21-BL-003, Z26-BL-031, Z26-BL-037. Por diretoria: REDUÇÃO 27 · REFINARIA 21 · PORTO 8 · PAE 4. **(SP)** Se divergir: -> DADOS (coluna Manutenível ou diferença da planilha).
- [ ] **1.2 `Fato_Peso_Calibracao`.** Esperado: **326 ativos**; ausentes Z21-S2-001 e Z21-S2-002. Se falhar -> DADOS.
- [ ] **1.3 Tag = Asset Number.** Passo: filtrar pesos com Asset Number; comparar `Tag`. Esperado: `Tag` = Asset Number aparado; sem Asset Number: TAG-MARCAÇÃO; senão TAG; `TagProvisoria` = "Não" em todos; **0 TAGs duplicadas** (contar `Tag` distintas = 326). Se falhar -> DADOS.
- [ ] **1.4 `AssetDescricao`.** Passo: ver a coluna (visível, origem "Asset Desc"). Esperado: preenchida onde há descrição na planilha; vazia sem erro onde não há. Se falhar -> DADOS.
- [ ] **1.5 Vínculo dos pesos.** Esperado em `StatusVinculo`: **287 vinculados, 26 "Indicado nas observações" (16 de `STRC-LC18-Z16-TT-019` + 10 de `BLDG-LC15-Z17-PI-001`), 13 não vinculados (LINGOTAMENTO)**; soma 326. Os 16 pesos de CALCINAÇÃO com Parent no prédio **não** aparecem como "Vinculado". Se falhar -> DADOS.
- [ ] **1.6 `Fato_Atividade`.** Esperado: **60 linhas**; sem atividade das balanças Z26-BL-031/-037. Se falhar -> DADOS.
- [ ] **1.7 `[Aviso da Simulação]`.** Esperado: **vazio** (0 divergências de Diretoria: RETROPORTO = PORTO, UTILIDADES = REFINARIA; sem atividade sem balança). Aparece "coluna Manutenível ausente…" = a coluna sumiu do SharePoint (**SP**). Aparece "2 atividades… B-17/B-18" = dados antigos; atualizar e conferir `Dim_Area_Diretoria`. Se falhar -> DADOS.
- [ ] **1.8 Sem dependência circular e relações.** Esperado: modelo processa; `Atividade_Ocorrencia` sem relação com `Dim_Calendario`; `Param_Periodo`, `Param_Horizonte`, `Param_Tecnicos`, `Param_Horas_Uteis`, `Param_Horas_Sabado` desconectadas. Se falhar -> DADOS.
- [ ] **1.9 Consistência entre medidas e referência (ref. 29/10).** Esperado conforme tabela de contagens-chave (balanças 7/0/53; pesos 2/57/267). Repetir com 15/10: balanças 7/0/53, pesos 0/59/267. Se falhar: calcular diferença e enviar a DADOS com a TAG que explica.

## 2. Início

- [ ] **2.1 Abertura.** Esperado: o relatório abre na página **Início**. Se falhar -> RELATORIO (`activePageName`).
- [ ] **2.2 Herói.** Esperado: "**9** ativos vencidos" contando de 0 a 9 em ~1,2 s (ref. 29/10; 7 balanças + 2 pesos). Se mostrar 0 ou nada: ver item 3.14 (timer) e plano B.
- [ ] **2.3 Painéis.** Esperado: % em dia coerente (≈ 82,9 % de 386 ativos) e barra empilhada 9 / 57 / 320 (venc. / até 30 / em dia) somando 386 (pesos 2+57+267 e balanças 7+0+53). Se falhar -> RELATORIO (spec `home.json`) ou DADOS (medida).
- [ ] **2.4 Ilustração em loop.** Esperado: peso padrão pousando na balança, sem travar a página (CPU estável). Se pesar: `ANIMAR_ILUSTRACAO = False` e regerar -> RELATORIO.
- [ ] **2.5 Botões transparentes.** Passo: passar o mouse e clicar no botão do herói e nos 3 cartões (y 692, 184 px). Esperado: hover azul-claro alinhado ao desenho; "Abrir →" dentro do cartão; cada um navega para a página correta (Visão Operacional, Simulação, Como usar). Se desalinhar -> RELATORIO (`GEO_HOME`).
- [ ] **2.6 Cartão Simulação na Início.** Esperado: navega para Simulação. Se falhar -> RELATORIO (`MENU`).

## 3. Visão Operacional

Usar a referência de 29/10 salvo indicação.

### 3A. Cartões
- [ ] **3.1 Valores.** Esperado: ordem Vencidas › Esta semana › Até 30 dias › Em dia. Balanças: **7 / 0 / 0 / 53** (de 60); pesos: **2 / 57 / 57 / 267** (de 326) — "Esta semana" dos pesos = 57 é subconjunto de "Até 30 dias". "de 60 balanças / de 326 pesos" lidos de `[Data de Referência]` com intervalo de datas. Se falhar -> DADOS.
- [ ] **3.2 Contraste e cor.** "Esta semana" em âmbar escuro `#8A5A00`; sem azul fora de balanças/selecionado. Se falhar -> RELATORIO.
- [ ] **3.3 Clique.** Passo: clicar em "Vencidas". Esperado: árvore, agenda e lista filtram para 7 balanças + 2 pesos; cartão selecionado fica escuro na cor do status com texto branco; 2º clique limpa. Se falhar -> RELATORIO (ver 3.12).
- [ ] **3.4 Datas ao mudar a referência.** Passo: trocar a referência para 15/10. Esperado: cartões mudam para balanças 7/0/53, pesos 0/59/267 e o intervalo de datas acompanha. Se falhar -> DADOS.

### 3B. Árvore
- [ ] **3.5 Estrutura.** Esperado: Diretoria › Área › Balança › Peso, +/− expande, rolagem funciona, linhas de 36 px; balança sem peso mostra "sem pesos" sem botão; nó "Pesos não vinculados" por área (LINGOTAMENTO soma **13** não vinculados); selo "SEM DATA" **não** aparece em balança fora do filtro; "N venc." e "bal. · pesos" corretos. Se falhar -> RELATORIO (`arvore.json`) ou DADOS (hierarquia).
- [ ] **3.6 Compartilhados.** Passo: abrir uma balança de CALCINAÇÃO (A-1/A-2) e uma de UTILIDADES/Porto com prédio `BLDG-LC15-Z17-PI-001` (C-13/C-14). Esperado: os pesos "(compartilhado)" aparecem sob **cada** balança citada, contam **uma vez** nos totais (26 no total geral). Se falhar -> DADOS.
- [ ] **3.7 Dica (`AssetDescricao`).** Passo: passar o mouse sobre um peso. Esperado: a dica mostra a descrição do ativo; sem descrição não quebra. Se falhar -> RELATORIO (tooltip) ou DADOS (coluna).
- [ ] **3.8 Clique na árvore.** Passo: clicar numa REFINARIA (~266 ativos). Esperado: filtra todos (limite 2500, não corta em 50); balança filtra também os compartilhados. Se falhar -> RELATORIO (`pbiCrossFilterApply`).

### 3C. Agenda e lista
- [ ] **3.9 Agenda.** Esperado: colunas por semana com rolagem lateral, coluna "Atrasadas" (rótulo `#B83740`), marcador "+N sem." para semanas puladas, balanças `#0057A5`, pesos `#9A7CC9`; sem horizonte fixo. Se falhar -> RELATORIO.
- [ ] **3.10 Lista.** Esperado: atrasados no topo, separador "A VENCER", indicador de rolagem, **última calibração** na linha e na dica; linhas de 48 px. Se falhar -> RELATORIO.

### 3D. Busca por TAG
- [ ] **3.11 Busca pelo Asset Number.** Passo: digitar o Asset Number de um peso. Esperado: acha o peso. TAG de balança (ex.: A-1): traz a balança **e** os pesos vinculados/compartilhados. Campo abre vazio. Se falhar -> DADOS (`Busca_Tag`).
- [ ] **3.12 DECISÃO PENDENTE — busca pela TAG antiga da planilha.** Passo: buscar uma TAG antiga de peso, ex.: `P/03-03`. Resultado esperado hoje (regra de 28/10): **não encontra** o peso (só Asset Number ou TAG da balança). Decisão do usuário a registrar: ( ) manter assim, ( ) restaurar a busca também pela TAG antiga (nova coluna/linha em `Busca_Tag` -> DADOS; ajustar texto de ajuda -> RELATORIO). Esse item **não reprova** o gate; fica CONCERNS até a decisão. Registrar decisão e data aqui: ______

### 3E. Filtros, Limpar filtros, seleção
- [ ] **3.13 Segmentadores.** Diretoria, Área e "Próxima calibração entre" (bloco azul-claro `#E6EFF8` com o aviso "Agenda e lista · filtradas pelo período"). Esperado: o período filtra **só agenda e lista** (cartões e árvore ficam completos, `visualInteractions` NoFilter); limpo = horizonte completo; o filtro de data salvo vem vazio. Se falhar -> RELATORIO.
- [ ] **3.14 Limpar filtros.** Passo: aplicar cartão + diretoria + busca + período e clicar em Limpar filtros. Esperado: volta ao Estado Inicial (indicador) em **todos** os visuais; texto do botão visível. Se falhar: regravar o indicador "Estado Inicial" (… › Atualizar) -> RELATORIO.
- [ ] **3.15 `__selected__`.** Passo: clicar em cartão, linha da árvore, linha da lista e coluna da agenda. Esperado: cartão escuro; árvore/lista com linha azul-clara, barra azul à esquerda e nome em azul; agenda com contorno azul; 2º clique limpa; Ctrl/Shift = múltipla. Se falhar (destaque não aparece): confirmar se o Deneb preenche `__selected__` no modo avançado -> RELATORIO (reserva por sinal interno; issue deneb-viz/deneb #504).

### 3F. Animação e timer do Vega
- [ ] **3.16 Animação de entrada.** Esperado: cartões contando, linhas escalonadas, barras crescendo em ~600 ms ao abrir a página. **Plano B:** se os visuais ficarem no 1º quadro (invisíveis ou zerados), o timer do Vega não roda no Deneb; zerar `DURACAO_ENTRADA`, `DURACAO_HOME` e `ANIMAR_ILUSTRACAO = False` e regerar -> RELATORIO (vale também para a Início, item 2.2).
- [ ] **3.17 Repetição a cada clique.** Passo: clicar em vários itens. Esperado: a animação **não** repete de forma incômoda; se repetir (view recriada, issue #504): baixar `DURACAO_ENTRADA` ou zerá-la só na árvore/lista -> RELATORIO.

## 4. Simulação

Valores abaixo = **calculados para a ref. 29/10** (origem: cópia local 29/10 10:05, `scratchpad/r29/ref29.py`) com 60 atividades, 1 técnico, 7 h seg–sex, 5 h sáb, **sem feriados**. Se o SharePoint estiver mais novo que a cópia, divergência pequena (atrasadas/ocorrências) não é defeito: recalcular com a planilha do SharePoint.

- [ ] **4.1 Topo com 76 px.** Esperado: os 4 campos (Horizonte, Técnicos, Horas Seg-Sex, Horas Sábado) mostram **título + caixa**, sem funil e sem slider; valores salvos **12 / 1 / 7 / 5** (Técnicos incluído); Período vazio; Diretoria e Área (nativos). Gráfico em y = 208 com 668 px, sem corte; lista com 756 px. Se aparecer o funil: `ALT_CONTROLES_SIM` para 100 -> RELATORIO.
- [ ] **4.2 Horizonte 12.** Esperado (ref. 29/10, fim 20/01/2027; calculado): 36 ocorrências, **171,5 HH**, capacidade **480 HH**, saldo **+308,5**, com atrasadas **+168,0**, atrasadas **27 (140,5 HH)** ≈ 3,5 semanas, **0 semanas acima**, pico 2027-S01 39, HH REDUÇÃO 51 · REFINARIA 32,5 · PORTO 72 · PAE 16; mensagem "Cabe na capacidade". Se falhar -> DADOS.
- [ ] **4.3 Horizonte 52.** Esperado (ref. 29/10, fim 27/10/2027; calculado): 156 ocorrências, **828,5 HH**, capacidade **2.080**, saldo **+1.251,5**, com atrasadas **+1.111,0**, **4 semanas acima** (2027-S07 45, S12 52,5, S31 45, S36 52,5 contra 40); HH REDUÇÃO 286 · PORTO 288 · REFINARIA 176,5 · PAE 78. Coluna Atrasadas cortada com marca de quebra se passar do topo. Se falhar -> DADOS.
- [ ] **4.4 Capacidade.** Passo: mudar Técnicos para 2, Horas para 8/6. Esperado: capacidade recalcula; número fora do passo 0,5: registrar a reação do Desktop (item 6e). Se falhar -> RELATORIO (segmentador) ou DADOS (medida).
- [ ] **4.5 Período 01/09–31/12.** Esperado: o período **substitui** o horizonte; passado em cinza `#7D8D99` com etiqueta "PASSADO · previsto, não executado" e linha "hoje"; demanda futura (29/10 a 31/12) **105,5**, capacidade **367**, saldo **+261,5**, atrasadas **27 (140,5 HH)**; passado simulado (01/09 a 28/10) **18 ocorrências, 105,5 HH** (calculado 29/10; só o futuro conta para conclusão/saldo). Se falhar -> DADOS.
- [ ] **4.6 Só passado (03/08–14/10).** Esperado: aviso "Período inteiro no passado". Se falhar -> RELATORIO/DADOS.
- [ ] **4.7 Limpar o período.** Esperado: volta ao horizonte. Formato do `Between` em `Param_Periodo` anotado. Se falhar -> RELATORIO.
- [ ] **4.8 Clique em semana futura.** Esperado: lista filtra; cabeçalho "Semana S.. · clique de novo para limpar"; **resumo da semana** no topo da lista com carga por dia (seg–sáb) contra a capacidade do dia + frase de ação; dica do gráfico curta (HH + "clique para ver o resumo"). Semana sem atividade: lista vazia, sem resumo. 2º clique limpa. Se falhar -> RELATORIO (`dias`, `diasVis`, `capSemana`) ou DADOS (medidas `(Linha)`).
- [ ] **4.9 Clique em semana passada.** Esperado: lista só com seção "PASSADO · PREVISTO PELA PERIODICIDADE"; resumo também aparece. Se falhar -> RELATORIO.
- [ ] **4.10 Diretoria/Área na Simulação.** Esperado: filtram demanda e lista; HH por diretoria soma o total. Se falhar -> DADOS.
- [ ] **4.11 Dicas e aviso.** Esperado: dica do aviso (vazia hoje, 1.7) e das semanas. Se falhar -> RELATORIO.

## 5. Como usar e menu

- [ ] **5.1 Como usar.** Esperado: 3 colunas de texto sem corte, cantos 6 px, texto condizente com o comportamento real (busca por TAG, período filtrando só agenda e lista, simulação). Se falhar (texto desatualizado) -> RELATORIO; lembrar que `report-spec-homepage.md` está desatualizado.
- [ ] **5.2 Menu.** Esperado: 4 botões (Início, Visão Operacional, Simulação, Como usar) nas 4 páginas, página atual em azul cheio, hover azul-claro, navegação correta; na Visão Operacional o logo volta para Início. Se falhar -> RELATORIO (`MENU`).
- [ ] **5.3 Ordem das abas.** Esperado: Início › Visão Operacional › Simulação › Como usar; sem "Página 1" sobrando. Se falhar -> RELATORIO.

## 6. Cabeçalho, assinatura, traço e cantos (27/10)

- [ ] **6.1 Assinatura.** Esperado: nítida, **114 × 77** (Formatar › Propriedades, sem preenchimento) e 114 px de largura a 100% (Exibir › Tamanho real); clique fora dela não navega; na Visão Operacional ela volta à Início.
- [ ] **6.2 Traço.** Esperado: 1 × 66 px `#C5D8EA` visível nas 4 páginas. Se sumir, usar 2 px -> RELATORIO.
- [ ] **6.3 "Central de / Balanças".** Esperado: 15 pt negrito `#135B93`, 2 linhas, centrado na altura da assinatura, sem corte. Se descentrar: `PAD_DESCRITOR` (12) e `PAD_NOME_PAGINA` (24) -> RELATORIO.
- [ ] **6.4 Visão Operacional.** Esperado: "Visão Operacional" sem encostar no segmentador Diretoria; segmentadores e Limpar filtros centrados no topo; cartões em y = 120.
- [ ] **6.5 Cantos dos botões (incerto).** Passo: Formatar › Forma de um botão do menu, Limpar filtros e um transparente da Início. Esperado: retângulo arredondado de 4 px (transparentes 6). Se o Desktop descartar ou mostrar outra forma: trocar em `forma()` para `rectangleRounded` + `rectangleRoundedCurve` -> RELATORIO.
- [ ] **6.6 Raios.** Esperado: cartões, contêineres e colunas do Como usar com 6 px; blocos azul-claro 10 px; herói 10 px. Se falhar -> RELATORIO.
- [ ] **6.7 Tema.** Esperado: `#0057A5` em todo lugar (nenhum `#0058A6` residual visível), `text-secondary` `#566978`. Se falhar -> RELATORIO.

## 7. Acessibilidade e desempenho

- [ ] **7.1 Alt text.** Passo: Painel de seleção/Texto alternativo de cada visual. Esperado: todo visual Deneb, imagem (logo) e botão com texto alternativo coerente com os números atuais; elementos decorativos marcados como tal. Se falhar -> RELATORIO.
- [ ] **7.2 Ordem de tabulação.** Esperado: topo (logo, menu) › filtros › cartões › árvore › agenda › lista, em todas as páginas. Se falhar -> RELATORIO.
- [ ] **7.3 Contraste e tamanho de texto.** Conferir com `paleta.py`: textos de status ≥ 4,5:1 (âmbar `#8A5A00`, rótulo `#B83740`, `#566978`); gráficos ≥ 3:1 sobre branco; nenhum texto < 14 px; cor não é o único sinal (selos/rótulos presentes). Se falhar -> RELATORIO.
- [ ] **7.4 Desempenho.** Passo: Exibir › Analisador de desempenho, Atualizar visuais em cada página. Esperado: cada visual Deneb < 2 s (meta sugerida; registrar o tempo real); carga completa sem "linha por linha"; Início estável com a ilustração em loop. Se falhar: registrar visual e tempo -> DADOS (medida lenta) ou RELATORIO (spec pesada). **(SP)** Medir também com volume de produção.
- [ ] **7.5 Usuário real (🟡).** Esperado: ao menos 1 usuário do público-alvo percorre o relatório e registra dúvidas. Se não ocorrer: CONCERNS.

## 8. Fechamento do gate

Critério (alinhado a `checklists/qa-checklist.md`)
- **PASS:** todos os itens 🔴 do checklist marcados e nenhum item deste roteiro das seções 0–6 em aberto; itens 7.x em ordem.
- **CONCERNS:** 🔴 marcados, mas há itens abertos 🟡 (3.12 decisão da TAG antiga, 6.5 cantos, 7.5 usuário real, dependências externas) **aceitos explicitamente pelo usuário**.
- **FAIL:** qualquer falha nas seções 0–1, números divergentes sem explicação, navegação quebrada ou animação deixando visual vazio sem o plano B aplicado.

Mapeamento ao `checklists/qa-checklist.md`
- Números validados contra fonte independente -> 1.1–1.9, 3.1, 3.4, 4.2–4.5.
- Consistência entre páginas -> 2.2/2.3 x 3.1 (9 vencidos, 326 e 60 iguais) e 4.x (HH iguais por diretoria).
- Refresh sem erro -> 0.3 **(SP)**.
- Performance com volume de produção -> 7.4 **(SP)**.
- RLS -> **não definida no projeto; confirmar com a TI se o App exigirá RLS** (hoje sem papéis; marcar "N/A justificado" ou testar "Exibir como").
- Acessibilidade -> 7.1–7.3. Usuário real -> 7.5.

Onde registrar
1. Preencher este arquivo (marcar `[x]`, anotar divergências ao lado).
2. Transcrever PASS / CONCERNS / FAIL com justificativa em `checklists/qa-checklist.md` (seção Verdict) e acrescentar o resumo ao `CLAUDE.md` (etapa 6/6b–6f, trocando "Pendente: validar no Desktop" por "Validado em dd/mm" ou pelo achado).
3. Achados abertos: lista "item – onde – evidência – correção sugerida – responsável (DADOS / RELATORIO)".

Resultado: [ ] PASS  [ ] CONCERNS  [ ] FAIL — Data: ____ — Responsável: ____ — Justificativa: ____

## Bloqueantes externos

| # | Bloqueio | Responsável | Afeta |
|---|---|---|---|
| 1 | Política do tenant para visuais do AppSource (Deneb) e se vale no serviço Power BI | TI | Publicação; sem isso, os 7 visuais Deneb não rodam no App |
| 2 | Licença para distribuir o App (Pro/PPU por usuário ou workspace Premium/Fabric) | TI | Etapa 7 |
| 3 | Credencial/permissão do SharePoint estável para o refresh agendado no serviço (gateway, se necessário) | TI | 0.3, refresh no serviço |
| 4 | Aval da Comunicação para cabeçalho/assinatura (decisões 6–8 do design system) e as 7 perguntas da seção 15 | Comunicação | 6.x, publicação |
| 5 | Definição de RLS (necessária ou não) | TI / dono do relatório | Item 🔴 de RLS |
| 6 | Node.js solicitado à TI (20/10) | TI | Não bloqueia o projeto (testes das specs rodam em Python) |
| 7 | Decisão do usuário sobre a busca pela TAG antiga | Usuário | 3.12 (CONCERNS até decidir) |
| 8 | Limpeza da pasta OneDrive original (duplicatas, PBIP antigo, PBIX) e cópia de volta do `testepbip` | Usuário | Fechamento |
