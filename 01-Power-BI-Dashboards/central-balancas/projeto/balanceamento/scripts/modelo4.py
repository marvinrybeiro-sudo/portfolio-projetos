"""Base v4 (decisões do usuário de 06/11/2026): 35 HH/semana, 7 HH/dia, segunda a sexta, validade 730 dias, série recomeça,
dia de parada obrigatório em toda a série. Balança de 14 HH com parada na sexta: quinta + sexta (premissa provisória).
Dia 0 = segunda 09/11/2026; uma atividade = uma âncora (1ª data)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from dados import *
td = dt.timedelta
INI = dt.date(2026, 12, 7)
CAP = 35.0
LIM_DIA = float(os.environ.get('LIM_DIA', '7'))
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
SEM_GRUPO = os.environ.get('SEM_GRUPO', '')
GRUPOS = C.defaultdict(list)
for a in ATV:
    if a['t'] == 'B' and not SEM_GRUPO:
        # Z26-BL-006 sai do grupo de 21/12: 7,5 HH não cabem em 7 HH/dia. Os demais grupos somam até 7 HH.
        if a['area'] == 'LABORATORIO' and a['n'] != 'SCAL-LC02-Z26-BL-006':
            GRUPOS[('LAB', a['prox'])].append(a['n'])
        elif a['n'] in ('SCAL-LC21-Z34-BL-001', 'SCAL-LC21-Z34-BL-002'):
            GRUPOS[('Z34', a['prox'])].append(a['n'])
        elif a['n'] in ('SCAL-LC06-Z06-BL-007', 'SCAL-LC06-Z06-BL-008', 'SCAL-LC06-Z06-BL-009'):
            GRUPOS[('254S', a['prox'])].append(a['n'])
EM_GRUPO = {m: g for g, ms in GRUPOS.items() for m in ms}
ITENS = []
# ALTERNATIVA (não é proposta): itens que podem passar da Próx. Serviço até RELAX_DIAS dias, para medir o menor relaxamento
RELAX = [x for x in os.environ.get('RELAX', '').split(',') if x]
RELAX_DIAS = int(os.environ.get('RELAX_DIAS', '21'))
# v4: rota de pesos com Próx. vencida mas certificado real válido = aguardando 1º ciclo (sem ordem antes de 23/11/2026)
AGUARDA = os.environ.get('AGUARDA', '1')
INI_ROTA = dt.date(2026, 12, 7)


def _item(id_, membros):
    x = [ID[m] for m in membros]
    a = x[0]
    lim = a['lim'] if a['t'] == 'B' else a['ult'] + td(days=validade(a['P']))
    c, dia, par = a['ideal']
    fixo = c in ('dia', 'dia_par')
    doisd = a['hh'] > 7
    # dia da 1ª data: o próprio dia de parada; 14 HH com parada na sexta começa na quinta (termina no dia de parada)
    ini = None
    if fixo:
        ini = dia   # v5: só a operação de campo (7 HH) cai no dia de parada; o relatório vem depois
    return dict(id=id_, membros=membros, n=len(x), t=a['t'], P=a['P'], hh=sum(i['hh'] for i in x), doisd=doisd,
                prox=d2i(a['prox']), lim=d2i(lim), ult=d2i(a['ult']), ideal=a['ideal'], fixo=fixo, ini=ini, parada=dia if fixo else None, par=par, atras=a['prox'] < REF, venc=lim < REF,
                rotulo=a['tag'] if a['t'] == 'B' else a['n'],
                aguarda=bool(AGUARDA) and a['t'] == 'R' and a['prox'] < REF and lim >= REF)


for a in ATV:
    if a['n'] not in EM_GRUPO:
        ITENS.append(_item(a['n'], [a['n']]))
for g, ms in GRUPOS.items():
    ITENS.append(_item('+'.join(ms), ms))
IX = {m: k for k, it in enumerate(ITENS) for m in it['membros']}
if os.environ.get('RELAX_TODAS'):
    RELAX = [i['id'] for i in ITENS if not i['atras'] and not i.get('aguarda')]
PARES = [(IX[r], IX[b], validade(ID[r]['P'])) for b, r in VINC.items()]
PARES_DE = C.defaultdict(list)
for j, (r, b, v) in enumerate(PARES):
    PARES_DE[r].append(j)
    PARES_DE[b].append(j)
for it in ITENS:
    if it.get('aguarda'):
        it['atras'] = False
LATE = [k for k, it in enumerate(ITENS) if it['atras']]
SEXTA_14 = [it['rotulo'] for it in ITENS if it['doisd'] and it['parada'] == 5]


def serie(i, P, fim):
    x = i
    while x < fim:
        yield x
        x += P


def viol_par(R, ultR, V, B, Pb):
    lo, hi = ultR + V, R + 10
    if hi <= lo + 1:
        return 0
    return sum(1 for d in serie(B, Pb, hi) if d > lo)


def inicio_ok(it, i):
    """A 1ª data obedece ao dia de parada em toda a série (paridade pela semana ISO da data)."""
    if not it['fixo']:
        return True
    if wd(i) != it['ini']:
        return False
    if it['par'] is not None:
        return all(i2d(x).isocalendar()[1] % 2 == it['par'] for x in serie(i, it['P'], LONGO * 7))
    return True


def dominio(it, X, antec_longa=84, antec_curta=42, modo=''):
    """Segunda a sexta; 14 HH só de segunda a quinta (2 dias na mesma semana); dia de parada obrigatório."""
    if it.get('aguarda'):
        lo = d2i(INI_ROTA)
        hi = min(it['lim'], it['P'] - 1)
    elif it['atras']:
        lo = 0
        hi = min(it['P'] - 1, X * 7 + 6)
        if not it['venc']:
            hi = min(hi, it['lim'])
    else:
        ant = antec_curta if it['P'] == 84 else antec_longa
        lo = max(0, it['prox'] - ant)
        hi = min(it['prox'] + (RELAX_DIAS if it['id'] in RELAX else 0), it['P'] - 1)
        if it['lim'] >= d2i(REF):
            hi = min(hi, max(it['lim'], 0))
    out = []
    for i in range(lo, hi + 1):
        w = wd(i)
        if w >= 6:
            continue
        if not inicio_ok(it, i):
            continue
        out.append(i)
    return out


FERIADOS = {dt.date(2026, 11, 15): 'Proclamação da República', dt.date(2026, 11, 20): 'Consciência Negra', dt.date(2026, 12, 25): 'Natal', dt.date(2027, 1, 1): 'Confraternização',
            dt.date(2027, 3, 26): 'Paixão de Cristo', dt.date(2027, 4, 21): 'Tiradentes', dt.date(2027, 5, 1): 'Dia do Trabalho', dt.date(2027, 9, 7): 'Independência',
            dt.date(2027, 10, 12): 'Aparecida', dt.date(2027, 11, 2): 'Finados', dt.date(2027, 11, 15): 'Proclamação da República'}
FER_I = {d2i(d) for d in FERIADOS}
