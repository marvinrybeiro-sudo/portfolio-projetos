"""Gera dados.js do protótipo Certificados a partir da réplica do modelo (04/12/2026) e das planilhas locais.
Uso: python -I prototipos/certificados/gera_dados.py   (na raiz do projeto)"""
import runpy, sys, os, json, datetime as dt, collections
RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
PRE = os.path.join(RAIZ, '_backup', '2026-12-04-certificados-period', 'preparado')
PASTA = r'C:\Users\usuario\OneDrive - EmpresaX Corporation\Shortcuts\PC&S TECH - 02. Planejamento\Ações de melhoria  planejamento\Calibração de balança\Certificados'
CONTROLE = r'C:/Users/usuario/OneDrive - EmpresaX Corporation/BALANÇAS E PESOS - EMPRESAX - General/CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx'
sys.argv = ['replica_period.py', PRE, CONTROLE, RAIZ, PASTA, '2026-12-04', '--rotas']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(PRE, 'replica_period.py'))
ativos, ult, arqs, ponte, REF = g['ativos'], g['ult'], g['arqs'], g['ponte'], g['REF']
leitor = runpy.run_path(os.path.join(PRE, 'leitor.py'))
tabela, ler = leitor['tabela'], leitor['ler']
dire = {str(r['Area']).strip(): str(r['Diretoria']).strip() for r in tabela(ler(CONTROLE, 'ÁREAS E DIRETORIAS'))}
desc = {}
for r in g['q']:
    if g['tx'](r.get('Recurso')) == 'CS-CALIB':
        desc.setdefault((g['tx'](r.get('Número do Ativo')) or '').upper(), g['tx'](r.get('Descrição do Ativo')))
iso = lambda d: d.isoformat() if d else None
arq_id = {a['id']: a for a in arqs}
# Situação = regra da Visão Operacional: PRÓX. CALIBRAÇÃO da planilha; vencida < hoje, vence em breve até 30 dias, em dia depois
JAN = 30
def sit_plan(p):
    if p is None: return 'Sem data'
    d = (p - REF).days
    return 'Vencida' if d < 0 else ('Vence em breve' if d <= JAN else 'Em dia')
fonte = {}
for i, r in enumerate(g['bal'], 1): fonte['B-%d' % i] = g['data'](r.get('ÚLTIMA CALIBRAÇÃO'))
for i, r in enumerate(g['pes'], 1): fonte['P-%d' % i] = g['data'](r.get('ÚLT. CALIBRAÇÃO'))
ordem = {'Vencida': 0, 'Vence em breve': 1, 'Em dia': 2, 'Sem data': 3}
unid = collections.OrderedDict()
for k, a in ativos.items():
    a['ultp'] = fonte[k]; a['sitp'] = sit_plan(a['prox'])
    if a['tipo'] == 'Balança': chave = k
    elif a['rota']: chave = 'R:' + a['rota'].upper()
    else: chave = k
    unid.setdefault(chave, []).append((k, a))
saida = []
for chave, mem in unid.items():
    k0, a0 = min(mem, key=lambda x: (ordem[x[1]['sitp']], x[1]['prox'] or dt.date.max))
    u = ult.get(k0)
    arq = arq_id.get(u['id']) if u else None
    rota = chave.startswith('R:')
    nprox = [a['prox'] for _, a in mem if a['prox']]
    nult = [a['ultp'] for _, a in mem if a['ultp']]
    ultp = max(nult) if nult else None
    saida.append(dict(
        id=chave, tipo='Rota' if rota else a0['tipo'],
        tag=a0['rota'] if rota else (a0['an'] or a0['tag']), tagCurta=a0['tag'] if not rota else None,
        desc=desc.get(((a0['rota'] if rota else a0['an']) or '').upper()),
        pesos=len(mem) if rota else (1 if a0['tipo'] == 'Peso' else 0),
        area=a0['area'], dir=dire.get(a0['area'], '—'),
        sit=a0['sitp'], prox=iso(min(nprox)) if nprox else None, ultp=iso(ultp),
        dias=(min(nprox) - REF).days if nprox else None,
        cal=iso(u['data']) if u else None, num=(arq['m'].get('NumeroCertificado') if arq else None),
        doc=arq['tipodoc'] if arq else None, arquivo=arq['nome'] if arq else None,
        caminho=('Certificados/%s/%s/%s/%s' % (arq['area'], arq['tipo'], arq['ano'], arq['nome'])) if arq else None,
        pend=bool(ultp and (not u or u['data'] < ultp)),
        nSit=dict(collections.Counter(a['sitp'] for _, a in mem)),
        membros=[a['an'] or a['tag'] for _, a in mem]))
PRE_WO = os.path.join(RAIZ, '_backup', '2026-12-05-prox-wo', 'preparado')
with contextlib.redirect_stdout(io.StringIO()):
    gw = runpy.run_path(os.path.join(PRE_WO, 'replica_wo.py'))
for s in saida:
    w = gw['res'].get(s['id'])
    s['proxwo'] = iso(w[0][0]) if w and w[0] else None
    s['nwo'] = w[0][1] if w and w[0] else None
for s in saida:
    if s['num'] is not None: s['num'] = str(s['num'])
tot = {t: dict(collections.Counter(a['sitp'] for a in ativos.values() if a['tipo'] == t)) for t in ('Balança', 'Peso')}
fora = sorted({p['tag'] for p in ponte if p['chave'] is None})
pend = [u for u in saida if u['pend']]
dados = dict(ref=iso(REF), janela=JAN, unidades=saida, totais=tot, nArquivos=len(arqs), nParaCompletar=sum(1 for a in arqs if a['pend']),
             foraCadastro=fora, nUnidPend=len(pend), nAtivosPend=sum(len(unid[u['id']]) for u in pend),
             nAtivos={'Balança': 57, 'Peso': 326}, ultimoCert=iso(max(p['data'] for p in ponte if p['data'])))
with open(os.path.join(RAIZ, 'prototipos', 'certificados', 'dados.js'), 'w', encoding='utf-8') as f:
    f.write('window.DADOS = ' + json.dumps(dados, ensure_ascii=False, default=str) + ';\n')
print(len(saida), 'unidades;', tot, 'arquivos', len(arqs), 'completar', dados['nParaCompletar'], 'fora', len(fora), 'pendentes (ativos)', dados['nAtivosPend'], 'unid', len(pend))
print(collections.Counter(u['tipo'] for u in saida), collections.Counter(u['sit'] for u in saida))
