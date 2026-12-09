exec(open(__file__.replace('t7.py','base.py')).read())
import re
D=datetime.date
def ws(x): return isinstance(x,str) and (x!=x.strip() or '\t' in x or '\xa0' in x or '  ' in x)
for nm,L in [('orig',O13),('atual',AP),('desativ',APD)]:
    print('##',nm,len(L))
    for f in L[0]:
        if f=='_row':continue
        w=[(r['_row'],repr(r[f])) for r in L if ws(r.get(f))]
        if w: print(' espaço/tab em',f,len(w),w[:3])
    print(' vazios',{f:sum(1 for r in L if r.get(f) in(None,'')) for f in ['TAG','ÁREA','VALOR NOMINAL','PERIOD.','ÚLT. CALIBRAÇÃO','PRÓX. CALIBRAÇÃO']})
    print(' VN formatos',Counter(re.sub(r'\d','9',str(r['VALOR NOMINAL'])) for r in L).most_common(12))
    print(' áreas',sorted(Counter(r['ÁREA'] for r in L)))
    print(' tipos PERIOD',Counter(type(r['PERIOD.']).__name__ for r in L),' ULT',Counter(type(r['ÚLT. CALIBRAÇÃO']).__name__ for r in L))
print('tabs/trailing TAG AP:',[ (r['_row'],repr(r['TAG'])) for r in AP if ws(r['TAG'])])
print('tabs/trailing TAG O:',[ (r['_row'],repr(r['TAG'])) for r in O13 if ws(r['TAG'])])
print('TAG dup mesmo TAG+área AP',[(k,v) for k,v in Counter((s(r['TAG']),ar(r['ÁREA'])) for r in AP).items() if v>1])
print('TAG dup mesmo TAG+área+VN O',[(k,v) for k,v in Counter((s(r['TAG']),ar(r['ÁREA']),s(r['VALOR NOMINAL'])) for r in O13).items() if v>1])
print('TAG+área mesma, VN diferente AP',[k for k,v in Counter((s(r['TAG']),ar(r['ÁREA'])) for r in AP).items() if v>1])
# VN que mistura '5 kg' vs '5kg'
print('VN valores AP',sorted({str(r['VALOR NOMINAL']) for r in AP}))
print('Parent espaço',[repr(r['Parent Asset']) for r in AP if ws(r['Parent Asset'])], 'Asset espaço',[repr(r['Asset Number']) for r in AP if ws(r['Asset Number'])])
# A6 removed: now parent?
og={}
for r in O13: og.setdefault(K(r),[]).append(r)
x=[(s(r['TAG']),ar(r['ÁREA']),r['Parent Asset']) for r in AP if og.get(K(r)) and s(og[K(r)][0]['OBSERVAÇÕES'])=='A6' and not s(r['OBSERVAÇÕES'])]
print('A6 removido: n',len(x),'com parent',sum(1 for t in x if t[2]),Counter(t[2] for t in x))
# parent area vs peso area
bal={s(r['Asset Number']):r for r in AB if s(r['Asset Number'])}
mism=Counter()
for r in AP:
    p=s(r['Parent Asset'])
    if p:
        b=bal[p]
        if ar(b['ÁREA'])!=ar(r['ÁREA']): mism[(ar(r['ÁREA']),ar(b['ÁREA']))]+=1
print('peso área != balança área',mism)
# Status
print('Manutenível vazio',sum(1 for r in AP if r['Manutenível'] in(None,'')), Counter(type(r['Manutenível']).__name__ for r in AP))
print('STATUS col AP',Counter(r['STATUS'] for r in AP))
# 15 chaves únicas de 'tags com mais de 1 ocorrência por TAG apenas'
print('TAG repetido em áreas diferentes (AP)',[(k,v) for k,v in Counter(s(r['TAG']) for r in AP).items() if v>1][:20])
