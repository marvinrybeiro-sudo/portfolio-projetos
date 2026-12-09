"""Lista linha a linha as divergencias BD x tabelas cruas 2026 (linhas so na BD, linhas cruas fora da BD, valor alterado).
Uso: python -I lista_dif.py <pasta de trabalho com casa.json>  (rodar casa.py antes)"""
import sys, os, json
j = json.load(open(os.path.join(sys.argv[1], 'casa.json'), encoding='utf-8'))
print('== SO NA BD (mes, linha BD, TAG, WO, TIPO, SOLICITANTE, C.C, DIRETORIA, ml, R$, descricao)')
for b in j['sobra_bd']: print(b['mes'], b['row'], b['tag'], b['wo'], b['tipo'], b['sol'], b['cc'], b['dir'], b['ml'], b['val'], b['desc'][:50])
print('== CRUAS FORA DA BD (mes, origem, linha, TAG, WO, TIPO SERV., CLASSIF., SOLICITANTE, AREA, ml, R$)')
for c in j['sobra_cru']: print(c['mes'], c['org'], c['row'], c['tag'], c['wo'], c['ts'], c['cl'], c['sol'], c['area'], c['ml'], c['val'], c['desc'][:50])
print('== VALOR ALTERADO (mes, linha BD, origem, linha crua, TAG, WO, CLASSIF., TIPO BD, ml cru, ml BD, R$ cru, R$ BD, dif)')
for b, c, p in j['pares']:
    if abs(b['val'] - c['val']) > 0.01:
        print(b['mes'], b['row'], c['org'], c['row'], c['tag'], c['wo'], c['cl'], b['tipo'], c['ml'], b['ml'], c['val'], b['val'], round(b['val'] - c['val'], 2))
