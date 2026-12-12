#!/usr/bin/env python3
"""Transfinite-Row Bashicu Matrix System (TRBMS).

Rows are indexed by the ordinals below w^2.  Row w*k + y is row y of level k.

A column is a finite tuple of levels.  A level is a pair (prefix, tail): row y of the
level holds prefix[y] for y < len(prefix) and `tail` for every later row.  A column can
therefore be nonzero on infinitely many rows and still be a finite object.

Expansion rule (Hunter's Definition 1.1 of BM4, with rows replaced by ordinals):

  parent at row 0        : the nearest column to the left with a smaller value;
  parent at row s+1      : the nearest row-s ancestor with a smaller value;
  parent at a limit row l: the nearest column that is an ancestor at every row
                           below l, with a smaller value at l.

  Let m0 be the greatest row at which the last column has a parent.
  1. The last column has no parent: delete it.
  2. m0 exists: r = parent of the last column at m0; Delta = (last column) - (column r)
     below m0, and 0 from m0 on; entry (j, row) of the bad part ascends when row < m0
     and (j = r or r is a row ancestor of j); M[n] = G + B_0 + ... + B_n, where
     B_t adds t*Delta to the ascending entries of B_0.  This is BM4 when all rows
     are finite.
  3. The rows at which the last column has a parent are unbounded in level k, and it
     has no parent above level k: M[n] cuts level k of the last column to its first
     n rows.
"""
import re
import sys

# ---------------------------------------------------------------- representation


def norm_level(prefix, tail):
    p = list(prefix)
    while p and p[-1] == tail:
        p.pop()
    return (tuple(p), tail)


def norm_col(levels):
    lv = [norm_level(p, t) for p, t in levels]
    while lv and lv[-1] == ((), 0):
        lv.pop()
    return tuple(lv)


def val(col, k, y):
    """Value of a column at row w*k + y."""
    if k >= len(col):
        return 0
    p, t = col[k]
    return p[y] if y < len(p) else t


def prefix_len(col, k):
    return len(col[k][0]) if k < len(col) else 0


# ---------------------------------------------------------------- parents


class Analysis:
    """Parents and ancestor sets at every row of a matrix.

    Ancestor sets only shrink from one row to the next.  Once every column is
    constant in a level and the ancestor sets repeat, all later rows of that level
    behave the same, so one stable row per level stands for all of them.
    """

    def __init__(self, M):
        self.M = M
        N = len(M)
        K = max((len(c) for c in M), default=0)
        self.N, self.K = N, K
        self.par, self.anc, self.stable = [], [], []
        prev = None  # ancestor sets (bit masks) at the previous row; None before row 0
        for k in range(K):
            maxp = max((prefix_len(c, k) for c in M), default=0)
            P, A = [], []
            y = 0
            while True:
                par = [None] * N
                anc = [0] * N
                for i in range(N):
                    v = val(M[i], k, y)
                    if v > 0:
                        if prev is None:
                            cand = range(i - 1, -1, -1)
                        else:
                            cand = [j for j in range(i - 1, -1, -1) if prev[i] >> j & 1]
                        for j in cand:
                            if val(M[j], k, y) < v:
                                par[i] = j
                                break
                    if par[i] is not None:
                        anc[i] = anc[par[i]] | (1 << par[i])
                P.append(par)
                A.append(anc)
                prev = anc
                if y >= max(maxp, 1) and anc == A[-2]:
                    break
                y += 1
            self.par.append(P)
            self.anc.append(A)
            self.stable.append(y)

    def parent(self, i, k, y):
        if k >= self.K:
            return None
        return self.par[k][min(y, self.stable[k])][i]

    def ancestors(self, i, k, y):
        """Bit mask of the row-(w*k+y) ancestors of column i."""
        if k >= self.K:
            return 0
        return self.anc[k][min(y, self.stable[k])][i]

    def top_parent_row(self, i):
        """("succ", k, y) for the greatest row w*k+y with a parent, ("limit", k) when
        the rows with a parent are unbounded in level k, or None."""
        for k in reversed(range(self.K)):
            s = self.stable[k]
            if self.par[k][s][i] is not None:
                return ("limit", k)
            for y in reversed(range(s)):
                if self.par[k][y][i] is not None:
                    return ("succ", k, y)
        return None


# ---------------------------------------------------------------- expansion


