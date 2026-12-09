"""Gera as planilhas FICTÍCIAS do Controle de Andaimes (portfólio público).

Nenhum dado real: pessoas, TAGs, WOs, áreas, preços e valores são inventados. A ESTRUTURA é a das planilhas
originais (mesmas abas, mesmas tabelas do Excel, mesmos cabeçalhos e posições), para que os scripts de
qualidade/scripts (replica_v2.py, perfil_andaimes.py, bg_parse.py...) e o modelo proposto funcionem.

Uso (semente fixa, resultado sempre igual):
    python -I gerar_dados_ficticios.py            # grava em ../db_box/
Depois, para regerar os protótipos com estes dados:
    python -I ../qualidade/scripts/replica_v2.py "../db_box/PLANILHA FINANCEIRA ANDAIME REF. 2026.xlsm" \
        "../db_box/PLANILHA FINANCEIRA ANDAIME REDUÇÃO - 2026 - Novembro.xlsm" "../db_box/Base geral de andaime 1.xlsx" \
        ../prototipos/visao-mensal/dados.json
    python -I ../prototipos/visao-mensal/gera_dados.py ; python -I ../prototipos/visao-mensal-b/gera_dados.py

Preços por ml FICTÍCIOS (outra escala que a do contrato real): HORA NORMAL 10,00 · HORA EXTRA 14,50 · NOTURNO 11,20 ·
NOTURNO EX 16,80 · RECOBRANÇA 5,00 · FIXO 4,60. SPOT e HH = valor fechado digitado.
"""
import datetime as dt
import random
from pathlib import Path

from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.workbook.workbook import Workbook as _WB

SAIDA = Path(__file__).resolve().parent.parent / "db_box"
rnd = random.Random(20261208)

PRECO = {"HORA NORMAL": 10.00, "HORA EXTRA": 14.50, "NOTURNO": 11.20, "NOTURNO EX": 16.80, "RECOBRANÇA": 5.00, "FIXO": 4.60}
MESES = [dt.datetime(2026, m, 1) for m in range(1, 12)]          # FECHAMENTO jan a nov/2026 (dia 1)

# comprimentos equivalentes das 40 peças (linha 5): os mesmos rótulos de cabeçalho da planilha original
ROT_PECAS = ['0,5', '0,75', '1', '1,25', '1,5', '1,75', '2', '2,25', '2,5', '2,75', '3', '3,25', '3,5', '3,75', '4', '4,25',
             '4,5', '4,75', '5', '5,25', '5,5', '5,75', '6', '0,52', '0,753', '14', '1,05', '1,55', '1,8', '26', '2,1', '2,4',
             '2,57', '32', 'ESCADA', 'ARCO', 'RODAPÉ', 'PORTILHOLA', 'PRANCHÃO', 'ESCADA PREDIAL']
COMP_PECAS = [0.5, 0.75, 1, 1.25, 1.5, 1.75, 2, 2.25, 2.5, 2.75, 3, 3.25, 3.5, 3.75, 4, 4.25, 4.5, 4.75, 5, 5.25, 5.5, 5.75,
              6, 0.5, 0.75, 1, 1.05, 1.5, 1.8, 2, 2.1, 2.4, 2.5, 3, 6.4, 1.8, 1, 3.25, 1, 11]

