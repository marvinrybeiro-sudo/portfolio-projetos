# -*- coding: utf-8 -*-
"""
Planilha de preenchimento das colunas de metadados da biblioteca "Certificados"
(projeto Central de Balancas, EMPRESAX).

Uso (Python com -I; precisa do PyMuPDF instalado no Python do sistema):

    python -I extrai_certificados.py "<pasta de origem dos certificados>"
        [--cadastro "<CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx>"]
        [--destino "<pasta Certificados sincronizada do SharePoint>"]
        [--saida "<pasta de saida>"] [--sem-ocr] [--refazer]

- A origem e o destino sao SOMENTE LIDOS (o script nao copia, move nem cria nada neles).
- PDFs sao tratados como dados nao confiaveis: so texto e posicao das palavras sao lidos.
- PDF digitalizado (sem texto): OCR do proprio Windows (Windows.Media.Ocr via PowerShell),
  nas 2 primeiras paginas. Use --sem-ocr para pular.
- Cache da leitura em <saida>/_cache/leitura.json (chave = caminho + tamanho + data);
  --refazer ignora o cache.

Saidas na pasta de saida: preenchimento-certificados.xlsx (abas Planilha, Colar, Resumo)
e plano-copia.csv (Origem;Destino;Acao).
"""
import argparse, csv, datetime as dt, hashlib, json, os, re, subprocess, sys, tempfile, unicodedata, zipfile
from collections import Counter, defaultdict
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

AQUI = os.path.dirname(os.path.abspath(__file__))
HOJE = dt.date.today()

# ----------------------------------------------------------------------------------------------
# Mapeamento pasta de origem -> AREA do cadastro (so usado quando o ativo nao foi identificado;
# quando o ativo e identificado, vale a AREA dele no cadastro).
MAPA_AREA = {
    'ABC': 'ABC', 'AMBULATÓRIO': 'AMBULATORIO', 'CALCINAÇÃO': 'CALCINAÇÃO',
    'DIGESTÃO': 'RETROPORTO',          # B-17 / B-18 e seus pesos estao em RETROPORTO no cadastro
    'ELETRODOS': 'ELETRODOS', 'LABORATÓRIO DE QUÍMICA': 'LABORATORIO', 'LINGOTAMENTO': 'LINGOTAMENTO',
    'MOINHO': 'MOAGEM', 'PORTARIA': 'PORTARIA', 'PORTO': 'PORTO',
    'RESTAURANTE': 'RESTAURANTE',      # so existe em BALANÇAS DESATIVADOS
    'UTILIDADES': 'RETROPORTO',        # C-13 / C-14 estao em RETROPORTO; os pesos "C13 e C14" em PORTO
}
# Pastas de origem que nao sao certificados de ativo da EMPRESAX
NAO_CERTIFICADO_PASTA = ('INSPEÇÕES', 'Documentos peso Padrão Engeletro')
# Codigo usado nos nomes/relatorios -> TAG do cadastro (balancas)
APELIDOS_BALANCA = {'MO21': 'Z03-BL-021', 'MO31': 'Z03-BL-031', 'MO41': 'Z03-BL-041', 'MO51': 'Z03-BL-051'}
# TAG impressa pela Contratada-C que diverge do cadastro (decisao P10: cadastro correto)
TAG_IMPRESSA_DIVERGENTE = {'Z35-BL-12': 'SCAL-LC20-Z35-BL-001'}
MESES = {'jan': 1, 'fev': 2, 'mar': 3, 'abr': 4, 'mai': 5, 'jun': 6, 'jul': 7, 'ago': 8, 'set': 9, 'out': 10, 'nov': 11, 'dez': 12,
         'janeiro': 1, 'fevereiro': 2, 'março': 3, 'marco': 3, 'abril': 4, 'maio': 5, 'junho': 6, 'julho': 7, 'agosto': 8,
         'setembro': 9, 'outubro': 10, 'novembro': 11, 'dezembro': 12}
MAX_PAG_PALAVRAS = 6


def sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFKD', s) if not unicodedata.combining(c))


def chave_ordem(s):
    """Ordem alfabetica sem diferenciar maiusculas (como o SharePoint)."""
    return (sem_acento(s).casefold(), s.casefold())


