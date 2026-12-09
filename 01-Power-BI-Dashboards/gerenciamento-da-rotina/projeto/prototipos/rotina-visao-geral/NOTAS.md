# Protótipo `rotina-visao-geral` — notas (v1, 06/12/2026)

Página de visão geral para os 5 minutos do bloco "Gerenciamento da Rotina" no DMS semanal (brief, seções 1 e 12). **Aguardando aprovação do usuário. Nada foi gravado no PBIP.**
Dados internos EMPRESAX: `dados.js` e `capturas/` ficam só na máquina (fora do Git, não publicar).

## Como abrir e regenerar
- Abrir `index.html` no navegador (palco 1600 × 900 escalado para a janela). Seletor A/B na barra do topo; rodapé recolhível com a tabela Deneb × nativo.
- Estado pela URL (para capturas): `index.html?var=B&visao=mes&periodo=M2026-02&area=Porto&ind=CCFV`.
- Dados: `python -I prototipos/rotina-visao-geral/gera_dados.py [--ref 2026-02-28] [--semana-extra 2026-03-02]` (só stdlib, reaproveita `qualidade/scripts`).

## Ordem de importância → posição
1. Lista "meta não atingida" por pessoa, sem / com justificativa → área nobre (A) ou grade ordenada (B).
2. Grade pessoa × indicador, status em texto + cor (OK, Pend., Just., s/d, —).
3. Aderência por indicador (barra com marca de 100%, teto por pessoa) + tendência semanal por área (pequenos múltiplos, mesma escala 0–100%).
4. Data de corte por fonte, com "cobre / não cobre" do período selecionado.

## Variações
- **A — lista + grade:** lista nominal (Deneb; plano B = 2 tabelas nativas) + matriz nativa. Pró: leitura direta no DMS e grade 100% nativa. Contra: o nome da pessoa aparece duas vezes.
- **B — grade única ordenada por situação:** cada pessoa uma vez, célula com "quanto falta" (`Pend. −15`). Pró: sem repetição, mais largura para (3). Contra: o visual principal depende do Deneb (agrupamento dinâmico não existe na matriz nativa).
- **Recomendação: B**, se a TI liberar o Deneb (pendência 8); senão A, que funciona só com nativo.

## Regras aplicadas (brief §13)
Metas R005 por pessoa (ATP/AST/RC 1 por dia útil; DDS 3/sem; CCFV 2/sem; T&M 1/sem só Coordenador; Inova 2/mês todos); Notificação/PARE só contagem; dia útil seg–sex sem feriado; semana ISO; dia útil justificado sai da meta; OK > Justificado > Pendente; aderência = Σ mín(real, meta) ÷ Σ meta.
Premissas minhas (a confirmar):
- Meta de período = soma das metas nativas **proporcional aos dias úteis** (semana com feriado vale a meta cheia; semana partida entre meses é rateada pelos dias úteis de cada mês).
- "Justificado" = há ≥ 1 dia útil justificado no período e real < meta descontada (a justificativa é por pessoa-dia, não por indicador). Justificativa em fim de semana/feriado é ignorada.
- Inova na visão Semana: acumulado do mês (mês da quinta-feira ISO), **sem status**; status só no Mês.
- Cadastro: 27 pessoas do `dResponsavel` antigo, **sem exclusão por nome** (o painel antigo tirava 3 pessoas por filtro). Vínculo por e-mail/matrícula em minúsculas e sem espaços. Inova: remetente, sem Cancelado/Rascunho.
- Referência fev/2026 (completo). A **semana 10 (02–08/03)** entra a mais, marcada "após ref.", só para mostrar o grupo "com justificativa" com dado real: a grade de justificativas só tem lançamentos a partir de 01/03/2026.

## Conferência
- Fev/2026 no escopo antigo (sem Brandão, Viana e Camargo) bate com `qualidade/relatorios/reconciliacao-2026-02.md`: AST 61, RC 21, DDS 81, CCFV 7, Inova 7. Com as 27 pessoas: AST 67, RC 21, DDS 88, CCFV 7, Inova 7.
- Contraste (paleta.py): texto principal #163247/branco 13,28:1 · secundário #566978/branco 5,69, /#F3F7F9 5,28, /#E6EEF6 4,86 · Pend. #B83740/#F9E2E3 4,65 · Just. #8A5A00/#F5EBD9 5,01 · OK #17694F/branco 6,62 · s/d #56697A/#EAEDEF 4,83 · transição #8A5A00/branco 5,93 · barra #0057A5/trilho #E6E7E8 5,84 · nome da área #135B93/#F3F7F9 6,61 · branco/#0057A5 7,22.
- Os fundos claros de status **não se distinguem** em protanopia/deuteranopia (ΔE < 10): por isso o status está sempre escrito na célula.
- Nada abaixo de 14 px.

## Cortado por redundância
Velocímetros; cartões "Realizadas / Prevista"; linha de resumo com contagens (repetia os grupos da lista); números nas linhas de tendência (repetiriam a barra; ficam na dica); legenda de cores separada; colunas Notificação/PARE na grade (viraram 1 linha de contagem); ícone "DESCONSIDERAR" (→ "—"); índice ponderado (D-5); "x de n pessoas na meta" sob a barra (a grade já mostra).

## Marcado na tela como transição / dado incompleto
- AST* e RC*: regra de transição D-2 (legenda da grade e rótulo "transição D-2" no visual 3).
- ATP e T&M: "s/d" na grade e "sem dado local / sem export local" no visual 3 e na tabela de fontes.
- Notificação/PARE: "—" com "sem dado local no período (export local só cobre jun/2026)".
- Selo "R005 retroativa" no topo enquanto o período for anterior a 30/03/2026 (D-1).
- Tabela de fontes: data de corte de cada cópia e "cobre / não cobre / nenhum" para o período escolhido; cadastro provisório (D-6).

## Perguntas abertas (para a aprovação)
1. Variação A ou B?
2. Visão padrão ao abrir: última semana fechada (como está) ou mês?
3. "Justificado" com qualquer dia útil justificado, mesmo que a falta seja maior que os dias justificados? Ou só quando a meta descontada for zero?
4. Inova na semana: mostrar o acumulado do mês sem status (como está) ou tirar a coluna na visão Semana?
5. Tendência por área como aderência semanal por indicador (como está)? A alternativa "nº de pessoas com pendência" ficou plana (todos pendentes em todas as semanas de jan–fev) e não informa.
6. Brandão, Viana e Camargo entram na rotina? (o painel antigo os tirava por nome; aqui entram até o cadastro D-6.)
7. Planejadores e analistas aparecem na grade do Mês só por causa do Inova (6 colunas "—"). Manter ou mostrar numa lista à parte?

## Para o especialista-dados (medidas e tabelas que o protótipo pressupõe)
`dPeriodo` (Tipo semana/mês, Rótulo, Início, Fim; desconectada), `dFonte`; medidas `[Realizado]`, `[Meta descontada]`, `[Falta]`, `[Status texto]`, `[Status cor fundo]`, `[Status cor texto]`, `[Situação pessoa]`, `[Texto falta]`, `[Dias úteis justificados]`, `[Aderência teto pessoa]`, `[Pessoas medidas]`, `[Progresso Inova no mês]`, `[Contagem Notificação]`, `[Contagem PARE]`, `[Dados até]`, `[Cobertura no período]`, `[Aviso meta retroativa]`.
