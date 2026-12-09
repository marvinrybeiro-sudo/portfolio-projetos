"""Otimizador v3: 35 HH/semana, 7 HH/dia, segunda a sexta. Recozimento simulado em Python puro.
Uso: otim3.py <cenario> <X> <iter> <seed>   (X = última semana permitida para atrasadas; 0 = 2026-S46)
Ambiente: MODO = fm | a | b | c | estrito; INIT, T0, TAGR, RESDIR, ANT_L, ANT_C (limites de antecipação em dias)
  estrito: A-2 e C-14 sem data possível (só informa)
  fm: A-2 e C-14 começam na sexta e terminam na segunda seguinte (exceção escrita pelo coordenador)
  a : A-2 e C-14 saem do dia de parada (segunda a quinta); nenhuma regra além dessa
  b : A-2 e C-14 ficam na sexta com 14 HH no próprio dia (dias acima de 7 HH)
  c : 35 HH/semana sem limite diário, dia de parada mantido, 14 HH pode cair inteiro na sexta
"""
import sys, os, random, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo3 import *

MODO = os.environ.get('MODO', 'fm')
INIT = json.load(open(os.environ['INIT'], encoding='utf8'))['A'] if os.environ.get('INIT') else None
PESOS = {'A': dict(M=30, S=1, Late=0.2, Mk=40), 'Z': dict(M=2, S=0.3, Late=1.0, Mk=400)}


def partes(it, i):
    """(dia relativo, hh) de uma ocorrência iniciada em i."""
    if it['n'] > 1 or it['hhmax'] <= 7:
        return ((0, it['hh']),)
    if MODO == 'c':
        return ((0, it['hh']),)
    if wd(i) == 5:
        if MODO == 'b':
            return ((0, it['hh']),)
        return ((0, 7.0), (3, it['hh'] - 7.0))   # fm: sexta + segunda seguinte
    return ((0, 7.0), (1, it['hh'] - 7.0))