# pessoas fictícias (solicitantes) e o de/para fictício NOME -> FUNCAO (área) -> DIRETORIA
DEPARA = [
    ("ANA SOUZA", "PRECIPITAÇÃO", "REFINARIA"), ("BRUNO LIMA", "PRECIPITAÇÃO", "REFINARIA"),
    ("CARLA MENDES", "DIGESTÃO", "REFINARIA"), ("DANIEL ROCHA", "DIGESTÃO", "REFINARIA"),
    ("EDUARDO SANTOS", "CALCINAÇÃO MANUTENÇÃO", "REFINARIA"), ("FERNANDA COSTA", "CALCINAÇÃO OPERAÇÃO", "REFINARIA"),
    ("GUSTAVO ARANTES", "CLARIFICAÇÃO", "REFINARIA"), ("HELENA DIAS", "UTILIDADES", "REFINARIA"),
    ("IGOR MARTINS", "ASSET INTEGRITY", "REFINARIA"), ("IGOR MARTINS ", "UTILIDADES", "REFINARIA"),   # ambíguo de propósito
    ("JULIANA RAMOS", "ALMOXARIFADO", "PAE"), ("KLEBER NUNES", "OFICINA CENTRAL", "PAE"),
    ("LARISSA PINTO", "CC: 0101 - MANUTENÇÃO PORTO", "PORTO"), ("MURILO TAVARES", "PORTO OPERAÇÃO", "PORTO"),
    ("NATALIA FREIRE", "CC: 0101 - MANUTENÇÃO PORTO", "PORTO"), ("OTAVIO BRAGA", "UTILIDADES", "REFINARIA"),
]
SOL_REF = [d[0].strip() for d in DEPARA] + ["PAULA MOURA", "RAFAEL VIEIRA"]          # 2 fora do de/para -> ÁREA crua
AREA_CRUA = {"PAULA MOURA": "PRECIPITAÇÃO", "RAFAEL VIEIRA": "PORTO"}
SOL_RED = [("SABRINA LOPES", "SALA DE CUBAS"), ("TIAGO FARIAS", "ELETRODOS"), ("VANIA CORREIA", "LINGOTAMENTO"),
           ("WAGNER PRADO", "SISTEMA DE FORÇA"), ("YARA CAMPOS", "OFICINA CENTRAL")]
TIPOS_ANDAIME = ["TORRE", "TORRE", "TORRE", "BANCADA", "PASSARELA", "GUARDA CORPO", "BALANÇO", "SUSPENSO"]
ATIVIDADES = ["MONTAGEM DE ANDAIME PARA INSPEÇÃO DE TUBULAÇÃO", "MONTAGEM DE ANDAIME PARA TROCA DE VÁLVULA",
              "MONTAGEM DE ANDAIME PARA PINTURA", "MONTAGEM DE ANDAIME PARA REPARO EM ESTRUTURA",
              "MONTAGEM DE ANDAIME PARA LIMPEZA DE TANQUE", "MONTAGEM DE ANDAIME PARA TROCA DE DUTO"]
SIGLAS = ["TQ", "BB", "PI", "TR", "VL", "FL"]


def tag(i):
    return "EQ-%03d-%s-%02d" % (100 + i, SIGLAS[i % len(SIGLAS)], 1 + i % 3)


def wo():
    return "WO9%07d" % rnd.randint(0, 9_999_999)


def pecas(alvo_ml):
    """Quantidades das 40 peças cuja soma (qtd x comprimento) fica perto de alvo_ml."""
    q = [0] * 40
    while sum(a * b for a, b in zip(q, COMP_PECAS)) < alvo_ml:
        q[rnd.choice([0, 2, 4, 6, 10, 14, 18, 22, 34, 35, 36, 38])] += 1
    return q


def dentro_do_ciclo(fech):
    ini = (fech - dt.timedelta(days=1)).replace(day=21)
    return ini + dt.timedelta(days=rnd.randint(0, 29))


def mime_xlsm(wb):
    """Grava .xlsm válido (pasta habilitada para macro, sem macros): o openpyxl só muda o tipo se houver VBA."""
    wb.__class__ = type("WBxlsm", (_WB,), {"mime_type": property(lambda s: "application/vnd.ms-excel.sheet.macroEnabled.main+xml")})


