"""Perfil coluna a coluna das 3 tabelas de lancamentos (Controle de Andaimes).
Uso: python -I perfil_andaimes.py <REF.xlsm> <REDUCAO.xlsm> <saida.json>
So leitura (openpyxl read_only=True, data_only=True; uma passada data_only=False so para saber se e formula).
"""
import sys, json, re, zipfile, unicodedata, collections, datetime as dt, warnings, time, posixpath
import xml.etree.ElementTree as ET
import openpyxl
from openpyxl.utils import get_column_letter as L, column_index_from_string as CI
warnings.filterwarnings("ignore")

REF, RED, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
ERR = {'#N/A', '#REF!', '#VALUE!', '#DIV/0!', '#NAME?', '#NUM!', '#NULL!', '#SPILL!', '#CALC!'}
HOJE = dt.datetime(2026, 12, 3)
ANO_MIN = 2025          # criterio de "data improvavel" (antes de 2025)
NBSP = '\xa0'

TABELAS = {
    "REFINARIA": dict(arq=REF, aba="FINANCEIRA REFINARIA", lo="Financeira_Refinaria", ref="B6:BT8108", neg=("B", "Q")),
    "REDUCAO":   dict(arq=RED, aba="FINANCEIRA REDUÇÃO",   lo="Financeira_Redução",   ref="B6:BG606",  neg=("B", "S")),
}
# colunas de entrada usadas no criterio de "linha real"
ENTRADA = ["TAG", "WO", "TIPO DE SERVIÇO", "CLASSIFICAÇÃO", "DATA INICIO", "ID PROJETO", "N° OS"]

# preco esperado por classificacao (mesma regra das formulas da coluna PRECO; linhas do contrato)
PRECO = {"RECOBRANÇA": (5, 7), "FIXO": (4.6, 30),   # preços FICTÍCIOS (versão do portfólio)
         "HORA NORMAL": (10.0, 3), "HR NORMAL": (10.0, 3), "SPOT": (10.0, 3), "PPU": (10.0, 3),
         "HORA EXTRA": (14.5, 4), "HR EXTRA": (14.5, 4),
         "NOTURNO": (11.2, 5), "PER.NOTURNO": (11.2, 5),
         "NOTURNO EX": (16.8, 6), "PER.NOTURNO EX": (16.8, 6)}


def vazio(v):
    return v is None or (isinstance(v, str) and v.strip(' \t\r\n' + NBSP) == '')


def erro(v):
    return isinstance(v, str) and v.strip() in ERR


def util(v):
    return not vazio(v) and not erro(v)


def norm(v):
    if v is None:
        return ''
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    s = str(v).replace(NBSP, ' ')
    return re.sub(r'\s+', ' ', s).strip().upper()


def sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))


DATA_TXT = re.compile(r'^\s*(\d{1,2})/(\d{1,2})/(\d{2,4})\s*$')


def como_data(v):
    """(datetime|None, origem)"""
    if isinstance(v, dt.datetime):
        return v, 'data'
    if isinstance(v, dt.date):
        return dt.datetime(v.year, v.month, v.day), 'data'
    if isinstance(v, str):
        m = DATA_TXT.match(v)
        if m:
            d, mo, a = map(int, m.groups())
            a = a + 2000 if a < 100 else a
            try:
                return dt.datetime(a, mo, d), 'texto'
            except ValueError:
                return None, 'texto-invalido'
    return None, None


def tipo(v):
    if isinstance(v, bool):
        return 'booleano'
    if isinstance(v, dt.datetime):
        return 'data' if (v.hour, v.minute, v.second) == (0, 0, 0) else 'data+hora'
    if isinstance(v, dt.date):
        return 'data'
    if isinstance(v, dt.time):
        return 'hora'
    if isinstance(v, (int, float)):
        return 'número'
    if isinstance(v, str):
        if DATA_TXT.match(v):
            return 'data-como-texto'
        if re.fullmatch(r'\s*-?\d+([.,]\d+)?\s*', v):
            return 'número-como-texto'
        return 'texto'
    return type(v).__name__


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def fmt(v):
    if isinstance(v, dt.datetime):
        return v.strftime('%d/%m/%Y') + ('' if (v.hour, v.minute) == (0, 0) else v.strftime(' %H:%M'))
    if isinstance(v, dt.time):
        return v.strftime('%H:%M')
    if isinstance(v, float):
        return f"{v:.4f}".rstrip('0').rstrip('.')
    return str(v)


