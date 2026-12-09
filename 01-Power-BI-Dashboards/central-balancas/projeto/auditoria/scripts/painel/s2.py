import pickle
from collections import Counter
d=pickle.load(open('o.pkl','rb'))
for n in ['Planilha4','Planilha2']:
    rows=d[n]
    if n=='Planilha4':
        for rn,r in rows: print(rn,r)
def tab(name):
    rows=d[name];h=rows[0][1];hdr=[h.get(i) for i in range(max(h)+1)]
    return hdr,[{hdr[i]:r.get(i) for i in range(len(hdr)) if hdr[i]} for rn,r in rows[1:] if r]
hb,B=tab('BALANÇAS - LEVANTAMENTO CONTRATADAC'); hp,P=tab('PESOS - LEVANTAMENTO CONTRATADAC')
print(len(B),len(P))
print(Counter((b.get('DIRETORIA'),b.get('STATUS2')) for b in B))
print(Counter(b.get('ESTA NO CONTRATO') for b in B))
print(Counter(b.get('TIPO DE MANUTENÇÃO') for b in B))
tags=[b.get('TAG') for b in B]; print('tags',len(tags),len(set(tags)),[t for t,c in Counter(tags).items() if c>1])
print('sem TAG',sum(1 for t in tags if not t))
print(Counter((p.get('DIRETORIA'),p.get('STATUS')) for p in P))
print(Counter(p.get('ESTA NO CONTRATO') for p in P))
tp=[(p.get('TAG') or '').strip() if isinstance(p.get('TAG'),str) else p.get('TAG') for p in P]
print('pesos tags',len(tp),len(set(tp)),[ (t,c) for t,c in Counter(tp).items() if c>1][:10])
print(Counter(p.get('ÁREA') for p in P))
print('ATIVO pesos', sum(1 for p in P if p.get('ATIVO')),'balancas',sum(1 for b in B if b.get('ATIVO')))
# atividades
ab=[k for k in hb if k and k.startswith('Atividade')]
ap=[k for k in hp if k and k.startswith('Atividade')]
print('bal com atividade',sum(1 for b in B if any(b.get(k) for k in ab)), 'pesos', sum(1 for p in P if any(p.get(k) for k in ap)))
print('bal ativo e atividade',sum(1 for b in B if b.get('ATIVO') and any(b.get(k) for k in ab)))
print('peso ativo e atividade',sum(1 for p in P if p.get('ATIVO') and any(p.get(k) for k in ap)))
print('peso ativo e ativ por dir',Counter(p.get('DIRETORIA') for p in P if p.get('ATIVO')), Counter(p.get('DIRETORIA') for p in P if any(p.get(k) for k in ap)))
for rn,r in d['Planilha4'][:0]: pass
