"""Qualidade do de/para SOLICITANTE -> C.C (FUNCAO) -> DIRETORIA (Base geral, aba Planilha2 E:G desde a linha 5)
contra os solicitantes das tabelas cruas 2026. Uso: python -I depara.py <pasta com bg.json e raw.json>"""
import sys, os, json, unicodedata
from collections import Counter, defaultdict
P = sys.argv[1]
d = json.load(open(os.path.join(P, 'bg.json'), encoding='utf-8'))
raw = json.load(open(os.path.join(P, 'raw.json'), encoding='utf-8'))
def n(v): return ' '.join(str(v).replace('\xa0', ' ').split()).upper() if v is not None else ''
def na(v): return ''.join(c for c in unicodedata.normalize('NFKD', n(v)) if not unicodedata.combining(c))
def val(v):
    try: return float(v)
    except: return 0.0
lin = [(int(r), row) for r, row in d['Planilha2']['rows'].items() if int(r) > 5 and row.get('E')]
print('Planilha2: linhas', len(lin))
exato = Counter(row['E'] for _, row in lin)
nome = defaultdict(set); func_dir = defaultdict(set)
for r, row in lin:
    nome[n(row['E'])].add(n(row.get('F'))); func_dir[n(row.get('F'))].add(n(row.get('G')))
print('nomes com espaco na borda:', sum(1 for _, row in lin if row['E'] != row['E'].strip()))
print('nomes duplicados apos aparar:', {k: v for k, v in Counter(n(row['E']) for _, row in lin).items() if v > 1})
print('mesmo nome -> C.C diferente:', {k: v for k, v in nome.items() if len(v) > 1})
print('C.C -> DIRETORIA (todas):', {k: sorted(v) for k, v in func_dir.items()})
print('C.C com mais de uma DIRETORIA:', {k: v for k, v in func_dir.items() if len(v) > 1})
grupos = defaultdict(set)
for k in nome: grupos[na(k)].add(k)
print('grafias (acento):', {k: v for k, v in grupos.items() if len(v) > 1})
# cobertura
mapa_trim = {n(row['E']): n(row.get('F')) for _, row in lin}
mapa_exato = {}
for _, row in lin: mapa_exato.setdefault(row['E'].upper(), n(row.get('F')))   # PROCV: 1a ocorrencia, sem aparar
mapa_acento = {na(k): v for k, v in mapa_trim.items()}
for org, cs, cv in (('REF', 'L', 'Q'), ('RED', 'N', 'S')):
    S = defaultdict(lambda: [0, 0.0]); ex = Counter()
    for r in raw[org]['rows']:
        k = n(r.get(cs)); S[k][0] += 1; S[k][1] += val(r.get(cv))
        ex[(r.get(cs) or '').upper() in mapa_exato] += 1
    tot = sum(v[0] for v in S.values()); totv = sum(v[1] for v in S.values())
    sem = {k: v for k, v in S.items() if k not in mapa_trim}
    sem_ac = {k: v for k, v in sem.items() if na(k) not in mapa_acento}
    print('\n%s: solicitantes distintos (aparados) %d, linhas %d, R$ %.2f' % (org, len(S), tot, totv))
    print('  PROCV exato (sem aparar, como a planilha faz): linhas casadas %d / %d' % (ex[True], tot))
    print('  sem C.C (aparando espacos): %d nomes, %d linhas, R$ %.2f' % (len(sem), sum(v[0] for v in sem.values()), sum(v[1] for v in sem.values())))
    print('  sem C.C mesmo ignorando acento: %d nomes, %d linhas' % (len(sem_ac), sum(v[0] for v in sem_ac.values())))
    for k, v in sorted(sem.items(), key=lambda x: -x[1][1]): print('    %-28s %5d %12.2f' % (k, v[0], v[1]))
