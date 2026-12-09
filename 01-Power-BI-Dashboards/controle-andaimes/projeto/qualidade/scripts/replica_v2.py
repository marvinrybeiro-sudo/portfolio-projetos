"""Replica das REGRAS DECIDIDAS (discovery/decisoes-colunas.md, 03/12/2026) sobre as tabelas cruas 2026
+ historico 2023-2025 da aba BD (so tendencia). Somente leitura; so biblioteca padrao (python -I).

Uso:
  python -I replica_v2.py <REF.xlsm> <RED.xlsm> <Base geral.xlsx> <saida dados.json> [saida_referencia.md]

Regras (espelho de modelagem/proposta-modelo.md; mudou la -> muda aqui):
  R1 Fonte: tabela Financeira_Refinaria (REF) e Financeira_Reducao (RED), linhas com FECHAMENTO.
  R2 Correcoes: tabela CORRECOES (chave + campo + valor original + corrigido); aplica so se a chave casar 1 linha
     e o valor atual = original (senao status 'ja corrigida na origem' / 'chave nao encontrada' / 'chave duplicada').
  R3 Grupo de cobranca (precedencia): SPOT (CLASSIF.=SPOT) > HH (TIPO SERV. HH/HH EMERGENCIA ou CLASSIF.=HH NORMAL AUT)
     > AJUSTE > DESMONTAGEM (TIPO SERV.) > RECOBRANCA / FIXO (CLASSIF.) > HORA NORMAL / HORA EXTRA / NOTURNO (CLASSIF.;
     NOTURNO EX -> NOTURNO; HR -> HORA). Sobra -> OUTRO (aviso).
  R4 Area/Diretoria (ajuste 05/12/2026): RED -> AREA crua; REF -> FUNCAO do de/para SOLICITANTE (Planilha2, nome sem acento,
     maiusculo, espaco unico; conflito -> 1a ocorrencia, A CONFIRMAR); sem de/para -> AREA crua. A Area EXIBIDA e o texto da
     fonte (decisao 05/12: sem renomear/unificar; so bordas invisiveis saem). DeParaArea (fonte + Area -> Diretoria) so atribui
     a Diretoria. Diretoria exibida: REFINARIA/PORTO/REDUCAO,
     Diretorias: REFINARIA, PORTO, REDUCAO, PAE (sem OUTRAS); ALMOXARIFADO e OFICINA CENTRAL (fora da Reducao) -> REFINARIA
     (decisao 05/12/2026). Origem (arquivo) fica so como coluna tecnica.
  R9 Classificacao de cobranca = CLASSIFICACAO normalizada (HR->HORA); tabela por TAG (chave normalizada, texto original exibido).
  R5 Andaime = linha sem SPOT. Asset = TAG normalizada (vazia -> fora da contagem distinta).
  R6 ml fisico = METRAGEM fora de SPOT e HH (HH = A CONFIRMAR). ml montado = HORA NORMAL+HORA EXTRA+NOTURNO+AJUSTE;
     ml desmontado = DESMONTAGEM; ml em permanencia = RECOBRANCA+FIXO.
  R7 Custo de permanencia = VALOR de RECOBRANCA+FIXO (FIXO = A CONFIRMAR); % = / Valor total (com SPOT).
  R8 Idade (meses completos) = DATA INICIO -> fim do ciclo (dia 20 do mes de FECHAMENTO); faixas 0 | 1-2 | 3-5 | 6-11 | 12-23 | 24+.
"""
import sys, os, json, datetime as dt, unicodedata
from collections import defaultdict, Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tabela_lite import ler_tabela, ler_aba

REF, RED, BG, OUT = sys.argv[1:5]
OUT_MD = sys.argv[5] if len(sys.argv) > 5 else None

from regras_andaimes import *  # noqa: F401,F403 — funcoes de regra (testadas)

# ---------------------------------------------------------------- tabela de correcoes (espelho da tabela Correcoes do modelo)
CORRECOES = [
    dict(id='C001', origem='Refinaria', fechamento='2026-09', tag='EQ-EQ-626-PI-52', wo='WO90012345', data_inicio='2026-09-01',
         tipo_servico='AJUSTE', campo='METRAGEM', original=1750.0, corrigido=61.15,
         motivo='METRAGEM digitada (1.750 ml) no lugar da soma das peças; soma das peças x comprimento = 61,15 ml',
         decidido_em='2026-12-03', decidido_por='usuário (discovery/decisoes-colunas.md)', linha_arquivo_ref=194),
    dict(id='C002', origem='Refinaria', fechamento='2026-09', tag='EQ-EQ-626-PI-52', wo='WO90012345', data_inicio='2026-09-01',
         tipo_servico='AJUSTE', campo='VALOR', original=17500.00, corrigido=611.50,
         motivo='VALOR recalculado = 61,15 ml x R$ 10,00 (HORA NORMAL, preço fictício)',
         decidido_em='2026-12-03', decidido_por='usuário (discovery/decisoes-colunas.md)', linha_arquivo_ref=194),
]
# de/para: resolucao dos nomes que ficam ambiguos depois de normalizar (tabela DeParaAjustes do modelo)
AJUSTES_DEPARA = {}   # preenchido abaixo: nome -> (cc, dir, motivo)

