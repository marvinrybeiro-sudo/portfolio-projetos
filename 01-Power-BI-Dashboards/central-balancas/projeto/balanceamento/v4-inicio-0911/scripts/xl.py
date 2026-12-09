"""Leitor stdlib de xlsx."""
import zipfile, re, datetime as dt
import xml.etree.ElementTree as ET
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
M='{%s}'%NS['m']
def col2n(c):
    n=0
    for ch in c: n=n*26+ord(ch)-64
    return n-1
class WB:
    def __init__(s,p):
        s.z=zipfile.ZipFile(p)
        s.ss=[]
        if 'xl/sharedStrings.xml' in s.z.namelist():
            for si in ET.fromstring(s.z.read('xl/sharedStrings.xml')).findall('m:si',NS):
                s.ss.append(''.join(t.text or '' for t in si.iter(M+'t')))
        wb=ET.fromstring(s.z.read('xl/workbook.xml'))
        rel=ET.fromstring(s.z.read('xl/_rels/workbook.xml.rels'))
        rm={r.get('Id'):r.get('Target') for r in rel}
        s.sheets={}
        s.state={}
        for sh in wb.find('m:sheets',NS):
            t=rm[sh.get('{%s}id'%NS['r'])]
            t=t.lstrip('/')
            if not t.startswith('xl/'): t='xl/'+t
            s.sheets[sh.get('name')]=t
            s.state[sh.get('name')]=sh.get('state','visible')
        st=ET.fromstring(s.z.read('xl/styles.xml'))
        nf={int(n.get('numFmtId')):n.get('formatCode') for n in st.findall('m:numFmts/m:numFmt',NS)}
        s.dates=[]
        for x in st.find('m:cellXfs',NS):
            i=int(x.get('numFmtId','0'))
            f=nf.get(i,'')
            s.dates.append(i in (14,15,16,17,22,27,30,36,45,46,47,50,57) or (bool(re.search(r'[dy]',re.sub(r'"[^"]*"|\[[^\]]*\]','',f),re.I))))
    def rows(s,name,formula=False):
        root=ET.fromstring(s.z.read(s.sheets[name]))
        out=[]
        for r in root.find('m:sheetData',NS):
            d={}
            for c in r:
                ref=c.get('r'); col=col2n(re.match(r'[A-Z]+',ref).group())
                t=c.get('t'); v=c.find('m:v',NS); f=c.find('m:f',NS)
                val=None
                if t=='s' and v is not None: val=s.ss[int(v.text)]
                elif t=='inlineStr': val=''.join(x.text or '' for x in c.iter(M+'t'))
                elif t in('str','e'): val=v.text if v is not None else None
                elif t=='b': val=bool(int(v.text))
                elif v is not None:
                    val=float(v.text)
                    if s.dates[int(c.get('s','0'))] and val>59:
                        val=dt.date(1899,12,30)+dt.timedelta(days=int(val))
                if formula and f is not None:
                    d[col]=(val,f.text)
                elif val is not None: d[col]=val
            out.append((int(r.get('r')),d))
        return out
def table(wb,name,hdr=None):
    rows=wb.rows(name)
    if hdr is None: hdr=0
    h=rows[hdr][1]
    cols={i:str(v).strip() for i,v in h.items()}
    res=[]
    for rn,d in rows[hdr+1:]:
        res.append({'_row':rn,**{cols.get(i,f'_c{i}'):v for i,v in d.items()}})
    return [cols[i] for i in sorted(cols)],res
