"""Gera qualidade/relatorios/2026-12-03-perfil-colunas.md a partir de perfil.json e sup.json."""
import json, sys, re
P = json.load(open('perfil.json', encoding='utf-8'))
S = json.load(open('sup.json', encoding='utf-8'))
OUT = sys.argv[1]
R, D = P['tabelas']['REFINARIA'], P['tabelas']['REDUCAO']
SR, SD = S['REFINARIA'], S['REDUCAO']


def br(x, dec=2):
    if x is None:
        return '-'
    if isinstance(x, str):
        return x
    s = f"{x:,.{dec}f}"
    return s.replace(',', 'X').replace('.', ',').replace('X', '.')


def n0(x):
    return br(x, 0)


def cel(s):
    return str(s).replace('|', '\\|').replace('\n', ' ')


def colp(T, nome):
    return next(c for c in T['catalogo'] if c['nome'].upper() == nome.upper())


def ach(T, k):
    return T['achados_linha'].get(k, dict(n=0, ex=[], linhas=[]))


def lin(lst, k=10):
    lst = list(lst)
    return ', '.join(str(x) for x in lst[:k]) + (f' … (+{len(lst) - k})' if len(lst) > k else '')


o = []
w = o.append
w('# Perfil coluna a coluna — lançamentos financeiros de andaimes (EMPRESAX)')
w('')
w(f"Gerado em {P['gerado_em']} por scripts Python (`openpyxl` em modo somente leitura, `data_only=True`). "
  'Nenhuma planilha foi alterada. **Dados reais: arquivo de uso local, não vai para portfólio nem para o Git sem o `portfolio-revisor`.**')
w('')
w('## 1. Escopo e fontes')
w('')
w('| Tabela (apelido) | Arquivo | Aba | ListObject | Intervalo usado |')
w('|---|---|---|---|---|')
for apel, T in (('REFINARIA', R), ('REDUÇÃO', D)):
    w(f"| {apel} | `{T['arquivo']}` | {T['aba']} | `{T['listobject']}` | {T['intervalo']} |")
w('')
w('- **Fora do escopo por decisão do usuário (não perfiladas):** aba FINANCEIRA FIXO - RECOBRANÇA (ListObject `Financeira_Refinaria2`), '
  '`Financeira_Redução5` (aba FINANCEIRA REDUÇÃO (2)) e `Financeira_Redução3` (aba CONFERENCIA01).')
w('- **Referência (só domínio/preço):** LINHAS CONTRATO e VALIDAÇÃO DE DADOS (arquivo REF. 2026).')
w('- O arquivo REF. 2026 estava aberto no Excel: os valores lidos são os **últimos salvos** em disco (valores em cache das fórmulas).')
fr = P['fora_do_intervalo']
w(f"- Dados fora dos intervalos: REFINARIA {fr['REFINARIA']['linhas_abaixo_com_dado']} linha(s) abaixo e "
  f"{len(fr['REFINARIA']['colunas_a_direita'])} coluna(s) à direita com valor; REDUÇÃO {fr['REDUCAO']['linhas_abaixo_com_dado']} linha(s) abaixo "
  f"(varredura até a linha 1.047.565 declarada) e {len(fr['REDUCAO']['colunas_a_direita'])} coluna(s) à direita.")
w('')
w('### Critério de "linha real"')
w('Linha dentro do intervalo do ListObject (a partir da linha 7) com **pelo menos um valor útil** (não vazio, não só espaços, não erro `#N/A/#REF!/#VALUE!/#DIV/0!`) '
  'em alguma coluna de entrada: ' + '; '.join(f"REFINARIA = {', '.join(R['colunas_entrada_criterio'])}" for _ in [0]) +
  f"; REDUÇÃO = {', '.join(D['colunas_entrada_criterio'])}. Colunas calculadas (METRAGEM, PREÇO, VALOR) não contam para o critério.")
w('')
w('| | REFINARIA | REDUÇÃO |')
w('|---|---:|---:|')
w(f"| Linhas de dados no intervalo (7..fim) | {n0(R['linhas_dados_no_intervalo'])} | {n0(D['linhas_dados_no_intervalo'])} |")
w(f"| Última linha com algum valor | {R['ultima_linha_com_algo']} | {D['ultima_linha_com_algo']} |")
w(f"| **Linhas reais** | **{n0(R['linhas_reais'])}** | **{n0(D['linhas_reais'])}** |")
w(f"| Linhas vazias ao fim do ListObject (modelo) | {n0(R['linhas_dados_no_intervalo'] - R['linhas_reais'])} | {n0(D['linhas_dados_no_intervalo'] - D['linhas_reais'])} |")
w(f"| Linhas com erro de fórmula nas colunas de negócio | 0 | 0 |")
w('')
w('Nas duas tabelas não há linhas "#N/A de modelo" dentro do intervalo: as linhas sem dado estão simplesmente vazias no fim do ListObject.')
w('')

