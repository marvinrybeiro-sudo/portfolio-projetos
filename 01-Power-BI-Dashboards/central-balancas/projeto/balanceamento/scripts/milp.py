"""MILP (scipy/HiGHS) do balanceamento v5: início 07/12/2026, 35 HH/semana, 7 HH/dia, seg-sex, 730 dias, dia de parada obrigatório.
Carga periódica (ciclo de 336 dias = 48 semanas) => vale para 3 ciclos. 6 atividades podem passar da Próx. Serviço (RELAX).
Uso: PYTHONPATH=<lib> python milp.py <modo> <saida.json> ; modo: A (com preferências) | A0 (sem preferências)
Ambiente: T1, T2 (segundos de cada etapa), XATR (semana limite das atrasadas, padrão 60), RELAX_DIAS."""
import os, sys, json, time, math
RELAX_LIST = 'AR-LC05-INST-Z21-009,AR-LC05-INST-Z21-010,AR-LC05-INST-Z21-011,AR-LC05-INST-Z21-012,AR-LC05-INST-Z21-013,SCAL-LC11-Z05-BL-003'
AUT = RELAX_LIST.split(',')
os.environ.setdefault('RELAX', RELAX_LIST)
os.environ.setdefault('RELAX_DIAS', '35')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import milp, LinearConstraint, Bounds
from scipy.sparse import lil_matrix, csr_matrix
from modelo4 import *

MODO = sys.argv[1]
SAIDA = sys.argv[2]
T1 = float(os.environ.get('T1', '120'))
T2 = float(os.environ.get('T2', '240'))
CICLO = 336
SEMC = 48
PREF_ON = MODO == 'A'
dom = [dominio(it, int(os.environ.get('XATR', '60')), 168, 83) for it in ITENS]
assert all(dom), [ITENS[k]['rotulo'] for k, d in enumerate(dom) if not d]
off = []
n = 0
for k in range(len(ITENS)):
    off.append(n)
    n += len(dom[k])
NX = n
idx = {(k, d): off[k] + i for k in range(len(ITENS)) for i, d in enumerate(dom[k])}
# variáveis extras: z (semana das atrasadas), folgas de distribuição, u de preferência
Z = NX
nxt = NX + 1
pares = list(PARES)
U = {}
if PREF_ON:
    for j in range(len(pares)):
        U[j] = nxt
        nxt += 1
parada_dias = sorted({it['parada'] for it in ITENS if it['fixo']})
OCC = C.Counter()
for it in ITENS:
    if it['fixo']:
        OCC[it['parada']] += CICLO / it['P'] * it['n']
META = {d: math.ceil(4 * v / SEMC) for d, v in OCC.items()}
S = {}
if PREF_ON:
    for d in parada_dias:
        for w in range(SEMC):
            S[(d, w)] = nxt
            nxt += 1
NV = nxt
DROP = os.environ.get('DROP', '').split(',')
ELAS = {}
rows = []   # (dict col->coef, lo, hi)


def add(coefs, lo, hi):
    rows.append((coefs, lo, hi))


# uma data por item
for k in range(len(ITENS)):
    add({off[k] + i: 1.0 for i in range(len(dom[k]))}, 1, 1)
# carga por dia e por semana (periódica)
dia = [dict() for _ in range(CICLO)]
sem = [dict() for _ in range(SEMC)]
dist = {(d, w): dict() for d in parada_dias for w in range(SEMC)}
REL = os.environ.get('REL', 'a')
bd_next = lambda x: x + 1 if wd(x) < 5 else x + 3     # próximo dia útil
RR = {}   # (k, e) -> coluna da operação de relatório (leitura b)
def bdays(a, b):
    return [e for e in range(a, b + 1) if wd(e) <= 5]
for k, it in enumerate(ITENS):
    if it['doisd'] and REL in ('b', 'm'):
        for e in bdays(min(dom[k]) + 1, max(dom[k]) + 8):
            RR[(k, e)] = nxt
            nxt += 1
