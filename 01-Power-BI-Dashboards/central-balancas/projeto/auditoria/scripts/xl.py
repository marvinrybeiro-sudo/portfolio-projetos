import zipfile,re,datetime
import xml.etree.ElementTree as ET
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
def col(ref):
    s=re.match(r'[A-Z]+',ref).group();n=0
    for c in s:n=n*26+ord(c)-64
    return n-1
def load(path):
    z=zipfile.ZipFile(path)
    ss=[]
    if 'xl/sharedStrings.xml' in z.namelist():
        for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS):
            ss.append(''.join(t.text or '' for t in si.iter('{%s}t'%NS['m'])))
    st=ET.fromstring(z.read('xl/styles.xml'))
    nf={int(n.get('numFmtId')):n.get('formatCode') for n in st.iter('{%s}numFmt'%NS['m'])}
    xfs=[int(x.get('numFmtId')) for x in st.find('m:cellXfs',NS)]
    def isdate(i):
        f=xfs[i]
        if f in(14,15,16,17,22) or 45<=f<=47: return True
        c=nf.get(f,'')
        return bool(re.search(r'[dmy]',re.sub(r'"[^"]*"|\[[^\]]*\]','',c).lower())) and f>=164
    wb=ET.fromstring(z.read('xl/workbook.xml'))
    rels={r.get('Id'):r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
    out={}
    for s in wb.find('m:sheets',NS):
        t=rels[s.get('{%s}id'%NS['r'])];t=t.lstrip('/');t=t if t.startswith('xl/') else 'xl/'+t
        rows=[]
        for row in ET.fromstring(z.read(t)).iter('{%s}row'%NS['m']):
            r={}
            for c in row.findall('m:c',NS):
                v=c.find('m:v',NS);ty=c.get('t')
                if ty=='inlineStr': val=''.join(x.text or '' for x in c.iter('{%s}t'%NS['m']))
                elif v is None: continue
                elif ty=='s': val=ss[int(v.text)]
                elif ty in('str','e'): val=v.text
                elif ty=='b': val=bool(int(v.text))
                else:
                    val=float(v.text)
                    if isdate(int(c.get('s') or 0)): val=datetime.date(1899,12,30)+datetime.timedelta(days=val)
                    elif val==int(val): val=int(val)
                r[col(c.get('r'))]=val
            rows.append((int(row.get('r')),r))
        out[s.get('name')]=rows
    return out
