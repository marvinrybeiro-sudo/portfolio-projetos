"""Monta o Sorteador (um único .html, offline) a partir das planilhas e do design system.

Uso (na pasta do projeto):
    python sorteador/fonte/build.py

Lê:  Equipe plantão PC&S 2026.xlsx, Controle de férias PC&S 2027.xlsx,
     design-system-empresax/tokens/tokens.css e a assinatura EMPRESAX.
Gera: sorteador/Sorteador_Plantao_PCS_2027.html
"""
import base64, datetime as dt, json, re, sys, unicodedata
from pathlib import Path
import openpyxl

RAIZ = Path(__file__).resolve().parents[2]
FONTE = Path(__file__).resolve().parent
sys.path.insert(0, str(FONTE))
from extrair_2026 import extrair  # noqa: E402

PLANILHA_2026 = RAIZ / 'Equipe plantão PC&S 2026.xlsx'
PLANILHA_FERIAS = RAIZ / 'Controle de férias PC&S 2027.xlsx'
DS = RAIZ / 'design-system-empresax'
SAIDA = RAIZ / 'sorteador' / 'Sorteador_Plantao_PCS_2027.html'


def slug(s):
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower().strip()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


# Calendário EMPRESAX 2027 (Calendario_EmpresaX_2027.pdf) + 01/01/2028, que fecha o último bloco do ano.
# chave = identifica o mesmo feriado de um ano para o outro (regras 1 a 3).
FERIADOS = [
    ('2027-01-01', 'Feriado', 'Ano-Novo', 'anonovo'),
    ('2027-02-08', 'Compensação', 'Compensação do Carnaval', 'carnaval'),
    ('2027-02-09', 'Compensação', 'Compensação do Carnaval', 'carnaval'),
    ('2027-02-10', 'Compensação', 'Compensação do Carnaval', 'carnaval'),
    ('2027-03-08', 'Feriado', 'Dia Internacional da Mulher', 'mulher'),
    ('2027-03-26', 'Feriado', 'Sexta-feira Santa', 'pascoa'),
    ('2027-04-21', 'Feriado', 'Tiradentes', 'tiradentes'),
    ('2027-05-01', 'Feriado', 'Dia do Trabalho', 'trabalho'),
    ('2027-05-27', 'Feriado', 'Corpus Christi', 'corpus'),
    ('2027-05-28', 'Compensação', 'Compensação de Corpus Christi', 'corpus'),
    ('2027-06-28', 'Compensação', 'Compensação de São Pedro', 'saopedro'),
    ('2027-06-29', 'Feriado', 'São Pedro', 'saopedro'),
    ('2027-07-28', 'Feriado', 'Feriado estadual', 'adesao'),
    ('2027-09-06', 'Compensação', 'Compensação da Independência do Brasil', 'independencia'),
    ('2027-09-07', 'Feriado', 'Independência do Brasil', 'independencia'),
    ('2027-09-08', 'Feriado', 'Aniversário da cidade', 'independencia'),
    ('2027-10-11', 'Compensação', 'Compensação de N. Sra. Aparecida', 'aparecida'),
    ('2027-10-12', 'Feriado', 'N. Sra. Aparecida', 'aparecida'),
    ('2027-11-01', 'Compensação', 'Compensação de Finados', 'finados'),
    ('2027-11-02', 'Feriado', 'Finados', 'finados'),
    ('2027-11-15', 'Feriado', 'Proclamação da República', 'proclamacao'),
    ('2027-11-20', 'Feriado', 'Consciência Negra', 'consciencia'),
    ('2027-12-08', 'Feriado', 'N. Sra. da Conceição', 'conceicao'),
    ('2027-12-24', 'Compensação', 'Compensação de Natal', 'natal'),
    ('2027-12-25', 'Feriado', 'Natal', 'natal'),
    ('2027-12-31', 'Compensação', 'Compensação de Ano-Novo', 'anonovo'),
    ('2028-01-01', 'Feriado', 'Ano-Novo 2028', 'anonovo'),
]

# Blocos de 2026 que viram restrição (datas em vermelho na planilha + fim de semana do Carnaval)
CHAVES_2026 = {
    '2026-02-14': ('carnaval', 'Carnaval (fim de semana)'),
    '2026-02-16': ('carnaval', 'Carnaval'),
    '2026-04-03': ('pascoa', 'Sexta-feira Santa'),
    '2026-04-20': ('tiradentes', 'Tiradentes'),
    '2026-05-01': ('trabalho', 'Dia do Trabalho'),
    '2026-06-04': ('corpus', 'Corpus Christi'),
    '2026-06-27': ('saopedro', 'São Pedro'),
    '2026-07-27': ('adesao', 'Feriado estadual'),
    '2026-09-07': ('independencia', 'Independência + Aniv. da cidade'),
    '2026-10-10': ('aparecida', 'N. Sra. Aparecida'),
    '2026-12-07': ('conceicao', 'N. Sra. da Conceição'),
    '2026-12-24': ('natal', 'Natal'),
}

# Entram em 2027 só no 2º semestre (regras 5 e 6)
NOVOS = [
    {'nome': 'Helena Prado', 'funcao': 'Coordenador', 'desde': '2027-07-01'},
    {'nome': 'Otávio Lacerda', 'funcao': 'Gerente Jr', 'desde': '2027-07-01'},
]

# Nomes que aparecem diferentes na planilha de férias (confira na aba Férias do sorteador)
# Saíram do time: não entram em 2027 (o histórico de 2026 deles é ignorado)
FORA_DO_TIME = ['Sabrina Castro', 'Tiago Amaral']