# ---------------------------------------------------------------- leitura
def carregar(arquivo, tabela, cols, origem):
    cab, L = ler_tabela(arquivo, tabela)
    nomes = dict(cab)
    falt = [k for k, c in cols.items() if nomes.get(c) != k]
    if falt:
        raise SystemExit('ColunasObrigatorias (%s): cabeçalho fora do lugar/ausente: %s' % (tabela, falt))
    out = []
    for r in L:
        if r.get(cols['FECHAMENTO']) is None: continue
        g = {k: r.get(c) for k, c in cols.items()}
        g['_row'] = r['_row']; g['origem'] = origem
        out.append(g)
    return out

COL_REF = {'FECHAMENTO': 'B', 'Tag': 'C', 'WO': 'D', 'TIPO DE SERVIÇO': 'E', 'TIPO DE ANDAIME': 'F', 'CLASSIFICAÇÃO': 'G',
           'DATA INICIO': 'H', 'SOLICITANTE': 'L', 'ÁREA': 'M', 'DESCRIÇÃO DA ATIVIDADE': 'N', 'METRAGEM (ml)': 'O', 'PREÇO (R$/ml)': 'P', 'VALOR (R$)': 'Q'}
COL_RED = {'FECHAMENTO': 'B', 'N° OS': 'D', 'TAG': 'E', 'WO': 'F', 'TIPO DE SERVIÇO': 'G', 'TIPO DE ANDAIME': 'H',
           'CLASSIFICAÇÃO': 'I', 'DATA INICIO': 'J', 'SOLICITANTE': 'N', 'ÁREA': 'O', 'DESCRIÇÃO': 'P', 'METRAGEM (ml)': 'Q',
           'PREÇO (R$/ml)': 'R', 'VALOR (R$)': 'S'}
def conf_pecas(arquivo, tabela, origem, col_ml, col_val, col_ts, col_cl):
    """Conferencia (nao altera nada): METRAGEM digitada x soma(qtd x comprimento da linha 5) nas 40 colunas apos VALOR."""
    cab, L = ler_tabela(arquivo, tabela, 2)
    cols = [c for c, _ in cab]; i = cols.index(col_val) + 1
    # na Reducao a 1a peca (0,5 m) tem o cabecalho 'Coluna1' e os rotulos seguintes estao deslocados: vale a POSICAO e a linha 5
    pc = cols[i:i + 40]
    r5 = next(x for x in L if x.get('_acima') and all(isinstance(x.get(c), float) for c in pc[:3]))
    out = []
    for x in L:
        if x.get('_acima') or x.get('B') is None: continue
        if grupo_cobranca(x.get(col_ts), x.get(col_cl)) in ('SPOT', 'HH'): continue
        soma = sum((x.get(c) or 0) * (r5.get(c) or 0) for c in pc if isinstance(x.get(c), float))
        ml = num(x.get(col_ml))
        if abs(soma - ml) > 0.01:
            out.append(dict(origem=origem, linha=x['_row'], fechamento=data(x['B']).strftime('%Y-%m'), tag=txt(x.get('C' if origem == 'Refinaria' else 'E')),
                            grupo=grupo_cobranca(x.get(col_ts), x.get(col_cl)), metragem=round(ml, 2), soma_pecas=round(soma, 2), valor=round(num(x.get(col_val)), 2)))
    return out

brutas = carregar(REF, 'Financeira_Refinaria', COL_REF, 'Refinaria') + carregar(RED, 'Financeira_Redução', COL_RED, 'Redução')

# de/para Planilha2 (E=NOME, F=FUNCAO=C.C, G=DIRETORIA), cabecalho na linha 5
P2 = ler_aba(BG, 'Planilha2', set('EFG'))
hdr = [r for r in P2 if txt(r.get('E')) == 'NOME']
if not hdr or txt(hdr[0].get('F')) != 'FUNCAO' or txt(hdr[0].get('G')) != 'DIRETORIA':
    raise SystemExit('ColunasObrigatorias (Planilha2): esperado NOME / FUNCAO / DIRETORIA')
SOL, CCDIR, VAR = {}, {}, defaultdict(list)
for r in P2:
    if r['_row'] <= hdr[0]['_row'] or not r.get('E'): continue
    k, cc, di = chave_nome(r['E']), borda(r.get('F')), txt(r.get('G'))
    VAR[k].append((r['_row'], str(r['E']), cc, di))
    SOL.setdefault(k, (cc, di))
    CCDIR.setdefault(cc, di)
AMBIGUOS = {k: v for k, v in VAR.items() if len({(x[2], x[3]) for x in v}) > 1}
for k, v in AMBIGUOS.items():
    AJUSTES_DEPARA[k] = (v[0][2], v[0][3], 'A CONFIRMAR — conflito na Planilha2 (%s); adotada a 1ª ocorrência (linha %d)' %
                          ('; '.join('L%d "%s" -> %s' % (x[0], x[1], x[2]) for x in v), v[0][0]))
for k, (cc, di, _) in AJUSTES_DEPARA.items(): SOL[k] = (cc, di)

# ---------------------------------------------------------------- linhas tratadas
def g(r, *nomes):
    for n_ in nomes:
        if n_ in r: return r[n_]
    return None