# ----------------------------------------------------------------------------------------------
# Leitura do cadastro (xlsx com a biblioteca padrao)
M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def ler_abas(caminho, nomes):
    z = zipfile.ZipFile(caminho)
    ns = {'m': M}
    try:
        ss = [''.join(t.text or '' for t in si.iter('{%s}t' % M)) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', ns)]
    except KeyError:
        ss = []
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rm = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
    col = lambda ref: re.match(r'[A-Z]+', ref).group()
    out = {}
    for s in wb.find('m:sheets', ns):
        if s.get('name') not in nomes:
            continue
        alvo = 'xl/' + rm[s.get('{%s}id' % R)].lstrip('/').replace('xl/', '')
        hdr, linhas = None, []
        for r in ET.fromstring(z.read(alvo)).find('m:sheetData', ns).findall('m:row', ns):
            d = {}
            for c in r.findall('m:c', ns):
                x = c.find('m:v', ns)
                if x is None:
                    x = c.find('m:is/m:t', ns)
                d[col(c.get('r'))] = '' if x is None else (ss[int(x.text)] if c.get('t') == 's' else (x.text or ''))
            if hdr is None:
                if sum(1 for v in d.values() if v) >= 3:
                    hdr = {k: v.strip() for k, v in d.items()}
                continue
            linhas.append({hdr[k]: (v or '').strip() for k, v in d.items() if k in hdr})
        out[s.get('name')] = linhas
    return out


def chave_tag(s):
    """'Z16-BL-011' -> '51X-BL-11'; '02 - BL - 002' -> '2-BL-2'."""
    s = sem_acento(s).upper().replace('–', '-').replace('—', '-')
    toks = [t.lstrip('0') or '0' for t in re.split(r'[^A-Z0-9]+', s) if t]
    return '-'.join(toks)


def alnum(s):
    return re.sub(r'[^A-Z0-9]', '', sem_acento(s).upper())


def norm_marc(s):
    s = sem_acento(s).upper().replace('–', '-').replace(' ', '')
    s = re.sub(r'^PP00\d-?', '', s)
    return s.strip('.,;:')


def forma(s):
    return re.sub(r'\d+', '9', re.sub(r'[A-Z]', 'A', norm_marc(s)))


class Cadastro:
    def __init__(self, caminho):
        ab = ler_abas(caminho, {'BALANÇAS - GERAL', 'PESOS - GERAL', 'PESOS DESATIVADOS', 'BALANÇAS DESATIVADOS', 'BALANÇAS DESATIVADAS'})
        self.balancas, self.pesos = [], []
        for r in ab.get('BALANÇAS - GERAL', []):
            if not r.get('TAG'):
                continue
            self.balancas.append(self._bal(r, False))
        for nome in ('BALANÇAS DESATIVADOS', 'BALANÇAS DESATIVADAS'):
            for r in ab.get(nome, []):
                if r.get('TAG') and r.get('TAG') != '-':
                    self.balancas.append(self._bal(r, True))
        for r in ab.get('PESOS - GERAL', []):
            if not r.get('TAG'):
                continue
            self.pesos.append(dict(area=r.get('ÁREA', '').strip(), tag=r.get('TAG', '').strip(), marcacao=r.get('MARCAÇÃO', '').strip(),
                                   asset=r.get('Asset Number', '').strip(), parent=r.get('Parent Asset', '').strip(),
                                   grupo=r.get('OBSERVAÇÕES', '').strip(), manut=r.get('Manutenível', '1').strip() != '0', desativado=False))
        for r in ab.get('PESOS DESATIVADOS', []):
            if not r.get('TAG'):
                continue
            self.pesos.append(dict(area=r.get('ÁREA', '').strip(), tag=r.get('TAG', '').strip(), marcacao='', asset='', parent='',
                                   grupo=r.get('OBSERVAÇÕES', '').strip(), manut=False, desativado=True, cert=r.get('CERTIFICADO', '')))
        for p in self.pesos:
            p['n'] = norm_marc(p['tag'])
            p['k'] = alnum(p['n'])
        self.areas = sorted({b['area'] for b in self.balancas if b['area']} | {p['area'] for p in self.pesos if p['area']})

    @staticmethod
    def _bal(r, desat):
        tag = r.get('TAG', '').strip()
        core = re.sub(r'\(.*?\)', '', tag).strip()
        cod = set()
        for c in [r.get('LOCALIZAÇÃO', '')] + re.findall(r'\((.*?)\)', tag):
            c = alnum(c)
            if re.fullmatch(r'[A-Z]{1,2}\d{1,2}[A-Z]?', c):
                cod.add(c)
        serie = r.get('SÉRIE', '').strip()
        serie = serie if len(alnum(serie)) >= 3 and alnum(serie) not in ('SN',) else ''
        b = dict(area=r.get('ÁREA', '').strip(), tag=core, asset=r.get('Asset Number', '').strip(), serie=serie,
                 cod=cod, manut=r.get('Manutenível', '1').strip() != '0' and not desat, desativado=desat,
                 local=r.get('LOCALIZAÇÃO', '').strip())
        b['k'] = chave_tag(core)
        if b['asset']:
            toks = b['asset'].split('-')
            b['k2'] = chave_tag('-'.join(toks[2:])) if len(toks) > 3 else ''
        else:
            b['k2'] = ''
        return b


# ----------------------------------------------------------------------------------------------
# Leitura dos PDFs (texto + posicao das palavras), com OCR do Windows para digitalizados
PS_OCR = r'''
param([string]$Lista)
Add-Type -AssemblyName System.Runtime.WindowsRuntime
[Console]::OutputEncoding=[Text.Encoding]::UTF8
$null=[Windows.Storage.StorageFile,Windows.Storage,ContentType=WindowsRuntime]
$null=[Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null=[Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$asTask=([System.WindowsRuntimeSystemExtensions].GetMethods()|?{$_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'})[0]
function Await($op,$t){ $task=$asTask.MakeGenericMethod($t).Invoke($null,@($op)); $task.Wait(-1)|Out-Null; $task.Result }
$eng=[Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
foreach($f in (Get-Content -LiteralPath $Lista -Encoding UTF8)){
 if(-not $f){continue}
 $file=Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f)) ([Windows.Storage.StorageFile])
 $st=Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
 $dec=Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($st)) ([Windows.Graphics.Imaging.BitmapDecoder])
 $bmp=Await ($dec.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
 $res=Await ($eng.RecognizeAsync($bmp)) ([Windows.Media.Ocr.OcrResult])
 $i=0
 foreach($l in $res.Lines){ $i++; foreach($w in $l.Words){ $b=$w.BoundingRect; "W`t$f`t$i`t$($b.X)`t$($b.Y)`t$($b.Width)`t$($b.Height)`t$($w.Text)" } }
 $st.Dispose()
}
'''


def ler_pdfs(origem, cache_path, ocr=True, refazer=False):
    import pymupdf
    cache = {}
    if os.path.exists(cache_path) and not refazer:
        cache = json.load(open(cache_path, encoding='utf-8'))
    docs, pend_ocr = [], []
    for dp, ds, fs in os.walk(origem):
        ds.sort()
        for fn in sorted(fs):
            if not fn.lower().endswith('.pdf'):
                continue
            p = os.path.join(dp, fn)
            rel = os.path.relpath(p, origem)
            st = os.stat(p)
            ch = '%s|%d|%d' % (rel, st.st_size, int(st.st_mtime))
            if ch in cache:
                docs.append(cache[ch]); continue
            b = open(p, 'rb').read()
            d = dict(rel=rel, abs=p, md5=hashlib.md5(b).hexdigest(), size=len(b), paginas=0, chars=0, pags=[], ocr=False, texto='')
            try:
                pdf = pymupdf.open(stream=b, filetype='pdf')
                d['paginas'] = pdf.page_count
                textos = []
                for i, pg in enumerate(pdf):
                    t = pg.get_text()
                    textos.append(t)
                    if i < MAX_PAG_PALAVRAS:
                        ws = pg.get_text('words')
                        d['pags'].append(dict(w=pg.rect.width, h=pg.rect.height,
                                              pal=[[round(w[0], 1), round(w[1], 1), round(w[2], 1), round(w[3], 1), w[4], '%d.%d' % (w[5], w[6])] for w in ws]))
                d['texto'] = '\n'.join(textos)
                d['chars'] = len(re.sub(r'\s', '', d['texto']))
                if d['chars'] < 50 and ocr:
                    pend_ocr.append((ch, d, pdf))
                    d['_pdf'] = True
            except Exception as e:
                d['erro'] = str(e)
            if '_pdf' not in d:
                cache[ch] = d
            docs.append(d)
    if pend_ocr:
        tmp = tempfile.mkdtemp(prefix='ocr_cert_')
        imgs, mapa = [], {}
        for ch, d, pdf in pend_ocr:
            d['pags'] = []
            for i in range(min(2, pdf.page_count)):
                pg = pdf[i]
                img = os.path.join(tmp, '%s_%d.png' % (hashlib.md5(ch.encode()).hexdigest()[:10], i))
                pg.get_pixmap(dpi=300).save(img)
                imgs.append(img)
                mapa[img.lower()] = (d, i)
                d['pags'].append(dict(w=pg.rect.width, h=pg.rect.height, pal=[]))
        lista = os.path.join(tmp, 'lista.txt')
        open(lista, 'w', encoding='utf-8').write('\n'.join(imgs))
        ps = os.path.join(tmp, 'ocr.ps1')
        open(ps, 'w', encoding='utf-8-sig').write(PS_OCR)
        print('OCR de %d paginas digitalizadas...' % len(imgs), flush=True)
        r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', ps, '-Lista', lista],
                           capture_output=True, timeout=3600)
        saida = r.stdout.decode('utf-8', 'replace')
        esc = 72 / 300
        for ln in saida.splitlines():
            parts = ln.split('\t')
            if len(parts) < 8 or parts[0] != 'W':
                continue
            d, i = mapa.get(parts[1].lower(), (None, None))
            if d is None:
                continue
            x, y, w, h = (float(v.replace(',', '.')) * esc for v in parts[3:7])
            d['pags'][i]['pal'].append([round(x, 1), round(y, 1), round(x + w, 1), round(y + h, 1), parts[7], 'o%s' % parts[2]])
        for ch, d, pdf in pend_ocr:
            d.pop('_pdf', None)
            d['ocr'] = True
            linhas = defaultdict(list)
            for pi, pg in enumerate(d['pags']):
                for w in pg['pal']:
                    linhas[(pi, w[5])].append(w[4])
            d['texto'] = '\n'.join(' '.join(v) for k, v in sorted(linhas.items(), key=lambda kv: (kv[0][0], int(kv[0][1][1:]))))
            d['chars_ocr'] = len(re.sub(r'\s', '', d['texto']))
            cache[ch] = d
        for f in os.listdir(tmp):
            try: os.remove(os.path.join(tmp, f))
            except OSError: pass
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    json.dump(cache, open(cache_path, 'w', encoding='utf-8'), ensure_ascii=False)
    return docs


# ----------------------------------------------------------------------------------------------
# Ferramentas de extracao
RE_DATA_NUM = re.compile(r'(?<!\d)(\d{1,2})\s*[/.\-]\s*(\d{1,2})\s*[/.\-]\s*(\d{4}|\d{2})(?!\d)')
RE_DATA_MES = re.compile(r'(?<!\d)(\d{1,2})\s*[/1lI|\-]?\s*(jan|fev|mar|abr|mai|jun|jul|ago|set|out|nov|dez)[a-zç]*\.?\s*[/1lI|\-]?\s*(\d{4})(?!\d)', re.I)
RE_DATA_EXT = re.compile(r'(?<!\d)(\d{1,2})\s+de\s+([a-zç]+)\s+de\s+(\d{4})', re.I)


def ocr_digitos(s):
    return re.sub(r'(?<=\d)[Oo](?=\d|\b)|(?<=\b)[Oo](?=\d)', '0', s)


