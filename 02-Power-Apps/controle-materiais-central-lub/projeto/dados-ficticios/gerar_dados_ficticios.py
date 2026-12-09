"""Gera as bases FICTÍCIAS do app "Registro Materiais Central" e do dashboard.

Uso (na pasta do projeto):  python -I dados-ficticios/gerar_dados_ficticios.py

Gera, no mesmo caminho das planilhas reais (não publicadas):
  - app/Controle_Retiradas_Lubrificacao.xlsx.xlsx  (tabelas tbMateriais, tbRetirantes, tbRetiradas, tbAtivos,
                                                    tbItensRetirados, tbAreas + aba README)
  - app/Preçoslub.xlsx                              (tabela tb_precos)
Pessoas, matrículas (F0001), TAGs (EQ-xxx), códigos de estoque e preços são inventados. Semente fixa.
"""
import datetime as dt
import random
from pathlib import Path

import openpyxl
from openpyxl.worksheet.table import Table, TableStyleInfo

RAIZ = Path(__file__).resolve().parents[1]
APP = RAIZ / 'app'
rnd = random.Random(42)
DATA_FMT = 'dd/mm/yyyy\\ hh:mm:ss'

AREAS = [('PRC', 'PRECIPITAÇÃO'), ('MOA', 'MOAGEM'), ('DIG', 'DIGESTÃO'), ('CAL', 'CALCINAÇÃO'),
         ('UTL', 'UTILIDADES'), ('CLA', 'CLARIFICAÇÃO'), ('LUB', 'CENTRAL')]
PESOS_AREA = [30, 16, 4, 6, 4, 14, 2]

MATERIAIS = [  # (item, classificação)
    ('SACO PLASTICO RESISTENTE 100 X 150 CAP. 200LT', 'Acessório'), ('SACO PLASTICO 60 X 80 CAP. 60LT', 'Acessório'),
    ('LUVA NITRILICA DESCARTAVEL TAM. G', 'Acessório'), ('PANO DE LIMPEZA BRANCO KG', 'Acessório'),
    ('FUNIL PLASTICO COM BICO FLEXIVEL', 'Acessório'), ('ETIQUETA DE IDENTIFICACAO DE LUBRIFICANTE', 'Acessório'),
    ('BOMBA MANUAL DE TRANSFERENCIA DE OLEO', 'Acessório'), ('RECIPIENTE GRADUADO 5L', 'Acessório'),
    ('ENGRAXADEIRA MANUAL 500G', 'Acessório'), ('MANGUEIRA PARA ENGRAXADEIRA 300MM', 'Acessório'),
    ('ELEMENTO FILTRANTE 10 MICRA UNIDADE HIDRAULICA', 'Filtro de Óleo'),
    ('ELEMENTO FILTRANTE 25 MICRA SISTEMA DE LUBRIFICACAO', 'Filtro de Óleo'),
    ('ELEMENTO FILTRANTE 3 MICRA CARRINHO DE FILTRAGEM', 'Filtro de Óleo'),
    ('RESPIRO DESSECANTE 1/2 POL', 'Respiro'), ('RESPIRO DESSECANTE 1 POL', 'Respiro'),
    ('OLEO HIDRAULICO ISO VG 68', 'Óleo'), ('OLEO DE ENGRENAGEM ISO VG 220', 'Óleo'),
    ('OLEO DE ENGRENAGEM ISO VG 680', 'Óleo'), ('OLEO DE TURBINA ISO VG 46', 'Óleo'),
    ('GRAXA LITIO EP2', 'Graxa'), ('GRAXA COMPLEXO DE LITIO EP1', 'Graxa'),
    ('DESENGRAXANTE BIODEGRADAVEL 5L', 'Químico'), ('ABSORVENTE DE OLEO EM PO 10KG', 'Químico'),
    ('LUBRIFICADOR AUTOMATICO 125ML', 'Lubrificador '), ('DETERGENTE INDUSTRIAL 5L', 'Limpeza'),
]
TIPOS_EQ = ['REDUTOR', 'UNIDADE HIDRAULICA', 'COMPRESSOR', 'BOMBA', 'SISTEMA DE LUBRIFICACAO', 'AGITADOR',
            'VENTILADOR', 'TRANSPORTADOR']