linhas, status_corr = [], {}
idx = defaultdict(list)
for r in brutas:
    fech = data(r['FECHAMENTO'])
    l = dict(origem=r['origem'], linha=r['_row'], fech=fech, mes=fech.strftime('%Y-%m'),
             tag=txt(g(r, 'Tag', 'TAG')), tag_cru=borda(g(r, 'Tag', 'TAG')), wo_cru=borda(r.get('WO')),
             desc=borda(g(r, 'DESCRIÇÃO DA ATIVIDADE', 'DESCRIÇÃO')), wo=txt(r.get('WO')), ts=txt(r.get('TIPO DE SERVIÇO')),
             cl=CLASSIF.get(txt(r.get('CLASSIFICAÇÃO')), txt(r.get('CLASSIFICAÇÃO'))),
             inicio=data(r.get('DATA INICIO')), sol=chave_nome(r.get('SOLICITANTE')), sol_cru=r.get('SOLICITANTE'), area=borda(r.get('ÁREA')),
             ml=num(r.get('METRAGEM (ml)')), preco=num(r.get('PREÇO (R$/ml)')), valor=num(r.get('VALOR (R$)')),
             ml_orig=None, valor_orig=None, corrigida='')
    idx[(l['origem'], l['mes'], l['tag'], l['wo'], l['inicio'].isoformat() if l['inicio'] else '', l['ts'])].append(l)
    linhas.append(l)

for c in CORRECOES:
    k = (c['origem'], c['fechamento'], c['tag'], c['wo'], c['data_inicio'], c['tipo_servico'])
    alvo = idx.get(k, [])
    campo = 'ml' if c['campo'] == 'METRAGEM' else 'valor'
    if len(alvo) == 0: st = 'Chave não encontrada (linha saiu da fonte?)'
    elif len(alvo) > 1: st = 'Chave duplicada (%d linhas) — não aplicada' % len(alvo)
    elif abs(alvo[0][campo] - c['original']) > 0.005:
        st = 'Já corrigida na origem (valor atual %.2f) — não aplicada' % alvo[0][campo]
    else:
        l = alvo[0]; l[campo + '_orig'] = l[campo]; l[campo] = c['corrigido']; l['corrigida'] += c['id'] + ' '
        st = 'Aplicada (linha %d do arquivo)' % l['linha']
    status_corr[c['id']] = st

# ---------------------------------------------------------------- DeParaArea (fonte + Area -> Diretoria; NAO renomeia a Area)
P2_AREA_DIR = {}
for r in P2:
    if r['_row'] <= hdr[0]['_row'] or not r.get('E') or not r.get('F'): continue
    P2_AREA_DIR.setdefault(borda(r['F']), txt(r.get('G')))
DEPARA_AREA = {}   # (fonte, area como na fonte, sem bordas) -> dict
def registra(fonte, bruto, diretoria=None):
    area = borda(bruto) or '(SEM ÁREA)'
    k = (fonte, area)
    if k in DEPARA_AREA: return DEPARA_AREA[k]
    if diretoria is None:
        diretoria = 'REDUÇÃO' if fonte == 'Redução' else P2_AREA_DIR.get(area) or ('PORTO' if 'PORTO' in area.upper() else 'REFINARIA')
    DEPARA_AREA[k] = dict(fonte=fonte, area=area, diretoria_fonte=diretoria, diretoria=diretoria_da_area(fonte, area, diretoria),
                          linhas_2026=0, valor_2026=0.0)
    return DEPARA_AREA[k]
for r in P2:
    if r['_row'] > hdr[0]['_row'] and r.get('E') and r.get('F'): registra('Planilha2', r['F'], txt(r.get('G')))
for l in linhas:
    registra('Refinaria (ÁREA crua)' if l['origem'] == 'Refinaria' else 'Redução', l['area'])

aviso = Counter()
for l in linhas:
    l['grupo'] = grupo_cobranca(l['ts'], l['cl'])
    if l['grupo'] == 'OUTRO': aviso['grupo OUTRO'] += 1
    if l['ts'] == 'MONTAGEM' and l['grupo'] in PERMANENCIA: aviso['MONTAGEM com classificação de permanência'] += 1
    if l['origem'] == 'Redução':
        d = DEPARA_AREA[('Redução', l['area'] or '(SEM ÁREA)')]; l['fonte_area'] = 'ÁREA crua (Redução)'
    elif l['sol'] in SOL:
        d = DEPARA_AREA[('Planilha2', SOL[l['sol']][0])]
        l['fonte_area'] = 'De/para A CONFIRMAR' if l['sol'] in AJUSTES_DEPARA else 'De/para (solicitante)'
    else:
        d = DEPARA_AREA[('Refinaria (ÁREA crua)', l['area'] or '(SEM ÁREA)')]; l['fonte_area'] = 'ÁREA crua (solicitante fora do de/para)'
    d['linhas_2026'] += 1; d['valor_2026'] += l['valor']
    l['area_d'] = d; l['area_n'] = d['area']; l['dir'] = d['diretoria']; l['dir_orig'] = d['diretoria_fonte']
    l['andaime'] = l['grupo'] != 'SPOT'
    l['ml_fis'] = 0.0 if l['grupo'] in SEM_ML_FISICO else l['ml']
    l['ml_mont'] = l['ml'] if l['grupo'] in MONTADO else 0.0
    l['ml_desm'] = l['ml'] if l['grupo'] == 'DESMONTAGEM' else 0.0
    l['ml_perm'] = l['ml'] if l['grupo'] in PERMANENCIA else 0.0
    l['v_perm'] = l['valor'] if l['grupo'] in PERMANENCIA else 0.0
    l['idade'] = idade_meses(l['inicio'], l['fech']) if l['grupo'] in PERMANENCIA else None
    l['faixa'] = faixa(l['idade']) if l['grupo'] in PERMANENCIA else None
    if l['grupo'] in PERMANENCIA and l['inicio'] is None: aviso['permanência sem DATA INICIO'] += 1
    if l['grupo'] in PERMANENCIA and l['inicio'] and l['inicio'] > fim_ciclo(l['fech']): aviso['permanência com DATA INICIO depois do fim do ciclo (idade = 0)'] += 1

