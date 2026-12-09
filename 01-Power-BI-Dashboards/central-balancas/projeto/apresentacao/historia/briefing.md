# Briefing — A história completa: do Kaizen ao desafio do balanceamento

**Data:** 30/11/2026. **Status:** rascunho; nada aprovado (Gate 1 pendente). Peça nova, separada do deck de gerência (`../deck/`, não alterado).
Caminhos deste arquivo são relativos à raiz do projeto, salvo indicação.

## 1. Padrões adotados (reverter à vontade)

| Item | Padrão |
|---|---|
| Audiência | A mesma gerência + equipe. Conhece o problema da calibração; não conhece Power BI nem eAM por dentro |
| Duração | Slot de 30 min: cerca de 21 min de fala e 9 de conversa. Versão curta de 20 min: pular os slides marcados no esqueleto |
| Formato | Deck detalhado, 22 slides + apêndice; design system EMPRESAX (#0057A5) |
| Pedido | Sem pedido de decisão (ciência, como decidido em 25/11 para o deck enxuto; a confirmar para esta peça). Fecha com próximos passos |
| Mensagem central | "Saímos de um atendimento sob demanda para um recurso programado: uma visão única dos ativos e uma carga planejada de até 35 HH por semana a partir de 14/12/2026." |
| Posicionamento | Quem entregou e propõe o próximo passo |
| Restrições | Interno. Sem nomes de pessoas, links ou TAGs em destaque. Se o arquivo circular, anonimizar e passar pela revisão de confidencialidade |

## 2. O que há sobre o Kaizen: quase nada

A única menção encontrada é a frase "Criado a partir de um estudo de Kaizen", no encarte (`apresentacao/encarte/encarte.html`, `encarte-curto.html`, `email.md`).
Não há A3, ata, data, equipe, problema declarado, causa, meta nem plano de ação.

Alcance da busca: busca de texto no projeto (sem `_backup`, `design-system-empresax`, `framework-bi-v2`, `kit-projeto-controle`) e dentro de 62 planilhas e `.pptx` menores que 5 MB da raiz, `final_balance/`, `balanceamento/` e `apresentacao/deck/` (nenhuma ocorrência). **Não pesquisados:** PDFs, arquivos grandes e o que está fora desta pasta.

O "antes" do encarte (atendimento sob demanda, sem previsão; vencimentos em planilhas; difícil organizar a carga) é a melhor descrição disponível, mas **não está demonstrado que seja o texto do Kaizen**.

**Preciso de você (slide 4):**
1. Quando foi o Kaizen, qual o tema e quais áreas participaram?
2. Qual era o problema declarado e a meta?
3. Que ações saíram dele? A Central de Balanças era uma delas?
4. Há A3, foto do quadro, ata ou apresentação? Coloque em `apresentacao/historia/insumos/`.
5. Há algum indicador de antes (horas, vencidos, urgências)? Sem isso, nenhum ganho é afirmado.

Se não houver material, os slides 4 e 5 viram um só, com a frase do encarte.

## 3. Estado real (o que pode ser dito)

| Tema | Como dizer | Fonte |
|---|---|---|
| v6 | Plano a partir de 14/12/2026, carregado no eAM, **não executado** | decisão de 25/11 (memória do projeto); reafirmado no pedido de 30/11 |
| WOs e departamentos | A partir de 21/12/2026 as WOs já estão associadas a cada departamento | informado pelo usuário em 30/11; **não conferido em arquivo** |
| Pesos | 326 ativos com TAG (29/10), a reconferir | `CLAUDE.md`, referência de 29/10 |
| Atividades | 95 = 59 balanças + 35 rotas de pesos + 1 semanal | `final_balance/.../MANUAL_PROJETO_CALIBRACAO_v6.md`; `prototipos/simulacao-dual/referencia-numeros.md` |
| Power BI | Várias etapas "pendente validar no Desktop" | `CLAUDE.md`; `qualidade/verificacao-2026-11-23.md` |
| Publicação | Licença e TI liberadas (25/11); publicação não registrada como feita | memória de 25/11; `CLAUDE.md` etapa 7 |
| Ganhos | Não medidos | nenhum arquivo lido traz medição |

## 4. Divergências encontradas (vale a mais recente)

| # | Divergência | Adotado |
|---|---|---|
| 1 | Capacidade 39 HH (1ª versão) e 40 HH (print antigo) × 35 HH | 35 HH, seg a sex, desde 06/11. O 40 só aparece rotulado no print antigo |
| 2 | Início 09/11 (v4) e 07/12 (v5) × 14/12/2026 (v6) | 14/12/2026 |
| 3 | `balanceamento/contexto-balanceamento.md` recomenda v5; depois vieram o teste de 12/11 e o v6 | v6; v5 aparece só como tentativa |
| 4 | Validade do certificado: 730 dias (06/11) × v6 usa janela de até 336 dias entre rota e balança | Mostrar a janela do v6 (mais restrita); **confirmar** |
| 5 | Regra de 06/11: balança de preferência 10 dias ou mais depois da rota. O manual v6 só declara "rota antes da balança" | **Não afirmar que o v6 cumpre os 10 dias** sem conferir |
| 6 | Regra de 10/11: 14 HH = campo no dia de parada + relatório depois. Manual v6 não descreve; cita dia de 14 HH quando a semanal coincide | 14 HH = 1 pessoa por 2 dias; confirmar como o v6 distribui por dia |
| 7 | 60 balanças no BI (29/10) × 59 no eAM e no v6 (render de 23/11 também mostra 59 no cadastro) | Dizer "59 no plano"; reconferir o cadastro |
| 8 | Totais de HH: 1.552,5 (v6, 14/12/26 a 12/12/27) × 1.463 (eAM, 23/11/26 a 21/11/27) × 644 (1º ciclo, v5) × 500,5 (por ciclo) | No corpo, só o v6; os outros no apêndice |
| 9 | 139 WOs (19 e 23/11) × 138 WOs (eAM de 29/11, `CLAUDE.md` 6h) | "139 geradas em 19/11"; reconferir o total atual |
| 10 | Departamento das WOs: quase todas T801-CIVIL (19/11); 8 de 138 (29/11); por departamento a partir de 21/12 (30/11) | Vale 30/11; mudança de departamento é rotina |
| 11 | Contexto técnico v6 fala em "59 rotas de calibração de balanças" | Dizer "59 balanças": rota é só de pesos (correção do usuário) |
| 12 | Página "Atividades eAM" gerada em 23/11 e retirada em 29/11 | Não mostrar como entrega |

## 5. Perguntas em aberto (com padrão)

| # | Pergunta | Se não responder |
|---|---|---|
| 1 | Material do Kaizen (seção 2) | Um slide só, com a frase do encarte |
| 2 | Há pedido de decisão, ou é ciência? O slot é de 30 min? | Ciência; 30 min |
| 3 | "WOs a partir de 21/12 associadas a cada departamento": e as WOs de 14 a 20/12? | Usar a sua frase e não falar das anteriores |
| 4 | O v6 cumpre os 10 dias do certificado? A janela é 336 ou 730 dias? Operação/metrologia aprovou o v6? | Não afirmar os 10 dias nem aprovação |
| 5 | Como se passou do teste de 12/11 (37 de 52 semanas em 35 HH, 60 balanças) para o v6? | Dizer só o que mudou: base v3, 59 balanças, início 14/12 |
| 6 | Pendências do eAM de 19/11 foram resolvidas (intervalo das 2 rotas 232; 10 duplicatas do Z26; 40 ciclos extras; WO semanal de 20/01; descrições 31P)? | Aparecem como "a conferir" |
| 7 | A Central já foi publicada? O e-mail com o encarte foi enviado? | "Publicação a fazer"; não citar o envio |
| 8 | Feriados, férias e paradas: como serão tratados? | Fora do plano, com justificativa de impacto (decisão registrada em `balanceamento/comparativo_cenarios.md`) |
| 9 | Pode mostrar TAGs e números reais? O arquivo circula? | Interno; sem TAGs em destaque |
| 10 | Consegue tirar prints do Desktop atual (Início, Visão Operacional, Horizonte, Programação semanal)? | Usar renders e protótipos, rotulados |

## 6. Insumos que faltam
- Material do Kaizen.
- Prints do Desktop atual (só existe `apresentacao/prints/desktop/D01-...png`, de versão antiga).
- Figuras a desenhar: linha do tempo atualizada (`00-linha-do-tempo.png` vai só até 23/11), quadro de restrições, escada de versões, fluxo do plano até a WO.
