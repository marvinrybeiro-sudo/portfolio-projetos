"""Na CÓPIA do controle: PERIOD. de A-3 (linha 28) e A-8 (linha 31) de 153 para 168 em BALANÇAS - GERAL; atualiza os valores em cache de PRÓX. CALIBRAÇÃO (+15) e STATUS (DIAS) (+15)."""
import zipfile, re, sys, os, shutil
P = sys.argv[1]
T = P + '.tmp'
zi = zipfile.ZipFile(P)
S = 'xl/worksheets/sheet2.xml'
s = zi.read(S).decode('utf-8')
for r in (28, 31):
    ant = s
    s = re.sub(rf'(<c r="I{r}" s="8"><v>)153(</v>)', r'\g<1>168\2', s)
    assert s != ant
    for col in ('K', 'L'):
        m = re.search(rf'(<c r="{col}{r}"[^>]*>.*?<v>)(\d+)(</v>)', s, re.S)
        s = s[:m.start()] + m.group(1) + str(int(m.group(2)) + 15) + m.group(3) + s[m.end():]
with zipfile.ZipFile(T, 'w') as zo:
    for it in zi.infolist():
        zo.writestr(it, s.encode('utf-8') if it.filename == S else zi.read(it.filename), compress_type=it.compress_type)
zi.close()
shutil.move(T, P)
print('ok')
