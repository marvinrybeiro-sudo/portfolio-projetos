"""Otimizador v4 (recozimento simulado em Python puro).
Uso: otim4.py <X> <iter> <seed> ; pesos por ambiente: M, S, LATE, MK, PREF, DIST, FER; OVER; T0, T1; INIT; TAG; RESDIR; ANT_L, ANT_C.
Regras rígidas viram OVER por HH acima do limite e OVER*7 por violação de validade."""
import sys, os, random, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo4 import *

E = os.environ.get
M, S, LATE_W, MK, PREF, DIST, FER = [float(E(k, v)) for k, v in (('M', '0'), ('S', '0'), ('LATE', '0'), ('MK', '0'), ('PREF', '0'), ('DIST', '0'), ('FER', '0'))]
OVER = float(E('OVER', '1'))
SEMS = 100
FIM = SEMS * 7
# metas de concentração: balanças do mesmo dia de parada em 4 semanas seguidas
OCC = C.Counter()
for it in ITENS:
    if it['fixo']:
        OCC[it['parada']] += 336 / it['P'] * it['n']
META = {d: math.ceil(4 * v / 48) for d, v in OCC.items()}


def pref_ok(R, B, Pb):
    o = (B - R) % Pb
    return 10 <= o <= 16


def resolve(X, iters, seed):
    rnd = random.Random(seed)
    dom = [dominio(it, X, int(E('ANT_L', '84')), int(E('ANT_C', '42'))) for it in ITENS]
    vaz = [ITENS[k]['rotulo'] for k, d in enumerate(dom) if not d]
    if vaz:
        print('INVIAVEL: sem data possível para', vaz)
        sys.exit(2)
    dom_set = [set(d) for d in dom]
    N = len(ITENS)
    Ld = [0.0] * (FIM + 50)
    W4 = {d: [0] * (SEMS + 10) for d in range(1, 6)}
    inv = [0.0]
    dist = [0.0]
    cache = {}

    def pts(k, i):
        c = cache.get((k, i))
        if c is None:
            it = ITENS[k]
            c = []
            x = i
            while x < FIM:
                if it['doisd']:
                    c.append((x, 7.0))
                    c.append((x + 1, it['hh'] - 7.0))
                else:
                    c.append((x, it['hh']))
                x += it['P']
            cache[(k, i)] = c
        return c

    def add(k, i, s):
        o = 0.0
        for x, h in pts(k, i):
            v0 = Ld[x]
            v1 = v0 + s * h
            Ld[x] = v1
            if v0 > LIM_DIA:
                o -= v0 - LIM_DIA
            if v1 > LIM_DIA:
                o += v1 - LIM_DIA
        inv[0] += o
        it = ITENS[k]
        if it['fixo'] and DIST:
            d = it['parada']
            w4 = W4[d]
            m = META[d]
            n = it['n']
            x = i
            ex = 0.0
            while x < FIM:
                w = x // 7
                for j in range(max(0, w - 3), w + 1):
                    v0 = w4[j]
                    v1 = v0 + s * n
                    w4[j] = v1
                    if v0 > m:
                        ex -= v0 - m
                    if v1 > m:
                        ex += v1 - m
                x += it['P']
            dist[0] += ex

    def cit(k, i):
        it = ITENS[k]
        c = 0.0
        if it.get('aguarda'):
            c += LATE_W * 0.5 * it['hh'] * (i // 7)
        elif not it['atras']:
            if i != it['prox']:
                c += M * it['n'] + S * it['n'] * abs(i - it['prox']) / 7
        else:
            c += LATE_W * (4 if it['venc'] else 1) * it['hh'] * (i // 7)
        if i > it['prox'] and not it['atras'] and not it.get('aguarda'):
            c += 6.0 * it['n'] * (i - it['prox'])
        if i in FER_I:
            c += FER * it['n']
        return c

    def vp(j, A):
        r, b, V = PARES[j]
        v = viol_par(A[r], ITENS[r]['ult'], V, A[b], ITENS[b]['P'])
        p = 0 if pref_ok(A[r], A[b], ITENS[b]['P']) else 1
        return v, p

    ini = json.load(open(E('INIT'), encoding='utf8'))['A'] if E('INIT') else None
    A = []
    for k, it in enumerate(ITENS):
        d = dom[k]
        if ini and ini.get(it['id']) in dom_set[k]:
            A.append(ini[it['id']])
        elif it['atras']:
            A.append(rnd.choice(d))
        else:
            A.append(min(d, key=lambda x: abs(x - it['prox'])))
        add(k, A[k], 1)

    def mk():
        return max(A[k] // 7 for k in LATE)

    Vs = {j: vp(j, A) for j in range(len(PARES))}
    Cit = [cit(k, A[k]) for k in range(N)]
    sCit = sum(Cit)
    sV = sum(v[0] for v in Vs.values())
    sP = sum(v[1] for v in Vs.values())

    def custo():
        return OVER * inv[0] + OVER * 7 * sV + sCit + PREF * sP + DIST * dist[0] + (MK * mk() if MK else 0)

    atual = custo()
    best_ch = (inv[0] + sV, atual)
    bestA = A[:]
    T0 = float(E('T0', '3'))
    T1 = float(E('T1', '0.05'))
    TEMPO = float(E('TEMPO', '0'))
    t_ini = time.time()
    frac = 0.0
    for t in range(iters):
        if TEMPO:
            if t % 5000 == 0:
                frac = (time.time() - t_ini) / TEMPO
                if frac >= 1:
                    break
            T = T0 * (T1 / T0) ** frac
        else:
            T = T0 * (T1 / T0) ** (t / iters)
        k = rnd.randrange(N)
        it = ITENS[k]
        a1 = A[k]
        u = rnd.random()
        troca = None
        if u < 0.08:
            a2 = it['prox']
        elif u < 0.40:
            a2 = a1 + 7 * rnd.choice((-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6))
        elif u < 0.55:
            a2 = (a1 // 7) * 7 + rnd.randrange(5)
        elif u < 0.85:
            j = rnd.randrange(N)
            if j == k:
                continue
            a2 = (A[j] // 7) * 7 + a1 % 7
            b2 = (a1 // 7) * 7 + A[j] % 7
            if a2 in dom_set[k] and b2 in dom_set[j]:
                troca = (j, b2)
            else:
                a2 = A[j]
                if a2 in dom_set[k] and a1 in dom_set[j]:
                    troca = (j, a1)
                else:
                    continue
        else:
            a2 = rnd.choice(dom[k])
        if a2 not in dom_set[k] or a2 == a1:
            continue
        add(k, a1, -1)
        add(k, a2, 1)
        A[k] = a2
        c1 = cit(k, a2)
        dC = c1 - Cit[k]
        lista = set(PARES_DE.get(k, ()))
        if troca:
            j, b2 = troca
            b1 = A[j]
            add(j, b1, -1)
            add(j, b2, 1)
            A[j] = b2
            cj = cit(j, b2)
            dC += cj - Cit[j]
            lista |= set(PARES_DE.get(j, ()))
        nv = {x: vp(x, A) for x in lista}
        dV = sum(v[0] for v in nv.values()) - sum(Vs[x][0] for x in nv)
        dP = sum(v[1] for v in nv.values()) - sum(Vs[x][1] for x in nv)
        sC2, sV2, sP2 = sCit + dC, sV + dV, sP + dP
        novo = OVER * inv[0] + OVER * 7 * sV2 + sC2 + PREF * sP2 + DIST * dist[0] + (MK * mk() if MK else 0)
        dc = novo - atual
        if dc <= 0 or rnd.random() < math.exp(-dc / T):
            atual = novo
            sCit, sV, sP = sC2, sV2, sP2
            Cit[k] = c1
            if troca:
                Cit[j] = cj
            Vs.update(nv)
            ch = (round(inv[0], 6) + sV, atual)
            if ch < best_ch:
                best_ch = ch
                bestA = A[:]
                if ch[0] < 1e-9 and E('PARA_VIAVEL'):
                    break
        else:
            add(k, a2, -1)
            add(k, a1, 1)
            A[k] = a1
            if troca:
                add(j, b2, -1)
                add(j, b1, 1)
                A[j] = b1
    return bestA, best_ch


def medir(A):
    Ld = C.Counter()
    Lw = C.Counter()
    for k, it in enumerate(ITENS):
        x = A[k]
        while x < FIM:
            Lw[x // 7] += it['hh']
            if it['doisd']:
                Ld[x] += 7
                Ld[x + 1] += it['hh'] - 7
            else:
                Ld[x] += it['hh']
            x += it['P']
    fut = [(k, A[k] - it['prox']) for k, it in enumerate(ITENS) if not it['atras'] and not it.get('aguarda')]
    mov = [(k, x) for k, x in fut if x != 0]
    desl = [abs(x) / 7 for k, x in mov for _ in range(ITENS[k]['n'])]
    vio = sum(viol_par(A[r], ITENS[r]['ult'], V, A[b], ITENS[b]['P']) for r, b, V in PARES)
    pref = sum(1 for r, b, V in PARES if pref_ok(A[r], A[b], ITENS[b]['P']))
    return dict(dias_ac=sum(1 for v in Ld.values() if v > 7 + 1e-9), ex_dia=sum(v - 7 for v in Ld.values() if v > 7 + 1e-9), sem_ac=sum(1 for v in Lw.values() if v > 35 + 1e-9), maxd=max(Ld.values()), pico=max(Lw.values()),
                hh52=sum(Lw[w] for w in range(NSEM)), mov=sum(ITENS[k]['n'] for k, _ in mov), med=round(sum(desl) / len(desl), 2) if desl else 0, mx=round(max(desl), 2) if desl else 0, vio=vio, pref=pref, zera=fs(iso(i2d(max(A[k] // 7 for k in LATE) * 7))), zi=max(A[k] // 7 for k in LATE))


if __name__ == '__main__':
    X, its, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    t = time.time()
    A, ch = resolve(X, its, seed)
    m = medir(A)
    print(E('TAG', '-'), 'X', X, 's', seed, f'{time.time() - t:.0f}s', 'inv', ch[0], 'custo', round(ch[1], 1), m, flush=True)
    R = E('RESDIR', 'res4')
    os.makedirs(R, exist_ok=True)
    json.dump(dict(A={ITENS[k]['id']: A[k] for k in range(len(ITENS))}, m=m, X=X, seed=seed, inv=ch[0], custo=ch[1]), open(f'{R}/{E("TAG", "x")}_{X}_{seed}.json', 'w'))
