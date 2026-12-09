import sys;sys.path.insert(0,'.')
from ld import *
from collections import Counter,defaultdict
import datetime
def s(x): return None if x is None else str(x).strip()
def K(r,n=True): return (s(r['TAG']),s(r['ÁREA']),s(r['VALOR NOMINAL']))
for nm,L in [('O13',O13),('AP',AP)]:
    c=Counter(K(r) for r in L); print(nm,len(L),'chaves únicas',len(c),'dups',[x for x in c.items() if x[1]>1])
    c2=Counter((s(r['TAG']),s(r['ÁREA'])) for r in L); print(' tag+área dups',[x for x in c2.items() if x[1]>1][:10])
og={};ag={}
for r in O13: og.setdefault(K(r),[]).append(r)
for r in AP: ag.setdefault(K(r),[]).append(r)
falta=[k for k in og if k not in ag];novo=[k for k in ag if k not in og]
print('FALTAM',len(falta),falta[:60]);print('NOVOS',len(novo),novo[:60])
print('====')
for r in O13:
    if r['TAG'] in('TLNG-LC05-Z21-S2-005','PP002P/04-04','PP002P/09-09','PP002P/15') or (s(r['TAG']) in ('P1','P/07') and r['ÁREA']=='MOINHO'): print('O',r['_row'],r['TAG'],r['ATIVO'],r['ÁREA'],r['VALOR NOMINAL'],r['ÚLT. CALIBRAÇÃO'],r['PRÓX. CALIBRAÇÃO'],r['STATUS'],r['OBSERVAÇÕES'])
for r in AP:
    if s(r['TAG']) in('P/09-09','P/15','P/04-04','P1','P/07','Z21-S2-005','Z21-S2-002') : print('A',r['_row'],r['TAG'],r['Asset Number'],r['Parent Asset'],r['ÁREA'],r['VALOR NOMINAL'],r['ÚLT. CALIBRAÇÃO'],r['PRÓX. CALIBRAÇÃO'],r['Manutenível'],r['OBSERVAÇÕES'])
print([ (r['TAG'],r['ÁREA']) for r in AP if s(r['TAG']) in ('Z21-S2-005','P1')])
print('desativados atual:',[(s(r['TAG']),r['ÁREA']) for r in APD][:80])
print('desat. orig status',[ (r['TAG'],r['STATUS']) for r in O13 if r['STATUS']!='ATIVO'])
print('=======COMPARA')
ren={('PP002P/04-04','PORTO','20 kg'):('P/04-04','PORTO','20 kg'),('PP002P/09-09','RETROPORTO','20 kg'):('P/09-09','RETROPORTO','20 kg'),('PP002P/15','RETROPORTO','20 kg'):('P/15','RETROPORTO','20 kg')}
pares=[];usados=set()
for k,lst in og.items():
    k2=ren.get(k,k)
    cand=ag.get(k2,[])
    cand=list(cand)
    for r in lst:
        if not cand: pares.append((r,None));continue
        # melhor candidato: mesma ULT/PRÓX, senão primeiro
        best=min(cand,key=lambda c:(c['ÚLT. CALIBRAÇÃO']!=r['ÚLT. CALIBRAÇÃO'],c['PRÓX. CALIBRAÇÃO']!=r['PRÓX. CALIBRAÇÃO'],c['_row']))
        cand.remove(best);pares.append((r,best));usados.add(best['_row'])
