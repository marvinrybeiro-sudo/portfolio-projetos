import json,glob,sys,os
sys.path.insert(0,'.')
sys.stdout.reconfigure(encoding='utf-8')
out={}
for f in glob.glob(os.environ.get('RESDIR','res2')+'/*.json'):
    r=json.load(open(f,encoding='utf8'))
    m=r['m']
    if m['vio'] or m['acima_longo'] or r['cap']!=39 or not r['sab'] or r['a2'] or m['passa'] or m['plim']: continue
    i=int(m['ideal'].split('/')[0])
    if i!=33 or r.get('X',11)<int(os.environ.get('XMIN','0')): continue
    for k,ch in (('A',(m['zera_i'],m['movidas'],m['de_med']*m['movidas'],m['excesso_dia'])),('C',(m['zera_i'],m['excesso_dia']+3*m['movidas']+m['de_med']*m['movidas'],))):
        if k not in out or ch<out[k][0]: out[k]=(ch,f.replace(chr(92),'/'),m)
for k,v in out.items(): print(k,v[1],{x:y for x,y in v[2].items() if x not in('passa','plim')})
json.dump({k:v[1] for k,v in out.items()},open(os.environ.get('MELHOR','melhor.json'),'w'))
