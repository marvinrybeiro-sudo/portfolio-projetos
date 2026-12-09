# Esqueleto detalhado — Do Kaizen ao desafio do balanceamento

**Versão:** rascunho 1 (30/11/2026), aguardando aprovação. Ver `briefing.md` (Kaizen, divergências, perguntas).
**Duração:** slot de 30 min. (C) = pode cortar.
**Mensagem central (slide 2):** Saímos de um atendimento sob demanda para um recurso programado: uma visão única dos ativos e uma carga planejada de até 35 HH por semana a partir de 14/12/2026.
**Arco:** contexto → Kaizen → problemas → decisões → construção (dados, Central, planos e WOs) → desafio do balanceamento → resultado e próximos passos.
**Caminhos:** `prints/` = `apresentacao/prints/`; MANUAL v6 e CONTEXTO v6 = `final_balance/PROJETO_BALANCEAMENTO_CALIBRACAO_v6/03_Visualizacao_e_Manual/`.
**Aviso sobre figuras:** os prints numerados são renders, protótipos ou diagramas, não capturas do Desktop (`prints/LEIA-ME.md`), e trazem dados reais.

## Abertura e contexto

| # | Min | Título-conclusão | Conteúdo | Número-âncora | Fonte | Figura |
|---|---|---|---|---|---|---|
| 1 | 0,25 | Central de Balanças: do Kaizen à carga balanceada | Capa | — | — | Assinatura EMPRESAX (`templates/assets/`) |
| 2 | 1 | A calibração passa a ser um recurso programado a partir de 14/12/2026 | Resposta primeiro: o que já existe, o que começa em 14/12 (plano, não executado), o que falta. Sem pedido de decisão (a confirmar) | 95 atividades | MANUAL v6; `apresentacao/encarte/email.md` | Três blocos: ativos, atividades, semana |
| 3 | 1 | Calibrar no prazo exige cuidar das balanças e dos pesos que as validam | Balança, peso padrão, rota de pesos; o certificado do peso vem antes da balança; HH = hora de trabalho; 1 técnico | 59 balanças no plano; 326 pesos ativos com TAG (29/10, a reconferir) | `CLAUDE.md`; regras do usuário (06/11) | Desenho peso → certificado → balança (a desenhar) |

## Kaizen e problemas

| # | Min | Título-conclusão | Conteúdo | Número-âncora | Fonte | Figura |
|---|---|---|---|---|---|---|
| 4 | 1 | Um estudo de Kaizen deu origem ao trabalho | **LACUNA:** data, participantes, problema, meta e ações. Hoje só há a frase do encarte | [a preencher] | `apresentacao/encarte/encarte.html` | [A3 ou foto do Kaizen: não existe nos arquivos] |
| 5 | 1 | O atendimento era sob demanda e sem previsão | Três dores: sob demanda; vencimentos em planilhas; difícil organizar a carga. Sem medida de tempo | 3 dores | `apresentacao/encarte/email.md` | `prints/01-antes-planilhas-e-arquivos-soltos.png` (diagrama) |
| 6 | 1 | Ver o prazo não bastava: na projeção antiga, 9 semanas estouravam a capacidade | Versão anterior da página, com a planilha de controle; régua de 40 HH (não comparar com os 35 do v6). Simulação, não execução | 9 semanas acima de 40 HH; pico 77 | `prints/comparativo/comparativo.md` | `prints/desktop/D01-simulacao-antes-planilha-controle.png` (recorte já feito: `apresentacao/deck/img/D01-recorte-v9.png`) |
| 7 (C) | 0,75 | Antes de planejar, foi preciso limpar o cadastro | Auditorias contra o levantamento original; "Manutenível" tira os desativados | 63 balanças com TAG → 60 no BI (22/10) | `auditoria/2026-10-22-balancas.md`, `auditoria/2026-10-23-pesos.md`; `CLAUDE.md` | Funil 63 → 60 (a desenhar) |

## Decisões e construção