def tabela(ws, nome, ref):
    t = Table(displayName=nome, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(t)


# ------------------------------------------------------------------ linhas de cobrança (Refinaria e Redução)
def linhas_refinaria():
    out = []
    perm = [(i, "RECOBRANÇA", dt.datetime(2025, rnd.randint(3, 12), rnd.randint(1, 28)), rnd.choice(SOL_REF)) for i in range(0, 9)]
    perm += [(i, "FIXO", dt.datetime(2023, rnd.randint(1, 12), rnd.randint(1, 28)), rnd.choice(SOL_REF)) for i in range(9, 12)]
    novos = 12
    for k, fech in enumerate(MESES):
        for i, cl, ini, sol in perm:                      # permanência: relançada todo mês enquanto montado
            if cl == "RECOBRANÇA" and i == 8 and k > 6: continue      # um andaime desmontado em ago/26
            ml = round(rnd.uniform(40, 180), 2)
            out.append(dict(fech=fech, tag=tag(i), wo=wo(), ts="RECOBRANÇA" if cl == "RECOBRANÇA" else "ANDAIME FIXO",
                            cl=cl, ini=ini, sol=sol, ml=ml, preco=PRECO[cl], q=None))
        for _ in range(5):                                # montagens novas do mês
            cl = rnd.choices(["HR NORMAL", "HORA NORMAL", "HORA EXTRA", "NOTURNO", "NOTURNO EX"], [4, 3, 2, 1, 1])[0]
            sol = rnd.choice(SOL_REF); q = pecas(rnd.uniform(30, 160))
            ml = round(sum(a * b for a, b in zip(q, COMP_PECAS)), 2)
            out.append(dict(fech=fech, tag=tag(novos), wo=wo(), ts="MONTAGEM", cl=cl, ini=dentro_do_ciclo(fech), sol=sol,
                            ml=ml, preco=PRECO[cl.replace("HR ", "HORA ")], q=q))
            novos += 1
    # casos especiais (exercitam as regras do modelo)
    out.append(dict(fech=MESES[0], tag="SPOT 01", wo="N/A", ts="SPOT", cl="SPOT", ini=dt.datetime(2026, 1, 5), sol="ANA SOUZA",
                    ml=round(25000 / PRECO["HORA NORMAL"], 2), preco=PRECO["HORA NORMAL"], valor=25000.0, q=None))
    for m in (3, 7):
        out.append(dict(fech=MESES[m], tag=tag(60 + m), wo=wo(), ts="HH", cl="HH NORMAL AUT", ini=dentro_do_ciclo(MESES[m]),
                        sol="HELENA DIAS", ml=1.0, preco=None, valor=round(rnd.uniform(1500, 4000), 2), q=None))
    out.append(dict(fech=MESES[5], tag=tag(70), wo=wo(), ts="AJUSTE", cl="HORA NORMAL", ini=dentro_do_ciclo(MESES[5]),
                    sol="GUSTAVO ARANTES", ml=22.5, preco=PRECO["HORA NORMAL"], q=None))
    # linha com METRAGEM digitada errada (corrigida pela tabela Correcoes do modelo: C001/C002 em replica_v2.py)
    out.append(dict(fech=MESES[8], tag="EQ-EQ-626-PI-52", wo="WO90012345", ts="AJUSTE", cl="HORA NORMAL",
                    ini=dt.datetime(2026, 9, 1), sol="DANIEL ROCHA", ml=1750.0, preco=PRECO["HORA NORMAL"], valor=17500.0,
                    q=[0] * 40))
    out.append(dict(fech=MESES[10], tag=None, wo="N/A", ts="MONTAGEM", cl="HORA NORMAL", ini=dentro_do_ciclo(MESES[10]),
                    sol="PAULA MOURA", ml=30.0, preco=PRECO["HORA NORMAL"], q=None))      # linha sem TAG
    return out


def linhas_reducao():
    out = []
    perm = [(200 + i, dt.datetime(2025, rnd.randint(6, 12), rnd.randint(1, 28)), SOL_RED[i % len(SOL_RED)]) for i in range(3)]
    n = 210
    for k, fech in enumerate(MESES):
        for i, ini, (sol, area) in perm:
            out.append(dict(fech=fech, tag=tag(i), wo=wo(), ts="RECOBRANÇA", cl="RECOBRANÇA", ini=ini, sol=sol, area=area,
                            ml=round(rnd.uniform(30, 120), 2), preco=PRECO["RECOBRANÇA"], q=None))
        sol, area = rnd.choice(SOL_RED); cl = rnd.choice(["HR NORMAL", "HR EXTRA"]); q = pecas(rnd.uniform(25, 120))
        out.append(dict(fech=fech, tag=tag(n), wo=wo(), ts="MONTAGEM", cl=cl, ini=dentro_do_ciclo(fech), sol=sol, area=area,
                        ml=round(sum(a * b for a, b in zip(q, COMP_PECAS)), 2), preco=PRECO[cl.replace("HR ", "HORA ")], q=q))
        n += 1
    out.append(dict(fech=MESES[9], tag=tag(n), wo=wo(), ts="DESMONTAGEM", cl="HR NORMAL", ini=dentro_do_ciclo(MESES[9]),
                    sol="TIAGO FARIAS", area="ELETRODOS", ml=48.0, preco=PRECO["HORA NORMAL"], q=None))
    return out


def preencher_pecas(L):
    for l in L:
        if l.get("q") is None:
            l["q"] = pecas(l["ml"]) if l["ts"] not in ("SPOT", "HH") else [0] * 40
            if l["ts"] not in ("SPOT", "HH"):
                l["ml"] = round(sum(a * b for a, b in zip(l["q"], COMP_PECAS)), 2)
        if "valor" not in l:
            l["valor"] = round(l["ml"] * l["preco"], 2)


def cabecalho_pecas(ws, col0, rotulos_extra_inicio=()):
    """Linhas 4 (grupo de peça) e 5 (comprimento) acima do cabeçalho, a partir da coluna col0."""
    ws.cell(4, col0, "TUBO LISO"); ws.cell(4, col0 + 23, "TUBO DE ENCAIXE"); ws.cell(4, col0 + 34, "ACESSORIOS LINEARES")
    for j, c in enumerate(COMP_PECAS):
        ws.cell(5, col0 + j, float(c))


def planilha_ref(L):
    wb = Workbook(); mime_xlsm(wb)
    ws0 = wb.active; ws0.title = "RESUMOS"; ws0.sheet_state = "hidden"
    for nome in ["FINANCEIRA FIXO - RECOBRANÇA"]:
        s = wb.create_sheet(nome); s.sheet_state = "hidden"; s["A1"] = "Aba fora do escopo (não recriada no portfólio)."
    ws = wb.create_sheet("FINANCEIRA REFINARIA")
    cab = ["FECHAMENTO", "Tag", "WO", "TIPO DE SERVIÇO", "TIPO DE ANDAIME", "CLASSIFICAÇÃO", "DATA INICIO", "HORA INÍCIO",
           "DATA FIM", "HORA FIM", "SOLICITANTE", "ÁREA", "DESCRIÇÃO DA ATIVIDADE", "METRAGEM (ml)", "PREÇO (R$/ml)",
           "VALOR (R$)"] + ROT_PECAS + ["DIRETORIA", "QUANTIDADE DE TUBOS", "DIAS DE MONTAGEM", "HORAS TOTAIS",
                                        "HORAS ESPECIFICAS"] + ["Coluna%d" % i for i in range(1, 11)]
    for j, h in enumerate(cab):
        ws.cell(6, 2 + j, h)
    cabecalho_pecas(ws, 18)
    area_de = {d[0].strip(): d[1] for d in DEPARA}
    for i, l in enumerate(L):
        r = 7 + i
        area = AREA_CRUA.get(l["sol"]) or area_de.get(l["sol"], "UTILIDADES")
        dire = "PORTO" if "PORTO" in area else "REFINARIA"
        fim = l["ini"] + dt.timedelta(days=rnd.randint(0, 3))
        vals = [l["fech"], l["tag"], l["wo"], l["ts"], rnd.choice(TIPOS_ANDAIME), l["cl"], l["ini"], dt.time(8, 0),
                fim.strftime("%d/%m/%Y"), dt.time(17, 0), l["sol"], area, rnd.choice(ATIVIDADES), l["ml"], l["preco"],
                l["valor"]] + [float(x) for x in l["q"]] + [dire, float(sum(l["q"][:34])), 1.0, None, None]
        for j, v in enumerate(vals):
            c = ws.cell(r, 2 + j, v)
            if isinstance(v, dt.datetime): c.number_format = "dd/mm/yyyy"
            elif isinstance(v, dt.time): c.number_format = "hh:mm"
    tabela(ws, "Financeira_Refinaria", "B6:%s%d" % (get_column_letter(1 + len(cab)), 6 + len(L)))
    lc = wb.create_sheet("LINHAS CONTRATO"); lc.sheet_state = "hidden"
    lc.append(["LINHA", "DESCRIÇÃO", "UNIDADE", "PREÇO (R$) — FICTÍCIO"])
    for k, (d, p) in enumerate([("Montagem/desmontagem — hora normal", 10.0), ("Montagem/desmontagem — hora extra", 14.5),
                                ("Montagem/desmontagem — noturno", 11.2), ("Montagem/desmontagem — noturno extra", 16.8),
                                ("Recobrança (permanência > 30 dias)", 5.0), ("Andaime fixo anterior ao contrato", 4.6)], 1):
        lc.append([k, d, "R$/ml", p])
    vd = wb.create_sheet("VALIDAÇÃO DE DADOS"); vd.sheet_state = "hidden"
    vd.append(["TIPO DE SERVIÇO", "CLASSIFICAÇÃO", "TIPO DE ANDAIME"])
    for a, b, c in zip(["MONTAGEM", "RECOBRANÇA", "ANDAIME FIXO", "AJUSTE", "HH", "HH EMERGÊNCIA"],
                       ["HORA NORMAL", "HORA EXTRA", "NOTURNO", "NOTURNO EX", "RECOBRANÇA", "FIXO", "SPOT", "HH NORMAL AUT"],
                       sorted(set(TIPOS_ANDAIME))):
        vd.append([a, b, c])
    wb.save(SAIDA / "PLANILHA FINANCEIRA ANDAIME REF. 2026.xlsm")


def planilha_red(L):
    wb = Workbook(); mime_xlsm(wb)
    ws = wb.active; ws.title = "FINANCEIRA REDUÇÃO"
    cab = ["FECHAMENTO", "ID PROJETO", "N° OS", "TAG", "WO", "TIPO DE SERVIÇO", "TIPO DE ANDAIME", "CLASSIFICAÇÃO",
           "DATA INICIO", "HORA INÍCIO", "DATA FIM", "HORA FIM", "SOLICITANTE", "ÁREA", "DESCRIÇÃO", "METRAGEM (ml)",
           "PREÇO (R$/ml)", "VALOR (R$)", "Coluna1"] + ROT_PECAS[:-1]      # como no original: 1ª peça = 'Coluna1'
    for j, h in enumerate(cab):
        ws.cell(6, 2 + j, h)
    cabecalho_pecas(ws, 20)
    for i, l in enumerate(L):
        vals = [l["fech"], float(5000 + i), float(1000 + i), l["tag"], l["wo"], l["ts"], rnd.choice(TIPOS_ANDAIME), l["cl"],
                l["ini"], dt.time(8, 0), l["ini"] + dt.timedelta(days=1), dt.time(17, 0), l["sol"], l["area"],
                rnd.choice(ATIVIDADES).capitalize(), l["ml"], l["preco"], l["valor"]] + [float(x) for x in l["q"]]
        for j, v in enumerate(vals):
            c = ws.cell(7 + i, 2 + j, v)
            if isinstance(v, dt.datetime): c.number_format = "dd/mm/yyyy"
            elif isinstance(v, dt.time): c.number_format = "hh:mm"
    tabela(ws, "Financeira_Redução", "B6:%s%d" % (get_column_letter(1 + len(cab)), 6 + len(L)))
    for nome in ["Planilha2", "Planilha1", "FINANCEIRA REDUÇÃO (2)", "CONFERENCIA", "CONFERENCIA01", "--", "LINHAS CONTRATUAIS"]:
        s = wb.create_sheet(nome); s.sheet_state = "hidden"; s["A1"] = "Aba fora do escopo (não recriada no portfólio)."
    wb.save(SAIDA / "PLANILHA FINANCEIRA ANDAIME REDUÇÃO - 2026 - Novembro.xlsm")


def base_geral(ref, red):
    wb = Workbook()
    res = wb.active; res.title = "Resumo"
    res.append(["MAPEAMENTO", "SOLICITANTE", "Soma de VALOR TOTAL"])
    p1 = wb.create_sheet("Planilha1"); p1.sheet_state = "hidden"; p1["A1"] = "Tabelas dinâmicas da BD (não recriadas)."
    bd = wb.create_sheet("BD")
    bd.append(["FECHAMENTO", "DATA BASE", "OS", "OS-DIRETORIA", "SOLICITANTE", "AREA 2", "AREA 2", "C.C", "TAG", "WO",
               "DESCRIÇÃO", "DATA", "HORA INICIO", "HORA FINAL", "DIA SEMANA", "CARACTERISTICAS PRINCIPAIS", "TIPO",
               "QUANT TUBOS", "QUANT ml", "Valor\nR$/ml", "VALOR TOTAL", "DIRETORIA", "MAPEAMENTO"])
    os_n = 1
    area_de = {d[0].strip(): (d[1], d[2]) for d in DEPARA}
    # histórico 2023-2025 (só tendência no modelo): 1 linha por diretoria e tipo a cada trimestre
    for ano in (2023, 2024, 2025):
        for mes in (1, 4, 7, 10):
            f = dt.datetime(ano, mes, 1)
            for dire, area in [("REFINARIA", "PRECIPITAÇÃO"), ("PORTO", "PORTO OPERAÇÃO"), ("REDUÇÃO", "SALA DE CUBAS"),
                               ("PAE", "ALMOXARIFADO"), ("CAPEX", "PROJETO EXPANSÃO")]:
                for tipo, pr in (("HORA NORMAL", 9.2), ("RECOBRANÇA", 4.6)):
                    ml = round(rnd.uniform(200, 900), 2); t = tag(rnd.randint(300, 340))
                    bd.append([f, f, os_n, "%d-%s-%s" % (os_n, dire, t), rnd.choice(SOL_REF), None, area, area, t, wo(),
                               "Montagem de andaime p/ manutenção", f, dt.time(8, 30), dt.time(17, 0), "seg",
                               "MANUTENÇÃO", tipo, round(ml / 2.3, 2), ml, pr, round(ml * pr, 2), dire, None])
                    os_n += 1
    # 2026: cópia das linhas das tabelas cruas (como a BD é montada colando os meses)
    for l, dire_area in [(l, None) for l in ref] + [(l, ("REDUÇÃO", l["area"])) for l in red]:
        area, dire = (dire_area[1], dire_area[0]) if dire_area else (area_de.get(l["sol"], (AREA_CRUA.get(l["sol"], "UTILIDADES"), "REFINARIA")))
        cl = l["cl"].replace("HR ", "HORA ")
        bd.append([l["fech"], l["fech"], os_n, "%d-%s-%s" % (os_n, dire, l["tag"]), l["sol"], None, area, area, l["tag"],
                   l["wo"], "Montagem de andaime", l["ini"], dt.time(8, 0), dt.time(17, 0), "ter", l["ts"], cl,
                   round(l["ml"] / 2.3, 2), l["ml"], l["preco"], l["valor"], dire, None])
        os_n += 1
    for row in bd.iter_rows(min_row=2):
        for c in row:
            if isinstance(c.value, dt.datetime): c.number_format = "dd/mm/yyyy"
    p3 = wb.create_sheet("Planilha3"); p3.sheet_state = "hidden"
    p3["G1"], p3["H1"] = "NOME", "C.C"
    for i, (n, a, _) in enumerate(DEPARA[:10], 2):
        p3.cell(i, 7, n); p3.cell(i, 8, a)
    p2 = wb.create_sheet("Planilha2")
    p2["E5"], p2["F5"], p2["G5"] = "NOME", "FUNCAO", "DIRETORIA"
    for i, (n, a, d) in enumerate(DEPARA, 6):
        p2.cell(i, 5, n); p2.cell(i, 6, a); p2.cell(i, 7, d)
    ini = wb.create_sheet("Iniciativa de desmob - Coord"); ini.sheet_state = "hidden"
    ini.append([c.value for c in bd[1]][:19])
    ce = wb.create_sheet("Analise Custo Evitado"); ce.sheet_state = "hidden"
    ce.append(["OS-DIRETORIA-TAG", "ÚLTIMO TIPO", "ÚLTIMA DATA BASE", "ÚLTIMO VALOR", "DIRETORIA"])
    wb.save(SAIDA / "Base geral de andaime 1.xlsx")


def lists_red():
    wb = Workbook(); ws = wb.active; ws.title = "query (1)"
    ws.append(["DIRETORIA", "AREA", "E-MAIL GR JR", "E- MAIL GR SR", "GERENTE EXECUTIVO", "ID", "Item Type", "Path"])
    areas = sorted({(d[2] if d[2] != "PAE" else "REFINARIA", d[1]) for d in DEPARA}) + [("REDUÇÃO", a) for _, a in SOL_RED]
    for i, (dire, area) in enumerate(areas, 1):
        ws.append([dire, area, "gerente.jr%02d@exemplo.com" % i, "gerente.sr%02d@exemplo.com" % (1 + i // 4), None, i,
                   "Item", "teams/TIMEPLAN/Lists/RED"])
    tabela(ws, "red_lists", "A1:H%d" % (1 + len(areas)))
    wb.save(SAIDA / "lists_red local.xlsx")


if __name__ == "__main__":
    SAIDA.mkdir(exist_ok=True)
    ref, red = linhas_refinaria(), linhas_reducao()
    preencher_pecas(ref); preencher_pecas(red)
    planilha_ref(ref); planilha_red(red); base_geral(ref, red); lists_red()
    print("Refinaria: %d linhas · Redução: %d linhas · gravado em %s" % (len(ref), len(red), SAIDA))