def resolve(pes, X, iters, seed):
    M, S, Late, Mk = pes['M'], pes['S'], pes['Late'], pes['Mk']
    rnd = random.Random(seed)
    ant_l = int(os.environ.get('ANT_L', '84'))
    ant_c = int(os.environ.get('ANT_C', '42'))
    dom = [dominio(it, X, MODO, ant_l, ant_c) for it in ITENS]
    vaz = [ITENS[k]['rotulo'] for k, d in enumerate(dom) if not d]
    if vaz:
        print('INVIAVEL: sem data possível para', vaz)
        sys.exit(2)
    dom_set = [set(d) for d in dom]
    SEMS = 100
    N = len(ITENS)
    Lw = [0.0] * (SEMS + 60)
    Ld = [0.0] * (SEMS * 7 + 400)
    FIM = SEMS * 7
    tot = [0.0, 0.0]
    usa_dia = MODO != 'c'

    def add(k, i, s):
        it = ITENS[k]
        h = s * it['hh']
        P = it['P']
        pts = partes(it, i)
        x = i
        o = 0.0
        od = 0.0
        while x < FIM:
            w = x // 7
            v0 = Lw[w]
            v1 = v0 + h
            Lw[w] = v1
            if v0 > CAP:
                o -= v0 - CAP
            if v1 > CAP:
                o += v1 - CAP
            if usa_dia:
                for dx, hp in pts:
                    v0 = Ld[x + dx]
                    v1 = v0 + s * hp
                    Ld[x + dx] = v1
                    if v0 > LIM_DIA:
                        od -= v0 - LIM_DIA
                    if v1 > LIM_DIA:
                        od += v1 - LIM_DIA
            x += P
        tot[0] += o
        tot[1] += od

    def cit(k, i):
        it = ITENS[k]
        c = 0.0
        if not it['atras']:
            if i != it['prox']:
                c += M * it['n'] + S * it['n'] * abs(i - it['prox']) / 7
        else:
            c += Late * (4 if it['venc'] else 1) * it['hh'] * (i // 7)
        if i in FER_I:
            c += 6.0 * it['n']
        return c

    def vp(j, A):
        r, b, V = PARES[j]
        return viol_par(A[r], ITENS[r]['ult'], V, ITENS[r]['P'], A[b], ITENS[b]['P'])

    A = []
    for k, it in enumerate(ITENS):
        d = dom[k]
        if INIT and INIT.get(it['id']) in dom_set[k]:
            A.append(INIT[it['id']])
        elif it['atras']:
            A.append(rnd.choice(d[:80]))
        else:
            A.append(min(d, key=lambda x: abs(x - it['prox'])))
        add(k, A[k], 1)

    def mk():
        return max(A[k] // 7 for k in LATE)

    OVER = float(os.environ.get('OVER', '300'))
    Vs = {j: vp(j, A) for j in range(len(PARES))}
    Cit = [cit(k, A[k]) for k in range(N)]
    sCit = sum(Cit)
    sV = sum(Vs.values())
    atual = OVER * (tot[0] + tot[1]) + OVER * sV + sCit + Mk * mk()
    best_ch = (1e18, 1e18)
    bestA = A[:]
    T0 = float(os.environ.get('T0', '80'))
    T1 = 0.03
    for t in range(iters):
        T = T0 * (T1 / T0) ** (t / iters)
        k = rnd.randrange(N)
        it = ITENS[k]
        d = dom[k]
        a1 = A[k]
        u = rnd.random()
        troca = None
        if u < 0.10 and it['prox'] in dom_set[k]:
            a2 = it['prox']
        elif u < 0.45:
            a2 = a1 + 7 * rnd.choice((-4, -3, -2, -1, 1, 2, 3, 4))
        elif u < 0.60:
            a2 = (a1 // 7) * 7 + rnd.randrange(5)
        elif u < 0.80:
            j = rnd.randrange(N)
            if j == k:
                continue
            a2 = A[j]
            if a2 not in dom_set[k] or a1 not in dom_set[j]:
                # troca só de semana, cada um mantendo o seu dia da semana
                a2 = (A[j] // 7) * 7 + a1 % 7
                b2 = (a1 // 7) * 7 + A[j] % 7
                if a2 not in dom_set[k] or b2 not in dom_set[j]:
                    continue
                troca = (j, b2)
            else:
                troca = (j, a1)
        else:
            a2 = rnd.choice(d)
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
        dV = sum(nv.values()) - sum(Vs[x] for x in nv)
        novo = OVER * (tot[0] + tot[1]) + OVER * (sV + dV) + (sCit + dC) + Mk * mk()
        dc = novo - atual
        if dc <= 0 or rnd.random() < math.exp(-dc / T):
            atual = novo
            sCit += dC
            sV += dV
            Cit[k] = c1
            if troca:
                Cit[j] = cj
            Vs.update(nv)
            ch = (round(tot[0] + tot[1], 6) + sV, atual)
            if ch < best_ch:
                best_ch = ch
                bestA = A[:]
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
    Lw = C.Counter()
    Ld = C.Counter()
    for k, it in enumerate(ITENS):
        x = A[k]
        while x < 100 * 7:
            Lw[x // 7] += it['hh']
            for dx, hp in partes(it, x):
                Ld[x + dx] += hp
            x += it['P']
    fut = [(k, A[k] - it['prox']) for k, it in enumerate(ITENS) if not it['atras']]
    mov = [(k, x) for k, x in fut if x != 0]
    desl = [abs(x) / 7 for k, x in mov for _ in range(ITENS[k]['n'])]
    vio = sum(viol_par(A[r], ITENS[r]['ult'], V, ITENS[r]['P'], A[b], ITENS[b]['P']) for r, b, V in PARES)
    idok = sum(it['n'] for k, it in enumerate(ITENS) if it['ideal'][0] in ('dia', 'dia_par') and ideal_ok(it, A[k]))
    return dict(acima=sum(1 for w, v in Lw.items() if v > CAP + 1e-9), ex_sem=sum(v - CAP for v in Lw.values() if v > CAP + 1e-9), pico=max(Lw.values()), dias_ac=sum(1 for v in Ld.values() if v > LIM_DIA + 1e-9), ex_dia=sum(v - LIM_DIA for v in Ld.values() if v > LIM_DIA + 1e-9), maxd=max(Ld.values()),
                hh52=sum(Lw[w] for w in range(NSEM)), mov=sum(ITENS[k]['n'] for k, _ in mov), med=round(sum(desl) / len(desl), 2) if desl else 0, mx=round(max(desl), 2) if desl else 0, ideal=idok, vio=vio, zera=fs(iso(i2d(max(A[k] // 7 for k in LATE) * 7))), zi=max(A[k] // 7 for k in LATE))


if __name__ == '__main__':
    cen, X, its, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    t = time.time()
    A, ch = resolve(PESOS[cen], X, its, seed)
    m = medir(A)
    print(MODO, cen, 'X', X, 's', seed, f'{time.time() - t:.0f}s', 'inv', ch[0], 'custo', round(ch[1], 1), m, flush=True)
    R = os.environ.get('RESDIR', 'res3')
    os.makedirs(R, exist_ok=True)
    json.dump(dict(A={ITENS[k]['id']: A[k] for k in range(len(ITENS))}, m=m, cen=cen, X=X, seed=seed, modo=MODO, inv=ch[0], custo=ch[1]), open(f'{R}/{MODO}_{cen}_{X}_{seed}{os.environ.get("TAGR", "")}.json', 'w'))
