"""Comparativo v3 (35 HH, 7 HH/dia, seg-sex) × v1 (39 HH), a partir do verificador independente.
Uso: compara.py  (lê ../cenario_*.csv e ../v1-365-183/cenario_C.csv)"""
import csv, sys, os, json, subprocess
sys.stdout.reconfigure(encoding='utf-8')
AQUI = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(AQUI)
CEN = [(os.environ.get('NOME_' + c, c), os.path.join(BASE, f'cenario_{c}.csv')) for c in os.environ.get('CENARIOS', 'A Z A0').split()]


def roda(arq):
    o = subprocess.run([sys.executable, '-I', os.path.join(AQUI, 'verifica.py'), arq], capture_output=True, text=True, encoding='utf-8').stdout
    return json.loads([l for l in o.splitlines() if l.startswith('JSON')][0][5:])


res = [(n, roda(a)) for n, a in CEN if os.path.exists(a)]
CAMPOS = [('Erros do verificador', 'erros'), ('Semanas acima de 35 HH (52 sem. / 3 ciclos)', ('semanas_acima', 'semanas_acima_3c')), ('Dias acima de 7 HH (52 sem. / 3 ciclos)', ('dias_acima', 'dias_acima_3c')),
          ('Pico semanal / maior dia (HH)', ('pico', 'maior_dia')), ('HH em 52 semanas', 'hh52'), ('Futuras movidas (de 53)', 'movidas'), ('Só trocam o dia na mesma semana', 'so_dia'), ('Adiadas', 'adiadas'),
          ('Deslocamento médio / máximo (sem.)', ('desl_med', 'desl_max')), ('Dia de parada atendido', 'parada'), ('Violações de validade (52 sem. / 3 ciclos)', ('violacoes', 'violacoes_3c')),
          ('Passam da Próx. Serviço / de PRÓX. CALIBRAÇÃO', ('passa_prox', 'passa_lim')), ('Atrasadas zeram em', 'zera'), ('Espera média das atrasadas (sem. desde 09/11)', 'atraso_med_sem'), ('Última balança vencida atendida', 'ultima_vencida'),
          ('Preferência 10 dias: pares que atendem (de 23)', 'pref_atende'), ('Calibrações nos 10 dias depois da rota', 'pref_dentro10'), ('Maior concentração em 4 semanas (ter / qui)', 'conc'),
          ('1ª data em feriado / ocorrências em feriado', ('feriado_primeira', 'feriado_serie')), ('HH em sábado/domingo', 'hh_fds')]


def val(j, k):
    if k == 'conc':
        return f"{j['conc'].get('2', {}).get('max4sem')} / {j['conc'].get('4', {}).get('max4sem')}"
    if isinstance(k, tuple):
        return ' / '.join(str(j[x]) for x in k)
    return j[k]


linhas = [('Medida',) + tuple(n for n, _ in res)]
for tit, k in CAMPOS:
    linhas.append((tit,) + tuple(val(j, k) for _, j in res))
with open(os.path.join(BASE, 'comparativo.csv'), 'w', newline='', encoding='utf-8-sig') as f:
    csv.writer(f, delimiter=';').writerows(linhas)
for l in linhas:
    print(' | '.join(str(x) for x in l))
for n, j in res:
    print(n, json.dumps(j['conc'], ensure_ascii=False))
