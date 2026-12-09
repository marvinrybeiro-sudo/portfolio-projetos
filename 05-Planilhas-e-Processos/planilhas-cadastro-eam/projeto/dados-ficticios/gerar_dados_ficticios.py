"""Gera as versões FICTÍCIAS (finais) das planilhas de solicitação de cadastro no eAM.

Uso (na pasta do projeto):  python -I dados-ficticios/gerar_dados_ficticios.py

Gera, na pasta do projeto:
  - "Solicitação de Cadastro - ATIVIDADE e PM - SEM BLOQUEIOS E VALIDAÇÕES.xlsx"  (versão final de trabalho, preenchida)
  - "Solicitação de Cadastro - ATIVOS, GRUPO DE ATIVOS e ROTAS nova - DESBLOQUEADA.xlsx"
    (no original é .xlsb com macros; aqui é .xlsx sem macros — as macros estão descritas no README)
Mesmas abas e colunas dos originais. Organização, códigos de departamento, classes contábeis, recursos, fabricantes,
Asset Numbers (EQ-xxx-BAL-01 / AR-PESO-xxx) e datas são fictícios. As fórmulas de QTD CARACTERES, ASSET NUMBER e
STATUS reproduzem a lógica observada nos originais de forma simplificada (o limite de 30 caracteres é ilustrativo).
Semente fixa.
"""
import datetime as dt
import random
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo

RAIZ = Path(__file__).resolve().parents[1]
rnd = random.Random(1105)
ORG = 'ORG1'
LIMITE = 30
CAB = PatternFill('solid', fgColor='FF1F4E78')
BRANCO = Font(bold=True, color='FFFFFFFF')
DEPTOS = [('DEP-CALIB', 'Departamento de Calibração'), ('DEP-LUB', 'Departamento de Lubrificação'),
          ('DEP-MEC', 'Oficina Mecânica'), ('DEP-ELE', 'Oficina Elétrica'), ('DEP-INST', 'Instrumentação')]
CLASSES = [('CC-0101', 'M-MANUTENÇÃO ÁREA 01'), ('CC-0102', 'M-MANUTENÇÃO ÁREA 02'),
           ('CC-0201', 'M-UTILIDADES'), ('CC-0301', 'M-LABORATÓRIO'), ('CC-0900', 'MOH - GRANDES REFORMAS')]
RECURSOS = [('CS-CALIB', 'TÉCNICO DE CALIBRAÇÃO'), ('TEC-LUB', 'TÉCNICO DE LUBRIFICAÇÃO'),
            ('MEC-01', 'MECÂNICO DE MANUTENÇÃO'), ('ELE-01', 'ELETRICISTA DE MANUTENÇÃO')]
AREAS_OP = ['A01', 'A02', 'A03', 'A04']


def titulo(ws, texto, ncol):
    ws.cell(1, 1, texto).font = Font(bold=True, size=14)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncol)


def cabecalho(ws, linha, cols):
    for c, v in enumerate(cols, 1):
        cel = ws.cell(linha, c, v)
        cel.fill, cel.font = CAB, BRANCO
        cel.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
        ws.column_dimensions[openpyxl.utils.get_column_letter(c)].width = max(12, min(28, len(v) + 2))


def tabela(ws, nome, ref):
    t = Table(displayName=nome, ref=ref)
    t.tableStyleInfo = TableStyleInfo(name='TableStyleLight9', showRowStripes=True)
    ws.add_table(t)


def lista(wb, nome, titulo_txt, cols, linhas):
    ws = wb.create_sheet(nome)
    ws.cell(1, 1, titulo_txt).font = Font(bold=True, size=12)
    cabecalho(ws, 2, cols)
    for r in linhas:
        ws.append(list(r))
    return ws


def qtd_formula(col_nome, linha):
    return (f'=IF({col_nome}{linha}="","",IF(LEN({col_nome}{linha})<={LIMITE},"OK",'
            f'"NOK, reduzir "&(LEN({col_nome}{linha})-{LIMITE})&" caractere(s)"))')


# ---------------------------------------------------------------- ATIVIDADE e PM
def ativos_ficticios():
    bal = [(f'EQ-{100 + i}-BAL-01', 84 if i <= 6 else (336 if i > 48 else 168), 14 if 7 <= i <= 14 else 7)
           for i in range(1, 60)]
    pesos = [(f'AR-PESO-{i:03d}', 336 if i <= 20 else 168, 3.5) for i in range(1, 36)]
    return bal, pesos


