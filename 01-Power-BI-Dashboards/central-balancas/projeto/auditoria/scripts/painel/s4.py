import pickle
from collections import Counter
d=pickle.load(open('o.pkl','rb'))
def tab(name):
    rows=d[name];h=rows[0][1];hdr=[h.get(i) for i in range(max(h)+1)]
    return hdr,[{hdr[i]:r.get(i) for i in range(len(hdr)) if hdr[i]} for rn,r in rows[1:] if r]
hp,P=tab('PESOS - LEVANTAMENTO CONTRATADAC')
ap=[k for k in hp if k.startswith('Atividade')]
for p in P:
    if p.get('ATIVO'): print(p['TAG'],p['ÁREA'],p['ATIVO'],{k:p[k] for k in ap if p.get(k)})
print(Counter(p['ÁREA'] for p in P if p.get('ATIVO')))
# pesos ativos nas duplicatas
import collections
print('pesos dup com contrato diferente?')
g=collections.defaultdict(list)
for p in P:g[str(p['TAG']).strip()].append(p)
for t,l in g.items():
    if len(l)>1: print(t,[(x['ÁREA'],x['ESTA NO CONTRATO'],x['VALOR NOMINAL']) for x in l])
print('Pesos unicos por chave+contrato',sum(1 for l in g.values() if any(x['ESTA NO CONTRATO']=='SIM' for x in l)))
for n in ['Resumo Balanças','Resumo Pesos']:
    rows=d[n]
    for rn,r in rows:
        if any(isinstance(v,str) and ('DIAGN' in v or 'CONTRATO' in v or 'Total' in v or 'Grand' in v) for v in r.values()) : print(n,rn,r)
