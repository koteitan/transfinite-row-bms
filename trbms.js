// Transfinite-Row Bashicu Matrix System (TRBMS): a JavaScript port of trbms.py.
// Works in the browser (global `TRBMS`) and in node (`require('./trbms.js')`).
//
// A column is an array of levels; a level is {p: [values of the first rows], t: value
// of every later row}.  Row w*k + y is row y of level k.  See README.md for the rule.
(function (root) {
  'use strict';

  function normLevel(p, t) {
    p = p.slice();
    while (p.length && p[p.length - 1] === t) p.pop();
    return { p: p, t: t };
  }

  function normCol(levels) {
    const lv = levels.map(function (l) { return normLevel(l.p, l.t); });
    while (lv.length && lv[lv.length - 1].p.length === 0 && lv[lv.length - 1].t === 0) lv.pop();
    return lv;
  }

  function val(col, k, y) {
    if (k >= col.length) return 0;
    const l = col[k];
    return y < l.p.length ? l.p[y] : l.t;
  }

  function prefixLen(col, k) {
    return k < col.length ? col[k].p.length : 0;
  }

  function bit(mask, j) {
    return ((mask >> BigInt(j)) & 1n) === 1n;
  }

  function sameMasks(a, b) {
    for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return false;
    return true;
  }

  // Parents and ancestor sets at every row; one stable row per level stands for all
  // later rows of that level.
  function Analysis(M) {
    const N = M.length;
    let K = 0;
    for (const c of M) K = Math.max(K, c.length);
    this.N = N; this.K = K; this.par = []; this.anc = []; this.stable = [];
    let prev = null;
    for (let k = 0; k < K; k++) {
      let maxp = 0;
      for (const c of M) maxp = Math.max(maxp, prefixLen(c, k));
      const P = [], A = [];
      let y = 0;
      for (;;) {
        const par = new Array(N).fill(-1);
        const anc = new Array(N).fill(0n);
        for (let i = 0; i < N; i++) {
          const v = val(M[i], k, y);
          if (v > 0) {
            for (let j = i - 1; j >= 0; j--) {
              if (prev !== null && !bit(prev[i], j)) continue;
              if (val(M[j], k, y) < v) { par[i] = j; break; }
            }
          }
          if (par[i] >= 0) anc[i] = anc[par[i]] | (1n << BigInt(par[i]));
        }
        P.push(par); A.push(anc); prev = anc;
        if (y >= Math.max(maxp, 1) && sameMasks(anc, A[A.length - 2])) break;
        y++;
      }
      this.par.push(P); this.anc.push(A); this.stable.push(y);
    }
  }

  Analysis.prototype.ancestors = function (i, k, y) {
    if (k >= this.K) return 0n;
    return this.anc[k][Math.min(y, this.stable[k])][i];
  };

  // {kind: 'succ', k, y} for the greatest row with a parent, {kind: 'limit', k} when
  // the rows with a parent are unbounded in level k, or null.
  Analysis.prototype.topParentRow = function (i) {
    for (let k = this.K - 1; k >= 0; k--) {
      const s = this.stable[k];
      if (this.par[k][s][i] >= 0) return { kind: 'limit', k: k };
      for (let y = s - 1; y >= 0; y--) {
        if (this.par[k][y][i] >= 0) return { kind: 'succ', k: k, y: y };
      }
    }
    return null;
  };

  function expand(M0, n) {
    const M = M0.map(normCol);
    const N = M.length;
    if (N === 0) return [];
    const an = new Analysis(M);
    const L = N - 1;
    const top = an.topParentRow(L);
    if (top === null) return M.slice(0, L); // case 1
    if (top.kind === 'limit') { // case 3
      const k = top.k;
      const col = M[L].slice(0, k + 1);
      const p = [];
      for (let y = 0; y < n; y++) p.push(val(M[L], k, y));
      col[k] = { p: p, t: 0 };
      return M.slice(0, L).concat([normCol(col)]);
    }
    const k0 = top.k, y0 = top.y; // case 2
    const r = an.par[k0][y0][L];
    const below = function (k, y) { return k < k0 || (k === k0 && y < y0); };
    const delta = function (k, y) { return below(k, y) ? val(M[L], k, y) - val(M[r], k, y) : 0; };
    const ascends = function (j, k, y) {
      return below(k, y) && (j === r || bit(an.ancestors(j, k, y), r));
    };
    const copy = function (j, t) {
      const C = M[j];
      const out = [];
      for (let k = 0; k < Math.max(C.length, k0 + 1); k++) {
        if (k > k0) { out.push(C[k]); continue; }
        const Y = Math.max(prefixLen(C, k), prefixLen(M[L], k), prefixLen(M[r], k),
          k < an.K ? an.stable[k] : 0, k === k0 ? y0 : 0) + 1;
        const vals = [];
        for (let y = 0; y <= Y; y++) {
          const d = ascends(j, k, y) ? delta(k, y) : 0;
          if (d < 0) throw new Error('negative Delta on an ascending entry (is the matrix generated?)');
          vals.push(val(C, k, y) + t * d);
        }
        out.push({ p: vals.slice(0, Y), t: vals[Y] });
      }
      return normCol(out);
    };
    const res = M.slice(0, r);
    for (let t = 0; t <= n; t++) for (let j = r; j < L; j++) res.push(copy(j, t));
    return res;
  }

  function showCol(c, ell) {
    if (c.length === 0) return '(0)';
    const parts = c.map(function (l) {
      let s = l.p.join(',');
      if (l.t) s = (s ? s + ',' : '') + l.t + ell;
      return s || '0';
    });
    return '(' + parts.join('|') + ')';
  }

  function show(M, ell) {
    ell = ell === undefined ? '…' : ell;
    return M.map(function (c) { return showCol(c, ell); }).join('');
  }

  // Parses "(0)(1…|1,1)[2][1]" into {matrix, brackets}.  "..." may be written for "…".
  function parse(text) {
    const s = text.replace(/\.\.\./g, '…').replace(/\s+/g, '');
    const m = /^((?:\([^()]*\))*)((?:\[\d+\])*)$/.exec(s);
    if (!m) throw new Error('cannot read the input: write columns like (0)(1…|1,1), optionally followed by [n]');
    const cols = [];
    const re = /\(([^()]*)\)/g;
    let b;
    while ((b = re.exec(m[1])) !== null) {
      const levels = b[1].split('|').map(function (part) {
        const items = part.split(',').filter(function (x) { return x !== ''; });
        let t = 0;
        if (items.length && /…$/.test(items[items.length - 1])) {
          const last = items.pop().slice(0, -1);
          if (!/^\d+$/.test(last)) throw new Error('bad entry "' + last + '…" in (' + b[1] + ')');
          t = parseInt(last, 10);
        }
        const p = items.map(function (x) {
          if (!/^\d+$/.test(x)) throw new Error('bad entry "' + x + '" in (' + b[1] + ')');
          return parseInt(x, 10);
        });
        return { p: p, t: t };
      });
      cols.push(normCol(levels));
    }
    const brackets = (m[2].match(/\d+/g) || []).map(function (x) { return parseInt(x, 10); });
    return { matrix: cols, brackets: brackets };
  }

  const api = { expand: expand, parse: parse, show: show, normCol: normCol, val: val, Analysis: Analysis };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.TRBMS = api;
})(this);
