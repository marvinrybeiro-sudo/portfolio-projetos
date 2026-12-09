"""Confere a cópia do simulador: lê o arquivo salvo e o CSV exportado do Excel recalculado e compara com o CSV da proposta.
Uso: confere_xl.py <xlsx> <saida.csv> <proposta.csv>"""
import sys, os, re, csv, zipfile, datetime as dt, collections as C
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import xl

ORIG = r'C:\Users\usuario\Downloads\CentralBalancas\Simulador HH - Calendário ISO.xlsx'
ARQ, SAI, PROP = sys.argv[1:4]
td = dt.timedelta


def pacote(p):
    z = zipfile.ZipFile(p)
    w = xl.WB(p)
    info = {}
    for nome, part in w.sheets.items():
        t = z.read(part).decode('utf8')
        info[nome] = dict(CF=t.count('<conditionalFormatting') + t.count('<x14:conditionalFormatting '), regras=t.count('<cfRule') + t.count('<x14:cfRule'), DV=t.count('<dataValidation '), merge=t.count('<mergeCell '), REF=t.count('#REF!'), erros=len(re.findall(r't="e"', t)), filtro=t.count('<autoFilter'), desenho=t.count('<drawing '), tabelas=t.count('<tablePart '))
    partes = C.Counter()
    for n in z.namelist():
        for k in ('charts/chart', 'drawings/drawing', 'tables/table', 'queryTables', 'connections', 'model/item', 'customXml/item', 'metadata', 'printerSettings'):
            if k in n and '_rels' not in n and 'Props' not in n:
                partes[k] += 1
    return z, info, partes


z0, i0, p0 = pacote(ORIG)
z1, i1, p1 = pacote(ARQ)
print('Partes antes ', dict(p0))
print('Partes depois', dict(p1))
print('Por aba (antes -> depois):')
for n in i1:
    a = i0.get(n)
    print(' ', n, a if a == i1[n] else f'{a} -> {i1[n]}')
print('Modelo de dados igual byte a byte:', z0.read('xl/model/item.data') == z1.read('xl/model/item.data'), 'tam', z0.getinfo('xl/model/item.data').file_size, z1.getinfo('xl/model/item.data').file_size)
g0 = re.findall(r'<c:f>(.*?)</c:f>', z0.read('xl/charts/chart1.xml').decode())
g1 = [x for n in z1.namelist() if 'charts/chart' in n and '_rels' not in n for x in re.findall(r'<c:f>(.*?)</c:f>', z1.read(n).decode())]
print('Séries do gráfico iguais:', g0 == g1, g1[:3])
print('#REF! em gráficos/nomes:', sum(z1.read(n).decode('utf8', 'replace').count('#REF!') for n in z1.namelist() if n.endswith('.xml') and ('chart' in n or n == 'xl/workbook.xml')))
wbx = z1.read('xl/workbook.xml').decode()
print('calcPr', re.search(r'<calcPr[^>]*>', wbx).group())
# abas originais continuam na mesma ordem
print('Abas', list(xl.WB(ARQ).sheets))
# --- valores
L = {l['Asset Number']: l for l in csv.DictReader(open(PROP, encoding='utf-8-sig'), delimiter=';')}
D = dt.date.fromisoformat
INI = D('2026-12-07')
FIM = INI + td(days=365)
cal = C.Counter()
for l in L.values():
    x = D(l['Data proposta'])
    while x <= FIM:
        y, w, _ = x.isocalendar()
        cal[f'{y}-S{w:02d}'] += float(l['HH'])
        x += td(days=int(l['Período (dias)']))
# semana ISO a partir das operações (campo + relatório) por dia
cal = C.Counter()
for l in L.values():
    x = D(l['Data proposta'])
    while x <= FIM:
        h = float(l['HH'])
        ops = [(x, min(h, 7))]
        if h > 7:
            ops.append((x + (D(l['Data do relatório (op. 2)']) - D(l['Data proposta'])), h - 7))
        for y, hh in ops:
            if y <= FIM:
                yy, w, _ = y.isocalendar()
                cal[f'{yy}-S{w:02d}'] += hh
        x += td(days=int(l['Período (dias)']))
num = lambda s: float(s.replace(',', '.'))
ser = lambda s: dt.date(1899, 12, 30) + td(days=int(num(s)))
res = {}
diaxl = {}
ativ = {}
par = None
for lin in open(SAI, encoding='utf-8-sig'):
    c = lin.rstrip('\r\n').split(';')
    if c[0] == 'R' and c[3] != '':
        res[c[1]] = (ser(c[2]), num(c[3]), num(c[4]), c[5])
    elif c[0] == 'A':
        ativ[c[1]] = c
    elif c[0] == 'P':
        par = c
    elif c[0] == 'D':
        diaxl[ser(c[1])] = num(c[2]) if c[2] else 0.0
print('Semanas no Resumo', len(res), 'soma', sum(v[1] for v in res.values()), '| Python (366 dias)', sum(cal.values()))
dif = [(k, v[1], cal.get(k, 0)) for k, v in res.items() if abs(v[1] - cal.get(k, 0)) > 1e-9]
falt = [k for k in cal if k not in res]
print('Semanas divergentes Excel x Python', dif, 'faltando', falt)
print('Capacidade na Resumo', set(v[2] for v in res.values()), 'status', C.Counter(v[3] for v in res.values()), 'pico', max(v[1] for v in res.values()))
print('Parâmetros', par[1:])
er = []
vals = C.Counter()
for n, c in ativ.items():
    l = L[n]
    if ser(c[2]) != D(l['Data proposta']):
        er.append(('K', n, c[2]))
    if ser(c[3]) != D(l['Data proposta']):
        er.append(('V', n, c[3]))
    vals[c[4]] += 1
    if l['Atende dia ideal'] != c[5]:
        er.append(('AA', n, c[5], l['Atende dia ideal']))
    if l['Certificado válido até']:
        if c[6] == '' or ser(c[6]) != D(l['Certificado válido até']):
            er.append(('AB', n, c[6], l['Certificado válido até']))
    vals['L=' + c[7]] += 1
    if c[7].lower().replace('á', 'á') != l['Dia proposto']:
        er.append(('L', n, c[7], l['Dia proposto']))
print('Atividades', len(ativ), 'checagem', dict(vals))
print('Divergências linha a linha', er)

# HH por dia (coluna Z do Calendário HH) x Python (14 HH = 7 + 7)
dp = C.Counter()
for l in L.values():
    x = D(l['Data proposta'])
    while x <= FIM:
        h = float(l['HH'])
        if h > 7:
            dp[x] += 7
            dp[x + (D(l['Data do relatório (op. 2)']) - D(l['Data proposta']))] += h - 7
        else:
            dp[x] += h
        x += td(days=int(l['Período (dias)']))
dd = [(str(k), v, dp.get(k, 0)) for k, v in diaxl.items() if abs(v - dp.get(k, 0)) > 1e-9]
print('Dias no calendário', len(diaxl), 'soma', sum(diaxl.values()), '| divergências Excel x Python por dia', dd[:5], len(dd), '| maior dia', max(diaxl.values()), '| dias acima de 7', sum(1 for v in diaxl.values() if v > 7))