def parse_datas(s):
    """Devolve lista de date encontradas no texto s."""
    out = []
    s2 = ocr_digitos(s)
    for m in RE_DATA_MES.finditer(s2):
        try: out.append(dt.date(int(m.group(3)), MESES[m.group(2).lower()[:3]], int(m.group(1))))
        except (ValueError, KeyError): pass
    for m in RE_DATA_EXT.finditer(s2):
        mes = MESES.get(sem_acento(m.group(2).lower()), MESES.get(m.group(2).lower()))
        if mes:
            try: out.append(dt.date(int(m.group(3)), mes, int(m.group(1))))
            except ValueError: pass
    for m in RE_DATA_NUM.finditer(s2):
        a = int(m.group(3)); a = a + 2000 if a < 100 else a
        try: out.append(dt.date(a, int(m.group(2)), int(m.group(1))))
        except ValueError: pass
    return [d for d in out if dt.date(2015, 1, 1) <= d <= HOJE + dt.timedelta(days=31)]


def linhas_da_pagina(pg):
    g = defaultdict(list)
    for w in pg['pal']:
        g[w[5]].append(w)
    out = []
    for k, ws in g.items():
        ws.sort(key=lambda w: w[0])
        out.append(dict(x0=min(w[0] for w in ws), y0=min(w[1] for w in ws), x1=max(w[2] for w in ws), y1=max(w[3] for w in ws),
                        txt=' '.join(w[4] for w in ws), pal=ws))
    return out


def achar_rotulos(pg, padrao, inteira=False):
    """Caixas (x0,y0,x1,y1) das ocorrencias do rotulo (regex sobre texto sem acento, maiusculo) por linha/palavras."""
    caixas = []
    for ln in linhas_da_pagina(pg):
        ws = ln['pal']
        U = [sem_acento(w[4]).upper() for w in ws]
        for i in range(len(ws)):
            acc = ''
            for j in range(i, min(len(ws), i + 6)):
                acc = (acc + ' ' + U[j]).strip()
                if re.fullmatch(padrao, acc) and (not inteira or (i == 0 and j == len(ws) - 1)):
                    caixas.append((ws[i][0], min(w[1] for w in ws[i:j + 1]), ws[j][2], max(w[3] for w in ws[i:j + 1])))
                    break
    return caixas


def candidatos_valor(pg, func):
    """Valores (valor, caixa) obtidos aplicando func a palavras isoladas e a janelas de ate 5 palavras de uma linha."""
    out = []
    for ln in linhas_da_pagina(pg):
        ws = ln['pal']
        for i in range(len(ws)):
            for j in range(i, min(len(ws), i + 5)):
                txt = ' '.join(w[4] for w in ws[i:j + 1])
                for v in func(txt):
                    out.append((v, (ws[i][0], min(w[1] for w in ws[i:j + 1]), ws[j][2], max(w[3] for w in ws[i:j + 1])), j - i))
    # remove duplicatas preferindo a janela menor
    best = {}
    for v, cx, n in out:
        k = (v, round(cx[0]), round(cx[1]))
        if k not in best or n < best[k][2]:
            best[k] = (v, cx, n)
    return [(v, cx) for v, cx, n in best.values()]


def perto(rot, cx):
    lx0, ly0, lx1, ly1 = rot
    x0, y0, x1, y1 = cx
    h = max(ly1 - ly0, 6)
    cy, lcy = (y0 + y1) / 2, (ly0 + ly1) / 2
    if abs(cy - lcy) < h * 0.8 and x0 >= lx1 - 3:
        return x0 - lx1
    if y0 >= ly0 + h * 0.5 and y0 - ly1 < 70 and x1 > lx0 - 60 and x0 < lx1 + 60:
        return (y0 - ly1) * 2 + 15 + abs(x0 - lx0) * 0.2
    return None


def valor_perto_do_rotulo(doc, padrao, func, max_pag=3, limite=260, inteira=False):
    melhor = None
    for pi, pg in enumerate(doc['pags'][:max_pag]):
        rots = achar_rotulos(pg, padrao, inteira)
        if not rots:
            continue
        cands = candidatos_valor(pg, func)
        for r in rots:
            for v, cx in cands:
                d = perto(r, cx)
                if d is not None and d < limite and (melhor is None or (pi, d) < (melhor[1], melhor[2])):
                    melhor = (v, pi, d)
        if melhor:
            break
    return melhor[0] if melhor else None


def tokens(doc):
    out = []
    for pg in doc['pags']:
        for w in pg['pal']:
            out.append(w)
    return out


# ----------------------------------------------------------------------------------------------
TITULOS = [
    ('Laudo de verificação', r'LAUDO TECNICO'),
    ('Certificado', r'CERTIFICADO DE (CALIBRACAO|VERIFICACAO)'),
    ('Relatório', r'RELATORIO( DA)? BALANCA|RELATORIO DE VERIFICACAO|RELATORIO\s*/\s*OS|RELATORIO:'),
]


def classificar(doc):
    rel = doc['rel']
    U = sem_acento(doc['texto']).upper()
    nome = sem_acento(os.path.basename(rel)).upper()
    if any(p in rel for p in NAO_CERTIFICADO_PASTA) or 'ANUIDADE' in nome:
        return None, 'não é certificado de ativo da EMPRESAX (inspeção mensal, documento do fornecedor ou anuidade)'
    if 'RELATORIO DE AFERICAO' in U or 'RELATORIO DE INSPECAO' in U:
        return None, 'relatório de aferição/inspeção mensal, não é calibração'
    p1 = sem_acento('\n'.join(w[4] for w in doc['pags'][0]['pal'])).upper() if doc['pags'] else U
    alvo = p1 if len(p1) > 30 else U
    for nomes, rx in TITULOS:
        if re.search(rx, alvo):
            # relatorio integrador que cita "certificado" no corpo continua relatorio
            if nomes == 'Certificado' and re.search(TITULOS[2][1], alvo):
                return 'Relatório', ''
            return nomes, ''
    for nomes, rx in TITULOS:
        if re.search(rx, U):
            return nomes, ''
    if 'LAUDO' in nome: return 'Laudo de verificação', ''
    if 'RELATORIO' in nome: return 'Relatório', ''
    if 'CERTIFICADO' in nome or re.search(r'\bCAL\b', nome): return 'Certificado', ''
    return '', 'tipo de documento não reconhecido'


def num_do_nome(nome):
    n = sem_acento(nome).upper()
    m = re.search(r'\bP\s*(\d{2})\s*[-/]?\s*(\d{3,6})\s*-\s*(\d)\b', n)
    if m: return 'P%s/%s-%s' % m.groups()
    m = re.search(r'\bISO\s*-\s*(\d{3})\s*[_\-/]\s*(20\d{2})', n)
    if m: return 'ISO-%s/%s' % m.groups()
    m = re.search(r'LAUDO\s*(\d{3})\s*[_\-/]\s*(20\d{2})', n)
    if m: return '%s/%s' % m.groups()
    m = re.search(r'\b(?:RS|OS)\s*-?\s*(\d{6,8})\b', n)
    if m: return m.group(1)
    m = re.search(r'(?<![\d/])(\d{2,3})\s*[_\-]\s*(20\d{2})(?!\d)', n)
    if m: return '%03d/%s' % (int(m.group(1)), m.group(2))
    m = re.search(r'(?<![\d-])(\d{2,3})\s*-\s*(\d{4})\b', n)
    if m and m.group(2).startswith('20'): return '%03d/%s' % (int(m.group(1)), m.group(2))
    m = re.search(r'\b(4\d{5})\b', n)
    if m: return m.group(1)
    m = re.search(r'\b(\d{2})\s*_\s*(20\d{2})\b', n)
    if m: return '%s/%s' % m.groups()
    return ''


def norm_num(s):
    s = sem_acento(s).upper().replace(' ', '')
    m = re.fullmatch(r'P(\d{2})/?(\d{3,6})-(\d)', s)
    if m: return 'P%s/%s-%s' % m.groups()
    m = re.fullmatch(r'(ISO-)?(\d{2,3})/(20\d{2})', s)
    if m: return '%s%03d/%s' % (m.group(1) or '', int(m.group(2)), m.group(3))
    return s


