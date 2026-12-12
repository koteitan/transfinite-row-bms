// UI of the TRBMS expander.  The expansion itself is in trbms.js.
(function () {
  'use strict';

  const KEY = 'trbms-ui';
  const state = JSON.parse(localStorage.getItem(KEY) || '{}');
  function save(patch) {
    Object.assign(state, patch);
    localStorage.setItem(KEY, JSON.stringify(state));
  }

  const TEXT = {
    ja: {
      dark: 'ダークモード',
      ascii: '… を ... で出力',
      lang: '言語',
      source: 'ソースと説明 (GitHub)',
      expand: '展開',
      toInput: '出力を入力へ',
      notation: '列は段を | で区切ります。段の中の v… は、その段の残りの行がすべて v であることを表します（... とも書けます）。行 ω·k + y は段 k の行 y です。入力の末尾に [n] を書くと、展開器の [N] の前に順に適用します。',
      examplesTitle: '例（クリックで入力）：',
      warning: '展開器は入力が初期行列から生成される行列かどうかを確かめません。',
      inputPlaceholder: '行列　例: (0)(1…|1,1)',
      outputPlaceholder: '展開の結果',
      badBracket: 'エラー: [N] には 0 以上の整数を入れてください',
      tooBig: 'エラー: 結果が大きすぎます（列数 ',
      error: 'エラー: ',
    },
    en: {
      dark: 'Dark mode',
      ascii: 'Write … as ...',
      lang: 'Language',
      source: 'Source and description (GitHub)',
      expand: 'Expand',
      toInput: 'Output to input',
      notation: 'Levels of a column are separated by |. In a level, v… means that every later row of the level holds v (... is also accepted). Row ω·k + y is row y of level k. Brackets [n] at the end of the input are applied in order before the [N] of the expander.',
      examplesTitle: 'Examples (click to load):',
      warning: 'The expander does not check that the input is generated from a seed.',
      inputPlaceholder: 'matrix, e.g. (0)(1…|1,1)',
      outputPlaceholder: 'result of the expansion',
      badBracket: 'error: [N] must be a natural number',
      tooBig: 'error: the result is too large (columns: ',
      error: 'error: ',
    },
  };

  const $ = function (id) { return document.getElementById(id); };
  const input = $('input'), output = $('output'), bracket = $('bracket');
  const MAX_COLUMNS = 100000;

  function lang() { return state.lang === 'en' ? 'en' : 'ja'; }
  function t(key) { return TEXT[lang()][key]; }

  function applyLang() {
    document.documentElement.lang = lang();
    document.querySelectorAll('[data-i18n]').forEach(function (el) {
      el.textContent = t(el.dataset.i18n);
    });
    input.placeholder = t('inputPlaceholder');
    output.placeholder = t('outputPlaceholder');
    $('opt-lang').value = lang();
  }

  function applyDark() {
    const dark = state.dark !== false; // default: dark
    document.documentElement.classList.toggle('dark', dark);
    document.documentElement.classList.toggle('light', !dark);
    $('opt-dark').checked = dark;
  }

  function run() {
    const text = input.value;
    const nText = bracket.value.trim();
    save({ input: text, bracket: nText });
    try {
      const parsed = TRBMS.parse(text);
      let M = parsed.matrix;
      const steps = parsed.brackets.slice();
      if (nText !== '') {
        if (!/^\d+$/.test(nText)) { output.value = t('badBracket'); save({ output: output.value }); return; }
        steps.push(parseInt(nText, 10));
      }
      for (const n of steps) {
        if (M.length * (n + 1) > MAX_COLUMNS) {
          output.value = t('tooBig') + '> ' + MAX_COLUMNS + ')';
          save({ output: output.value });
          return;
        }
        M = TRBMS.expand(M, n);
      }
      output.value = TRBMS.show(M, state.ascii ? '...' : '…');
    } catch (e) {
      output.value = t('error') + e.message;
    }
    save({ output: output.value });
  }

  // menu
  const menuButton = $('menu-button'), menuPanel = $('menu-panel');
  menuButton.addEventListener('click', function (ev) {
    ev.stopPropagation();
    menuPanel.hidden = !menuPanel.hidden;
    menuButton.setAttribute('aria-expanded', String(!menuPanel.hidden));
  });
  document.addEventListener('click', function (ev) {
    if (!menuPanel.hidden && !$('menu').contains(ev.target)) {
      menuPanel.hidden = true;
      menuButton.setAttribute('aria-expanded', 'false');
    }
  });
  $('opt-dark').addEventListener('change', function (ev) { save({ dark: ev.target.checked }); applyDark(); });
  $('opt-ascii').addEventListener('change', function (ev) {
    save({ ascii: ev.target.checked });
    if (output.value && !/^(エラー|error)/.test(output.value)) {
      output.value = ev.target.checked ? output.value.replace(/…/g, '...') : output.value.replace(/\.\.\./g, '…');
      save({ output: output.value });
    }
  });
  $('opt-lang').addEventListener('change', function (ev) { save({ lang: ev.target.value }); applyLang(); });

  // actions
  $('expand').addEventListener('click', run);
  bracket.addEventListener('keydown', function (ev) { if (ev.key === 'Enter') run(); });
  input.addEventListener('keydown', function (ev) {
    if (ev.key === 'Enter' && (ev.ctrlKey || ev.metaKey)) { ev.preventDefault(); run(); }
  });
  input.addEventListener('input', function () { save({ input: input.value }); });
  bracket.addEventListener('input', function () { save({ bracket: bracket.value }); });
  $('to-input').addEventListener('click', function () {
    if (!output.value || /^(エラー|error)/.test(output.value)) return;
    input.value = output.value;
    save({ input: input.value });
    input.focus();
  });
  document.querySelectorAll('#examples a').forEach(function (a) {
    a.addEventListener('click', function (ev) {
      ev.preventDefault();
      input.value = a.dataset.m;
      save({ input: input.value });
    });
  });

  // restore
  input.value = state.input !== undefined ? state.input : '(0)(1…|1,1)';
  bracket.value = state.bracket !== undefined ? state.bracket : '2';
  output.value = state.output || '';
  $('opt-ascii').checked = !!state.ascii;
  applyDark();
  applyLang();
})();
