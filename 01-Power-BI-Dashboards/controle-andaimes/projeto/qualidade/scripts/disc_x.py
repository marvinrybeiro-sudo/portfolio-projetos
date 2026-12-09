import sys, openpyxl, warnings, datetime, collections
warnings.filterwarnings("ignore")
p, sheet = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
ws = wb[sheet]
it = ws.iter_rows(min_row=6, values_only=True)
h = [str(x).strip() if x is not None else None for x in next(it)]
ix = {n:i for i,n in enumerate(h) if n}
tag = 'Tag' if 'Tag' in ix else 'TAG'
rows=[]
for r in it:
    if r[ix['FECHAMENTO']] is None: 
        if all(v is None for v in r[:20]): 
            if len(rows)>0 and len(rows)>100000: break
        continue
    rows.append(r)
print("linhas", len(rows))
g=lambda r,c: r[ix[c]]
num=lambda v: v if isinstance(v,(int,float)) else 0
# fechamento x tipo serviço
agg=collections.defaultdict(lambda:[0,0.0,0.0])
for r in rows:
    k=(g(r,'FECHAMENTO').strftime('%Y-%m'), g(r,'TIPO DE SERVIÇO'))
    a=agg[k]; a[0]+=1; a[1]+=num(g(r,'METRAGEM (ml)')); a[2]+=num(g(r,'VALOR (R$)'))
tipos=sorted({k[1] or '' for k in agg})
print("mes |", " | ".join(tipos), "| TOTAL valor")
for m in sorted({k[0] for k in agg}):
    tot=sum(agg[(m,t)][2] for t in tipos if (m,t) in agg)
    print(m, "|", " | ".join(f"{agg[(m,t)][0]}l/{agg[(m,t)][1]:.0f}ml/R${agg[(m,t)][2]:,.0f}" if (m,t) in agg else "-" for t in tipos), f"| {tot:,.0f}")
# tipo x classif x preço
c=collections.Counter((g(r,'TIPO DE SERVIÇO'), g(r,'CLASSIFICAÇÃO'), g(r,'PREÇO (R$/ml)')) for r in rows)
print("\nTIPO x CLASSIF x PRECO"); [print(" ",k,n) for k,n in c.most_common()]
# valor check
bad=[(i,g(r,'METRAGEM (ml)'),g(r,'PREÇO (R$/ml)'),g(r,'VALOR (R$)')) for i,r in enumerate(rows) if isinstance(g(r,'VALOR (R$)'),(int,float)) and isinstance(g(r,'METRAGEM (ml)'),(int,float)) and isinstance(g(r,'PREÇO (R$/ml)'),(int,float)) and abs(g(r,'METRAGEM (ml)')*g(r,'PREÇO (R$/ml)')-g(r,'VALOR (R$)'))>0.01]
print("\nVALOR != MET*PRECO:", len(bad), bad[:5])
nopreco=[(g(r,'TIPO DE SERVIÇO'),g(r,'CLASSIFICAÇÃO'),g(r,'METRAGEM (ml)'),g(r,'VALOR (R$)')) for r in rows if not isinstance(g(r,'PREÇO (R$/ml)'),(int,float))]
print("sem preço:", len(nopreco), collections.Counter((a,b) for a,b,_,_ in nopreco).most_common(5), "valor soma", sum(num(x[3]) for x in nopreco))
# top valores
top=sorted(rows,key=lambda r:-num(g(r,'VALOR (R$)')))[:6]
print("\nTop VALOR:"); [print(" ",g(r,'FECHAMENTO').date(),g(r,tag),g(r,'TIPO DE SERVIÇO'),g(r,'CLASSIFICAÇÃO'),g(r,'METRAGEM (ml)'),g(r,'PREÇO (R$/ml)'),g(r,'VALOR (R$)')) for r in top]
# recobrança repetição por tag+wo
rk=collections.defaultdict(set)
for r in rows:
    if g(r,'TIPO DE SERVIÇO')=='RECOBRANÇA': rk[(str(g(r,tag)).strip(),str(g(r,'WO')).strip(), str(g(r,'DATA INICIO')))].add(g(r,'FECHAMENTO').strftime('%m'))
dist=collections.Counter(len(v) for v in rk.values())
print("\nRECOBRANÇA: chaves tag+wo+inicio:",len(rk)," nº de meses em que aparece:",sorted(dist.items()))
# duplicates within same month
dup=collections.Counter((g(r,'FECHAMENTO'),str(g(r,tag)).strip(),str(g(r,'WO')).strip(),g(r,'TIPO DE SERVIÇO'),g(r,'METRAGEM (ml)'),str(g(r,'DATA INICIO'))) for r in rows)
d=[(k,n) for k,n in dup.items() if n>1]
print("linhas idênticas (fech+tag+wo+tipo+metr+inicio) repetidas:", len(d), "excesso", sum(n-1 for _,n in d), d[:3])
# montagem: data inicio fora do mês do fechamento
def mon(v):
    return v.strftime('%Y-%m') if isinstance(v,datetime.datetime) else None
mm=collections.Counter()
for r in rows:
    if g(r,'TIPO DE SERVIÇO') in ('MONTAGEM','DESMONTAGEM','AJUSTE'):
        di=g(r,'DATA INICIO'); f=g(r,'FECHAMENTO')
        if isinstance(di,datetime.datetime):
            delta=(f.year*12+f.month)-(di.year*12+di.month); mm[delta]+=1
        else: mm['txt']+=1
print("MONTAGEM: meses entre DATA INICIO e FECHAMENTO:", sorted(mm.items(), key=lambda x:str(x[0])))
# recobrança idade
ages=[]
for r in rows:
    if g(r,'TIPO DE SERVIÇO')=='RECOBRANÇA' and isinstance(g(r,'DATA INICIO'),datetime.datetime):
        ages.append((g(r,'FECHAMENTO')-g(r,'DATA INICIO')).days)
ages.sort()
if ages: print("RECOBRANÇA idade (dias fech - inicio): min",ages[0],"mediana",ages[len(ages)//2],"max",ages[-1], " <30:", sum(a<30 for a in ages))
if 'DIRETORIA' in ix: print("DIRETORIA x ÁREA PORTO:", collections.Counter((g(r,'DIRETORIA'), g(r,'ÁREA')) for r in rows if g(r,'ÁREA') in ('PORTO','porto','ASSET INTEGRITY PORTO') or g(r,'DIRETORIA')=='PORTO'))
print("DIRETORIA vazio por mes:", collections.Counter(g(r,'FECHAMENTO').strftime('%m') for r in rows if 'DIRETORIA' in ix and g(r,'DIRETORIA') is None))
