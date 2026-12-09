import sys, re, ast
sys.stdout.reconfigure(encoding='utf-8')
for arq in sys.argv[1:]:
    print('==', arq)
    for l in sorted(open(arq, encoding='utf8').read().splitlines()):
        m = re.match(r"(\S+) (\S+) X (\d+) s (\d+) (\d+)s inv ([\d.]+) custo ([\d.]+) (\{.*\})", l)
        if not m:
            if not l.startswith('FIM'):
                print(l[:220])
            continue
        d = ast.literal_eval(m.group(8))
        print(m.group(1), m.group(2), 'X', m.group(3), 's', m.group(4), 'inv', m.group(6), 'custo', m.group(7), 'sem>', d['acima'], 'ex', d['ex_sem'], 'pico', d['pico'], 'dias>', d['dias_ac'], 'exd', d['ex_dia'], 'vio', d['vio'], 'mov', d['mov'], 'med', d['med'], 'max', d['mx'], 'id', d['ideal'], 'zera', d['zera'], 'hh', d['hh52'])
