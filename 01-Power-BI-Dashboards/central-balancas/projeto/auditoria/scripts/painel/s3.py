import pickle
from collections import Counter,defaultdict
d=pickle.load(open('o.pkl','rb'))
def tab(name):
    rows=d[name];h=rows[0][1];hdr=[h.get(i) for i in range(max(h)+1)]
    return hdr,[{hdr[i]:r.get(i) for i in range(len(hdr)) if hdr[i]} for rn,r in rows[1:] if r]
hb,B=tab('BALANÇAS - LEVANTAMENTO CONTRATADAC'); hp,P=tab('PESOS - LEVANTAMENTO CONTRATADAC')
hc,C=tab('NO CONTRATO E NÃO NO LEVANT.')
ab=[k for k in hb if k and k.startswith('Atividade')]
# dedupe balancas
g=defaultdict(list)
for b in B:g[b['TAG']].append(b)
print('unique',len(g))
print('dup groups consistency:')
for t,l in g.items():
    if len(l)>1: print(t,len(l),[(x.get('DIRETORIA'),x.get('ESTA NO CONTRATO'),x.get('ATIVO'),x.get('STATUS2'),x.get('TIPO DE MANUTENÇÃO')) for x in l])
U=[l[0] for l in g.values()]
print(Counter((u['DIRETORIA'],u['STATUS2']) for u in U))
print('contrato U',Counter(u.get('ESTA NO CONTRATO') for u in U))
print('ativo U',sum(1 for u in U if u.get('ATIVO')))
# any row with ativo per tag
print('ativo any',sum(1 for l in g.values() if any(x.get('ATIVO') for x in l)))
print('atividade any',sum(1 for l in g.values() if any(any(x.get(k) for k in ab) for x in l)))
print('atividade primeira linha',sum(1 for u in U if any(u.get(k) for k in ab)))
print('tipo manut any',sum(1 for l in g.values() if any(x.get('TIPO DE MANUTENÇÃO') for x in l)))
# contrato sheet
print('C',len(C),Counter(c.get('ESTA NO CONTRATO') for c in C),Counter(c.get('DIRETORIA') for c in C))
ct=[c.get('TAG') for c in C]; print('C tags uniq',len(set(ct)), 'C com serie',sum(1 for c in C if c.get('SÉRIE')))
print('C in levant tags',sum(1 for t in ct if t in g))
# Planilha2
h2,P2=tab('Planilha2'); print('Planilha2',len(P2),len(set(x['TAG'] for x in P2)),Counter(x['ESTA NO CONTRATO'] for x in P2))
# pesos
print('pesos contrato por dir',Counter((p['DIRETORIA'],p['ESTA NO CONTRATO']) for p in P))
print('pesos SIM ativos',sum(1 for p in P if p['ESTA NO CONTRATO']=='SIM' and p.get('ATIVO')))
print('peso SIM por area',Counter(p['ÁREA'] for p in P if p['ESTA NO CONTRATO']=='SIM'))
pt=Counter(str(p['TAG']).strip() for p in P)
print('pesos chaves',len(pt))
# diretoria por area em pesos
print(Counter((p['ÁREA'],p['DIRETORIA']) for p in P))
for r in d['Planilha4']: pass
