"""Base comum do diagnóstico de balanceamento (cópia local de 05/11 09:49, referência 05/11/2026)."""
import re, sys
from base import *
REF = dt.date(2026, 11, 6)
DIAS = {'seg': 1, 'ter': 2, 'qua': 3, 'qui': 4, 'sex': 5, 'sab': 6, 'sáb': 6}
NOMED = {1: 'seg', 2: 'ter', 3: 'qua', 4: 'qui', 5: 'sex', 6: 'sáb', 7: 'dom'}


def iso(d):
    y, w, _ = d.isocalendar()
    return y * 100 + w


def fs(s):
    return f'{s // 100}-S{s % 100:02d}'


def norm_ideal(v):
    """(classe, dia, paridade). classe: dia | dia_par | livre | ambiguo | vazio"""
    t = tr(v)
    if t is None:
        return ('vazio', None, None)
    s = t.lower()
    if 'qualquer dia' in s:
        return ('livre', None, None)
    if 'depende' in s or 'não tem dia' in s or 'turno' in s or 'todos os dias' in s:
        return ('ambiguo', None, None)
    m = re.match(r'(seg|ter|qua|qui|sex|s[aá]b)', s)
    if not m:
        return ('ambiguo', None, None)
    d = DIAS[m.group(1)]
    if 'impar' in s or 'ímpar' in s:
        return ('dia_par', d, 1)
    if 'par' in s:
        return ('dia_par', d, 0)
    return ('dia', d, None)


bm = [b for b in bal if tr(b.get('TAG')) and ehm(b.get('Manutenível'))]
pm = [p for p in pes if tr(p.get('TAG')) and ehm(p.get('Manutenível'))]
BAL = {tr(b['Asset Number']): b for b in bm}
rotas_pesos = C.defaultdict(list)
for p in pm:
    if tr(p.get('Asset Route')):
        rotas_pesos[tr(p['Asset Route'])].append(p)

# Pares rota -> balança: Parent Asset de balança = 'parent'; OBSERVAÇÕES com prédio = 'obs'
OBS = {'A1 E A2': ['SCAL-LC20-Z16-BL-011', 'SCAL-LC20-Z16-BL-021'], 'C13 E C14': ['SCAL-LC15-Z17-BL-011', 'SCAL-LC15-Z17-BL-012']}
pares = C.defaultdict(lambda: C.Counter())  # (rota, balanca) -> origem -> nº de pesos
sem_pai = C.Counter()
for r, ps in rotas_pesos.items():
    for p in ps:
        pa = tr(p.get('Parent Asset'))
        if pa in BAL:
            pares[(r, pa)]['parent'] += 1
        else:
            ob = (tr(p.get('OBSERVAÇÕES')) or '').upper()
            if ob in OBS:
                for b in OBS[ob]:
                    pares[(r, b)]['obs'] += 1
            else:
                sem_pai[r] += 1

ATV = []
for a in ati:
    n = tr(a['Asset Number'])
    t = tr(a['tipo atividade']).lower()
    if t == 'peso':
        ps = rotas_pesos[n]
        lim = min(p['PRÓX. CALIBRAÇÃO'] for p in ps)
        area = nar(ps[0]['ÁREA'])
        per_v = sorted({int(p['PERIOD.']) for p in ps})
        tag = tr(ps[0].get('Asset Route Desc'))
        ideal = ('rota', None, None)
    else:
        b = BAL[n]
        lim = b['PRÓX. CALIBRAÇÃO']
        area = nar(b['ÁREA'])
        per_v = [int(b['PERIOD.'])]
        tag = tr(b['TAG'])
        ideal = norm_ideal(b.get('Dia de parada ideal'))
    ATV.append(dict(n=n, t='R' if t == 'peso' else 'B', P=int(a['Period.']), hh=a['HH'], dur=a['Duração'], prox=a['Próx. Serviço'], ult=a['Data Último Serviço'],
                    lim=lim, per_v=per_v, area=area, dir=AD.get(area), tag=tag, ideal=ideal, npesos=len(rotas_pesos.get(n, [])) if t == 'peso' else 0))
ID = {a['n']: a for a in ATV}


def ocorr_modelo(a, fim, ref=REF):
    """Ocorrências >= ref pela cadência original (regra do modelo)."""
    out = []
    k = 0
    d = a['prox']
    while d <= fim:
        if d >= ref:
            out.append(d)
        k += 1
        d = a['prox'] + dt.timedelta(days=a['P'] * k)
    return out
