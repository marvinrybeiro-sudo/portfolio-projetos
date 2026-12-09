"""Base v3 (decisões do usuário de 06/11/2026): 35 HH/semana, 7 HH/dia, segunda a sexta, validade 730 dias, série recomeça,
dia de parada obrigatório em toda a série. Dia 0 = segunda 09/11/2026; uma atividade = uma âncora (1ª data)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from dados import *
td = dt.timedelta
INI = dt.date(2026, 11, 9)
CAP = float(os.environ.get('CAP', '35'))
LIM_DIA = 7.0
NSEM = 52
LONGO = 148
VALIDADE = 730
validade = (lambda P: {336: 365, 168: 183}[P]) if os.environ.get('VALID_ANTIGA') else (lambda P: VALIDADE)
d2i = lambda d: (d - INI).days
i2d = lambda i: INI + td(days=i)
wd = lambda i: i % 7 + 1
rota_col = {n: tr(b.get('Rota dos pesos')) for n, b in BAL.items()}
VINC = {n: v for n, v in rota_col.items() if v and v.upper() != 'NA'}
AMB = [a['n'] for a in ATV if a['ideal'][0] == 'ambiguo']
# grupos (premissa): mesma visita. Z26-BL-006 sai do grupo de 21/12 porque 7,5 HH não cabem em 7 HH/dia.
GRUPOS = C.defaultdict(list)
for a in ATV:
    if a['t'] == 'B':
        if a['area'] == 'LABORATORIO' and a['n'] != 'SCAL-LC02-Z26-BL-006':
            GRUPOS[('LAB', a['prox'])].append(a['n'])
        elif a['n'] in ('SCAL-LC21-Z34-BL-001', 'SCAL-LC21-Z34-BL-002'):
            GRUPOS[('Z34', a['prox'])].append(a['n'])
        elif a['n'] in ('SCAL-LC06-Z06-BL-007', 'SCAL-LC06-Z06-BL-008', 'SCAL-LC06-Z06-BL-009'):
            GRUPOS[('254S', a['prox'])].append(a['n'])
EM_GRUPO = {m: g for g, ms in GRUPOS.items() for m in ms}
ITENS = []
SEXTA_14 = ('SCAL-LC20-Z16-BL-021', 'SCAL-LC15-Z17-BL-012')  # A-2 e C-14: dia de parada sexta e 14 HH


def _item(id_, membros):
    x = [ID[m] for m in membros]
    a = x[0]
    lim = a['lim'] if a['t'] == 'B' else a['ult'] + td(days=validade(a['P']))
    return dict(id=id_, membros=membros, n=len(x), t=a['t'], P=a['P'], hh=sum(i['hh'] for i in x), hhmax=max(i['hh'] for i in x),
                prox=d2i(a['prox']), lim=d2i(lim), ult=d2i(a['ult']), ideal=a['ideal'], atras=a['prox'] < REF, venc=lim < REF,
                rotulo=a['tag'] if a['t'] == 'B' else a['n'])


for a in ATV:
    if a['n'] not in EM_GRUPO:
        ITENS.append(_item(a['n'], [a['n']]))
for g, ms in GRUPOS.items():
    ITENS.append(_item('+'.join(ms), ms))
IX = {m: k for k, it in enumerate(ITENS) for m in it['membros']}
PARES = [(IX[r], IX[b], validade(ID[r]['P'])) for b, r in VINC.items()]
PARES_DE = C.defaultdict(list)
for j, (r, b, v) in enumerate(PARES):
    PARES_DE[r].append(j)
    PARES_DE[b].append(j)
LATE = [k for k, it in enumerate(ITENS) if it['atras']]


def serie(i, P, fim):
    x = i
    while x < fim:
        yield x
        x += P


def viol_par(R, ultR, V, Pr, B, Pb):
    lo, hi = ultR + V, R + 10
    if hi <= lo + 1:
        return 0
    return sum(1 for d in serie(B, Pb, hi) if d > lo)


def ideal_ok(it, i):
    c, dia, par = it['ideal']
    if c == 'dia':
        return wd(i) == dia
    if c == 'dia_par':
        if wd(i) != dia:
            return False
        for x in serie(i, it['P'], LONGO * 7):
            if i2d(x).isocalendar()[1] % 2 != par:
                return False
        return True
    return True


def dominio(it, X, modo='fm', antec_longa=84, antec_curta=42):
    """Datas possíveis. Domingo e sábado nunca. 14 HH: 2 dias úteis seguidos dentro da semana (segunda a quinta).
    Sexta só nos modos em que A-2/C-14 têm tratamento próprio (ver otim3)."""
    if it['atras']:
        lo = 0
        hi = min(it['P'] - 1, X * 7 + 6)
        if not it['venc']:
            hi = min(hi, it['lim'])
    else:
        ant = antec_curta if it['P'] == 84 else antec_longa
        lo = max(0, it['prox'] - ant)
        hi = min(it['prox'], it['P'] - 1)
        if it['lim'] >= d2i(REF):
            hi = min(hi, max(it['lim'], 0))
    exc = it['id'] in SEXTA_14
    out = []
    for i in range(lo, hi + 1):
        w = wd(i)
        if w >= 6:
            continue
        doisdias = it['hhmax'] > 7 and it['n'] == 1
        if doisdias and w == 5:
            if modo == 'estrito' or modo == 'a':
                continue
            if modo in ('fm', 'b') and not exc:
                continue
            # modo c: 14 HH inteiro no dia, sexta permitida
        if modo == 'a' and exc:
            out.append(i)      # sai do dia de parada
            continue
        if not ideal_ok(it, i):
            continue
        out.append(i)
    return out


FERIADOS = {dt.date(2026, 11, 15): 'Proclamação da República', dt.date(2026, 11, 20): 'Consciência Negra', dt.date(2026, 12, 25): 'Natal', dt.date(2027, 1, 1): 'Confraternização',
            dt.date(2027, 3, 26): 'Paixão de Cristo', dt.date(2027, 4, 21): 'Tiradentes', dt.date(2027, 5, 1): 'Dia do Trabalho', dt.date(2027, 9, 7): 'Independência',
            dt.date(2027, 10, 12): 'Aparecida', dt.date(2027, 11, 2): 'Finados'}
FER_I = {d2i(d) for d in FERIADOS}
