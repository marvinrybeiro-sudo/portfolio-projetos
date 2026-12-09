"""Gera a planilha FICTÍCIA de controle de andaimes usada pelo projeto de cobrança (portfólio público).

Nada aqui é real: pessoas, TAGs, OS, áreas, preços (outra escala), valores e e-mails (domínio exemplo.com) são inventados.
A ESTRUTURA é a da planilha original: mesmas abas, mesmas tabelas do Excel (Financeira_Redução, REPORT_EMAIL, RED,
tb_areaatual), mesmos cabeçalhos (inclusive os espaços no fim de 'DATA DE MONTAGEM ', 'DATA CALCULO ' e 'EMAIL DO ENVIO ')
e cabeçalho na linha 6. Reproduz em pequena escala os problemas do diagnóstico: áreas sem responsável na RED, grafias
'HR NORMAL' x 'HORA NORMAL', TAG repetida e linhas sem análise da coordenação.

Uso (semente fixa):
    python -I gerar_dados_ficticios.py
Grava ../projeto-cobranca-andaimes/dados-locais/PLANILHA FINANCEIRA ANDAIME.xlsx e, a partir dela,
../escopo-kaizen-app-andaimes/layout-planilha-contratada/modelo-planilha-contratada.xlsx (pelo gerar_modelo_contratada.py do projeto).
"""
import datetime as dt
import random
import subprocess
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.worksheet.table import Table, TableStyleInfo

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "projeto-cobranca-andaimes" / "dados-locais" / "PLANILHA FINANCEIRA ANDAIME.xlsx"
rnd = random.Random(20261109)

PRECO = {"HORA NORMAL": 10.00, "HR NORMAL": 10.00, "HORA EXTRA": 14.50, "NOTURNO": 11.20, "NOTURNO EX": 16.80, "RECOBRANÇA": 5.00}
AREAS = [  # DIRETORIA, ÁREA, cadastrada na RED?
    ("REFINARIA", "PRECIPITAÇÃO A", True), ("REFINARIA", "PRECIPITAÇÃO B", True), ("REFINARIA", "DIGESTÃO", True),
    ("REFINARIA", "CALCINAÇÃO MANUTENÇÃO", True), ("REFINARIA", "CLARIFICAÇÃO", True), ("REFINARIA", "UTILIDADES", True),
    ("REFINARIA", "LAGOS", False), ("REFINARIA", "PRECIPITAÇÃO", False),           # sem responsável cadastrado
    ("PORTO", "CC: 0101 - MANUTENÇÃO", True), ("PORTO", "RETROPORTO", True), ("PAE", "ALMOXARIFADO", True),
    ("REFINARIA", "OFICINA CENTRAL", True), ("REDUÇÃO", "ELETRODOS", True),   # só na lista de áreas (layout)
]
SOLICITANTES = ["ANA SOUZA", "BRUNO LIMA", "CARLA MENDES", "DANIEL ROCHA", "EDUARDO SANTOS", "FERNANDA COSTA",
                "GUSTAVO ARANTES", "HELENA DIAS", "LARISSA PINTO", "MURILO TAVARES", "NATALIA FREIRE", "OTAVIO BRAGA"]
TIPOS = ["TORRE", "TORRE", "TORRE", "BANCADA", "PASSARELA", "GUARDA CORPO", "APOIADO", "PAU DE CARGA", "BALANÇO", "SUSPENSO"]
DESCR = ["ANDAIME PARA TROCA DE DUTO", "ANDAIME PARA INSPEÇÃO DE TANQUE", "ANDAIME PARA PINTURA DE ESTRUTURA",
         "ANDAIME PARA REPARO DE VÁLVULA", "ANDAIME PARA LIMPEZA DE CALHA", "ANDAIME PARA TROCA DE LÂMPADAS"]