# ---------------------------------------------------------------- historico BD 2023-2025 (so tendencia)
BD = ler_aba(BG, 'BD', set('AHQSUV'), linha_min=2)
hist = defaultdict(lambda: [0, 0.0, 0.0])
for r in BD:
    f = data(r.get('A'))
    if not f or f >= dt.date(2026, 1, 1): continue
    do = txt(r.get('V')) or '(SEM DIRETORIA)'
    h = hist[(f.strftime('%Y-%m'), diretoria_da_area('Redução' if do == 'REDUÇÃO' else 'Histórico', borda(r.get('H')), do), do)]
    h[0] += 1; h[1] += num(r.get('U')); h[2] += num(r.get('S'))

# ---------------------------------------------------------------- agregados
R2 = lambda x: round(x, 2)
DIRS = list(DIRETORIAS) + sorted({l['dir'] for l in linhas} - set(DIRETORIAS))   # PAE fica mesmo sem linhas em 2026
meses = sorted({l['mes'] for l in linhas})

def soma(sel):
    return dict(valor=R2(sum(l['valor'] for l in sel)), ml=R2(sum(l['ml'] for l in sel)), ml_fisico=R2(sum(l['ml_fis'] for l in sel)),
                ml_montado=R2(sum(l['ml_mont'] for l in sel)), ml_desmontado=R2(sum(l['ml_desm'] for l in sel)),
                ml_permanencia=R2(sum(l['ml_perm'] for l in sel)), linhas=len(sel), andaimes=sum(l['andaime'] for l in sel))

def agrupa(chave):
    g_ = defaultdict(list)
    for l in linhas: g_[chave(l)].append(l)
    return g_

mensal = [dict(mes=k[0], diretoria=k[1], area=k[2], grupo=k[3], **soma(v))
          for k, v in sorted(agrupa(lambda l: (l['mes'], l['dir'], l['area_n'], l['grupo'])).items())]

def assets(sel, so_perm=False):
    return len({l['tag'] for l in sel if l['andaime'] and l['tag'] and (not so_perm or l['grupo'] in PERMANENCIA)})

def kpi(sel):
    v = sum(l['valor'] for l in sel); vp = sum(l['v_perm'] for l in sel)
    k = soma(sel)
    k.update(assets=assets(sel), assets_permanencia=assets(sel, True), spot_valor=R2(sum(l['valor'] for l in sel if l['grupo'] == 'SPOT')),
             custo_permanencia=R2(vp), pct_permanencia=round(vp / v, 4) if v else None,
             valor_recobranca=R2(sum(l['valor'] for l in sel if l['grupo'] == 'RECOBRANÇA')),
             valor_fixo=R2(sum(l['valor'] for l in sel if l['grupo'] == 'FIXO')),
             idade_media_permanencia=(round(sum(l['idade'] for l in sel if l['idade'] is not None) / max(1, sum(1 for l in sel if l['idade'] is not None)), 1)
                                      if any(l['idade'] is not None for l in sel) else None))
    return k

kpis = []
for escopo in ['Total'] + DIRS:
    acum, ant = [], None
    for m in meses:
        sel = [l for l in linhas if l['mes'] == m and (escopo == 'Total' or l['dir'] == escopo)]
        k = kpi(sel); k.update(mes=m, diretoria=escopo)
        k['valor_m1'] = ant
        k['delta_pct'] = round((k['valor'] - ant) / ant, 4) if ant else None
        if sel: acum.append(k['valor'])
        k['media_ano'] = R2(sum(acum) / len(acum)) if acum else None
        ant = k['valor'] if sel else None
        kpis.append(k)

# contagens distintas (nao somaveis)
def dist_por(chave, nomes):
    return [dict(zip(nomes, k), assets=assets(v), assets_permanencia=assets(v, True), andaimes=sum(l['andaime'] for l in v))
            for k, v in sorted(agrupa(chave).items())]
distintos = dict(
    mes_diretoria_area=dist_por(lambda l: (l['mes'], l['dir'], l['area_n']), ('mes', 'diretoria', 'area')),
    mes_diretoria=dist_por(lambda l: (l['mes'], l['dir']), ('mes', 'diretoria')),
    mes_grupo=dist_por(lambda l: (l['mes'], l['grupo']), ('mes', 'grupo')),
    mes_diretoria_grupo=dist_por(lambda l: (l['mes'], l['dir'], l['grupo']), ('mes', 'diretoria', 'grupo')),
    mes=dist_por(lambda l: (l['mes'],), ('mes',)),
    ano_diretoria_area=dist_por(lambda l: (l['dir'], l['area_n']), ('diretoria', 'area')),
    ano_diretoria=dist_por(lambda l: (l['dir'],), ('diretoria',)),
    ano=[dict(assets=assets(linhas), assets_permanencia=assets(linhas, True), andaimes=sum(l['andaime'] for l in linhas))])