def gerar_atividade_pm():
    wb = openpyxl.Workbook()
    nm = wb.active; nm.title = 'NOMENCLATURA'
    nm['A1'] = 'NOMENCLATURA DAS ATIVIDADES E PMs (exemplo fictício)'; nm['A1'].font = Font(bold=True, size=14)
    for i, (k, v) in enumerate([
            ('Atividade', '<ORG><CLASSE>-<ESPECIALIDADE DA ATIVIDADE>-<FABRICANTE>-<ÁREA>-<CÓD. ESPECIALIDADE><SEQ>'),
            ('Exemplo', 'ORG1SCAL-CA-FABX-A01-INST001'),
            ('PM', '<ORG><ASSET NUMBER>'),
            ('Atividade de rota', '<ORG>ROUT-<ESPECIALIDADE>-ROTA-<ÁREA>-<CÓD. ESPECIALIDADE><SEQ>'),
            ('Descrição', '<PERIODICIDADE>D <SERVIÇO> (ex.: 168D CALIBRACAO E CERTIFICACAO)'),
            ('QTD CARACTERES', f'Nome da atividade com até {LIMITE} caracteres (limite ilustrativo)')], 3):
        nm.cell(i, 1, k).font = Font(bold=True); nm.cell(i, 2, v)
    nm.column_dimensions['A'].width = 22; nm.column_dimensions['B'].width = 90

    bal, pesos = ativos_ficticios()
    risco = ['NÃO', 'NÃO', 'NÃO', 'NÃO', 'NON CRITICAL HAS BACKUP', None, 'Strategic - PDM Program Spend (B)',
             'Scheduled Start Date']

    # CRIAR ATIVIDADE
    ws = wb.create_sheet('CRIAR ATIVIDADE'); titulo(ws, 'CRIAR ATIVIDADE NO eAM', 25)
    cols = ['UNIDADE ORGANIZACIONAL', 'CATEGORIA DO ATIVO', 'CÓDIGO DA ATIVIDADE ', 'FABRICANTE e MODELO',
            'ÁREA OPERACIONAL', 'CÓDIGO ESPECIALIDADE', 'SEQUENCIA', 'QTD CARACTERES', 'NOME DA ATIVIDADE', 'DESCRIÇÃO',
            'PRIORIDADE', 'TIPO DE ATIVIDADE', 'CAUSA DA ATIVIDADE', 'ORIGEM DA ATIVIDADE', 'DEPARTAMENTO DA OPERAÇÃO',
            'TIPO DE DESATIVAÇÃO', 'CLASSE CONTÁBIL WIP', 'RISK - Major Hazard Management System',
            'RISK - Electrical Statutory', 'RISK - Enviromental Statutory', 'RISK - Combustion Statutory',
            'RISK - Activity Criticality', 'MOH - Major Works Category', 'WORK TYPE - Budget Category',
            'WORK TYPE - Track Residual Life']
    cabecalho(ws, 3, cols)
    combos = sorted({(a, per) for a in AREAS_OP for per in (84, 168, 336)})
    r = 4
    for seq, (area, per) in enumerate(combos, 1):
        nome = f'{ORG}SCAL-CA-FABX-{area}-INST{seq:03d}'
        ws.append([ORG, 'SCALE.SCALE', 'CA', 'FABX', area, 'INST', f'{seq:03d}', None, nome,
                   f'{per}D CALIBRACAO E CERTIFICACAO DE BALANCA', '3', 'ADJUST', 'CORRECTIVE', 'STANDARD ACTIVITY',
                   'DEP-CALIB', rnd.choice(['REQUIRED', 'NOT REQUIRED']), rnd.choice(CLASSES)[0]] + risco[:8])
        ws.cell(r, 8, qtd_formula('I', r)); r += 1

    # CRIAR PM (balanças)
    ws = wb.create_sheet('CRIAR PM'); titulo(ws, 'CRIAR PM NO eAM', 22)
    cols = ['UNIDADE ORGANIZACIONAL', 'CÓDIGO ESPECIALIDADE', 'SEQUENCIA', 'NOME DA ATIVIDADE', 'PM',
            'NOME DO CONJUNTO', 'ASSET NUMBER', 'WORK ORDER TYPE', 'PERIODICIDADE', 'N OPERAÇÃO',
            'DESCRIÇÃO DA OPERAÇÃO', 'PRIORITY', 'DEPARTAMENTO DA OPERAÇÃO', 'RECURSO', 'HH', 'QTD DE PESSOAS',
            'HH TOTAL', 'LAST SERVICE', 'DATA DE EXECUÇÃO \n1ª MANUTENÇÃO', 'DATA DE EXECUÇÃO \n2ª MANUTENÇÃO',
            'Coluna1', 'Coluna2']
    cabecalho(ws, 3, cols)
    for i, (an, per, hh) in enumerate(bal, 4):
        area = AREAS_OP[i % 4]
        seq = combos.index((area, per)) + 1
        last = dt.datetime(2026, 9, 1) + dt.timedelta(days=rnd.randrange(0, 100))
        ws.append([ORG, 'INST', f'{seq:03d}', f'{ORG}SCAL-CA-FABX-{area}-INST{seq:03d}', f'{ORG}{an}', 'MAIN', an,
                   per, 10, f'{per}D CALIBRACAO E CERTIFICACAO DE BALANCA', '3', 'DEP-CALIB', 'CS-CALIB', min(hh, 7), 1,
                   f'=O{i}*P{i}', last, f'=R{i}+I{i}', f'=R{i}+2*I{i}', last.replace(hour=8, minute=30),
                   last.replace(hour=15, minute=30)])

    # ALTERAR ATIVIDADE / ALTERAR PM (cabeçalhos + exemplos)
    ws = wb.create_sheet('ALTERAR ATIVIDADE'); titulo(ws, 'ALTERAR ATIVIDADE NO eAM', 18)
    cabecalho(ws, 3, ['NOME DA ATIVIDADE', 'DESCRIÇÃO', 'PRIORIDADE', 'TIPO DE ATIVIDADE', 'CAUSA DA ATIVIDADE',
                      'ORIGEM DA ATIVIDADE', 'DEPARTAMENTO DA OPERAÇÃO', 'TIPO DE DESATIVAÇÃO', 'CLASSE CONTÁBIL WIP',
                      'RISK - Major Hazard Management System', 'RISK - Electrical Statutory',
                      'RISK - Enviromental Statutory', 'RISK - Combustion Statutory', 'RISK - Activity Criticality',
                      'MOH - Major Works Category', 'WORK TYPE - Budget Category', 'WORK TYPE - Track Residual Life',
                      'JUSTIFICATIVA / COMENTÁRIO'])
    ws.append([f'{ORG}SCAL-CA-FABX-A01-INST002', '84D CALIBRACAO E CERTIFICACAO DE BALANCA', '3', 'ADJUST',
               'CORRECTIVE', 'STANDARD ACTIVITY', 'DEP-CALIB', 'REQUIRED', 'CC-0101'] + risco[:8] +
              ['Ajuste de descrição (exemplo)'])
    ws = wb.create_sheet('ALTERAR PM'); titulo(ws, 'ALTERAR PM NO eAM', 18)
    ws['A3'], ws['C3'], ws['H3'] = 'ASSOCIAR / DESASSOCIAR', 'INATIVAR', 'ALTERAR'
    cabecalho(ws, 4, ['NOME DA ATIVIDADE', 'PM', 'AÇÃO', 'ASSET NUMBER', 'DESASSOCIADOS ATIVOS?', 'FINALIZADAS WOs?',
                      'STATUS', 'PERIODICIDADE', 'N OPERAÇÃO', 'DESCRIÇÃO DA OPERAÇÃO', 'RECURSO', 'HH',
                      'QTD DE PESSOAS', 'HH TOTAL', 'LAST SERVICE', 'DATA DE EXECUÇÃO \n1ª MANUTENÇÃO',
                      'DATA DE EXECUÇÃO \n2ª MANUTENÇÃO', 'JUSTIFICATIVA / COMENTÁRIO'])
    ws.append([f'{ORG}SCAL-CA-FABX-A02-INST005', f'{ORG}EQ-160-BAL-01', 'INATIVAR', 'EQ-160-BAL-01', 'SIM', 'SIM',
               '=IF(AND(E5="SIM",F5="SIM"),"OK","NOK")', 168, 10, '168D CALIBRACAO E CERTIFICACAO DE BALANCA',
               'CS-CALIB', 3.5, 1, '=L5*M5', None, None, None, 'Balança retirada do escopo (exemplo)'])

    # CRIAR ATIVIDADE - ROTA / CRIAR PM - ROTA (rotas de pesos)
    ws = wb.create_sheet('CRIAR ATIVIDADE - ROTA'); titulo(ws, 'CRIAR ATIVIDADE TIPO ROTA NO eAM', 26)
    cabecalho(ws, 3, ['UNIDADE ORGANIZACIONAL', 'CATEGORIA', 'CÓDIGO DA ATIVIDADE ', 'MODELO', 'ÁREA OPERACIONAL',
                      'CÓDIGO ESPECIALIDADE', 'SEQUENCIA', 'QTD CARACTERES', 'NOME DA ATIVIDADE', 'DESCRIÇÃO',
                      'PRIORIDADE', 'CAUSA DA ATIVIDADE', 'TIPO DE ATIVIDADE', 'ORIGEM DA ATIVIDADE',
                      'DEPARTAMENTO DA OPERAÇÃO', 'TIPO DE DESATIVAÇÃO', 'CLASSE CONTÁBIL WIP',
                      'RISK - Major Hazard Management System', 'RISK - Electrical Statutory',
                      'RISK - Enviromental Statutory', 'RISK - Combustion Statutory', 'RISK - Activity Criticality',
                      'MOH - Major Works Category', 'WORK TYPE - Budget Category', 'WORK TYPE - Track Residual Life',
                      'JUSTIFICATIVA / COMENTÁRIO'])
    for i, (an, per, hh) in enumerate(pesos, 4):
        area = AREAS_OP[i % 4]
        ws.append([ORG, 'ROUTE.ROUTE', 'CA', 'ROTA', area, 'INST', f'{i - 3:03d}', None,
                   f'{ORG}ROUT-CA-ROTA-{area}-INST{i - 3:03d}', f'{per}D CALIBRACAO E CERTIFICACAO DE PESOS', '3',
                   'CORRECTIVE', 'ADJUST/CALIBRATE', 'STANDARD ACTIVITY', 'DEP-CALIB', 'Not Required',
                   rnd.choice(CLASSES)[0]] + risco)
        ws.cell(i, 8, qtd_formula('I', i))
    ws = wb.create_sheet('CRIAR PM - ROTA')
    titulo(ws, 'CRIAR PM TIPO ROTA NO eAM', 14); ws['P1'] = 'EM VERMELHO = MODIFICADO'
    cabecalho(ws, 3, ['UNIDADE ORGANIZACIONAL', 'CÓDIGO ESPECIALIDADE', 'SEQUENCIA', 'NOME DA ATIVIDADE', 'PM',
                      'NOME DO CONJUNTO', 'ASSET ROUTE NUMBER', 'PERIODICIDADE', 'DESCRIÇÃO DA OPERAÇÃO', 'RECURSO',
                      'HH', 'QTD DE PESSOAS', 'HH TOTAL', 'LAST SERVICE', 'DATA DE EXECUÇÃO \n1ª MANUTENÇÃO',
                      'DATA DE EXECUÇÃO \n2ª MANUTENÇÃO', 'LS ORIGINAL', 'vencimento peso', 'Coluna1', 'Coluna2'])
    for i, (an, per, hh) in enumerate(pesos, 4):
        area = AREAS_OP[i % 4]
        orig = dt.datetime(2026, 1, 5) + dt.timedelta(days=rnd.randrange(0, 300))
        last = orig + dt.timedelta(days=rnd.choice([0, 0, -7, 14, 28]))
        ws.append([ORG, 'INST', f'{i - 3:03d}', f'{ORG}ROUT-CA-ROTA-{area}-INST{i - 3:03d}', f'{ORG}{an}', 'MAIN', an,
                   per, f'{per}D CALIBRACAO E CERTIFICACAO DE PESOS', 'CS-CALIB', hh, 1, f'=K{i}*L{i}', last,
                   f'=N{i}+H{i}', f'=N{i}+2*H{i}', orig, f'=Q{i}+H{i}', last.replace(hour=8, minute=30),
                   last.replace(hour=12, minute=0)])
        if last != orig:
            ws.cell(i, 14).font = Font(color='FFFF0000')

    ws = wb.create_sheet('ALTERAR ATIVIDADE - ROTA'); titulo(ws, 'ALTERAR ATIVIDADE TIPO ROTA NO eAM', 17)
    cabecalho(ws, 3, ['NOME DA ATIVIDADE', 'DESCRIÇÃO', 'PRIORIDADE', 'CAUSA DA ATIVIDADE', 'TIPO DE ATIVIDADE',
                      'ORIGEM DA ATIVIDADE', 'DEPARTAMENTO DA OPERAÇÃO', 'TIPO DE DESATIVAÇÃO', 'CLASSE CONTÁBIL WIP',
                      'RISK - Major Hazard Management System', 'RISK - Electrical Statutory',
                      'RISK - Enviromental Statutory', 'RISK - Combustion Statutory', 'RISK - Activity Criticality',
                      'MOH - Major Works Category', 'WORK TYPE - Budget Category', 'WORK TYPE - Track Residual Life'])
    ws = wb.create_sheet('ALTERAR PM - ROTA'); titulo(ws, 'ALTERAR PM TIPO ROTA NO eAM', 16)
    ws['A3'], ws['G3'] = 'INATIVAR', 'ALTERAR'
    cabecalho(ws, 4, ['NOME DA ATIVIDADE', 'PM', 'AÇÃO', 'DESASSOCIADOS ATIVOS?', 'FINALIZADAS WOs?', 'STATUS',
                      'PERIODICIDADE', 'N OPERAÇÃO', 'DESCRIÇÃO DA OPERAÇÃO', 'RECURSO', 'HH', 'QTD DE PESSOAS',
                      'HH TOTAL', 'LAST SERVICE', 'DATA DE EXECUÇÃO \n1ª MANUTENÇÃO',
                      'DATA DE EXECUÇÃO \n2ª MANUTENÇÃO'])

    lista(wb, 'Categoria e Classe', 'CATEGORIA e CLASSE', ['CATEGORIA', 'CLASSE', 'ABREVIAÇÃO', 'DESCRIÇÃO'], [
        ('ACCUMULATOR.HYDRAULIC', 'ACCUMULATOR', 'ACCU', 'ACUMULADOR HIDRAULICO'),
        ('ACTUATOR.ELECTRIC', 'ACTUATOR', 'ACTU', 'ATUADOR ELETRICO'), ('BUILDING.BUILDING', 'BUILDING', 'BLDG', 'PRÉDIO'),
        ('INSTRUMENTATION.PRESSURE INDICATOR', 'INSTRUMENTATION', 'INST', 'INDICADOR DE PRESSÃO'),
        ('METER.FLOW', 'METER', 'METE', 'MEDIDOR DE VAZÃO'), ('PUMP.CENTRIFUGAL', 'PUMP', 'PUMP', 'BOMBA CENTRÍFUGA'),
        ('ROUTE.ROUTE', 'ROUTE', 'ROUT', 'ROTA'), ('SCALE.SCALE', 'SCALE', 'SCAL', 'BALANÇA'),
        ('VALVE.BUTTERFLY', 'VALVE', 'VALV', 'VÁLVULA BORBOLETA')])
    lista(wb, 'Departamento', 'DEPARTAMENTO', ['CÓDIGO', 'DESCRIÇÃO'], DEPTOS)
    lista(wb, 'Classe Contábil', 'CLASSE CONTÁBIL WIP', ['CÓDIGO', 'DESCRIÇÃO'], CLASSES)
    lista(wb, 'Recurso', 'RECURSO', ['CÓDIGO', 'DESCRIÇÃO'], RECURSOS)
    vd = wb.create_sheet('Validação de Dados')
    cols = {'CÓDIGO DA ATIVIDADE': ['AD', 'CA', 'CO', 'FB', 'IN', 'LU', 'OV', 'PD'],
            'CÓDIGO DA ESPECIALIDADE': ['MEC', 'ELE', 'INST', 'PREDT', 'LUB', 'OPE'],
            'PRIORIDADE': ['1 = Imediato', '2 = Ate 1 dia', '3 = De 2 a 7 dias', '4 = De 8 a 30 dias',
                           '5 = Mais de 30 dias'],
            'CAUSA DA ATIVIDADE': ['CORRETIVA', 'MODIFICACAO', 'PREVENTIVA', 'LUBRIFICAÇÃO'],
            'TIPO DA ATIVIDADE': ['AJUSTE / CALIBRAÇÃO', 'FABRICAÇÃO', 'INSPEÇÃO', 'LUBRIFICAÇÃO'],
            'ORIGEM DA ATIVIDADE': ['ATIVIDADE PADRÃO', 'PROJETO', 'INSPEÇÃO'],
            'MOH - Major Works Category': ['Major Overhauls', 'Process Critical Work'],
            'WORK TYPE - Budget Category': ['Strategic - PDM Program Spend (B)', 'Contingency (V)'],
            'WORK TYPE - Track Residual Life': ['Scheduled Start Date', 'Actual Start Date', 'Base Date']}
    for c, (k, vals) in enumerate(cols.items(), 1):
        vd.cell(1, c, k).font = Font(bold=True)
        for r, v in enumerate(vals, 2):
            vd.cell(r, c, v)
    for w in wb.worksheets:
        for row in w.iter_rows(min_row=4):
            for cel in row:
                if isinstance(cel.value, dt.datetime):
                    cel.number_format = 'dd/mm/yyyy hh:mm' if cel.value.hour else 'dd/mm/yyyy'
                elif isinstance(cel.value, str) and cel.value.startswith(('=R', '=N', '=Q')):
                    cel.number_format = 'dd/mm/yyyy'
    wb.save(RAIZ / 'Solicitação de Cadastro - ATIVIDADE e PM - SEM BLOQUEIOS E VALIDAÇÕES.xlsx')
    print('OK ATIVIDADE e PM')


