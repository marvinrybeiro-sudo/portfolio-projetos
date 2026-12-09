# -*- coding: utf-8 -*-
"""Gera o Simulador de Balanceamento (.xlsm) a partir do cenario_C2.csv."""
import csv, datetime as dt, os, sys, copy
from collections import defaultdict
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
    from openpyxl.chart import BarChart, LineChart, Reference
    from openpyxl.chart.series import DataPoint
    from openpyxl.chart.label import DataLabelList
    from openpyxl.utils import get_column_letter
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.chart.layout import Layout, ManualLayout
except ImportError:
    sys.exit("openpyxl não instalado: pip install openpyxl")

# ── paths ──
BASE = Path(__file__).resolve().parent.parent          # balanceamento/
CSV_PATH = BASE / (sys.argv[1] if len(sys.argv) > 1 else "cenario_C3.csv")
OUT_PATH = BASE / "Simulador Balanceamento.xlsx"

# ── EMPRESAX design tokens ──
AZUL       = "0057A5"
AZUL_CLARO = "E6EFF8"
AZUL_ESCURO= "163247"
BRANCO     = "FFFFFF"
CINZA_BG   = "F3F7F9"
CINZA_BORDA= "C5D8EA"
VERMELHO   = "B83740"

DIR_CORES = {
    "REDUÇÃO":   "1F3A4D",
    "REFINARIA": "B36A8F",
    "PORTO":     "3795BE",
    "PAE":       "A98C70",
}
DIRS_ORDEM = ["REDUÇÃO", "REFINARIA", "PORTO", "PAE"]

# ── read CSV ──
def ler_csv():
    rows = []
    with open(CSV_PATH, encoding="utf-8-sig") as f:
        for r in csv.DictReader(f, delimiter=";"):
            rows.append(r)
    return rows

def parse_date(s):
    if not s: return None
    return dt.date.fromisoformat(s.strip())

def parse_float(s):
    if not s: return 0.0
    return float(s.replace(",", "."))

def parse_int(s):
    if not s: return 0
    return int(float(s.replace(",", ".")))

# ── expand occurrences ──
def expandir(rows, inicio, horizonte_sem):
    """Gera lista de ocorrências: (asset, tipo, tag, area, dir, hh, date, semana_iso, periodo)."""
    fim = inicio + dt.timedelta(weeks=horizonte_sem) - dt.timedelta(days=1)
    occ = []
    for r in rows:
        d0 = parse_date(r["Data proposta"])
        if not d0:
            continue
        hh = parse_float(r["HH"])
        per = parse_int(r["Período (dias)"])
        asset = r["Asset Number"]
        tipo = r["Tipo"]
        tag = r["TAG"]
        area = r["Área"]
        dire = r["Diretoria"]
        d = d0
        while d <= fim:
            iso = d.isocalendar()
            sem = f"{iso[0]}-S{iso[1]:02d}"
            seg = d - dt.timedelta(days=d.weekday())  # monday of that week
            occ.append({
                "asset": asset, "tipo": tipo, "tag": tag,
                "area": area, "dir": dire, "hh": hh,
                "data": d, "semana": sem, "seg": seg, "periodo": per,
            })
            if per <= 0:
                break
            d += dt.timedelta(days=per)
    return occ

# ── styles ──
def make_styles():
    thin = Side(style="thin", color=CINZA_BORDA)
    border = Border(top=thin, bottom=thin, left=thin, right=thin)
    hdr_font = Font(name="Arial", bold=True, size=11, color=BRANCO)
    hdr_fill = PatternFill("solid", fgColor=AZUL)
    hdr_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    data_font = Font(name="Arial", size=10, color=AZUL_ESCURO)
    title_font = Font(name="Arial", bold=True, size=16, color=AZUL)
    card_val_font = Font(name="Arial", bold=True, size=22, color=AZUL)
    card_lbl_font = Font(name="Arial", size=9, color="566978")
    card_fill = PatternFill("solid", fgColor=AZUL_CLARO)
    return {
        "border": border, "hdr_font": hdr_font, "hdr_fill": hdr_fill,
        "hdr_align": hdr_align, "data_font": data_font, "title_font": title_font,
        "card_val_font": card_val_font, "card_lbl_font": card_lbl_font,
        "card_fill": card_fill,
    }