# faixas de idade (permanencia)
def faixas_por(chave, nomes):
    out = []
    for k, v in agrupa(lambda l: chave(l) + (l['grupo'], l['faixa']) if l['grupo'] in PERMANENCIA else None).items():
        if k is None: continue
        out.append(dict(zip(nomes + ('grupo', 'faixa'), k), ordem=FAIXAS.index(k[-1]), linhas=len(v), andaimes=len(v),
                        assets=assets(v), valor=R2(sum(l['valor'] for l in v)), ml=R2(sum(l['ml'] for l in v))))
    return sorted(out, key=lambda x: tuple(x[n] for n in nomes) + (x['grupo'], x['ordem']))
faixas_dir = faixas_por(lambda l: (l['mes'], l['dir']), ('mes', 'diretoria'))
faixas_area = faixas_por(lambda l: (l['mes'], l['dir'], l['area_n']), ('mes', 'diretoria', 'area'))

# top assets por custo de permanencia, acumulado de janeiro ate cada mes (geral e por diretoria)
por_tag = agrupa(lambda l: l['tag'] if l['tag'] and l['andaime'] else None)
por_tag.pop(None, None)
def ficha(tag, sel, ate):
    perm = [l for l in sel if l['grupo'] in PERMANENCIA]
    if not perm: return None
    a, dr = Counter(), Counter()
    for l in perm: a[l['area_n']] += l['valor']; dr[l['dir']] += l['valor']
    ult = max(l['mes'] for l in perm); ini = [l['inicio'] for l in perm if l['inicio']]
    idades = [l['idade'] for l in perm if l['mes'] == ult and l['idade'] is not None]
    return dict(mes_ate=ate, tag=tag, area=a.most_common(1)[0][0], diretoria=dr.most_common(1)[0][0],
                meses_recobrados=len({l['mes'] for l in perm}), meses_recobranca=len({l['mes'] for l in perm if l['grupo'] == 'RECOBRANÇA'}),
                meses_fixo=len({l['mes'] for l in perm if l['grupo'] == 'FIXO'}),
                valor_permanencia_acum=R2(sum(l['valor'] for l in perm)),
                valor_recobranca_acum=R2(sum(l['valor'] for l in perm if l['grupo'] == 'RECOBRANÇA')),
                valor_fixo_acum=R2(sum(l['valor'] for l in perm if l['grupo'] == 'FIXO')),
                valor_total_acum=R2(sum(l['valor'] for l in sel)), data_inicio_mais_antiga=min(ini).isoformat() if ini else None,
                ultimo_mes_cobrado=ult, cobrado_no_mes=(ult == ate), idade_meses_no_ultimo_mes=max(idades) if idades else None)
top_mes = []
for ate in meses:
    fichas = [f for f in (ficha(t, [l for l in v if l['mes'] <= ate], ate) for t, v in por_tag.items()) if f]
    fichas.sort(key=lambda f: -f['valor_permanencia_acum'])
    for i, f in enumerate(fichas[:30], 1): top_mes.append(dict(f, escopo='Total', posicao=i))
    for d in DIRS:
        for i, f in enumerate([f for f in fichas if f['diretoria'] == d][:15], 1): top_mes.append(dict(f, escopo=d, posicao=i))

# regras aplicadas: contagens
fonte = agrupa(lambda l: l['fonte_area'])
fora = agrupa(lambda l: l['sol'] if l['fonte_area'].startswith('ÁREA crua (solicitante') else None); fora.pop(None, None)
EXATO = {}
for k, v in VAR.items():
    for x in v: EXATO.setdefault(x[1], x[2])
amb_uso, amb_dif = Counter(), Counter(); amb_v, amb_dif_v = defaultdict(float), defaultdict(float)
for l in linhas:
    if l['fonte_area'] == 'De/para A CONFIRMAR':
        amb_uso[l['sol']] += 1; amb_v[l['sol']] += l['valor']
        if isinstance(l['sol_cru'], str) and l['sol_cru'] in EXATO and EXATO[l['sol_cru']] != SOL[l['sol']][0]:
            amb_dif[l['sol']] += 1; amb_dif_v[l['sol']] += l['valor']
corr = [dict(c, status=status_corr[c['id']], efeito=R2(c['corrigido'] - c['original']) if status_corr[c['id']].startswith('Aplicada') else 0.0)
        for c in CORRECOES]
depara_area = sorted((dict(d, valor_2026=R2(d['valor_2026'])) for d in DEPARA_AREA.values()),
                     key=lambda d: (d['diretoria'], d['area'], d['fonte']))
dim_area = []
for (dr, ar), v in sorted(agrupa(lambda l: (l['dir'], l['area_n'])).items()):
    dim_area.append(dict(diretoria=dr, area=ar,
                         diretoria_original=', '.join(sorted({l['dir_orig'] for l in v})),
                         fontes=sorted({l['area_d']['fonte'] for l in v}),
                         linhas_2026=len(v), valor_2026=R2(sum(l['valor'] for l in v))))
qi = defaultdict(set)
for a_ in dim_area: qi[(a_['diretoria'], chave_parecida(a_['area']))].add(a_['area'])
VA = {(a_['diretoria'], a_['area']): (a_['linhas_2026'], a_['valor_2026']) for a_ in dim_area}
quase_iguais = [dict(diretoria=k[0], areas=[dict(area=x, linhas_2026=VA[(k[0], x)][0], valor_2026=VA[(k[0], x)][1]) for x in sorted(v)])
                for k, v in sorted(qi.items()) if len(v) > 1]