def extrair_numero(doc, tipo):
    U = sem_acento(ocr_digitos(doc['texto'])).upper()
    m = re.search(r'N[O0º°]\.?\s*P\s*(\d{2})\s*/\s*(\d{3,6})\s*-\s*(\d)', U)
    if m: return 'P%s/%s-%s' % m.groups()
    m = re.search(r'CERTIFICADO DE CALIBRACAO DE BALANCA\s*N[O0º°]?\s*(\d{5,7})', U)
    if m: return m.group(1)
    fnum = lambda t: [norm_num(x) for x in re.findall(r'(?<![\w/])((?:ISO-)?\d{2,3}/20\d{2})(?![\w/])', sem_acento(t).upper())]
    if tipo == 'Laudo de verificação':
        v = valor_perto_do_rotulo(doc, r'LAUDO N[º°O]?\.?', fnum)
        if v: return v
    if tipo == 'Certificado':
        v = valor_perto_do_rotulo(doc, r'CERTIFICADO N[º°O]?\.?', fnum)
        if v: return v
    if tipo == 'Relatório':
        m = re.search(r'RELATORIO\s*(?:/\s*OS|:|N[º°O])\s*:?\s*(\d{5,8})', U)
        if m: return m.group(1)
        v = valor_perto_do_rotulo(doc, r'RELATORIO\s*/\s*OS|RELATORIO:?', lambda t: re.findall(r'^(\d{5,8})$', t.strip()))
        if v: return v
    return ''


def extrair_data(doc, tipo):
    # datas de versao do formulario ("TO-688 vigência 03.01.2023") nao sao data de calibracao
    excl = set()
    for m in re.finditer(r'vig[eê]ncia\s*:?\s*([\d./\-]{8,10})', ocr_digitos(doc['texto']), re.I):
        excl |= set(parse_datas(m.group(1)))
    f = lambda t: [d for d in parse_datas(t) if d not in excl]
    regras = []
    if tipo == 'Laudo de verificação':
        regras = [(r'DATA DA VERIFICACAO', 'verificação')]
    elif tipo == 'Relatório':
        regras = [(r'DATA DA (CALIBRACAO|VERIFICACAO)', 'calibração'), (r'DATA', 'relatório')]
    else:
        regras = [(r'DATA (DA|DE) CALIBRACAO', 'calibração'), (r'DATA DA VERIFICACAO', 'verificação')]
    for rot, qual in regras:
        v = valor_perto_do_rotulo(doc, rot, f, limite=200 if qual != 'relatório' else 120, inteira=(qual == 'relatório'))
        if v:
            return v, qual
    v = valor_perto_do_rotulo(doc, r'DATA DE EMISSAO', f)
    if v:
        return v, 'emissão'
    return None, ''


# ----------------------------------------------------------------------------------------------
RE_TAG = re.compile(r'(?<![A-Z0-9])((?:WT-)?\d{2,4}[A-Z]?-(?:BL|MF|TP|S\d|P\d)-[A-Z0-9]{1,4}[A-Z]?|WT-\d{2,3}[A-Z]?-\d{3})(?![A-Z0-9])')


def tags_no_texto(t):
    t = sem_acento(t).upper().replace('–', '-').replace('—', '-')
    t = re.sub(r'\s*-\s*', '-', t)
    # OCR: "Z05-BL-OOI" -> "Z05-BL-001"
    t = re.sub(r'(?<=-)([0-9OIL]{3})(?![A-Z0-9])', lambda m: m.group(1).replace('O', '0').replace('I', '1').replace('L', '1'), t)
    return RE_TAG.findall(t)


def identificar_balanca(doc, cad, area_pasta):
    nome = os.path.basename(doc['rel'])
    linhas = [l for l in doc['texto'].split('\n') if not re.search(r'CERT\.?\s*:|VENC\.?|PESOS?-\d|PESOS DO CLIENTE', sem_acento(l).upper())]
    txt = '\n'.join(linhas)
    tn = Counter(chave_tag(x) for x in tags_no_texto(nome))
    tt = Counter(chave_tag(x) for x in tags_no_texto(txt))
    U = alnum(txt)
    toks_txt = {alnum(w[4]) for w in tokens(doc)}
    codn = {alnum(m) for m in re.findall(r'(?<![A-Z0-9])([A-C]\s*-?\s*\d{1,2}(?:\s*-?\s*A)?|MO\s*-?\s*\d{2})(?![0-9])', sem_acento(nome).upper())}
    codt = {alnum(m) for m in re.findall(r'BALAN[CÇ]A\s*:?\s*([A-C]\s*-?\s*\d{1,2}A?)\b', sem_acento(txt).upper())}
    series_rot = set()
    for m in re.finditer(r'SERIE\s*:?\s*([A-Z0-9/\-]{2,15})', sem_acento(txt).upper()):
        series_rot.add(alnum(m.group(1)))
    pontos = []
    for b in cad.balancas:
        s, ev = 0, []
        ks = {b['k']} | ({b['k2']} if b['k2'] else set())
        for c, k in APELIDOS_BALANCA.items():
            if chave_tag(k) == b['k']:
                if c in codn: s += 3; ev.append('nome')
        if any(k in tn for k in ks): s += 3; ev.append('nome')
        if any(k in tt for k in ks): s += 4; ev.append('texto')
        if b['serie'] and alnum(b['serie']) in toks_txt and (len(alnum(b['serie'])) >= 4 or alnum(b['serie']) in series_rot):
            s += 2; ev.append('série')
        if any(TAG_IMPRESSA_DIVERGENTE.get(k) == b['asset'] for k in tt) and b['area'] == area_pasta:
            s += 4; ev.append('P10')
        if b['cod'] & (codn | codt): s += 1; ev.append('código')
        if b['asset'] and alnum(b['asset']) in U: s += 4; ev.append('asset')
        if s == 0:
            continue
        if b['area'] == area_pasta: s += 0.5
        if not b['desativado']: s += 0.2
        pontos.append((s, b, ev))
    pontos.sort(key=lambda x: -x[0])
    nao_cad = sorted({x for x in tags_no_texto(txt) if '-BL-' in x or '-MF-' in x} - {x for x in tags_no_texto(txt) if any(chave_tag(x) in (b['k'], b['k2']) for b in cad.balancas)})
    if not pontos:
        return None, [], nao_cad
    top = pontos[0]
    empate = [p for p in pontos[1:] if p[0] >= top[0] - 0.4 and p[1]['k'] != top[1]['k']]
    return top, empate, nao_cad


