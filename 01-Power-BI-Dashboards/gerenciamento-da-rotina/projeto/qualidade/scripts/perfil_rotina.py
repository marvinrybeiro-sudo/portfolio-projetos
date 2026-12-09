"""Perfil de conteúdo das bases do Gerenciamento da Rotina (stdlib), guiado por qualidade/config.json ('fontes').

Uso:
    python -I qualidade/scripts/perfil_rotina.py              # imprime achados e métricas em JSON (stdout)
    python -I qualidade/scripts/perfil_rotina.py --snapshot   # também grava qualidade/snapshots/AAAA-MM-DD.json

Replica, por fonte, os passos M que importam para a perda de linhas:
  - cadastro dResponsavel decodificado do TMDL (Json + Deflate), com as exclusões por nome e o Text.Lower(Email) do M;
  - merges inner (CCFV por e-mail minúsculo, InovEmpresaX por Remetente SEM minúscula, PARE por ID texto);
  - relacionamentos (DDS, Inspeção, Justificativa) — sem perda de linha, mas a linha fica sem responsável.
Somente leitura: não altera bases nem o PBIP. Nomes de pessoas não são impressos (só e-mail/ID quando necessário).
"""
import base64
import datetime as dt
import hashlib
import json
import pathlib
import re
import sys
import unicodedata
import zlib
from collections import Counter, defaultdict

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import nucleo as n  # noqa: E402
from xlsx_lite import ler_xlsx  # noqa: E402
from xls_lite import ler_planilha  # noqa: E402

RAIZ = AQUI.parent.parent
NBSP = " "


# ----------------------------------------------------------------------------- utilidades
def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c))


def norm(t):
    return sem_acento(n.limpar(t)).casefold()


def ex(lista, k=10):
    lista = list(lista)
    return ", ".join(str(x) for x in lista[:k]) + (f" … (+{len(lista) - k})" if len(lista) > k else "")


def borda(v):
    return isinstance(v, str) and (v != v.strip() or NBSP in v)


def h(v):
    return hashlib.sha1(str(v).encode("utf-8")).hexdigest()[:10]


def texto_m(v):
    """Como o M converte a célula para texto (número inteiro sem .0)."""
    if v is None:
        return None
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def data_excel(v):
    """Data como o M tiparia: série do Excel, ISO, dd/mm/aaaa ou dd/mmm/aa (pt)."""
    if isinstance(v, str):
        m = re.fullmatch(r"\s*(\d{1,2})/([A-Za-zçÇ]{3})/(\d{2,4})\s*", v)
        if m:
            meses = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
            mm = m.group(2).lower()
            if mm in meses:
                a = int(m.group(3))
                a = a + 2000 if a < 100 else a
                try:
                    return dt.date(a, meses.index(mm) + 1, int(m.group(1)))
                except ValueError:
                    return None
        t = v.strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}([ T].*)?", t):
            try:
                return dt.date.fromisoformat(t[:10])
            except ValueError:
                return None
    return n.parse_data(v)


# ----------------------------------------------------------------------------- cadastro do modelo
def cadastro(cfg):
    pasta = RAIZ / cfg["modelo"]["tabelas"]
    txt = (pasta / cfg["modelo"]["cadastro"]).read_text(encoding="utf-8")
    b64 = re.search(r'Binary\.FromText\("([^"]+)"', txt).group(1)
    linhas = json.loads(zlib.decompress(base64.b64decode(b64), -15))
    cols = cfg["modelo"]["cadastro_colunas"]
    brutas = [dict(zip(cols, l)) for l in linhas]
    excl = re.findall(r'\[Nome\] <> "([^"]+)"', txt)
    excl = [e for e in excl if e != "Nome"]
    pessoas = []
    for i, r in enumerate(brutas, start=1):
        if r["Nome"] == "Nome":
            continue
        r = dict(r)
        r["_linha_json"] = i
        for c in ("Email", "login"):
            if r[c] == "":
                r[c] = "-"
        r["_excluida"] = r["Nome"] in excl
        r["Email_m"] = r["Email"].lower()
        pessoas.append(r)
    ativas = [p for p in pessoas if not p["_excluida"]]
    return {"brutas": len(linhas), "pessoas": pessoas, "ativas": ativas, "exclusoes_m": excl,
            "email_m": {p["Email_m"]: p for p in ativas},
            "id_m": {p["ID"]: p for p in ativas if p["ID"] != ""}}


def gestores_treinamento(cfg, arquivo):
    txt = (RAIZ / cfg["modelo"]["tabelas"] / arquivo).read_text(encoding="utf-8")
    return re.findall(r'\[Gestor\] = "([^"]+)"', txt)


# ----------------------------------------------------------------------------- leitura das fontes
_cache_livros = {}


def livro(caminho, aba):
    chave = (caminho, aba)
    if chave in _cache_livros:
        return _cache_livros[chave]
    p = RAIZ / caminho
    if p.suffix.lower() == ".xls":
        abas = ler_planilha(str(p))
    else:
        abas = ler_xlsx(str(p), so_abas=None if aba == "{0}" else [aba])
    nome = next(iter(abas)) if aba == "{0}" else aba
    _cache_livros[chave] = (nome, abas.get(nome), list(abas))
    return _cache_livros[chave]


def tabela_fonte(fcfg):
    nome, linhas, todas = livro(fcfg["arquivo"], fcfg["aba"])
    if linhas is None:
        return nome, todas, [], []
    ci = fcfg.get("coluna_inicial", 1) - 1
    linhas = [l[ci:] for l in linhas]
    if fcfg.get("remove_linhas_coluna1"):
        linhas = [l for l in linhas if not (l and l[0] == fcfg["remove_linhas_coluna1"])]
        lc = 1
    else:
        lc = fcfg.get("linha_cabecalho_real", fcfg.get("linha_cabecalho", 1))
    cab_bruto = linhas[lc - 1] if len(linhas) >= lc else []
    cab, regs = n.tabela(linhas, lc)
    # _linha da planilha original (n.tabela numera a partir do recorte)
    deslocamento = 1 if fcfg.get("remove_linhas_coluna1") else 0
    for r in regs:
        r["_linha"] += deslocamento
    return nome, todas, cab_bruto, (cab, regs)


