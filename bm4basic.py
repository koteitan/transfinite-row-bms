#!/usr/bin/env python3
"""Run Bashicu's BM4 pseudo-BASIC (version of 2018-09-01) as a one-step expansion M[n].

The program is BM4.bas in https://github.com/koteitan/basmat (directory basic/).
It is not included in this repository; pass its path.

The BASIC text is parsed and translated statement by statement into Python; nothing
is rewritten by hand.  Three parts are not part of the expansion rule and are removed:
the fixed input (A=9 and the initial matrix (0..0)(1..1)), the function composition
(the `for F` loop and `print A`) and the activation A=A*A.  What remains is one
pass of the body of `for H=1 to 0 step -1` followed by that loop's `next` (H=H-1);
A plays the role of n.

BASIC semantics assumed: FOR evaluates limit and step once, runs zero times when the
start is already past the limit, NEXT adds the step and re-tests; after a loop ends
normally the variable is limit+step (so `for G=0 to A` leaves G=A+1, a zero row).
Arrays are zero-initialised.  `|` and `&` evaluate both operands (no short circuit).

Every IF records the tuple of its atomic conditions; every FOR records its trip count
and whether the body changed the loop variable (an early exit such as J=G).
"""
import re, sys

LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ARRAYS = "BCDE"
SCALARS = [x for x in LETTERS if x not in ARRAYS]


class Arr:
    __slots__ = ("d", "neg")

    def __init__(self):
        self.d = {}
        self.neg = 0

    def _chk(self, k):
        if (k < 0) if isinstance(k, int) else (k[0] < 0 or k[1] < 0):
            self.neg += 1

    def __getitem__(self, k):
        self._chk(k)
        return self.d.get(k, 0)

    def __setitem__(self, k, v):
        self._chk(k)
        self.d[k] = v


def stmts(s, ln):
    out = []
    for part in s.split(":"):
        part = part.strip()
        if part.startswith("dim "):
            out.append({"k": "dim", "ln": ln, "text": part})
        elif part.startswith("print "):
            out.append({"k": "print", "ln": ln, "text": part})
        else:
            m = re.fullmatch(r"([A-Z](?:\[[^\]]*\])?)=(.+)", part)
            assert m, (ln, part)
            out.append({"k": "let", "lhs": m[1], "rhs": m[2], "ln": ln, "text": part})
    return out


def parse(lines):
    root = []
    stack = [("root", root, None)]
    for ln, raw in enumerate(lines, 1):
        s = raw.strip()
        if not s or s.upper().startswith("REM"):
            continue
        if s.startswith("if ") and s.endswith(" then"):
            node = {"k": "if", "cond": s[3:-5], "then": [], "else": [], "ln": ln}
            stack[-1][1].append(node)
            stack.append(("then", node["then"], node))
            continue
        if s == "else":
            kind, _, node = stack.pop()
            assert kind == "then", ln
            stack.append(("else", node["else"], node))
            continue
        if s == "endif":
            assert stack.pop()[0] in ("then", "else"), ln
            continue
        if s == "next":
            assert stack.pop()[0] == "for", ln
            continue
        m = re.fullmatch(r"for ([A-Z])=(.+?) to (.+?)(?: step (.+))?", s)
        if m:
            node = {"k": "for", "var": m[1], "start": m[2], "end": m[3],
                    "step": m[4] or "1", "body": [], "ln": ln}
            stack[-1][1].append(node)
            stack.append(("for", node["body"], node))
            continue
        if s.startswith("if "):
            m = re.fullmatch(r"if (.+?) then (.+?) else (.+)", s)
            assert m, (ln, s)
            node = {"k": "if", "cond": m[1], "then": stmts(m[2], ln),
                    "else": stmts(m[3], ln), "ln": ln}
            stack[-1][1].append(node)
            continue
        stack[-1][1].extend(stmts(s, ln))
    assert len(stack) == 1, "unbalanced blocks"
    return root


def expr(e):
    e = e.strip()
    assert re.fullmatch(r"[A-Z0-9\[\],+\-* ]+", e), e
    return e


def atom(a):
    m = re.fullmatch(r"(.+?)(<|=)(.+)", a.strip())
    assert m and "<" not in m[3] and "=" not in m[3], a
    return f"({expr(m[1])}) {'<' if m[2] == '<' else '=='} ({expr(m[3])})"


def gen(nodes, ind, out, probes, ctr):
    p = "    " * ind
    for nd in nodes:
        k = nd["k"]
        if k == "let":
            out.append(f"{p}{nd['lhs']} = {expr(nd['rhs'])}")
        elif k in ("dim", "print"):
            out.append(f"{p}pass  # {nd['text']}")
        elif k == "if":
            c = nd["cond"]
            op = "|" if "|" in c else ("&" if "&" in c else "")
            parts = c.split(op) if op else [c]
            pid = f"L{nd['ln']}{op}"
            probes.append(("if", pid, [x.strip() for x in parts]))
            out.append(f"{p}if _cond('{pid}', " + ", ".join(atom(x) for x in parts) + "):")
            gen(nd["then"], ind + 1, out, probes, ctr)
            if not nd["then"]:
                out.append(p + "    pass")
            out.append(f"{p}else:")
            gen(nd["else"], ind + 1, out, probes, ctr)
            if not nd["else"]:
                out.append(p + "    pass")
        elif k == "for":
            n = ctr[0]
            ctr[0] += 1
            v = nd["var"]
            pid = f"L{nd['ln']}for{v}"
            probes.append(("for", pid, f"for {v}={nd['start']} to {nd['end']} step {nd['step']}"))
            out += [f"{p}{v} = {expr(nd['start'])}",
                    f"{p}_lim{n} = {expr(nd['end'])}; _st{n} = {expr(nd['step'])}",
                    f"{p}_tr{n} = 0; _ea{n} = False",
                    f"{p}while ({v} <= _lim{n}) if _st{n} > 0 else ({v} >= _lim{n}):",
                    f"{p}    _tr{n} += 1; _sv{n} = {v}"]
            gen(nd["body"], ind + 1, out, probes, ctr)
            out += [f"{p}    if {v} != _sv{n}: _ea{n} = True",
                    f"{p}    {v} = {v} + _st{n}",
                    f"{p}_loop('{pid}', _tr{n}, _ea{n})"]
        else:
            raise ValueError(k)