def identificar_pesos(doc, cad, area_pasta):
    nome = sem_acento(os.path.basename(doc['rel'])).upper()
    ws = tokens(doc)
    toks = Counter()
    for w in ws:
        for t in re.split(r'\s+', w[4]):
            n = norm_marc(t)
            if n: toks[n] += 1
    toks_k = {alnum(t) for t in toks}
    # prefixo de marcacao impresso junto ("PP002-P/01-01"): desempata pesos de mesma TAG em grupos diferentes
    prefixos = defaultdict(set)
    for w in ws:
        m = re.match(r'^(PP00\d)-?(.+)$', sem_acento(w[4]).upper().strip('.,;:'))
        if m:
            prefixos[norm_marc(m.group(2))].add(m.group(1))
    # janelas para TAGs com espaco: "Z06-BL-001 (1)"
    texto = sem_acento(doc['texto']).upper()
    achados = defaultdict(list)
    for p in cad.pesos:
        ok = False
        if '(' in p['tag']:
            base, idx = re.match(r'(.*?)\s*(\(\d+\))', p['tag']).groups()
            if alnum(base) in toks_k:
                ok = 'parcial' if idx not in texto else True
        elif len(p['k']) <= 1:
            # TAG de uma letra (ABC): precisa da MARCACAO na mesma linha
            for pg in doc['pags']:
                for ln in linhas_da_pagina(pg):
                    pal = [norm_marc(w[4]) for w in ln['pal']]
                    if p['n'] in pal and p['marcacao'] and any(norm_marc(p['marcacao']) == x for x in pal):
                        ok = True
        else:
            if p['n'] in toks or (len(p['k']) >= 6 and p['k'] in toks_k):
                ok = True
                pref = prefixos.get(p['n'])
                mp = re.match(r'^(PP00\d)', sem_acento(p['marcacao'] or p['tag']).upper().replace(' ', ''))
                if pref and mp and mp.group(1) not in pref:
                    ok = False
        if ok:
            achados[p['area']].append((p, ok))
    # TAG do nome do arquivo (pesos individuais, ex. LINGOTAMENTO)
    tags_nome = {alnum(x) for x in re.findall(r'\d{3}-[A-Z]\d-\d{3}', nome)}
    if not achados:
        return None, [], [], tags_nome
    todos = [(p, ok) for a in achados for p, ok in achados[a]]
    if tags_nome:
        so_nome = [(p, ok) for p, ok in todos if p['k'] in tags_nome]
        if so_nome:
            todos = so_nome
    # grupos = conjunto de pesos de uma balanca (Parent/OBSERVACOES) por area; o certificado cobre grupos inteiros
    gkey = lambda p: (p['area'], ('DESAT:' if p['desativado'] else '') + (p['grupo'] or p['parent'] or p['tag']))
    tam = Counter(gkey(p) for p in cad.pesos)
    cnt = Counter(gkey(p) for p, _ in todos)
    razao = {g: cnt[g] / tam[g] for g in cnt}
    bons = {g for g in cnt if (cnt[g] >= 3 and razao[g] >= 0.4) or razao[g] >= 0.75}
    if not bons:
        bons = {max(cnt, key=lambda g: (cnt[g], g[0] == area_pasta))}
    # cada marcacao do documento fica com um so peso: o do grupo com maior cobertura (empate: pasta de origem, ativo)
    por_marc = defaultdict(list)
    for p, ok in todos:
        if gkey(p) in bons:
            por_marc[p['n']].append((p, ok))
    lista = []
    for n, ps in por_marc.items():
        ps.sort(key=lambda x: (not x[0]['desativado'], razao[gkey(x[0])], x[0]['area'] == area_pasta), reverse=True)
        g0 = gkey(ps[0][0])
        lista += [x for x in ps if gkey(x[0]) == g0]
    area = Counter(p['area'] for p, _ in lista).most_common(1)[0][0]
    # marcacoes com o mesmo formato das do cadastro da(s) area(s) que nao casaram
    areas = {p['area'] for p, _ in lista}
    formas = {forma(p['tag']) for p in cad.pesos if p['area'] in areas and '(' not in p['tag'] and len(p['k']) > 2}
    casadas = {p['n'] for p, _ in lista}
    codigos = {c for b in cad.balancas for c in b['cod']}
    loc = ' '.join(re.findall(r'Localiza[çc][ãa]o:?\s*([^\n]{3,60})', doc['texto']))
    fora = sorted({t for t in toks if forma(t) in formas and t not in casadas and not re.fullmatch(r'\d+', t)
                   and alnum(t) not in codigos and t not in [norm_marc(x) for x in loc.split()]
                   and not re.match(r'^(O/|FOR|TO-|0\d{3}/|BR\d|IT-|BL\d|CAL-)', t)})
    fora = [t for t in fora if alnum(t) not in {p['k'] for p in cad.pesos if p['area'] in areas}
            and alnum(t) not in {alnum(b['tag']) for b in cad.balancas}]
    return area, lista, fora, tags_nome


# ----------------------------------------------------------------------------------------------
def ano_da_pasta(partes):
    for p in partes[1:]:
        m = re.search(r'(20\d{2})', p)
        if m:
            return int(m.group(1))
    return None


def tipo_da_pasta(partes):
    for p in partes[1:-1]:
        if 'PESO' in sem_acento(p).upper():
            return 'PESOS-PADRÃO'
    return 'BALANÇAS'


def processar(docs, cad, destino_pastas):
    linhas = []
    for d in docs:
        partes = d['rel'].replace('/', '\\').split('\\')
        pasta_area = partes[0]
        area_pasta = MAPA_AREA.get(pasta_area, pasta_area)
        tipo = tipo_da_pasta(partes)
        ano = ano_da_pasta(partes)
        conf, obs = [], []
        nivel = 3  # 3 alta, 2 media, 1 baixa
        def rebaixa(n, motivo):
            nonlocal nivel
            nivel = min(nivel, n)
            if motivo and motivo not in conf: conf.append(motivo)
        tipodoc, motivo_tipo = classificar(doc=d)
        if d['ocr']:
            rebaixa(2, 'digitalizado (lido por OCR)')
            if d.get('chars_ocr', 0) < 50:
                rebaixa(1, 'digitalizado sem texto legível no OCR')
        if d.get('erro'):
            rebaixa(1, 'PDF não abriu: ' + d['erro'][:60])
        if tipodoc is None:
            rebaixa(1, motivo_tipo)
            tipodoc = ''
        elif motivo_tipo:
            rebaixa(2, motivo_tipo)
        # numero
        num_txt = extrair_numero(d, tipodoc) if tipodoc else ''
        num_nome = num_do_nome(os.path.basename(d['rel']))
        numero = num_txt or num_nome
        if not num_txt and num_nome and tipodoc:
            rebaixa(2, 'nº só pelo nome do arquivo')
        if num_txt and num_nome and norm_num(num_txt) != norm_num(num_nome) and alnum(num_nome) not in alnum(num_txt) \
                and not (tipodoc == 'Relatório'):
            rebaixa(2, 'nº do PDF (%s) diferente do nome do arquivo (%s)' % (num_txt, num_nome))
        if not numero and tipodoc:
            rebaixa(1, 'nº não encontrado')
        # data
        data, qual = (extrair_data(d, tipodoc) if tipodoc else (None, ''))
        if data is None and tipodoc:
            excl = set()
            for mm in re.finditer(r'vig[eê]ncia\s*:?\s*([\d./\-]{8,10})', ocr_digitos(d['texto']), re.I):
                excl |= set(parse_datas(mm.group(1)))
            datas = Counter(x for x in parse_datas(d['texto']) if x not in excl)
            m = re.search(r'(\d{2})[_.\-]?(\d{2})[_.\-]?(20\d{2})(?!\d)', os.path.basename(d['rel']))
            if m:
                try: datas[dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))] += 5
                except ValueError: pass
            if datas:
                data = datas.most_common(1)[0][0]
                rebaixa(1, 'data ambígua (sem rótulo; data mais frequente)')
            else:
                rebaixa(1, 'data não encontrada')
        elif qual == 'emissão':
            rebaixa(2, 'data de calibração não achada; usada a data de emissão')
        elif qual == 'relatório':
            obs.append('Data do relatório (o documento não separa a data da calibração).')
        if data and ano and abs(data.year - ano) > 0 and not (data.year == ano - 1 and data.month == 12):
            rebaixa(2, 'data (%s) fora do ano da pasta de origem (%s)' % (data.strftime('%d/%m/%Y'), ano))
        # ativos
        tags, area_cad, so_desat = [], '', False
        if tipodoc:
            if tipo == 'BALANÇAS':
                top, empate, nao_cad = identificar_balanca(d, cad, area_pasta)
                if top is None:
                    rebaixa(1, 'TAG não achada no cadastro')
                else:
                    s, b, ev = top
                    area_cad = b['area']
                    if empate:
                        rebaixa(1, 'TAG ambígua: ' + ', '.join(x[1]['tag'] for x in empate[:3]))
                    if 'texto' not in ev and 'asset' not in ev and 'P10' not in ev:
                        if 'nome' in ev and ('série' in ev or 'código' in ev):
                            pass
                        elif 'nome' in ev:
                            rebaixa(2, 'TAG só pelo nome do arquivo')
                        else:
                            rebaixa(2, 'balança identificada só por %s' % '/'.join(ev))
                    if b['asset']:
                        tags = [b['asset']]
                    else:
                        tags = []
                        obs.append('Balança %s sem Asset Number no cadastro.' % b['tag'])
                    if b['desativado']:
                        so_desat = True
                        rebaixa(2, 'ativo desativado no cadastro (%s)' % b['tag'])
                        obs.append('Balança desativada: %s (%s).' % (b['tag'], b['area']))
                    elif not b['manut']:
                        obs.append('Balança com Manutenível = 0 (fora do BI): %s.' % b['tag'])
                    for x in nao_cad:
                        k = chave_tag(x)
                        if k in TAG_IMPRESSA_DIVERGENTE and TAG_IMPRESSA_DIVERGENTE[k] == b['asset']:
                            obs.append('TAG impressa %s diverge do cadastro (decisão P10: vale %s); associada pela série/código.' % (x, b['tag']))
                        elif k != b['k'] and k != b['k2']:
                            obs.append('TAG impressa fora do cadastro: %s.' % x)
            else:
                area, lista, fora, tags_nome = identificar_pesos(d, cad, area_pasta)
                if not lista:
                    rebaixa(1, 'marcação dos pesos não achada no cadastro')
                else:
                    area_cad = area
                    ativos = [p for p, ok in lista if not p['desativado']]
                    desat = [p for p, ok in lista if p['desativado']]
                    tags = [p['asset'] for p in ativos if p['asset']]
                    sem_asset = [p['tag'] for p in ativos if not p['asset']]
                    if sem_asset:
                        obs.append('Sem Asset Number no cadastro: ' + '; '.join(sem_asset) + '.')
                        rebaixa(2, 'peso sem Asset Number no cadastro')
                    if desat:
                        so_desat = not ativos
                        rebaixa(2, 'peso(s) desativado(s) no cadastro')
                        obs.append('Desativados (sem Asset Number): ' + '; '.join(p['tag'] for p in desat) + '.')
                    if any(ok == 'parcial' for p, ok in lista):
                        rebaixa(2, 'pesos do grupo deduzidos pela TAG da balança (índices não lidos)')
                    if fora:
                        rebaixa(2, 'marcação fora do cadastro: ' + ', '.join(fora[:6]))
                    if tags_nome and not any(p['k'] in tags_nome for p, _ in lista):
                        rebaixa(2, 'TAG do nome do arquivo não aparece no PDF')
                    manut0 = [p['tag'] for p in ativos if not p['manut']]
                    if manut0:
                        obs.append('Manutenível = 0 (fora do BI): ' + '; '.join(manut0) + '.')
                    grupos = Counter((p['grupo'] or p['parent'] or '-') for p in ativos)
                    tot = Counter((p['grupo'] or p['parent'] or '-') for p in cad.pesos if p['area'] == area and not p['desativado'])
                    if grupos:
                        obs.append('Pesos: ' + '; '.join('%s %d/%d' % (g, n, tot[g]) for g, n in grupos.most_common()) + '.')
                    loc = re.findall(r'Localiza[çc][ãa]o:?\s*([^\n]{3,60})', d['texto'])
                    if loc:
                        obs.append('Localização impressa: %s' % loc[0].strip().rstrip('.') + '.')
        if not area_cad:
            area_cad = area_pasta
        # ano / destino
        ano_dest = data.year if data else ano
        arquivo = os.path.basename(d['rel'])
        if re.search(r' - (MC|NC)\.pdf$', arquivo, re.I):
            obs.append('Sufixo %s no nome do arquivo (confirmar o significado).' % re.search(r' - (MC|NC)\.pdf$', arquivo, re.I).group(1).upper())
        linhas.append(dict(Arquivo=arquivo, ArquivoOrigem=arquivo, CaminhoOrigem=d['rel'].replace('\\', '/'), Origem=os.path.normpath(d['abs']), md5=d['md5'],
                           AreaCadastro=area_cad, Tipo=tipo, Ano=ano_dest or '', TAGs='; '.join(dict.fromkeys(tags)),
                           DataCalibracao=data.strftime('%d/%m/%Y') if data else '', NumeroCertificado=numero,
                           TipoDocumento=tipodoc, soDesat=so_desat, ObsLista=obs, nivel=nivel, ConferirLista=conf, ocr=d['ocr'], ehcert=bool(tipodoc)))
    return linhas