def tipo_coluna(valores):
    c = Counter()
    for v in valores:
        if v is None or v == "":
            continue
        c["bool" if isinstance(v, bool) else "num" if isinstance(v, float) else "texto"] += 1
    return "/".join(k for k, _ in c.most_common()) or "vazia"


# ----------------------------------------------------------------------------- perfil por fonte
def perfil_fonte(fid, fcfg, cad, cfg, achados, metricas, snap):
    ano = cfg["ano_alvo"]
    amin, amax = cfg["ano_min"], ano + cfg["anos_a_frente"]
    nome_aba, todas, cab_bruto, tab = tabela_fonte(fcfg)
    if not tab:
        achados.append(("bloqueia", fid, f"aba '{fcfg['aba']}' não existe no arquivo (abas: {ex(todas)})", "", "conferir nome da aba", "usuário"))
        return
    cab, regs = tab
    def A(sev, texto, linhas="", rec="", dono="usuário (planilha)"):
        achados.append((sev, fid, texto, linhas, rec, dono))

    met = metricas.setdefault(fid, {"aba": nome_aba, "linhas_preenchidas": len(regs), "colunas": len([c for c in cab if c])})
    snap[fid] = {"arquivo": pathlib.Path(fcfg["arquivo"]).name, "aba": nome_aba, "abas_do_arquivo": todas,
                 "cabecalho": cab, "tipos": {c: tipo_coluna(r.get(c) for r in regs) for c in cab if c},
                 "linhas": len(regs)}

    # --- estrutura × M
    faltam = [c for c in fcfg.get("obrigatorias", []) if n.indice_coluna(cab, c) is None]
    if faltam and fid == "Ferias":
        A("bloqueia", f"estrutura do arquivo local não é a que o M espera: o M promove a 1ª linha (título 'Controle de Férias…') e tipa {ex(fcfg['obrigatorias'])}; "
          f"o cabeçalho real está na linha 2 com {ex([c for c in cab if c][:7])} + 365 colunas de calendário. Faltam: {ex(faltam)}",
          "L1–L2", "explica PBI_ResultType = Exception em Ferias. Confirmar qual das 2 cópias o M lê (Folder Path exato) e reescrever a consulta para o layout atual (Saída/Dias/Retorno, 2 linhas por pessoa)", "modelo + dono da planilha")
    elif faltam:
        A("bloqueia", f"colunas exigidas pelo M ausentes: {ex(faltam)}", "cabeçalho", "renomear na fonte ou ajustar M + trava ColunasObrigatorias", "modelo")
    if fcfg.get("obrigatorias_modelo"):
        dif = [c for c in fcfg["obrigatorias_modelo"] if n.indice_coluna(cab, c) is None]
        if dif:
            A("alto", f"o arquivo local é outro extrato (aba '{nome_aba}'), não a OfficeForms.Table que o M lê; colunas do M sem equivalente literal: {ex(dif)} (mapeadas por sinônimo ID→ID1, Data→Start time para o perfil)",
              "cabeçalho", "obter cópia de 'Notificação de Perigo e PARE 3.xlsx' para validar 1:1; números abaixo são aproximação", "usuário")
    if fcfg.get("max_colunas_expandidas"):
        lim = fcfg["max_colunas_expandidas"]
        fora = [c for c in fcfg["obrigatorias"] if (n.indice_coluna(cab, c) or 0) >= lim]
        if fora:
            A("bloqueia", f"colunas usadas além da posição {lim} (o M expande Column1…Column{lim} fixo): {ex(fora)}", "cabeçalho", "trocar expansão fixa por Table.ColumnNames", "modelo")
        else:
            met["colunas_alem_da_expansao_fixa"] = max(0, len([c for c in cab_bruto]) - lim)
    if fcfg.get("posicoes_esperadas"):
        trocadas = [f"{c}: esperado {p}, achado {n.indice_coluna(cab, c) + 1 if n.indice_coluna(cab, c) is not None else '—'}"
                    for c, p in fcfg["posicoes_esperadas"].items() if n.indice_coluna(cab, c) != p - 1]
        if trocadas:
            A("bloqueia", "o M remove Column1/5/8/9 POR POSIÇÃO e a ordem mudou: " + ex(trocadas), "cabeçalho", "remover por nome", "modelo")
        else:
            met["posicoes_ok"] = True
    vazias_cab = [i + 1 for i, c in enumerate(cab) if not c and any(r for r in regs)]

    # --- chave
    chave = fcfg.get("chave")
    chaves_snap = []
    if chave and n.indice_coluna(cab, chave) is not None:
        vals = [(r["_linha"], n.valor(r, chave)) for r in regs]
        sem = [l for l, v in vals if not n.limpar(v)]
        com_borda = [l for l, v in vals if borda(v)]
        vistos, dup = {}, defaultdict(list)
        for l, v in vals:
            k = norm(v)
            if not k:
                continue
            if k in vistos:
                if not dup[k]:
                    dup[k].append(vistos[k])
                dup[k].append(l)
            else:
                vistos[k] = l
        met["chave"] = chave
        met["chaves_distintas"] = len(vistos)
        if sem and fid not in ("Ferias",):
            A("médio", f"{len(sem)} linha(s) preenchida(s) sem '{chave}'", f"L{ex(sem)}", "preencher ou apagar a linha", "usuário (planilha)")
        if com_borda:
            A("médio", f"{len(com_borda)} valor(es) de '{chave}' com espaço/NBSP nas bordas", f"L{ex(com_borda)}", "aparar na fonte; no M usar Text.Trim(Text.Clean(…))", "usuário + modelo")
        if dup:
            sev = "alto" if fid in ("JustificativaGerenciamento", "CCFV", "InovEmpresaX/Atitude") else "médio"
            A(sev, f"{len(dup)} '{chave}' duplicado(s) ({sum(len(v) for v in dup.values())} linhas)",
              ex([f"L{v}" for v in dup.values()]), "manter 1 linha por chave", "usuário (planilha)")
        chaves_snap = sorted(h(k) for k in vistos)
    elif fcfg.get("chave_composta"):
        cc = fcfg["chave_composta"]
        cnt = Counter()
        prim = {}
        dup_l = []
        for r in regs:
            k = tuple(norm(n.valor(r, c)) for c in cc)
            if k in prim:
                dup_l.append(r["_linha"])
            else:
                prim[k] = r["_linha"]
            cnt[k] += 1
        met["chave"] = "+".join(cc)
        met["chaves_distintas"] = len(prim)
        met["linhas_repetidas_exatas_na_chave"] = len(dup_l)
        if dup_l:
            A("médio", f"{len(dup_l)} linha(s) repetem a combinação {'+'.join(cc)} já vista em outra linha do mesmo arquivo",
              f"L{ex(dup_l)}", "confirmar se é registro duplicado no sistema de origem; deduplicar no M se for", "dono do export")
        chaves_snap = sorted(h("|".join(k)) for k in prim)
    snap[fid]["linhas_com_chave"] = len(chaves_snap)
    snap[fid]["chaves"] = chaves_snap

    # --- datas
    for col in fcfg.get("datas", []):
        if n.indice_coluna(cab, col) is None:
            continue
        txt_data, ruins, fora, futuro, anos, zeros = [], [], [], [], Counter(), []
        for r in regs:
            v = n.valor(r, col)
            if v is None or v == "":
                continue
            if v == 0 and not isinstance(v, bool):
                zeros.append(r["_linha"])
                continue
            d = data_excel(v)
            if isinstance(v, str):
                txt_data.append(r["_linha"])
            if d is None:
                ruins.append(r["_linha"])
                continue
            anos[d.year] += 1
            if not (amin <= d.year <= amax + fcfg.get("anos_extra", {}).get(col, 0)):
                fora.append(r["_linha"])
            if d > n.hoje() and col not in ("Dia, Mês e Ano", "Retorno", "Saída"):
                futuro.append(r["_linha"])
        met.setdefault("anos", {})[col] = dict(sorted(anos.items()))
        if zeros:
            A("baixo", f"{len(zeros)} célula(s) de '{col}' = 0 (fórmula sem data de origem)", f"L{ex(zeros)}", "deixar vazio quando não houver data", "usuário (planilha)")
        if ruins:
            A("alto", f"{len(ruins)} valor(es) de '{col}' que não viram data (no modelo viram erro → null por returnErrorValuesAsNull, e a linha some do filtro de ano)",
              f"L{ex(ruins)}", "corrigir a célula", "usuário (planilha)")
        if fora:
            A("médio" if fid != "Treinamento" else "baixo", f"{len(fora)} data(s) de '{col}' fora de {amin}–{amax}", f"L{ex(fora)}", "conferir digitação", "usuário (planilha)")
        if futuro:
            A("médio", f"{len(futuro)} data(s) de '{col}' no futuro (depois de {n.hoje():%d/%m/%Y})", f"L{ex(futuro)}", "conferir digitação", "usuário (planilha)")
        if txt_data and fid == "Treinamento":
            met.setdefault("datas_em_texto", {})[col] = len(txt_data)
        elif txt_data and fid != "CCFV":
            A("baixo", f"{len(txt_data)} valor(es) de '{col}' gravados como texto", f"L{ex(txt_data)}", "tipar com cultura explícita no M", "modelo")
        fa = fcfg.get("filtro_ano")
        if fa == col:
            n_ano = anos.get(ano, 0)
            met["linhas_no_ano_alvo"] = n_ano
            met["linhas_fora_do_ano_alvo"] = sum(anos.values()) - n_ano
    # rodapé de export com filtro aplicado (ex.: Power BI/Forms "Applied filters: …")
    for r in regs:
        for k, v in r.items():
            if isinstance(v, str) and v.startswith("Applied filters"):
                meses = Counter((data_excel(n.valor(x, fcfg["datas"][0])) or dt.date(1900, 1, 1)).strftime("%m/%Y") for x in regs if fcfg.get("datas"))
                A("alto", "export local tem rodapé de filtro: '" + v.replace(chr(10), " ") + "' — cobre só " + ex([f"{m} ({c})" for m, c in meses.most_common(3)]) +
                  "; números deste arquivo NÃO representam o ano", f"L{r['_linha']}", "exportar o ano inteiro (ou ler a fonte do M) antes de reconciliar", "usuário")
                met["export_filtrado"] = v.replace(chr(10), " ")
                break
    cu, cp = fcfg.get("coluna_ultima"), fcfg.get("coluna_proxima")
    if cu and cp and n.indice_coluna(cab, cu) is not None and n.indice_coluna(cab, cp) is not None:
        inv = [r["_linha"] for r in regs if data_excel(n.valor(r, cu)) and data_excel(n.valor(r, cp)) and data_excel(n.valor(r, cp)) < data_excel(n.valor(r, cu))]
        if inv:
            A("médio", f"{len(inv)} linha(s) com '{cp}' anterior a '{cu}'", f"L{ex(inv)}", "corrigir datas", "usuário (planilha)")

    # --- domínios
    for col, perm in fcfg.get("dominios", {}).items():
        if n.indice_coluna(cab, col) is None:
            continue
        pn = {norm(p) for p in perm}
        fora = Counter()
        lin = defaultdict(list)
        vazios = []
        for r in regs:
            v = n.valor(r, col)
            if not n.limpar(v):
                if "" not in perm:
                    vazios.append(r["_linha"])
                continue
            if norm(v) not in pn:
                fora[n.limpar(v)] += 1
                lin[n.limpar(v)].append(r["_linha"])
        if fora:
            A("baixo" if sum(fora.values()) < 50 else "médio",
              f"'{col}': {sum(fora.values())} valor(es) fora do domínio {perm}: " + ex([f"'{k}' ×{c}" for k, c in fora.most_common()]),
              ex([f"L{lin[k][0]}" for k, _ in fora.most_common()]), "padronizar na fonte ou mapear no M", "usuário (planilha)")
        if vazios and fid not in ("Treinamento",):
            A("baixo", f"'{col}' vazio em {len(vazios)} linha(s)", f"L{ex(vazios)}", "preencher", "usuário (planilha)")
        met.setdefault("valores", {})[col] = dict(Counter(n.limpar(n.valor(r, col)) for r in regs).most_common(12))

    # --- vazios nas colunas usadas
    vz = {}
    for col in fcfg.get("obrigatorias", []):
        i = n.indice_coluna(cab, col)
        if i is None:
            continue
        k = sum(1 for r in regs if not n.limpar(n.valor(r, col)))
        if k:
            vz[col] = k
    met["vazios_colunas_usadas"] = vz
    # --- texto com borda nas colunas usadas
    bordas = {}
    for col in fcfg.get("obrigatorias", []):
        if n.indice_coluna(cab, col) is None:
            continue
        k = sum(1 for r in regs if borda(n.valor(r, col)))
        if k:
            bordas[col] = k
    met["espaco_nbsp_colunas_usadas"] = bordas
    return cab, regs