# ---------- achados
w('## 2. Achados (gravidade, onde, quem corrige)')
w('')
w('| # | Gravidade | Tabela | Achado | Qtde | Linhas da planilha (até 10) | Quem corrige |')
w('|---|---|---|---|---:|---|---|')
tv = {x[0]: x for x in SR['top_valor']}
jan = R['mensal']['2026-01']; mar = R['mensal']['2026-03']; abr = R['mensal']['2026-04']; set_ = R['mensal']['2026-09']
lin_spot = [603, 2334, 2335, 3029]
spot_val = sum(tv[i][6] for i in lin_spot if i in tv)
spot_met = sum(tv[i][5] for i in lin_spot if i in tv)
A = []
A.append(('BLOQUEIA', 'REFINARIA', f"Valores globais (SPOT) lançados como metragem fictícia: VALOR/16,5 digitado como quantidade de tubo de 1 m (coluna T). "
          f"L603 = R$ {br(tv[603][6])} e {br(tv[603][5])} ml (é {br(100 * tv[603][5] / jan['metragem'], 1)}% da metragem de jan/2026); "
          f"as 4 linhas somam R$ {br(spot_val)} e {br(spot_met)} ml. Distorcem metragem, preço médio e produtividade.",
          len(lin_spot), lin(lin_spot), 'usuário (definir como lançar valor global) + modelo (separar metragem física de valor global)'))
e6037 = next(x for x in ach(R, 'METRAGEM ≠ Σ(peças × comprimento)')['todos'] if x.startswith('L6037'))
A.append(('BLOQUEIA', 'REFINARIA', f"METRAGEM digitada como constante sobre a fórmula e muito acima da soma das peças: {e6037}. "
          f"VALOR resultante R$ {br(tv[6037][6])} = {br(100 * tv[6037][6] / set_['valor'], 1)}% do valor de set/2026.",
          1, '6037', 'usuário'))
hh = ach(R, 'VALOR ≠ METRAGEM × PREÇO')
A.append(('ATENÇÃO', 'REFINARIA', "VALOR ≠ METRAGEM × PREÇO: quase todas são HH/valor avulso com METRAGEM = 1 (ou 0) e VALOR digitado; exceção L333 (RECOBRANÇA, 12.626 × calc. 14.478). Maior: L2279 HH EMERGÊNCIA R$ "
          f"{br(tv[2279][6])}. Entram na soma de metragem como 1 ml cada.", hh['n'], lin(hh['linhas']), 'modelo (tratar HH como tipo de cobrança próprio)'))
semp = ach(R, 'classificação sem preço na regra'); semm = ach(R, 'METRAGEM vazia/não numérica')
A.append(('ATENÇÃO', 'REFINARIA', "CLASSIFICAÇÃO 'HH NORMAL AUT' não tem preço na fórmula de PREÇO (fica vazio); VALOR digitado. Algumas também sem METRAGEM.",
          semp['n'], lin(semp['linhas']), 'usuário/modelo'))
fx = R['formula_x_constante']
A.append(('ATENÇÃO', 'REFINARIA', f"Colunas calculadas sobrescritas por constante: METRAGEM {fx['O METRAGEM (ml)']['constante_em_linha_real']}, "
          f"PREÇO {fx['P PREÇO (R$/ml)']['constante_em_linha_real']}, VALOR {fx['Q VALOR (R$)']['constante_em_linha_real']} linhas "
          f"(VALOR constante: 453 em RECOBRANÇA; só {hh['n']} divergem de METRAGEM × PREÇO).",
          fx['Q VALOR (R$)']['constante_em_linha_real'], lin(fx['Q VALOR (R$)']['ex']), 'usuário (manter fórmula) / modelo (recalcular)'))
fd = D['formula_x_constante']
A.append(('ATENÇÃO', 'REDUÇÃO', f"METRAGEM constante em {fd['Q METRAGEM (ml)']['constante_em_linha_real']} linhas e diferente da soma das peças "
          f"({ach(D, 'METRAGEM ≠ Σ(peças × comprimento)')['n']} linhas; ex.: andaime FIXO do pátio de lingotes 373,57 ml × peças 883,35). VALOR constante em "
          f"{fd['S VALOR (R$)']['constante_em_linha_real']} linhas; 1 diverge de METRAGEM × PREÇO (L269).",
          ach(D, 'METRAGEM ≠ Σ(peças × comprimento)')['n'], lin(ach(D, 'METRAGEM ≠ Σ(peças × comprimento)')['linhas']), 'usuário (confirmar qual vale)'))
A.append(('ATENÇÃO', 'REDUÇÃO', f"Cabeçalho das peças desalinhado: na linha 6 a coluna T se chama 'Coluna1' e os comprimentos estão deslocados 1 coluna à direita "
          f"em relação à linha 5 (multiplicadores usados no SUMPRODUCT da METRAGEM). {len(D['pecas_l5_vs_l6_diferentes'])} colunas divergem. "
          f"A coluna T ('Coluna1') tem quantidade ≠ 0 em {SD['T_coluna1_linhas_nao_zero']} linhas e entra na METRAGEM como tubo de 0,5 m.",
          len(D['pecas_l5_vs_l6_diferentes']), 'cabeçalho T6:BG6', 'usuário (confirmar significado) + modelo (mapear por posição, não pelo nome)'))
dfr = colp(R, 'DATA FIM'); dir_ = colp(R, 'DATA INICIO')
A.append(('ATENÇÃO', 'REFINARIA', f"Datas gravadas como texto 'dd/mm/aaaa': DATA FIM {n0(dfr['datas_texto'])} ({br(100 * dfr['datas_texto'] / R['linhas_reais'], 1)}%), "
          f"DATA INICIO {n0(dir_['datas_texto'])}. Ex.: L7 DATA FIM '19/12/2025'. Mais {n0(SR['data_hora_0300'])} datas com hora 03:00 (importação com fuso).",
          dfr['datas_texto'], lin([x[0] for x in SR['data_texto_ex']]), 'modelo (converter com cultura pt-BR) / usuário (padronizar)'))
