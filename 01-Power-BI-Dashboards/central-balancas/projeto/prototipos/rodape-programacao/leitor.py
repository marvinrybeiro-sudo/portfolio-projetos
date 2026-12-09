"""Réplica das regras M de 02/12/2026 (dicas das WOs) sobre as bases locais.

Uso: python -I replica.py <raiz do projeto>
Leitor stdlib (zipfile + iterparse), mantendo a fração do número de série (hora).
"""
import collections
import datetime as dt
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

RAIZ = "C:/Users/usuario/Downloads/CentralBalancas"
M = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
BASE = dt.datetime(1899, 12, 30)


def col(ref):
    n = 0
    for ch in re.match(r'[A-Z]+', ref).group():
        n = n * 26 + ord(ch) - 64
    return n - 1


def ler(caminho, aba):
    z = zipfile.ZipFile(caminho)
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for _, el in ET.iterparse(z.open('xl/sharedStrings.xml')):
            if el.tag == M + 'si':
                ss.append(''.join(t.text or '' for t in el.iter(M + 't')))
                el.clear()
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rel = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    rm = {r.get('Id'): r.get('Target') for r in rel}
    alvo = None
    for sh in wb.find(M + 'sheets'):
        if sh.get('name') == aba:
            alvo = rm[sh.get(R + 'id')].lstrip('/')
            alvo = alvo if alvo.startswith('xl/') else 'xl/' + alvo
    st = ET.fromstring(z.read('xl/styles.xml'))
    nf = {int(n.get('numFmtId')): n.get('formatCode') for n in st.iter(M + 'numFmt')}
    datas = []
    for x in st.find(M + 'cellXfs'):
        i = int(x.get('numFmtId', '0'))
        f = nf.get(i, '')
        datas.append(i in (14, 15, 16, 17, 22, 27, 30, 36, 45, 46, 47, 50, 57)
                     or bool(re.search(r'[dy]', re.sub(r'"[^"]*"|\[[^\]]*\]', '', f), re.I)))
    linhas = []
    for _, el in ET.iterparse(z.open(alvo)):
        if el.tag != M + 'row':
            continue
        d = {}
        for c in el:
            t = c.get('t'); v = c.find(M + 'v'); val = None
            if t == 's' and v is not None:
                val = ss[int(v.text)]
            elif t == 'inlineStr':
                val = ''.join(x.text or '' for x in c.iter(M + 't'))
            elif t in ('str', 'e'):
                val = v.text if v is not None else None
            elif t == 'b':
                val = bool(int(v.text))
            elif v is not None:
                val = float(v.text)
                if datas[int(c.get('s', '0'))] and val > 59:
                    val = BASE + dt.timedelta(days=val)
                    val = val.replace(microsecond=0) if val.microsecond < 500000 else (val + dt.timedelta(seconds=1)).replace(microsecond=0)
            if val is not None:
                d[col(c.get('r'))] = val
        linhas.append(d)
        el.clear()
    return linhas


def tabela(linhas, hdr=0):
    cab = {i: str(v).strip() for i, v in linhas[hdr].items()}
    return [{cab.get(i, f'_c{i}'): v for i, v in d.items()} for d in linhas[hdr + 1:]]


def texto(v):
    if v is None:
        return None
    t = str(v).strip()
    return t or None