def expand(M, n):
    """M[n] for a matrix M (a list of columns) and a natural number n."""
    M = [norm_col(c) for c in M]
    N = len(M)
    if N == 0:
        return []
    an = Analysis(M)
    L = N - 1
    top = an.top_parent_row(L)
    if top is None:  # case 1
        return M[:L]
    if top[0] == "limit":  # case 3
        k = top[1]
        col = list(M[L])[: k + 1]
        col[k] = (tuple(val(M[L], k, y) for y in range(n)), 0)
        return M[:L] + [norm_col(col)]
    _, k0, y0 = top  # case 2
    r = an.par[k0][y0][L]

    def below(k, y):
        return (k, y) < (k0, y0)

    def delta(k, y):
        return val(M[L], k, y) - val(M[r], k, y) if below(k, y) else 0

    def ascends(j, k, y):
        return below(k, y) and (j == r or (an.ancestors(j, k, y) >> r & 1) == 1)

    def copy(j, t):
        C = M[j]
        out = []
        for k in range(max(len(C), k0 + 1)):
            if k > k0:
                out.append(C[k])
                continue
            # every row from Y on behaves like row Y
            Y = max(prefix_len(C, k), prefix_len(M[L], k), prefix_len(M[r], k),
                    an.stable[k] if k < an.K else 0, y0 if k == k0 else 0) + 1
            vals = []
            for y in range(Y + 1):
                d = delta(k, y) if ascends(j, k, y) else 0
                assert d >= 0, "negative Delta on an ascending entry"
                vals.append(val(C, k, y) + t * d)
            out.append((tuple(vals[:Y]), vals[Y]))
        return norm_col(out)

    res = M[:r]
    for t in range(n + 1):
        res += [copy(j, t) for j in range(r, L)]
    return res


# ---------------------------------------------------------------- order


def cmp_col(a, b):
    for k in range(max(len(a), len(b))):
        Y = max(prefix_len(a, k), prefix_len(b, k))
        for y in range(Y + 1):
            x, z = val(a, k, y), val(b, k, y)
            if x != z:
                return -1 if x < z else 1
    return 0


def cmp_mat(A, B):
    """Lexicographic comparison: columns from the left, rows in increasing order."""
    for a, b in zip(A, B):
        c = cmp_col(a, b)
        if c:
            return c
    return (len(A) > len(B)) - (len(A) < len(B))


# ---------------------------------------------------------------- seeds


def seed(k, y):
    """S_rho = (0)(1^rho) for rho = w*k + y: the second column is 1 on the rows below rho."""
    return [(), norm_col([((), 1)] * k + [((1,) * y, 0)])]


# ---------------------------------------------------------------- notation


def show_col(c, ellipsis="…"):
    if not c:
        return "(0)"
    parts = []
    for p, t in c:
        s = ",".join(map(str, p))
        if t:
            s = (s + "," if s else "") + f"{t}{ellipsis}"
        parts.append(s if s else "0")
    return "(" + "|".join(parts) + ")"


def show(M, ellipsis="…"):
    return "".join(show_col(c, ellipsis) for c in M)


def parse(s):
    """Parse e.g. "(0)(1…|1,1)" or "(0)(1...|1,1)"."""
    s = s.replace("...", "…")
    cols = []
    for body in re.findall(r"\(([^)]*)\)", s):
        levels = []
        for part in body.split("|"):
            items = [x.strip() for x in part.split(",") if x.strip() != ""]
            tail = 0
            if items and items[-1].endswith("…"):
                tail = int(items.pop()[:-1])
            levels.append((tuple(int(x) for x in items), tail))
        cols.append(norm_col(levels))
    return cols


def from_finite(cols):
    """An ordinary BMS matrix (list of lists) as a TRBMS matrix."""
    return [norm_col([(tuple(c), 0)]) for c in cols]


def to_finite(M):
    """A TRBMS matrix whose rows are all finite, as a list of lists."""
    out = []
    for c in M:
        if len(c) > 1 or (c and c[0][1] != 0):
            raise ValueError("the matrix uses a transfinite row")
        out.append(list(c[0][0]) if c else [])
    return out


# ---------------------------------------------------------------- invariants


def shape_error(M):
    """None for a matrix of the expected shape, else a description: column 0 is zero,
    the nonzero rows of each column form an initial segment, and every nonzero entry
    has a parent."""
    if M and M[0]:
        return "column 0 is not zero"
    for c in M:
        for k, (p, t) in enumerate(c):
            if any(v <= 0 for v in p):
                return "a zero below a nonzero entry"
            if k < len(c) - 1 and t == 0:
                return "a level above a finite level"
    an = Analysis(M)
    for i, c in enumerate(M):
        for k in range(len(c)):
            for y in range(an.stable[k] + 1):
                if val(c, k, y) > 0 and an.parent(i, k, y) is None:
                    return f"entry without a parent at column {i}, row w*{k}+{y}"
    return None


# ---------------------------------------------------------------- command line


def main(argv):
    ascii_out = False
    args = []
    for a in argv:
        if a == "--ascii":
            ascii_out = True
        else:
            args.append(a)
    if not args:
        print("usage: trbms.py [--ascii] 'MATRIX[n][m]...' ...\n"
              "  e.g.  trbms.py '(0)(1…|1)[3]'   ('...' may be written for '…')")
        return 1
    ell = "..." if ascii_out else "…"
    for a in args:
        m = re.fullmatch(r"(.*?)((?:\[\d+\])*)", a.strip())
        M = parse(m[1])
        for n in re.findall(r"\[(\d+)\]", m[2]):
            M = expand(M, int(n))
        print(show(M, ell))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