| # | Min | Título-conclusão | Conteúdo | Número-âncora | Fonte | Figura |
|---|---|---|---|---|---|---|
| 8 | 1 | Quatro decisões guiaram a construção | Fonte oficial única de ativos; visuais interativos dentro do Power BI; nada é criado sem protótipo aprovado; identidade EMPRESAX | 4 decisões | `decisoes/ADR-001-visuais-html-deneb.md`; `CLAUDE.md` | `prints/00-linha-do-tempo.png` (atualizar) |
| 9 | 1 | Os dados vêm de duas fontes que se completam | Planilha de controle (ativos e datas); relatórios do eAM (atividades e WOs). A aba de atividades da planilha saiu em 23/11 | 2 fontes | `CLAUDE.md` 6g | `prints/02-arquitetura-fontes-ao-relatorio.png` e `prints/34-novo-fluxo-eam-orbit.png` (simplificar nomes técnicos) |
| 10 | 1 | A Central mostra o que vence, por área e por ativo | Cartões, árvore Diretoria › Área › Balança › Peso, agenda e lista; peso compartilhado aparece em cada balança | 326 pesos = 287 vinculados + 26 pelas observações + 13 independentes | `CLAUDE.md` (29/10); decisão de 25/11 | `prints/10-pagina-visao-operacional-composicao.png` (layout antes do menu lateral; pedir print atual) |
| 11 | 1 | A Central também mostra se o trabalho cabe na semana | Horizonte de Atividades: Ideal (grade do cadastro) × Planejado (WOs + "a lançar", regra a confirmar); Programação semanal | 35 HH por semana | `CLAUDE.md` 6g, 6k | `prototipos/simulacao-dual/captura/planejado-12.png`; `prototipos/v3-programacao/captura/s51-planejado.png` (protótipos) |
| 12 (C) | 0,75 | O caminho teve correções, e elas ficaram registradas | Carga lenta; coluna Manutenível; página de atividades retirada; atualização pela fonte online ajustada. Pendente: validar no Desktop e publicar | — | `CLAUDE.md` (19/10, 22/10, 27/11, 29/11) | Linha do tempo (a desenhar) |

## O desafio do balanceamento

| # | Min | Título-conclusão | Conteúdo | Número-âncora | Fonte | Figura |
|---|---|---|---|---|---|---|
| 13 | 1,25 | O desafio: 95 atividades, um técnico e regras que se cruzam | 35 HH/semana, 7 h/dia, seg a sex; dia de parada obrigatório e semana par/ímpar; peso antes da balança; certificado sai em até 10 dias; 14 HH = 1 pessoa por 2 dias; semanal de 7 HH às quartas | 35 HH | MANUAL e CONTEXTO v6; regras do usuário (05 e 06/11) | Quadro de restrições (a desenhar) |
| 14 | 1 | Pesos compartilhados exigiram tratar o conjunto, não o item | Pesos entram por rota, nunca um a um; peso usado em várias balanças tem o prédio como "pai" de propósito, incluindo os intermediários 31P; 13 são independentes | 35 rotas; 26 pesos com pai no prédio | decisões de 05/11, 19/11 e 25/11; `balanceamento/auditoria_eam/correcoes_eam/00_RESUMO.md` | `prints/05-arvore-expandida-peso-compartilhado.png` |
| 15 | 1,25 | Partir das datas existentes não bastava para evitar picos | v1 (39 HH) → v3/v4 (35 HH) → v5 (início 07/12, preserva datas). Ressalva obrigatória: o verificador do próprio v5, com outra regra, apontava 0 semanas acima | v5, projeção rígida: 18 de 52 semanas acima; pico 42 | `balanceamento/comparativo_cenarios.md`; pastas `v1-365-183`, `v3-35hh`, `v4-inicio-0911` | Escada de versões (a desenhar) |
| 16 (C) | 1,25 | Começar do zero também não zerava os picos na projeção | C compacta o 1º ciclo; C2 espalha e demora; C3 olha 3 ciclos. C4 fica fora (pede auditoria). O otimizador do C3 reportava 0, com outra regra | Semanas acima em 52: C 19, C2 11, C3 10 | `balanceamento/comparativo_cenarios.md`; `balanceamento/kit-brainstorm-2026-11-11/00-leia-me.md` | Tabela v5, C, C2, C3 |
| 17 (C) | 1 | Um modelo matemático mostrou que não dava para encher as 52 semanas | 12/11, com 60 balanças: no máximo 37 semanas exatamente em 35 HH, nenhuma acima; faltavam 150,5 HH para encher todas. Não aprovado; feriados presumidos | 37 de 52 | `balanceamento/contexto-balanceamento.md` | Barra 37/52 |
| 18 | 1,5 | A solução v6 escolheu quando cada ciclo começa para nivelar a carga | Manter a periodicidade e escolher a semana de partida; montar e depois ajustar em 12.000 tentativas; informar ao eAM um "último serviço" calculado para trás. Preço: antecipar e postergar balanças | 42 antecipadas (média 99,8 dias); 17 postergadas (média 45,6; máx. 108) | MANUAL e CONTEXTO v6; `final_balance/.../04_Codigo_Algoritmo/` | Metade de baixo de `Grafico_Balanceamento_e_Gap_52W_v6.png` (sem TAGs no eixo) |