CAB = ["FECHAMENTO", "N° OS", "TAG", "TIPO DE ANDAIME", "CLASSIFICAÇÃO", "DATA DE MONTAGEM ", "DATA CALCULO ",
       "DATA DE DESMONTAGEM", "DIAS PARA DESMONTAGEM", "VIGÊNCIA", "RECORRÊNCIA", "SOLICITANTE", "STATUS", "DIRETORIA",
       "AREA", "DESCRIÇÃO", "METRAGEM (ml)", "PREÇO (R$/ml)", "VALOR (R$)", "OBSERVAÇÕES", "DATA DE MONTAGEM 2"]
CAB_PRINCIPAL = CAB + ["EMAIL DO ENVIO ", "STATUS COORDENAÇÃO"]
MESES = [dt.datetime(2026, m, 1) for m in (6, 7, 8, 9)]


def responsavel(dire, area):
    i = [a for _, a, _ in AREAS].index(area) + 1
    return "gerente.jr%02d@exemplo.com" % i


def linhas():
    out = []
    # andaimes que ficam montados e voltam como linha nova a cada fechamento (recobrança)
    perm = []
    for i in range(14):
        dire, area, _ = rnd.choice(AREAS)
        perm.append(dict(tag="EQ-%03d-TQ-%02d" % (400 + i, 1 + i % 3), area=area, dire=dire, sol=rnd.choice(SOLICITANTES),
                         tipo=rnd.choice(TIPOS), mont=dt.datetime(2026, 1, 1) + dt.timedelta(days=rnd.randint(0, 120)),
                         ml=round(rnd.uniform(30, 220), 2), desc=rnd.choice(DESCR)))
    perm[1]["tag"] = perm[0]["tag"]                     # TAG repetida (não é chave)
    os_n = 16000
    for fech in MESES:
        calc = fech.replace(day=20) + dt.timedelta(days=rnd.randint(0, 10))
        for p in perm:
            if p["mont"] > fech: continue
            out.append(dict(fech=fech, os="%06d.REF" % os_n, p=p, cl="RECOBRANÇA", mont=p["mont"], calc=calc))
            os_n += 1
        for _ in range(9):                              # montagens novas do mês (grafias misturadas, como na fonte)
            dire, area, _ = rnd.choice(AREAS)
            p = dict(tag="EQ-%03d-PI-%02d" % (500 + os_n % 300, 1 + os_n % 3), area=area, dire=dire,
                     sol=rnd.choice(SOLICITANTES), tipo=rnd.choice(TIPOS), ml=round(rnd.uniform(20, 160), 2), desc=rnd.choice(DESCR))
            cl = rnd.choices(["HORA NORMAL", "HR NORMAL", "HORA EXTRA", "NOTURNO", "NOTURNO EX"], [5, 2, 2, 1, 1])[0]
            mont = fech - dt.timedelta(days=rnd.randint(1, 30))
            out.append(dict(fech=fech, os="%06d.REF" % os_n, p=p, cl=cl, mont=mont, calc=calc))
            os_n += 1
    return out


def valores(l, principal):
    p = l["p"]; preco = PRECO[l["cl"]]
    desm = l["calc"] + dt.timedelta(days=30)
    dias = (desm - l["mont"]).days
    vig = (l["calc"] - l["mont"]).days
    status = "Montado" if l["cl"] == "RECOBRANÇA" or rnd.random() < 0.7 else "DESMONTADO"
    v = [l["fech"], l["os"], p["tag"], p["tipo"], l["cl"], l["mont"], l["calc"], desm, float(dias), float(vig),
         round(vig / 30, 4), p["sol"], status, p["dire"], p["area"], p["desc"], p["ml"], preco, round(p["ml"] * preco, 2),
         "", l["mont"].strftime("%d/%m/%Y")]
    if principal:
        cad = next(c for _, a, c in AREAS if a == p["area"])
        email = responsavel(p["dire"], p["area"]) if cad else ""
        coord = rnd.choices(["ENVIAR", "NAO ENVIAR", ""], [7, 2, 1])[0] if l["fech"] == MESES[2] else ""
        v += [email, coord]
    return v


