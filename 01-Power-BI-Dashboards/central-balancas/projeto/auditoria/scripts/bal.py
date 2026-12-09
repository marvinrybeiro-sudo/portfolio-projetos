import sys;sys.path.insert(0,'.')
from ld import *
from collections import Counter,defaultdict
def s(x): return None if x is None else str(x).strip()
og=defaultdict(list)
for r in O17: og[s(r['ATIVO'])].append(r)
ag=defaultdict(list)
for r in AB:
    if s(r['Asset Number']): ag[s(r['Asset Number'])].append(r)
print('orig linhas',len(O17),'ativos únicos',len(og),'| atual linhas',len(AB),'com asset',sum(len(v) for v in ag.values()),'únicos',len(ag))
falta=sorted(set(og)-set(ag));novo=sorted(set(ag)-set(og))
print('FALTAM na atual',[(k,og[k][0]['TAG'],og[k][0]['STATUS2'],og[k][0]['ÁREA']) for k in falta])
print('NOVOS na atual',[(k,ag[k][0]['TAG'],ag[k][0]['ÁREA'],ag[k][0]['Manutenível']) for k in novo])
# duplicatas orig: conflito intra
print('--dups orig: campos que diferem entre linhas do mesmo ativo')
for k,v in og.items():
    if len(v)>1:
        d={f:[x[f] for x in v] for f in ['PERIOD.','ÚLTIMA CALIBRAÇÃO','PRÓX. CALIBRAÇÃO','ÁREA','STATUS2','DIRETORIA','SÉRIE','MODELO','TIPO DE MANUTENÇÃO','ESTA NO CONTRATO'] if len({str(x[f]) for x in v})>1}
        print(k,[x['_row'] for x in v],d)
print('=========COMPARA')
import datetime
areadir={s(r['Area']):s(r['Diretoria']) for r in AD}
print(areadir)
pares={}
for k in og:
    if k in ag: pares[k]=(og[k][0],ag[k][0])
pares['EQUIP-ADM-Z11-BL-002']=(og['EQUIP-ADM-Z11-BL-002'][0],ag['SCAL-LC14-Z11-BL-002'][0])
pares['SCAL-LC20-Z35-BL-012']=(og['SCAL-LC20-Z35-BL-012'][0],ag['SCAL-LC20-Z35-BL-001'][0])
print(len(pares))
F=[('FABRICANTE ','FABRICANTE '),('MODELO','MODELO'),('SÉRIE','SÉRIE'),('CAPACID./DIVISÃO','CAPACID./DIVISÃO'),('ERRO MAX.','ERRO MAX.'),('ÁREA','ÁREA'),('LOCALIZAÇÃO','LOCALIZAÇÃO'),('TAG','TAG'),('PERIOD.','PERIOD.'),('ÚLTIMA CALIBRAÇÃO','ÚLTIMA CALIBRAÇÃO'),('PRÓX. CALIBRAÇÃO','PRÓX. CALIBRAÇÃO'),('RESPONSÁVEIS (ENG)','RESPONSÁVEIS (ENG)'),('GERÊNCIA','GERÊNCIA'),('SUPERVISÃO DA ÁREA','SUPERVISÃO DA ÁREA'),('PLANEJAMENTO','PLANEJAMENTO'),('INFORMAÇÕES','INFORMAÇÕES'),('STATUS','OBSERVAÇÕES')]
def norm(v):
    if isinstance(v,str): return v.strip()
    return v
res=defaultdict(list)
for k,(o_,a_) in pares.items():
    for fo,fa in F:
        vo,va=norm(o_[fo]),norm(a_[fa])
        if vo!=va and not(vo in(None,'') and va in(None,'')):
            res[fo].append((a_['TAG'],vo,va))
    # diretoria
    do=o_['DIRETORIA'];da=areadir.get(s(a_['ÁREA']))
    if do!=da: res['DIRETORIA(modelo)'].append((a_['TAG'],do,da))
    if o_['STATUS2']!='ATIVO': res['STATUS2'].append((a_['TAG'],o_['STATUS2'],a_['Manutenível']))
    if a_['Manutenível']!=True: res['Manutenível'].append((a_['TAG'],o_['STATUS2'],a_['Manutenível']))
for f,l in res.items():
    print('##',f,len(l))
    for x in l[:40]: print('  ',x)
# status dias recomputado
print('=========EXTRA')
print(Counter(s(r['ÁREA']) for r in AB if r['TAG']))
print(Counter(s(r['ÁREA']) for r in O17))
dif=0;retro=[];ant=[]
for k,(o_,a_) in pares.items():
    uo,ua=o_['ÚLTIMA CALIBRAÇÃO'],a_['ÚLTIMA CALIBRAÇÃO']
    if uo!=ua:
        if ua<uo: retro.append((a_['TAG'],uo,ua))
        elif ua<o_['PRÓX. CALIBRAÇÃO']-datetime.timedelta(days=60): ant.append((a_['TAG'],uo,o_['PRÓX. CALIBRAÇÃO'],ua,(o_['PRÓX. CALIBRAÇÃO']-ua).days))
    elif o_['PRÓX. CALIBRAÇÃO']!=a_['PRÓX. CALIBRAÇÃO']: print('próx mudou sem última',a_['TAG'])
print('retroagiu',retro);print('antecipadas >60d antes do vencimento',len(ant));[print(' ',x) for x in ant]
# coerência próx = última+periodo
for nm,L,Ud,Pd in [('orig',O17,'ÚLTIMA CALIBRAÇÃO','PRÓX. CALIBRAÇÃO'),('atual',[r for r in AB if r['TAG']],'ÚLTIMA CALIBRAÇÃO','PRÓX. CALIBRAÇÃO')]:
    bad=[]
    for r in L:
        u,p,per=r[Ud],r[Pd],r['PERIOD.']
        if not isinstance(u,datetime.date) or not isinstance(p,datetime.date) or not isinstance(per,(int,float)): bad.append((r['TAG'],u,p,per,'tipo'));continue
        d=(p-u).days
        if abs(d-per)>3: bad.append((r['TAG'],u,p,per,d))
    print(nm,'incoerentes',len(bad),bad[:20])
# tipos de data
for nm,L in [('orig',O17),('atual',AB)]:
    print(nm,Counter(type(r['ÚLTIMA CALIBRAÇÃO']).__name__ for r in L),Counter(type(r['PRÓX. CALIBRAÇÃO']).__name__ for r in L))
# TAG whitespace
for nm,L in [('orig',O17),('atual',AB)]:
    print(nm,'TAG c/ espaço/tab',[repr(r['TAG']) for r in L if isinstance(r['TAG'],str) and r['TAG']!=r['TAG'].strip()])
    print(nm,'vazios',{f:sum(1 for r in L if r[f] in(None,'') and r['TAG']) for f in ['ÁREA','PERIOD.','ÚLTIMA CALIBRAÇÃO','PRÓX. CALIBRAÇÃO','SÉRIE']})
# STATUS dias
print([ (r['TAG'],r['STATUS (DIAS) ']) for r in AB][:3])