def tabelas_excel(arq):
    """{aba: [(nome, ref)]} lendo o XML do pacote."""
    ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
          'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
          'p': 'http://schemas.openxmlformats.org/package/2006/relationships'}
    out = collections.defaultdict(list)
    with zipfile.ZipFile(arq) as z:
        wb = ET.fromstring(z.read('xl/workbook.xml'))
        rels = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        for sh in wb.find('m:sheets', ns):
            alvo = rels[sh.get('{%s}id' % ns['r'])]
            caminho = alvo.lstrip('/') if alvo.startswith('/') else posixpath.normpath('xl/' + alvo)
            rel = posixpath.join(posixpath.dirname(caminho), '_rels', posixpath.basename(caminho) + '.rels')
            if rel not in z.namelist():
                continue
            for r in ET.fromstring(z.read(rel)):
                if r.get('Type', '').endswith('/table'):
                    tp = posixpath.normpath(posixpath.join(posixpath.dirname(caminho), r.get('Target')))
                    t = ET.fromstring(z.read(tp))
                    out[sh.get('name')].append((t.get('name'), t.get('ref')))
    return dict(out)


def ler_tabela(chave, cfg):
    t0 = time.time()
    wb = openpyxl.load_workbook(cfg['arq'], read_only=True, data_only=True)
    ws = wb[cfg['aba']]
    m = re.fullmatch(r'([A-Z]+)(\d+):([A-Z]+)(\d+)', cfg['ref'])
    fim_col, fim_lin = CI(m.group(3)), int(m.group(4))
    topo = list(ws.iter_rows(min_row=4, max_row=6, max_col=fim_col, values_only=True))
    r4, r5, r6 = [list(r) + [None] * (fim_col - len(r)) for r in topo]
    ncab = fim_col
    # grupos de pecas: rotulos da linha 4 a partir da 1a coluna apos a de negocio
    ini_neg, fim_neg = CI(cfg['neg'][0]), CI(cfg['neg'][1])
    rot = [(i, v) for i, v in enumerate(r4, 1) if i > fim_neg and isinstance(v, str) and v.strip()]
    nums5 = [i for i, v in enumerate(r5, 1) if i > fim_neg and num(v)]
    fim_pecas = max(nums5)
    grupos = []
    for k, (i, nome) in enumerate(rot):
        fim = rot[k + 1][0] - 1 if k + 1 < len(rot) else fim_pecas
        grupos.append(dict(nome=nome, ini=i, fim=fim))
    ini_pecas = min(min(nums5), min(g['ini'] for g in grupos))
    # cabecalho de pecas da linha 6 (para comparar com linha 5)
    pecas_cab = [dict(col=L(c), l4=r4[c - 1], l5=r5[c - 1], l6=r6[c - 1]) for c in range(ini_pecas, fim_pecas + 1)]
    maxc = max(ncab, fim_pecas)
    linhas = []
    vazias_seguidas = 0
    ultima_qualquer = 0
    for i, row in enumerate(ws.iter_rows(min_row=7, max_row=fim_lin, max_col=maxc, values_only=True), 7):
        row = list(row) + [None] * (maxc - len(row))
        if any(not vazio(v) for v in row[1:]):
            ultima_qualquer = i
            vazias_seguidas = 0
            linhas.append((i, row))
        else:
            vazias_seguidas += 1
            linhas.append((i, row))
            if vazias_seguidas > 50000:   # REDUCAO declara ~1 milhao de linhas
                break
    lidas = linhas[-1][0] if linhas else 6
    linhas_total_intervalo = len(linhas)
    linhas = [x for x in linhas if x[0] <= ultima_qualquer]
    # colunas alem do cabecalho com dado
    alem = collections.Counter()
    print(chave, 'lidas ate', lidas, 'ultima com algo', ultima_qualquer, round(time.time() - t0, 1), 's', file=sys.stderr)
    return dict(r4=r4, r5=r5, r6=r6, ncab=ncab, grupos=grupos, ini_pecas=ini_pecas, fim_pecas=fim_pecas,
                pecas_cab=pecas_cab, linhas=linhas, linhas_intervalo=linhas_total_intervalo, lidas_ate=lidas, ultima=ultima_qualquer, alem=dict(alem), maxc=maxc)