# ----------------------------------------------------------------------------- vínculo com o cadastro
def vinculo(fid, fcfg, cab, regs, cad, cfg, achados, metricas):
    v = fcfg.get("vinculo_cadastro")
    if not v:
        return
    met = metricas[fid]
    ano = cfg["ano_alvo"]
    col = v["coluna"]
    ci = n.indice_coluna(cab, col)
    if ci is None:
        col = col.split(".")[0]
        ci = n.indice_coluna(cab, col)
    if ci is None:
        return
    base = regs
    # filtros do M antes do merge
    if fcfg.get("filtro"):
        base = [r for r in base if n.valor(r, fcfg["filtro"]["coluna"]) == fcfg["filtro"]["igual"]]
    if fcfg.get("exclui"):
        base = [r for r in base if n.valor(r, fcfg["exclui"]["coluna"]) not in fcfg["exclui"]["valores"]]
    if fcfg.get("filtro_ano"):
        base = [r for r in base if (data_excel(n.valor(r, fcfg["filtro_ano"])) or dt.date(1900, 1, 1)).year == ano]
    met["base_antes_do_vinculo"] = len(base)

    emails_cad = cad["email_m"]
    ids_cad = cad["id_m"]
    ok, perdido_fmt, fora_cad = 0, [], Counter()
    por_pessoa = Counter()
    linhas_fmt = []
    extra = cad.get("emails_fora", set())
    perdidos_pessoa = 0
    for r in base:
        bruto = n.valor(r, col)
        if v["cadastro"] == "Email" and norm(texto_m(bruto) or "") in extra:
            perdidos_pessoa += 1
        if v["cadastro"] == "Email":
            b = texto_m(bruto) or ""
            if v["tipo"] == "merge_inner":
                chave_m = b.lower() if v["transformacao_m"] == "lower" else b
                casa = chave_m in emails_cad
            else:  # relacionamento: VertiPaq compara sem diferenciar maiúsculas
                casa = b.lower() in emails_cad
            casa_limpo = norm(b) in emails_cad
        else:
            b = texto_m(bruto) or ""
            casa = b in ids_cad
            casa_limpo = n.limpar(b) in ids_cad
        if casa:
            ok += 1
            por_pessoa[norm(b)] += 1
        elif casa_limpo:
            perdido_fmt.append(b)
            linhas_fmt.append(r["_linha"])
        else:
            fora_cad[norm(b)] += 1
    met["casam_com_cadastro"] = ok
    met["perdidos_por_formatacao"] = len(perdido_fmt)
    met["perdidos_pessoa_da_equipe_fora_do_cadastro"] = perdidos_pessoa
    met["fora_do_cadastro"] = sum(fora_cad.values()) - perdidos_pessoa
    met["pessoas_do_cadastro_com_registro"] = len(por_pessoa)
    efeito = "somem no merge inner" if v["tipo"] == "merge_inner" else "ficam sem responsável (relação para dResponsavel em branco)"
    if perdido_fmt:
        motivo = Counter()
        for b in perdido_fmt:
            if b != b.strip() or NBSP in b:
                motivo["espaço/NBSP"] += 1
            elif b.lower() != b:
                motivo["maiúsculas (o merge do M diferencia maiúsculas)"] += 1
            else:
                motivo["outro"] += 1
        A = achados.append
        A(("bloqueia" if v["tipo"] == "merge_inner" and len(perdido_fmt) * 10 >= max(ok, 1) else "alto", fid,
           f"{len(perdido_fmt)} registro(s) de pessoas DO cadastro {efeito} só por formatação de '{col}' ({ex([f'{k}: {c}' for k, c in motivo.items()])}); casam hoje: {ok}",
           f"L{ex(linhas_fmt)}",
           "no M: Text.Lower(Text.Trim(Text.Clean(…))) ANTES do merge" if v["tipo"] == "merge_inner" else "no M: aparar/minúsculas antes de carregar",
           "modelo"))
    # pessoas do cadastro sem nenhum registro (pode ser e-mail alternativo)
    if v["cadastro"] == "Email":
        sem_reg = [p for p in cad["ativas"] if p["Email_m"] not in por_pessoa and p["Email_m"] != "-"]
        # candidatos a e-mail alternativo: mesma parte local sem dígitos
        def raiz(e):
            return re.sub(r"\d+", "", e.split("@")[0]).replace(".", "")
        cand = defaultdict(int)
        for e, c in fora_cad.items():
            for p in sem_reg + [p for p in cad["ativas"] if p["Email_m"] in por_pessoa]:
                if e and "@" in e and raiz(e) == raiz(p["Email_m"]) and e != p["Email_m"]:
                    cand[(p["Email_m"], e)] += c
        met["pessoas_do_cadastro_sem_registro"] = len(sem_reg)
        if cand:
            achados.append(("alto", fid, f"{sum(cand.values())} registro(s) {efeito} porque a pessoa do cadastro usa OUTRO e-mail na fonte (mesmo nome de usuário, sufixo numérico/domínio diferente): "
                            + ex([f"cadastro {a} × fonte {b} ({c})" for (a, b), c in sorted(cand.items(), key=lambda x: -x[1])]),
                            "", "confirmar o e-mail correto da pessoa e corrigir dResponsavel (ou guardar e-mails alternativos)", "dono do cadastro"))
            met["perdidos_por_email_alternativo"] = sum(cand.values())
    else:
        sem_reg = [p for p in cad["ativas"] if p["ID"] not in {texto_m(n.valor(r, col)) for r in base}]
        met["pessoas_do_cadastro_sem_registro"] = len(sem_reg)
    # pessoas com ID/e-mail vazio no cadastro
    return


