import sys, pathlib, html
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from diag import *
Q = pathlib.Path(__file__).resolve().parent

# ---------- D01 antes ----------
b = col(40, 112, "FONTES") + col(660, 112, "RELATÓRIO ÚNICO (PBIX)") + col(1190, 112, "COMO ERA PLANEJADO MOSTRAR")
b += box(40, 150, 470, 120, "Planilha de controle", ["Abas de balanças e de pesos", "Datas de calibração mantidas à mão pela equipe"], "antes")
b += box(40, 290, 470, 120, "db_Balancas_Pesos.xlsx", ["Base consolidada que o relatório lia", "Deixou de ser usada em 20/10"], "antes")
b += box(40, 430, 470, 120, "Assets.xlsx (eAM)", ["Cadastro com cerca de 50 mil ativos", "Usado na conferência do vínculo peso › balança"], "antes")
b += box(660, 150, 440, 400, "Consultas no Power Query", ["SharePoint.Files varria o site inteiro", "Junções linha a linha com o cadastro do eAM", "Data e hora automáticas no modelo", "Relatório em pasta com caminho acima de 260 caracteres, que o Desktop não abria", "Sem hierarquia única entre balança e peso"], "antes")
b += box(1190, 150, 390, 400, "Visuais nativos", ["Matriz, Cartões, Colunas, Tabela", "A Matriz nativa não foi provada para a árvore Diretoria › Área › Balança › Peso"], "antes")
svg = arrow(510, 210, 660, 290) + arrow(510, 350, 660, 350) + arrow(510, 490, 660, 410) + arrow(1100, 350, 1190, 350)
b += box(40, 590, 1540, 150, "O que motivou o projeto", ["Controle de calibração de balanças e pesos padrão espalhado em arquivos atualizados à mão, sem visão única da situação do prazo.", "Perguntas que o relatório precisava responder: o que está vencido, o que vence nesta semana e em 30 dias, e onde estão os pesos de cada balança."], "nota")
pagina("Antes: planilhas e arquivos soltos alimentando um relatório", "Estado documentado em 19/10/2026, quando a cópia de trabalho foi criada (etapa 0)", b,
       "Fonte: CLAUDE.md (etapas 0 a 2) e ADR-001. Diagrama redesenhado em 23/11/2026; não é captura de tela.", Q / "d01.html", svg)

# ---------- D02 fluxo atual ----------
b = col(30, 100, "FONTES") + col(350, 100, "POWER QUERY") + col(700, 100, "MODELO SEMÂNTICO") + col(1100, 100, "RELATÓRIO") + col(1430, 100, "DISTRIBUIÇÃO")
b += box(30, 135, 290, 215, "Planilha de controle", ["SharePoint do time", "BALANÇAS - GERAL", "PESOS - GERAL", "ÁREAS E DIRETORIAS", "Coluna Manutenível"], "fonte")
b += box(30, 370, 290, 215, "Relatórios do Orbit/eAM", ["SharePoint RelatoriosEAM", "Quasar: atividades CS-CALIB", "WOs: ordens de serviço", "Desde 23/11/2026"], "fonte", tag="novo")
b += box(350, 135, 310, 450, "Consultas M", ["SharePoint.Contents por pasta", "Trava de cabeçalhos: falta de coluna para a atualização com erro", "Manutenível = 0 fica fora de tudo", "TAG do peso = Asset Number", "Vínculo do peso: Parent Asset", "Último serviço estimado quando a Quasar não informa", "Grade de ocorrências + WOs"], "proc")
b += box(700, 135, 370, 450, "Tabelas do modelo", ["Fatos: Fato_Balanca_Calibracao, Fato_Peso_Calibracao, Fato_WO", "Dimensões: Dim_Calendario, Dim_Area_Diretoria, Dim_Atividade_eAM", "Hierarquia_Ativos (DAX): Diretoria › Área › Balança › Peso", "Atividade_Ocorrencia: grade + WOs", "Parâmetros: referência, horizonte, período, técnicos, horas, visão", "Busca_Tag, Situacao_Prazo", "_Medidas: DAX de prazo e capacidade"], "modelo")
b += box(1100, 135, 300, 215, "Páginas", ["Início", "Visão Operacional", "Simulação", "Como usar"], "saida")
b += box(1100, 370, 300, 215, "Visuais", ["7 visuais Deneb (specs Vega em JSON)", "Segmentadores, botões e menu nativos", "Tema EMPRESAX"], "saida")
b += box(1430, 135, 150, 215, "App", ["Publicação pendente", "TI e licença"], "pend")
svg = arrow(320, 240, 350, 240) + arrow(320, 470, 350, 470) + arrow(660, 360, 700, 360) + arrow(1070, 240, 1100, 240) + arrow(1070, 470, 1100, 470) + arrow(1400, 240, 1430, 240, dash=True)
b += box(30, 610, 1550, 100, "Como o relatório é construído", ["Protótipo HTML aprovado › spec Deneb em deneb/*.json › python deneb/gerar_pagina.py regrava as 4 páginas do PBIP (Power BI Desktop fechado). As specs são a fonte da verdade."], "nota")
pagina("Hoje: da planilha ao relatório, com o modelo como fonte única", "Fluxo fontes › Power Query › modelo semântico › Deneb e nativos, estado do PBIP em 23/11/2026", b,
       "Fonte: .tmdl do SemanticModel e CLAUDE.md. Validação no Desktop das mudanças de 27/10 a 23/11 segue pendente. Diagrama redesenhado; não é captura de tela.", Q / "d02.html", svg)

