[English](README.md) | [日本語](README-ja.md)

# 超限行バシク行列システム（Transfinite-Row Bashicu Matrix System, TRBMS）

TRBMS は、行番号を自然数から $\omega^2$ 未満の順序数に拡げたバシク行列システムです。

- 行がすべて有限の行列では BM4 と同じです。
- BMS 型の展開規則のまま、高階算術 $Z_\omega$ の証明論的順序数に届くことを狙っています。

強さの対応は**予想**です。新しい部分の強さも、整礎性も、ここでは証明していません。

**Web 版の展開器：** https://koteitan.github.io/transfinite-row-bms/

## 現状

| 主張 | 状態 |
|---|---|
| 行がすべて有限の行列では BM4 と同じ | 定義から成り立つ。実装は BM4 と照合済み |
| 整礎性 | 未解決 |
| $o(\omega\cdot k)=\lvert Z_{k+1}\rvert$、$\sup_{\rho\lt\omega^2}o(\rho)=\lvert Z_\omega\rvert$ | 予想 |
| 基本列付きの整礎な表記に必要な局所的性質 | 生成行列でテスト済み、違反なし |

## 背景

\_Mira\_\_\_Mira\_ 氏の[X の投稿](https://x.com/_Mira___Mira_/status/2131488735787463110)は、$Z_\omega$ までの理論の証明論的順序数を操作的に特徴づけるグラフゲームを示しています。そのうえで、「BM4 を $Z_2$ の順序数解析と認めるなら、これらのゲームも同じように認めるべきだ」と論じています。

TRBMS は逆の方向を試みます。BMS の展開規則はそのままにして、行を拡げます。

- Rachel Hunter は、生成される BM4 の行列が整列順序をなすことを証明しました（[Hunter](https://arxiv.org/abs/2307.04606)）。
- Adam P. Goucher は、その順序型が $\lvert Z_2\rvert$ であることを Lean で証明しました（[Goucher](https://github.com/apgoucher/z2_eq_bm4)）。
- hzyhhzy は、$n+1$ 行以下の行列の順序型が $\lvert\Pi^1_n\text{-CA}_0\rvert$ であることを証明しました（[proof-theoretic-ordinal-results](https://github.com/hzyhhzy/proof-theoretic-ordinal-results)）。

この結果では、行 $n$ を足すことが $\Pi^1$ 内包を 1 段足すことに当たります。

TRBMS は、すべての有限行の上に行 $\omega,\omega+1,\dots$ を足し、これを各 $\omega\cdot k$ で繰り返します。$\omega\cdot k$ 未満の行に新しい土台の理論の役割を持たせ、その上で BMS の構成をやり直すことを狙っています。1 階算術の上に 2 階の内包を積むのと同じ形です。

## 記法

行は順序数 $\rho=\omega\cdot k+y\lt\omega^2$ で、段 $k$ の行 $y$ と呼びます。

列は、行から自然数への写像 $C$ で、次の 2 つを満たすものです。

- 0 でない段は有限個である。
- 各段で、ある行から先の値は一定である。

したがって、列は無限個の行で 0 でなくても有限の対象です。

列は段を `|` で区切って書きます。段の中の `v…` は、その段の残りの行がすべて $v$ であることを表します。末尾の 0 は省きます。プログラムは `…` の代わりに `...` も受け付けます。

| 記法 | 列 |
|---|---|
| `(1,1)` | 行 0, 1 が 1 |
| `(1…)` | すべての有限行が 1 |
| `(1…\|1,1)` | すべての有限行と、行 $\omega$, $\omega+1$ が 1 |
| `(2,1…\|1…)` | 行 0 が 2、残りの有限行と段 1 のすべての行が 1 |

行列は列の有限列 $M=(C_0,\dots,C_L)$ です。

## 展開規則

BM4 の Hunter の定義 1.1 で、行を順序数に置き換え、場合を 1 つ足したものです。

**親.** 列番号 $i$ について次のように定めます。

$$P_0(i)=\max\lbrace j\lt i : C_j(0)\lt C_i(0)\rbrace$$

$$P_{\sigma+1}(i)=\max\lbrace j\in\mathrm{Anc}_\sigma(i) : C_j(\sigma+1)\lt C_i(\sigma+1)\rbrace$$

$$P_\lambda(i)=\max\lbrace j\in\textstyle\bigcap_{\sigma\lt\lambda}\mathrm{Anc}_\sigma(i) : C_j(\lambda)\lt C_i(\lambda)\rbrace\qquad(\lambda\text{ は極限})$$

- $\mathrm{Anc}_\rho(i)=\lbrace P_\rho(i),P_\rho(P_\rho(i)),\dots\rbrace$ は、$i$ の $\rho$ 行目の祖先の集合です。
- 集合が空のとき、$P_\rho(i)$ は定義されません。
- 祖先の集合は、行が上がるにつれて小さくなります。そのため極限 $\lambda$ での共通部分は、「$\lambda$ 未満のすべての行で祖先である列」の集合です。

**展開 $M[n]$.** 最後の列 $L$ について、$R=\lbrace\rho : P_\rho(L)\text{ が定義される}\rbrace$ とします。

1. **$R$ が空のとき：** $M[n]=(C_0,\dots,C_{L-1})$ です。
2. **$R$ に最大元 $m_0$ があるとき：** BM4 と同じです。
   - $r=P_{m_0}(L)$ とします。
   - $\rho\lt m_0$ では $\Delta(\rho)=C_L(\rho)-C_r(\rho)$、$\rho\ge m_0$ では $\Delta(\rho)=0$ とします。
   - 要素 $(j,\rho)$ は、$\rho\lt m_0$ かつ（$j=r$ または $r\in\mathrm{Anc}_\rho(j)$）のとき上昇します。
   - $(j,\rho)$ が上昇するとき $C_j^{(t)}(\rho)=C_j(\rho)+t\cdot\Delta(\rho)$、そうでないとき $C_j^{(t)}(\rho)=C_j(\rho)$ とします。
   - $M[n]=(C_0,\dots,C_{r-1},\ C_r^{(0)},\dots,C_{L-1}^{(0)},\ \dots,\ C_r^{(n)},\dots,C_{L-1}^{(n)})$ です。
   - $\Delta$ は無限個の行で 0 でないことがあります。
3. **$R$ が空でなく、最大元がないとき：** 新しい場合です。
   - ある $k$ について $\sup R=\omega\cdot(k+1)$ です。
   - $M[n]=(C_0,\dots,C_{L-1},C_L')$ とします。ここで、$\rho\lt\omega\cdot k+n$ では $C_L'(\rho)=C_L(\rho)$、それ以外では $C_L'(\rho)=0$ です。
   - つまり、最後の列の段 $k$ を先頭 $n$ 行で切り詰めます。

行がすべて有限なら場合 3 は起こらず、場合 1, 2 は BM4 そのものです。

**初期行列.** $S_\rho=(C_0,C_1)$ と定めます。$C_0=0$ で、$C_1(\sigma)$ は $\sigma\lt\rho$ のとき 1、それ以外は 0 です。

- 自然数 $h$ について、$S_h=(0^h)(1^h)$ は BM4 の初期行列 $A_h$ です。
- 記法では次のようになります。
  - $S_\omega$ は `(0)(1…)`
  - $S_{\omega+2}$ は `(0)(1…|1,1)`
  - $S_{\omega\cdot2}$ は `(0)(1…|1…)`

**順序.** 行列は辞書式に比べます。列は左から、列の中では行の小さい順に比べます。生成される BM4 の行列では、この順序は展開による順序と一致します（Hunter の系 2.4）。TRBMS でこの一致が成り立つかは証明していません。

## 強さ

$o(\rho)$ を、$S_\rho$ から 1 回以上の展開で得られる行列全体の順序型とします。

| 初期行列 | $o(\rho)$ | 状態 |
|---|---|---|
| $S_{n+2}=(0^{n+2})(1^{n+2})$ | $\lvert\Pi^1_n\text{-CA}_0\rvert$ | 定理（hzyhhzy） |
| $S_\omega$ = `(0)(1…)` | $\lvert Z_2\rvert$ | 定理（Hunter, Goucher） |
| $S_{\omega\cdot k}$ = `(0)(1…\|…\|1…)`（$k$ 段） | $\lvert Z_{k+1}\rvert$ | 予想 |
| すべての $\rho\lt\omega^2$ | $\lvert Z_\omega\rvert$ | 予想 |

$\omega\cdot k$ と $\omega\cdot(k+1)$ の間の行には、名前のある理論を対応させていません。「有限の場合と同じく、行 $\omega\cdot k+n$ が内包を 1 段足す」という素朴な対応は、土台の部分で合わないからです。

たとえば、3 階の対象に対する算術的内包 $\Pi^2_0\text{-CA}_0$ は、2 階の文について $Z_2$ 上保存的です。論法は $\mathrm{ACA}_0$ が PA 上保存的であるのと同じで、$Z_2$ のモデルを定義可能なクラスで拡大します。したがって、その順序数は $\lvert Z_2\rvert=o(\omega)$ になるはずです。一方で $o(\omega+1)\gt o(\omega)$ です。

## 展開の例

| 展開 | 結果 |
|---|---|
| `(0)(1…)[n]` | `(0)(1,…,1)`（1 が $n$ 個、BM4 の初期行列 $A_n$） |
| `(0)(1…\|1)[3]` | `(0)(1…)(2…)(3…)` |
| `(0)(1…\|1,1)[2]` | `(0)(1…\|1)(2…\|2)` |
| `(0)(1…\|1…)[2]` | `(0)(1…\|1,1)`（場合 3） |
| `(0)(1…\|1…\|1)[2]` | `(0)(1…\|1…)(2…\|2…)` |
| `(0)(1…)(1…)[2]` | `(0)(1…)(1,1)`（場合 3） |
| `(0)(1…)(1,1)[2]` | `(0)(1…)(1)(2,1…)(2)(3,1…)` |
| `(0,0,0)(1,1,1)(2,1)(1,1,1)[2]` | `(0)(1,1,1)(2,1)(1,1)(2,2,1)(3,2)(2,2)(3,3,1)(4,3)`（BM4 と同じ） |

## 使い方

Python 3 だけで動きます。追加のパッケージは要りません。

```
$ python3 trbms.py '(0)(1…|1)[3]' '(0)(1...|1,1)[2][1]'
(0)(1…)(2…)(3…)
(0)(1…|1)(2…|1)
$ python3 trbms.py --ascii '(0)(1…|1…)[2]'
(0)(1...|1,1)
```

- `trbms.expand(M, n)` は列のリストを受け取ります。
- `trbms.parse` と `trbms.show` は記法との相互変換をします。
- `trbms.seed(k, y)` は $S_{\omega\cdot k+y}$ を返します。

| ファイル | 内容 |
|---|---|
| `trbms.py` | 展開規則、順序、記法 |
| `bm4.py` | Hunter の定義 1.1 から `trbms.py` とは独立に書いた BM4。テスト用 |
| `bm4basic.py` | バシク氏の疑似 BASIC による BM4 のプログラムを Python に翻訳し、1 回の展開として実行する |
| `test_trbms.py` | テスト |
| `index.html`、`main.js`、`style.css` | Web 版の展開器 |
| `trbms.js` | 展開規則の JavaScript 版。展開器用に `trbms.py` を移植したもの |

## テスト

```
$ python3 test_trbms.py [--quick] [--basic PATH/TO/BM4.bas] [--jobs N]
```

- `--basic` には、バシク氏の BM4 のプログラム（[koteitan/basmat](https://github.com/koteitan/basmat) の `basic/BM4.bas`）を渡します。
- `bm4basic.py` は、固定の入力、関数合成、活性化関数 $A\mapsto A^2$ を取り除き、残りを 1 回の展開として実行します。
- 通常の行列は、$(0^h)(1^h)$（$h=1,\dots,5$）から $n\le3$ の展開で生成します。列数には上限を設けます。
- 超限の初期行列には $S_\rho$（$\rho=\omega,\ \omega+1,\ \omega+2,\ \omega+3,\ \omega\cdot2,\ \omega\cdot2+1,\ \omega\cdot2+2,\ \omega\cdot3$）を使います。

全体を実行した結果：

| テスト | 規模 | 違反 |
|---|---|---|
| 固定の例 | 11 | 0 |
| `bm4.py` と `BM4.bas` の一致 | 33,440 回の展開 | 0 |
| 通常の行列での `trbms.py` と `bm4.py` の一致 | 33,440 回の展開 | 0 |
| 超限の初期行列から生成した行列で $M[n]\lt M$ | 118,656 行列、474,592 回の展開 | 0 |
| 最後の列に親があるとき $M[n]\lt M[n+1]$ | 同上 | 0 |
| $M[n]$ の形（列 0 は 0、各列の 0 でない行は下から連続、0 でない要素は親を持つ） | 同上 | 0 |
| $M[n]$ が初期行列の使わない行を使わない | 同上 | 0 |
| すき間がない（生成された $X\lt A$ に対し、ある $n$ で $X\le A[n]$） | 160,000 組 | 0 |

これらは局所的な性質です。有限列の辞書式順序はそれだけでは整礎でないので、テストは整礎性を示しません。

## 未解決の問題

1. **整礎性：** Hunter の証明を、行についての超限帰納法に拡げる必要があります。Hunter の証明は順序の一致（系 2.4）を使っており、ここではその一致も未解決です。
2. **下界 $\lvert Z_{k+1}\rvert\le o(\omega\cdot k)$：** Goucher による「証明から初期行列と展開への変換」を拡げるのが一つの方法です。
3. **上界 $o(\omega\cdot k)\le\lvert Z_{k+1}\rvert$：** $Z_{k+1}$ が各切片の整礎性を証明する必要があります。hzyhhzy は、行 $r$ を $L$ の階層の間の $\Sigma_{r+1}$-初等性と読んでいます。$\omega$ 以上の行には、高い型の対象を含む同種の読み方が必要です。
4. **強さが足りない可能性：** $\omega$ 以上の行は、$\lvert Z_2\rvert$ の上で BMS の構成を 1 回やり直すだけで、$\lvert Z_3\rvert$ に届かないかもしれません。設計の根拠は、「2 階の内包が 1 階算術を拡げる仕方」との類推だけです。

## 出典とライセンス

- 展開規則は、Hunter の定義 1.1 を拡張したものです（[Hunter](https://arxiv.org/abs/2307.04606)）。`bm4.py` はその定義を実装したもので、他のプロジェクトのコードは含みません。
- `bm4basic.py` は、バシク氏の BM4 のプログラムを実行します。そのプログラムはこのリポジトリに含めていません（[koteitan/basmat](https://github.com/koteitan/basmat) を参照）。
- `.github/workflows/deploy.yml` は、[actions/starter-workflows](https://github.com/actions/starter-workflows) の `pages/static.yml` を改変したものです。原著作物は Copyright (c) 2020 GitHub で、MIT ライセンスです。ライセンス文はそのファイルの先頭にあります。
- [Goucher のリポジトリ](https://github.com/apgoucher/z2_eq_bm4)、[hzyhhzy のリポジトリ](https://github.com/hzyhhzy/proof-theoretic-ordinal-results)、[BMS-Well-Ordering-Lean](https://github.com/EgoFakeFantasy/BMS-Well-Ordering-Lean) のコードは含みません。これらは結果を引用しているだけです。