A.append(('ATENÇÃO', 'REDUÇÃO', f"Datas como texto: DATA INICIO {colp(D, 'DATA INICIO')['datas_texto']}, DATA FIM {colp(D, 'DATA FIM')['datas_texto']} (jan/2026); "
          f"{SD['data_hora_0300']} datas com hora 03:00.", colp(D, 'DATA FIM')['datas_texto'], lin([x[0] for x in SD['data_texto_ex']]), 'modelo'))
A.append(('ATENÇÃO', 'REFINARIA', f"HORA INÍCIO/HORA FIM misturam hora e texto ('09:00' e '09:00:00'): texto em {n0(colp(R, 'HORA INÍCIO')['tipos'].get('texto', 0))} / "
          f"{n0(colp(R, 'HORA FIM')['tipos'].get('texto', 0))} linhas; DATA FIM com texto '16:25' (L{', L'.join(str(x[0]) for x in SR['texto_DF_nao_data'])}).",
          colp(R, 'HORA INÍCIO')['tipos'].get('texto', 0), lin([x[0] for x in SR['texto_DF_nao_data']]), 'modelo'))
A.append(('ATENÇÃO', 'REFINARIA', f"WO sem padrão: vazia {n0(SR['wo_vazia'])}; placeholders " +
          ', '.join(f"'{k}' {v}" for k, v in SR['wo_nao_padrao'][:7]) + f"; {n0(SR['wo_so_digitos'])} só com dígitos (sem prefixo 'WO'); sufixos '-10'/'-03'.",
          ach(R, 'WO fora do padrão WO+dígitos')['n'] + SR['wo_vazia'], lin(ach(R, 'WO vazia')['linhas']), 'usuário (padronizar) / modelo (normalizar)'))
A.append(('ATENÇÃO', 'REDUÇÃO', f"WO vazia {SD['wo_vazia']}; 'N/A' {SD['wo_nao_padrao'][0][1]} (andaimes FIXO).",
          SD['wo_vazia'] + SD['wo_nao_padrao'][0][1], lin(ach(D, 'WO vazia')['linhas']), 'usuário'))
dm = SR['dominio']; dd = SD['dominio']
A.append(('ATENÇÃO', 'REDUÇÃO', f"CLASSIFICAÇÃO usa vocabulário próprio: " + ', '.join(f"'{k}' {v}" for k, v in dd['CLASSIFICAÇÃO']['ex']) +
          " (lista de validação e REFINARIA usam 'HORA NORMAL'/'HORA EXTRA'). Preço está correto porque a fórmula da REDUÇÃO aceita 'HR …'.",
          dd['CLASSIFICAÇÃO']['linhas_fora'], '-', 'modelo (tabela de-para)'))
A.append(('ATENÇÃO', 'REDUÇÃO', f"ÁREA: {dd['ÁREA']['fora']} de {dd['ÁREA']['valores']} valores fora da VALIDAÇÃO (lista é da Refinaria) e grafias quase iguais: "
          "'ELETRODOS CHUMBAMENTO DE ANODOS' × 'ELETRODOS CHUMBAMENTOS DE ANODOS'; 'ELETRODOS MPR/ MANUTENÇÃO' × 'ELETRODOS MPR/MANUTENÇÃO'.",
          dd['ÁREA']['linhas_fora'], '-', 'usuário (lista de áreas da Redução)'))
cz = dict(SD['cruz_servico_classif']); czr = dict(SR['cruz_servico_classif'])
A.append(('ATENÇÃO', 'ambas', f"TIPO DE SERVIÇO × CLASSIFICAÇÃO incoerente: MONTAGEM cobrada como RECOBRANÇA (REDUÇÃO {cz.get('MONTAGEM × RECOBRANÇA', 0)}, "
          f"REFINARIA {czr.get('MONTAGEM × RECOBRANÇA', 0)}); REFINARIA 'MONTAGEM × FIXO' {czr.get('MONTAGEM × FIXO', 0)}; TIPO DE SERVIÇO vazio {czr.get(' × HH NORMAL AUT', 0)}.",
          cz.get('MONTAGEM × RECOBRANÇA', 0) + czr.get('MONTAGEM × RECOBRANÇA', 0), '-', 'usuário (confirmar)'))
a1 = ach(R, 'DATA FIM < DATA INICIO')
A.append(('ATENÇÃO', 'REFINARIA', 'DATA FIM anterior à DATA INICIO: ' + '; '.join(a1['ex']), a1['n'], lin(a1['linhas']), 'usuário'))
dmo = colp(R, 'DIAS DE MONTAGEM')
A.append(('ATENÇÃO', 'REFINARIA', f"DIAS DE MONTAGEM com mínimo {n0(dmo['min'])} e 1 '#VALUE!' (coluna calculada por NETWORKDAYS entre DATA INICIO e DATA FIM).", 2, '-', 'modelo (recalcular)'))
for k in ('DATA FIM antes da janela 21→20 do FECHAMENTO (exceto RECOBRANÇA/FIXO)', 'DATA FIM depois da janela 21→20 do FECHAMENTO (exceto RECOBRANÇA/FIXO)'):
    a2 = ach(R, k)
    A.append(('INFO', 'REFINARIA', k + ' (o mês de fechamento vai do dia 21 ao dia 20, conforme fórmula da linha 1). Ex.: ' + a2['ex'][0], a2['n'], lin(a2['linhas']), 'usuário (confirmar mês)'))