def build(path):
    """Return (body_function, python_source, probe_list) for one pass of the H loop."""
    root = parse(open(path, encoding="utf-8").read().split("\n"))
    # root = [A=9, dim, for F[...], print A]
    forF = [n for n in root if n["k"] == "for"]
    assert len(forF) == 1 and forF[0]["var"] == "F"
    inner = forF[0]["body"]
    assert [n["k"] for n in inner] == ["for", "for"] and inner[0]["var"] == "G" and inner[1]["var"] == "H"
    forG, forH = inner
    assert [s["text"] for s in forG["body"]] == ["B[1,G]=1", "C[1,G]=1"]
    assert (forH["start"], forH["end"], forH["step"]) == ("1", "0", "-1")
    hbody = forH["body"]
    assert hbody[0]["k"] == "let" and hbody[0]["text"] == "A=A*A", "activation not where expected"
    hbody = hbody[1:]  # activation removed
    src = ["def body(_vars, B, C, D, E, _cond, _loop):",
           "    " + "; ".join(f"{x} = _vars['{x}']" for x in SCALARS)]
    probes = []
    gen(hbody, 1, src, probes, [0])
    src.append("    " + "; ".join(f"_vars['{x}'] = {x}" for x in SCALARS))
    code = "\n".join(src) + "\n"
    ns = {}
    exec(compile(code, "<BM4.bas>", "exec"), ns)
    return ns["body"], code, probes


class Recorder:
    def __init__(self):
        self.conds = {}
        self.loops = {}
        self.cases = {}  # key -> number of expansions in which it occurred
        self.cur = set()

    def begin(self):
        self.cur = set()

    def end(self):
        for k in self.cur:
            self.cases[k] = self.cases.get(k, 0) + 1

    def cond(self, pid, *vals):
        key = (pid, vals)
        self.conds[key] = self.conds.get(key, 0) + 1
        self.cur.add(key)
        if pid.endswith("|"):
            return vals[0] or vals[1]
        if pid.endswith("&"):
            return vals[0] and vals[1]
        return vals[0]

    def loop(self, pid, trips, early):
        key = (pid, min(trips, 2), early)
        self.loops[key] = self.loops.get(key, 0) + 1
        self.cur.add(("loop", pid, min(trips, 2)))
        self.cur.add(("early", pid, early))

    def merge(self, other):
        for k, v in other.conds.items():
            self.conds[k] = self.conds.get(k, 0) + v
        for k, v in other.loops.items():
            self.loops[k] = self.loops.get(k, 0) + v
        for k, v in other.cases.items():
            self.cases[k] = self.cases.get(k, 0) + v


class Machine:
    """One BASIC run.  fresh=True resets every variable and array per expansion;
    fresh=False keeps scalars and C, D, E from the previous expansion, as the original
    program does from one pass of the H loop to the next."""

    def __init__(self, body, rec):
        self.body = body
        self.rec = rec
        self.reset()

    def reset(self):
        self.V = {x: 0 for x in SCALARS}
        self.C, self.D, self.E = Arr(), Arr(), Arr()

    def expand(self, cols, n, G=None, fresh=True):
        if fresh:
            self.reset()
        h = max((len(c) for c in cols), default=0)
        G = h if G is None else G
        B = Arr()
        for x, c in enumerate(cols):
            for y, v in enumerate(c):
                B[x, y] = v
        for g in range(h):  # `for G=0 to A: ...C[1,G]=1` with A = h-1
            self.C[1, g] = 1
        V = self.V
        V["A"], V["G"], V["H"] = n, G, len(cols) - 1
        negB = B.neg
        self.rec.begin()
        self.body(V, B, self.C, self.D, self.E, self.rec.cond, self.rec.loop)
        self.rec.end()
        H = V["H"] - 1  # NEXT of `for H=1 to 0 step -1`
        top = max(G, h) + 2
        res = [[B.d.get((x, y), 0) for y in range(top)] for x in range(H + 1)]
        neg = B.neg - negB + self.C.neg + self.D.neg + self.E.neg
        self.C.neg = self.D.neg = self.E.neg = 0
        return res, neg


def expand_basic(machine, M, n):
    """M[n] computed by the BASIC program, as a list of columns without zero rows."""
    res, neg = machine.expand(M, n)
    assert neg == 0, "the BASIC program read a negative index"
    return parse_mat(trim(res))


def trim(cols):
    hgt = 0
    for c in cols:
        for y, v in enumerate(c):
            if v:
                hgt = max(hgt, y + 1)
    return "".join("(" + ",".join(str(v) for v in (list(c) + [0] * hgt)[:hgt]) + ")" for c in cols)


def parse_mat(s):
    return [[int(v) for v in c.split(",")] if c else [] for c in re.findall(r"\(([^)]*)\)", s)]


if __name__ == "__main__":
    body, code, probes = build(sys.argv[1])
    print(code)
    rec = Recorder()
    mc = Machine(body, rec)
    for m in sys.argv[2:]:
        mm = re.fullmatch(r"(.*)\[(\d+)\]", m)
        res, neg = mc.expand(parse_mat(mm[1]), int(mm[2]))
        print(m, "=>", trim(res), "neg-index" if neg else "")
