"""Base do balanceamento: 95 atividades, regras do usuário de 06/11/2026.
Dia 0 = segunda 09/11/2026. Uma atividade = uma âncora (1ª data); a série é âncora + k*Period."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from dados import *
td = dt.timedelta
INI = dt.date(2026, 11, 9)
CAP = 39.0
NSEM = 52           # horizonte de medida
LONGO = 148         # semanas checadas (3 ciclos de 48 + folga): o limite vale também depois do horizonte
d2i = lambda d: (d - INI).days
i2d = lambda i: INI + td(days=i)
wd = lambda i: i % 7 + 1     # 1=seg..7=dom
sem = lambda i: i // 7
rota_col = {n: tr(b.get('Rota dos pesos')) for n, b in BAL.items()}
VINC = {n: v for n, v in rota_col.items() if v and v.upper() != 'NA'}
validade = lambda P: {336: 365, 168: 183}[P]
AMB = [a['n'] for a in ATV if a['ideal'][0] == 'ambiguo']
GRUPOS = C.defaultdict(list)
for a in ATV:
    if a['t'] == 'B':
        if a['area'] == 'LABORATORIO':
            GRUPOS[('LAB', a['prox'])].append(a['n'])
        elif a['n'] in ('SCAL-LC21-Z34-BL-001', 'SCAL-LC21-Z34-BL-002'):
            GRUPOS[('Z34', a['prox'])].append(a['n'])
        elif a['n'] in ('SCAL-LC06-Z06-BL-007', 'SCAL-LC06-Z06-BL-008', 'SCAL-LC06-Z06-BL-009'):
            GRUPOS[('254S', a['prox'])].append(a['n'])
EM_GRUPO = {m: g for g, ms in GRUPOS.items() for m in ms}
ITENS = []


def _item(id_, membros):
    x = [ID[m] for m in membros]
    a = x[0]
    return dict(id=id_, membros=membros, n=len(x), t=a['t'], P=a['P'], hh=sum(i['hh'] for i in x), hhmax=max(i['hh'] for i in x),
                prox=d2i(a['prox']), lim=d2i(a['lim']), ult=d2i(a['ult']), ideal=a['ideal'], atras=a['prox'] < REF, venc=a['lim'] < REF,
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
    """Datas da balança sem certificado: acima de ult+V e antes de R+10 (depois de R+10 a cobertura é contínua: V >= Pr+10)."""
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
        for x in serie(i, it['P'], NSEM * 7):
            if i2d(x).isocalendar()[1] % 2 != par:
                return False
        return True
    return True


def dias_item(it):
    return 2 if it['hhmax'] > 7 else 1


def dominio(it, X, sab=True, antec_longa=84, antec_curta=42, adia=0):
    """X = última semana (índice) permitida para atrasadas. adia>0 permite passar da Próx. Serviço."""
    if it['atras']:
        lo = 0
        hi = min(it['P'] - 1, X * 7 + 6)
        if not it['venc']:
            hi = min(hi, it['lim'])
    else:
        ant = antec_curta if it['P'] == 84 else antec_longa
        lo = max(0, it['prox'] - ant)
        hi = min(it['prox'] + adia, it['P'] - 1)
        if it['lim'] >= d2i(REF):
            hi = min(hi, max(it['lim'], 0))
    out = []
    for i in range(lo, hi + 1):
        w = wd(i)
        if w == 7:
            continue
        if w == 6 and (dias_item(it) == 2 or not sab):
            continue
        if w == 5 and dias_item(it) == 2 and not sab:   # sem sábado, 14 HH começando na sexta não cabe na semana
            continue
        out.append(i)
    return out
