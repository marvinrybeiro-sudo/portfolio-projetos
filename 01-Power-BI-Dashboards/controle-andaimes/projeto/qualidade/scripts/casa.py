"""Casa linha a linha a BD 2026 (Base geral) com as tabelas cruas REF e RED.
Uso: python -I casa.py <pasta de trabalho com bg.json e raw.json> -> grava casa.json"""
import sys, json, os, datetime as dt
from collections import Counter, defaultdict
P = sys.argv[1]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bd_lib import load_bd, ym, num, xdate
rows, d = load_bd(os.path.join(P, 'bg.json'))
raw = json.load(open(os.path.join(P, 'raw.json'), encoding='utf-8'))
def s(v):
    if v is None: return ''
    if isinstance(v, float) and v.is_integer(): v = int(v)
    if isinstance(v, dict): v = v.get('d') or v.get('t')
    return ' '.join(str(v).replace('\xa0', ' ').split()).upper()
def rd(v):  # data crua -> date
    if isinstance(v, dict) and 'd' in v: return dt.date.fromisoformat(v['d'][:10])
    if isinstance(v, str):
        try: dd, mm, aa = v.strip().split('/'); return dt.date(int(aa), int(mm), int(dd))
        except: return None
    return None
# linhas cruas normalizadas
cru = []
for org, cols in (('REF', dict(F='B', TAG='C', WO='D', TS='E', TA='F', CL='G', DI='H', SOL='L', AREA='M', DESC='N', ML='O', PR='P', VAL='Q', OS=None, DIR='BF')),
                  ('RED', dict(F='B', TAG='E', WO='F', TS='G', TA='H', CL='I', DI='J', SOL='N', AREA='O', DESC='P', ML='Q', PR='R', VAL='S', OS='D', DIR=None))):
    for r in raw[org]['rows']:
        g = lambda k: r.get(cols[k]) if cols[k] else None
        cru.append(dict(org=org, row=r['_row'], mes=r['B']['d'][:7], tag=s(g('TAG')), wo=s(g('WO')), ts=s(g('TS')), cl=s(g('CL')),
                        ta=s(g('TA')), di=rd(g('DI')), sol=s(g('SOL')), area=s(g('AREA')), desc=s(g('DESC')), ml=num(g('ML')),
                        pr=g('PR'), val=round(num(g('VAL')), 2), os=g('OS'), dir=s(g('DIR')), sol_raw=g('SOL')))
bd = [dict(row=r['_row'], mes=ym(r['FECHAMENTO']), tag=s(r['TAG']), wo=s(r['WO']), tipo=s(r['TIPO']), sol=s(r['SOLICITANTE']),
           areaF=s(r['AREA2_F']), cc=s(r['C.C']), ccG=s(r['AREA2_G']), dir=s(r['DIRETORIA']), di=xdate(r['DATA']), desc=s(r['DESCRICAO']),
           ml=num(r['QUANT ML']), val=round(num(r['VALOR TOTAL']), 2), os=r['OS'], osd=r['OS-DIRETORIA'], vml=r['VALOR ML'], db=xdate(r['DATA BASE']))
      for r in rows if ym(r['FECHAMENTO']) >= '2026-01']
# casamento por mes em 3 passes de chave
pares = []; sobra_bd = []; sobra_cru = []
KEYS = [lambda x: (x['tag'], x['wo'], x['val'], x['desc']), lambda x: (x['tag'], x['wo'], x['val']), lambda x: (x['tag'], x['val']),
        lambda x: (x['wo'], x['val']), lambda x: (x['tag'], x['wo'], x['di']), lambda x: (x['tag'], x['desc'])]
for mes in sorted({x['mes'] for x in bd} | {x['mes'] for x in cru}):
    B = [x for x in bd if x['mes'] == mes]; C = [x for x in cru if x['mes'] == mes]
    for passo, kf in enumerate(KEYS):
        idx = defaultdict(list)
        for c in C: idx[kf(c)].append(c)
        nb = []
        for b in B:
            lst = idx.get(kf(b))
            if lst:
                c = lst.pop(0); C.remove(c); pares.append((b, c, passo))
            else: nb.append(b)
        B = nb
    sobra_bd += B; sobra_cru += C
json.dump({'pares': [(b, c, p) for b, c, p in pares], 'sobra_bd': sobra_bd, 'sobra_cru': sobra_cru},
          open(os.path.join(P, 'casa.json'), 'w', encoding='utf-8'), ensure_ascii=False, default=str)
print('pares', len(pares), Counter(p for _, _, p in pares), 'sobra_bd', len(sobra_bd), 'sobra_cru', len(sobra_cru))
# resumo por mes
T = defaultdict(lambda: defaultdict(lambda: [0, 0.0]))
for b, c, p in pares:
    T[b['mes']]['par_' + c['org']][0] += 1; T[b['mes']]['par_' + c['org']][1] += b['val']
    T[b['mes']]['dif_val'][1] += b['val'] - c['val']
    if abs(b['val'] - c['val']) > 0.01: T[b['mes']]['dif_val'][0] += 1
for b in sobra_bd: T[b['mes']]['so_BD'][0] += 1; T[b['mes']]['so_BD'][1] += b['val']
for c in sobra_cru: T[c['mes']]['so_' + c['org']][0] += 1; T[c['mes']]['so_' + c['org']][1] += c['val']
for m in sorted(T): print(m, {k: (v[0], round(v[1], 2)) for k, v in sorted(T[m].items())})
