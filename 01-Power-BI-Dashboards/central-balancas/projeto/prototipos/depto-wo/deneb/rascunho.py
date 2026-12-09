"""Rascunhos das specs com o departamento dono da WO (protótipo depto-wo, 01/12/2026) + página de teste em Vega.

Lê (sem alterar) deneb/simulacao-lista.json e deneb/programacao-semanal.json e grava nesta pasta:
  - simulacao-lista.json      : texto cinza do departamento à esquerda do selo da WO, limite do texto da esquerda
                                calculado, reagendada sem o dia da semana, "Departamento da WO" na dica;
  - programacao-semanal.json  : coluna WO 96 → 192 px com o departamento em x = 92, cabeçalho "Depto.",
                                Recurso 92 → 84, dias 80 → 68, descrição 280 → 264, dica com o departamento;
  - specs.js                  : specs atuais e rascunhos + dados de teste (dados reais de ../dados.js) para teste.html.
Campo novo nas duas consultas: DeptWO = Atividade_Ocorrencia[DepartamentoWO] (pedido de modelo; ver ../index.html).
Não gera nada no PBIP. Uso: python -I prototipos/depto-wo/deneb/rascunho.py
"""
import copy
import datetime as dt
import json
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..', '..', '..'))
CINZA = '#566978'
DEP_MAX = 100          # largura reservada ao departamento (o maior real, 134G-MANUT, mede 88,8 px em Arial 14)
PX_CAR = 8.9           # estimativa por caractere do departamento (Arial 14, maiúsculas e dígitos)
X_DEP = 92             # Programação: x do departamento (o número de 8 dígitos em Arial 16 termina em 85,3)


def ler(nome):
    with open(os.path.join(RAIZ, 'deneb', nome), encoding='utf-8') as f:
        return json.load(f)


def troca(texto, velho, novo):
    assert texto.count(velho) == 1, (velho[:80], texto.count(velho))
    return texto.replace(velho, novo)


# ---------------------------------------------------------------- Horizonte: lista de ocorrências
def lista():
    s = copy.deepcopy(ler('simulacao-lista.json'))
    s['description'] += (" RASCUNHO depto-wo (01/12/2026): nas linhas de WO (Planejado), o departamento dono da WO (DeptWO = "
                         "Atividade_Ocorrencia[DepartamentoWO]) em cinza, à esquerda do selo; 'Departamento da WO' na dica; "
                         "reagendada sem o dia da semana. Lista com 420 px (LARG_LISTA_SIM).")
    grupo = next(m for m in s['marks'] if m['type'] == 'group')
    marcas = grupo['marks']
    selo_w = "(length(datum.WorkOrder) * 7.6 + 14)"
    tem_dep = "planejado && datum.Origem == 'WO' && datum.WorkOrder && datum.DeptWO"
    dep_w = f"min({DEP_MAX}, length(datum.DeptWO) * {PX_CAR})"
    # dica: acrescenta a linha só nas linhas de WO
    dica = next(m for m in marcas if m['type'] == 'rect' and 'tooltip' in m['encode']['update'])
    t = dica['encode']['update']['tooltip']['signal']
    dica['encode']['update']['tooltip']['signal'] = f"merge({t}, {tem_dep} ? {{'Departamento da WO': datum.DeptWO}} : {{}})"
    # linha 2: limite calculado e reagendada sem o dia da semana
    l2 = next(m for m in marcas if m['type'] == 'text' and 'reagendada de' in m['encode']['update']['text'].get('signal', ''))
    u = l2['encode']['update']
    u['text']['signal'] = troca(u['text']['signal'],
                                "? ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom'][(day(datum.data) + 6) % 7] + ' ' + timeFormat(datum.data, '%d/%m') + ' · reagendada de '",
                                "? timeFormat(datum.data, '%d/%m') + ' · reagendada de '")
    assert u['limit'] == {'signal': 'planejado ? 200 : 300'}, u['limit']
    u['limit'] = {'signal': f"{tem_dep} ? width - 32 - {selo_w} - 6 - {dep_w} - 10 : planejado ? 200 : 300"}
    # texto do departamento: cópia do texto do selo, alinhado à direita, 6 px antes do selo
    i_selo = next(i for i, m in enumerate(marcas) if m['type'] == 'text'
                  and "datum.grupo == 0 ? 'sem WO' : 'a lançar'" in m['encode']['update']['text'].get('signal', ''))
    dep = copy.deepcopy(marcas[i_selo])
    du = dep['encode']['update']
    du['x'] = {'signal': f"width - 16 - {selo_w} - 6"}
    du['text'] = {'signal': f"{tem_dep} ? datum.DeptWO : ''"}
    du['fontWeight'] = {'value': 'normal'}
    du['fill'] = {'value': CINZA}
    du['align'] = {'value': 'right'}
    du['limit'] = {'value': DEP_MAX}
    du.pop('cursor', None)
    marcas.insert(i_selo + 1, dep)
    return s


