"""Recozimento simulado (Python puro). Uso: otim.py <cenario> <X> <iter> <seed> [cap] [nosab] [a2]"""
import sys, os, random, math, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo import *


EXC = bool(os.environ.get('EXC_SEXTA'))
INIT = json.load(open(os.environ['INIT'], encoding='utf8'))['A'] if os.environ.get('INIT') else None


def resolve(pesos, X, iters, seed, cap=CAP, sab=True, a2=False, adia=0):
    M, S, Ideal, Dia, Late, Mk = pesos
    SAB_C = 4.0
    FER_C = 6.0
    rnd = random.Random(seed)
    dom = [dominio(it, X, sab, adia=adia, exc_sexta=EXC) for it in ITENS]
    vazios = [ITENS[k]['id'] for k, d in enumerate(dom) if not d]
    if vazios:
        print('INVIAVEL: sem data possível para', vazios)
        sys.exit(2)
    pares = list(PARES)
    pares_de = {k: list(v) for k, v in PARES_DE.items()}
    if a2:
        j = len(pares)
        r = IX['AR-LC20-INST-Z16-001']
        b = IX['SCAL-LC20-Z16-BL-021']
        pares.append((r, b, VALIDADE))
        pares_de[r].append(j)
        pares_de[b].append(j)
    SEMS = 100
    Lw = [0.0] * (SEMS + 60)
    Ld = [0.0] * (NSEM * 7 + 10)
    N = len(ITENS)
    FIM = SEMS * 7
    FIMD = NSEM * 7
    dom_set = [set(d) for d in dom]
    tot = [0.0, 0.0]  # excesso semanal, excesso diário

    def add(k, i, s):
        it = ITENS[k]
        h = s * it['hh']
        P = it['P']
        x = i
        o = 0.0
        while x < FIM:
            w = x // 7
            v0 = Lw[w]
            v1 = v0 + h
            Lw[w] = v1
            if v0 > cap:
                o -= v0 - cap
            if v1 > cap:
                o += v1 - cap
            x += P
        tot[0] += o
        # dia: 14 HH = 7 + 7 (só para a medida de concentração)
        o = 0.0
        partes = ((0, h),) if (it['n'] > 1 or it['hhmax'] <= 7) else ((0, s * 7.0), (1, s * 7.0))
        x = i
        while x < FIMD:
            for dx, hp in partes:
                v0 = Ld[x + dx]
                v1 = v0 + hp
                Ld[x + dx] = v1
                if v0 > 7:
                    o -= v0 - 7
                    if v0 > 14:          # dia muito cheio pesa mais
                        o -= 2 * (v0 - 14)
                if v1 > 7:
                    o += v1 - 7
                    if v1 > 14:
                        o += 2 * (v1 - 14)
            x += P
        tot[1] += o

    def cit(k, i):
        it = ITENS[k]
        c = 0.0
        if not it['atras']:
            if i != it['prox']:
                c += M * it['n'] + S * it['n'] * abs(i - it['prox']) / 7
        else:
            f = 4 if it['venc'] else 1
            c += Late * f * it['hh'] * (i // 7)
        if not ideal_ok(it, i):
            c += Ideal * it['n']
        if i % 7 == 5:      # sábado é possível, mas só quando ajudar (premissa ainda aberta)
            c += SAB_C * it['n']
        if i in FER_I:      # feriado: evita a 1ª data quando não custa nada
            c += FER_C * it['n']
        return c

    def vp(j, A):
        r, b, V = pares[j]
        return viol_par(A[r], ITENS[r]['ult'], V, ITENS[r]['P'], A[b], ITENS[b]['P'])

    A = []
    for k, it in enumerate(ITENS):
        d = dom[k]
        if INIT:
            A.append(INIT[it['id']])
        elif it['atras']:
            A.append(rnd.choice(d[:60]))
        else:
            A.append(min(d, key=lambda x: abs(x - it['prox'])))
        add(k, A[k], 1)

    def mk():
        return max(A[k] // 7 for k in LATE)

    OVER, PREC = float(os.environ.get('OVER', '5000')), float(os.environ.get('PREC', '5000'))
    Vs = {j: vp(j, A) for j in range(len(pares))}
    Cit = [cit(k, A[k]) for k in range(N)]
    sCit = sum(Cit)
    sV = sum(Vs.values())
    atual = OVER * tot[0] + PREC * sV + sCit + Dia * tot[1] + Mk * mk()
    best = 1e12
    best_ch = (1e12, 1e12)
    bestA = A[:]
    T0, T1 = float(os.environ.get('T0', '60')), 0.03
    for t in range(iters):
        T = T0 * (T1 / T0) ** (t / iters)
        k = rnd.randrange(N)
        it = ITENS[k]
        d = dom[k]
        u = rnd.random()
        a1 = A[k]
        if u < 0.15 and it['prox'] in dom_set[k]:
            a2_ = it['prox']
        elif u < 0.40 and it['ideal'][1]:
            c = [x for x in d if wd(x) == it['ideal'][1]]
            a2_ = rnd.choice(c) if c else rnd.choice(d)
        elif u < 0.65:
            a2_ = a1 + 7 * rnd.choice((-3, -2, -1, 1, 2, 3))
            if a2_ not in dom_set[k]:
                continue
        elif u < 0.80:
            # outro dia na mesma semana
            a2_ = (a1 // 7) * 7 + rnd.randrange(6)
            if a2_ not in dom_set[k]:
                continue
        else:
            a2_ = rnd.choice(d)
        if a2_ == a1:
            continue
        add(k, a1, -1)
        add(k, a2_, 1)
        A[k] = a2_
        nv = None
        dV = 0
        lista = pares_de.get(k)
        if lista:
            nv = {j: vp(j, A) for j in lista}
            dV = sum(nv.values()) - sum(Vs[j] for j in lista)
        c1 = cit(k, a2_)
        novo = OVER * tot[0] + PREC * (sV + dV) + (sCit - Cit[k] + c1) + Dia * tot[1] + Mk * mk()
        dc = novo - atual
        if dc <= 0 or rnd.random() < math.exp(-dc / T):
            atual = novo
            sCit += c1 - Cit[k]
            sV += dV
            Cit[k] = c1
            if nv:
                Vs.update(nv)
            ch = (tot[0] + sV, atual)
            if ch < best_ch:
                best_ch = ch
                best = atual
                bestA = A[:]
        else:
            add(k, a2_, -1)
            add(k, a1, 1)
            A[k] = a1
    return bestA, best


def medir(A, cap=CAP):
    Lw = C.Counter()
    Ld = C.Counter()
    for k, it in enumerate(ITENS):
        for x in serie(A[k], it['P'], LONGO * 7):
            Lw[x // 7] += it['hh']
    for k, it in enumerate(ITENS):
        for x in serie(A[k], it['P'], NSEM * 7):
            if it['hhmax'] > 7 and it['n'] == 1:
                Ld[x] += 7
                Ld[x + 1] += 7
            else:
                Ld[x] += it['hh']
    ac = {w: v for w, v in Lw.items() if v > cap + 1e-9}
    fut = [(k, A[k] - it['prox']) for k, it in enumerate(ITENS) if not it['atras']]
    mov = [(k, x) for k, x in fut if x != 0]
    nm = sum(ITENS[k]['n'] for k, _ in mov)
    desl = [abs(x) / 7 for k, x in mov for _ in range(ITENS[k]['n'])]
    passa = [ITENS[k]['id'] for k, x in fut if x > 0]
    plim = [it['rotulo'] for k, it in enumerate(ITENS) if it['lim'] >= d2i(REF) and A[k] > it['lim']]
    vio = sum(viol_par(A[r], ITENS[r]['ult'], V, ITENS[r]['P'], A[b], ITENS[b]['P']) for r, b, V in PARES)
    idn = idok = 0
    for k, it in enumerate(ITENS):
        if it['ideal'][0] in ('dia', 'dia_par'):
            idn += it['n']
            idok += it['n'] if ideal_ok(it, A[k]) else 0
    return dict(acima=len([w for w in ac if w < NSEM]), acima_longo=len(ac), pico=max(Lw[w] for w in range(NSEM)), pico_longo=max(Lw.values()), hh52=sum(Lw[w] for w in range(NSEM)),
                movidas=nm, de_med=round(sum(desl) / len(desl), 2) if desl else 0, de_max=round(max(desl), 2) if desl else 0,
                ideal=f'{idok}/{idn}', vio=vio, passa=passa, plim=plim, zera=fs(iso(i2d(max(A[k] // 7 for k in LATE) * 7))), zera_i=max(A[k] // 7 for k in LATE),
                dias_acima7=sum(1 for v in Ld.values() if v > 7 + 1e-9), maxdia=max(Ld.values()), excesso_dia=sum(v - 7 for v in Ld.values() if v > 7 + 1e-9))


PESOS = {'A': (30, 1, 0, 0.05, 0.2, 40), 'C': (3, 2, 0, 1.5, 0.2, 40)}
if __name__ == '__main__':
    cen = sys.argv[1]
    X = int(sys.argv[2])
    it_ = int(sys.argv[3])
    seed = int(sys.argv[4])
    cap = float(sys.argv[5]) if len(sys.argv) > 5 else CAP
    sab = not (len(sys.argv) > 6 and sys.argv[6] == 'nosab')
    a2 = len(sys.argv) > 7 and sys.argv[7] == 'a2'
    t = time.time()
    A, c = resolve(PESOS[cen], X, it_, seed, cap, sab, a2)
    m = medir(A, cap)
    print(cen, 'X', X, 'seed', seed, 'custo', round(c, 1), f'{time.time() - t:.0f}s', {k: v for k, v in m.items()})
    RES = os.environ.get('RESDIR', 'res2'); os.makedirs(RES, exist_ok=True)
    json.dump(dict(A={ITENS[k]['id']: A[k] for k in range(len(ITENS))}, m=m, cen=cen, X=X, seed=seed, cap=cap, sab=sab, a2=a2, custo=c), open(f'{RES}/{cen}_{X}_{seed}_{int(cap)}{"_nosab" if not sab else ""}{"_a2" if a2 else ""}{os.environ.get("TAGR", "")}.json', 'w'))