## Resultado e próximos passos

| # | Min | Título-conclusão | Conteúdo | Número-âncora | Fonte | Figura |
|---|---|---|---|---|---|---|
| 19 | 1,5 | No plano v6, nenhuma semana passa de 35 HH | 14/12/2026 a 12/12/2027; 50 de 52 semanas entre 28 e 31,5 HH, 2 no teto; média 29,86. Plano, não executado. Em 15 dias há 14 HH no dia (semanal junto de balança): mover só a WO semanal | 0 semanas acima; 1.552,5 HH | MANUAL v6 (resultado declarado no manual; não localizei conferência independente) | Metade de cima do gráfico v6 |
| 20 | 1,25 | O plano já está no eAM, com ordens de serviço geradas | Último serviço carregado; WOs nas 95 atividades em 19/11; a partir de 21/12/2026, WOs já associadas a cada departamento (informado em 30/11). Datas e departamentos mudam por rotina | 95 de 95 com WO (139 em 19/11) | `balanceamento/auditoria_eam/auditoria_eam_wos_v3.md`; usuário | Fluxo plano → eAM → WO → departamento (a desenhar) |
| 21 | 1,25 | Agora é executar, lançar e acompanhar | Início 14/12; alinhar ajustes com 3 semanas de antecedência; conferir WOs contra o calendário de paradas; lançar calibrações reais; antes da subida, usar o controle dinâmico do v6; validar e publicar a Central; fechar pendências do eAM; feriados | 14/12/2026 | `apresentacao/encarte/email.md`; MANUAL v6, seção 3; `CLAUDE.md` | Linha dos próximos passos |
| 22 | 0,5 | Do atendimento sob demanda a uma semana que se pode planejar | Volta ao problema do slide 5; sem promessa de ganho medido | 35 HH | — | Frase única |

## Tempo
- Todos os 22 slides: 22,5 min de fala, sobram 7,5 min (25 %).
- Padrão recomendado: cortar 16 → 21,25 min, 8,75 min de conversa (29 %).
- Versão de 20 min de slot: cortar 7, 12, 16 e 17 (18,75 min de fala) e ainda encurtar os slides 9, 10, 11, 14, 15 e 18 até cerca de 15 min.

## Apêndice (só se perguntarem)
- A1. Regras e como cada uma entrou no v6, com as pendentes (10 dias; 336 × 730; 14 HH por dia): `briefing.md`, seção 4.
- A2. Os quatro totais de HH e suas janelas (1.552,5; 1.463; 644; 500,5).
- A3. eAM, visão Planejado, 23/11/26 a 21/11/27: 1.463 de 1.820 HH, 0 semanas acima; 139 WOs + 106 a lançar. Réplica em Python (`prototipos/simulacao-dual/referencia-numeros.md`).
- A4. Pendências do eAM em 19/11, situação atual a confirmar: `balanceamento/auditoria_eam/`.
- A5. Balanças em 3 marcos: `final_balance/.../01_Planilhas_Finais/COMPARATIVO_3_MARCOS_BALANCAS-v6.xlsx` (não aberto neste levantamento).
- A6. Base do método: PDF "Nivelamento Cíclico Multi-Periodicidade..." em `final_balance/` (não lido neste levantamento).
- A7. Design system: `prints/20` a `29`.

## Perguntas prováveis
| Pergunta | Resposta curta |
|---|---|
| Já está funcionando? | É plano; começa em 14/12/2026 |
| E feriado ou ausência do técnico? | Não estão no plano; tratados caso a caso, com justificativa |
| Quanto se ganha? | Não foi medido |
| Por que antecipar tantas balanças? | Para nivelar a carga; o custo é calibrar antes do vencimento |
| E se uma calibração atrasar ou for feita antes? | Antes da subida, o controle dinâmico do v6 tem três modos: manter o plano, seguir a data real, ou seguir a data real no dia ideal |
