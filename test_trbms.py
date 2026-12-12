#!/usr/bin/env python3
"""Tests for trbms.py.

  python3 test_trbms.py [--quick] [--basic PATH/TO/BM4.bas] [--jobs N]

1. examples      fixed expansions (the ones listed in the README)
2. basic         bm4.py against Bashicu's BASIC program (only with --basic)
3. conservative  trbms.py against bm4.py on ordinary matrices generated from (0^h)(1^h)
4. generated     properties of matrices generated from transfinite seeds:
                 M[n] < M; M[n] < M[n+1] when the last column has a parent;
                 the expected shape; no rows beyond the seed's rows
5. cofinal       for generated X < A, some n gives X <= A[n]

Exit status 0 when every test passes.
"""
import os
import random
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bm4
import trbms as T

# ---------------------------------------------------------------- 1. examples

EXAMPLES = [
    ("(0)(1…)[0]", "(0)(0)"),
    ("(0)(1…)[1]", "(0)(1)"),
    ("(0)(1…)[3]", "(0)(1,1,1)"),
    ("(0)(1…|1)[3]", "(0)(1…)(2…)(3…)"),
    ("(0)(1…|1,1)[2]", "(0)(1…|1)(2…|2)"),
    ("(0)(1…|1…)[2]", "(0)(1…|1,1)"),
    ("(0)(1…|1…|1)[2]", "(0)(1…|1…)(2…|2…)"),
    ("(0)(1…)(1…)[2]", "(0)(1…)(1,1)"),
    ("(0)(1…)(2…)[2]", "(0)(1…)(2,2)"),
    ("(0)(1…)(1,1)[2]", "(0)(1…)(1)(2,1…)(2)(3,1…)"),
    ("(0,0,0)(1,1,1)(2,1)(1,1,1)[2]", "(0)(1,1,1)(2,1)(1,1)(2,2,1)(3,2)(2,2)(3,3,1)(4,3)"),
]


def test_examples():
    bad = 0
    for lhs, want in EXAMPLES:
        got = T.show(T.expand(T.parse(lhs[: lhs.rindex("[")]), int(lhs[lhs.rindex("[") + 1:-1])))
        if got != T.show(T.parse(want)):
            bad += 1
            print(f"  FAIL {lhs} = {got}, expected {want}")
    print(f"examples: {len(EXAMPLES)} cases, {bad} failures")
    return bad == 0


# ---------------------------------------------------------------- ordinary matrices


def ordinary_cases(quick):
    """(matrix, n) pairs: matrices generated from (0^h)(1^h) by expansions with
    n <= 3, at most `cols[h]` columns, and every n <= 3 for each of them."""
    cols = {1: 10, 2: 8, 3: 7, 4: 6, 5: 5} if quick else {1: 12, 2: 10, 3: 8, 4: 7, 5: 6}
    seen = {}
    for h, cmax in cols.items():
        A = [[0] * h, [1] * h]
        frontier = [A]
        seen[bm4.show(A)] = A
        while frontier:
            nxt = []
            for M in frontier:
                for n in range(4):
                    E = bm4.expand(M, n)
                    s = bm4.show(E)
                    if E and len(E) <= cmax and s not in seen:
                        seen[s] = E
                        nxt.append(E)
            frontier = nxt
    return [(M, n) for M in seen.values() for n in range(4)]


_basic = None


def _init_basic(path):
    global _basic
    if path:
        import bm4basic
        body = bm4basic.build(path)[0]
        _basic = bm4basic.Machine(body, bm4basic.Recorder())


def _basic_chunk(cases):
    import bm4basic
    bad = []
    for M, n in cases:
        want = bm4basic.expand_basic(_basic, M, n)
        got = bm4.expand(M, n)
        if got != want:
            bad.append(f"{bm4.show(M)}[{n}]: BASIC {bm4.show(want)}, bm4.py {bm4.show(got)}")
    return len(cases), bad


def _cons_chunk(cases):
    bad = []
    for M, n in cases:
        want = bm4.expand(M, n)
        got = T.to_finite(T.expand(T.from_finite(M), n))
        if bm4.strip(got) != want:
            bad.append(f"{bm4.show(M)}[{n}]: bm4.py {bm4.show(want)}, trbms.py {bm4.show(got)}")
    return len(cases), bad


def run_chunks(pool, fn, cases, parts=64):
    res = pool.map(fn, [cases[i::parts] for i in range(parts)])
    return sum(r[0] for r in res), [b for r in res for b in r[1]]


def report(name, total, bad):
    print(f"{name}: {total} cases, {len(bad)} mismatches")
    for b in bad[:5]:
        print("  MISMATCH", b)
    return not bad


# ---------------------------------------------------------------- transfinite seeds

SEEDS = {  # rho : S_rho = (0)(1^rho)
    "w": (1, 0), "w+1": (1, 1), "w+2": (1, 2), "w+3": (1, 3),
    "w*2": (2, 0), "w*2+1": (2, 1), "w*2+2": (2, 2), "w*3": (3, 0),
}


def rows_used(M):
    best = (0, 0)
    for c in M:
        if c:
            k = len(c) - 1
            p, t = c[k]
            best = max(best, (k, float("inf") if t else len(p)))
    return best


