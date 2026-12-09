"""Simulador mínimo (aproximado) de definições do Power Automate, só para conferir a lógica das expressões.
Não substitui teste no serviço: o comportamento real das funções pode diferir em bordas."""
import datetime as dt
import json
import re
import urllib.parse

EAGER = False


# ------------------------------------------------------------ parser de expressões
class P:
    def __init__(self, s):
        self.s, self.i = s, 0

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in " \t\r\n":
            self.i += 1

    def peek(self):
        self.ws()
        return self.s[self.i] if self.i < len(self.s) else ""

    def expr(self):
        self.ws()
        c = self.s[self.i]
        if c == "'":
            self.i += 1
            out = []
            while True:
                j = self.s.index("'", self.i)
                out.append(self.s[self.i:j])
                if j + 1 < len(self.s) and self.s[j + 1] == "'":
                    out.append("'")
                    self.i = j + 2
                else:
                    self.i = j + 1
                    break
            node = ("lit", "".join(out))
        elif c.isdigit() or (c == "-" and self.s[self.i + 1].isdigit()):
            m = re.match(r"-?\d+(\.\d+)?", self.s[self.i:])
            self.i += m.end()
            node = ("lit", float(m.group()) if "." in m.group() else int(m.group()))
        else:
            m = re.match(r"[A-Za-z_][A-Za-z0-9_]*", self.s[self.i:])
            name = m.group()
            self.i += m.end()
            if name in ("true", "false", "null") and self.peek() != "(":
                node = ("lit", {"true": True, "false": False, "null": None}[name])
            else:
                assert self.peek() == "(", (name, self.s[self.i:self.i + 30])
                self.i += 1
                args = []
                if self.peek() != ")":
                    while True:
                        args.append(self.expr())
                        if self.peek() == ",":
                            self.i += 1
                            continue
                        break
                assert self.peek() == ")", self.s[self.i:self.i + 40]
                self.i += 1
                node = ("call", name, args)
        while True:
            c = self.peek()
            if c == "?" and self.s[self.i + 1] == "[":
                self.i += 2
                k = self.expr()
                assert self.peek() == "]"
                self.i += 1
                node = ("idx", node, k)
            elif c == "[":
                self.i += 1
                k = self.expr()
                assert self.peek() == "]"
                self.i += 1
                node = ("idx", node, k)
            else:
                return node


def parse(s):
    p = P(s)
    n = p.expr()
    p.ws()
    assert p.i == len(s), ("sobra", s[p.i:p.i + 50])
    return n


NET = [("yyyy", "%Y"), ("MM", "%m"), ("dd", "%d"), ("HH", "%H"), ("mm", "%M"), ("ss", "%S")]


def fmt_data(d, f):
    for a, b in NET:
        f = f.replace(a, b)
    return d.strftime(f)


def to_dt(x):
    x = str(x).replace("Z", "")
    x = re.sub(r"\.\d+$", "", x)
    return dt.datetime.fromisoformat(x)