sem=[o_ for o_,a_ in pares if a_ is None]
print('orig sem par',[(x['_row'],x['TAG'],x['ÁREA'],x['VALOR NOMINAL'],x['ÚLT. CALIBRAÇÃO'],x['PRÓX. CALIBRAÇÃO'],x['STATUS'],x['OBSERVAÇÕES']) for x in sem])
print('atual sem par',[(r['_row'],r['TAG'],r['ÁREA']) for r in AP if r['_row'] not in usados])
P=[(o_,a_) for o_,a_ in pares if a_]
print('pares',len(P))
F=[('MARCA','MARCA'),('FORMATO','FORMATO'),('CLASSE DE EXATIDÃO','CLASSE DE EXATIDÃO'),('VALOR NOMINAL','VALOR NOMINAL'),('INCERTEZA +/-','INCERTEZA +/-'),('ÁREA','ÁREA'),('MARCAÇÃO','MARCAÇÃO'),('TAG','TAG'),('PERIOD.','PERIOD.'),('ÚLT. CALIBRAÇÃO','ÚLT. CALIBRAÇÃO'),('PRÓX. CALIBRAÇÃO','PRÓX. CALIBRAÇÃO'),('OBSERVAÇÕES','OBSERVAÇÕES'),('RESPONSÁVEIS (ENG)','RESPONSÁVEIS (ENG)'),('GERÊNCIA','GERÊNCIA'),('SUPERVISÃO DA ÁREA','SUPERVISÃO DA ÁREA'),('PLANEJAMENTO','PLANEJAMENTO'),('INFORMAÇÕES','INFORMAÇÕES')]
areadir={s(r['Area']):s(r['Diretoria']) for r in AD}
def n(v): return v.strip() if isinstance(v,str) else v
res=defaultdict(list)
for o_,a_ in P:
    t=(a_['TAG'],a_['ÁREA'])
    for fo,fa in F:
        vo,va=n(o_[fo]),n(a_[fa])
        if vo!=va and not(vo in(None,'') and va in(None,'')): res[fo].append((t,vo,va))
    if o_['DIRETORIA']!=areadir.get(s(a_['ÁREA'])): res['DIRETORIA(modelo)'].append((t,o_['DIRETORIA'],areadir.get(s(a_['ÁREA']))))
    if o_['STATUS']!='ATIVO' or a_['Manutenível']!=True: res['STATUS/Manutenível'].append((t,o_['STATUS'],a_['Manutenível']))
    # ATIVO orig vs Asset Number
    if s(o_['ATIVO'])!=s(a_['Asset Number']): res['ATIVO↔Asset Number'].append((t,o_['ATIVO'],a_['Asset Number']))
for f,l in res.items():
    print('##',f,len(l))
    for x in l[:25]: print('  ',x)
# classificar datas
retro=[];avanc=0;antec=[];prox=0
for o_,a_ in P:
    uo,ua=o_['ÚLT. CALIBRAÇÃO'],a_['ÚLT. CALIBRAÇÃO']
    if isinstance(uo,datetime.date) and isinstance(ua,datetime.date):
        if ua<uo: retro.append((a_['TAG'],a_['ÁREA'],uo,ua))
        elif ua>uo:
            avanc+=1
            po=o_['PRÓX. CALIBRAÇÃO']
            if isinstance(po,datetime.date) and ua<po-datetime.timedelta(days=60): antec.append((a_['TAG'],a_['ÁREA'],uo,po,ua,(po-ua).days))
    elif uo!=ua: print('tipo',a_['TAG'],uo,ua)
print('última avançou',avanc,'retroagiu',retro,'antecipadas',len(antec),antec[:20])
# coerência
for nm,L in [('orig',O13),('atual',AP)]:
    bad=[];tipo=[]
    for r in L:
        u,p,per=r['ÚLT. CALIBRAÇÃO'],r['PRÓX. CALIBRAÇÃO'],r['PERIOD.']
        if not(isinstance(u,datetime.date) and isinstance(p,datetime.date)): tipo.append((r['TAG'],u,p));continue
        d=(p-u).days
        if isinstance(per,(int,float)) and abs(d-per)>3: bad.append((r['TAG'],r['ÁREA'],u,p,per,d))
    print(nm,'tipo/vazio',len(tipo),tipo[:8],'| próx≠última+período',len(bad),bad[:12])
    print(nm,'TAG com espaço',len([r for r in L if isinstance(r['TAG'],str) and r['TAG']!=r['TAG'].strip()]),'vazios',{f:sum(1 for r in L if r[f] in(None,'')) for f in ['ÁREA','PERIOD.','ÚLT. CALIBRAÇÃO','PRÓX. CALIBRAÇÃO','VALOR NOMINAL']})