def formulas(cfg, cols, ultima):
    """Conta, por coluna, quantas celulas sao formula x constante (linhas 7..ultima)."""
    wb = openpyxl.load_workbook(cfg['arq'], read_only=True, data_only=False, keep_vba=False)
    ws = wb[cfg['aba']]
    idx = {c: CI(c) for c in cols}
    res = {c: collections.Counter() for c in cols}
    const_lin = {c: [] for c in cols}
    for i, row in enumerate(ws.iter_rows(min_row=7, max_row=ultima, max_col=max(idx.values()), values_only=True), 7):
        for c, k in idx.items():
            v = row[k - 1] if k - 1 < len(row) else None
            if isinstance(v, str) and v.startswith('='):
                res[c]['fórmula'] += 1
            elif vazio(v):
                res[c]['vazio'] += 1
            else:
                res[c]['constante'] += 1
                const_lin[c].append(i)
    return {c: dict(res[c]) for c in cols}, const_lin


def perfil_coluna(vals_reais, vals_todas):
    n = len(vals_reais)
    tipos = collections.Counter(tipo(v) for v in vals_reais if util(v))
    preench = sum(1 for v in vals_reais if util(v))
    erros = collections.Counter(v.strip() for v in vals_reais if erro(v))
    erros_todas = sum(1 for v in vals_todas if erro(v))
    cont = collections.Counter(norm(v) if isinstance(v, str) else v for v in vals_reais if util(v))
    brutos = collections.Counter(v for v in vals_reais if util(v))
    esp = sum(1 for v in vals_reais if isinstance(v, str) and util(v) and v != v.strip(' \t' + NBSP))
    nb = sum(1 for v in vals_reais if isinstance(v, str) and NBSP in v)
    duplo = sum(1 for v in vals_reais if isinstance(v, str) and util(v) and '  ' in v.strip())
    # grafias diferentes (mesmo valor apos maiusc/acentos/espacos)
    grupos = collections.defaultdict(set)
    for v in brutos:
        if isinstance(v, str):
            grupos[sem_acento(norm(v))].add(v)
    variantes = [sorted(s) for s in grupos.values() if len(s) > 1]
    variantes.sort(key=lambda s: -sum(brutos[x] for x in s))
    # semanticas (so maiusc/acentos, ignorando espacos de borda)
    var_sem = [sorted(s) for s in grupos.values() if len({x.strip(' ' + NBSP).upper() for x in s}) > 1]
    numeros = [v for v in vals_reais if num(v)]
    datas = [como_data(v)[0] for v in vals_reais if util(v)]
    datas = [d for d in datas if d]
    horas = [v for v in vals_reais if isinstance(v, dt.time)]
    p = dict(n=n, preenchido=preench, pct=round(100 * preench / n, 1) if n else 0,
             tipos=dict(tipos.most_common()), distintos=len(cont),
             erros=dict(erros), pct_erro=round(100 * sum(erros.values()) / n, 1) if n else 0,
             erros_todas=erros_todas, n_todas=len(vals_todas),
             espacos_borda=esp, nbsp=nb, espaco_duplo=duplo,
             variantes=len(variantes), ex_variantes=[[repr(x) for x in s] for s in variantes[:6]],
             variantes_semanticas=len(var_sem), ex_var_sem=[[repr(x) for x in s] for s in var_sem[:6]],
             top=[(fmt(k) if not isinstance(k, str) else k, c) for k, c in cont.most_common(10)],
             todos=[(fmt(k) if not isinstance(k, str) else k, c) for k, c in cont.most_common()] if len(cont) <= 300 else None)
    if numeros:
        p['min'] = min(numeros); p['max'] = max(numeros); p['soma'] = sum(numeros)
        p['negativos'] = sum(1 for x in numeros if x < 0); p['zeros'] = sum(1 for x in numeros if x == 0)
    if datas:
        p['dmin'] = fmt(min(datas)); p['dmax'] = fmt(max(datas))
        p['datas_texto'] = sum(1 for v in vals_reais if isinstance(v, str) and DATA_TXT.match(v))
        p['ano_antes_min'] = sum(1 for d in datas if d.year < ANO_MIN)
        p['futuras'] = sum(1 for d in datas if d > HOJE)
        p['com_hora'] = sum(1 for v in vals_reais if isinstance(v, dt.datetime) and (v.hour, v.minute) != (0, 0))
    if horas:
        p['hmin'] = fmt(min(horas)); p['hmax'] = fmt(max(horas))
    return p


