from modelo import *
print('itens', len(ITENS), 'late', len(LATE), 'pares', len(PARES), 'amb', len(AMB))
print({k: v for k, v in GRUPOS.items()})
tot_at = sum(it['hh'] for it in ITENS if it['atras'])
print('atrasadas HH', tot_at)
hh = C.Counter()
for it in ITENS:
    if not it['atras']:
        for x in serie(it['prox'], it['P'], NSEM * 7):
            hh[x // 7] += it['hh']
acum = 0
for w in range(20):
    folga = max(0, 39 - hh[w])
    acum += folga
    print(w, fs(iso(i2d(w * 7))), 'carga futuras', hh[w], 'folga', folga, 'acum', acum, 'zera' if acum >= tot_at else '')
print('atrasadas por item')
for k in LATE:
    it = ITENS[k]
    print(' ', it['rotulo'], it['hh'], 'P', it['P'], 'lim', i2d(it['lim']), 'venc' if it['venc'] else '', 'ideal', it['ideal'])
print('pares')
for r, b, V in PARES:
    R, B = ITENS[r], ITENS[b]
    print(B['rotulo'], 'atr' if B['atras'] else 'fut', 'prox', i2d(B['prox']), '| rota', R['rotulo'], 'atr' if R['atras'] else 'fut', 'val', i2d(R['ult'] + V), 'val<ini' if R['ult'] + V < 0 else '')