A.append(('ATENÇÃO', 'ambas', f"Espaços nas bordas: REFINARIA Tag {colp(R, 'Tag')['espacos_borda']}, WO {colp(R, 'WO')['espacos_borda']}, SOLICITANTE {colp(R, 'SOLICITANTE')['espacos_borda']}, "
          f"ÁREA {colp(R, 'ÁREA')['espacos_borda']} ('PORTO ', 'porto'); NBSP na Tag {colp(R, 'Tag')['nbsp']}; tabulação em 'EQ-736-BA-63'; "
          f"REDUÇÃO TAG {colp(D, 'TAG')['espacos_borda']}, SOLICITANTE {colp(D, 'SOLICITANTE')['espacos_borda']}.",
          colp(R, 'Tag')['espacos_borda'] + colp(D, 'TAG')['espacos_borda'], '-', 'modelo (Trim/Clean/NBSP)'))
A.append(('ATENÇÃO', 'ambas', "Grafias diferentes do mesmo valor: TIPO DE ANDAIME 'RODIZIO'×'RODÍZIO' (nas duas), 'HH'×'hh'; Tag 'EQ-030-PREDIO'×'EQ-030-PREDIO'; SOLICITANTE 'MOISES'×'MOISÉS', "
          "'JOSE SALES'×'JOSÉ SALES', 'HeNRIQUE PRATES'.", '-', '-', 'modelo (de-para) / usuário'))
A.append(('ATENÇÃO', 'REFINARIA', "TIPO DE ANDAIME com valores que não são tipo de andaime: " + ', '.join(f"'{k}' {v}" for k, v in dm['TIPO DE ANDAIME']['ex']) +
          f"; ÁREA 'ALMOXERIFADO CENTRAL' {dm['ÁREA']['ex'][0][1]} (fora da lista, grafia).", dm['TIPO DE ANDAIME']['linhas_fora'] + dm['ÁREA']['linhas_fora'], '-', 'usuário'))
A.append(('INFO', 'REDUÇÃO', f"TIPO DE SERVIÇO 'DESMONTAGEM' ({dd['TIPO DE SERVIÇO']['ex'][0][1]} linhas) e TIPO DE ANDAIME 'BARREIRA FISICA' não existem na VALIDAÇÃO DE DADOS.",
          dd['TIPO DE SERVIÇO']['linhas_fora'], '-', 'usuário (ampliar lista)'))
A.append(('INFO', 'REFINARIA', "Colunas BI..BT (HORAS TOTAIS, HORAS ESPECIFICAS, Coluna1..Coluna10) 100% vazias; DIRETORIA/QUANTIDADE DE TUBOS/DIAS DE MONTAGEM só em 55–68% das linhas (fórmula não estendida a todas).",
          '-', 'BI6:BT6', 'modelo (descartar)'))
A.append(('INFO', 'ambas', f"Mesma WO + mesmo FECHAMENTO + mesmo TIPO DE SERVIÇO em mais de uma linha: REFINARIA {R['dup_wo_mes_servico']['grupos']} grupos / {n0(R['dup_wo_mes_servico']['linhas'])} linhas; "
          f"REDUÇÃO {D['dup_wo_mes_servico']['grupos']} / {D['dup_wo_mes_servico']['linhas']} (inclui 'N/A'). Linhas 100% idênticas: 0 nas duas. Pode ser legítimo (vários andaimes por WO).",
          R['dup_wo_mes_servico']['linhas'], ', '.join(R['dup_wo_mes_servico']['ex'][:3]), 'usuário (confirmar se é 1 andaime por linha)'))
A.append(('INFO', 'ambas', f"Totais do topo da planilha batem com a soma das linhas reais: REFINARIA Q4 = R$ {br(R['catalogo'][-1]['soma'] if False else colp(R, 'VALOR (R$)')['soma'])}; "
          f"REDUÇÃO R4 = R$ {br(colp(D, 'VALOR (R$)')['soma'])}, E4 = {br(colp(D, 'METRAGEM (ml)')['soma'])} ml, D4 = {colp(D, 'ID PROJETO')['preenchido']} (contagem de ID PROJETO numérico).",
          '-', 'Q4 / R4, E4, D4', '-'))
A.append(('INFO', 'REFINARIA', "Topo da aba com fórmulas quebradas (#REF! em D1, E1, C4 'RECOBRANÇAS PRESTES A VENCER') — não afeta as linhas do ListObject.", '-', 'D1, E1, C4', 'usuário'))
for i, (g, t, a, q, l, qc) in enumerate(A, 1):
    w(f"| {i} | {g} | {t} | {cel(a)} | {q if isinstance(q, str) else n0(q)} | {cel(l)} | {qc} |")
w('')