# ----------------------------------------------------------------------------- verificações específicas
def extra_treinamento(fcfg, cab, regs, cfg, achados, metricas):
    met = metricas["Treinamento"]
    gest = gestores_treinamento(cfg, fcfg["filtro_gestores_do_tmdl"])
    cont = Counter(n.limpar(n.valor(r, "Gestor")) for r in regs)
    met["gestores_no_filtro_do_m"] = len(gest)
    met["linhas_por_gestor_do_filtro"] = {f"gestor {i + 1}": cont.get(g, 0) for i, g in enumerate(gest)}
    no_escopo = [r for r in regs if n.valor(r, "Gestor") in gest]
    met["linhas_no_escopo_do_m"] = len(no_escopo)
    ausentes = [f"gestor {i + 1}" for i, g in enumerate(gest) if cont.get(g, 0) == 0]
    quase = []
    for i, g in enumerate(gest):
        if cont.get(g, 0) == 0:
            continue
        for k in cont:
            if k != g and norm(k) == norm(g):
                quase.append(f"gestor {i + 1}: variação de grafia com {cont[k]} linha(s)")
    if ausentes:
        achados.append(("alto", "Treinamento", f"{len(ausentes)} dos {len(gest)} gestores fixados no M não aparecem no arquivo ({ex(ausentes)}) — a equipe deles some sem aviso",
                        "", "trocar a lista fixa de gestores por vínculo com o cadastro", "modelo"))
    if quase:
        achados.append(("alto", "Treinamento", "grafia do gestor diverge do filtro fixo do M: " + ex(quase), "", "normalizar no M", "modelo"))
    # duplicação entre cópias: o M empilha todos os arquivos 'Perto' da pasta TREINAMENTOS
    k = fcfg.get("copias_conhecidas_no_site", 1)
    dup_int = metricas["Treinamento"].get("linhas_repetidas_exatas_na_chave", 0)
    esc_ids = {(n.limpar(n.valor(r, "ID")), norm(n.valor(r, "Treinamentos"))) for r in no_escopo}
    met["pares_colaborador_treinamento_no_escopo"] = len(esc_ids)
    achados.append(("bloqueia", "Treinamento",
                    f"o M empilha TODOS os arquivos cujo nome contém 'Perto' na pasta TREINAMENTOS; há {k} cópias no site (02/07, '(3)' 30/09, 03/11). "
                    f"Com {len(no_escopo)} linhas no escopo dos {len(gest)} gestores nesta cópia, o modelo carrega até ~{k * len(no_escopo)} linhas "
                    f"({len(esc_ids)} pares colaborador×treinamento distintos) — cada par pode contar até {k}×, e o cabeçalho das cópias 2 e 3 entra como linha de dado (datas → erro → null). "
                    f"Duplicação interna desta cópia: {dup_int} linha(s)",
                    "", "deixar 1 arquivo (o mais recente: ordenar por Date modified e FirstN 1, como em InovEmpresaX) ou arquivar as cópias antigas fora da pasta", "dono da pasta + modelo"))
    # datas em texto dd/mmm/aa
    dt_txt = met.get("datas_em_texto", {})
    if dt_txt:
        achados.append(("médio", "Treinamento", f"datas gravadas como TEXTO no formato dd/mmm/aa com mês em português (ex.: '12/nov/25'): {ex([f'{c}: {v}' for c, v in dt_txt.items()])} células. "
                        "O M tipa como date com cultura do modelo (pt-BR); o ano de 2 dígitos e a abreviação dependem da cultura — se a conversão falhar, vira null em silêncio (returnErrorValuesAsNull)",
                        "", "tipar com Date.FromText(x, [Format=\"dd/MMM/yy\", Culture=\"pt-BR\"]) e medir nulos", "modelo"))
    # escopo: situação e elegível dos 3 gestores
    met["situacao_no_escopo"] = dict(Counter(n.limpar(n.valor(r, "Situação")) for r in no_escopo).most_common())
    met["elegivel_no_escopo"] = dict(Counter(n.limpar(n.valor(r, "Elegível")) for r in no_escopo).most_common())
    tb = metricas["Treinamento"].get("espaco_nbsp_colunas_usadas", {}).get("Treinamentos", 0)
    if tb:
        achados.append(("baixo", "Treinamento", f"{tb} nome(s) de treinamento com espaço no fim — o mesmo curso aparece como 2 valores em segmentadores", "", "Text.Trim no M", "modelo"))
    rodape = [r["_linha"] for r in regs if not n.limpar(n.valor(r, "ID")) or not n.limpar(n.valor(r, "Situação"))]
    if rodape:
        achados.append(("baixo", "Treinamento", f"{len(rodape)} linha(s) sem ID/Situação (rodapé ou linha incompleta do export)", f"L{ex(rodape)}", "filtrar no M", "modelo"))