# ---------- D03 modelo ----------
b = ""
b += box(560, 100, 320, 95, "Dim_Calendario", ["Data, semana ISO, mês", "Dinâmico: da última calibração à mais distante"], "proc")
b += box(40, 290, 360, 120, "Fato_Balanca_Calibracao", ["TAG, Tag_eAM, Area", "ProximaCalibracao, UltimaCalibracao", "RotaPesos, Manutenível"], "fonte")
b += box(40, 470, 360, 120, "Fato_Peso_Calibracao", ["Tag (Asset Number), Parent Asset", "ValidadeCertificado, UltimaCalibracao", "AssetRoute, StatusCadastro"], "fonte")
b += box(560, 370, 320, 140, "Hierarquia_Ativos (DAX)", ["ChaveAtivo, TipoAtivo", "Area, ChaveBalanca, Balanca, Peso", "Compartilhada, AssetDescricao"], "modelo")
b += box(560, 600, 320, 85, "Busca_Tag", ["Pesquisa por TAG; filtra nos dois sentidos"], "proc")
b += box(1040, 370, 300, 120, "Dim_Area_Diretoria", ["Area › Diretoria", "REDUÇÃO, REFINARIA, PORTO, PAE"], "proc")
b += box(1040, 560, 300, 110, "Dim_Atividade_eAM", ["Quasar: 95 atividades CS-CALIB", "Intervalo, HH, último serviço, Area"], "fonte")
b += box(1040, 720, 300, 80, "Atividade_Ocorrencia", ["Grade da Quasar + WOs (consulta M)"], "fonte")
b += box(1380, 560, 200, 110, "Fato_WO", ["WOs do eAM", "Sem relações"], "pend")
b += box(40, 640, 440, 160, "Parâmetros (tabelas desconectadas)", ["Param_Data_Referencia, Param_Horizonte, Param_Periodo", "Param_Tecnicos, Param_Horas_Uteis, Param_Horas_Sabado", "Param_Visao (Ideal × Planejado), Situacao_Prazo", "_Medidas guarda todas as medidas DAX"], "nota")
svg = ""
svg += line(400, 300, 560, 150, "ProximaCalibracao", 440, 205) + line(400, 322, 560, 175, None, dash=True)
svg += line(400, 520, 560, 190, None) + line(400, 560, 560, 195, None, dash=True)
svg += line(400, 350, 560, 410, "ChaveAtivo", 515, 392) + line(400, 520, 560, 470, "ChaveAtivo", 515, 498)
svg += line(880, 440, 1040, 430, "Area", 960, 420)
svg += line(720, 600, 720, 510, "ChaveAtivo ↔", 800, 560)
svg += line(1190, 560, 1190, 490, "Area", 1215, 530)
svg += line(1190, 720, 1190, 670, "Atividade", 1235, 700)
b += f'<div style="position:absolute;left:1020px;top:110px;width:560px;font-size:14px;color:{SEC};line-height:20px">Linha cheia: relação ativa. Tracejada: relação inativa (usada por medidas com USERELATIONSHIP).<br>10 relações no modelo. A relação balança › calendário usa a próxima calibração; peso › calendário usa a validade do certificado.</div>'
pagina("Modelo semântico: tabelas e relações", "Lido de relationships.tmdl e das tabelas do SemanticModel em 23/11/2026", b,
       "Fonte: testepbip/Central de Balanças.SemanticModel/definition. Diagrama simplificado (colunas principais). Fato_WO está isolada; a Atividade_Ocorrencia a incorpora na consulta M.", Q / "d03.html", svg)

