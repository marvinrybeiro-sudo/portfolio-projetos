import csv,sys,os,collections as C,datetime as dt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modelo import *
L=list(csv.DictReader(open(sys.argv[1],encoding='utf-8-sig'),delimiter=';'))
print('movidas futuras:')
for l in sorted(L,key=lambda l:float(l['Deslocamento (semanas)'])):
    if l['Situação em 06/11']=='Futura' and float(l['Deslocamento (semanas)'])!=0:
        print(' ',l['TAG'][:26],l['Data atual (Próx. Serviço)'],'->',l['Data proposta'],l['Dia proposto'],l['Deslocamento (semanas)'],'ideal',l['Dia ideal'],'HH',l['HH'])
print('2 primeiras semanas:')
for l in L[:16]:
    print(' ',l['Data proposta'],l['Dia proposto'],l['Semana ISO'],l['Tipo'][:4],l['TAG'][:30],'HH',l['HH'],'cert',l['Certificado válido até'],l['Situação em 06/11'])
print('sábado:',[(l['TAG'][:20],l['Data proposta'],l['HH'],l['Situação em 06/11']) for l in L if l['Dia proposto']=='sáb'])
print('P>PERIOD',[(a['tag'],a['P'],a['per_v']) for a in ATV if a['t']=='B' and a['P']>a['per_v'][0]])
print('Períodos PERIOD bal',C.Counter(a['per_v'][0] for a in ATV if a['t']=='B'))
# carga semanal
s=C.Counter()
for l in L:
    x=dt.date.fromisoformat(l['Data proposta'])
    while x<INI+td(days=364):
        s[(x-INI).days//7]+=float(l['HH']); x+=td(days=int(l['Período (dias)']))
print('carga',[s[w] for w in range(52)])
print('min',min(s[w] for w in range(52)),'média',sum(s.values())/52)
print('atrasadas por semana',C.Counter(l['Semana ISO'] for l in L if l['Situação em 06/11']=='Atrasada'))