def escrever_tabela(ws, nome, cab, linhas_, linha_cab=6, col0=2, acima=True):
    if acima:
        ws.cell(4, col0, "Meta de Faturamento:"); ws.cell(5, col0, "Porcentagem atingida %:")
    for j, h in enumerate(cab):
        ws.cell(linha_cab, col0 + j, h)
    for i, v in enumerate(linhas_):
        for j, x in enumerate(v):
            c = ws.cell(linha_cab + 1 + i, col0 + j, x)
            if isinstance(x, dt.datetime): c.number_format = "dd/mm/yyyy"
    fim = ws.cell(linha_cab + max(len(linhas_), 1), col0 + len(cab) - 1).coordinate
    t = Table(displayName=nome, ref="%s:%s" % (ws.cell(linha_cab, col0).coordinate, fim))
    t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True)
    ws.add_table(t)


def main():
    L = linhas()
    wb = Workbook()
    primeira = wb.active; primeira.title = "CONTROLE DE ANDAIME (2)"; primeira.sheet_state = "hidden"
    primeira["A1"] = "Versão antiga da tabela (não recriada no portfólio)."
    for nome in ("Planilha2", "Planilha3"):
        s = wb.create_sheet(nome); s.sheet_state = "hidden"; s["A1"] = "Aba auxiliar (não recriada no portfólio)."
    ws = wb.create_sheet("CONTROLE DE ANDAIME")
    escrever_tabela(ws, "Financeira_Redução", CAB_PRINCIPAL, [valores(l, True) for l in L])
    p4 = wb.create_sheet("Planilha4"); p4["A1"] = "Rascunho (não recriado no portfólio)."
    for nome in ("Planilha1", "REPORT DE JUL- 26"):
        s = wb.create_sheet(nome); s.sheet_state = "hidden"; s["A1"] = "Aba antiga (não recriada no portfólio)."
    ar = wb.create_sheet("AREAS")
    escrever_tabela(ar, "tb_areaatual", ["DIRETORIA", "AREA"], [[d, a] for d, a, _ in AREAS], linha_cab=1, col0=1, acima=False)
    rep = wb.create_sheet("REPORT EMAIL")                # cópia do fechamento de 08/2026 (sem as 2 colunas novas)
    escrever_tabela(rep, "REPORT_EMAIL", CAB, [valores(l, False) for l in L if l["fech"] == MESES[2]])
    le = wb.create_sheet("LISTS EMAILS")
    red = [["AA PAE", "PAE TESTE", "teste.fluxo@exemplo.com", "teste.fluxo@exemplo.com", None, 100]]
    red += [[d, a, responsavel(d, a), "gerente.sr%02d@exemplo.com" % (1 + i // 3), None, i]
            for i, (d, a, c) in enumerate(AREAS, 1) if c]
    escrever_tabela(le, "RED", ["DIRETORIA", "AREA", "E-MAIL GR JR", "E- MAIL GR SR", "GERENTE EXECUTIVO", "ID"], red,
                    linha_cab=1, col0=1, acima=False)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    wb.save(SAIDA)
    import shutil  # cópia na raiz de projeto/ (o original também tinha uma duplicata ali)
    shutil.copyfile(SAIDA, RAIZ / SAIDA.name)
    print("%s: %d linhas na tabela principal, %d na REPORT_EMAIL" % (SAIDA.name, len(L), sum(1 for l in L if l["fech"] == MESES[2])))

    # modelo do layout fixo comunicado à contratada (lê só a aba AREAS da planilha acima)
    pasta = RAIZ / "escopo-kaizen-app-andaimes" / "layout-planilha-contratada"
    subprocess.run([sys.executable, "-I", str(pasta / "gerar_modelo_contratada.py"), str(SAIDA),
                    str(RAIZ / "projeto-cobranca-andaimes" / "ferramentas"), str(pasta / "modelo-planilha-contratada.xlsx")], check=True)


if __name__ == "__main__":
    main()
