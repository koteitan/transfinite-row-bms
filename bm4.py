#!/usr/bin/env python3
"""Reference implementation of BM4 (Hunter, Definition 1.1), for ordinary matrices.

It is written independently of trbms.py and is used to test that TRBMS agrees with
BM4 on matrices whose rows are all finite.

A matrix is a list of columns; a column is a list of natural numbers (row 0 first).
Zero rows at the bottom are removed after an expansion.
"""


def height(M):
    return max((len(c) for c in M), default=0)


def at(M, i, y):
    c = M[i]
    return c[y] if y < len(c) else 0


def parents(M):
    """P[y][i] = parent of column i at row y, or None."""
    N, h = len(M), height(M)
    P = []
    for y in range(h):
        row = []
        for i in range(N):
            p = None
            if y == 0:
                j = i - 1
                while j >= 0:
                    if at(M, j, 0) < at(M, i, 0):
                        p = j
                        break
                    j -= 1
            else:
                j = P[y - 1][i]  # walk the row-(y-1) ancestors, nearest first
                while j is not None:
                    if at(M, j, y) < at(M, i, y):
                        p = j
                        break
                    j = P[y - 1][j]
            row.append(p)
        P.append(row)
    return P


def is_ancestor(P, y, a, j):
    """Whether column a is a row-y ancestor of column j."""
    k = P[y][j]
    while k is not None:
        if k == a:
            return True
        k = P[y][k]
    return False


def strip(M):
    h = 0
    for c in M:
        for y, v in enumerate(c):
            if v:
                h = max(h, y + 1)
    return [(list(c) + [0] * h)[:h] for c in M]


def expand(M, n):
    M = strip(M)
    if not M:
        return []
    L = len(M) - 1
    P = parents(M)
    rows = [y for y in range(height(M)) if P[y][L] is not None]
    if not rows:
        return M[:L]
    m0 = max(rows)
    r = P[m0][L]
    delta = [at(M, L, y) - at(M, r, y) if y < m0 else 0 for y in range(height(M))]
    asc = [[y < m0 and (j == r or is_ancestor(P, y, r, j)) for y in range(height(M))]
           for j in range(len(M))]
    out = [list(c) for c in M[:r]]
    for t in range(n + 1):
        for j in range(r, L):
            out.append([at(M, j, y) + (t * delta[y] if asc[j][y] else 0)
                        for y in range(height(M))])
    return strip(out)


def show(M):
    return "".join("(" + ",".join(map(str, c)) + ")" for c in M)


if __name__ == "__main__":
    import re
    import sys
    for a in sys.argv[1:]:
        m = re.fullmatch(r"(.*?)((?:\[\d+\])*)", a.strip())
        M = [[int(v) for v in c.split(",")] for c in re.findall(r"\(([^)]*)\)", m[1])]
        for n in re.findall(r"\[(\d+)\]", m[2]):
            M = expand(M, int(n))
        print(show(M))
