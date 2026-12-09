"""Funcoes comuns: carrega BD (de bg.json) com nomes de coluna; datas Excel."""
import json, datetime as dt
COLS = {'A':'FECHAMENTO','B':'DATA BASE','C':'OS','D':'OS-DIRETORIA','E':'SOLICITANTE','F':'AREA2_F','G':'AREA2_G',
        'H':'C.C','I':'TAG','J':'WO','K':'DESCRICAO','L':'DATA','M':'HORA INICIO','N':'HORA FINAL','O':'DIA SEMANA',
        'P':'CARACTERISTICAS','Q':'TIPO','R':'QUANT TUBOS','S':'QUANT ML','T':'VALOR ML','U':'VALOR TOTAL','V':'DIRETORIA','W':'MAPEAMENTO'}
def xdate(v):
    if isinstance(v, (int, float)) and v > 0:
        return dt.date(1899, 12, 30) + dt.timedelta(days=int(v))
    return None
def num(v):
    if isinstance(v, (int, float)) and not isinstance(v, bool): return float(v)
    if isinstance(v, str):
        try: return float(v.replace('.', '').replace(',', '.')) if ',' in v else float(v)
        except: return 0.0
    return 0.0
def load_bd(path):
    d = json.load(open(path, encoding='utf-8'))
    rows = []
    for r, row in d['BD']['rows'].items():
        r = int(r)
        if r == 1: continue
        rec = {COLS[c]: row.get(c) for c in COLS}
        rec['_row'] = r
        rows.append(rec)
    rows.sort(key=lambda x: x['_row'])
    return rows, d
def ym(v):
    x = xdate(v)
    return '%04d-%02d' % (x.year, x.month) if x else 'SEM'
