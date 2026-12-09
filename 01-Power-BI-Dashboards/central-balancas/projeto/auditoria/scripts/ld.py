import pickle,sys
sys.path.insert(0,'.')
o,a=pickle.load(open('d.pkl','rb'))
def tab(d,name,maxrow=None):
    rows=d[name];h=rows[0][1];hdr=[h.get(i) for i in range(max(h)+1)]
    out=[]
    for rn,r in rows[1:]:
        if maxrow and rn>maxrow: break
        if not r: continue
        rec={hdr[i]:r.get(i) for i in range(len(hdr)) if hdr[i] is not None}
        rec['_row']=rn;out.append(rec)
    return out
O17=tab(o,'BALANÇAS - LEVANTAMENTO CONTRATADAC',79)
O13=tab(o,'PESOS - LEVANTAMENTO CONTRATADAC',332)
AB=tab(a,'BALANÇAS - GERAL');AP=tab(a,'PESOS - GERAL')
APD=tab(a,'PESOS DESATIVADOS');ABD=tab(a,'BALANÇAS DESATIVADOS')
AA=tab(a,'ATIVIDADES');AD=tab(a,'ÁREAS E DIRETORIAS')