NXTRA = nxt
def carga(c, x, hh, P, cnt_week=True):
    for j in range(CICLO // P):
        y = (x + j * P) % CICLO
        dia[y][c] = dia[y].get(c, 0) + hh
        w = ((x + j * P) // 7) % SEMC
        sem[w][c] = sem[w].get(c, 0) + hh
for k, it in enumerate(ITENS):
    P = it['P']
    for d in dom[k]:
        c = idx[(k, d)]
        if it['doisd']:
            carga(c, d, 7.0, P)
            if REL == 'a':
                carga(c, bd_next(d), it['hh'] - 7.0, P)
        else:
            carga(c, d, it['hh'], P)
        if it['fixo']:
            for j in range(CICLO // P):
                w = ((d + j * P) // 7) % SEMC
                for a in range(4):
                    ww = (w - a) % SEMC
                    dist[(it['parada'], ww)][c] = dist[(it['parada'], ww)].get(c, 0) + it['n']
for (k, e), c in RR.items():
    carga(c, e, ITENS[k]['hh'] - 7.0, ITENS[k]['P'])
for x in range(CICLO):
    if dia[x] and 'dia' not in DROP:
        if 'elastic' in DROP:
            dia[x][nxt] = -1.0
            ELAS[x] = nxt
            nxt += 1
        add(dia[x], 0, LIM_DIA)
for w in range(SEMC):
    if sem[w] and 'sem' not in DROP:
        add(sem[w], 0, CAP)
# ordem de validade (rígida) e preferência dos 10 dias
for j, (r, b, V) in enumerate(pares):
    for R in dom[r]:
        bad = [B for B in dom[b] if viol_par(R, ITENS[r]['ult'], V, B, ITENS[b]['P']) > 0]
        if bad and 'pares' not in DROP:
            co = {idx[(b, B)]: 1.0 for B in bad}
            co[idx[(r, R)]] = 1.0
            add(co, 0, 1)
        if PREF_ON:
            nb = [B for B in dom[b] if not pref_ok_f(R, B, ITENS[b]['P'])] if False else None
            nb = [B for B in dom[b] if not (10 <= (B - R) % ITENS[b]['P'] <= 16)]
            if nb:
                co = {idx[(b, B)]: 1.0 for B in nb}
                co[idx[(r, R)]] = 1.0
                co[U[j]] = -1.0
                add(co, -np.inf, 1)
# distribuição (preferência): janelas de 4 semanas
if PREF_ON:
    for (d, w), co in dist.items():
        if co:
            co = dict(co)
            co[S[(d, w)]] = -1.0
            add(co, 0, META[d])
if REL in ('b', 'm'):
    for k, it in enumerate(ITENS):
        if not it['doisd']:
            continue
        es = [e for (kk, e) in RR if kk == k]
        add({RR[(k, e)]: 1.0 for e in es}, 1, 1)
        for d in dom[k]:
            ok = bdays(d + 1, d + 9)
            ok = ok[:5] if REL == 'b' else [e for e in ok if e <= d + 8 - wd(d)]   # m: até a 1ª segunda seguinte, inclusive
            bad = [e for e in es if e not in ok]
            co = {RR[(k, e)]: 1.0 for e in bad}
            co[idx[(k, d)]] = 1.0
            add(co, 0, 1)
# z >= semana das atrasadas
for k in LATE:
    co = {idx[(k, d)]: d // 7 for d in dom[k]}
    co[Z] = -1.0
    add(co, -np.inf, 0)
NV = nxt
# custos
cmove = np.zeros(NV)
cpass = np.zeros(NV)
for k, it in enumerate(ITENS):
    for d in dom[k]:
        c = idx[(k, d)]
        if not it['atras'] and not it.get('aguarda') and d != it['prox']:
            cmove[c] += (1.0 + 0.1 * abs(d - it['prox']) / 7) * it['n']
        if it['id'] in RELAX and d > it['prox']:
            cpass[c] += (d - it['prox']) * it['n'] * (1 if it['id'] in AUT else 1000)
        if d in FER_I:
            cmove[c] += 0.5 * it['n']
        if it.get('aguarda') or it['atras']:
            cmove[c] += 0.01 * it['hh'] * (d // 7)


def construir():
    A = lil_matrix((len(rows), NV))
    lo = np.zeros(len(rows))
    hi = np.zeros(len(rows))
    for i, (co, l, h) in enumerate(rows):
        for c, v in co.items():
            A[i, c] = v
        lo[i], hi[i] = l, h
    return csr_matrix(A), lo, hi


A, lo, hi = construir()
integ = np.ones(NV)
integ[Z] = 0
for s_ in S.values():
    integ[s_] = 0
bounds_lo = np.zeros(NV)
bounds_hi = np.ones(NV)
bounds_hi[Z] = 200
for s_ in S.values():
    bounds_hi[s_] = 50
print('variáveis', NV, 'linhas', len(rows), flush=True)


def resolver(c, tl, extra=None, gap=0.0):
    cons = [LinearConstraint(A, lo, hi)]
    if extra:
        cons += extra
    t = time.time()
    r = milp(c, constraints=cons, integrality=integ, bounds=Bounds(bounds_lo, bounds_hi), options={'time_limit': tl, 'mip_rel_gap': gap, 'presolve': True})
    print('  status', r.status, r.message[:70], 'obj', r.fun, f'{time.time() - t:.0f}s', flush=True)
    return r


def extrair(x):
    return {ITENS[k]['id']: next(d for d in dom[k] if x[idx[(k, d)]] > 0.5) for k in range(len(ITENS))}


# Etapa 1: viabilidade + menor passagem da Próx. Serviço
if 'elastic' in DROP:
    ce = np.zeros(NV)
    for c in ELAS.values():
        ce[c] = 1.0
    bounds_hi[list(ELAS.values())] = 50
    re_ = resolver(ce, T1)
    xs = extrair(re_.x)
    tot = sum(re_.x[c] for c in ELAS.values())
    print('excesso diário mínimo (HH somados):', tot)
    for xday, c in ELAS.items():
        if re_.x[c] > 1e-6:
            print('  dia do ciclo', xday, str(i2d(xday)), NOMED[wd(xday)], 'excesso', re_.x[c])
    json.dump({'A': xs}, open(SAIDA, 'w'))
    sys.exit(0)
print('Etapa 1: viabilidade e passagens', flush=True)
r1 = resolver(cpass, T1)
if r1.x is None:
    print('SEM SOLUÇÃO na etapa 1 (status', r1.status, ')')
    json.dump({'status': 'inviavel_ou_tempo', 'etapa': 1, 'msg': r1.message}, open(SAIDA, 'w'))
    sys.exit(3)
pass1 = float(cpass @ r1.x)
print('passagem mínima (dias x atividades):', pass1, flush=True)
# Etapa 2: com passagem <= etapa 1 (+0,5), min z; depois custo
ext = [LinearConstraint(csr_matrix(cpass.reshape(1, -1)), -np.inf, pass1 + 0.5)]
cz = np.zeros(NV)
cz[Z] = 1.0
print('Etapa 2: atrasadas zeram cedo', flush=True)
cv = np.zeros(NV)
for k in LATE:
    if ITENS[k]['t'] == 'B' and ITENS[k]['venc']:
        for d in dom[k]:
            cv[idx[(k, d)]] += d // 7
if os.environ.get('VENC_FIRST'):
    cv2 = np.zeros(NV)
    for k in LATE:
        it = ITENS[k]
        if it['venc']:
            for d in dom[k]:
                cv2[idx[(k, d)]] += d * it['n']
    print('Etapa 2a: vencidas e atrasadas reais o mais cedo possível', flush=True)
    r2a = resolver(cv2, T2 / 3, ext)
    v2a = float(cv2 @ r2a.x)
    print('soma de dias das vencidas =', v2a, flush=True)
    ext = ext + [LinearConstraint(csr_matrix(cv2.reshape(1, -1)), -np.inf, v2a + 0.5)]
    cv = np.zeros(NV)
r2 = resolver(cz + 0.02 * cv + 0.0001 * cmove, T2 / 2, ext)
z2 = float(r2.x[Z]) if r2.x is not None else None
print('z =', z2, flush=True)
ext2 = ext + [LinearConstraint(csr_matrix(cz.reshape(1, -1)), -np.inf, (z2 if z2 is not None else 200) + 0.5)]
cpen = cmove.copy()
if PREF_ON:
    for j, c in U.items():
        cpen[c] = 3.0
    for c in S.values():
        cpen[c] = 1.0
print('Etapa 3: movimentos e preferências', flush=True)
r3 = resolver(cpen, T2 / 2, ext2)
x = r3.x if r3.x is not None else r2.x
A_ = extrair(x)
Rr = {}
for (k, e), c in RR.items():
    if x[c] > 0.5:
        Rr[ITENS[k]['id']] = e
json.dump({'A': A_, 'R': Rr, 'm': {'pass': pass1, 'z': z2, 'modo': MODO, 'rel': REL}, 'inv': 0, 'custo': float(cpen @ x)}, open(SAIDA, 'w'))
print('gravado', SAIDA)