def classificar_justificativa(t):
    x = norm(t).strip(" .")
    regras = [
        ("Fim de semana", r"^(sab|sabado|dom|domingo)$"),
        ("Feriado", r"feriado"),
        ("Férias de outra pessoa (cobertura? a confirmar)", r"^ferias de "),
        ("Férias", r"ferias"),
        ("Restrita / Restrito (significado a confirmar)", r"^restrit[ao]$"),
        ("Atestado / restrição médica", r"atestado|restri|medic|doente"),
        ("Avaliação PAS", r"avaliacao pas"),
        ("RDO / medição", r"rdo"),
        ("Reunião / apresentação / workshop", r"reuniao|apresenta|workshop|squad|raio"),
        ("Treinamento / evento", r"treinamento|novatos|copa|visita"),
        ("Apoio a outra área / processo", r"apoio|processo|fluxo|recobranca|almoxarifado"),
    ]
    for rot, rx in regras:
        if re.search(rx, x):
            return rot
    return "Outros (texto livre)"


def extra_justificativa(fcfg, cab, regs, cad, cfg, achados, metricas):
    met = metricas["JustificativaGerenciamento"]
    nome, linhas, _ = livro(fcfg["arquivo"], fcfg["aba"])
    ci = fcfg["coluna_inicial"] - 1
    cab_raw = linhas[fcfg["linha_cabecalho"] - 1][ci:]
    datas = cab_raw[3:]
    esperado = [dt.date(fcfg["colunas_data_ano"], 1, 1) + dt.timedelta(days=i) for i in range(fcfg["colunas_data_esperadas"])]
    reais = [n.parse_data(x) for x in datas if x not in (None, "")]
    met["colunas_de_data"] = len(reais)
    if reais != esperado:
        faltam = sorted(set(esperado) - set(reais))
        extras = [x for x in reais if x not in set(esperado)]
        achados.append(("bloqueia", "JustificativaGerenciamento", f"colunas de data não são exatamente 01/01–31/12/{fcfg['colunas_data_ano']}: faltam {len(faltam)}, extras {len(extras)}",
                        "L2", "o M tipa 365 colunas fixas: qualquer diferença quebra", "modelo"))
    else:
        met["colunas_de_data_ok"] = "365 colunas, 01/01 a 31/12/2026, em ordem"
    # códigos usados
    usados = Counter()
    por_cat = Counter()
    fds_com_texto, fds_rotulado_em_dia_util = 0, 0
    celulas = 0
    borda_n = 0
    ate_hoje = 0
    for r in regs:
        lin = [l for l in linhas if l][0]  # noqa
    linhas_dados = linhas[fcfg["linha_cabecalho"]:]
    for lin in linhas_dados:
        lin = lin[ci:]
        if not any(n.limpar(x) for x in lin[:3]):
            continue
        for d, v in zip(esperado, lin[3:3 + len(esperado)]):
            if v in (None, ""):
                continue
            celulas += 1
            t = n.limpar(v)
            if borda(v):
                borda_n += 1
            usados[t] += 1
            cat = classificar_justificativa(t)
            por_cat[cat] += 1
            if d <= n.hoje():
                ate_hoje += 1
            if cat == "Fim de semana" and d.weekday() < 5:
                fds_rotulado_em_dia_util += 1
            if d.weekday() >= 5:
                fds_com_texto += 1
    met["celulas_preenchidas"] = celulas
    met["celulas_ate_hoje"] = ate_hoje
    met["textos_distintos"] = len(usados)
    met["textos_distintos_normalizados"] = len({norm(k).strip(" .") for k in usados})
    met["legenda_de_fato"] = dict(por_cat.most_common())
    met["textos_mais_usados"] = dict(usados.most_common(25))
    met["celulas_em_fim_de_semana"] = fds_com_texto
    achados.append(("alto", "JustificativaGerenciamento",
                    f"não há legenda: {celulas} células preenchidas usam {len(usados)} textos livres distintos ({met['textos_distintos_normalizados']} após ignorar maiúsculas/acentos/espaços). "
                    f"Variações do mesmo motivo (ex.: Férias/férias/ferias/Férias de Programada; Sábado/sábado/sab/'Sábado '; Restrita/Restrito; 'Restrição médica - area' com e sem espaço final)",
                    "L3–L27", "lista suspensa (validação de dados) com códigos fechados — legenda proposta = categorias da seção 'Justificativas' do relatório", "dono da planilha"))
    if borda_n:
        achados.append(("baixo", "JustificativaGerenciamento", f"{borda_n} célula(s) de justificativa com espaço/NBSP nas bordas", "", "aparar no M (Text.Trim) após o unpivot", "modelo"))
    if fds_com_texto:
        achados.append(("médio", "JustificativaGerenciamento", f"{fds_com_texto} célula(s) preenchidas em sábado/domingo ({fds_rotulado_em_dia_util} rótulos 'sábado/domingo' caem em dia útil)",
                        "", "definir se fim de semana precisa de justificativa (D01) e se o rótulo é necessário", "dono do processo"))


