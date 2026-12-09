import sys, openpyxl, warnings, datetime, collections, json
warnings.filterwarnings("ignore")
p, sheet, hdr, lastcol = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
ws = wb[sheet]
rows = ws.iter_rows(min_row=hdr, max_col=lastcol, values_only=True)
header = list(next(rows))
data=[]; empty=0; rn=hdr
for r in rows:
    rn+=1
    if all(v is None or (isinstance(v,str) and v.strip()=="") for v in r):
        empty+=1
        if empty>300: break
        continue
    empty=0
    data.append((rn,r))
print("linhas não vazias:", len(data), "ultima linha:", data[-1][0] if data else None)
def kind(v):
    if v is None: return "vazio"
    if isinstance(v,str) and v.startswith("#") and v.endswith(("!","A","?")) : return "erro"
    return type(v).__name__
out={}
for j,h in enumerate(header):
    vals=[r[j] if j<len(r) else None for _,r in data]
    kinds=collections.Counter(kind(v) for v in vals)
    nn=[v for v in vals if v is not None and kind(v)!="erro"]
    c=collections.Counter(str(v).strip() if isinstance(v,str) else v for v in nn)
    nums=[v for v in nn if isinstance(v,(int,float))]
    dts=[v for v in nn if isinstance(v,datetime.datetime)]
    info=dict(col=j+1,h=h,kinds=dict(kinds),distintos=len(c))
    if nums: info["min"]=min(nums); info["max"]=max(nums); info["soma"]=round(sum(nums),2)
    if dts: info["dmin"]=str(min(dts)); info["dmax"]=str(max(dts))
    info["top"]=[(str(k)[:40],n) for k,n in c.most_common(int(sys.argv[5]) if len(sys.argv)>5 else 8)]
    print(json.dumps(info,ensure_ascii=False,default=str))