NOMES = ['ALINE FONSECA', 'BERNARDO TAVARES', 'CAMILA BASTOS', 'DANIEL MOURA', 'EDUARDA CARDOSO',
         'GUSTAVO RAMOS', 'IAGO FARIAS', 'JULIANA QUEIROZ', 'LUANA PEIXOTO', 'MURILO AZEVEDO',
         'NATALIA SIQUEIRA', 'OTAVIO LACERDA', 'RENAN CORREIA', 'HELENA PRADO']
JUSTIFICATIVAS = ['Rota'] * 9 + ['Planejada'] * 4 + ['Execução de Laudo'] * 4 + ['Reposição de Nível'] * 4 + \
                 ['Emergência'] * 1 + ['Outros'] * 1
REGISTRADOR = ('Usuário Registrador', 'usuario@exemplo.com')


def tabela(ws, nome, ncol, nlin):
    ref = f'A1:{openpyxl.utils.get_column_letter(ncol)}{nlin}'
    t = Table(displayName=nome, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name='TableStyleMedium2', showRowStripes=True)
    ws.add_table(t)


def texto(ws, cols, ini=2):
    for col in cols:
        for r in range(ini, ws.max_row + 1):
            ws.cell(r, col).number_format = '@'


def gerar_base():
    wb = openpyxl.Workbook()

    ws = wb.active; ws.title = 'Materiais'
    ws.append(['IDMaterial', 'numero_estoque', 'Item', 'DescricaoCompleta', 'classificacao_tipo', 'Ativo'])
    mats = []
    for i, (item, cls) in enumerate(MATERIAIS, 1):
        cod = f'9{rnd.randrange(10**7, 10**8)}'
        mats.append((f'MAT-{i:04d}', cod, item, cls))
        ws.append([f'MAT-{i:04d}', cod, item, item, cls, rnd.random() > 0.15])
    texto(ws, range(1, 6)); tabela(ws, 'tbMateriais', 6, ws.max_row)

    ws = wb.create_sheet('Retirantes')
    ws.append(['IDRetirante', 'EmployeeNumber', 'Nome', 'Email', 'Ativo'])
    retirantes = []
    for i, n in enumerate(NOMES, 1):
        retirantes.append((f'RETIR-{i:04d}', n))
        ws.append([f'RETIR-{i:04d}', f'F{i:04d}', n, None, True])
    texto(ws, [2]); tabela(ws, 'tbRetirantes', 5, ws.max_row)

    ws = wb.create_sheet('Ativos')
    ws.append(['IDAtivo', 'TAGAtivo', 'DescricaoAtivo', 'Area', 'Sistema', 'Ativo'])
    ativos = []
    for i in range(1, 61):
        cod, area = rnd.choices(AREAS[:6], PESOS_AREA[:6])[0]
        tag = f'EQ-{100 + i}-{cod}-{rnd.randrange(1, 9):02d} - {rnd.choice(TIPOS_EQ)}'
        ativos.append((f'ATV-{i:04d}', tag, area))
        ws.append([f'ATV-{i:04d}', tag, None, area, None, True])
    texto(ws, [1, 2, 4]); tabela(ws, 'tbAtivos', 6, ws.max_row)

    # Retiradas e itens: abr–set/2026 (período do piloto)
    wr = wb.create_sheet('Retiradas')
    wr.append(['CodigoRetirada', 'DataRetirada', 'IDRetirante', 'NomeRetirante', 'Justificativa', 'Observacao',
               'RegistradoPorNome', 'RegistradoPorEmail'])
    wi = wb.create_sheet('ItensRetirados')
    wi.append(['IDItemRetirado', 'CodigoRetirada', 'IDMaterial', 'CodigoMaterial', 'NomeItem', 'Quantidade', 'Area',
               'IDAtivo', 'TAGAtivo', 'DescricaoAtivo', 'DataRetirada'])
    n_item = 0
    inicio = dt.datetime(2026, 4, 9, 7, 0)
    for k in range(120):
        quando = inicio + dt.timedelta(days=rnd.randrange(0, 154), hours=rnd.randrange(0, 10), minutes=rnd.randrange(60))
        if quando.weekday() == 6:
            quando -= dt.timedelta(days=1)
        cod = f'RET-{quando:%Y}MM{quando:%d%H%M%S}{k % 10}'
        if rnd.random() < 0.15:
            idr = nome = 'Pendente'
        else:
            idr, nome = rnd.choice(retirantes)
        obs = 'Registro via App Mobile' if rnd.random() < 0.8 else None
        wr.append([cod, quando, idr, nome, rnd.choice(JUSTIFICATIVAS), obs, *REGISTRADOR])
        for _ in range(rnd.choice([1, 1, 1, 2, 2, 3])):
            n_item += 1
            mid, mcod, item, cls = rnd.choice(mats)
            aid, tag, area = rnd.choice(ativos)
            qtd = rnd.choice([1, 1, 2, 4, 6]) if cls not in ('Óleo', 'Graxa') else rnd.choice([5, 10, 18, 20, 40])
            wi.append([f'ITEM-{n_item:04d}', cod, mid, mcod, item, qtd, area, aid, tag, '', quando])
    for w, nome, ncol in ((wr, 'tbRetiradas', 8), (wi, 'tbItensRetirados', 11)):
        for r in range(2, w.max_row + 1):
            for c in range(1, ncol + 1):
                v = w.cell(r, c).value
                w.cell(r, c).number_format = DATA_FMT if isinstance(v, dt.datetime) else ('0.00' if isinstance(v, (int, float)) and not isinstance(v, bool) else '@')
        tabela(w, nome, ncol, w.max_row)

    wa = wb.create_sheet('Areas')
    wa.append(['CodigoArea', 'NomeArea'])
    for a in AREAS:
        wa.append(list(a))
    texto(wa, [1, 2]); tabela(wa, 'tbAreas', 2, wa.max_row)

    rd = wb.create_sheet('README')
    for linha in [
        ['Estrutura para Power Apps - Central de Lubrificação'],
        ['Este arquivo foi estruturado para ser usado como fonte de dados no Power Apps por meio do conector Excel Online (Business).'],
        ['Cada aba contém uma tabela formatada do Excel com nome fixo, adequada para conexão e manipulação pelo aplicativo.'],
        ['DADOS FICTÍCIOS gerados por dados-ficticios/gerar_dados_ficticios.py'],
        ['Tabela', 'Aba', 'Finalidade'],
        ['tbMateriais', 'Materiais', 'Cadastro de materiais disponíveis para retirada.'],
        ['tbRetirantes', 'Retirantes', 'Cadastro de pessoas autorizadas a retirar materiais.'],
        ['tbAtivos', 'Ativos', 'Cadastro de ativos/equipamentos associáveis a cada material retirado.'],
        ['tbRetiradas', 'Retiradas', 'Registro principal de cada retirada.'],
        ['tbItensRetirados', 'ItensRetirados', 'Itens vinculados a cada retirada (material, quantidade, ativo).'],
    ]:
        rd.append(linha)
    wb.save(APP / 'Controle_Retiradas_Lubrificacao.xlsx.xlsx')
    print('OK base do app')


