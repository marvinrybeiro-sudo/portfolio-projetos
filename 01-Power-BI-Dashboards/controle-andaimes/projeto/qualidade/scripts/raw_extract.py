"""Extrai as tabelas cruas Financeira_Refinaria e Financeira_Reducao (somente leitura) para JSON.
Uso: python -I raw_extract.py <REF.xlsm> <RED.xlsm> <saida.json>"""
import sys, json, datetime as dt, warnings
import openpyxl
from openpyxl.utils import get_column_letter as L
warnings.filterwarnings('ignore')
CFG = {'REF': (sys.argv[1], 'FINANCEIRA REFINARIA', 8108, 72), 'RED': (sys.argv[2], 'FINANCEIRA REDUÇÃO', 606, 59)}
def conv(v):
    if isinstance(v, dt.datetime): return {'d': v.isoformat()}
    if isinstance(v, dt.date): return {'d': dt.datetime(v.year, v.month, v.day).isoformat()}
    if isinstance(v, dt.time): return {'t': v.isoformat()}
    return v
out = {}
for k, (arq, aba, last, lastcol) in CFG.items():
    wb = openpyxl.load_workbook(arq, read_only=True, data_only=True)
    ws = wb[aba]
    hdr = {}; rows = []
    for i, row in enumerate(ws.iter_rows(min_row=4, max_row=last, min_col=1, max_col=lastcol, values_only=True), start=4):
        d = {L(j + 1): conv(v) for j, v in enumerate(row) if v is not None}
        if i <= 6: hdr[i] = d; continue
        if d.get('B') is None: continue   # FECHAMENTO vazio = linha vazia do modelo
        d['_row'] = i; rows.append(d)
    out[k] = {'hdr': hdr, 'rows': rows}
    print(k, len(rows))
    wb.close()
json.dump(out, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, default=str)
