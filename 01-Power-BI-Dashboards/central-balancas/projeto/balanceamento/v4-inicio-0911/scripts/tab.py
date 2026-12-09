"""Tabela curta de um log do otimizador. Uso: tab.py <log> [log...]"""
import re, sys, ast
sys.stdout.reconfigure(encoding='utf-8')
for arq in sys.argv[1:]:
    L = open(arq, encoding='utf8').read().splitlines()
    print('==', arq, len(L))
    for l in sorted(L):
        m = re.match(r"(CAD )?(\S+) X (\d+) seed (\d+) custo ([\d.]+).*?(\{.*\})", l)
        if not m:
            if not l.startswith('FIM'):
                print(l[:200])
            continue
        d = ast.literal_eval(m.group(6))
        print(m.group(2), 'X', m.group(3), 's', m.group(4), 'custo', m.group(5), 'acima', d['acima_longo'], 'vio', d['vio'], 'mov', d['movidas'], 'med', d['de_med'], 'max', d['de_max'], d['ideal'], 'zera', d['zera'], 'd>7', d['dias_acima7'], 'maxd', d['maxdia'], 'exc', d['excesso_dia'], 'hh', d['hh52'], 'pico', d['pico'])