regras = dict(
    areas_quase_iguais_so_informacao=quase_iguais,
    grupos=[dict(grupo=g_, linhas=sum(1 for l in linhas if l['grupo'] == g_), valor=R2(sum(l['valor'] for l in linhas if l['grupo'] == g_)),
                 ml=R2(sum(l['ml'] for l in linhas if l['grupo'] == g_))) for g_ in GRUPOS + ['OUTRO']],
    combinacoes_tipo_servico_classificacao=[dict(tipo_servico=k[0] or '(vazio)', classificacao=k[1] or '(vazio)', grupo=k[2], linhas=v)
                                            for k, v in sorted(Counter((l['ts'], l['cl'], l['grupo']) for l in linhas).items())],
    fonte_area=[dict(fonte=k, linhas=len(v), valor=R2(sum(l['valor'] for l in v))) for k, v in sorted(fonte.items())],
    solicitantes_fora_do_depara=sorted((dict(solicitante=k, linhas=len(v), valor=R2(sum(l['valor'] for l in v))) for k, v in fora.items()), key=lambda x: -x['linhas']),
    depara_a_confirmar=[dict(nome=k, area_adotada=v[0], diretoria=v[1], motivo=v[2], linhas_2026=amb_uso.get(k, 0),
                             valor_2026=R2(amb_v.get(k, 0)), linhas_que_mudam_vs_procv_exato=amb_dif.get(k, 0), valor_que_muda=R2(amb_dif_v.get(k, 0)))
                        for k, v in sorted(AJUSTES_DEPARA.items())],
    remapeadas_para_refinaria=[dict(area=k[0], fonte=k[1], diretoria_na_fonte=k[2], linhas_2026=len(v), valor_2026=R2(sum(l['valor'] for l in v)),
                                    por_mes={m: R2(sum(l['valor'] for l in v if l['mes'] == m)) for m in sorted({l['mes'] for l in v})})
                               for k, v in sorted(agrupa(lambda l: (l['area_n'], l['area_d']['fonte'], l['dir_orig']) if l['dir'] != l['dir_orig'] else ()).items()) if k],
    diretorias_sem_linhas_2026=[d for d in DIRS if not any(l['dir'] == d for l in linhas)],
    historico_remapeado_para_refinaria=[dict(mes=k[0], diretoria_na_fonte=k[2], linhas=v[0], valor=R2(v[1])) for k, v in sorted(hist.items()) if k[1] != k[2]],
    avisos=dict(aviso),
    metragem_x_pecas=conf_pecas(REF, 'Financeira_Refinaria', 'Refinaria', 'O', 'Q', 'E', 'G') + conf_pecas(RED, 'Financeira_Redução', 'Redução', 'Q', 'S', 'G', 'I'),
    ml_hh_excluido=R2(sum(l['ml'] for l in linhas if l['grupo'] == 'HH')),
    ml_spot_excluido=R2(sum(l['ml'] for l in linhas if l['grupo'] == 'SPOT')),
)
historico = [dict(mes=k[0], diretoria=k[1], diretoria_original=k[2], linhas=v[0], valor=R2(v[1]), ml=R2(v[2])) for k, v in sorted(hist.items())]
conf_arquivo = [dict(mes=k[0], arquivo=k[1], linhas=len(v), valor=R2(sum(l['valor'] for l in v)))
                for k, v in sorted(agrupa(lambda l: (l['mes'], l['origem'])).items())]

# ---- classificacao de cobranca (categoria propria) por mes x diretoria x area (+ grupo)
mensal_classificacao = [dict(mes=k[0], diretoria=k[1], area=k[2], classificacao=k[3], grupo=k[4], valor=R2(sum(l['valor'] for l in v)),
                             linhas=len(v), andaimes=sum(l['andaime'] for l in v), ml=R2(sum(l['ml'] for l in v)), ml_fisico=R2(sum(l['ml_fis'] for l in v)))
                        for k, v in sorted(agrupa(lambda l: (l['mes'], l['dir'], l['area_n'], l['cl'] or '(VAZIA)', l['grupo'])).items())]
CLS_ANO = {k: (len(v), R2(sum(l['valor'] for l in v)), R2(sum(l['ml_fis'] for l in v))) for k, v in agrupa(lambda l: l['cl'] or '(VAZIA)').items()}
classificacoes = [dict(classificacao=k, linhas=v[0], valor_2026=v[1], ml_fisico_2026=v[2],
                       grupos=sorted({l['grupo'] for l in linhas if (l['cl'] or '(VAZIA)') == k})) for k, v in sorted(CLS_ANO.items(), key=lambda x: -x[1][1])]