def _mais_meses(d, n):
    m = d.month - 1 + n
    return d.replace(year=d.year + m // 12, month=m % 12 + 1, day=1) if d.day == 1 else (_ for _ in ()).throw(ValueError("dia"))


def iso(d):
    return d.strftime("%Y-%m-%dT%H:%M:%S.0000000")


def fmt_num(v, f, loc=None):
    if f == "0":
        return str(int(round(v)))
    if f == "N2":
        s = f"{v:,.2f}"
        return s.replace(",", "X").replace(".", ",").replace("X", ".") if loc == "pt-BR" else s
    raise ValueError(f)


def tostr(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "True" if v else "False"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return str(v)


class Ctx:
    def __init__(self, motor):
        self.m = motor
        self.item = None

    def ev(self, n):
        t = n[0]
        if t == "lit":
            return n[1]
        if t == "idx":
            base = self.ev(n[1])
            k = self.ev(n[2])
            if base is None:
                return None
            if isinstance(base, list):
                return base[k] if isinstance(k, int) and k < len(base) else None
            return base.get(k) if isinstance(base, dict) else None
        name, args = n[1], n[2]
        if name == "if":
            c = self.ev(args[0])
            assert isinstance(c, bool), ("if com não booleano", c)
            if EAGER:  # pior caso: avalia as duas pontas
                a, b = self.ev(args[1]), self.ev(args[2])
                return a if c else b
            return self.ev(args[1] if c else args[2])
        v = [self.ev(x) for x in args]
        m = self.m
        F = {
            "concat": lambda *a: "".join(tostr(x) for x in a),
            "equals": lambda a, b: a == b,
            "empty": lambda a: a is None or (len(a) == 0 if isinstance(a, (str, list, dict)) else (_ for _ in ()).throw(TypeError(f"empty({a!r})"))),
            "not": lambda a: not a,
            "and": lambda *a: all(a),
            "or": lambda *a: any(a),
            "greater": lambda a, b: a > b,
            "lessOrEquals": lambda a, b: a <= b,
            "trim": lambda a: a.strip(" \t\r\n "),
            "string": tostr,
            "replace": lambda s, a, b: s.replace(a, b),
            "toUpper": lambda s: s.upper(),
            "toLower": lambda s: s.lower(),
            "decodeUriComponent": urllib.parse.unquote,
            "split": lambda s, d: s.split(d),
            "first": lambda a: (a[0] if a else None),
            "last": lambda a: (a[-1] if a else None),
            "length": len,
            "contains": lambda a, x: x in a,
            "createArray": lambda *a: list(a),
            "int": lambda s: int(str(s)),
            "float": lambda s: float(str(s)),
            "substring": lambda s, i, n: (s[i:i + n] if i + n <= len(s) and n >= 0 else (_ for _ in ()).throw(ValueError(f"substring({s!r},{i},{n})"))),
            "take": lambda x, k: x[:k],
            "max": max, "sub": lambda a, b: a - b, "add": lambda a, b: a + b,
            "json": json.loads,
            "startsWith": lambda s, x: s.startswith(x),
            "endsWith": lambda s, x: s.endswith(x),
            "greaterOrEquals": lambda a, b: a >= b,
            "dayOfMonth": lambda ts: to_dt(ts).day,
            "addToTime": lambda ts, n, u: iso(_mais_meses(to_dt(ts), n)) if u == "Month" else (_ for _ in ()).throw(ValueError(u)),
            "addDays": lambda ts, d, f=None: (fmt_data(to_dt(ts) + dt.timedelta(days=d), f) if f else iso(to_dt(ts) + dt.timedelta(days=d))),
            "startOfMonth": lambda ts: iso(to_dt(ts).replace(day=1, hour=0, minute=0, second=0)),
            "formatDateTime": lambda ts, f: fmt_data(to_dt(ts), f),
            "convertFromUtc": lambda ts, tz, f=None: (fmt_data(to_dt(ts) - dt.timedelta(hours=3), f) if f else iso(to_dt(ts) - dt.timedelta(hours=3))),
            "utcNow": lambda: m.agora,
            "formatNumber": fmt_num,
            "addProperty": lambda o, k, val: {**o, k: val},
            "union": lambda a, b: [x for i, x in enumerate(a + b) if x not in (a + b)[:i]],
            "join": lambda a, d: d.join(tostr(x) for x in a),
            "item": lambda: self.item,
            "items": lambda nome: m.laco[nome],
            "outputs": lambda nome: m.saida(nome),
            "body": lambda nome: m.corpo(nome),
            "variables": lambda nome: m.vars[nome],
            "result": lambda nome: m.resultado(nome),
            "actions": lambda nome: {"status": m.status.get(nome), **({"error": {"message": m.erros[nome]}} if nome in m.erros else {})},
            "workflow": lambda: {"name": "fluxo-x", "tags": {"environmentName": "amb-x"}, "run": {"name": "exec-1"}},
        }
        if name not in F:
            raise KeyError(f"função não simulada: {name}")
        return F[name](*v)


def avaliar(valor, ctx):
    if isinstance(valor, str):
        if valor.startswith("@") and not valor.startswith("@{"):
            return ctx.ev(parse(valor[1:]))
        if "@{" in valor:
            out, i = [], 0
            while True:
                j = valor.find("@{", i)
                if j < 0:
                    out.append(valor[i:])
                    break
                out.append(valor[i:j])
                # acha o } que fecha, respeitando strings
                k, prof, dentro = j + 2, 1, False
                while True:
                    ch = valor[k]
                    if ch == "'":
                        dentro = not dentro
                    elif not dentro and ch == "{":
                        prof += 1
                    elif not dentro and ch == "}":
                        prof -= 1
                        if prof == 0:
                            break
                    k += 1
                out.append(tostr(ctx.ev(parse(valor[j + 2:k]))))
                i = k + 1
            return "".join(out)
        return valor
    if isinstance(valor, dict):
        return {k: avaliar(v, ctx) for k, v in valor.items()}
    if isinstance(valor, list):
        return [avaliar(v, ctx) for v in valor]
    return valor


def cond(expr, ctx):
    if isinstance(expr, str):
        return avaliar(expr, ctx)
    (op, args), = expr.items()
    if op == "and":
        return all(cond(a, ctx) for a in args)
    if op == "or":
        return any(cond(a, ctx) for a in args)
    if op == "not":
        return not cond(args, ctx)
    a, b = (avaliar(x, ctx) for x in args)
    return {"equals": a == b, "greater": a > b}[op]


class Terminar(Exception):
    def __init__(self, status):
        self.status = status


class Motor:
    def __init__(self, definicao, conectores, agora):
        self.d = definicao
        self.con = conectores
        self.agora = agora
        self.out, self.status, self.vars, self.laco, self.filhos = {}, {}, {}, {}, {}
        self.emails, self.posts, self.erros = [], [], {}

    def saida(self, n):
        return self.out.get(n)

    def corpo(self, n):
        o = self.out.get(n)
        return o.get("body") if isinstance(o, dict) and "body" in o and self.tipo.get(n) == "OpenApiConnection" else o

    def resultado(self, n):
        return [{"name": k, "status": self.status.get(k)} for k in self.filhos[n]]

    def rodar(self):
        self.tipo = {}
        try:
            self.nivel(self.d["actions"])
            return self._status_nivel(self.d["actions"])
        except Terminar as t:
            return t.status

    def _terminais(self, acoes):
        usados = {d for a in acoes.values() for d in (a.get("runAfter") or {})}
        return [self.status.get(n) for n in acoes if n not in usados]

    def nivel(self, acoes):
        feitos = set()
        pend = list(acoes)
        while pend:
            for n in pend:
                ra = acoes[n].get("runAfter") or {}
                if all(d in feitos for d in ra):
                    break
            else:
                raise RuntimeError("ciclo")
            pend.remove(n)
            feitos.add(n)
            ra = acoes[n].get("runAfter") or {}
            if all(self.status.get(d) in est for d, est in ra.items()):
                self.exec(n, acoes[n])
            else:
                self.status[n] = "Skipped"
        return self._status_nivel(acoes)

    def _status_nivel(self, acoes):
        """Estado do nível pelas ações terminais (que nenhuma irmã cita em runAfter). Terminal Failed/TimedOut = falha.
        Terminal Skipped conta como falha se foi pulada por causa de uma falha anterior (revisão v2, C1)."""
        def efetivo(n, vistos=()):
            st = self.status.get(n)
            if st in ("Failed", "TimedOut"):
                return "Failed"
            if st == "Skipped":
                preds = [d for d in (acoes[n].get("runAfter") or {}) if d not in vistos]
                return "Failed" if any(efetivo(d, vistos + (n,)) == "Failed" for d in preds) else "Succeeded"
            return "Succeeded"
        usados = {d for a in acoes.values() for d in (a.get("runAfter") or {})}
        terminais = [n for n in acoes if n not in usados]
        return "Failed" if any(efetivo(n) == "Failed" for n in terminais) else "Succeeded"

    def exec(self, n, a):
        t = a["type"]
        self.tipo[n] = t
        ctx = Ctx(self)
        try:
            if n in getattr(self, "forcar", ()):
                raise RuntimeError(f"falha forçada em {n}")
            if t == "Compose":
                self.out[n] = avaliar(a["inputs"], ctx)
            elif t == "InitializeVariable":
                v = a["inputs"]["variables"][0]
                self.vars[v["name"]] = avaliar(v["value"], ctx)
            elif t == "SetVariable":
                self.vars[a["inputs"]["name"]] = avaliar(a["inputs"]["value"], ctx)
            elif t == "AppendToArrayVariable":
                self.vars[a["inputs"]["name"]].append(avaliar(a["inputs"]["value"], ctx))
            elif t == "AppendToStringVariable":
                self.vars[a["inputs"]["name"]] += avaliar(a["inputs"]["value"], ctx)
            elif t == "IncrementVariable":
                self.vars[a["inputs"]["name"]] += avaliar(a["inputs"]["value"], ctx)
            elif t in ("Select", "Query"):
                origem = avaliar(a["inputs"]["from"], ctx)
                res = []
                for it in origem:
                    ctx.item = it
                    if t == "Select":
                        res.append(avaliar(a["inputs"]["select"], ctx))
                    elif avaliar(a["inputs"]["where"], ctx):
                        res.append(it)
                self.out[n] = res
            elif t == "Table":
                linhas = avaliar(a["inputs"]["from"], ctx)
                cols = list(linhas[0]) if linhas else []
                self.out[n] = ("<table><thead><tr>" + "".join(f"<th>{c}</th>" for c in cols) + "</tr></thead><tbody>"
                               + "".join("<tr>" + "".join(f"<td>{tostr(r.get(c))}</td>" for c in cols) + "</tr>" for r in linhas)
                               + "</tbody></table>")
            elif t == "Scope":
                self.filhos[n] = list(a["actions"])
                if self.nivel(a["actions"]) == "Failed":
                    raise RuntimeError("escopo falhou")
            elif t == "If":
                ramo = a["actions"] if cond(a["expression"], ctx) else (a.get("else") or {}).get("actions", {})
                if self.nivel(ramo) == "Failed":
                    raise RuntimeError("condição falhou")
            elif t == "Foreach":
                falhou = False
                for it in avaliar(a["foreach"], ctx):
                    self.laco[n] = it
                    if self.nivel(a["actions"]) == "Failed":
                        falhou = True
                if falhou:
                    raise RuntimeError("laço falhou")
            elif t == "Terminate":
                self.status[n] = "Succeeded"
                raise Terminar(a["inputs"]["runStatus"])
            elif t == "OpenApiConnection":
                op = a["inputs"]["host"]["operationId"]
                params = avaliar(a["inputs"]["parameters"], ctx)
                self.out[n] = self.con(self, n, op, params)
            else:
                raise KeyError(t)
            self.status[n] = "Succeeded"
        except Terminar:
            raise
        except Exception as e:  # noqa
            self.status[n] = "Failed"
            self.out[n] = {"erro": repr(e)}
            self.erros[n] = str(e)
            if getattr(self, "verbose", True) and t not in ("Scope", "If", "Foreach"):
                print(f"   ! {n} falhou: {e!r}")
