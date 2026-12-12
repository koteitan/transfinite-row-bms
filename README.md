[English](README.md) | [日本語](README-ja.md)

# Transfinite-Row Bashicu Matrix System (TRBMS)

TRBMS is a Bashicu matrix system whose rows are indexed by the ordinals below $\omega^2$ instead of the natural numbers. On matrices whose rows are all finite it is BM4. The aim is a BMS-style expansion rule whose strength reaches the proof-theoretic ordinal of higher-order arithmetic $Z_\omega$.

The calibration is a **conjecture**. Nothing about the strength of the new part is proved here, and neither is its well-foundedness.

**Expander on the web:** https://koteitan.github.io/transfinite-row-bms/

## Status

| claim | status |
|---|---|
| identical to BM4 on matrices whose rows are all finite | holds by the definition; the implementation is tested against BM4 |
| well-founded | open |
| $o(\omega\cdot k)=\lvert Z_{k+1}\rvert$ and $\sup_{\rho\lt\omega^2}o(\rho)=\lvert Z_\omega\rvert$ | conjecture |
| local properties of a well-founded notation with fundamental sequences | tested on generated matrices, no failure |

## Background

A [post on X by \_Mira\_\_\_Mira\_](https://x.com/_Mira___Mira_/status/2131488735787463110) presents graph games that characterize the proof-theoretic ordinals of theories up to $Z_\omega$ operationally. The post argues that anyone who accepts BM4 as an ordinal analysis of $Z_2$ should accept these games in the same way.

TRBMS tries the other direction: it keeps the expansion rule of BMS and extends the rows.

- Rachel Hunter proved that the generated BM4 matrices are well-ordered ([Hunter](https://arxiv.org/abs/2307.04606)).
- Adam P. Goucher proved in Lean that their order type is $\lvert Z_2\rvert$ ([Goucher](https://github.com/apgoucher/z2_eq_bm4)).
- hzyhhzy proved that the matrices with at most $n+1$ rows have order type $\lvert\Pi^1_n\text{-CA}_0\rvert$ ([proof-theoretic-ordinal-results](https://github.com/hzyhhzy/proof-theoretic-ordinal-results)).

In that result, adding the row $n$ adds one level of $\Pi^1$ comprehension. TRBMS adds rows $\omega,\omega+1,\dots$ above all finite rows, and repeats this for every $\omega\cdot k$. The rows below $\omega\cdot k$ are meant to play the role of a new base theory. The construction of BMS is meant to be repeated on top of that base, in the way that second-order comprehension is built on top of first-order arithmetic.

## Notation

A row is an ordinal $\rho=\omega\cdot k+y\lt\omega^2$, called row $y$ of level $k$.

A column is a map $C$ from the rows to the natural numbers such that:
- only finitely many levels are nonzero;
- in each level, the values are constant from some row on.

So a column can be nonzero on infinitely many rows and is still a finite object.

Columns are written with levels separated by `|`. In a level, `v…` means that every later row of that level holds $v$, and trailing zeros are omitted. The programs also accept `...` for `…`.

| written | column |
|---|---|
| `(1,1)` | 1 on rows 0 and 1 |
| `(1…)` | 1 on every finite row |
| `(1…\|1,1)` | 1 on every finite row and on rows $\omega$ and $\omega+1$ |
| `(2,1…\|1…)` | 2 on row 0, 1 on the other finite rows and on every row of level 1 |

A matrix is a finite sequence of columns $M=(C_0,\dots,C_L)$.

## Expansion rule

The rule is Hunter's Definition 1.1 of BM4, with the rows replaced by ordinals and one new case.

**Parents.** For a column index $i$:

$$P_0(i)=\max\lbrace j\lt i : C_j(0)\lt C_i(0)\rbrace$$

$$P_{\sigma+1}(i)=\max\lbrace j\in\mathrm{Anc}_\sigma(i) : C_j(\sigma+1)\lt C_i(\sigma+1)\rbrace$$

$$P_\lambda(i)=\max\lbrace j\in\textstyle\bigcap_{\sigma\lt\lambda}\mathrm{Anc}_\sigma(i) : C_j(\lambda)\lt C_i(\lambda)\rbrace\qquad(\lambda\text{ a limit})$$

Here $\mathrm{Anc}_\rho(i)=\lbrace P_\rho(i),P_\rho(P_\rho(i)),\dots\rbrace$ is the set of row-$\rho$ ancestors of $i$. $P_\rho(i)$ is undefined when the set is empty.

The ancestor sets shrink as the row grows. For a limit $\lambda$, the intersection is therefore the set of columns that are ancestors at every row below $\lambda$.

**Expansion $M[n]$.** Let $R=\lbrace\rho : P_\rho(L)\text{ is defined}\rbrace$ for the last column $L$.

1. **$R$ is empty.** Then $M[n]=(C_0,\dots,C_{L-1})$.
2. **$R$ has a greatest element $m_0$.** This case is BM4.
   - Let $r=P_{m_0}(L)$.
   - Let $\Delta(\rho)=C_L(\rho)-C_r(\rho)$ for $\rho\lt m_0$, and $\Delta(\rho)=0$ for $\rho\ge m_0$.
   - The entry $(j,\rho)$ ascends when $\rho\lt m_0$ and ($j=r$ or $r\in\mathrm{Anc}_\rho(j)$).
   - Let $C_j^{(t)}(\rho)=C_j(\rho)+t\cdot\Delta(\rho)$ when $(j,\rho)$ ascends, and $C_j^{(t)}(\rho)=C_j(\rho)$ otherwise.
   - Then $M[n]=(C_0,\dots,C_{r-1},\ C_r^{(0)},\dots,C_{L-1}^{(0)},\ \dots,\ C_r^{(n)},\dots,C_{L-1}^{(n)})$.
   - $\Delta$ may be nonzero on infinitely many rows.
3. **$R$ is nonempty and has no greatest element.** This is the new case.
   - Then $\sup R=\omega\cdot(k+1)$ for some $k$.
   - $M[n]=(C_0,\dots,C_{L-1},C_L')$, where $C_L'(\rho)=C_L(\rho)$ for $\rho\lt\omega\cdot k+n$ and $C_L'(\rho)=0$ otherwise.
   - That is, level $k$ of the last column is cut to its first $n$ rows.

When every row is finite, case 3 cannot occur and cases 1 and 2 are BM4 word for word.

**Seeds.** $S_\rho=(C_0,C_1)$ with $C_0=0$, $C_1(\sigma)=1$ for $\sigma\lt\rho$, and $C_1(\sigma)=0$ otherwise. For a natural number $h$, $S_h=(0^h)(1^h)$ is the BM4 seed $A_h$. In the notation:
- $S_\omega$ = `(0)(1…)`
- $S_{\omega+2}$ = `(0)(1…|1,1)`
- $S_{\omega\cdot2}$ = `(0)(1…|1…)`

**Order.** Matrices are compared lexicographically: columns from the left, and within a column, rows in increasing order. For generated BM4 matrices this order agrees with the order given by expansion (Hunter, Corollary 2.4). For TRBMS this agreement is not proved.

## Strength

Let $o(\rho)$ be the order type of the matrices obtained from $S_\rho$ by one or more expansions.

| seed | $o(\rho)$ | status |
|---|---|---|
| $S_{n+2}=(0^{n+2})(1^{n+2})$ | $\lvert\Pi^1_n\text{-CA}_0\rvert$ | theorem (hzyhhzy) |
| $S_\omega$ = `(0)(1…)` | $\lvert Z_2\rvert$ | theorem (Hunter, Goucher) |
| $S_{\omega\cdot k}$ = `(0)(1…\|…\|1…)` ($k$ levels) | $\lvert Z_{k+1}\rvert$ | conjecture |
| all $\rho\lt\omega^2$ | $\lvert Z_\omega\rvert$ | conjecture |

The rows between $\omega\cdot k$ and $\omega\cdot(k+1)$ are not matched with named theories here. The simplest guess, that row $\omega\cdot k+n$ adds one level of comprehension as in the finite case, does not fit the base.

For example, arithmetical comprehension for third-order objects, $\Pi^2_0\text{-CA}_0$, is conservative over $Z_2$ for second-order sentences. The argument is the one that makes $\mathrm{ACA}_0$ conservative over PA: a model of $Z_2$ is expanded by its definable classes. So it should have the ordinal $\lvert Z_2\rvert=o(\omega)$, while $o(\omega+1)\gt o(\omega)$.

## Examples

| expansion | result |
|---|---|
| `(0)(1…)[n]` | `(0)(1,…,1)` with $n$ ones, the BM4 seed $A_n$ |
| `(0)(1…\|1)[3]` | `(0)(1…)(2…)(3…)` |
| `(0)(1…\|1,1)[2]` | `(0)(1…\|1)(2…\|2)` |
| `(0)(1…\|1…)[2]` | `(0)(1…\|1,1)` (case 3) |
| `(0)(1…\|1…\|1)[2]` | `(0)(1…\|1…)(2…\|2…)` |
| `(0)(1…)(1…)[2]` | `(0)(1…)(1,1)` (case 3) |
| `(0)(1…)(1,1)[2]` | `(0)(1…)(1)(2,1…)(2)(3,1…)` |
| `(0,0,0)(1,1,1)(2,1)(1,1,1)[2]` | `(0)(1,1,1)(2,1)(1,1)(2,2,1)(3,2)(2,2)(3,3,1)(4,3)`, as in BM4 |

## Usage

Python 3, no packages.

```
$ python3 trbms.py '(0)(1…|1)[3]' '(0)(1...|1,1)[2][1]'
(0)(1…)(2…)(3…)
(0)(1…|1)(2…|1)
$ python3 trbms.py --ascii '(0)(1…|1…)[2]'
(0)(1...|1,1)
```

`trbms.expand(M, n)` takes a list of columns. `trbms.parse` and `trbms.show` convert to and from the notation, and `trbms.seed(k, y)` gives $S_{\omega\cdot k+y}$.

| file | content |
|---|---|
| `trbms.py` | the expansion rule, the order and the notation |
| `bm4.py` | BM4 written from Hunter's Definition 1.1, independently of `trbms.py`, for the tests |
| `bm4basic.py` | translates Bashicu's BM4 program in pseudo-BASIC into Python and runs one expansion |
| `test_trbms.py` | the tests |
| `index.html`, `main.js`, `style.css` | the expander on the web |
| `trbms.js` | the expansion rule in JavaScript, a port of `trbms.py` for the expander |

## Tests

```
$ python3 test_trbms.py [--quick] [--basic PATH/TO/BM4.bas] [--jobs N]
```

`--basic` takes Bashicu's BM4 program, `basic/BM4.bas` in [koteitan/basmat](https://github.com/koteitan/basmat). `bm4basic.py` removes the fixed input, the function composition and the activation $A\mapsto A^2$, and runs the rest as one expansion.

The ordinary matrices of the tests are generated from $(0^h)(1^h)$, $h=1,\dots,5$, by expansions with $n\le3$ and a bound on the number of columns. The transfinite seeds are $S_\rho$ for $\rho=\omega,\ \omega+1,\ \omega+2,\ \omega+3,\ \omega\cdot2,\ \omega\cdot2+1,\ \omega\cdot2+2,\ \omega\cdot3$.

Results of the full run:

| test | size | failures |
|---|---|---|
| fixed examples | 11 | 0 |
| `bm4.py` against `BM4.bas` | 33,440 expansions | 0 |
| `trbms.py` against `bm4.py` on ordinary matrices | 33,440 expansions | 0 |
| $M[n]\lt M$ on matrices generated from the transfinite seeds | 118,656 matrices, 474,592 expansions | 0 |
| $M[n]\lt M[n+1]$ when the last column has a parent | same | 0 |
| shape of $M[n]$: column 0 is zero, the nonzero rows of a column form an initial segment, every nonzero entry has a parent | same | 0 |
| $M[n]$ uses no row that the seed does not use | same | 0 |
| no gap: for generated $X\lt A$ there is an $n$ with $X\le A[n]$ | 160,000 pairs | 0 |

These are local properties. A lexicographic order on finite sequences is not well-founded by itself, so the tests do not show well-foundedness.

## Open problems

1. **Well-foundedness.** Hunter's proof would have to be extended by transfinite induction on the rows. Hunter's proof uses the order agreement (Corollary 2.4), and that agreement is also open here.
2. **Lower bound** $\lvert Z_{k+1}\rvert\le o(\omega\cdot k)$. One way is to extend Goucher's translation of proofs into seeds and expansions.
3. **Upper bound** $o(\omega\cdot k)\le\lvert Z_{k+1}\rvert$. $Z_{k+1}$ would have to prove the well-foundedness of every initial segment. hzyhhzy reads row $r$ as $\Sigma_{r+1}$-elementarity between levels of $L$. The rows from $\omega$ on would need a reading of the same kind that involves higher-type objects.
4. **The strength may be too low.** The rows from $\omega$ on may repeat the construction of BMS only once above $\lvert Z_2\rvert$, and fail to reach $\lvert Z_3\rvert$. The only support for the design is the analogy with how second-order comprehension extends first-order arithmetic.

## Sources and licenses

- The expansion rule extends Hunter's Definition 1.1 ([Hunter](https://arxiv.org/abs/2307.04606)). `bm4.py` implements that definition; no code of other projects is included in it.
- `bm4basic.py` runs Bashicu's BM4 program, which is not included here; see [koteitan/basmat](https://github.com/koteitan/basmat).
- `.github/workflows/deploy.yml` is adapted from the starter workflow `pages/static.yml` of [actions/starter-workflows](https://github.com/actions/starter-workflows), Copyright (c) 2020 GitHub, under the MIT License. The license text is at the top of that file.
- No code from [Goucher's repository](https://github.com/apgoucher/z2_eq_bm4), [hzyhhzy's repository](https://github.com/hzyhhzy/proof-theoretic-ordinal-results) or [BMS-Well-Ordering-Lean](https://github.com/EgoFakeFantasy/BMS-Well-Ordering-Lean) is included. They are cited for their results.