# ---- tabela por TAG (pesquisa). Chave = TAG normalizada (maiúscula, espaço único, sem NBSP); exibe o texto original mais frequente
WO_NULO = {'', 'N/A', 'NA', '-', 'WON/A', 'WO N/A', 'ATIVIDADE PLANTÃO', 'ATIVIDADE PLATÃO', '0'}
ULT = meses[-1]
tags, linhas_tag = [], {}
for k, v in agrupa(lambda l: l['tag'] or '(SEM TAG)').items():
    graf = Counter(l['tag_cru'] or '(SEM TAG)' for l in v)
    cls = defaultdict(float)
    for l in v: cls[l['cl'] or '(VAZIA)'] += l['valor']
    ini = [l['inicio'] for l in v if l['inicio']]
    dirs_, areas_ = Counter(), Counter()
    for l in v: dirs_[l['dir']] += l['valor']; areas_[(l['dir'], l['area_n'])] += l['valor']
    tags.append(dict(tag=graf.most_common(1)[0][0], chave=k, grafias=sorted(graf),
                     diretorias=[d for d, _ in dirs_.most_common()], areas=[dict(diretoria=a[0], area=a[1]) for a, _ in areas_.most_common()],
                     n_wos=len({l['wo'] for l in v if l['wo'] not in WO_NULO}), primeira_data_inicio=min(ini).isoformat() if ini else None,
                     meses_cobrados=len({l['mes'] for l in v}), valor_ano=R2(sum(l['valor'] for l in v)),
                     valor_mes=[R2(sum(l['valor'] for l in v if l['mes'] == m)) for m in meses],
                     valor_por_classificacao={c: R2(x) for c, x in sorted(cls.items(), key=lambda y: -y[1])},
                     ml_fisico=R2(sum(l['ml_fis'] for l in v)), linhas=len(v), andaimes=sum(l['andaime'] for l in v),
                     em_permanencia_ultimo_mes=any(l['mes'] == ULT and l['grupo'] in PERMANENCIA for l in v),
                     tem_spot=any(l['grupo'] == 'SPOT' for l in v)))
    linhas_tag[k] = [[l['mes'], l['wo_cru'], l['cl'] or '', round(l['ml'], 2), round(l['preco'], 2), round(l['valor'], 2), l['desc'][:60]]
                     for l in sorted(v, key=lambda l: (l['mes'], l['linha']))]
tags.sort(key=lambda t: -t['valor_ano'])
LIMITE = 6_000_000
tam = len(json.dumps(linhas_tag, ensure_ascii=False, separators=(',', ':')).encode('utf-8'))
LT_INFO = 'completas (%d linhas, %.1f MB)' % (sum(len(x) for x in linhas_tag.values()), tam / 1e6)
if tam > LIMITE / 2:   # folga para o resto do dados.js
    linhas_tag = {k: x[-12:] for k, x in linhas_tag.items()}; LT_INFO = 'só as 12 últimas por TAG (completas passariam de ~6 MB)'

def mtime(p): return dt.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d %H:%M')
dados = dict(
    meta=dict(gerado_em=dt.datetime.now().strftime('%Y-%m-%d %H:%M'), script='qualidade/scripts/replica_v2.py', versao_regras='v2.3 (05/12/2026: diretorias REFINARIA/PORTO/REDUÇÃO/PAE; Área = texto da fonte; classificação e TAG)',
              fontes=[dict(apelido='REF', arquivo=os.path.basename(REF), tabela='Financeira_Refinaria', gravado_em=mtime(REF), linhas=sum(1 for l in linhas if l['origem'] == 'Refinaria')),
                      dict(apelido='RED', arquivo=os.path.basename(RED), tabela='Financeira_Redução', gravado_em=mtime(RED), linhas=sum(1 for l in linhas if l['origem'] == 'Redução')),
                      dict(apelido='BD', arquivo=os.path.basename(BG), tabela='BD (2023–2025, só tendência) + Planilha2 (de/para)', gravado_em=mtime(BG))],
              aviso='Dados reais de uso interno. Protótipo: não publicar nem versionar fora do repositório privado.',
              regras='modelagem/proposta-modelo.md; decisões em discovery/decisoes-colunas.md',
              diretorias=DIRS, grupos=GRUPOS, faixas=FAIXAS,
              definicoes=dict(diretoria='REFINARIA, PORTO, REDUÇÃO, PAE (Planilha2 / Redução inteira); ALMOXARIFADO e OFICINA CENTRAL fora da Redução -> REFINARIA; PAE sem linhas em 2026 fica na lista com zero; CAPEX só no histórico',
                              area='texto da fonte, sem renomear: FUNCAO do de/para (Refinaria/Porto) ou ÁREA crua (Redução e sem de/para); só bordas invisíveis removidas. DeParaArea só atribui a Diretoria',
                              andaimes='linhas sem SPOT', assets='TAG distintas (sem SPOT, sem TAG vazia) — não somar entre recortes',
                              ml_fisico='METRAGEM sem SPOT e HH', ml_montado='HORA NORMAL+HORA EXTRA+NOTURNO+AJUSTE',
                              ml_permanencia='RECOBRANÇA+FIXO', custo_permanencia='VALOR de RECOBRANÇA+FIXO',
                              pct_permanencia='custo de permanência / valor total (com SPOT)',
                              idade='meses completos de DATA INICIO até o dia 20 do mês de FECHAMENTO',
                              top_assets='acumulado de janeiro até mes_ate; escopo Total (30) e por diretoria (15)')),
    kpis_mes=kpis, mensal=mensal, mensal_classificacao=mensal_classificacao, classificacoes=classificacoes,
    tags=tags, linhas_tag=dict(colunas=['mes', 'wo', 'classificacao', 'ml', 'preco', 'valor', 'descricao'], por_chave=linhas_tag, info=LT_INFO), distintos=distintos, faixas_idade_diretoria=faixas_dir, faixas_idade_area=faixas_area,
    top_assets_permanencia=top_mes, dim_area=dim_area, depara_area=depara_area, correcoes=corr, regras_aplicadas=regras,
    historico_bd=historico, conferencia_por_arquivo=conf_arquivo)