def equipe_planilha2(cad, metricas):
    """Projeto Gerencial PC&S / Planilha2 (Nome, Área, Função, Email, login): e-mails da equipe fora do cadastro ativo."""
    _, linhas, _ = livro("contextocorporativo/DMS e planejamento/Projeto Gerencial PC&S.xlsx", "Planilha2")
    if not linhas:
        return
    i = next((k for k, l in enumerate(linhas) if "Email" in l and "Nome" in l), None)
    if i is None:
        return
    ie, inn = linhas[i].index("Email"), linhas[i].index("Nome")
    emails = {norm(l[ie]) for l in linhas[i + 1:] if l[inn] and l[ie]}
    cad["emails_fora"] = {e for e in emails if e not in cad["email_m"]}
    metricas.setdefault("dResponsavel", {})["equipe_planilha2_emails"] = len(emails)
    metricas["dResponsavel"]["equipe_planilha2_fora_do_cadastro"] = len(cad["emails_fora"])


def extra_inova_participantes(fcfg, cad, achados, metricas):
    """Sheet2 (Participantes): pessoas do cadastro que participam de iniciativas mas não são o Remetente."""
    _, linhas, _ = livro(fcfg["arquivo"], "Sheet2")
    if not linhas:
        return
    cab = linhas[1]
    ic, ist, irem, ich = cab.index("Código"), cab.index("Status"), cab.index("Remetente"), cab.index("Chapa - Nome")
    ids = {p["ID"]: p for p in cad["ativas"] if p["ID"]}
    so_participa = set()
    for l in linhas[2:]:
        if l[ist] in fcfg["exclui"]["valores"] or not l[ich]:
            continue
        chapa = n.limpar(str(l[ich]).split("-")[0])
        p = ids.get(chapa)
        if p and norm(l[irem]) != p["Email_m"]:
            so_participa.add((texto_m(l[ic]), p["Email_m"]))
    met = metricas["InovEmpresaX/Atitude"]
    met["participacoes_do_cadastro_nao_remetente"] = len(so_participa)
    met["pessoas_do_cadastro_so_participantes"] = len({e for _, e in so_participa})
    if so_participa:
        achados.append(("médio", "InovEmpresaX/Atitude", f"{len(so_participa)} participação(ões) de {met['pessoas_do_cadastro_so_participantes']} pessoa(s) do cadastro em iniciativas que elas NÃO enviaram (Sheet2 'Participantes', por matrícula) — o M só credita o Remetente",
                        "", "decidir a regra: conta quem envia, quem participa ou ambos (R005: 'Todos, 2/mês')", "dono do processo"))


