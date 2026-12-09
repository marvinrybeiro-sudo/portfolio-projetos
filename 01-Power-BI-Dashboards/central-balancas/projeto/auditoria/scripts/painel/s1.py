import sys
sys.path.insert(0,r'c:\Users\usuario\Downloads\CentralBalancas\auditoria\scripts')
import xl,pickle
d=xl.load(r'c:\Users\usuario\Downloads\CentralBalancas\db_original_auditar.xlsx')
pickle.dump(d,open('o.pkl','wb'))
for n,r in d.items():
    print(n,len(r))
    for rn,x in r[:3]: print('  ',rn,{k:v for k,v in list(x.items())[:40]})