os.makedirs(os.path.dirname(os.path.abspath(OUT)), exist_ok=True)
json.dump(dados, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'), default=str)

# ---------------------------------------------------------------- saida legivel (bloco B da referencia)
br = lambda x: '-' if x is None else ('{:,.2f}'.format(x)).replace(',', '#').replace('.', ',').replace('#', '.')
bi = lambda x: ('{:,}'.format(x)).replace(',', '.')
pc = lambda x: '-' if x is None else ('%.1f%%' % (x * 100)).replace('.', ',')
o = ['### B.1 Por mês × diretoria', '',
     '| Mês | Diretoria | Linhas | Andaimes (s/ SPOT) | Assets | Valor (R$) | dos quais SPOT (R$) | ml físico | ml montado | ml desmont. | ml permanência | Custo permanência (R$) | % perm. | Valor M-1 | Δ% | Média do ano |',
     '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
for m in meses:
    for k in [x for x in kpis if x['mes'] == m and x['linhas']]:
        t = k['diretoria'] == 'Total'
        o.append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (
            m, '**Total**' if t else k['diretoria'], bi(k['linhas']), bi(k['andaimes']), bi(k['assets']),
            ('**%s**' % br(k['valor'])) if t else br(k['valor']), br(k['spot_valor']) if k['spot_valor'] else '-',
            br(k['ml_fisico']), br(k['ml_montado']), br(k['ml_desmontado']) if k['ml_desmontado'] else '-', br(k['ml_permanencia']),
            br(k['custo_permanencia']), pc(k['pct_permanencia']), br(k['valor_m1']), pc(k['delta_pct']), br(k['media_ano'])))
o += ['', '### B.2 Ano 2026 por diretoria × área (Área = texto da fonte)', '', '| Diretoria | Área | Linhas | Valor (R$) | Assets no ano |', '|---|---|---:|---:|---:|']
an = {(x['diretoria'], x['area']): x['assets'] for x in distintos['ano_diretoria_area']}
for a in sorted(dim_area, key=lambda a: (DIRS.index(a['diretoria']), -a['valor_2026'])):
    o.append('| %s | %s | %s | %s | %s |' % (a['diretoria'], a['area'], bi(a['linhas_2026']), br(a['valor_2026']), bi(an[(a['diretoria'], a['area'])])))
o += ['', '### B.3 Conferência técnica por arquivo (Origem oculta)', '', '| Mês | Arquivo Refinaria (R$) | Arquivo Redução (R$) |', '|---|---:|---:|']
ca = {(x['mes'], x['arquivo']): x['valor'] for x in conf_arquivo}
for m in meses: o.append('| %s | %s | %s |' % (m, br(ca.get((m, 'Refinaria'))), br(ca.get((m, 'Redução')))))
o += ['', '### B.4 Regras aplicadas (contagens 2026)', '']
o.append('- Valor por grupo: ' + ' · '.join('%s %s / %s' % (x['grupo'], bi(x['linhas']), br(x['valor'])) for x in regras['grupos'] if x['linhas']))
o.append('- Assets distintos por grupo (nov/26): ' + ' · '.join('%s %d' % (x['grupo'], x['assets']) for x in distintos['mes_grupo'] if x['mes'] == meses[-1]))
o.append('- Correções: ' + '; '.join('%s %s %s → %s: %s' % (c['id'], c['campo'], br(c['original']), br(c['corrigido']), c['status']) for c in corr))
o.append('- Fonte da área: ' + '; '.join('%s %s / %s' % (x['fonte'], bi(x['linhas']), br(x['valor'])) for x in regras['fonte_area']))
o.append('- De/para A CONFIRMAR: ' + '; '.join('%s → %s (%d linhas, %s; mudam vs PROCV exato: %d / %s)' % (x['nome'], x['area_adotada'], x['linhas_2026'], br(x['valor_2026']), x['linhas_que_mudam_vs_procv_exato'], br(x['valor_que_muda'])) for x in regras['depara_a_confirmar']))
o.append('- Remapeadas para REFINARIA (decisão 05/12/2026): ' + '; '.join('"%s" [%s, era %s] %d linhas / %s' % (x['area'], x['fonte'], x['diretoria_na_fonte'], x['linhas_2026'], br(x['valor_2026'])) for x in regras['remapeadas_para_refinaria']) + '; diretorias sem linhas em 2026: %s' % (', '.join(regras['diretorias_sem_linhas_2026']) or 'nenhuma'))
o.append('- Valor por classificação (2026): ' + ' · '.join('%s %s / %s' % (k, bi(v[0]), br(v[1])) for k, v in sorted(CLS_ANO.items(), key=lambda x: -x[1][1])))
o.append('- TAGs 2026: %d (chave normalizada; %d com mais de uma grafia na fonte); linhas_tag: %s' % (len(tags), sum(1 for t in tags if len(t['grafias']) > 1), LT_INFO))
o.append('- Áreas com grafia quase igual (só informação, NÃO unidas): ' + '; '.join('%s: %s' % (q['diretoria'], ' × '.join('"%s" (%d linhas / %s)' % (x['area'], x['linhas_2026'], br(x['valor_2026'])) for x in q['areas'])) for q in quase_iguais))
o.append('- METRAGEM × soma das peças: %d linhas com diferença (> 100 ml: L5830 ago/26 e L6037 set/26, esta corrigida)' % len(regras['metragem_x_pecas']))
o.append('- Avisos: %s; ml HH fora do ml físico: %s; ml SPOT fora: %s' % (dict(aviso), br(regras['ml_hh_excluido']), br(regras['ml_spot_excluido'])))
txt_out = '\n'.join(o)
print(txt_out)
if OUT_MD: open(OUT_MD, 'w', encoding='utf-8').write(txt_out + '\n')