# Nomes digitados errado na planilha de férias -> nome certo
CORRECOES_FERIAS = {'Rafale Coelho': 'Rafael Coelho'}

APELIDOS = {
    'caio brandao viana': 'caio-viana',
    'joao gabriel nogueira': 'gabriel-nogueira',
}


def ler_ferias():
    ws = openpyxl.load_workbook(PLANILHA_FERIAS, data_only=True).worksheets[0]
    cab = None
    for r in range(1, 15):
        vals = [str(ws.cell(r, c).value or '').strip().lower() for c in range(1, 12)]
        if 'nome' in vals and any(v.startswith('sa') and 'da' in v for v in vals):
            cab = (r, vals.index('nome') + 1, next(i for i, v in enumerate(vals) if v.startswith('sa')) + 1, vals.index('dias') + 1, vals.index('cargo') + 1 if 'cargo' in vals else None)
            break
    r0, cn, cs, cd, cc = cab
    nome = cargo = None
    out, vistos = [], set()
    for r in range(r0 + 1, ws.max_row + 1):
        n = ws.cell(r, cn).value
        if n and str(n).strip():
            nome = str(n).strip(); cargo = ws.cell(r, cc).value if cc else None
        s, d = ws.cell(r, cs).value, ws.cell(r, cd).value
        if not nome:
            continue
        if isinstance(s, dt.datetime) and isinstance(d, (int, float)) and d > 0:
            k = (nome, s.date().isoformat(), int(d))
            if k in vistos:
                continue  # linha repetida na planilha
            vistos.add(k)
            out.append({'nome': nome, 'cargo': cargo, 'ini': s.date().isoformat(), 'dias': int(d)})
        elif n:
            out.append({'nome': nome, 'cargo': cargo, 'ini': None, 'dias': 0})
    return out


def main():
    h = extrair(PLANILHA_2026)
    equipe = []
    for p in h['equipe']:
        if p['nome'] in FORA_DO_TIME:
            continue
        equipe.append({'id': slug(p['nome']), 'seq': p['seq'], 'nome': p['nome'], 'funcao': p['funcao'], 'ativo': True, 'desde': None, 'ate': None})
    seq = max(p['seq'] or 0 for p in equipe)
    for n in NOVOS:
        seq += 1
        equipe.append({'id': slug(n['nome']), 'seq': seq, 'nome': n['nome'], 'funcao': n['funcao'], 'ativo': True, 'desde': n['desde'], 'ate': None})

    historico = []
    for b in h['blocos']:
        ch = CHAVES_2026.get(b['ini'])
        historico.append({
            'rotulo': b['rotulo'], 'ini': b['ini'], 'fim': b['fim'], 'vermelho': b['vermelho'],
            'chave': ch[0] if ch else None, 'nome': ch[1] if ch else None,
            'carnaval': bool(ch and ch[0] == 'carnaval'), 'natal': bool(ch and ch[0] == 'natal'),
            'trabalhou': b['trabalhou'], 'saiu': b['saiu'],
        })
        if b['vermelho'] and not ch:
            print('AVISO: bloco vermelho de 2026 sem chave:', b['ini'], file=sys.stderr)

    dados = {
        'versao': 3,
        'foraDoTime': FORA_DO_TIME,
        'equipe': equipe,
        'feriados': [{'data': d, 'tipo': t, 'nome': n, 'chave': k} for d, t, n, k in FERIADOS],
        'ferias': [{**f, 'nome': CORRECOES_FERIAS.get(f['nome'], f['nome'])} for f in ler_ferias()],
        'historico': historico,
        'apelidos': APELIDOS,
        'cfg': {
            'ano': 2027, 'inicio': '2027-01-01', 'fim': '2027-12-31',
            'diasParaDois': 4, 'minDiasProlongado': 3, 'intervaloMin': 21,
            'modoRegra3': 'mesmo', 'rodadas': 40, 'finalistas': 4, 'passosMelhoria': 4000,
        },
    }

    css = (DS / 'tokens' / 'tokens.css').read_text(encoding='utf-8')
    # Logo: usa o PNG da marca se existir; no repositório público usa um placeholder SVG neutro.
    png = DS / 'img' / 'empresax-assinatura-cor.png'
    if png.exists():
        logo_uri = 'data:image/png;base64,' + base64.b64encode(png.read_bytes()).decode()
    else:
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="180" height="40" viewBox="0 0 180 40">'
               '<rect width="180" height="40" rx="6" fill="#0057A5"/>'
               '<text x="90" y="26" font-family="Arial" font-size="18" font-weight="bold" fill="#fff" '
               'text-anchor="middle">EmpresaX</text></svg>')
        logo_uri = 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()
    html = (FONTE / 'template.html').read_text(encoding='utf-8')
    troca = {
        '/*TOKENS*/': css,
        '/*APP_CSS*/': (FONTE / 'app.css').read_text(encoding='utf-8'),
        '/*DADOS*/': 'const DADOS_PADRAO = ' + json.dumps(dados, ensure_ascii=False) + ';',
        '/*XLSX*/': (FONTE / 'xlsx.js').read_text(encoding='utf-8'),
        '/*MOTOR*/': (FONTE / 'motor.js').read_text(encoding='utf-8'),
        '/*UI*/': (FONTE / 'ui.js').read_text(encoding='utf-8'),
        '{{LOGO}}': logo_uri,
        '{{GERADO}}': dt.datetime.now().strftime('%d/%m/%Y %H:%M'),
    }
    for k, v in troca.items():
        assert k in html, k
        html = html.replace(k, v)
    SAIDA.write_text(html, encoding='utf-8')
    print(f'OK: {SAIDA} ({SAIDA.stat().st_size // 1024} KB)')


if __name__ == '__main__':
    main()
