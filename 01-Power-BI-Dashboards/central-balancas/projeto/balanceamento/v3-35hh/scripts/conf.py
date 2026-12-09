import sys,os,collections as C,datetime as dt,re
sys.path.insert(0,os.path.dirname(os.path.abspath('conf.py')) )
sys.stdout.reconfigure(encoding='utf-8')
from dados import *
td=dt.timedelta
print('cab ATIV',list(ati[0].keys()))
print(ati[0])
print('cab BAL',list(bal[0].keys()))
print('cab PES',list(pes[0].keys()))
print('REF',REF,'ATV',len(ATV),C.Counter(a['t'] for a in ATV))
print('P',C.Counter((a['t'],a['P']) for a in ATV))
print('HH',C.Counter((a['t'],a['hh']) for a in ATV))
print('combo',C.Counter((a['t'],a['hh'],r.get('Pessoas'),r.get('Duração')) for a,r in zip(ATV,ati)))
print('recurso',C.Counter(tr(r.get('Recurso')) for r in ati))
print('prox-ult!=P',[(a['n'],str(a['ult']),str(a['prox']),a['P']) for a in ATV if (a['prox']-a['ult']).days!=a['P']])
print('fmt ult tipo',C.Counter(type(a['ult']).__name__ for a in ATV),C.Counter(type(a['prox']).__name__ for a in ATV))
print('prox wd',C.Counter(a['prox'].isoweekday() for a in ATV))
print('prox weekday domingos',[(a['n'],str(a['prox'])) for a in ATV if a['prox'].isoweekday()==7])
print('sab',[(a['n'],str(a['prox'])) for a in ATV if a['prox'].isoweekday()==6])
print('Dia ideal valores',C.Counter(tr(b.get('Dia de parada ideal')) for b in BAL.values()))
print('Classe',C.Counter(a['ideal'][0] for a in ATV))
print('Dia da Semana col x prox', C.Counter((tr(r.get('Dia da Semana')),a['prox'].isoweekday()) for a,r in zip(ATV,ati)))
at=[a for a in ATV if a['prox']<REF];print('atrasadas',len(at),sum(a['hh'] for a in at),C.Counter(a['t'] for a in at),'bal',sum(a['hh'] for a in at if a['t']=='B'),'rota',sum(a['hh'] for a in at if a['t']=='R'))
bv=sum(1 for b in bm if b['PRÓX. CALIBRAÇÃO']<REF);b30=sum(1 for b in bm if REF<=b['PRÓX. CALIBRAÇÃO']<=REF+td(days=30))
pv=sum(1 for p in pm if p['PRÓX. CALIBRAÇÃO']<REF);p30=sum(1 for p in pm if REF<=p['PRÓX. CALIBRAÇÃO']<=REF+td(days=30))
print('situação ref',REF,'bal',len(bm),bv,b30,len(bm)-bv-b30,'pes',len(pm),pv,p30,len(pm)-pv-p30)
print('Conferencia',C.Counter(str(p.get('Conferência data rota')) for p in pm))
rc={n:tr(b.get('Rota dos pesos')) for n,b in BAL.items()}
print('rc',C.Counter('NA' if (v or '').upper()=='NA' else ('vazio' if not v else 'rota') for v in rc.values()), 'dist',len({v for v in rc.values() if v and v.upper()!='NA'}))
# demanda variants
for ini,fim,l in ((REF,REF+td(days=363),'REF+363'),(dt.date(2026,11,9),dt.date(2027,11,7),'S46-S45 (52 sem)'),(REF,dt.date(2027,11,4),'até 04/11/27'),(REF,dt.date(2027,11,3),'até 03/11/27'),(REF,dt.date(2027,11,5),'até 05/11/27'),(REF,dt.date(2027,11,10),'até 10/11')):
    s=C.Counter();n=C.Counter()
    for a in ATV:
        for d in ocorr_modelo(a,fim,ini):
            s[iso(d)]+=a['hh'];n[a['t']]+=a['hh']
    acima=[(fs(k),v) for k,v in sorted(s.items()) if v>39]
    print(l,dict(n),sum(n.values()),'sem',len(s),'>39',len(acima),sum(v-39 for _,v in acima),'pico',max(s.items(),key=lambda x:x[1]))
print('cap 52',52*39,'reg',sum(a['hh']*336/a['P'] for a in ATV)/48)
# viol
V=lambda a:365 if a['P']==336 else 183
rcc={n:v for n,v in rc.items() if v and v.upper()!='NA'}
for fim in (dt.date(2027,11,3),dt.date(2027,11,5)):
    bad=[];occ=0
    for n,r in rcc.items():
        ra=ID[r];ba=ID[n]
        for d in ocorr_modelo(ba,fim):
            occ+=1
            ok=d<=ra['ult']+td(days=V(ra)) or any(x+td(days=10)<=d<=x+td(days=V(ra)) for x in ocorr_modelo(ra,fim))
            if not ok: bad.append((ba['tag'],str(d)))
    print('fim',fim,'viol',len(bad),'de',occ,'balanças',len({b[0] for b in bad}),bad)
for n,r in sorted(rcc.items(),key=lambda x:x[1]):
    a=ID[n];ra=ID[r]
    print(f"{a['tag']:12} P{a['P']} ult {a['ult']} prox {a['prox']} lim {a['lim']} HH{a['hh']} | {r} P{ra['P']} ult {ra['ult']} prox {ra['prox']} val {ra['ult']+td(days=V(ra))} HH{ra['hh']} pesos {ra['npesos']}")
print('ROTAS');
for a in ATV:
    if a['t']=='R': print(a['n'],'P',a['P'],'HH',a['hh'],'ult',a['ult'],'prox',a['prox'],'lim',a['lim'],'per_v',a['per_v'],a['area'],a['dir'],'n',a['npesos'],'dup?',a['tag'])
print('BALANÇAS');
for a in sorted([a for a in ATV if a['t']=='B'],key=lambda a:a['prox']):
    print(a['n'],a['tag'],'P',a['P'],'HH',a['hh'],'prox',a['prox'],a['prox'].strftime('%a'),'lim',a['lim'],a['ideal'],a['area'],a['dir'],rc[a['n']])
