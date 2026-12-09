import sys,collections as C,datetime as dt
import xl
P=r'C:\Users\usuario\Downloads\CentralBalancas\CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx'
wb=xl.WB(P)
def tr(v):
    if v is None: return None
    s=str(v).replace('\xa0',' ').strip()
    return s if s else None
def ehm(v):
    if v is None: return True
    if isinstance(v,bool): return v
    if isinstance(v,(int,float)): return v!=0
    T=tr(v)
    if T is None: return True
    T=T.upper()
    if T in('NAO','NÃO','N','FALSE','FALSO'): return False
    try: return float(T.replace(',','.'))!=0
    except: return True
_,bal=xl.table(wb,'BALANÇAS - GERAL')
_,pes=xl.table(wb,'PESOS - GERAL')
_,ati=xl.table(wb,'ATIVIDADES')
_,dsv=xl.table(wb,'PESOS DESATIVADOS')
_,are=xl.table(wb,'ÁREAS E DIRETORIAS')
def nar(v):
    v=tr(v)
    if v is None: return None
    s=v.upper()
    for a,b in {'Ç':'C','Á':'A','À':'A','Â':'A','Ã':'A','É':'E','Ê':'E','Í':'I','Ó':'O','Ô':'O','Ú':'U'}.items(): s=s.replace(a,b)
    return {'ELETRODO':'ELETRODOS','CALCINACAO':'CALCINAÇÃO','DIGESTAO':'DIGESTÃO','REDUCAO':'REDUÇÃO'}.get(s,s)
AD={nar(r['Area']):nar(r['Diretoria']) for r in are if tr(r.get('Area'))}
AD.setdefault('ELETRODOS','REDUÇÃO');AD.setdefault('DIGESTÃO','REFINARIA')