def gerar_precos():
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Lubrificantes'
    ws.append(['ID', 'Lubrificante', 'Unidade', 'Valor de Referência'])
    lubs = [m for m, c in MATERIAIS if c in ('Óleo', 'Graxa')] + [
        'OLEO DE COMPRESSOR ISO VG 46', 'OLEO DE ENGRENAGEM SINTETICO ISO VG 320', 'OLEO HIDRAULICO ISO VG 46',
        'GRAXA ALTA TEMPERATURA NLGI 2', 'GRAXA PARA ACOPLAMENTO NLGI 1', 'OLEO TERMICO', 'OLEO DE CORRENTE',
        'GRAXA ALIMENTICIA H1', 'OLEO DE ENGRENAGEM ISO VG 150', 'OLEO HIDRAULICO ISO VG 32', 'OLEO DE MANCAL ISO VG 100',
        'GRAXA DE BISSULFETO']
    for i, nome in enumerate(lubs[:19], 1):
        un = 'kg' if nome.startswith('GRAXA') else 'L'
        ws.append([i, nome, un, round(rnd.uniform(10, 60), 2)])  # valores fictícios, escala diferente da real
        ws.cell(i + 1, 1).number_format = '0'
        ws.cell(i + 1, 4).number_format = '[$R$-416]\\ #,##0.00'
    tabela(ws, 'tb_precos', 4, ws.max_row)
    wb.save(APP / 'Preçoslub.xlsx')
    print('OK preços')


if __name__ == '__main__':
    gerar_base()
    gerar_precos()