# ----------------------------------------------------------------------------------------------
def pos_processar(linhas, destino, destino_hash):
    # duplicatas por hash
    por_hash = defaultdict(list)
    for l in linhas:
        por_hash[l['md5']].append(l)
    for h, ls in por_hash.items():
        if len(ls) > 1:
            ls.sort(key=lambda l: chave_ordem(l['CaminhoOrigem']))
            for l in ls[1:]:
                l['dup'] = ls[0]['CaminhoOrigem']
                l['nivel'] = min(l['nivel'], 1)
                l['ConferirLista'].append('duplicata (mesmo MD5) de ' + ls[0]['CaminhoOrigem'])
    # mesmo numero em arquivos diferentes
    por_num = defaultdict(list)
    for l in linhas:
        if l['NumeroCertificado'] and l['ehcert'] and 'dup' not in l:
            por_num[norm_num(l['NumeroCertificado'])].append(l)
    for n, ls in por_num.items():
        if len(ls) > 1 and all(l['TipoDocumento'] == 'Relatório' for l in ls) and len({l['TAGs'] for l in ls}) == len(ls):
            for l in ls:
                outros = [os.path.basename(x['CaminhoOrigem']) for x in ls if x is not l]
                l['ObsLista'].append('Mesma OS/relatório %s cobre também: %s.' % (n, '; '.join(outros)))
            continue
        if len(ls) > 1:
            for l in ls:
                outros = [x['CaminhoOrigem'] for x in ls if x is not l]
                l['nivel'] = min(l['nivel'], 2)
                l['ConferirLista'].append('nº %s repetido em: %s' % (n, '; '.join(outros)))
    # pasta de destino (nomes das pastas que ja existem no destino)
    existentes = {}
    if destino and os.path.isdir(destino):
        for a in os.listdir(destino):
            if os.path.isdir(os.path.join(destino, a)):
                existentes[sem_acento(a).upper()] = a
    for l in linhas:
        area = existentes.get(sem_acento(l['AreaCadastro']).upper(), l['AreaCadastro'])
        l['AreaPasta'] = area
        l['AreaNova'] = bool(existentes) and sem_acento(area).upper() not in existentes
        l['PastaDestino'] = 'Certificados/%s/%s/%s' % (area, l['Tipo'], l['Ano'] or 'SEM ANO')
    # colisao de nomes no mesmo destino
    por_dest = defaultdict(list)
    for l in linhas:
        if 'dup' not in l:
            por_dest[(l['PastaDestino'], l['Arquivo'].casefold())].append(l)
    for k, ls in por_dest.items():
        if len(ls) > 1:
            for l in ls:
                suf = re.sub(r'[^\w\-]+', '-', l['NumeroCertificado'] or l['md5'][:6]).strip('-')
                base, ext = os.path.splitext(l['Arquivo'])
                l['Arquivo'] = '%s - %s%s' % (base, suf, ext)
                l['ObsLista'].append('Renomeado no destino (havia outro arquivo com o mesmo nome na pasta): era "%s".' % l['ArquivoOrigem'])
    # ja no destino
    for l in linhas:
        ondes = destino_hash.get(l['md5'], [])
        l['JaNoDestino'] = 'Sim' if ondes else 'Não'
        l['DestinoAbs'] = os.path.join(destino, *l['PastaDestino'].split('/')[1:], l['Arquivo']) if destino else ''
        if ondes:
            alvo = os.path.normcase(os.path.normpath(l['DestinoAbs']))
            if not any(os.path.normcase(os.path.normpath(o)) == alvo for o in ondes):
                rel = os.path.relpath(ondes[0], destino).replace('\\', '/')
                l['ObsLista'].append('Já está no destino em Certificados/%s.' % rel)
                l['DestinoAbs'] = ondes[0]
                l['PastaDestino'] = 'Certificados/' + os.path.dirname(rel)
                l['Arquivo'] = os.path.basename(rel)
        elif os.path.exists(l['DestinoAbs']):
            l['nivel'] = min(l['nivel'], 1)
            l['ConferirLista'].append('já existe outro arquivo com este nome no destino (conteúdo diferente)')
    for l in linhas:
        l['Confianca'] = {3: 'alta', 2: 'média', 1: 'baixa'}[l['nivel']]
        l['Conferir'] = '' if l['nivel'] == 3 else '; '.join(l['ConferirLista'])
        l['Observacao'] = ' '.join(l['ObsLista'])
    # Vai para o destino so o documento MAIS RECENTE (maior DataCalibracao) de cada ativo do cadastro
    # (balanca ou peso, pelo Asset Number). Um arquivo vai se for o mais recente de pelo menos um ativo.
    def data_de(l):
        try: return dt.datetime.strptime(l['DataCalibracao'], '%d/%m/%Y').date()
        except ValueError: return dt.date(1900, 1, 1)
    por_ativo = defaultdict(list)
    for l in linhas:
        if l['ehcert'] and 'dup' not in l:
            for t in [t.strip() for t in l['TAGs'].split(';') if t.strip()]:
                por_ativo[t].append(l)
    for l in linhas:
        l['maisRecenteDe'] = []
    for t, ls in por_ativo.items():
        ls.sort(key=lambda l: (data_de(l), l['JaNoDestino'] == 'Sim', l['nivel']), reverse=True)
        ls[0]['maisRecenteDe'].append(t)
    for l in linhas:
        ntags = len([t for t in l['TAGs'].split(';') if t.strip()])
        if l['maisRecenteDe'] and len(l['maisRecenteDe']) < ntags:
            l['ObsLista'].append('Mais recente só para %d de %d ativos (os demais têm documento mais novo).' % (len(l['maisRecenteDe']), ntags))
            l['Observacao'] = ' '.join(l['ObsLista'])
        if l['maisRecenteDe']:
            if l['JaNoDestino'] == 'Sim':
                l['Acao'] = 'ja-existe'
            elif l['nivel'] == 1:
                l['Acao'] = 'conferir'
            else:
                l['Acao'] = 'copiar'
        elif l['ehcert'] and not l['TAGs'] and 'dup' not in l and l['soDesat']:
            l['Acao'] = 'historico-nao-copiar'   # so ativos desativados (fora do cadastro vigente, P5)
            l['ObsLista'].append('Só ativos desativados: não vai para a biblioteca (P5).')
            l['Observacao'] = ' '.join(l['ObsLista'])
        elif l['ehcert'] and not l['TAGs'] and 'dup' not in l:
            l['Acao'] = 'conferir'          # certificado sem ativo identificado: decidir a mao
        else:
            l['Acao'] = 'historico-nao-copiar'
            if l['JaNoDestino'] == 'Sim':
                l['ObsLista'].append('Já está no destino, mas não é o mais recente de nenhum ativo.')
                l['Observacao'] = ' '.join(l['ObsLista'])
    linhas.sort(key=lambda l: (chave_ordem(l['PastaDestino']), chave_ordem(l['Arquivo'])))
    return linhas