def generate(name, depth, maxcols, walks, steps, seed):
    """Matrices below S_rho: breadth-first up to `depth` expansions with n <= 3 and at
    most `maxcols` columns, then random descents."""
    S = T.seed(*SEEDS[name])
    rng = random.Random(seed)
    seen = {T.show(S): S}
    frontier = [S]
    for _ in range(depth):
        nxt = []
        for M in frontier:
            for n in range(4):
                E = T.expand(M, n)
                s = T.show(E)
                if len(E) <= maxcols and s not in seen:
                    seen[s] = E
                    nxt.append(E)
        frontier = nxt
    for _ in range(walks):
        M = S
        for _ in range(steps):
            if len(M) <= 1:
                break
            E = T.expand(M, rng.choice([0, 0, 1, 1, 1, 2, 2, 3]))
            if len(E) > maxcols:
                E = T.expand(M, 0)
            seen.setdefault(T.show(E), E)
            M = E
    return S, list(seen.values())


def generated_job(name, depth, maxcols, walks, steps, seed):
    S, mats = generate(name, depth, maxcols, walks, steps, seed)
    top = rows_used(S)
    st = {"matrices": len(mats), "expansions": 0, "transfinite": 0, "limit": 0, "successor": 0}
    fails = {"below seed": 0, "M[n] < M": 0, "M[n] < M[n+1]": 0, "shape": 0, "rows": 0}
    ex = []
    for M in mats:
        if M is not S and T.cmp_mat(M, S) >= 0:
            fails["below seed"] += 1
        if not M:
            continue
        if any(len(c) > 1 or (c and c[0][1]) for c in M):
            st["transfinite"] += 1
        limit = T.Analysis(M).top_parent_row(len(M) - 1) is not None
        st["limit" if limit else "successor"] += 1
        prev = None
        for n in range(4):
            E = T.expand(M, n)
            st["expansions"] += 1
            checks = [("M[n] < M", T.cmp_mat(E, M) < 0),
                      ("M[n] < M[n+1]", not limit or prev is None or T.cmp_mat(prev, E) < 0),
                      ("shape", T.shape_error(E) is None),
                      ("rows", rows_used(E) <= top)]
            for key, ok in checks:
                if not ok:
                    fails[key] += 1
                    if len(ex) < 3:
                        ex.append(f"{key}: {T.show(M)}[{n}] = {T.show(E)}")
            prev = E
    return name, st, fails, ex


def cofinal_job(name, depth, maxcols, samples, seed):
    _, mats = generate(name, depth, maxcols, 0, 0, seed)
    rng = random.Random(seed)
    tested = 0
    ex = []
    gaps = 0
    while tested < samples:
        X, A = rng.choice(mats), rng.choice(mats)
        c = T.cmp_mat(X, A)
        if c == 0:
            continue
        if c > 0:
            X, A = A, X
        tested += 1
        if not any(T.cmp_mat(X, T.expand(A, n)) <= 0 for n in range(len(X) + 4)):
            gaps += 1
            if len(ex) < 3:
                ex.append(f"X = {T.show(X)}, A = {T.show(A)}")
    return name, len(mats), tested, gaps, ex


# ---------------------------------------------------------------- main


def main(argv):
    quick = "--quick" in argv
    basic = argv[argv.index("--basic") + 1] if "--basic" in argv else None
    jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else os.cpu_count()
    ok = test_examples()

    cases = ordinary_cases(quick)
    with Pool(jobs, initializer=_init_basic, initargs=(basic,)) as pool:
        if basic:
            ok &= report("basic (bm4.py vs BM4.bas)", *run_chunks(pool, _basic_chunk, cases))
        else:
            print("basic: skipped (give --basic PATH/TO/BM4.bas)")
        ok &= report("conservative (trbms.py vs bm4.py)", *run_chunks(pool, _cons_chunk, cases))

        depth, maxcols, walks, steps = (5, 12, 40, 60) if quick else (7, 16, 400, 120)
        res = pool.starmap(generated_job, [(nm, depth, maxcols, walks, steps, i)
                                           for i, nm in enumerate(SEEDS)])
        tot = {}
        for name, st, fails, ex in res:
            print(f"generated below S_{name:6s}: {st}  failures {fails}")
            for e in ex:
                print("  FAIL", e)
            ok &= not any(fails.values())
            for k, v in st.items():
                tot[k] = tot.get(k, 0) + v
        print(f"generated total: {tot}")

        depth, maxcols, samples = (5, 12, 2000) if quick else (6, 14, 20000)
        res = pool.starmap(cofinal_job, [(nm, depth, maxcols, samples, i)
                                         for i, nm in enumerate(SEEDS)])
        gaps_total = tested_total = 0
        for name, nm, tested, gaps, ex in res:
            print(f"cofinal below S_{name:6s}: {nm} matrices, {tested} pairs X < A, {gaps} gaps")
            for e in ex:
                print("  GAP", e)
            gaps_total += gaps
            tested_total += tested
        ok &= gaps_total == 0
        print(f"cofinal total: {tested_total} pairs, {gaps_total} gaps")

    print("ALL PASSED" if ok else "SOME TESTS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
