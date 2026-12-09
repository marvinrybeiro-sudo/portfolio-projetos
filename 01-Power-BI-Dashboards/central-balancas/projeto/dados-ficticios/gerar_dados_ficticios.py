"""Gera os dados FICTÍCIOS da Central de Balanças (versão pública do portfólio).

Uso (na raiz do projeto, a pasta que contém este diretório):
    python -I dados-ficticios/gerar_dados_ficticios.py

Recria, com semente fixa, as planilhas que o modelo Power BI e os scripts leem:
  - CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx       (planilha de controle: balanças, pesos, áreas, atividades)
  - basesorbit/quasar_atividades_contratada_c_cs_calib.xlsx   (atividades do eAM, relatório "Quasar")
  - basesorbit/WOs_contratada_c_cs_calib.xlsx                 (ordens de serviço do eAM)
  - basesorbit/activitiesroutings_cscalib.xlsx                (roteiro das atividades: recurso e HH)
  - basesorbit/asset_routes_cs_calib.xlsx                     (rotas de ativos: rota -> pesos)

Mesmas abas, tabelas, colunas e tipos das planilhas originais; valores inventados.
TAGs genéricas (EQ-101-BAL-01), pessoas fictícias, mesmo período (2025-2027) e a mesma
lógica de negócio: 1 técnico, 7 h por dia, 35 HH por semana; periodicidades de 84/168/336 dias;
peso vence em última calibração + 730 dias; rota de pesos = 1 atividade.

As colunas que na planilha original eram fórmulas (PRÓX. CALIBRAÇÃO, STATUS (DIAS) etc.) são
gravadas como VALOR, calculado na data de referência 05/12/2026: o Power Query lê o valor
gravado na célula, e o openpyxl não calcula fórmulas.
"""
import datetime as dt
import os
import random

import openpyxl
from openpyxl.worksheet.table import Table, TableStyleInfo

SEMENTE = 20261205
REFERENCIA = dt.date(2026, 12, 5)
EXTRACAO = dt.datetime(2026, 11, 30)   # segunda-feira (o protótipo simulacao-dual exige)
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASES = os.path.join(RAIZ, "basesorbit")

rnd = random.Random(SEMENTE)

# Áreas genéricas de uma planta de processo (Área -> Diretoria) e um número fictício por área.
AREAS = [
    ("AMBULATORIO", "PAE", 101), ("PORTARIA", "PAE", 102),
    ("PORTO", "PORTO", 201), ("RETROPORTO", "PORTO", 202),
    ("ABC", "REDUÇÃO", 301), ("ELETRODOS", "REDUÇÃO", 302), ("LINGOTAMENTO", "REDUÇÃO", 303),
    ("CALCINAÇÃO", "REFINARIA", 401), ("DIGESTÃO", "REFINARIA", 402), ("LABORATORIO", "REFINARIA", 403),
    ("MOAGEM", "REFINARIA", 404), ("UTILIDADES", "REFINARIA", 405),
]
SIGLA_DIR = {"PAE": "PAE", "PORTO": "POR", "REDUÇÃO": "RED", "REFINARIA": "REF"}

# Balanças por área: (área, quantidade, periodicidade em dias, tem rota de pesos?)
PLANO_BALANCAS = [
    ("AMBULATORIO", 2, 84, False), ("PORTARIA", 2, 84, False),
    ("PORTO", 3, 168, True), ("RETROPORTO", 3, 336, True),
    ("ABC", 2, 84, False), ("ELETRODOS", 9, 168, True), ("LINGOTAMENTO", 6, 168, True),
    ("CALCINAÇÃO", 4, 168, True), ("LABORATORIO", 8, 336, False), ("MOAGEM", 4, 84, True),
]

NOMES = ["Ana Souza", "Bruno Lima", "Carla Mendes", "Diego Rocha", "Elisa Prado", "Fábio Nunes",
         "Gabriela Torres", "Henrique Alves", "Isabela Moura", "João Pereira", "Karina Duarte",
         "Lucas Barros", "Marina Costa", "Nelson Faria", "Olívia Ramos", "Paulo Teles"]