# ---------------------------------------------------------------- Programação semanal: grade
def programacao():
    s = copy.deepcopy(ler('programacao-semanal.json'))
    s['description'] += (f" RASCUNHO depto-wo (01/12/2026): departamento dono da WO (DeptWO = Atividade_Ocorrencia[DepartamentoWO]) "
                         f"em cinza ao lado do número (x = {X_DEP}), cabeçalho 'Depto.', dica com o departamento.")
    novos = {'xAtivo': 192, 'xArea': 396, 'xRec': 510, 'xDesc': 594}
    for sig in s['signals']:
        if sig['name'] in novos:
            sig['value'] = novos[sig['name']]
        if sig['name'] == 'ld':
            assert sig['update'] == 'floor((width - 570 - 280) / 6)', sig
            sig['update'] = 'floor((width - 660 - 264) / 6)'
    for d in s['data']:
        if d['name'] == 'cabs':
            d['values'].insert(1, {'t': 'Depto.', 'c': 6})
            d['transform'][0]['expr'] = troca(d['transform'][0]['expr'], '[14, xAtivo, xArea, xRec, xDesc, xData]',
                                              f'[14, xAtivo, xArea, xRec, xDesc, xData, {X_DEP}]')
        if d['name'] == 'L':
            f = next(t for t in d['transform'] if t.get('as') == 'dica')
            f['expr'] = f"merge({f['expr']}, datum.wo != '' && datum.DeptWO ? {{'Departamento da WO': datum.DeptWO}} : {{}})"

    def procura(marcas):
        for m in marcas:
            yield m
            yield from procura(m.get('marks', []))
    todas = list(procura(s['marks']))
    corpo = next(m for m in todas if m['type'] == 'group' and any(
        x['type'] == 'text' and x['encode']['update'].get('text', {}).get('signal') == 'datum.woTxt' for x in m.get('marks', [])))
    i_wo = next(i for i, x in enumerate(corpo['marks']) if x['type'] == 'text' and x['encode']['update'].get('text', {}).get('signal') == 'datum.woTxt')
    wo = corpo['marks'][i_wo]
    wo['encode']['update']['limit'] = {'signal': f"datum.wo != '' && datum.DeptWO ? {X_DEP - 14 - 4} : xAtivo - 20"}
    dep = copy.deepcopy(wo)
    du = dep['encode']['update']
    du['x'] = {'value': X_DEP}
    du['text'] = {'signal': "datum.wo != '' && datum.DeptWO ? datum.DeptWO : ''"}
    du['fontSize'] = {'value': 14}
    du['fontWeight'] = {'value': 'normal'}
    du['fill'] = {'value': CINZA}
    du['limit'] = {'signal': f'xAtivo - {X_DEP} - 6'}
    corpo['marks'].insert(i_wo + 1, dep)
    # "folga" do rodapé ficava em xArea: fixa em 300, onde já estava
    folga = next(m for m in todas if m['type'] == 'text' and "'folga '" in m['encode']['update'].get('text', {}).get('signal', ''))
    assert folga['encode']['update']['x'] == {'signal': 'xArea'}
    folga['encode']['update']['x'] = {'value': 300}
    # nenhum outro uso de xArea/xAtivo fora das colunas
    return s


