"""Gera a CÓPIA da planilha de controle com 2 colunas novas no fim da tabela tb_atividades (aba ATIVIDADES):
'Base do ciclo (sistema)' e 'Data proposta (v5)'. Edição direta do XML: só sheet5, table4 e sharedStrings mudam; o resto do pacote é copiado byte a byte.
Uso: ctrl_base.py <controle.xlsx> <proposta.csv> <saida.xlsx>"""
import sys, zipfile, re, csv, datetime as dt
sys.stdout.reconfigure(encoding='utf-8')
SRC, PROP, OUT = sys.argv[1:4]
L = {l['Asset Number']: l for l in csv.DictReader(open(PROP, encoding='utf-8-sig'), delimiter=';')}
serial = lambda s: (dt.date.fromisoformat(s) - dt.date(1899, 12, 30)).days
zi = zipfile.ZipFile(SRC)
SHEET, TABLE, SST = 'xl/worksheets/sheet5.xml', 'xl/tables/table4.xml', 'xl/sharedStrings.xml'
sh = zi.read(SHEET).decode('utf-8')
tb = zi.read(TABLE).decode('utf-8')
ss = zi.read(SST).decode('utf-8')
n_ss = int(re.search(r'uniqueCount="(\d+)"', ss).group(1))
cnt = int(re.search(r' count="(\d+)"', ss).group(1))
H1, H2 = 'Base do ciclo (sistema)', 'Data proposta (v5)'
ss = ss.replace('</sst>', f'<si><t>{H1}</t></si><si><t>{H2}</t></si></sst>')
ss = re.sub(r'uniqueCount="\d+"', f'uniqueCount="{n_ss + 2}"', ss, 1)
ss = re.sub(r' count="\d+"', f' count="{cnt + 2}"', ss, 1)
# strings de Asset Number por índice
sis = re.findall(r'<si>(.*?)</si>', ss, re.S)
txt = lambda i: re.sub(r'<[^>]+>', '', sis[i])
feitos = []


def linha(m):
    r = int(m.group(1))
    corpo = m.group(0)
    if r == 1:
        add = f'<c r="M1" t="s"><v>{n_ss}</v></c><c r="N1" t="s"><v>{n_ss + 1}</v></c>'
    else:
        a = re.search(rf'<c r="A{r}"[^>]*t="s"[^>]*><v>(\d+)</v>', corpo)
        n = txt(int(a.group(1))).strip()
        st = re.search(rf'<c r="J{r}" s="(\d+)"', corpo).group(1)
        l = L[n]
        base = serial(l['Base do ciclo (sistema)'])
        prop = serial(l['Data proposta'])
        add = f'<c r="M{r}" s="{st}"><v>{base}</v></c><c r="N{r}" s="{st}"><v>{prop}</v></c>'
        feitos.append(n)
    corpo = corpo.replace('spans="1:12"', 'spans="1:14"', 1)
    return corpo[:-6] + add + '</row>'


sh2 = re.sub(r'<row r="(\d+)"[^>]*>.*?</row>', linha, sh, flags=re.S)
sh2 = sh2.replace('<dimension ref="A1:L96"/>', '<dimension ref="A1:N96"/>')
sh2 = sh2.replace('<col min="11" max="11" width="9.33203125" bestFit="1" customWidth="1"/></cols>', '<col min="11" max="11" width="9.33203125" bestFit="1" customWidth="1"/><col min="13" max="14" width="24.5546875" customWidth="1"/></cols>')
tb2 = tb.replace('ref="A1:L96"', 'ref="A1:N96"')
tb2 = tb2.replace('<tableColumns count="12">', '<tableColumns count="14">')
tb2 = tb2.replace('</tableColumns>', f'<tableColumn id="13" xr3:uid="{{7B1A2C3D-4E5F-4A6B-8C7D-9E0F1A2B3C4D}}" name="{H1}"/><tableColumn id="14" xr3:uid="{{8C2B3D4E-5F60-4B7C-9D8E-0F1A2B3C4D5E}}" name="{H2}"/></tableColumns>')
assert len(feitos) == 95 and len(set(feitos)) == 95, len(feitos)
with zipfile.ZipFile(OUT, 'w') as zo:
    for it in zi.infolist():
        d = zi.read(it.filename)
        if it.filename == SHEET:
            d = sh2.encode('utf-8')
        elif it.filename == TABLE:
            d = tb2.encode('utf-8')
        elif it.filename == SST:
            d = ss.encode('utf-8')
        zo.writestr(it, d, compress_type=it.compress_type)
print('ok', len(feitos))