def extra_cadastro(cad, cfg, achados, metricas, snap):
    p, at = cad["pessoas"], cad["ativas"]
    met = metricas.setdefault("dResponsavel", {})
    met["linhas_json"] = cad["brutas"]
    met["pessoas"] = len(p)
    met["ativas_apos_exclusoes_m"] = len(at)
    met["por_funcao"] = dict(Counter(x["Função"] for x in at))
    met["por_area"] = dict(Counter(x["Área"] for x in at))
    met["por_empresa"] = dict(Counter(x["EMPRESA"] for x in at))
    excl_ok = [e for e in cad["exclusoes_m"] if any(x["Nome"] == e for x in p)]
    excl_mortas = [e for e in cad["exclusoes_m"] if e not in excl_ok]
    met["exclusoes_m"] = {"no_codigo": len(cad["exclusoes_m"]), "encontradas": len(excl_ok), "sem_efeito": len(excl_mortas)}
    if excl_mortas:
        achados.append(("baixo", "dResponsavel", f"{len(excl_mortas)} das {len(cad['exclusoes_m'])} exclusões por nome no M não encontram ninguém na tabela (filtro morto)",
                        "passo 'Linhas Filtradas1'", "remover ou documentar o motivo (D12/D13)", "modelo"))
    for campo in ("Email_m", "ID", "login"):
        c = Counter(x[campo] for x in at if x[campo] not in ("", "-"))
        d = [k for k, v in c.items() if v > 1]
        if d:
            achados.append(("bloqueia" if campo != "login" else "médio", "dResponsavel", f"'{campo}' repetido em {len(d)} valor(es) — lado 1 da relação deixa de ser único", "", "corrigir cadastro", "dono do cadastro"))
    sem_id = [x["_linha_json"] for x in at if x["ID"] == ""]
    sem_email = [x["_linha_json"] for x in at if x["Email"] in ("", "-")]
    maius = [x["_linha_json"] for x in at if x["Email"] != x["Email"].lower()]
    sem_vs = [x["_linha_json"] for x in at if not x["Visão Semanal"]]
    sem_login = [x["_linha_json"] for x in at if x["login"] in ("", "-")]
    if sem_id:
        achados.append(("alto", "dResponsavel", f"{len(sem_id)} pessoa(s) ativa(s) sem ID → nenhum registro de Notificação/PARE delas entra (merge por ID)", f"linha JSON {ex(sem_id)}", "preencher ID (matrícula)", "dono do cadastro"))
    if sem_email:
        achados.append(("alto", "dResponsavel", f"{len(sem_email)} pessoa(s) ativa(s) sem e-mail", f"linha JSON {ex(sem_email)}", "preencher", "dono do cadastro"))
    if maius:
        achados.append(("baixo", "dResponsavel", f"{len(maius)} e-mail(s) com maiúsculas no cadastro (o M já aplica Text.Lower; afeta só quem compara fora do M)", f"linha JSON {ex(maius)}", "gravar em minúsculas", "dono do cadastro"))
    if sem_vs:
        achados.append(("baixo", "dResponsavel", f"{len(sem_vs)} pessoa(s) com 'Visão Semanal' vazio (regra do campo não documentada)", f"linha JSON {ex(sem_vs)}", "definir regra", "dono do processo"))
    met["sem_login"] = len(sem_login)
    snap["dResponsavel"] = {"arquivo": "dResponsavel.tmdl", "aba": "(tabela digitada)", "cabecalho": cfg["modelo"]["cadastro_colunas"],
                            "linhas": len(p), "linhas_com_chave": len(at), "chaves": sorted(h(x["Email_m"]) for x in at),
                            "exclusoes_m": len(cad["exclusoes_m"])}


