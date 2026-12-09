"""Regras de negocio do Controle de Andaimes (decididas em 03/12/2026 — discovery/decisoes-colunas.md).
Fonte unica para a replica (replica_v2.py) e para os testes (qualidade/regras/test_regras_andaimes.py).
Regra mudou -> mudar aqui, no teste e no M/DAX (modelagem/proposta-modelo.md) no mesmo passo."""
import datetime as dt, unicodedata

def txt(v):
    """Texto aparado, maiusculo, sem NBSP/espaco duplo; vazio -> ''."""
    if v is None: return ''
    if isinstance(v, float) and v.is_integer(): v = int(v)
    return ' '.join(str(v).replace('\xa0', ' ').split()).upper()

def sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')

def chave_nome(v):
    """Chave do de/para: aparado, maiusculo, sem acento."""
    return sem_acento(txt(v))

def num(v):
    if isinstance(v, bool) or v is None: return 0.0
    if isinstance(v, (int, float)): return float(v)
    t = str(v).replace('R$', '').replace('\xa0', '').replace(' ', '')
    try: return float(t.replace('.', '').replace(',', '.')) if ',' in t else float(t)
    except ValueError: return 0.0

def data(v):
    """Numero de serie (com ou sem hora) ou texto dd/mm/aaaa -> date; senao None."""
    if isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0:
        return dt.date(1899, 12, 30) + dt.timedelta(days=int(v))
    if isinstance(v, str):
        s = v.strip().split(' ')[0]
        for f in ('%d/%m/%Y', '%d/%m/%y', '%Y-%m-%d'):
            try: return dt.datetime.strptime(s, f).date()
            except ValueError: pass
    return None

CLASSIF = {'HR NORMAL': 'HORA NORMAL', 'HR EXTRA': 'HORA EXTRA'}

def grupo_cobranca(tipo_servico, classificacao):
    ts, cl = txt(tipo_servico), CLASSIF.get(txt(classificacao), txt(classificacao))
    if cl == 'SPOT': return 'SPOT'
    if ts in ('HH', 'HH EMERGÊNCIA', 'HH EMERGENCIA') or cl == 'HH NORMAL AUT': return 'HH'
    if ts == 'AJUSTE': return 'AJUSTE'
    if ts == 'DESMONTAGEM': return 'DESMONTAGEM'
    if cl == 'RECOBRANÇA': return 'RECOBRANÇA'
    if cl == 'FIXO': return 'FIXO'
    if cl == 'HORA NORMAL': return 'HORA NORMAL'
    if cl == 'HORA EXTRA': return 'HORA EXTRA'
    if cl in ('NOTURNO', 'NOTURNO EX'): return 'NOTURNO'
    return 'OUTRO'

GRUPOS = ['HORA NORMAL', 'HORA EXTRA', 'NOTURNO', 'AJUSTE', 'DESMONTAGEM', 'RECOBRANÇA', 'FIXO', 'HH', 'SPOT']
MONTADO = {'HORA NORMAL', 'HORA EXTRA', 'NOTURNO', 'AJUSTE'}
PERMANENCIA = {'RECOBRANÇA', 'FIXO'}
SEM_ML_FISICO = {'SPOT', 'HH'}

def fim_ciclo(fech):
    return dt.date(fech.year, fech.month, 20)

def idade_meses(inicio, fech):
    """Meses completos entre DATA INICIO e o fim do ciclo (dia 20 do mes de FECHAMENTO). None se sem data; negativo -> 0."""
    if inicio is None: return None
    f = fim_ciclo(fech)
    m = (f.year - inicio.year) * 12 + (f.month - inicio.month) - (1 if f.day < inicio.day else 0)
    return max(m, 0)

FAIXAS = ['< 1 mês', '1 a 2 meses', '3 a 5 meses', '6 a 11 meses', '12 a 23 meses', '24 meses ou mais', 'Sem data']
def faixa(m):
    if m is None: return 'Sem data'
    if m < 1: return FAIXAS[0]
    if m < 3: return FAIXAS[1]
    if m < 6: return FAIXAS[2]
    if m < 12: return FAIXAS[3]
    if m < 24: return FAIXAS[4]
    return FAIXAS[5]

def diretoria_area(area, cc_dir):
    """Fallback da Refinaria: diretoria da AREA se ela existir como C.C no de/para; senao PORTO/REFINARIA."""
    if area in cc_dir: return cc_dir[area]
    if 'PORTO' in area: return 'PORTO'
    return 'REFINARIA'


# ---- ajuste de 05/12/2026: DIRETORIA é a dimensão principal; C.C passa a se chamar ÁREA (padronizada)
import re

# Decisão do usuário 05/12/2026 (2ª): diretorias = REFINARIA, PORTO, REDUÇÃO, PAE (sem "OUTRAS");
# as áreas ALMOXARIFADO e OFICINA CENTRAL da Refinaria/Planilha2 pertencem à REFINARIA (na Redução continuam REDUÇÃO).
DIRETORIAS = ('REFINARIA', 'PORTO', 'REDUÇÃO', 'PAE')
DIRETORIAS_PRINCIPAIS = DIRETORIAS            # compatibilidade
AREAS_DA_REFINARIA = ('ALMOXARIFADO', 'OFICINA CENTRAL')

def diretoria_exibida(d):
    """Sem agrupamento em OUTRAS: a diretoria é mostrada como vem (CAPEX só existe no histórico 2023–2025)."""
    return d

def diretoria_da_area(fonte, area, diretoria_fonte):
    """ALMOXARIFADO / OFICINA CENTRAL -> REFINARIA, exceto quando a linha é da planilha da Redução."""
    if fonte != 'Redução' and chave_nome(area) in {chave_nome(x) for x in AREAS_DA_REFINARIA}:
        return 'REFINARIA'
    return diretoria_fonte

INVISIVEIS = ' \t\r\n\xa0\u200b\u202f\ufeff'

def borda(v):
    """Decisão do usuário (05/12/2026): a Área exibida é EXATAMENTE o texto da fonte; só saem espaços/caracteres
    invisíveis das bordas (para casar chaves). Não muda maiúsculas, acentos, prefixos 'CC: nnnn -' nem grafias."""
    if v is None: return ''
    if isinstance(v, float) and v.is_integer(): v = int(v)
    return str(v).strip(INVISIVEIS)

def chave_parecida(v):
    """Só para INFORMAÇÃO (listar áreas quase iguais, sem unir): sem acento, maiúsculo, sem prefixo 'CC: nnnn -',
    sem espaço em volta de '/', sem 'S' final das palavras."""
    t = chave_nome(v)
    t = re.sub(r'^C\.?\s*C\.?\s*:?\s*\d+\s*-\s*', '', t)
    t = re.sub(r'\s*/\s*', '/', t)
    return ' '.join(w[:-1] if len(w) > 3 and w.endswith('S') else w for w in t.split())
