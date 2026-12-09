import sys, openpyxl, warnings
warnings.filterwarnings("ignore")
p, sheet = sys.argv[1], sys.argv[2]; rws=[int(x) for x in sys.argv[3].split(",")]; maxc=int(sys.argv[4])
wb = openpyxl.load_workbook(p, read_only=True, data_only=False)
ws = wb[sheet]
for r in rws:
    row = next(ws.iter_rows(min_row=r, max_row=r, max_col=maxc, values_only=True))
    print(r, [(j,str(v)[:160]) for j,v in enumerate(row,1) if v is not None])
print(wb.calculation.calcMode if wb.calculation else None, getattr(wb.calculation,'fullCalcOnLoad',None))
