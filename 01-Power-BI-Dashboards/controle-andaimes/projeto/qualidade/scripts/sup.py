import sys, json, re, collections, datetime as dt, warnings, openpyxl
warnings.filterwarnings("ignore")
sys.argv=[sys.argv[0]]+sys.argv[1:]
import importlib.util
spec=importlib.util.spec_from_file_location('p','perfil_andaimes.py'); 
REF,RED,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
sys.argv=[sys.argv[0],REF,RED,'x.json']
p=importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
from openpyxl.utils import column_index_from_string as CI
cfgs={'REFINARIA':dict(arq=REF,aba='FINANCEIRA REFINARIA',fim='BT',fl=8108,ult=7911),
      'REDUCAO':dict(arq=RED,aba='FINANCEIRA REDUÇÃO',fim='BG',fl=606,ult=571)}
d=json.load(open('perfil.json',encoding='utf-8'))
out={}
def wo_norm(v):
    s=p.norm(v).replace(' ','')
    m=re.fullmatch(r'(WO)?(\d{6,})',s)
    return ('WO'+m.group(2)) if m else None
wos={}; tags={}
for n,c in cfgs.items():
    ws=openpyxl.load_workbook(c['arq'],read_only=True,data_only=True)[c['aba']]
    rows=list(ws.iter_rows(min_row=6,max_row=c['ult'],max_col=CI(c['fim']),values_only=True))
    cab=[str(x).strip() if x is not None else '' for x in rows[0]]
    col=lambda nome: next(i for i,h in enumerate(cab) if p.norm(h)==p.norm(nome))
    F,W,T,S,C,V,M,DI,DF,HI,HF,A=[col(x) for x in ['FECHAMENTO','WO','TAG','TIPO DE SERVIÇO','CLASSIFICAÇÃO','VALOR (R$)','METRAGEM (ml)','DATA INICIO','DATA FIM','HORA INÍCIO','HORA FIM','ÁREA']]
    data=[(i,r) for i,r in enumerate(rows[1:],7)]
    o={}
    o['cruz_servico_classif']=collections.Counter(f"{p.norm(r[S])} × {p.norm(r[C])}" for i,r in data).most_common()
    o['top_valor']=[(i,p.norm(r[T]),p.norm(r[W]),p.fmt(r[F]),p.norm(r[S]),r[M],r[V]) for i,r in sorted(data,key=lambda x:-(x[1][V] if p.num(x[1][V]) else 0))[:6]]
    vals=sorted(r[V] for i,r in data if p.num(r[V])); o['mediana_valor']=vals[len(vals)//2]
    o['wo_nao_padrao']=collections.Counter(p.norm(r[W]) for i,r in data if p.util(r[W]) and not wo_norm(r[W])).most_common(15)
    o['wo_so_digitos']=sum(1 for i,r in data if p.util(r[W]) and wo_norm(r[W]) and not p.norm(r[W]).startswith('WO'))
    o['wo_vazia']=sum(1 for i,r in data if not p.util(r[W]))
    o['hora_texto_top']=[collections.Counter(repr(r[h]) for i,r in data if isinstance(r[h],str)).most_common(8) for h in (HI,HF)]
    o['hora_float']=[sum(1 for i,r in data if isinstance(r[h],float)) for h in (HI,HF)]
    o['data_texto_ex']=[(i,repr(r[DF])) for i,r in data if isinstance(r[DF],str)][:5]
    o['data_texto_por_mes']=collections.Counter(p.fmt(r[F]) for i,r in data if isinstance(r[DF],str) or isinstance(r[DI],str)).most_common()
    o['data_hora_0300']=sum(1 for i,r in data if isinstance(r[DI],dt.datetime) and (r[DI].hour,r[DI].minute)==(3,0))
    o['data_hora_outra']=collections.Counter(r[DI].strftime('%H:%M') for i,r in data if isinstance(r[DI],dt.datetime) and (r[DI].hour,r[DI].minute)!=(0,0)).most_common(5)
    o['inicio_antes_2025_por_servico']=collections.Counter(p.norm(r[S]) for i,r in data if (p.como_data(r[DI])[0] or dt.datetime(2100,1,1)).year<2025).most_common()
    o['texto_DF_nao_data']=[(i,repr(r[DF])) for i,r in data if isinstance(r[DF],str) and not p.DATA_TXT.match(r[DF])]
    o['texto_DI_nao_data']=[(i,repr(r[DI])) for i,r in data if r[DI] is not None and not p.como_data(r[DI])[0]]
    if n=='REDUCAO':
        tcol=CI('T')-1
        o['T_coluna1_linhas_nao_zero']=sum(1 for i,r in data if p.num(r[tcol]) and r[tcol]!=0)
        o['T_coluna1_soma']=sum(r[tcol] for i,r in data if p.num(r[tcol]))
    # dominio x validacao
    dom={}
    for nome,ci in (('TIPO DE SERVIÇO',S),('CLASSIFICAÇÃO',C),('TIPO DE ANDAIME',col('TIPO DE ANDAIME')),('ÁREA',A),('SOLICITANTE',col('SOLICITANTE'))):
        lista={p.norm(x) for x in d['validacao'].get(nome,[])}
        cnt=collections.Counter(p.norm(r[ci]) for i,r in data if p.util(r[ci]))
        fora=[(k,v) for k,v in cnt.most_common() if k not in lista]
        dom[nome]=dict(valores=len(cnt),fora=len(fora),linhas_fora=sum(v for k,v in fora),ex=fora[:12],
                       lista_nao_usada=sorted(lista-set(cnt))[:30])
    o['dominio']=dom
    # sobreposicao normalizada
    wos[n]=collections.defaultdict(list); tags[n]=collections.defaultdict(list)
    for i,r in data:
        k=wo_norm(r[W])
        if k: wos[n][k].append((i,p.fmt(r[F]),p.norm(r[S]),r[M]))
        if p.util(r[T]): tags[n][p.sem_acento(p.norm(r[T])).replace(' ','')].append((i,p.fmt(r[F]),p.norm(r[S]),r[M]))
    mm={k:sorted({x[1] for x in v}) for k,v in wos[n].items()}
    o['wo_validas']=len(mm); o['wo_validas_varios_meses']=sum(1 for v in mm.values() if len(v)>1)
    o['wo_meses_dist']=collections.Counter(len(v) for v in mm.values()).most_common()
    out[n]=o
a,b='REFINARIA','REDUCAO'
iw=sorted(set(wos[a])&set(wos[b])); it=sorted(set(tags[a])&set(tags[b]))
out['sobrep_wo']=dict(n=len(iw),ex=[(k,wos[a][k][:3],wos[b][k][:3]) for k in iw[:10]])
out['sobrep_tag']=dict(n=len(it),ex=[(k,tags[a][k][:3],tags[b][k][:3]) for k in it[:10]])
json.dump(out,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=str)