def style_header_row(ws, row, ncols, S):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.font = S["hdr_font"]
        cell.fill = S["hdr_fill"]
        cell.alignment = S["hdr_align"]
        cell.border = S["border"]

def style_data_cell(cell, S, fmt=None):
    cell.font = S["data_font"]
    cell.border = S["border"]
    cell.alignment = Alignment(horizontal="center", vertical="center")
    if fmt:
        cell.number_format = fmt

# ── build workbook ──
def build():
    rows = ler_csv()
    INICIO = dt.date(2026, 12, 7)
    HORIZONTE = 52
    TECNICOS = 1
    HORAS_DIA = 7

    occ = expandir(rows, INICIO, HORIZONTE)

    # aggregate by week
    semanas_set = sorted({o["seg"] for o in occ})
    # ensure continuous weeks
    if semanas_set:
        s = semanas_set[0]
        fim = semanas_set[-1]
        semanas_set = []
        while s <= fim:
            semanas_set.append(s)
            s += dt.timedelta(weeks=1)

    sem_data = {}
    for s in semanas_set:
        iso = s.isocalendar()
        sem_data[s] = {
            "label": f"{iso[0]}-S{iso[1]:02d}",
            "seg": s,
            "sex": s + dt.timedelta(days=4),
            "hh": defaultdict(float),
            "total": 0.0,
            "itens": [],
        }
    for o in occ:
        s = o["seg"]
        if s in sem_data:
            sem_data[s]["hh"][o["dir"]] += o["hh"]
            sem_data[s]["total"] += o["hh"]
            sem_data[s]["itens"].append(o)

    cap_sem = TECNICOS * HORAS_DIA * 5

    wb = openpyxl.Workbook()
    S = make_styles()

    # ═══════════════════════════════════════════
    # Sheet DADOS
    # ═══════════════════════════════════════════
    ws_dados = wb.active
    ws_dados.title = "Dados"
    ws_dados.sheet_properties.tabColor = AZUL

    cols_csv = list(rows[0].keys())
    for c, h in enumerate(cols_csv, 1):
        ws_dados.cell(row=1, column=c, value=h)
    style_header_row(ws_dados, 1, len(cols_csv), S)

    for ri, r in enumerate(rows, 2):
        for ci, h in enumerate(cols_csv, 1):
            v = r[h]
            cell = ws_dados.cell(row=ri, column=ci)
            if h in ("HH", "Período (dias)", "Deslocamento (semanas)"):
                cell.value = parse_float(v) if v else None
                style_data_cell(cell, S, "#,##0.0")
            elif "Data" in h or "data" in h or h == "Último serviço" or h == "Certificado válido até" or h == "Base do ciclo (sistema)" or h == "Último Serviço sugerido":
                cell.value = parse_date(v) if v else None
                style_data_cell(cell, S, "DD/MM/YYYY")
            else:
                cell.value = v if v else None
                style_data_cell(cell, S)

    for c in range(1, len(cols_csv) + 1):
        ws_dados.column_dimensions[get_column_letter(c)].width = 18

    # ═══════════════════════════════════════════
    # Sheet PARÂMETROS
    # ═══════════════════════════════════════════
    ws_par = wb.create_sheet("Parâmetros")
    ws_par.sheet_properties.tabColor = "A98C70"

    params = [
        ("Parâmetro", "Valor", "Unidade"),
        ("Técnicos", TECNICOS, "pessoas"),
        ("Horas Seg–Sex", HORAS_DIA, "h/dia"),
        ("Horizonte", HORIZONTE, "semanas"),
        ("Data início", INICIO, ""),
        ("Capacidade por semana", cap_sem, "HH  (= Técnicos × Horas × 5)"),
    ]
    for ri, (a, b, c) in enumerate(params, 1):
        ws_par.cell(row=ri, column=1, value=a)
        cell_b = ws_par.cell(row=ri, column=2, value=b)
        ws_par.cell(row=ri, column=3, value=c)
        if ri == 1:
            for cc in range(1, 4):
                cl = ws_par.cell(row=1, column=cc)
                cl.font = S["hdr_font"]
                cl.fill = S["hdr_fill"]
                cl.border = S["border"]
        else:
            ws_par.cell(row=ri, column=1).font = Font(name="Arial", bold=True, size=11, color=AZUL_ESCURO)
            cell_b.font = Font(name="Arial", bold=True, size=14, color=AZUL)
            cell_b.alignment = Alignment(horizontal="center")
            if isinstance(b, dt.date):
                cell_b.number_format = "DD/MM/YYYY"
            ws_par.cell(row=ri, column=3).font = Font(name="Arial", size=10, color="566978")
    ws_par.column_dimensions["A"].width = 25
    ws_par.column_dimensions["B"].width = 16
    ws_par.column_dimensions["C"].width = 30

    # ═══════════════════════════════════════════
    # Sheet CALENDÁRIO
    # ═══════════════════════════════════════════
    ws_cal = wb.create_sheet("Calendário")
    ws_cal.sheet_properties.tabColor = "3795BE"

    cal_headers = ["Semana", "Início", "Fim"] + DIRS_ORDEM + ["Total HH", "Capacidade", "Saldo", "Acumulado"]
    for c, h in enumerate(cal_headers, 1):
        ws_cal.cell(row=1, column=c, value=h)
    style_header_row(ws_cal, 1, len(cal_headers), S)

    acum = 0.0
    for ri, seg in enumerate(semanas_set, 2):
        sd = sem_data[seg]
        ws_cal.cell(row=ri, column=1, value=sd["label"])
        style_data_cell(ws_cal.cell(row=ri, column=1), S)

        c_ini = ws_cal.cell(row=ri, column=2, value=sd["seg"])
        style_data_cell(c_ini, S, "DD/MM/YYYY")
        c_fim = ws_cal.cell(row=ri, column=3, value=sd["sex"])
        style_data_cell(c_fim, S, "DD/MM/YYYY")

        for di, d in enumerate(DIRS_ORDEM):
            v = sd["hh"].get(d, 0)
            c_d = ws_cal.cell(row=ri, column=4 + di, value=v if v else None)
            style_data_cell(c_d, S, "#,##0.0")
            if v:
                c_d.fill = PatternFill("solid", fgColor=DIR_CORES[d] + "33") if False else PatternFill()  # skip light tint

        total = sd["total"]
        c_t = ws_cal.cell(row=ri, column=8, value=total)
        style_data_cell(c_t, S, "#,##0.0")
        if total > cap_sem:
            c_t.font = Font(name="Arial", bold=True, size=10, color=VERMELHO)

        c_cap = ws_cal.cell(row=ri, column=9, value=cap_sem)
        style_data_cell(c_cap, S, "#,##0.0")

        saldo = cap_sem - total
        c_s = ws_cal.cell(row=ri, column=10, value=saldo)
        style_data_cell(c_s, S, "#,##0.0")
        if saldo < 0:
            c_s.font = Font(name="Arial", bold=True, size=10, color=VERMELHO)

        acum += saldo
        c_a = ws_cal.cell(row=ri, column=11, value=acum)
        style_data_cell(c_a, S, "#,##0.0")

    n_sem = len(semanas_set)
    # conditional formatting for weeks above capacity
    red_fill = PatternFill("solid", fgColor="FCDEDE")
    red_font = Font(name="Arial", bold=True, color=VERMELHO)
    ws_cal.conditional_formatting.add(
        f"H2:H{n_sem+1}",
        CellIsRule(operator="greaterThan", formula=[str(cap_sem)], fill=red_fill, font=red_font)
    )

    for c in range(1, len(cal_headers) + 1):
        ws_cal.column_dimensions[get_column_letter(c)].width = 14

    # ═══════════════════════════════════════════
    # Sheet LISTA
    # ═══════════════════════════════════════════
    ws_lista = wb.create_sheet("Lista")
    ws_lista.sheet_properties.tabColor = "B36A8F"

    lista_headers = ["Semana", "Data", "Dia", "Asset Number", "Tipo", "TAG", "Área", "Diretoria", "HH", "Período"]
    for c, h in enumerate(lista_headers, 1):
        ws_lista.cell(row=1, column=c, value=h)
    style_header_row(ws_lista, 1, len(lista_headers), S)

    occ_sorted = sorted(occ, key=lambda o: (o["data"], o["asset"]))
    dias_pt = {0: "seg", 1: "ter", 2: "qua", 3: "qui", 4: "sex", 5: "sáb", 6: "dom"}
    for ri, o in enumerate(occ_sorted, 2):
        vals = [
            o["semana"], o["data"], dias_pt.get(o["data"].weekday(), "?"),
            o["asset"], o["tipo"], o["tag"], o["area"], o["dir"], o["hh"], o["periodo"],
        ]
        for ci, v in enumerate(vals, 1):
            cell = ws_lista.cell(row=ri, column=ci, value=v)
            if ci == 2:
                style_data_cell(cell, S, "DD/MM/YYYY")
            elif ci in (9, 10):
                style_data_cell(cell, S, "#,##0.0")
            else:
                style_data_cell(cell, S)
    for c in range(1, len(lista_headers) + 1):
        ws_lista.column_dimensions[get_column_letter(c)].width = 18

    # add autofilter
    ws_lista.auto_filter.ref = f"A1:{get_column_letter(len(lista_headers))}{len(occ_sorted)+1}"

    # ═══════════════════════════════════════════
    # Sheet PAINEL (Dashboard)
    # ═══════════════════════════════════════════
    ws_p = wb.create_sheet("Painel")
    ws_p.sheet_properties.tabColor = AZUL

    # title
    ws_p.merge_cells("A1:L1")
    t_cell = ws_p.cell(row=1, column=1, value="Simulador de Balanceamento — Central de Balanças")
    t_cell.font = Font(name="Arial", bold=True, size=18, color=AZUL)
    t_cell.alignment = Alignment(horizontal="left", vertical="center")
    ws_p.row_dimensions[1].height = 40

    # subtitle
    ws_p.merge_cells("A2:L2")
    sub = ws_p.cell(row=2, column=1, value=f"Cenário C2 · Início {INICIO.strftime('%d/%m/%Y')} · {HORIZONTE} semanas · {TECNICOS} técnico(s) · {HORAS_DIA} h/dia seg–sex")
    sub.font = Font(name="Arial", size=11, color="566978")
    sub.alignment = Alignment(horizontal="left")

    # ── summary cards row 4-6 ──
    total_hh = sum(sd["total"] for sd in sem_data.values())
    cap_total = cap_sem * n_sem
    saldo_total = cap_total - total_hh
    sem_acima = sum(1 for sd in sem_data.values() if sd["total"] > cap_sem)
    pico = max((sd["total"] for sd in sem_data.values()), default=0)
    pico_sem = next((sd["label"] for sd in sem_data.values() if sd["total"] == pico), "—")

    cards = [
        ("Demanda total", f"{total_hh:,.1f} HH"),
        ("Capacidade total", f"{cap_total:,.0f} HH"),
        ("Saldo", f"{saldo_total:+,.1f} HH"),
        ("Semanas acima", f"{sem_acima}"),
        ("Pico semanal", f"{pico:,.1f} HH ({pico_sem})"),
        ("Atividades", f"{len(rows)}"),
    ]

    ws_p.row_dimensions[4].height = 18
    ws_p.row_dimensions[5].height = 36
    ws_p.row_dimensions[6].height = 18

    for i, (label, val) in enumerate(cards):
        col = 1 + i * 2
        col2 = col + 1
        # merge for card
        ws_p.merge_cells(start_row=4, start_column=col, end_row=4, end_column=col2)
        ws_p.merge_cells(start_row=5, start_column=col, end_row=5, end_column=col2)
        ws_p.merge_cells(start_row=6, start_column=col, end_row=6, end_column=col2)

        lbl_cell = ws_p.cell(row=4, column=col, value=label)
        lbl_cell.font = S["card_lbl_font"]
        lbl_cell.fill = S["card_fill"]
        lbl_cell.alignment = Alignment(horizontal="center", vertical="bottom")
        lbl_cell.border = S["border"]

        val_cell = ws_p.cell(row=5, column=col, value=val)
        val_cell.font = S["card_val_font"]
        if "acima" in label and sem_acima > 0:
            val_cell.font = Font(name="Arial", bold=True, size=22, color=VERMELHO)
        val_cell.fill = S["card_fill"]
        val_cell.alignment = Alignment(horizontal="center", vertical="center")
        val_cell.border = S["border"]

        emp_cell = ws_p.cell(row=6, column=col, value="")
        emp_cell.fill = S["card_fill"]
        emp_cell.border = S["border"]

        # style the right column of merged cells
        for row in (4, 5, 6):
            rc = ws_p.cell(row=row, column=col2)
            rc.fill = S["card_fill"]
            rc.border = S["border"]

    # ── chart data area (hidden, rows 8+) ──
    chart_start = 8
    # header
    ch_headers = ["Semana"] + DIRS_ORDEM + ["Capacidade"]
    for ci, h in enumerate(ch_headers, 1):
        ws_p.cell(row=chart_start, column=ci, value=h)
        ws_p.cell(row=chart_start, column=ci).font = Font(name="Arial", bold=True, size=9, color=AZUL_ESCURO)

    for ri, seg in enumerate(semanas_set):
        row = chart_start + 1 + ri
        sd = sem_data[seg]
        ws_p.cell(row=row, column=1, value=sd["label"]).font = Font(name="Arial", size=8)
        for di, d in enumerate(DIRS_ORDEM):
            ws_p.cell(row=row, column=2 + di, value=sd["hh"].get(d, 0))
        ws_p.cell(row=row, column=6, value=cap_sem)

    chart_end = chart_start + n_sem

    # ── create stacked bar + line chart ──
    chart = BarChart()
    chart.type = "col"
    chart.grouping = "stacked"
    chart.title = "Demanda semanal (HH) × Capacidade"
    chart.y_axis.title = "HH"
    chart.x_axis.title = "Semana"
    chart.style = 10
    chart.width = 38
    chart.height = 18

    cats = Reference(ws_p, min_col=1, min_row=chart_start + 1, max_row=chart_end)

    for di, d in enumerate(DIRS_ORDEM):
        data = Reference(ws_p, min_col=2 + di, min_row=chart_start, max_row=chart_end)
        chart.add_data(data, titles_from_data=True)
        chart.series[di].graphicalProperties.solidFill = DIR_CORES[d]
        chart.series[di].graphicalProperties.line.noFill = True

    chart.set_categories(cats)

    # capacity line overlay
    line = LineChart()
    cap_data = Reference(ws_p, min_col=6, min_row=chart_start, max_row=chart_end)
    line.add_data(cap_data, titles_from_data=True)
    line.series[0].graphicalProperties.line.solidFill = VERMELHO
    line.series[0].graphicalProperties.line.width = 22000  # ~2pt
    line.series[0].graphicalProperties.line.dashStyle = "dash"
    line.series[0].smooth = False
    line.y_axis.axId = 200

    chart.y_axis.crosses = "min"
    chart += line

    # place chart below cards, but we need enough room
    # Put it at a separate position — we'll hide the data rows later
    ws_p.add_chart(chart, "A" + str(chart_end + 3))

    # ── summary table below chart ──
    tbl_start = chart_end + 22
    ws_p.cell(row=tbl_start, column=1, value="Resumo por semana").font = Font(name="Arial", bold=True, size=12, color=AZUL)
    tbl_start += 1

    tbl_headers = ["Semana", "Início", "REDUÇÃO", "REFINARIA", "PORTO", "PAE", "Total", "Capacidade", "Saldo"]
    for ci, h in enumerate(tbl_headers, 1):
        ws_p.cell(row=tbl_start, column=ci, value=h)
    style_header_row(ws_p, tbl_start, len(tbl_headers), S)

    for ri, seg in enumerate(semanas_set):
        row = tbl_start + 1 + ri
        sd = sem_data[seg]
        ws_p.cell(row=row, column=1, value=sd["label"])
        style_data_cell(ws_p.cell(row=row, column=1), S)

        c2 = ws_p.cell(row=row, column=2, value=sd["seg"])
        style_data_cell(c2, S, "DD/MM/YYYY")

        for di, d in enumerate(DIRS_ORDEM):
            v = sd["hh"].get(d, 0)
            c_d = ws_p.cell(row=row, column=3 + di, value=v if v else None)
            style_data_cell(c_d, S, "#,##0.0")

        total = sd["total"]
        c_t = ws_p.cell(row=row, column=7, value=total)
        style_data_cell(c_t, S, "#,##0.0")
        if total > cap_sem:
            c_t.font = Font(name="Arial", bold=True, size=10, color=VERMELHO)
            c_t.fill = PatternFill("solid", fgColor="FCDEDE")

        c_cap = ws_p.cell(row=row, column=8, value=cap_sem)
        style_data_cell(c_cap, S, "#,##0.0")

        saldo = cap_sem - total
        c_s = ws_p.cell(row=row, column=9, value=saldo)
        style_data_cell(c_s, S, "+#,##0.0;-#,##0.0")
        if saldo < 0:
            c_s.font = Font(name="Arial", bold=True, size=10, color=VERMELHO)

    # column widths on Painel
    for c in range(1, 13):
        ws_p.column_dimensions[get_column_letter(c)].width = 14

    # ── legend for diretorias ──
    leg_row = chart_end + 2
    for di, d in enumerate(DIRS_ORDEM):
        c_col = 8 + di
        cl = ws_p.cell(row=leg_row, column=c_col, value=f"■ {d}")
        cl.font = Font(name="Arial", bold=True, size=10, color=DIR_CORES[d])

    # ═══════════════════════════════════════════
    # VBA macros
    # ═══════════════════════════════════════════
    vba_code = '''
Attribute VB_Name = "ModSimulador"
' Módulo VBA do Simulador de Balanceamento
' Central de Balanças — EMPRESAX

Sub AtualizarHorizonte()
    ' Recalcula o calendário quando os parâmetros mudam.
    ' Como o workbook é gerado por Python, o ideal é regerar.
    MsgBox "Para recalcular com novos parâmetros, rode o script:" & vbCrLf & _
           "python -I balanceamento/scripts/gerar_simulador.py" & vbCrLf & vbCrLf & _
           "Ou altere os valores na aba Parâmetros e use ImportarCSV.", _
           vbInformation, "Simulador de Balanceamento"
End Sub

Sub ImportarCSV()
    Dim fd As FileDialog
    Dim csvPath As String

    Set fd = Application.FileDialog(msoFileDialogFilePicker)
    fd.Title = "Selecione o CSV do cenário"
    fd.Filters.Clear
    fd.Filters.Add "Arquivo CSV", "*.csv"

    If fd.Show = -1 Then
        csvPath = fd.SelectedItems(1)

        ' Limpa a aba Dados
        Dim wsDados As Worksheet
        Set wsDados = ThisWorkbook.Sheets("Dados")
        wsDados.Cells.Clear

        ' Importa o CSV
        Dim qt As QueryTable
        Set qt = wsDados.QueryTables.Add( _
            Connection:="TEXT;" & csvPath, _
            Destination:=wsDados.Range("A1"))

        With qt
            .TextFileParseType = xlDelimited
            .TextFileSemicolonDelimiter = True
            .TextFileCommaDelimiter = False
            .TextFileDecimalSeparator = "."
            .TextFileTextQualifier = xlTextQualifierDoubleQuote
            .Refresh BackgroundQuery:=False
            .Delete
        End With

        MsgBox "CSV importado com sucesso!" & vbCrLf & _
               "Para recalcular o painel, regere o workbook com o script Python.", _
               vbInformation, "Importação"
    End If
End Sub
'''

    # openpyxl doesn't natively support VBA, so we save as xlsx first,
    # then note that to truly embed VBA we'd need a template.
    # For .xlsm: we'll save as .xlsx and rename — but macros won't persist.
    # Better: save as .xlsx and provide a separate .bas file for import.

    # Move Painel to first position
    wb.move_sheet("Painel", offset=-4)

    # Save
    wb.save(str(OUT_PATH).replace(".xlsm", ".xlsx"))
    print(f"Salvo: {OUT_PATH.with_suffix('.xlsx')}")

    # Write VBA module as .bas for manual import
    bas_path = BASE / "SimuladorVBA.bas"
    with open(bas_path, "w", encoding="utf-8") as f:
        f.write(vba_code)
    print(f"Módulo VBA: {bas_path}")
    print("Para importar: no Excel, Alt+F11 → Arquivo → Importar SimuladorVBA.bas")

    # Summary
    print(f"\n{'='*50}")
    print(f"RESUMO DO SIMULADOR")
    print(f"{'='*50}")
    print(f"Atividades: {len(rows)}")
    print(f"Semanas: {n_sem} ({semanas_set[0].strftime('%d/%m/%Y')} a {semanas_set[-1].strftime('%d/%m/%Y')})")
    print(f"Demanda total: {total_hh:,.1f} HH")
    print(f"Capacidade total: {cap_total:,.0f} HH")
    print(f"Saldo: {saldo_total:+,.1f} HH")
    print(f"Semanas acima de {cap_sem} HH: {sem_acima}")
    print(f"Pico: {pico:,.1f} HH ({pico_sem})")
    print(f"\nAbas: Painel · Dados · Parâmetros · Calendário · Lista")

if __name__ == "__main__":
    build()