def extra_organograma(cab, regs, cad, achados, metricas):
    met = metricas["Organograma"]
    org = {norm(n.valor(r, "Nome")): (r["_linha"], n.limpar(n.valor(r, "Área")), n.limpar(n.valor(r, "Função"))) for r in regs if n.limpar(n.valor(r, "Nome"))}
    def chave_nome(t):
        t = re.sub(r"\(.*?\)", "", norm(t))
        partes = [p.strip() for p in t.split(",")]
        sob = partes[0].split()[-1] if partes[0] else ""
        pri = partes[1].split()[0] if len(partes) > 1 and partes[1].split() else ""
        return sob, pri
    cadk = {}
    for p in cad["pessoas"]:
        cadk[chave_nome(p["Nome"])] = p
    casam, so_org, dif = 0, [], []
    vistos = set()
    for k, (l, area, func) in org.items():
        ck = chave_nome(k)
        p = cadk.get(ck)
        if not p:
            so_org.append(f"L{l}")
            continue
        casam += 1
        vistos.add(id(p))
        d = []
        if norm(area) != norm(p["Área"]):
            d.append(f"Área org='{area}' × modelo='{p['Área']}'")
        if norm(func) != norm(p["Função"]):
            d.append(f"Função org='{func}' × modelo='{p['Função']}'")
        if p["_excluida"]:
            d.append("excluída no M")
        if d:
            dif.append(f"L{l}: " + "; ".join(d))
    so_modelo = [p for p in cad["pessoas"] if id(p) not in vistos]
    met.update({"pessoas_organograma": len(org), "casam_com_cadastro": casam, "so_no_organograma": len(so_org),
                "so_no_cadastro": len(so_modelo), "so_no_cadastro_por_funcao": dict(Counter(p["Função"] for p in so_modelo)),
                "so_no_cadastro_excluidas_no_m": sum(1 for p in so_modelo if p["_excluida"]),
                "divergencias": len(dif)})
    if so_org:
        achados.append(("alto", "Organograma × dResponsavel", f"{len(so_org)} pessoa(s) do Organograma não estão em dResponsavel → registros delas não entram em CCFV/Inova/PARE", ex(so_org), "incluir no cadastro (com e-mail e ID) ou confirmar saída", "dono do cadastro"))
    if dif:
        achados.append(("médio", "Organograma × dResponsavel", f"{len(dif)} divergência(s) de Área/Função: " + ex(dif), "", "decidir a fonte mestre (D12/D13) e alinhar", "dono do cadastro"))
    if so_modelo:
        achados.append(("médio", "Organograma × dResponsavel", f"{len(so_modelo)} pessoa(s) só em dResponsavel (fora do Organograma): {ex([f'{k} {v}' for k, v in Counter(p['Função'] for p in so_modelo).items()])}; {met['so_no_cadastro_excluidas_no_m']} já excluída(s) no M",
                        "", "confirmar se ainda fazem parte da rotina (entram no denominador das metas)", "dono do processo"))


def extra_justificativa_cadastro(cab, regs, cad, achados, metricas):
    met = metricas["JustificativaGerenciamento"]
    emails = [norm(n.valor(r, "Email")) for r in regs if n.limpar(n.valor(r, "Email"))]
    fora = [e for e in emails if e not in cad["email_m"]]
    faltam = [p for p in cad["ativas"] if p["Email_m"] not in set(emails)]
    met["pessoas_na_planilha"] = len(emails)
    met["pessoas_fora_do_cadastro"] = len(fora)
    met["pessoas_do_cadastro_sem_linha"] = len(faltam)
    if fora:
        achados.append(("médio", "JustificativaGerenciamento", f"{len(fora)} linha(s) com e-mail fora do cadastro ativo (justificativa sem responsável no painel)", "", "alinhar com dResponsavel", "dono da planilha"))
    if faltam:
        achados.append(("médio", "JustificativaGerenciamento", f"{len(faltam)} pessoa(s) ativa(s) do cadastro sem linha na planilha de justificativas ({ex([f'{k} {v}' for k, v in Counter(p['Função'] for p in faltam).items()])})", "", "incluir linha (sem ela, não há como justificar)", "dono da planilha"))
    # área/função divergentes
    dif = 0
    for r in regs:
        p = cad["email_m"].get(norm(n.valor(r, "Email")))
        if p and (norm(n.valor(r, "Área")) != norm(p["Área"]) or norm(n.valor(r, "Função")) != norm(p["Função"])):
            dif += 1
    if dif:
        achados.append(("baixo", "JustificativaGerenciamento", f"{dif} linha(s) com Área/Função diferente de dResponsavel (a mesma informação em dois lugares)", "", "usar só a do cadastro no modelo", "modelo"))


# ----------------------------------------------------------------------------- principal
def main():
    cfg = n.carregar_config()
    cad = cadastro(cfg)
    achados, metricas, snap = [], {}, {}
    extra_cadastro(cad, cfg, achados, metricas, snap)
    equipe_planilha2(cad, metricas)
    for fid, fcfg in cfg["fontes"].items():
        try:
            res = perfil_fonte(fid, fcfg, cad, cfg, achados, metricas, snap)
        except FileNotFoundError:
            achados.append(("bloqueia", fid, f"arquivo local não encontrado: {fcfg['arquivo']}", "", "", "usuário"))
            continue
        if not res:
            continue
        cab, regs = res
        if fid != "Ferias":
            vinculo(fid, fcfg, cab, regs, cad, cfg, achados, metricas)
        if fid == "Treinamento":
            extra_treinamento(fcfg, cab, regs, cfg, achados, metricas)
        if fid == "JustificativaGerenciamento":
            extra_justificativa(fcfg, cab, regs, cad, cfg, achados, metricas)
            extra_justificativa_cadastro(cab, regs, cad, achados, metricas)
        if fid == "InovEmpresaX/Atitude":
            extra_inova_participantes(fcfg, cad, achados, metricas)
        if fid == "Organograma":
            extra_organograma(cab, regs, cad, achados, metricas)
    saida = {"data": n.hoje().isoformat(), "achados": achados, "metricas": metricas}
    if "--snapshot" in sys.argv:
        pasta = n.RAIZ_QUALIDADE / "snapshots"
        pasta.mkdir(parents=True, exist_ok=True)
        destino = pasta / f"{n.hoje().isoformat()}.json"
        conteudo = {"data": n.hoje().isoformat(), "gerado_por": "perfil_rotina.py",
                    "_leia": "Estrutura por fonte (id = tabela do modelo). 'chaves' = sha1[:10] da chave normalizada (sem dado pessoal em claro). Compatível com drift.comparar(snap, anterior, {'abas': config['fontes'], ...}).",
                    "abas_do_arquivo": [], "abas": snap}
        destino.write_text(json.dumps(conteudo, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        saida["snapshot"] = str(destino)
    json.dump(saida, sys.stdout, ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
