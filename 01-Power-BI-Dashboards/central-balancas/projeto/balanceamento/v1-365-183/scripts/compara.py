import csv,sys,os,json,subprocess,datetime as dt,collections as C
sys.stdout.reconfigure(encoding='utf-8')
D=dt.date.fromisoformat
td=dt.timedelta
INI=D('2026-11-09')
nomes={'A':'A - mínimo movimento','B':'B - máximo dia ideal','C':'C - dia ideal + dias menos cheios (recomendado)'}
sai=[]
for c,n in nomes.items():
    o=subprocess.run(['python','-I','verifica.py',f'../cenario_{c}.csv'],capture_output=True,text=True,encoding='utf-8').stdout
    j=json.loads([l for l in o.splitlines() if l.startswith('JSON')][0][5:])
    L=list(csv.DictReader(open(f'../cenario_{c}.csv',encoding='utf-8-sig'),delimiter=';'))
    s=C.Counter(); dat=C.Counter()
    for l in L:
        x=D(l['Data proposta'])
        while x<INI+td(days=364):
            s[(x-INI).days//7]+=float(l['HH'])
            dat[x]+=1
            x+=td(days=int(l['Período (dias)']))
    fut=[l for l in L if l['Situação em 06/11']=='Futura' and l['Data proposta']!=l['Data atual (Próx. Serviço)']]
    razao=[(( D(l['Data proposta'])-D(l['Último serviço'])).days/int(l['Período (dias)']),l['TAG'][:22],(D(l['Data proposta'])-D(l['Último serviço'])).days,l['Período (dias)']) for l in fut]
    j['menor_intervalo']=min(razao)
    j['sem_ge38']=sum(1 for w in range(52) if s[w]>=38)
    j['feriados']={str(k):dat[k] for k in (D('2026-11-15'),D('2026-11-20'),D('2026-12-25'),D('2027-01-01')) if dat[k]}
    j['rotas_mov']=sum(1 for l in fut if l['Tipo']!='Balança'); j['bal_mov']=sum(1 for l in fut if l['Tipo']=='Balança')
    j['primeiras_sab']=sum(1 for l in L if l['Dia proposto']=='sáb')
    print(c,json.dumps(j,ensure_ascii=False))
    sai.append((n,j))
linhas=[('Medida','Situação atual (cadência da planilha)')+tuple(n for n,_ in sai)]
cam=[('Semanas acima de 39 HH (52 sem.)','19','semanas_acima'),('Pico semanal (HH)','126 (2027-S36)','pico'),('HH em 52 semanas','1.624 + 304,5 atrasadas = 1.928,5','hh52'),('Atividades futuras movidas (de 53)','0','movidas'),('Só trocam o dia, na mesma semana','0','so_dia'),('Deslocamento médio (sem.)','0','desl_med'),('Deslocamento máximo (sem.)','0','desl_max'),('Dia ideal atendido (fixos + par/ímpar)','16/33','ideal'),('Violações de validade','17 de 62','violacoes'),('Passam da Próx. Serviço atual','0 (42 já atrasadas)','passa_prox'),('Passam de PRÓX. CALIBRAÇÃO (balança)','','passa_lim'),('Semana em que as atrasadas zeram','sem data','zera'),('Última balança vencida atendida','sem data','ultima_vencida'),('Dias com mais de 7 HH (14 HH = 7+7)','','dias_acima7'),('Maior dia (HH)','','maior_dia'),('HH em sábado','','hh_sab'),('Semanas com 38 HH ou mais','','sem_ge38')]
for tit,atual,k in cam:
    linhas.append((tit,atual)+tuple(j[k] for _,j in sai))
with open('../comparativo.csv','w',newline='',encoding='utf-8-sig') as f:
    csv.writer(f,delimiter=';').writerows(linhas)
