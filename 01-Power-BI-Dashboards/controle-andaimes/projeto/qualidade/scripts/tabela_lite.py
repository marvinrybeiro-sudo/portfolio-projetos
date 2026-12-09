"""Le uma TABELA do Excel (ListObject) pelo nome, so com a biblioteca padrao (zipfile + iterparse). Sem openpyxl.
Uso como modulo: from tabela_lite import ler_tabela
    cab, linhas = ler_tabela(arquivo, 'Financeira_Refinaria')
    cab = [(letra, nome_cabecalho), ...] na ordem da tabela; linhas = [{'_row': n, letra: valor, ...}]
Valores: str, float (datas = numero de serie), bool ou None. Valores = cache do ultimo salvamento.
Uso direto: python -I tabela_lite.py <arquivo> <NomeTabela>   (mostra cabecalho e no de linhas)"""
import re, sys, zipfile, posixpath
import xml.etree.ElementTree as ET
M = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
P = '{http://schemas.openxmlformats.org/package/2006/relationships}'

def _col(ref):
    s = re.match(r'[A-Z]+', ref).group(0); n = 0
    for c in s: n = n * 26 + ord(c) - 64
    return n

def _letra(n):
    s = ''
    while n: n, r = divmod(n - 1, 26); s = chr(65 + r) + s
    return s

def _rels(z, path):
    d, b = posixpath.split(path); rp = posixpath.join(d, '_rels', b + '.rels')
    if rp not in z.namelist(): return {}
    out = {}
    for r in ET.fromstring(z.read(rp)).findall(P + 'Relationship'):
        t = r.get('Target')
        out[r.get('Id')] = (t.lstrip('/') if t.startswith('/') else posixpath.normpath(posixpath.join(d, t)), r.get('Type'))
    return out

def ler_tabela(arquivo, nome, linhas_acima=0):
    """linhas_acima=k: devolve tambem as k linhas logo acima do cabecalho (ex.: linha 5 = comprimento das pecas) em linhas com _acima=True."""
    z = zipfile.ZipFile(arquivo)
    tab_path = None
    for n in z.namelist():
        if n.startswith('xl/tables/') and n.endswith('.xml'):
            t = ET.fromstring(z.read(n))
            if t.get('name') == nome or t.get('displayName') == nome:
                tab_path, tab = n, t; break
    if tab_path is None:
        raise KeyError('Tabela %r nao encontrada em %s' % (nome, arquivo))
    # planilha que contem a tabela
    sheet = None
    for n in z.namelist():
        if n.startswith('xl/worksheets/sheet') and n.endswith('.xml'):
            if any(v[0] == tab_path for v in _rels(z, n).values()): sheet = n; break
    ref = tab.get('ref'); a, b = ref.split(':')
    c1, r1, c2, r2 = _col(a), int(re.sub(r'[A-Z]+', '', a)), _col(b), int(re.sub(r'[A-Z]+', '', b))
    nomes = [tc.get('name') for tc in tab.iter(M + 'tableColumn')]
    cab = [(_letra(c1 + i), nm) for i, nm in enumerate(nomes)]
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for ev, el in ET.iterparse(z.open('xl/sharedStrings.xml')):
            if el.tag == M + 'si':
                ss.append(''.join(x.text or '' for x in el.iter(M + 't'))); el.clear()
    linhas = []
    for ev, el in ET.iterparse(z.open(sheet)):
        if el.tag != M + 'row': continue
        r = int(el.get('r'))
        if r1 - linhas_acima <= r < r1 or r1 < r <= r2:
            d = {'_row': r}
            if r < r1: d['_acima'] = True
            for c in el.findall(M + 'c'):
                ci = _col(c.get('r'))
                if not (c1 <= ci <= c2): continue
                t = c.get('t'); v = c.find(M + 'v'); val = None
                if t == 'inlineStr':
                    isx = c.find(M + 'is'); val = ''.join(x.text or '' for x in isx.iter(M + 't')) if isx is not None else None
                elif v is not None and v.text is not None:
                    if t == 's': val = ss[int(v.text)]
                    elif t == 'str': val = v.text
                    elif t == 'e': val = '#ERR:' + v.text
                    elif t == 'b': val = v.text == '1'
                    else: val = float(v.text)
                if val is not None and val != '': d[_letra(ci)] = val
            linhas.append(d)
        el.clear()
        if r > r2: break
    return cab, linhas

def ler_aba(arquivo, nome_aba, colunas=None, linha_min=1):
    """Le uma ABA pelo nome (valores em cache). colunas = conjunto de letras a guardar (None = todas).
    Devolve [{'_row': n, letra: valor}] so das linhas com alguma celula."""
    z = zipfile.ZipFile(arquivo)
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = _rels(z, 'xl/workbook.xml')
    alvo = None
    for s in wb.iter(M + 'sheet'):
        if s.get('name') == nome_aba: alvo = rels[s.get(R + 'id')][0]
    if alvo is None: raise KeyError('Aba %r nao encontrada' % nome_aba)
    ss = []
    if 'xl/sharedStrings.xml' in z.namelist():
        for ev, el in ET.iterparse(z.open('xl/sharedStrings.xml')):
            if el.tag == M + 'si':
                ss.append(''.join(x.text or '' for x in el.iter(M + 't'))); el.clear()
    out = []
    for ev, el in ET.iterparse(z.open(alvo)):
        if el.tag != M + 'row': continue
        r = int(el.get('r'))
        if r >= linha_min:
            d = {}
            for c in el.findall(M + 'c'):
                l = re.match(r'[A-Z]+', c.get('r')).group(0)
                if colunas is not None and l not in colunas: continue
                t = c.get('t'); v = c.find(M + 'v'); val = None
                if t == 'inlineStr':
                    isx = c.find(M + 'is'); val = ''.join(x.text or '' for x in isx.iter(M + 't')) if isx is not None else None
                elif v is not None and v.text is not None:
                    if t == 's': val = ss[int(v.text)]
                    elif t == 'str': val = v.text
                    elif t == 'e': val = '#ERR:' + v.text
                    elif t == 'b': val = v.text == '1'
                    else: val = float(v.text)
                if val is not None and val != '': d[l] = val
            if d: d['_row'] = r; out.append(d)
        el.clear()
    return out

if __name__ == '__main__':
    cab, linhas = ler_tabela(sys.argv[1], sys.argv[2])
    print(len(linhas), 'linhas;', cab[:20])