# ---------- mensal
w('## 3. Visão mês a mês (FECHAMENTO)')
w('')
w('FECHAMENTO é sempre o dia 1 do mês (nenhuma exceção nas duas tabelas). Soma só de valores numéricos.')
w('')
w('| FECHAMENTO | REFINARIA linhas | REFINARIA VALOR (R$) | REFINARIA METRAGEM (ml) | REDUÇÃO linhas | REDUÇÃO VALOR (R$) | REDUÇÃO METRAGEM (ml) | Total linhas | Total VALOR (R$) |')
w('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
meses = sorted(set(R['mensal']) | set(D['mensal']))
tot = [0, 0, 0, 0, 0, 0]
z = dict(linhas=0, valor=0, metragem=0, metr_nao_num=0)
for m in meses:
    a, b = R['mensal'].get(m, z), D['mensal'].get(m, z)
    w(f"| {m} | {n0(a['linhas'])} | {br(a['valor'])} | {br(a['metragem'])} | {n0(b['linhas'])} | {br(b['valor'])} | {br(b['metragem'])} | {n0(a['linhas'] + b['linhas'])} | {br(a['valor'] + b['valor'])} |")
    for k, v in enumerate([a['linhas'], a['valor'], a['metragem'], b['linhas'], b['valor'], b['metragem']]):
        tot[k] += v
w(f"| **Total** | **{n0(tot[0])}** | **{br(tot[1])}** | **{br(tot[2])}** | **{n0(tot[3])}** | **{br(tot[4])}** | **{br(tot[5])}** | **{n0(tot[0] + tot[3])}** | **{br(tot[1] + tot[4])}** |")
w('')
nm = {m: R['mensal'][m]['metr_nao_num'] for m in R['mensal'] if R['mensal'][m]['metr_nao_num']}
w(f"METRAGEM não numérica (vazia) na REFINARIA: {', '.join(f'{k}: {v}' for k, v in nm.items())}. VALOR não numérico: 0 nas duas.")
w('**Atenção:** os totais incluem as linhas dos achados 1–3 (valores globais SPOT, L6037 e HH). A metragem de jan, mar, abr e set/2026 da REFINARIA está inflada por elas.')
w('')
w('### Valor (R$) por mês × CLASSIFICAÇÃO')
for apel, T in (('REFINARIA', R), ('REDUÇÃO', D)):
    mc = T['mensal_classificacao']
    cls = sorted({k.split('|')[1] for k in mc}, key=lambda c: -sum(v[1] for k, v in mc.items() if k.split('|')[1] == c))
    w('')
    w(f"**{apel}** (linhas / R$)")
    w('')
    w('| Mês | ' + ' | '.join(c or '(vazio)' for c in cls) + ' |')
    w('|---|' + '---:|' * len(cls))
    for m in meses:
        w(f"| {m} | " + ' | '.join((f"{mc[m + '|' + c][0]} / {br(mc[m + '|' + c][1], 0)}" if m + '|' + c in mc else '-') for c in cls) + ' |')
w('')

w('### Conferência com a aba RESUMOS (tabela dinâmica do arquivo REF. 2026)')
w('')
rs = P['resumos']
w('Filtros gravados na dinâmica: ' + '; '.join(f"{r[0]} = {r[1]}" for r in rs[:2]) + '. A fonte da dinâmica não foi verificada (openpyxl não lê o cache de forma confiável).')
w('')
mapa = {'FIXO': 'FIXO', 'PER.NOTURNO EX': 'NOTURNO EX', 'RECOBRANÇA': 'RECOBRANÇA', 'PPU': 'PPU', 'SPOT': 'SPOT', 'HH NORMAL': 'HORA NORMAL', 'HH EXTRA': 'HORA EXTRA'}
mc = R['mensal_classificacao']
w('| TIPO DE COBRANÇA (RESUMOS) | RESUMOS (R$) | REFINARIA mar/2026 (R$) | Diferença |')
w('|---|---:|---:|---:|')
for r in rs[4:]:
    if not r or not r[0] or r[0] == 'Total Geral':
        continue
    v = float(r[1]); cls = mapa.get(r[0], r[0])
    me = mc.get('2026-03|' + cls, [0, 0.0])[1]
    w(f"| {r[0]} (= {cls}) | {br(v)} | {br(me)} | {br(round(v - me, 2) + 0.0)} |")
tg = next(float(r[1]) for r in rs if r and r[0] == 'Total Geral')
w(f"| Total Geral | {br(tg)} | {br(R['mensal']['2026-03']['valor'])} | {br(tg - R['mensal']['2026-03']['valor'])} |")
w('')
w('Leitura: as classes com preço por ml batem com a REFINARIA de mar/2026; FIXO e PPU não. A dinâmica deve ter outra fonte para FIXO/PPU (provavelmente inclui outra tabela) — **confirmar com o usuário** antes de usar RESUMOS como referência.')
w('')

# ---------- catalogo
def catalogo(apel, T):
    w(f"## {'4' if apel == 'REFINARIA' else '5'}. Catálogo de colunas — {apel} ({n0(T['linhas_reais'])} linhas reais)")
    w('')
    w('% preenchido e % erro calculados sobre as linhas reais. Peças estão na seção 6.')
    w('')
    w('| Col | Nome | Tipo inferido | % preench. | Distintos | Mín | Máx | % erro | Problemas |')
    w('|---|---|---|---:|---:|---|---|---:|---|')
    for c in T['catalogo']:
        tipos = ', '.join(f"{k} {v}" for k, v in c['tipos'].items()) or '(vazia)'
        mn = c.get('dmin', c.get('hmin', br(c['min']) if 'min' in c else ''))
        mx = c.get('dmax', c.get('hmax', br(c['max']) if 'max' in c else ''))
        pr = []
        if c['espacos_borda']: pr.append(f"espaço na borda {c['espacos_borda']}")
        if c['nbsp']: pr.append(f"NBSP {c['nbsp']}")
        if c['espaco_duplo']: pr.append(f"espaço duplo {c['espaco_duplo']}")
        if c['variantes']: pr.append(f"{c['variantes']} grupos de grafia")
        if c.get('datas_texto'): pr.append(f"data como texto {c['datas_texto']}")
        if c.get('com_hora'): pr.append(f"data com hora {c['com_hora']}")
        if c.get('ano_antes_min'): pr.append(f"ano < 2025: {c['ano_antes_min']}")
        if c.get('negativos'): pr.append(f"negativos {c['negativos']}")
        if c.get('zeros') and c['nome'] not in ('DIAS DE MONTAGEM',): pr.append(f"zeros {c['zeros']}")
        if 'texto' in c['tipos'] and len(c['tipos']) > 1: pr.append('tipos misturados')
        if c['erros']: pr.append('erros ' + ', '.join(f"{k} {v}" for k, v in c['erros'].items()))
        w(f"| {c['col']} | {cel(c['nome'])} | {tipos} | {br(c['pct'], 1)} | {n0(c['distintos'])} | {mn} | {mx} | {br(c['pct_erro'], 1)} | {cel('; '.join(pr))} |")
    w('')
    w('**Top 10 valores (colunas categóricas) e grafias divergentes**')
    w('')
    for c in T['catalogo']:
        if not c['top']:
            continue
        cat = c['distintos'] <= 120 or c['nome'].upper() in ('TAG', 'WO')
        if not cat:
            continue
        w(f"- **{c['col']} {c['nome']}**: " + '; '.join(f"{cel(k)} ({n0(v)})" for k, v in c['top']))
        if c['ex_variantes']:
            w(f"  - grafias: " + ' | '.join(' × '.join(s) for s in c['ex_variantes'][:4]))
    w('')


catalogo('REFINARIA', R)
catalogo('REDUÇÃO', D)

# ---------- pecas
w('## 6. Peças (somadas por grupo)')
w('')
w('Grupos pelo rótulo da linha 4; comprimento (multiplicador da METRAGEM) na linha 5; nome da coluna do ListObject na linha 6. '
  'Os nomes de encaixe da linha 6 (0,52; 0,753; 14; 1,55; 26; 2,57; 32) são os nomes duplicados que o Excel renomeou (0,5→0,52, 1→14, 2→26 …).')
w('')
for apel, T in (('REFINARIA', R), ('REDUÇÃO', D)):
    w(f"**{apel}**")
    w('')
    w('| Grupo (linha 4) | Colunas | Nº colunas | Linhas com qtd > 0 | % | Linhas com grupo todo vazio | Soma de quantidades | Fracionários | Textos | Erros |')
    w('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for g, gi in zip(T['pecas'], T['grupos']):
        w(f"| {g['nome']} | {g['cols']} | {gi['n']} | {n0(g['linhas_com_qtd'])} | {br(g['pct'], 1)} | {n0(g['linhas_tudo_vazio'])} | {br(g['soma_qtd'])} | {g['fracionarios']} | {g['textos']} | {g['celulas_erro']} |")
    w('')
    w('Cabeçalhos (col: linha 5 → linha 6): ' + '; '.join(f"{p['col']}: {p['l5']}→{p['l6']}" for p in T['pecas_cab']))
    w('')
w(f"- REFINARIA: a soma de TUBO LISO inclui as quantidades fictícias dos lançamentos SPOT (achado 1). Há quantidades fracionárias em ACESSÓRIOS LINEARES: confirmar com o usuário a unidade (peça ou metro).")
w(f"- REDUÇÃO: grupo de encaixe 'TUDO DE ENCAIXE' (grafia do rótulo) quase não é usado ({D['pecas'][1]['linhas_com_qtd']} linhas). Ver achado 7 sobre o deslocamento do cabeçalho.")
w('')

# ---------- comparacao colunas
cc = P['comparacao_colunas']
w('## 7. Comparação de colunas entre as duas tabelas')
w('')
w('| Coluna | REFINARIA | REDUÇÃO | Observação |')
w('|---|---|---|---|')
for k, a, b in cc['ambas']:
    if k.startswith('PEÇAS:'):
        continue
    obs = ''
    if k == 'TAG': obs = "cabeçalho 'Tag' na REFINARIA"
    if k == 'CLASSIFICAÇÃO': obs = "vocabulário diferente ('HORA NORMAL' × 'HR NORMAL')"
    w(f"| {k} | {a} | {b} | {obs} |")
w(f"| DESCRIÇÃO DA ATIVIDADE × DESCRIÇÃO | N | P | mesmo conteúdo, nomes diferentes |")
w(f"| Peças (3 grupos) | R..BE (40 col.) | T..BG (40 col.) | mesmos 3 grupos e mesmos comprimentos na linha 5; nomes da linha 6 divergem na REDUÇÃO |")
w('')
so_a = [f"{k} ({c})" for k, c in cc['so_a'] if not k.startswith('PEÇAS:') and k != 'DESCRIÇÃO DA ATIVIDADE']
so_b = [f"{k} ({c})" for k, c in cc['so_b'] if not k.startswith('PEÇAS:') and k != 'DESCRIÇÃO']
w('- **Só na REFINARIA:** ' + ', '.join(so_a) + '.')
w('- **Só na REDUÇÃO:** ' + ', '.join(so_b) + ". (a coluna T 'Coluna1' é peça — ver seção 6).")
w('')

# ---------- sobreposicao
w('## 8. Sobreposição de chaves')
w('')
w("WO normalizada = maiúsculas, sem espaços, 'WO' + dígitos (aceita '17819909' como 'WO92204543'); placeholders ('N/A', 'ATIVIDADE PLANTÃO', …) e WO com sufixo '-10' ficam de fora. TAG normalizada = maiúsculas, sem acento e sem espaços.")
w('')
w('| | REFINARIA | REDUÇÃO | Em comum |')
w('|---|---:|---:|---:|')
w(f"| WO válidas distintas | {n0(SR['wo_validas'])} | {n0(SD['wo_validas'])} | {S['sobrep_wo']['n']} |")
w(f"| TAG distintas | {n0(P['sobreposicao']['TAG']['por_tabela']['REFINARIA'])} | {n0(P['sobreposicao']['TAG']['por_tabela']['REDUCAO'])} | {S['sobrep_tag']['n']} |")
w('')
for k, a, b in S['sobrep_wo']['ex']:
    w(f"- WO em comum **{k}**: REFINARIA {a} × REDUÇÃO {b} (linha, fechamento, serviço, metragem) — serviços e meses diferentes; não é cobrança duplicada evidente.")
for k, a, b in S['sobrep_tag']['ex']:
    w(f"- TAG em comum **{k}**: REFINARIA {a} × REDUÇÃO {b}.")
w('')
w('**Mesma WO em vários meses (dentro de cada tabela)**')
w('')
w(f"- REFINARIA: {n0(SR['wo_validas_varios_meses'])} de {n0(SR['wo_validas'])} WOs aparecem em mais de um FECHAMENTO. Distribuição (nº de meses: nº de WOs): " +
  ', '.join(f"{a}: {b}" for a, b in sorted(SR['wo_meses_dist'])) + '.')
w(f"- REDUÇÃO: {SD['wo_validas_varios_meses']} de {SD['wo_validas']}. Distribuição: " + ', '.join(f"{a}: {b}" for a, b in sorted(SD['wo_meses_dist'])) + '.')
w('- Combinação de serviços dessas WOs (contagem sem normalizar o prefixo): REFINARIA ' + ', '.join(f"{k} {v}" for k, v in R['wo_varios_meses']['servicos'].items()) +
  '; REDUÇÃO ' + ', '.join(f"{k} {v}" for k, v in D['wo_varios_meses']['servicos'].items()) + '.')
w('- Interpretação: o padrão dominante é MONTAGEM num mês e RECOBRANÇA nos meses seguintes (andaime que continua montado), e ANDAIME FIXO cobrado todo mês. '
  'Para a análise mensal, a WO **não** é chave única do lançamento; o grão é "WO × mês × tipo de cobrança × andaime".')
w('')

# ---------- dominios e preco
w('## 9. Domínios e preço')
w('')
w('### TIPO DE SERVIÇO, CLASSIFICAÇÃO, TIPO DE ANDAIME, ÁREA × aba VALIDAÇÃO DE DADOS')
w('')
w('| Tabela | Coluna | Valores usados | Fora da lista | Linhas fora | Exemplos fora (linhas) | Da lista e nunca usados |')
w('|---|---|---:|---:|---:|---|---|')
for apel, SS in (('REFINARIA', SR), ('REDUÇÃO', SD)):
    for k in ('TIPO DE SERVIÇO', 'CLASSIFICAÇÃO', 'TIPO DE ANDAIME', 'ÁREA', 'SOLICITANTE'):
        x = SS['dominio'][k]
        ex = '; '.join(f"{a} ({b})" for a, b in x['ex'][:8])
        nu = ', '.join(x['lista_nao_usada'][:10]) + (' …' if len(x['lista_nao_usada']) > 10 else '')
        w(f"| {apel} | {k} | {x['valores']} | {x['fora']} | {n0(x['linhas_fora'])} | {cel(ex)} | {cel(nu) if k != 'SOLICITANTE' else '(lista longa)'} |")
w('')
w("Observação: a VALIDAÇÃO DE DADOS tem 'MONTAGEM ' (com espaço) e 'FORNECIIMENTO' (grafia) na lista de TIPO DE SERVIÇO, e 'TIME DE CORREIAS ' com espaço em ÁREA.")
w('')
w('### TIPO DE SERVIÇO × CLASSIFICAÇÃO (linhas)')
w('')
w('| REFINARIA | linhas | | REDUÇÃO | linhas |')
w('|---|---:|---|---|---:|')
ra, rb = SR['cruz_servico_classif'], SD['cruz_servico_classif']
for i in range(max(len(ra), len(rb))):
    a = ra[i] if i < len(ra) else ('', '')
    b = rb[i] if i < len(rb) else ('', '')
    w(f"| {cel(a[0])} | {n0(a[1]) if a[1] != '' else ''} | | {cel(b[0])} | {n0(b[1]) if b[1] != '' else ''} |")
w('')
w('### PREÇO (R$/ml) × CLASSIFICAÇÃO × LINHAS CONTRATO')
w('')
lc = P['linhas_contrato']
w('Regra (é a mesma da fórmula da coluna PREÇO nas duas tabelas):')
w('')
w('| CLASSIFICAÇÃO (REFINARIA / REDUÇÃO) | Preço | Linha do contrato |')
w('|---|---:|---|')
for cls, ln in (("RECOBRANÇA", 7), ("FIXO", 30), ("HORA NORMAL, SPOT, PPU / HR NORMAL, SPOT, PPU", 3), ("HORA EXTRA / HR EXTRA", 4), ("NOTURNO / PER.NOTURNO", 5), ("NOTURNO EX / PER.NOTURNO EX", 6)):
    d_, u, pz = lc[str(ln)]
    w(f"| {cls} | {br(pz)} | {ln} — {cel(d_)} |")
w('')
pr_r, pr_d = colp(R, 'PREÇO (R$/ml)'), colp(D, 'PREÇO (R$/ml)')
w(f"- Preços encontrados: REFINARIA " + ', '.join(f"{br(float(k))} ({n0(v)})" for k, v in pr_r['top']) + '; REDUÇÃO ' + ', '.join(f"{br(float(k))} ({n0(v)})" for k, v in pr_d['top']) + '.')
w(f"- Linhas com preço diferente do esperado pela CLASSIFICAÇÃO: REFINARIA {ach(R, 'preço ≠ classificação')['n']}, REDUÇÃO {ach(D, 'preço ≠ classificação')['n']}. "
  f"Linhas sem preço porque a CLASSIFICAÇÃO não está na regra: REFINARIA {semp['n']} ('HH NORMAL AUT'), REDUÇÃO {ach(D, 'classificação sem preço na regra')['n']}.")
w(f"- Todos os preços usados existem em LINHAS CONTRATO (linhas 3–7 e 30). As linhas de HH (8–27, R$/hora) não têm coluna de horas na tabela: os lançamentos de HH aparecem só como VALOR digitado (achado 3–4).")
w('')

# ---------- sugestao
w('## 10. SUGESTÃO — colunas centrais × descartáveis (decisão do usuário)')
w('')
w('> Sugestão para discussão coluna a coluna. Nada foi decidido; marque cada linha como Manter / Descartar / Talvez.')
w('')
w('| Sugestão | Coluna (REFINARIA / REDUÇÃO) | Por quê |')
w('|---|---|---|')
sug = [
    ('Central', 'FECHAMENTO (B / B)', '100% preenchido, sempre dia 1: é o eixo mês a mês.'),
    ('Central', 'VALOR (R$) (Q / S)', 'Medida principal; bate com o total do topo da planilha.'),
    ('Central', 'METRAGEM (ml) (O / Q)', 'Segunda medida; requer tratar SPOT/HH (achados 1–3).'),
    ('Central', 'CLASSIFICAÇÃO (G / I)', 'Define o preço/linha do contrato; 100% preenchida; precisa de-para HR→HORA.'),
    ('Central', 'TIPO DE SERVIÇO (E / G)', 'Montagem × recobrança × fixo: separa produção nova de permanência.'),
    ('Central', 'ÁREA (M / O)', 'Quebra por cliente interno; 100% preenchida; precisa de-para (lista da Redução).'),
    ('Central', 'Origem (nova coluna: REFINARIA / REDUÇÃO)', 'Para juntar as duas tabelas num fato só.'),
    ('Útil', 'WO (D / F)', 'Liga montagem e recobranças da mesma OS; 86% / 93% preenchida, precisa normalizar.'),
    ('Útil', 'TAG (C / E)', 'Equipamento/local; muitos espaços nas bordas; bom para detalhe, não para eixo.'),
    ('Útil', 'TIPO DE ANDAIME (F / H)', 'Categoria estável (17 / 11 valores).'),
    ('Útil', 'PREÇO (R$/ml) (P / R)', 'Derivável da CLASSIFICAÇÃO; útil como conferência.'),
    ('Útil', 'DATA INICIO / DATA FIM (H,J / J,L)', 'Idade do andaime e prazo; exige conversão de texto e remoção do 03:00.'),
    ('Útil', 'SOLICITANTE (L / N)', 'Quem pediu; 72 / 37 nomes, grafias a limpar.'),
    ('Útil', 'DIRETORIA (BF / —)', 'Só REFINARIA e só 68% preenchida; pode ser recriada a partir da ÁREA.'),
    ('Talvez', 'ID PROJETO, N° OS (— / C, D)', 'Só na REDUÇÃO; úteis para auditoria, não para a visão mensal.'),
    ('Talvez', 'Peças (3 grupos, 40 colunas cada)', 'Só para análise de material; sugere-se manter como total por grupo, não por comprimento.'),
    ('Talvez', 'QUANTIDADE DE TUBOS, DIAS DE MONTAGEM (BG, BH / —)', 'Calculadas e incompletas (55%); recalculáveis no modelo.'),
    ('Descartar', 'HORA INÍCIO / HORA FIM', 'Texto e hora misturados; pouco valor na visão mensal.'),
    ('Descartar', 'DESCRIÇÃO DA ATIVIDADE / DESCRIÇÃO (N / P)', 'Texto livre (2.000 / 227 distintos); manter só em tabela de detalhe se quiser.'),
    ('Descartar', 'HORAS TOTAIS, HORAS ESPECIFICAS, Coluna1..Coluna10 (BI..BT / —)', '100% vazias.'),
]
for a, b, c in sug:
    w(f"| {a} | {b} | {c} |")
w('')

# ---------- reproducao
w('## 11. Como reproduzir')
w('')
w('Scripts em `C:/Users/usuario/AppData/Local/Temp/claude/s/039580337478/scratchpad/` (pasta temporária; só biblioteca padrão + openpyxl, `python -I`, rodar dentro dessa pasta):')
w('')
w('1. `perfil_andaimes.py <REF.xlsm> <REDUCAO.xlsm> perfil.json` — catálogo, mensal, verificações por linha, fórmula × constante, sobreposição.')
w('2. `sup.py <REF.xlsm> <REDUCAO.xlsm> sup.json` — domínios × VALIDAÇÃO, serviço × classificação, maiores valores, WO normalizada.')
w('3. `gera_relatorio.py <saida.md>` — este relatório.')
w('')
w('Sugestão: copiar esses scripts para `qualidade/scripts/` quando o projeto for inicializado (hoje `qualidade/config.json` ainda é o exemplo do kit).')
open(OUT, 'w', encoding='utf-8').write('\n'.join(o) + '\n')
print('ok', len(o), 'linhas')