# ---------- D04 eAM/Orbit ----------
b = col(30, 100, "ORBIT / eAM (SHAREPOINT)") + col(430, 100, "CONSULTAS NO MODELO") + col(850, 100, "OCORRÊNCIAS") + col(1220, 100, "SIMULAÇÃO")
b += box(30, 135, 360, 100, "quasar_atividades_contratada_c_cs_calib", ["Atividades por recurso CS-CALIB", "Intervalo, HH, Próxima Execução"], "fonte", tag="usado")
b += box(30, 255, 360, 100, "WOs_contratada_c_cs_calib", ["Ordens de serviço: Sched, status, HH estimado"], "fonte", tag="usado")
b += box(30, 375, 360, 100, "activitiesroutings_cscalib", ["Roteiros das atividades (Routing)"], "pend", tag="na pasta")
b += box(30, 495, 360, 100, "asset_routes_cs_calib", ["Rotas de ativos"], "pend", tag="na pasta")
b += box(430, 135, 380, 160, "Dim_Atividade_eAM", ["95 atividades: 59 balanças, 35 rotas, 1 apoio", "Tipo pela família do código: SCAL, ROUT, BLDG", "Último serviço estimado = Próxima Execução − Intervalo"], "proc")
b += box(430, 315, 380, 120, "Fato_WO", ["139 WOs; status em Aberta, Concluída ou Cancelada", "A WO nunca desloca a grade"], "proc")
b += box(430, 455, 380, 140, "Planilha de controle", ["Área e Diretoria da balança (Asset Number)", "Rota dos pesos e validade do certificado"], "fonte")
b += box(850, 135, 330, 300, "Atividade_Ocorrencia", ["Grade da Quasar: último serviço + k × Intervalo", "WOs: data Sched e HH da WO", "Atrasável: WO aberta ou 1ª data da grade"], "modelo")
b += box(850, 455, 330, 140, "Param_Visao", ["Ideal: só a grade", "Planejado: WOs + a lançar (padrão)"], "proc")
b += box(1220, 135, 360, 300, "Página Simulação", ["A demanda de HH cabe na capacidade?", "Capacidade padrão: 1 técnico × 7 h, seg–sex = 35 HH por semana", "Gráfico demanda × capacidade por semana ISO", "Lista de ocorrências com resumo da semana"], "saida")
b += box(1220, 455, 360, 140, "Em construção", ["Protótipo simulacao-dual: Ideal × Planejado lado a lado", "Validação no Desktop da consulta M pendente"], "pend")
svg = arrow(390, 185, 430, 215) + arrow(390, 305, 430, 365) + arrow(810, 215, 850, 215) + arrow(810, 375, 850, 330) + arrow(1015, 455, 1015, 435, dash=True) + arrow(1180, 285, 1220, 285) + arrow(1180, 525, 1220, 525, dash=True)
pagina("Novo fluxo: Orbit/eAM no lugar da aba ATIVIDADES", "A simulação deixou de ler uma aba manual e passou a ler a Quasar e as WOs do eAM (decisão de 23/11/2026)", b,
       "Fonte: CLAUDE.md (etapa 6g) e tabelas Dim_Atividade_eAM, Fato_WO e Atividade_Ocorrencia. Os arquivos de roteiro e de rotas estão na pasta mas ainda não são lidos pelo modelo.", Q / "d04.html", svg)

# ---------- D05 linha do tempo ----------
ev = [("19/10", "Organização, ADR-001, modelo e spike da árvore"), ("20/10", "Visuais validados no Desktop, fonte única"), ("21/10", "Início, menu, Simulação e protótipo antes do visual"),
      ("22/10", "Período, passado simulado e Manutenível"), ("23/10", "Design system EMPRESAX v0.3"), ("27/10", "Cabeçalho com a assinatura e azul #0057A5"),
      ("29/10", "Ilustração da Início e app mobile no Figma"), ("05/11", "Rotas: 1 atividade por rota"), ("23/11", "Simulação sobre o eAM/Orbit")]
b = ""; svg = f'<line x1="60" y1="450" x2="1540" y2="450" stroke="{AZUL}" stroke-width="4"/>'
for i, (d, t) in enumerate(ev):
    x = 24 + i * 172; up = i % 2 == 0
    svg += f'<circle cx="{x+75}" cy="450" r="9" fill="{AZUL}"/>'
    svg += f'<line x1="{x+75}" y1="{450-70 if up else 450+9}" x2="{x+75}" y2="{450-9 if up else 450+70}" stroke="{BORDA}" stroke-width="2"/>'
    y = 450 - 170 if up else 450 + 70
    b += f'<div class="b" style="left:{x}px;top:{y}px;width:170px;height:100px;background:#fff;border:2px solid {BORDA}"><div class="t" style="color:{AZUL}">{d}/2026</div><div class="l">{html.escape(t)}</div></div>'
b += f'<div style="position:absolute;left:60px;top:700px;width:1480px;font-size:16px;color:{SEC};line-height:24px">Regra que atravessa a linha do tempo: nenhum visual entra no Power BI antes de o protótipo HTML ser aprovado (21/10). Pendentes: validação no Desktop das últimas mudanças, aval da Comunicação EMPRESAX para o cabeçalho e publicação via App.</div>'
pagina("Linha do tempo do projeto", "Marcos de 19/10 a 23/11/2026", b, "Fonte: tabela de etapas do CLAUDE.md. Datas dos marcos conforme registrado; etapa 7 (publicação via App) ainda não realizada.", Q / "d05.html", svg)