# ---------------------------------------------------------------- ATIVOS, GRUPOS e ROTAS
def gerar_ativos():
    wb = openpyxl.Workbook()
    ht = wb.active; ht.title = 'HIERARQUIA TAXONOMIA'
    ht['A1'] = 'HIERARQUIA TAXONOMIA (exemplo fictício)'; ht['A1'].font = Font(bold=True, size=14)
    for i, (k, v) in enumerate([
            ('Asset Number', '<ÁREA OPERACIONAL>-<SISTEMA>-<EQUIPAMENTO>-<SEQ>[-<COMPONENTE><POSIÇÃO><Nº>]'),
            ('Exemplo', 'A01-101-BAL-01'),
            ('NOMENCLATURA ASSET ROUTE NUMBER', 'AR-<ÁREA OPERACIONAL>-<ESPECIALIDADE>-<SISTEMA>-<SEQ>'),
            ('Exemplo de rota', 'AR-A01-INST-101-001'),
            ('Nível 1', 'Unidade organizacional'), ('Nível 2', 'Área funcional / operacional'),
            ('Nível 3', 'Sistema (prédio)'), ('Nível 4', 'Equipamento'), ('Nível 5', 'Componente / posição (opcional)')],
            3):
        ht.cell(i, 1, k).font = Font(bold=True); ht.cell(i, 2, v)
    ht.column_dimensions['A'].width = 34; ht.column_dimensions['B'].width = 80

    # CADASTRO ATIVOS
    ws = wb.create_sheet('CADASTRO ATIVOS'); titulo(ws, 'CADASTRO DE ATIVOS NO eAM', 23)
    ws['I2'], ws['K2'] = 'COMPONENTE (opcional)', 'POSIÇÃO (opcional)'
    cols = ['ATIVO É UM INSTRUMENTO?', 'UNIDADE ORGANIZACIONAL', 'ÁREA \nFUNCIONAL', 'ÁREA \nOPERACIONAL',
            'APLICAÇÃO NO PROCESSO', 'SISTEMA \n(Prédio)', 'EQUIPAMENTO', 'NÚMERO SEQUENCIAL', 'TIPO \nCOMPONENTE',
            'POSIÇÃO COMPONENTE', 'POSIÇÃO \n(LETRA)', 'COMPLEMENTO POSIÇÃO (NÚMERO)', 'QTD CARACTERES', 'ASSET NUMBER',
            'DESCRIÇÃO', 'GRUPO', 'NÚMERO DE SÉRIE', 'CATEGORIA', 'DEPT RESPONSÁVEL', 'CRITICIDADE',
            'CLASSE CONTÁBIL WIP', 'ÁREA \n(Prédio)', 'ASSET PARENT']
    cabecalho(ws, 3, cols)
    n = 0
    for i in range(1, 31):
        r = 3 + i
        area = AREAS_OP[i % 4]
        equip = rnd.choice(['BAL', 'BB', 'RD', 'UH'])
        an = (f'=IF(COUNTA(B{r}:H{r})<7,"Obrigatório preencher coluna A até H",D{r}&"-"&F{r}&"-"&G{r}&"-"&H{r}'
              f'&IF(I{r}="","","-"&I{r}&J{r}&K{r}&L{r}))')
        qtd = (f'=IF(COUNTA(B{r}:H{r})<7,"Obrigatório preencher coluna A até H",IF(LEN(N{r})<={LIMITE},"OK",'
               f'"NOK, reduzir "&(LEN(N{r})-{LIMITE})&" caractere(s)"))')
        desc = {'BAL': 'BALANÇA RODOVIÁRIA', 'BB': 'BOMBA CENTRÍFUGA', 'RD': 'REDUTOR', 'UH': 'UNIDADE HIDRÁULICA'}[equip]
        ws.append(['SIM' if equip == 'BAL' else 'NÃO', ORG, 'FUNC', area, rnd.choice(['AGU', 'OLE', 'VAP']),
                   str(100 + i), equip, f'{rnd.randrange(1, 5):02d}', None, None, None, None, qtd, an, desc,
                   f'{ORG}GRP-{equip}', f'=N{r}', {'BAL': 'SCALE.SCALE', 'BB': 'PUMP.CENTRIFUGAL', 'RD': 'GEARBOX.GEARBOX',
                                                   'UH': 'HYDRAULIC.UNIT'}[equip],
                   rnd.choice(DEPTOS)[0], rnd.choice(['A', 'B', 'C']), rnd.choice(CLASSES)[0], f'{area}-{100 + i}',
                   f'{area}-{100 + i}'])
        n = r
    tabela(ws, 'Tabela_CAD.ATIVOS', f'A3:W{n}')

    ws = wb.create_sheet('ALTERAÇÃO ATIVOS'); titulo(ws, 'ALTERAÇÃO DE ATIVOS NO eAM', 12)
    ws['B2'], ws['G2'] = 'DESATIVAR', 'ALTERAR'
    cabecalho(ws, 3, ['ASSET NUMBER', 'AÇÃO', 'FINALIZADAS WOs e STs?', 'DESASSOCIADAS ATIVIDADES e ROTAS?', 'STATUS',
                      'DESCRIÇÃO', 'DEPT RESPONSÁVEL', 'CRITICIDADE', 'CLASSE CONTÁBIL WIP', 'ÁREA \n(Prédio) ',
                      'ASSET PARENT', 'JUSTIFICATIVA / COMENTÁRIO'])
    exemplos = [('A01-105-BB-02', 'DESATIVAR', 'SIM', 'SIM'), ('A02-110-RD-01', 'DESATIVAR', 'NÃO', 'SIM'),
                ('A03-112-UH-03', 'DESATIVAR', 'SIM', 'NÃO'), ('A04-120-BAL-01', 'ALTERAR', None, None)]
    for i, (an, acao, wo, ds) in enumerate(exemplos, 4):
        st = (f'=IF(B{i}<>"DESATIVAR","",IF(AND(C{i}="SIM",D{i}="SIM"),"OK",IF(AND(C{i}="NÃO",D{i}="NÃO"),'
              f'"NOK, finalizar WOs/STs e desassociar atividades/rotas",IF(C{i}="NÃO","NOK, finalizar WOs e STs",'
              f'"NOK, desassociar atividades e rotas"))))')
        ws.append([an, acao, wo, ds, st, 'NOVA DESCRIÇÃO (exemplo)' if acao == 'ALTERAR' else None, None,
                   'B' if acao == 'ALTERAR' else None, None, None, None, 'Exemplo fictício'])
    tabela(ws, 'Tabela_ALT.ATIVOS', f'A3:L{3 + len(exemplos)}')

    ws = wb.create_sheet('CADASTRO SISTEMAS'); titulo(ws, 'CADASTRO DE SISTEMAS NO eAM', 11)
    cabecalho(ws, 3, ['UNIDADE ORGANIZACIONAL', 'ÁREA \nFUNCIONAL', 'ÁREA \nOPERACIONAL', 'APLICAÇÃO NO PROCESSO',
                      'SISTEMA \n(Prédio)', 'SISTEMA\n(Sigla)', 'NÚMERO SEQUENCIAL', 'QTD CARACTERES', 'ASSET NUMBER',
                      'DESCRIÇÃO', 'GRUPO'])
    for i, (sig, nome) in enumerate([('A01', 'ÁREA 01'), ('A02', 'ÁREA 02'), ('A03', 'ÁREA 03'), ('UTL', 'UTILIDADES')], 4):
        ws.append([ORG, 'FUNC', sig, 'AGU', '100', sig, '01',
                   f'=IF(LEN(I{i})<={LIMITE},"OK","NOK, reduzir "&(LEN(I{i})-{LIMITE})&" caractere(s)")',
                   f'=C{i}&"-"&E{i}&"-"&F{i}&"-"&G{i}', f'SISTEMA {nome}', f'{ORG}SYST-{sig}'])
    tabela(ws, 'Tabela_CAD.SISTEMAS', 'A3:K7')

    ws = wb.create_sheet('CADASTRO GRUPO DE ATIVOS'); titulo(ws, 'CADASTRO DE GRUPO DE ATIVOS NO eAM', 9)
    cabecalho(ws, 3, ['UNIDADE ORGANIZACIONAL', 'CATEGORIA', 'CLASSE', 'FABRICANTE', 'MODELO', 'ASSET GROUP NUMER',
                      'DESCRIÇÃO', 'CLASSE CONTÁBIL WIP', 'QTD CARACTERES'])
    grupos = [('SCALE.SCALE', 'SCAL', 'FABX', 'MOD-100'), ('PUMP.CENTRIFUGAL', 'PUMP', 'FABY', 'MOD-200'),
              ('GEARBOX.GEARBOX', 'GEAR', 'FABZ', 'MOD-300')]
    for i, (cat, cl, fab, mod) in enumerate(grupos, 4):
        ws.append([ORG, cat, cl, fab, mod, f'={"A"}{i}&C{i}&"-"&D{i}&"-"&E{i}', f'{cat.split(".")[0]} {fab} {mod}',
                   rnd.choice(CLASSES)[0],
                   f'=IF(LEN(F{i})<={LIMITE},"OK","NOK, reduzir "&(LEN(F{i})-{LIMITE})&" caractere(s)")'])
    tabela(ws, 'Tabela_CAD.GRUPOATIVOS', f'A3:I{3 + len(grupos)}')

    ws = wb.create_sheet('CADASTRO ROTA DE ATIVOS'); titulo(ws, 'CADASTRO DE ROTA DE ATIVOS NO eAM', 15)
    cabecalho(ws, 3, ['ÁREA \nOPERACIONAL', 'CÓDIGO ESPECIALIDADE', 'SISTEMA \n(Prédio)', 'NÚMERO SEQUENCIAL',
                      'QTD CARACTERES', 'ASSET ROUTE NUMBER', 'DESCRIÇÃO', 'GRUPO', 'NÚMERO DE SÉRIE', 'CATEGORIA',
                      'CLASSE', 'DEPT RESPONSÁVEL', 'CRITICIDADE', 'CLASSE CONTÁBIL WIP', 'ÁREA\n(Prédio)',
                      'ATIVOS ASSOCIADOS'])
    for i in range(4, 16):
        area = AREAS_OP[i % 4]
        ws.append([area, rnd.choice(['INST', 'LUB']), str(100 + i), f'{i - 3:03d}',
                   f'=IF(LEN(F{i})<={LIMITE},"OK","NOK, reduzir "&(LEN(F{i})-{LIMITE})&" caractere(s)")',
                   f'="AR-"&A{i}&"-"&B{i}&"-"&C{i}&"-"&D{i}', f'ROTA DE {"CALIBRAÇÃO" if i % 2 else "LUBRIFICAÇÃO"} {area}',
                   f'{ORG}ROUT-GRUPOATIVOROTA', f'=F{i}', 'ROUTE.ROUTE', 'ROUT', 'DEP-CALIB', 'B', 'CC-0101',
                   f'{area}-{100 + i}', ', '.join(f'{area}-{100 + i}-BAL-{k:02d}' for k in range(1, rnd.randrange(2, 5)))])
    tabela(ws, 'Tabela_CAD.ROTA', 'A3:P15')

    ws = wb.create_sheet('ALTERAÇÃO ROTA DE ATIVOS'); titulo(ws, 'ALTERAÇÃO DE ROTA DE ATIVOS NO eAM', 11)
    cabecalho(ws, 3, ['ASSET ROUTE NUMBER', 'AÇÃO', 'ASSET NUMBER', 'FINALIZADAS WOs?', 'STATUS', 'DESCRIÇÃO',
                      'DEPT RESPONSÁVEL', 'CRITICIDADE', 'CLASSE CONTÁBIL WIP', 'ÁREA \n(Prédio) ',
                      'JUSTIFICATIVA / COMENTÁRIO'])
    for i, (ar, acao, wo) in enumerate([('AR-A01-INST-104-001', 'INATIVAR', 'SIM'),
                                        ('AR-A02-LUB-105-002', 'INATIVAR', 'NÃO')], 4):
        ws.append([ar, acao, None, wo, f'=IF(B{i}<>"INATIVAR","",IF(D{i}="SIM","OK","NOK, finalizar WOs"))',
                   None, None, None, None, None, 'Exemplo fictício'])
    tabela(ws, 'Tabela_ALT.ROTA', 'A3:K5')

    lista(wb, 'Aplicação Processo', 'APLICAÇÃO NO PROCESSO', ['SIGLA', 'TIPO DE SERVIÇO', 'TYPE OF SERVICE'], [
        ('AGU', 'Água industrial', 'Industrial water'), ('OLE', 'Óleo lubrificante', 'Lubricating oil'),
        ('VAP', 'Vapor', 'Steam'), ('ARC', 'Ar comprimido', 'Compressed air'), ('HO', 'Óleo hidráulico', 'Hydraulic oil')])
    lista(wb, 'Prédio', 'SISTEMA (Prédio)', ['CÓDIGO', 'DESCRIÇÃO'], [(str(100 + i), f'PRÉDIO {100 + i}') for i in range(1, 21)])
    lista(wb, 'Sistemas', 'SISTEMAS', ['SIGLA', 'DESCRIÇÃO'], [('A01', 'ÁREA 01'), ('A02', 'ÁREA 02'), ('A03', 'ÁREA 03'),
                                                               ('A04', 'ÁREA 04'), ('UTL', 'UTILIDADES')])
    lista(wb, 'Equipamento', 'EQUIPAMENTO', ['SIGLA', 'DESCRIÇÃO'], [('BAL', 'BALANÇA'), ('BB', 'BOMBA'),
                                                                     ('RD', 'REDUTOR'), ('UH', 'UNIDADE HIDRÁULICA')])
    lista(wb, 'Componente', 'COMPONENTE', ['SIGLA', 'DESCRIÇÃO'], [('MT', 'MOTOR'), ('AC', 'ACOPLAMENTO'), ('MC', 'MANCAL')])
    lista(wb, 'Posição', 'POSIÇÃO', ['LETRA', 'DESCRIÇÃO'], [('L', 'LADO ACOPLADO'), ('O', 'LADO OPOSTO'), ('S', 'SUPERIOR')])
    lista(wb, 'Grupos', 'GRUPOS', ['ASSET GROUP', 'DESCRIÇÃO'], [(f'{ORG}GRP-{e}', d) for e, d in
                                                                 [('BAL', 'BALANÇAS'), ('BB', 'BOMBAS'), ('RD', 'REDUTORES'),
                                                                  ('UH', 'UNIDADES HIDRÁULICAS')]])
    lista(wb, 'Categoria e Classe', 'CATEGORIA e CLASSE', ['CATEGORIA', 'CLASSE', 'ABREVIAÇÃO', 'DESCRIÇÃO'], [
        ('SCALE.SCALE', 'SCALE', 'SCAL', 'BALANÇA'), ('PUMP.CENTRIFUGAL', 'PUMP', 'PUMP', 'BOMBA CENTRÍFUGA'),
        ('GEARBOX.GEARBOX', 'GEARBOX', 'GEAR', 'REDUTOR'), ('HYDRAULIC.UNIT', 'HYDRAULIC', 'HYDR', 'UNIDADE HIDRÁULICA'),
        ('ROUTE.ROUTE', 'ROUTE', 'ROUT', 'ROTA')])
    lista(wb, 'Classe Contábil', 'CLASSE CONTÁBIL WIP', ['CÓDIGO', 'DESCRIÇÃO'], CLASSES)
    lista(wb, 'Processo', 'PROCESSO', ['CÓDIGO', 'DESCRIÇÃO'], [('FUNC', 'ÁREA FUNCIONAL PADRÃO'), ('SUP', 'SUPORTE')])
    lista(wb, 'Especialidade', 'ESPECIALIDADE', ['CÓDIGO', 'DESCRIÇÃO'], [('INST', 'INSTRUMENTAÇÃO'), ('LUB', 'LUBRIFICAÇÃO'),
                                                                         ('MEC', 'MECÂNICA'), ('ELE', 'ELÉTRICA')])
    wb.save(RAIZ / 'Solicitação de Cadastro - ATIVOS, GRUPO DE ATIVOS e ROTAS nova - DESBLOQUEADA.xlsx')
    print('OK ATIVOS, GRUPOS e ROTAS')


if __name__ == '__main__':
    gerar_atividade_pm()
    gerar_ativos()