def main():
    res = {'gerado_em': dt.datetime.now().strftime('%d/%m/%Y %H:%M'), 'tabelas': {}}
    res['excel_tabelas'] = {'REF': tabelas_excel(REF), 'RED': tabelas_excel(RED)}
    lc = {}
    wb = openpyxl.load_workbook(REF, read_only=True, data_only=True)
    for r in wb['LINHAS CONTRATO'].iter_rows(min_row=2, values_only=True):
        if r[0] is not None:
            lc[int(r[0])] = (r[1], r[2], r[3])
    res['linhas_contrato'] = lc
    val = {}
    vws = wb['VALIDAÇÃO DE DADOS']
    vrows = list(vws.iter_rows(min_row=1, max_row=200, max_col=14, values_only=True))
    for c in range(14):
        h = vrows[0][c]
        if h:
            val[h] = [r[c] for r in vrows[1:] if c < len(r) and r[c] is not None]
    res['validacao'] = {k: [fmt(x) for x in v] for k, v in val.items()}
    resumos = [list(r) for r in wb['RESUMOS'].iter_rows(values_only=True)]
    res['resumos'] = [[fmt(x) if x is not None else '' for x in r] for r in resumos]
    # cabecalhos (linhas 3-4) com totais declarados
    dados = {}
    for chave, cfg in TABELAS.items():
        t = ler_tabela(chave, cfg)
        r6 = t['r6']
        ini, fim = CI(cfg['neg'][0]), CI(cfg['neg'][1])
        cab = {}
        for c in range(2, t['ncab'] + 1):
            if r6[c - 1] is not None:
                cab[str(r6[c - 1]).strip()] = c
        def col(nome):
            for k, c in cab.items():
                if norm(k) == norm(nome):
                    return c
            return None
        ent = [col(n) for n in ENTRADA if col(n)]
        reais, artef = [], []
        for i, row in t['linhas']:
            (reais if any(util(row[c - 1]) for c in ent) else artef).append((i, row))
        # FIXO: registros distintos entre as linhas "reais"
        chaves_reg = collections.Counter(tuple(norm(row[c - 1]) for c in ent) for i, row in reais)
        info = dict(listobject=cfg['lo'], intervalo=cfg['ref'], linhas_dados_no_intervalo=t['linhas_intervalo'], aba=cfg['aba'], arquivo=cfg['arq'].replace('\\', '/').split('/')[-1],
                    linhas_lidas_ate=t['lidas_ate'], ultima_linha_com_algo=t['ultima'],
                    linhas_varridas=len(t['linhas']), linhas_reais=len(reais), linhas_modelo=len(artef),
                    colunas_entrada_criterio=[L(c) + ' ' + str(r6[c - 1]) for c in ent],
                    registros_distintos_entrada=len(chaves_reg),
                    maior_repeticao=[(list(k), n) for k, n in chaves_reg.most_common(3)],
                    grupos=[dict(nome=g['nome'], cols=f"{L(g['ini'])}..{L(g['fim'])}", n=g['fim'] - g['ini'] + 1)
                            for g in t['grupos']],
                    pecas_cab=[dict(col=p['col'], l4=fmt(p['l4']) if p['l4'] is not None else '', l5=fmt(p['l5']) if p['l5'] is not None else '',
                                    l6=fmt(p['l6']) if p['l6'] is not None else '') for p in t['pecas_cab']],
                    colunas_alem_cabecalho=t['alem'])
        # cabecalho 4/5 vs 6 desalinhado?
        desal = []
        for p in t['pecas_cab']:
            l5, l6 = p['l5'], p['l6']
            if isinstance(l6, str) and re.fullmatch(r'\d+(,\d+)?', l6.strip()) and num(l5):
                if abs(float(l6.replace(',', '.')) - l5) > 1e-9:
                    desal.append((p['col'], fmt(l5), l6))
            elif num(l5) and not (isinstance(l6, str) and re.fullmatch(r'\d+(,\d+)?', l6.strip())):
                desal.append((p['col'], fmt(l5), l6))
        info['pecas_l5_vs_l6_diferentes'] = desal
        # topo (totais declarados na planilha)
        info['topo_linhas_1a5'] = []
        wbx = openpyxl.load_workbook(cfg['arq'], read_only=True, data_only=True)
        for k, row in enumerate(wbx[cfg['aba']].iter_rows(min_row=1, max_row=5, max_col=20, values_only=True), 1):
            info['topo_linhas_1a5'].append([(L(j), fmt(v)) for j, v in enumerate(row, 1) if v is not None])
        # catalogo
        catal = []
        todas_vals = [row for i, row in t['linhas']]
        cols_cat = [c for c in range(2, t['ncab'] + 1) if not (t['ini_pecas'] <= c <= t['fim_pecas'])]
        for c in cols_cat:
            nome = r6[c - 1]
            if nome is None and not any(util(row[c - 1]) for i, row in reais):
                continue
            p = perfil_coluna([row[c - 1] for i, row in reais], [row[c - 1] for row in todas_vals])
            p['col'] = L(c); p['nome'] = '' if nome is None else str(nome)
            p['zona'] = 'negócio' if ini <= c <= fim else 'extra (após peças)'
            catal.append(p)
        info['catalogo'] = catal
        # pecas por grupo
        gp = []
        for g in t['grupos']:
            cs = range(g['ini'], g['fim'] + 1)
            algum = sum(1 for i, row in reais if any(num(row[c - 1]) and row[c - 1] != 0 for c in cs))
            tudo_vazio = sum(1 for i, row in reais if all(vazio(row[c - 1]) for c in cs))
            err = sum(1 for i, row in reais for c in cs if erro(row[c - 1]))
            neg = sum(1 for i, row in reais for c in cs if num(row[c - 1]) and row[c - 1] < 0)
            frac = sum(1 for i, row in reais for c in cs if num(row[c - 1]) and not float(row[c - 1]).is_integer())
            txt = sum(1 for i, row in reais for c in cs if isinstance(row[c - 1], str) and util(row[c - 1]))
            qtd = sum(row[c - 1] for i, row in reais for c in cs if num(row[c - 1]))
            gp.append(dict(nome=g['nome'], cols=f"{L(g['ini'])}..{L(g['fim'])}", linhas_com_qtd=algum,
                           pct=round(100 * algum / len(reais), 1) if reais else 0, linhas_tudo_vazio=tudo_vazio,
                           celulas_erro=err, negativos=neg, fracionarios=frac, textos=txt, soma_qtd=qtd))
        info['pecas'] = gp
        # mensal
        cF, cV, cM, cP = col('FECHAMENTO'), col('VALOR (R$)'), col('METRAGEM (ml)'), col('PREÇO (R$/ml)')
        cW, cT, cS, cC = col('WO'), col('TAG'), col('TIPO DE SERVIÇO'), col('CLASSIFICAÇÃO')
        cDI, cDF, cID = col('DATA INICIO'), col('DATA FIM'), col('ID PROJETO')
        mens = collections.OrderedDict()
        for i, row in reais:
            f = row[cF - 1] if cF else None
            d, _ = como_data(f)
            k = d.strftime('%Y-%m') if d else ('(vazio)' if vazio(f) else '(erro)' if erro(f) else f'(texto) {f}')
            m = mens.setdefault(k, dict(linhas=0, valor=0.0, metragem=0.0, valor_nao_num=0, metr_nao_num=0, dia_diferente_de_1=0))
            m['linhas'] += 1
            if d and d.day != 1:
                m['dia_diferente_de_1'] += 1
            v = row[cV - 1] if cV else None
            if num(v): m['valor'] += v
            else: m['valor_nao_num'] += 1
            v = row[cM - 1] if cM else None
            if num(v): m['metragem'] += v
            else: m['metr_nao_num'] += 1
        info['mensal'] = dict(sorted(mens.items()))
        # mensal por tipo de servico / classificacao (linhas e valor)
        mt = collections.defaultdict(lambda: [0, 0.0])
        for i, row in reais:
            d, _ = como_data(row[cF - 1]) if cF else (None, None)
            k = (d.strftime('%Y-%m') if d else '(sem)', norm(row[cC - 1]) if cC else '')
            mt[k][0] += 1
            if cV and num(row[cV - 1]): mt[k][1] += row[cV - 1]
        info['mensal_classificacao'] = {f'{a}|{b}': v for (a, b), v in sorted(mt.items())}
        # verificacoes de linha
        ach = collections.defaultdict(list)
        mult = {c: t['r5'][c - 1] for c in range(t['ini_pecas'], t['fim_pecas'] + 1) if num(t['r5'][c - 1])}
        for i, row in reais:
            classif = norm(row[cC - 1]) if cC else ''
            preco = row[cP - 1] if cP else None
            met = row[cM - 1] if cM else None
            valor = row[cV - 1] if cV else None
            wo = norm(row[cW - 1]) if cW else ''
            ex = f"L{i} WO={wo or '-'} {classif}"
            esp = PRECO.get(classif)
            if esp is None:
                ach['classificação sem preço na regra'].append(f"L{i} classif={row[cC - 1]!r} preço={fmt(preco) if preco is not None else '-'}")
            elif not num(preco):
                ach['preço não numérico'].append(f"{ex} preço={preco!r}")
            elif abs(preco - esp[0]) > 0.005:
                ach['preço ≠ classificação'].append(f"{ex} preço={fmt(preco)} esperado={esp[0]} (linha {esp[1]})")
            if num(preco) and num(met) and num(valor) and abs(preco * met - valor) > 0.01:
                ach['VALOR ≠ METRAGEM × PREÇO'].append(f"{ex} valor={fmt(valor)} calc={preco * met:.2f}")
            if num(met):
                sp = sum(row[c - 1] * m for c, m in mult.items() if num(row[c - 1]))
                if abs(sp - met) > 0.01:
                    ach['METRAGEM ≠ Σ(peças × comprimento)'].append(f"{ex} metragem={fmt(met)} peças={sp:.2f}")
                if met <= 0:
                    ach['METRAGEM ≤ 0'].append(f"{ex} metragem={fmt(met)}")
            elif not erro(met):
                ach['METRAGEM vazia/não numérica'].append(f"{ex} metragem={met!r}")
            if num(valor) and valor <= 0:
                ach['VALOR ≤ 0'].append(f"{ex} valor={fmt(valor)}")
            if cW and not vazio(row[cW - 1]) and not re.fullmatch(r'WO\d{6,}', wo):
                ach['WO fora do padrão WO+dígitos'].append(f"L{i} WO={row[cW - 1]!r}")
            if cW and vazio(row[cW - 1]):
                ach['WO vazia'].append(f"L{i} TAG={norm(row[cT - 1]) if cT else ''}")
            di, _ = como_data(row[cDI - 1]) if cDI else (None, None)
            df, ofs = como_data(row[cDF - 1]) if cDF else (None, None)
            if di and df and df < di:
                ach['DATA FIM < DATA INICIO'].append(f"{ex} ini={fmt(di)} fim={fmt(df)}")
            fe, _ = como_data(row[cF - 1]) if cF else (None, None)
            if fe and df and classif not in ('RECOBRANÇA', 'FIXO'):
                ini_j = (dt.datetime(fe.year - 1, 12, 21) if fe.month == 1 else dt.datetime(fe.year, fe.month - 1, 21))
                fim_j = dt.datetime(fe.year, fe.month, 20)
                d0 = dt.datetime(df.year, df.month, df.day)
                if d0 < ini_j:
                    ach['DATA FIM antes da janela 21→20 do FECHAMENTO (exceto RECOBRANÇA/FIXO)'].append(f"{ex} fech={fe:%m/%Y} fim={fmt(df)}")
                elif d0 > fim_j:
                    ach['DATA FIM depois da janela 21→20 do FECHAMENTO (exceto RECOBRANÇA/FIXO)'].append(f"{ex} fech={fe:%m/%Y} fim={fmt(df)}")
            if fe and di and di > dt.datetime(fe.year, fe.month, 20) + dt.timedelta(days=1):
                ach['DATA INICIO depois do fim do FECHAMENTO'].append(f"{ex} fech={fe:%m/%Y} ini={fmt(di)}")
        info['achados_linha'] = {k: dict(n=len(v), ex=v[:10], todos=v if len(v) <= 60 else None, linhas=[int(re.match(r'L([0-9]+)', x).group(1)) for x in v]) for k, v in ach.items()}
        # duplicidades
        dup = collections.defaultdict(list)
        for i, row in reais:
            k = tuple(norm(row[c - 1]) for c in range(ini, fim + 1))
            dup[k].append(i)
        exatas = [v for v in dup.values() if len(v) > 1]
        info['duplicadas_exatas'] = dict(grupos=len(exatas), linhas=sum(len(v) for v in exatas), ex=[v[:5] for v in exatas[:10]])
        d2 = collections.defaultdict(list)
        for i, row in reais:
            if cW and util(row[cW - 1]):
                d2[(norm(row[cW - 1]), norm(row[cF - 1]) if cF else '', norm(row[cS - 1]) if cS else '')].append(i)
        dd = {k: v for k, v in d2.items() if len(v) > 1}
        info['dup_wo_mes_servico'] = dict(grupos=len(dd), linhas=sum(len(v) for v in dd.values()),
                                          ex=[f"{k[0]} | {k[2]} | linhas {v[:5]}" for k, v in list(dd.items())[:10]])
        # chaves para sobreposicao
        chaves = collections.defaultdict(list)
        for i, row in reais:
            fe, _ = como_data(row[cF - 1]) if cF else (None, None)
            mes = fe.strftime('%Y-%m') if fe else '(sem)'
            reg = dict(linha=i, mes=mes, servico=norm(row[cS - 1]) if cS else '', classif=norm(row[cC - 1]) if cC else '',
                       metragem=row[cM - 1] if cM and num(row[cM - 1]) else None,
                       valor=row[cV - 1] if cV and num(row[cV - 1]) else None,
                       tag=norm(row[cT - 1]) if cT else '', id=norm(row[cID - 1]) if cID else '')
            if cW and util(row[cW - 1]): chaves['WO|' + norm(row[cW - 1])].append(reg)
            if cT and util(row[cT - 1]): chaves['TAG|' + norm(row[cT - 1])].append(reg)
            if cID and util(row[cID - 1]): chaves['ID|' + norm(row[cID - 1])].append(reg)
        dados[chave] = chaves
        # WO em mais de um mes (dentro da tabela)
        wm = {k: sorted({r['mes'] for r in v}) for k, v in chaves.items() if k.startswith('WO|')}
        multi = {k: v for k, v in wm.items() if len(v) > 1}
        serv_multi = collections.Counter()
        for k in multi:
            serv_multi[' + '.join(sorted({r['servico'] for r in chaves[k]}))] += 1
        info['wo_varios_meses'] = dict(n=len(multi), de=len(wm),
                                       ex=[f"{k[3:]}: {', '.join(v)}" for k, v in list(multi.items())[:10]],
                                       servicos=dict(serv_multi.most_common(8)))
        # formula x constante nas colunas calculadas
        ccalc = [L(c) for c in (cM, cP, cV) if c]
        fc, cl = formulas(cfg, ccalc, t['ultima'])
        reais_set = {i for i, _ in reais}
        info['formula_x_constante'] = {f"{c} {r6[CI(c) - 1]}": dict(fc[c], constante_em_linha_real=sum(1 for x in cl[c] if x in reais_set),
                                                                   ex=[x for x in cl[c] if x in reais_set][:10]) for c in ccalc}
        res['tabelas'][chave] = info
    # sobreposicao entre tabelas
    sob = {}
    nomes = list(TABELAS)
    for tipo_k in ('WO', 'TAG'):
        sets = {n: {k for k in dados[n] if k.startswith(tipo_k + '|')} for n in nomes}
        par = {}
        for a in range(len(nomes)):
            for b in range(a + 1, len(nomes)):
                A, Bn = nomes[a], nomes[b]
                inter = sorted(sets[A] & sets[Bn])
                ex = []
                for k in inter[:10]:
                    ra = dados[A][k]; rb = dados[Bn][k]
                    ex.append(f"{k.split('|', 1)[1]}: {A} {[(r['linha'], r['mes'], r['servico'], r['metragem']) for r in ra[:2]]} × {Bn} {[(r['linha'], r['mes'], r['servico'], r['metragem']) for r in rb[:2]]}")
                # divergencia de metragem para mesma WO e mesmo servico
                div = 0
                if tipo_k == 'WO':
                    for k in inter:
                        for ra in dados[A][k]:
                            for rb in dados[Bn][k]:
                                if ra['servico'] == rb['servico'] and ra['metragem'] is not None and rb['metragem'] is not None and abs(ra['metragem'] - rb['metragem']) > 0.01:
                                    div += 1
                par[f'{A} × {Bn}'] = dict(n=len(inter), ex=ex, mesmo_servico_metragem_diferente=div)
        sob[tipo_k] = dict(por_tabela={n: len(sets[n]) for n in nomes}, pares=par)
    res['sobreposicao'] = sob
    cols = {}
    for n in nomes:
        info = res['tabelas'][n]
        cols[n] = {norm(c['nome']): c['col'] for c in info['catalogo'] if c['nome']}
        cols[n].update({'PEÇAS:' + norm(p['l6']): p['col'] for p in info['pecas_cab'] if p['l6']})
    a, b = nomes
    res['comparacao_colunas'] = dict(ambas=[(k, cols[a][k], cols[b][k]) for k in cols[a] if k in cols[b]],
                                     so_a=[(k, cols[a][k]) for k in cols[a] if k not in cols[b]],
                                     so_b=[(k, cols[b][k]) for k in cols[b] if k not in cols[a]])
    # dados fora do intervalo do ListObject (linhas abaixo e colunas a direita)
    fora = {}
    for n, cfg in TABELAS.items():
        m = re.fullmatch(r'([A-Z]+)(\d+):([A-Z]+)(\d+)', cfg['ref'])
        fc, fl = CI(m.group(3)), int(m.group(4))
        ws = openpyxl.load_workbook(cfg['arq'], read_only=True, data_only=True)[cfg['aba']]
        abaixo = 0; ult = 0; direita = collections.Counter()
        for i, row in enumerate(ws.iter_rows(min_row=7, max_col=fc + 20, values_only=True), 7):
            if i > fl and any(not vazio(v) for v in row[1:fc]):
                abaixo += 1; ult = i
            if i <= fl:
                for c in range(fc + 1, min(len(row), fc + 20) + 1):
                    if not vazio(row[c - 1]): direita[L(c)] += 1
        fora[n] = dict(linhas_abaixo_com_dado=abaixo, ultima_abaixo=ult, colunas_a_direita=dict(direita))
    res['fora_do_intervalo'] = fora
    json.dump(res, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)


if __name__ == '__main__':
    main()
