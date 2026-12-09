import sys;sys.path.insert(0,'.')
from ld import *
def s(x): return None if x is None else str(x).strip()
print([n for n in dir() if n.isupper()])
ativos=[r for r in AB if s(r.get('TAG'))]
print('com TAG',len(ativos))
for r in ativos:
    if r.get('Manutenível')!=True: print('MANUT',r.get('Manutenível'),r['TAG'],r['Asset Number'],r['ÁREA'],r.get('OBSERVAÇÕES'))
print('TAG sem Asset',[r['TAG'] for r in ativos if not s(r['Asset Number'])])
print('Asset dup',[k for k in {s(r['Asset Number']) for r in ativos} if sum(s(r['Asset Number'])==k for r in ativos)>1])
try:
    for r in ABD: print('DESAT',r.get('TAG'),r.get('Asset Number'),r.get('ÁREA'),r.get('Manutenível'),r.get('ÚLTIMA CALIBRAÇÃO'))
except NameError: pass
