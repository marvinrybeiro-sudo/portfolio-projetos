"""Hipótese: períodos múltiplos de 7 preservam o dia da semana; com a rota em dia a sobreposição mantém o certificado; violações ficam na transição."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from modelo import *

print('Períodos', C.Counter(a['P'] for a in ATV), 'múltiplos de 7:', all(a['P'] % 7 == 0 for a in ATV))
print('Folga da sobreposição: anual', 365 - (336 + 10), 'dias; semestral', 183 - (168 + 10), 'dias')
# paridade: 2026 tem 53 semanas
for d in (dt.date(2026, 11, 10), dt.date(2026, 12, 29), dt.date(2027, 1, 5), dt.date(2027, 1, 12)):
    print(d, d.isocalendar()[:2], '+168 =>', (d + td(days=168)).isocalendar()[:2], '+336 =>', (d + td(days=336)).isocalendar()[:2])
# violações de hoje: classificação
FIM = dt.date(2027, 11, 3)
tot = 0
cls = C.Counter()
det = []
for b, r in VINC.items():
    ba, ra = ID[b], ID[r]
    V = validade(ra['P'])
    xs = ocorr_modelo(ra, FIM)
    x0 = xs[0] if xs else None
    for d in ocorr_modelo(ba, FIM):
        ok = d <= ra['ult'] + td(days=V) or any(x + td(days=10) <= d <= x + td(days=V) for x in xs)
        if not ok:
            tot += 1
            atrasada = ra['prox'] < REF
            transicao = x0 is not None and d < x0 + td(days=10)
            cls[('rota atrasada' if atrasada else 'rota em dia', 'antes da 1ª rota+10' if transicao else 'depois')] += 1
            det.append((ba['tag'], str(d), r, 'val', str(ra['ult'] + td(days=V)), 'prox rota', str(ra['prox']), '1ª cadência', str(x0)))
print('violações', tot, dict(cls))
for x in det:
    print(' ', x)
# série longa, rota no prazo: nenhuma violação depois de x0+10
falhas = 0
for b, r in VINC.items():
    ba, ra = ID[b], ID[r]
    V = validade(ra['P'])
    xs = [ra['prox'] + td(days=k * ra['P']) for k in range(0, 40) if ra['prox'] + td(days=k * ra['P']) >= ra['prox']]
    d = xs[0] + td(days=10)
    fim = xs[0] + td(days=3000)
    while d <= fim:
        if not any(x + td(days=10) <= d <= x + td(days=V) for x in xs):
            falhas += 1
        d += td(days=1)
print('dias sem cobertura depois de rota+10 (rota sempre no prazo, 3.000 dias):', falhas)