# ----------------------------------------------------------------------------------------------
# xlsx com a biblioteca padrao
def _col(i):
    s = ''
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def _cel(ref, v, st):
    a = ' s="%d"' % st if st else ''
    if v is None or v == '':
        return '<c r="%s"%s/>' % (ref, a)
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return '<c r="%s"%s><v>%s</v></c>' % (ref, a, v)
    t = escape(str(v)).replace('\n', '&#10;')
    return '<c r="%s" t="inlineStr"%s><is><t xml:space="preserve">%s</t></is></c>' % (ref, a, t)


def gravar_xlsx(caminho, abas):
    """abas: lista de (nome, linhas, larguras, opcoes{filtro, congelar, quebra:[cols], negrito:[linhas], cabecalho})"""
    z = zipfile.ZipFile(caminho, 'w', zipfile.ZIP_DEFLATED)
    n = len(abas)
    z.writestr('[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>' + ''.join('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' % (i + 1) for i in range(n)) + '</Types>')
    z.writestr('_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    z.writestr('xl/_rels/workbook.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet%d.xml"/>' % (i + 1, i + 1) for i in range(n)) + '<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>' % (n + 1))
    dn = ''.join('<definedName name="_xlnm._FilterDatabase" localSheetId="%d" hidden="1">\'%s\'!$A$1:$%s$%d</definedName>' % (i, escape(a[0]), _col(len(a[1][0]) - 1), len(a[1])) for i, a in enumerate(abas) if a[3].get('filtro'))
    z.writestr('xl/workbook.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>' + ''.join('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (escape(a[0]), i + 1, i + 1) for i, a in enumerate(abas)) + '</sheets>' + ('<definedNames>%s</definedNames>' % dn if dn else '') + '</workbook>')
    z.writestr('xl/styles.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="2"><font><sz val="10"/><name val="Arial"/></font><font><b/><sz val="10"/><name val="Arial"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FFE6EFF8"/><bgColor indexed="64"/></patternFill></fill></fills><borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="4"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top"/></xf><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
    for i, (nome, linhas, larg, op) in enumerate(abas):
        x = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">']
        if op.get('congelar'):
            x.append('<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>')
        if larg:
            x.append('<cols>' + ''.join('<col min="%d" max="%d" width="%s" customWidth="1"/>' % (j + 1, j + 1, w) for j, w in enumerate(larg)) + '</cols>')
        x.append('<sheetData>')
        quebra = set(op.get('quebra', []))
        neg = set(op.get('negrito', []))
        for r, linha in enumerate(linhas):
            x.append('<row r="%d">' % (r + 1))
            for j, v in enumerate(linha):
                st = 1 if (op.get('cabecalho', True) and r == 0) else (3 if r in neg else (2 if j in quebra else 0))
                x.append(_cel('%s%d' % (_col(j), r + 1), v, st))
            x.append('</row>')
        x.append('</sheetData>')
        if op.get('filtro'):
            x.append('<autoFilter ref="A1:%s%d"/>' % (_col(len(linhas[0]) - 1), len(linhas)))
        x.append('</worksheet>')
        z.writestr('xl/worksheets/sheet%d.xml' % (i + 1), ''.join(x))
    z.close()


# ----------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('origem')
    ap.add_argument('--cadastro', default=os.path.normpath(os.path.join(AQUI, '..', '..', 'CONTROLE AUXILIAR DE PLANEJAMENTO.xlsx')))
    ap.add_argument('--destino', default=os.path.join(os.path.expanduser('~'), 'OneDrive - EmpresaX Corporation', 'Shortcuts',
                                                       'PC&S TECH - 02. Planejamento', 'Ações de melhoria  planejamento',
                                                       'Calibração de balança', 'Certificados'))
    ap.add_argument('--saida', default=AQUI)
    ap.add_argument('--sem-ocr', action='store_true')
    ap.add_argument('--refazer', action='store_true')
    a = ap.parse_args()

    cad = Cadastro(a.cadastro)
    docs = ler_pdfs(a.origem, os.path.join(a.saida, '_cache', 'leitura.json'), ocr=not a.sem_ocr, refazer=a.refazer)
    destino_hash = defaultdict(list)
    if os.path.isdir(a.destino):
        for dp, ds, fs in os.walk(a.destino):
            for fn in fs:
                if fn.lower().endswith('.pdf'):
                    p = os.path.join(dp, fn)
                    destino_hash[hashlib.md5(open(p, 'rb').read()).hexdigest()].append(p)
    else:
        print('Aviso: pasta de destino não encontrada; JaNoDestino = Não em tudo.')
    linhas = pos_processar(processar(docs, cad, None), a.destino if os.path.isdir(a.destino) else '', destino_hash)

    # ---------------- aba principal
    cab = ['Arquivo', 'CaminhoOrigem', 'AreaCadastro', 'Tipo', 'Ano', 'PastaDestino', 'TAGs', 'DataCalibracao', 'NumeroCertificado',
           'TipoDocumento', 'Observacao', 'Confianca', 'Conferir', 'JaNoDestino', 'Acao']
    tab = [cab] + [[l['Arquivo'], l['CaminhoOrigem'], l['AreaCadastro'], l['Tipo'], l['Ano'], l['PastaDestino'], l['TAGs'],
                    l['DataCalibracao'], l['NumeroCertificado'], l['TipoDocumento'], l['Observacao'], l['Confianca'], l['Conferir'],
                    l['JaNoDestino'], l['Acao']] for l in linhas]
    vao = [l for l in linhas if l['Acao'] in ('copiar', 'ja-existe')]
    # A-E = as 5 colunas do SharePoint (copiar so estas); F-G = referencia para saber a pasta e a linha (nao colar)
    colar = [['TAGs', 'DataCalibracao', 'NumeroCertificado', 'TipoDocumento', 'Observacao', 'Pasta (referência, não colar)', 'Arquivo (referência, não colar)']] + \
            [[l['TAGs'], l['DataCalibracao'], l['NumeroCertificado'], l['TipoDocumento'], l['Observacao'], l['PastaDestino'], l['Arquivo']] for l in vao]

    # ---------------- resumo
    res, neg = [['Resumo', '', '', '', '']], []
    def sec(t):
        res.append(['', '', '', '', '']); res.append([t, '', '', '', '']); neg.append(len(res) - 1)
    n = len(linhas)
    alta = sum(1 for l in linhas if l['Confianca'] == 'alta')
    res.append(['PDFs lidos', n, '', '', ''])
    res.append(['Confiança alta', alta, '%.1f %%' % (100.0 * alta / n if n else 0), '', ''])
    res.append(['Confiança média', sum(1 for l in linhas if l['Confianca'] == 'média'), '', '', ''])
    res.append(['Confiança baixa', sum(1 for l in linhas if l['Confianca'] == 'baixa'), '', '', ''])
    res.append(['Digitalizados (OCR)', sum(1 for l in linhas if l['ocr']), '', '', ''])
    res.append(['Já no destino (MD5)', sum(1 for l in linhas if l['JaNoDestino'] == 'Sim'), '', '', ''])
    res.append(['Data de referência', HOJE.strftime('%d/%m/%Y'), '', '', ''])
    for ac in ('copiar', 'ja-existe', 'conferir', 'historico-nao-copiar'):
        res.append(['Ação = ' + ac, sum(1 for l in linhas if l['Acao'] == ac), '', '', ''])
    sec('Vão para o destino por pasta (PastaDestino · copiar · já existe · conferir)')
    pp = defaultdict(Counter)
    for l in linhas:
        if l['Acao'] in ('copiar', 'ja-existe', 'conferir'):
            pp[l['PastaDestino']][l['Acao']] += 1
    for p, c in sorted(pp.items(), key=lambda kv: chave_ordem(kv[0])):
        res.append([p, c['copiar'], c['ja-existe'], c['conferir'], ''])
    sec('Por área e tipo (AreaCadastro · Tipo · PDFs · alta · média/baixa)')
    cnt = defaultdict(lambda: [0, 0, 0])
    for l in linhas:
        c = cnt[(l['AreaPasta'], l['Tipo'])]
        c[0] += 1; c[1] += l['Confianca'] == 'alta'; c[2] += l['Confianca'] != 'alta'
    for (ar, tp), c in sorted(cnt.items(), key=lambda kv: chave_ordem(kv[0][0] + kv[0][1])):
        res.append([ar, tp, c[0], c[1], c[2]])
    sec('Mapeamento pasta de origem -> ÁREA do cadastro (o ativo identificado prevalece)')
    usados = defaultdict(Counter)
    for l in linhas:
        usados[l['CaminhoOrigem'].split('/')[0]][l['AreaPasta']] += 1
    for k, c in sorted(usados.items(), key=lambda kv: chave_ordem(kv[0])):
        res.append([k, MAPA_AREA.get(k, k), '; '.join('%s %d' % kv for kv in c.most_common()), '', ''])
    novas = sorted({l['AreaPasta'] for l in linhas if l['AreaNova'] and l['Acao'] in ('copiar', 'conferir')}, key=chave_ordem)
    sec('Pastas de área que não existem no destino (só se algum arquivo dela for copiado ou conferido)')
    for ar in novas or ['(nenhuma)']:
        res.append([ar, sum(1 for l in linhas if l['AreaPasta'] == ar and l['Acao'] in ('copiar', 'conferir')), 'arquivo(s) copiar/conferir', '', ''])
    sec('Motivos para conferir (contagem)')
    mot = Counter()
    for l in linhas:
        if l['Confianca'] != 'alta':
            for m in l['ConferirLista']:
                mot[re.sub(r'(:| \(| [A-Z]{2,}[\d/].*).*$', '', m).strip()] += 1
    for m, c in mot.most_common():
        res.append([m, c, '', '', ''])
    sec('Lista do que conferir (Arquivo · Pasta de origem · Confiança · Motivo)')
    for l in linhas:
        if l['Confianca'] != 'alta':
            res.append([l['ArquivoOrigem'], os.path.dirname(l['CaminhoOrigem']), l['Confianca'], l['Conferir'], ''])
    sec('Duplicatas por hash MD5 (Arquivo · Original)')
    for l in linhas:
        if l.get('dup'):
            res.append([l['CaminhoOrigem'], l['dup'], '', '', ''])
    sec('Ativos manuteníveis do cadastro sem nenhum certificado (Área · Tipo · TAG · Asset Number)')
    com = set()
    for l in linhas:
        if l['ehcert']:
            com |= {t.strip() for t in l['TAGs'].split(';') if t.strip()}
    sb = [b for b in cad.balancas if b['manut'] and b['asset'] and b['asset'] not in com]
    sp = [p for p in cad.pesos if p['manut'] and not p['desativado'] and p['asset'] and p['asset'] not in com]
    res.append(['Balanças manuteníveis sem certificado', len(sb), 'de %d' % sum(1 for b in cad.balancas if b['manut'] and b['asset']), '', ''])
    res.append(['Pesos manuteníveis sem certificado', len(sp), 'de %d' % sum(1 for p in cad.pesos if p['manut'] and not p['desativado'] and p['asset']), '', ''])
    for b in sorted(sb, key=lambda b: chave_ordem(b['area'] + b['tag'])):
        res.append([b['area'], 'BALANÇAS', b['tag'] + (' (%s)' % b['local'] if b['local'] else ''), b['asset'], ''])
    grp = defaultdict(list)
    for p in sp:
        grp[(p['area'], p['grupo'] or p['parent'] or '-')].append(p)
    for (ar, g), ps in sorted(grp.items(), key=lambda kv: chave_ordem(kv[0][0] + kv[0][1])):
        res.append([ar, 'PESOS-PADRÃO', 'Grupo %s: %d pesos' % (g, len(ps)), '; '.join(p['tag'] for p in ps), ''])

    os.makedirs(a.saida, exist_ok=True)
    gravar_xlsx(os.path.join(a.saida, 'preenchimento-certificados.xlsx'), [
        ('Planilha', tab, [46, 60, 15, 14, 7, 42, 48, 13, 16, 20, 70, 10, 60, 11, 18], dict(filtro=True, congelar=True, quebra=[6, 10, 12])),
        ('Colar', colar, [48, 13, 16, 20, 70, 42, 46], dict(congelar=True)),
        ('Resumo', res, [60, 40, 40, 70, 10], dict(cabecalho=True, negrito=neg, quebra=[3])),
    ])
    json.dump([{k: v for k, v in l.items() if k not in ('ObsLista',)} for l in linhas],
              open(os.path.join(a.saida, '_cache', 'linhas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0, default=str)
    with open(os.path.join(a.saida, 'plano-copia.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['Origem', 'Destino', 'Acao'])
        for l in linhas:
            w.writerow([l['Origem'], l['DestinoAbs'], l['Acao']])
    print('PDFs: %d | alta %d (%.1f%%) | média %d | baixa %d | OCR %d | já no destino %d' % (
        n, alta, 100.0 * alta / n if n else 0, sum(1 for l in linhas if l['Confianca'] == 'média'),
        sum(1 for l in linhas if l['Confianca'] == 'baixa'), sum(1 for l in linhas if l['ocr']),
        sum(1 for l in linhas if l['JaNoDestino'] == 'Sim')))


if __name__ == '__main__':
    main()
