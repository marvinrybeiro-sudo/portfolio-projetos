"""Le a aba BD (sheet3) e Planilha2 (sheet5) e demais abas da Base geral direto do XML (sem carregar o livro inteiro).
Uso: python -I bg_parse.py <Base geral de andaime 1.xlsx | pasta xl extraida> <saida.json>
Grava: linhas da BD (valores), formulas por coluna (padrao), Planilha2 e resumo das abas ocultas."""
import sys, json, re, os, zipfile, xml.etree.ElementTree as ET
from collections import Counter, defaultdict
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
xl = sys.argv[1]; out = sys.argv[2]
ZIP = zipfile.ZipFile(xl) if os.path.isfile(xl) else None
def abrir(nome):  # nome relativo a xl/
    return ZIP.open('xl/' + nome) if ZIP else open(os.path.join(xl, nome), 'rb')

def shared():
    ss = []
    for ev, el in ET.iterparse(abrir('sharedStrings.xml')):
        if el.tag == NS + 'si':
            ss.append(''.join(t.text or '' for t in el.iter(NS + 't')))
            el.clear()
    return ss
SS = shared()

def col_of(ref):
    return re.match(r'[A-Z]+', ref).group(0)

def read_sheet(path, keep_formulas=True):
    rows = {}
    fpat = defaultdict(Counter)
    fsample = {}
    for ev, el in ET.iterparse(abrir(path)):
        if el.tag == NS + 'row':
            r = int(el.get('r')); d = {}
            for c in el.findall(NS + 'c'):
                ref = c.get('r'); col = col_of(ref); t = c.get('t')
                v = c.find(NS + 'v'); f = c.find(NS + 'f')
                val = None
                if v is not None and v.text is not None:
                    if t == 's': val = SS[int(v.text)]
                    elif t in ('str', 'inlineStr'): val = v.text
                    elif t == 'e': val = '#ERR:' + v.text
                    elif t == 'b': val = bool(int(v.text))
                    else:
                        try: val = float(v.text)
                        except: val = v.text
                elif t == 'inlineStr':
                    is_ = c.find(NS + 'is')
                    if is_ is not None: val = ''.join(x.text or '' for x in is_.iter(NS + 't'))
                if f is not None and keep_formulas:
                    txt = f.text or ('<shared si=%s>' % f.get('si'))
                    key = re.sub(r'\$?[A-Z]{1,3}\$?\d+', 'REF', txt)
                    fpat[col][key] += 1
                    fsample.setdefault((col, key), ref + ': ' + txt)
                if val is not None: d[col] = val
            rows[r] = d
            el.clear()
    return rows, fpat, fsample

res = {}
for name, fn in [('BD', 'sheet3'), ('Planilha2', 'sheet5'), ('Resumo', 'sheet1'), ('Planilha1', 'sheet2'),
                 ('Planilha3', 'sheet4'), ('Iniciativa', 'sheet6'), ('CustoEvitado', 'sheet7')]:
    rows, fpat, fs = read_sheet('worksheets/' + fn + '.xml')
    res[name] = {'rows': {str(k): v for k, v in rows.items()},
                 'formulas': {c: dict(v) for c, v in fpat.items()},
                 'fsample': {c + '|' + k: s for (c, k), s in fs.items()}}
    print(name, len(rows), {c: sum(v.values()) for c, v in fpat.items()})
json.dump(res, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