# ---------------------------------------------------------------- dados de teste (reais, ../dados.js)
def dados_teste():
    txt = open(os.path.join(AQUI, '..', 'dados.js'), encoding='utf-8').read()
    D = json.loads(txt[txt.index('{'):txt.rstrip().rindex(';')])
    A = D['atividades']
    ref = dt.date.fromisoformat(D['referencia'])
    ms = lambda d: d.isoformat() + 'T00:00:00'
    DS = ['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom']
    # Horizonte: as 12 WOs reais com a linha 2 mais longa (diretoria REFINARIA/REDUÇÃO + departamento longo) + 2 "a lançar"
    try:                                    # mede em Arial 14 (fonte do Windows) quando o Pillow existe
        from PIL import ImageFont
        fonte = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 140)
        mede = lambda t: fonte.getlength(t) / 10
    except Exception:
        mede = lambda t: len(t) * 7.5

    def chave(w):
        a = A[w['a']]
        d = dt.date.fromisoformat(w['data'])
        return mede(f"{DS[d.weekday()]} {d:%d/%m} · {a['per']} d · {a['dir']}") + mede(w['dep'] or '')
    wos = sorted(D['wos'], key=chave, reverse=True)[:12]
    lin = []
    for w in sorted(wos, key=lambda x: x['data']):
        a = A[w['a']]
        d = dt.date.fromisoformat(w['data'])
        lin.append(dict(Data=ms(d), AssetNumber=a['ativo'], TagAtivo=a['tag'] if a['tipo'] == 'balanca' else a['nome'], Per=a['per'],
                        Origem='WO', WorkOrder=w['no'], DeptWO=w['dep'], Area=a['area'], Diretoria=a['dir'], VisaoSel='Planejado',
                        HH=w['hh'], HHAtraso=None, Dias=(d - ref).days, Filtro=0, TecnicosL=1, HorasUteisL=7, HorasSabadoL=0,
                        IniL=ms(ref), FimL=ms(ref + dt.timedelta(days=7 * 52 - 1)), Reag=''))
    # um caso de WO reagendada (fictício: marca a 1ª WO como fora da grade, para ver o texto âmbar ao lado do departamento)
    r = lin[0]
    r['Reag'] = f"{r['TagAtivo']} (WO {r['WorkOrder']} em {r['Data'][8:10]}/{r['Data'][5:7]}; grade 01/01)"
    for a in [x for x in A if x['tipo'] == 'balanca'][:2]:
        d = dt.date.fromisoformat(D['grade'][str(a['id'])][-1])
        lin.append(dict(Data=ms(d), AssetNumber=a['ativo'], TagAtivo=a['tag'], Per=a['per'], Origem='Simulada', WorkOrder=None, DeptWO=None,
                        Area=a['area'], Diretoria=a['dir'], VisaoSel='Planejado', HH=a['hh'], HHAtraso=None, Dias=(d - ref).days, Filtro=0,
                        TecnicosL=1, HorasUteisL=7, HorasSabadoL=0, IniL=ms(ref), FimL=ms(ref + dt.timedelta(days=7 * 52 - 1)), Reag=''))
    # Programação: semana 2026-S52 (21 a 26/12), Planejado
    ini = ref + dt.timedelta(days=21)
    prog = []
    for w in D['wos']:
        d = dt.date.fromisoformat(w['data'])
        if not (ini <= d < ini + dt.timedelta(days=6)):
            continue
        a = A[w['a']]
        prog.append(dict(Atividade=a['cod'], Asset=a['ativo'], Tag=a['tag'], Recurso='CS-CALIB', Per=a['per'], Origem='WO', WO=w['no'],
                         Status=w['status'], Data=ms(d), HH=w['hh'], Situacao='WO lançada', Atras=0, Area=a['area'], Dir=a['dir'],
                         Desc=a['desc'], IniL=ms(ini), Total=None, Cap=35, CapU=7, CapS=0, AtrFora=0, HHFora=0, AtrSem=None, Prox=None,
                         DeptWO=w['dep']))
    tot = sum(p['HH'] for p in prog)
    for p in prog:
        p['Total'] = tot
    return lin, prog


def main():
    nova_lista, nova_prog = lista(), programacao()
    for nome, spec in (('simulacao-lista.json', nova_lista), ('programacao-semanal.json', nova_prog)):
        with open(os.path.join(AQUI, nome), 'w', encoding='utf-8') as f:
            f.write(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
    lin, prog = dados_teste()
    specs = dict(listaAtual=ler('simulacao-lista.json'), listaProposta=nova_lista,
                 progAtual=ler('programacao-semanal.json'), progProposta=nova_prog)
    with open(os.path.join(AQUI, 'specs.js'), 'w', encoding='utf-8') as f:
        f.write('// Gerado por rascunho.py — não editar à mão.\nwindow.SPECS = ' + json.dumps(specs, ensure_ascii=False)
                + ';\nwindow.TESTE = ' + json.dumps(dict(lista=lin, prog=prog), ensure_ascii=False) + ';\n')
    print(f'rascunhos gravados; teste: {len(lin)} linhas na lista, {len(prog)} na programação')


if __name__ == '__main__':
    main()