PLANEJADOR = "Rafaela Campos"
FABRICANTES = ["FABRICANTE A", "FABRICANTE B", "FABRICANTE C"]
DIAS = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta"]
DIA_SEMANA = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]


def dia_util(d):
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def data_aleatoria(ini, fim):
    return dia_util(ini + dt.timedelta(days=rnd.randrange((fim - ini).days)))


def tabela(ws, nome, linhas, cabecalho):
    ws.append(cabecalho)
    for r in linhas:
        ws.append([r.get(c) for c in cabecalho])
    ref = f"A1:{openpyxl.utils.get_column_letter(len(cabecalho))}{len(linhas) + 1}"
    t = Table(displayName=nome, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(t)
    for i in range(1, len(cabecalho) + 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = 18
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if isinstance(c.value, (dt.date, dt.datetime)):
                c.number_format = "dd/mm/yyyy"


def relatorio_eam(caminho, nome_relatorio, cabecalho, linhas, parametros):
    wb = openpyxl.Workbook()
    det = wb.active
    det.title = "ReportDetails"
    det.append(["Generated Date", EXTRACAO.strftime("%d-%b-%Y")])
    det.append(["Report Name", nome_relatorio])
    det.append(["PARAMETERS INFO", None])
    det.append(["NAME", "VALUE"])
    for p in parametros:
        det.append(list(p))
    ws = wb.create_sheet("ReportOutput")
    ws.append(cabecalho)
    for r in linhas:
        ws.append([r.get(c) for c in cabecalho])
    wb.save(caminho)


# ------------------------------------------------------------------ cadastro (balanças, rotas, pesos)
area_info = {a: (d, n) for a, d, n in AREAS}
balancas, rotas, pesos = [], [], []
for area, qtd, period, com_rota in PLANO_BALANCAS:
    diretoria, num = area_info[area]
    for seq in range(1, qtd + 1):
        tag = f"EQ-{num}-BAL-{seq:02d}"
        asset = f"SCAL-EQ{num}-BAL-{seq:02d}"
        manutenivel = not (area == "LABORATORIO" and seq > 6)          # 2 balanças descontinuadas
        if area == "LABORATORIO":
            period_b = 366
        else:
            period_b = period
        ultima = data_aleatoria(dt.date(2025, 6, 1), dt.date(2026, 11, 28))
        if period_b < 200 and rnd.random() < 0.6:
            ultima = data_aleatoria(dt.date(2026, 6, 1), dt.date(2026, 11, 28))
        rota = f"AR-EQ{num}-ROTA-{seq:03d}" if com_rota and seq <= 3 else None
        b = {"area": area, "diretoria": diretoria, "num": num, "seq": seq, "tag": tag, "asset": asset,
             "period": period_b, "ultima": ultima, "manutenivel": manutenivel, "rota": rota,
             "dia": rnd.choice(DIAS) if com_rota else "NA",
             "resp": f"{rnd.choice(NOMES)} / {rnd.choice(NOMES)}", "sup": rnd.choice(NOMES)}
        balancas.append(b)
        if rota:
            rotas.append({"rota": rota, "balanca": b, "period": 336 if period >= 336 else 168})

# Pesos: 3 a 9 por rota; todos os pesos da rota têm a mesma última calibração.
for r in rotas:
    b = r["balanca"]
    ult = data_aleatoria(dt.date(2025, 1, 10), dt.date(2026, 11, 20))
    r["ultima"] = ult
    for n in range(1, rnd.randint(3, 9) + 1):
        nominal = rnd.choice(["1 kg", "2 kg", "5 kg", "10 kg", "20 kg", "500 kg", "1.000 kg"])
        pesos.append({"area": b["area"], "tag": f"PS-{b['num']}-{b['seq']:02d}{n:02d}", "parent": b["asset"],
                      "asset": f"{b['asset']}P{n}", "rota": r["rota"], "ultima": ult,
                      "period": 730 if r["period"] == 336 else 365, "nominal": nominal,
                      "classe": "M1" if nominal == "1.000 kg" else "M3", "balanca": b, "manutenivel": True})
# 4 pesos de LINGOTAMENTO sem Parent Asset (caso "pesos não vinculados" do modelo)
for n in range(1, 5):
    pesos.append({"area": "LINGOTAMENTO", "tag": f"PS-303-SV{n:02d}", "parent": None,
                  "asset": f"TLNG-EQ303-PS-{n:03d}", "rota": None,
                  "ultima": data_aleatoria(dt.date(2025, 3, 1), dt.date(2026, 6, 30)), "period": 365,
                  "nominal": "50 kg", "classe": "M3", "balanca": None, "manutenivel": True})

# ------------------------------------------------------------------ atividades (eAM)
atividades = []
cont_dir = {}
for b in balancas:
    if not b["manutenivel"]:
        continue
    sig = SIGLA_DIR[b["diretoria"]]
    cont_dir[sig] = cont_dir.get(sig, 0) + 1
    period = {366: 336, 365: 336, 336: 336, 168: 168, 84: 84}[b["period"]]
    hh = 3.5 if b["area"] == "LABORATORIO" else 7.0
    atividades.append({"tipo": "balança", "asset": b["asset"], "diretoria": b["diretoria"], "period": period,
                       "hh": hh, "codigo": f"Y1ZSCAL-CA-CONTRATADAC-{sig}-INST{cont_dir[sig]:03d}",
                       "schedule": f"Y1Z{b['asset']}-INST{cont_dir[sig]:03d}", "ultima": b["ultima"],
                       "desc": f"{period}D CALIBRACAO E CERTIFICACAO DA BALANCA {b['asset']}",
                       "dia_ideal": b["dia"], "rota": b["rota"] or "NA", "area": b["area"]})
for r in rotas:
    b = r["balanca"]
    sig = SIGLA_DIR[b["diretoria"]]
    atividades.append({"tipo": "peso", "asset": r["rota"], "diretoria": b["diretoria"], "period": r["period"],
                       "hh": 7.0, "codigo": f"Y1ZROUT-CA-ROTA-{sig}-INST{b['num']}-{b['seq']:03d}",
                       "schedule": f"Y1Z{r['rota']}", "ultima": r["ultima"],
                       "desc": f"{r['period']}D ROTA DE CALIBRACAO E CERTIFICACAO DOS PESOS DA BALANCA {b['tag']}",
                       "dia_ideal": "NA", "rota": r["rota"], "area": b["area"]})
SEMANAL = {"tipo": "semanal", "asset": "BLDG-EQ900-PE-001", "diretoria": "REFINARIA", "period": 7, "hh": 7.0,
           "codigo": "Y1ZBLDG-SR-CONTRATADAC-REF-INST001", "schedule": "Y1ZBLDG-EQ900-PE-001-INST001",
           "ultima": dt.date(2026, 11, 25), "desc": "7D ATENDIMENTO E ELABORACAO DE CERTIFICADOS DE BALANCAS E PESOS",
           "dia_ideal": "NA", "rota": "NA", "area": "LABORATORIO"}


def proxima(ult, period):
    p = ult + dt.timedelta(days=period)
    return p if p >= EXTRACAO.date() + dt.timedelta(days=3) else dia_util(REFERENCIA + dt.timedelta(days=rnd.randrange(7, 60)))


# ------------------------------------------------------------------ CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx
def gerar_controle():
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    cab_b = ["FABRICANTE ", "MODELO", "SÉRIE", "CAPACID./DIVISÃO", "ERRO MAX.", "ÁREA", "LOCALIZAÇÃO", "TAG",
             "PERIOD.", "ÚLTIMA CALIBRAÇÃO", "PRÓX. CALIBRAÇÃO", "STATUS (DIAS) ", "OBSERVAÇÕES",
             "RESPONSÁVEIS (ENG)", "GERÊNCIA", "SUPERVISÃO DA ÁREA", "PLANEJAMENTO", "INFORMAÇÕES", "Parent Asset",
             "Asset Number", "Manutenível", "Dia de parada ideal", "Rota dos pesos"]
    linhas = []
    for b in balancas:
        prox = b["ultima"] + dt.timedelta(days=b["period"])
        linhas.append({"FABRICANTE ": rnd.choice(FABRICANTES), "MODELO": rnd.choice(["MOD-100", "MOD-220", "SISTEMA"]),
                       "SÉRIE": rnd.randint(10_000_000, 99_999_999), "CAPACID./DIVISÃO": rnd.choice(
                           ["220 g / 0,0010 g", "150 kg / 0,05 kg", "2.000 kg / 0,5 kg", "60.000 kg / 20 kg"]),
                       "ERRO MAX.": rnd.choice(["0,002 g", "0,1 kg", "1 kg", "20 kg"]), "ÁREA": b["area"],
                       "LOCALIZAÇÃO": f"Local {b['num']}-{b['seq']}", "TAG": b["tag"], "PERIOD.": b["period"],
                       "ÚLTIMA CALIBRAÇÃO": b["ultima"], "PRÓX. CALIBRAÇÃO": prox,
                       "STATUS (DIAS) ": (prox - REFERENCIA).days,
                       "OBSERVAÇÕES": None if b["manutenivel"] else "DESCONTINUADA",
                       "RESPONSÁVEIS (ENG)": b["resp"], "GERÊNCIA": None, "SUPERVISÃO DA ÁREA": b["sup"],
                       "PLANEJAMENTO": PLANEJADOR, "INFORMAÇÕES": None, "Parent Asset": None,
                       "Asset Number": b["asset"], "Manutenível": b["manutenivel"],
                       "Dia de parada ideal": b["dia"], "Rota dos pesos": b["rota"] or "NA"})
    tabela(wb.create_sheet("BALANÇAS - GERAL"), "Tabela1", linhas, cab_b)

    cab_p = ["MARCA", "FORMATO", "CLASSE DE EXATIDÃO", "VALOR NOMINAL", "INCERTEZA +/-", "ÁREA", "MARCAÇÃO", "TAG",
             "PERIOD.", "ÚLT. CALIBRAÇÃO", "PRÓX. CALIBRAÇÃO", "STATUS (DIAS) ", "OBSERVAÇÕES", "STATUS",
             "RESPONSÁVEIS (ENG)", "GERÊNCIA", "SUPERVISÃO DA ÁREA", "PLANEJAMENTO", "INFORMAÇÕES", "Parent Asset",
             "Asset Number", "Manutenível", "Asset Desc", "Asset Route", "Asset Route Desc", "Conferência data rota"]
    linhas = []
    for p in pesos:
        prox = p["ultima"] + dt.timedelta(days=p["period"])
        b = p["balanca"]
        linhas.append({"MARCA": "MASSA-PADRÃO", "FORMATO": rnd.choice(["CILÍNDRICO", "TIPO PLACA"]),
                       "CLASSE DE EXATIDÃO": p["classe"], "VALOR NOMINAL": p["nominal"],
                       "INCERTEZA +/-": rnd.choice(["0,005 kg", "0,010 kg", "0,5 kg"]), "ÁREA": p["area"],
                       "MARCAÇÃO": f"M{rnd.randint(100, 999)}", "TAG": p["tag"], "PERIOD.": p["period"],
                       "ÚLT. CALIBRAÇÃO": p["ultima"], "PRÓX. CALIBRAÇÃO": prox,
                       "STATUS (DIAS) ": (prox - REFERENCIA).days, "OBSERVAÇÕES": b["tag"] if b else None,
                       "STATUS": None, "RESPONSÁVEIS (ENG)": b["resp"] if b else rnd.choice(NOMES),
                       "GERÊNCIA": None, "SUPERVISÃO DA ÁREA": rnd.choice(NOMES), "PLANEJAMENTO": PLANEJADOR,
                       "INFORMAÇÕES": None, "Parent Asset": p["parent"], "Asset Number": p["asset"],
                       "Manutenível": p["manutenivel"],
                       "Asset Desc": f"PESO {p['tag']} DE {p['nominal'].upper()} PARA CALIBRAÇÃO DA BALANÇA {b['tag'] if b else ''}".strip(),
                       "Asset Route": p["rota"],
                       "Asset Route Desc": f"ROTA DE CALIBRAÇÃO DOS PESOS DA BALANÇA {b['tag']}" if b else None,
                       "Conferência data rota": "OK" if p["rota"] else "SEM ROTA"})
    tabela(wb.create_sheet("PESOS - GERAL"), "Tabela13", linhas, cab_p)

    tabela(wb.create_sheet("ÁREAS E DIRETORIAS"), "Dim_Area_Diretoria",
           [{"Area": a, "Diretoria": d} for a, d, _ in AREAS], ["Area", "Diretoria"])

    cab_a = ["Asset Number", "Diretoria", "Period.", "Recurso", "Pessoas", "Duração", "HH", "Data Último Serviço",
             "Dia da Semana", "Próx. Serviço", "HH ano", "tipo atividade", "dia da semanal ideal", "rota dos pesos"]
    linhas = []
    for a in atividades:
        linhas.append({"Asset Number": a["asset"], "Diretoria": a["diretoria"], "Period.": a["period"],
                       "Recurso": "CS-CALIB", "Pessoas": 1, "Duração": a["hh"], "HH": a["hh"],
                       "Data Último Serviço": a["ultima"], "Dia da Semana": DIA_SEMANA[a["ultima"].weekday()],
                       "Próx. Serviço": a["ultima"] + dt.timedelta(days=a["period"]),
                       "HH ano": round(a["hh"] * 336 / a["period"], 2), "tipo atividade": a["tipo"],
                       "dia da semanal ideal": a["dia_ideal"], "rota dos pesos": a["rota"]})
    tabela(wb.create_sheet("ATIVIDADES"), "tb_atividades", linhas, cab_a)

    cab_pd = ["MARCA", "MATERIAL", "VALOR NOMINAL", "ÁREA", "TAG", "PERIOD.", "ÚLT. CALIBRAÇÃO", "CERTIFICADO",
              "PRÓX. CALIBRAÇÃO", "STATUS (DIAS) ", "OBSERVAÇÕES"]
    linhas = [{"MARCA": "PESO-PADRÃO", "MATERIAL": "-", "VALOR NOMINAL": rnd.choice(["20 kg", "350 kg", "3.000 kg"]),
               "ÁREA": rnd.choice(["LINGOTAMENTO", "ELETRODOS"]), "TAG": f"PS-DES-{n:03d}", "PERIOD.": 730,
               "ÚLT. CALIBRAÇÃO": "-", "CERTIFICADO": "-", "PRÓX. CALIBRAÇÃO": "-", "STATUS (DIAS) ": "DESATIVADO",
               "OBSERVAÇÕES": "DESATIVADO"} for n in range(1, 21)]
    ws = wb.create_sheet("PESOS DESATIVADOS")
    tabela(ws, "Tabela134", linhas, cab_pd)
    ws.sheet_state = "hidden"

    cab_bd = ["FABRICANTE ", "MODELO", "SÉRIE", "CAPACIDADE", "ÁREA", "TAG", "PERIOD.", "ÚLTIMA CALIBRAÇÃO",
              "CERTIFICADO", "PRÓX. CALIBRAÇÃO", "STATUS (DIAS) ", "OBSERVAÇÕES", "RESPONSÁVEIS (ENG)", "PLANEJAMENTO"]
    linhas = [{"FABRICANTE ": rnd.choice(FABRICANTES), "MODELO": "SISTEMA", "SÉRIE": "S/N", "CAPACIDADE": "200 kg",
               "ÁREA": "LINGOTAMENTO", "TAG": f"EQ-303-BAL-D{n}", "PRÓX. CALIBRAÇÃO": "-", "STATUS (DIAS) ": "DESATIVADA"}
              for n in range(1, 6)]
    ws = wb.create_sheet("BALANÇAS DESATIVADOS")
    tabela(ws, "Tabela15", linhas, cab_bd)
    ws.sheet_state = "hidden"

    wb.save(os.path.join(RAIZ, "CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx"))


# ------------------------------------------------------------------ relatórios do eAM (basesorbit/)
ORG = {"Organization Id": 1000, "Organization Code": "Y1Z", "Organization Name": "EMPRESAX_ORG_MANUTENCAO"}


def gerar_quasar():
    cab = ["Schedule Name", "Número do Ativo", "Descrição do Ativo", "Atividade", "Descrição da Atividade", "Op",
           "Seq Res", "Recurso", "Qtde Técnicos", "HH", "Intervalo em Dias", "Dt Ultimo Serviço",
           "Próxima Execução", "Status"]
    linhas = []
    for a in atividades + [SEMANAL]:
        prox = proxima(a["ultima"], a["period"])
        linhas.append({"Schedule Name": a["schedule"], "Número do Ativo": a["asset"], "Descrição do Ativo": a["desc"],
                       "Atividade": a["codigo"], "Descrição da Atividade": a["desc"], "Op": 10, "Seq Res": 10,
                       "Recurso": "CS-CALIB", "Qtde Técnicos": 1, "HH": a["hh"], "Intervalo em Dias": a["period"],
                       "Dt Ultimo Serviço": dt.datetime.combine(a["ultima"], dt.time(8, 30)),
                       "Próxima Execução": dt.datetime.combine(prox, dt.time(8, 30)), "Status": "No Prazo"})
    # outras atividades do eAM (de outros recursos), que o modelo filtra
    for n in range(1, 31):
        linhas.append({"Schedule Name": f"Y1ZOUTR-EQ{500 + n}-INST", "Número do Ativo": f"OUTR-EQ{500 + n}",
                       "Descrição do Ativo": "EQUIPAMENTO DE OUTRA DISCIPLINA", "Atividade": f"Y1ZOUTR-IN-PREV-{n:03d}",
                       "Descrição da Atividade": "168D PREVENTIVA DE OUTRA DISCIPLINA", "Op": 10, "Seq Res": 1,
                       "Recurso": rnd.choice(["ELET-OUT", "MEC-OUT"]), "Qtde Técnicos": 2, "HH": 4,
                       "Intervalo em Dias": 168, "Dt Ultimo Serviço": dt.datetime(2026, 7, 1, 8, 30),
                       "Próxima Execução": dt.datetime(2026, 12, 16, 8, 30), "Status": "No Prazo"})
    relatorio_eam(os.path.join(BASES, "quasar_atividades_contratada_c_cs_calib.xlsx"),
                  "XXEAM Asset Activities - Quasar", cab, linhas, [("Recurso", "Todos")])


WO_CAB = ["Report Run Date", "Organization Id", "Organization Code", "Organization Name", "Work Order No",
          "Work Order Desc", "WO Creator", "WO Last Updated By", "Wo Last Updated Date", "Actual Start Date WO",
          "Actual End Date WO", "Asset Activity", "Parent Asset", "Asset Number", "Asset Desc", "Asset Group", "Class",
          "Status", "WO Create Date", "Owning Department", "Released Date", "Sched Start Date",
          "Sched Completion Date", "Completion Date", "Closed Date", "Area", "Activity Source", "Activity Cause",
          "Work Order Type", "Work Request Number", "Activity Type", "Priority", "Firm", "Last Completion Trans Date",
          "Execute As Unplanned", "Parent Work Order Number", "Requested Start Date", "Requested Due Date",
          "Tagout Required", "Asset Owning Department", "Asset Criticality Code", "Pm Suggested Start Date",
          "Pm Suggested End Date", "Moh - Major Works Category", "Planned Duration (hours)", "Moh - Shutdown Event",
          "Update Source", "Budget Category", "Deliver To Location", "Deliver To Person", "Planned",
          "Material Shortage", "Include Route Work Order", "Additional Description", "Total Actual Hours",
          "Total Estimated Hours", "Rebuild WO Flag", "Parent Work Order Description", "Rebuild Item Stock Number",
          "Rebuild Item Stock Desc", "Cycle Id"]


def gerar_wos():
    linhas, numero = [], 90_100_000

    def wo(a, inicio, status, ciclo, codigo=None):
        nonlocal numero
        numero += rnd.randint(1, 9)
        fim = inicio + dt.timedelta(hours=a["hh"])
        criada = dt.datetime(2026, 11, 19, 11, 0) + dt.timedelta(minutes=rnd.randrange(600))
        return {"Report Run Date": EXTRACAO, **ORG, "Work Order No": str(numero), "Work Order Desc": a["desc"],
                "WO Creator": f"{PLANEJADOR.upper()},", "WO Last Updated By": f"{PLANEJADOR.upper()},",
                "Wo Last Updated Date": criada, "Asset Activity": codigo or a["codigo"], "Asset Number": a["asset"],
                "Asset Desc": a["desc"], "Asset Group": "Y1ZROUT-GRUPOATIVOROTA" if a["tipo"] == "peso" else "Y1ZSCAL-BALANCAS",
                "Class": "05001", "Status": status, "WO Create Date": criada, "Owning Department": "PLAN-CALIB",
                "Released Date": criada, "Sched Start Date": inicio, "Sched Completion Date": fim,
                "Area": a["diretoria"][:3], "Activity Source": "STANDARD ACTIVITY", "Activity Cause": "PREVENTIVE",
                "Work Order Type": "ADMINISTRATIVE" if a["tipo"] == "semanal" else "REPAIR",
                "Activity Type": "ADJUST/CALIBRATE", "Priority": "3 = 2-7 days", "Firm": 1, "Execute As Unplanned": "N",
                "Requested Start Date": inicio, "Tagout Required": "N", "Asset Owning Department": "AREA-MANUT",
                "Asset Criticality Code": "3", "Pm Suggested Start Date": inicio, "Planned": "Y",
                "Material Shortage": "No", "Include Route Work Order": "No", "Total Actual Hours": 0,
                "Total Estimated Hours": a["hh"], "Rebuild WO Flag": "N", "Cycle Id": ciclo}

    for a in atividades:
        prox = proxima(a["ultima"], a["period"])
        ciclos = 2 if a["period"] <= 168 else 1
        for c in range(1, ciclos + 1):
            d = dia_util(prox + dt.timedelta(days=(c - 1) * a["period"]))
            status = "Cancelled" if rnd.random() < 0.06 else "Released"
            linhas.append(wo(a, dt.datetime.combine(d, dt.time(8, 30)), status, c))
    # atendimento semanal: um ciclo por semana nas próximas 12 semanas
    seg = REFERENCIA + dt.timedelta(days=(7 - REFERENCIA.weekday()) % 7 + 2)
    for c in range(1, 13):
        linhas.append(wo(SEMANAL, dt.datetime.combine(seg + dt.timedelta(weeks=c - 1), dt.time(8, 30)), "Released", c))
    # WOs abertas da activity antiga nas balanças do laboratório (duplicatas tratadas pelo modelo)
    for b in [x for x in balancas if x["area"] == "LABORATORIO" and x["manutenivel"]][:5]:
        a = {"desc": "INSPECAO DE BALANCA (ATIVIDADE ANTIGA)", "asset": b["asset"], "tipo": "balança",
             "diretoria": "REFINARIA", "hh": 1.0}
        linhas.append(wo(a, dt.datetime(2027, 1, 12, 8, 30), "Released", 1, codigo="Y1ZSCALE-IN-INSPSCALE-OFCEL001"))
    # WOs de outras disciplinas (ruído que o modelo descarta)
    for n in range(1, 41):
        a = {"desc": rnd.choice(["CHECAR FALHA", "LIGAR SECCIONADORA", "INSPECAO MECANICA"]), "asset": f"OUTR-EQ{500 + n}",
             "tipo": "outro", "diretoria": "REFINARIA", "hh": 4.0}
        linhas.append(wo(a, dt.datetime(2026, 12, 10, 8, 0), rnd.choice(["Unreleased", "Released", "Complete"]), 1,
                         codigo=f"Y1ZOUTR-IN-PREV-{n:03d}"))
    relatorio_eam(os.path.join(BASES, "WOs_contratada_c_cs_calib.xlsx"), "XXEAM Work Order Details", WO_CAB, linhas,
                  [("Status", "Todos")])


def gerar_routings():
    cab = ["Report Run Date", "Organization Id", "Organization Code", "Organization Name", "Activity", "Item Desc",
           "Eam Item Type", "Uom", "Alternate", "Priority", "Operation Seq", "Long Description", "Assigned Department",
           "Op Disable Date", "Operation Description", "Op Effective Date", "Resource Seq", "Resource Code", "Usage",
           "Creation Date", "Created By", "Assigned Units", "Schedule", "Active Association Exists"]
    linhas = []
    for a in atividades + [SEMANAL]:
        criado = dt.datetime(2026, 11, 18, 14, 0) + dt.timedelta(minutes=rnd.randrange(480))
        linhas.append({"Report Run Date": EXTRACAO, **ORG, "Activity": a["codigo"], "Item Desc": a["desc"],
                       "Eam Item Type": "Asset Activity", "Uom": "KGM", "Operation Seq": "10",
                       "Long Description": a["desc"], "Assigned Department": "PLAN-CALIB",
                       "Operation Description": a["desc"], "Op Effective Date": criado, "Resource Seq": "10",
                       "Resource Code": "CS-CALIB", "Usage": a["hh"], "Creation Date": criado,
                       "Created By": f"{PLANEJADOR.upper()},", "Assigned Units": 1, "Schedule": "Yes",
                       "Active Association Exists": "Y"})
    relatorio_eam(os.path.join(BASES, "activitiesroutings_cscalib.xlsx"), "XXEAM Activity Routing", cab, linhas,
                  [("Resource Code", "CS-CALIB")])


def gerar_asset_routes():
    cab = ["Report Run Date", "Organization Code", "Organization Name", "Asset Group", "Asset Group Description",
           "Asset Number", "Asset Description", "Asset Category", "Owning Department", "Associated Asset Number",
           "Associated Asset Description", "Effectice From Date", "Effectice To Date", "Asset Sequence"]
    linhas = []
    for p in pesos:
        if not p["rota"]:
            continue
        linhas.append({"Report Run Date": EXTRACAO, "Organization Code": "Y1Z",
                       "Organization Name": ORG["Organization Name"], "Asset Group": "Y1ZROUT-GRUPOATIVOROTA",
                       "Asset Group Description": "GRUPO DE ROTAS DE ATIVOS", "Asset Number": p["rota"],
                       "Asset Description": f"ROTA DE CALIBRACAO DOS PESOS DA BALANCA {p['balanca']['tag']}",
                       "Asset Category": "ROUTE.ROUTE", "Owning Department": "PLAN-CALIB",
                       "Associated Asset Number": p["asset"], "Associated Asset Description": f"PESO {p['tag']}",
                       "Effectice From Date": dt.datetime(2026, 11, 18)})
    relatorio_eam(os.path.join(BASES, "asset_routes_cs_calib.xlsx"), "XXEAM Asset Routes", cab, linhas,
                  [("Asset Group", "Y1ZROUT-GRUPOATIVOROTA")])


if __name__ == "__main__":
    os.makedirs(BASES, exist_ok=True)
    gerar_controle()
    gerar_quasar()
    gerar_wos()
    gerar_routings()
    gerar_asset_routes()
    hh_ano = sum(a["hh"] * 364 / a["period"] for a in atividades) + 7 * 52
    print(f"Balanças: {len(balancas)} · pesos: {len(pesos)} · rotas: {len(rotas)} · atividades: {len(atividades) + 1}")
    print(f"Demanda anual estimada: {hh_ano:.1f} HH (capacidade: 35 HH/semana = 1.820 HH/ano)")
