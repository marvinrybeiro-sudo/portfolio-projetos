exec(open(__file__.replace('t5.py','base.py')).read())
D=datetime.date
og={};ag={}
for r in O13: og.setdefault(K(r),[]).append(r)
for r in AP: ag.setdefault(K(r),[]).append(r)
ren={('PP002P/04-04','PORTO','20 kg'):('P/04-04','PORTO','20 kg'),('PP002P/09-09','RETROPORTO','20 kg'):('P/09-09','RETROPORTO','20 kg'),('PP002P/15','RETROPORTO','20 kg'):('P/15','RETROPORTO','20 kg')}
def nd(x):
    if isinstance(x,D): return x
    return x
pares=[];sem=[]
for k,lst in og.items():
    cand=list(ag.get(ren.get(k,k),[])); rest=[]
    for r in lst:
        m=[c for c in cand if (c['ÚLT. CALIBRAÇÃO'],c['PRÓX. CALIBRAÇÃO'])==(r['ÚLT. CALIBRAÇÃO'],r['PRÓX. CALIBRAÇÃO'])]
        if m: pares.append((r,m[0]));cand.remove(m[0])
        else: rest.append(r)
    for r in rest:
        if cand: pares.append((r,cand.pop(0)))
        else: sem.append(r)
print('pares',len(pares),'sem par',[(x['_row'],x['TAG'],x['ÁREA'],x['OBSERVAÇÕES'],x['STATUS']) for x in sem])
# text dates in original
for nm,L in [('orig',O13),('atual',AP)]:
    for f in ['ÚLT. CALIBRAÇÃO','PRÓX. CALIBRAÇÃO']:
        t=[(r['_row'],s(r['TAG']),r[f]) for r in L if not isinstance(r[f],D)]
        print(nm,f,'não-data',len(t),t[:14])
def dt(x): return x if isinstance(x,D) else None
import re
def pt(x):
    if isinstance(x,D): return x
    if isinstance(x,str):
        m=re.match(r'(\d+)/(\d+)/(\d{4})',x.strip())
        if m: return D(int(m[3]),int(m[1]),int(m[2]))
    return None
cls=Counter();det=defaultdict(list)
for o_,a_ in pares:
    uo,ua=pt(o_['ÚLT. CALIBRAÇÃO']),pt(a_['ÚLT. CALIBRAÇÃO']);po,pa=pt(o_['PRÓX. CALIBRAÇÃO']),pt(a_['PRÓX. CALIBRAÇÃO'])
    t=(s(a_['TAG']),ar(a_['ÁREA']))
    if uo is None or ua is None: c='sem_data';
    elif ua>uo:c='nova'
    elif ua<uo:c='RETROAGIU'
    else:c='igual'
    cls[c]+=1;det[c].append((t,uo,ua,po,pa,o_['PERIOD.'],a_['PERIOD.']))
    if o_['PERIOD.']!=a_['PERIOD.']:det['per'].append((t,o_['PERIOD.'],a_['PERIOD.'],uo,ua,po,pa))
    if c=='igual' and po!=pa: det['proxmudou'].append((t,po,pa))
    if c=='nova':
        det['nova_area'].append(t[1])
print(cls,Counter(det['nova_area']))
print('retro',det['RETROAGIU'],'sem_data',det['sem_data'])
print('per',len(det['per']),Counter((x[1],x[2]) for x in det['per']), 'prox mudou c/ ultima igual',len(det['proxmudou']),det['proxmudou'])
print('NOVA por área:')
for a_ in sorted(set(det['nova_area'])):
    l=[x for x in det['nova'] if x[0][1]==a_]
    print(' ',a_,len(l),min(x[2] for x in l),max(x[2] for x in l),[x[0][0] for x in l])
# próxima = última + período
for nm,L in [('orig',O13),('atual',AP)]:
    bad=[];vaz=[]
    for r in L:
        u,p,per=pt(r['ÚLT. CALIBRAÇÃO']),pt(r['PRÓX. CALIBRAÇÃO']),r['PERIOD.']
        if not(u and p and isinstance(per,(int,float))): vaz.append((s(r['TAG']),r['ÚLT. CALIBRAÇÃO'],r['PRÓX. CALIBRAÇÃO'],per));continue
        d=(p-u).days
        if abs(d-per)>3: bad.append((s(r['TAG']),ar(r['ÁREA']),u,p,per,d))
    print(nm,'incompletos',len(vaz),vaz[:5],'| próx≠últ+período(>3d)',len(bad),bad[:10])
    # per distribution
    print(' PERIOD',Counter(r['PERIOD.'] for r in L))
# Diretoria / manutenível
areadir={s(r['Area']):s(r['Diretoria']) for r in AD}
print('dir',Counter((s(o_['DIRETORIA']),areadir.get(ar(a_['ÁREA']))) for o_,a_ in pares if s(o_['DIRETORIA'])!=areadir.get(ar(a_['ÁREA']))))
print('orig dir values',Counter(s(r['DIRETORIA']) for r in O13))
# Outros campos que mudaram
F=['MARCA','FORMATO','CLASSE DE EXATIDÃO','INCERTEZA +/-','MARCAÇÃO','OBSERVAÇÕES','RESPONSÁVEIS (ENG)','GERÊNCIA','SUPERVISÃO DA ÁREA','PLANEJAMENTO','INFORMAÇÕES']
for f in F:
    ch=[(s(a_['TAG']),o_[f],a_[f]) for o_,a_ in pares if s(o_[f])!=s(a_[f])]
    print(f,len(ch),ch[:3])
