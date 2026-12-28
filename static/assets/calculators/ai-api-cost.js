/* StackBrief — AI API Token & Cost Comparison Calculator (tech.koreainsuranceinfo.com)
   - 100% client-side: no network calls, no cookies, no localStorage.
   - Rate sources (standard pay-as-you-go list prices, USD per 1M tokens),
     checked against each provider's official pricing page on December 28, 2026:
       OpenAI    https://developers.openai.com/api/docs/pricing
       Anthropic https://platform.claude.com/docs/en/about-claude/pricing
       Google    https://ai.google.dev/gemini-api/docs/pricing
       xAI       https://docs.x.ai/docs/models
   - Core math: AIAPICostCalc.calc({inputTokens, outputTokens, requestsPerDay})
     Monthly cost = (inputTokens / 1e6 * inputRate) + (outputTokens / 1e6 * outputRate)
     Annual cost  = monthly * 12
     Per 1,000 requests = monthly / (requestsPerDay * 30) * 1000
   - Exposed on window.AIAPICostCalc for unit tests. */
(function (root) {
  'use strict';

  var DAYS_PER_MONTH = 30;
  var VERIFIED = 'December 28, 2026';

  var PROVIDERS = {
    openai: {
      name: 'OpenAI',
      source: 'https://developers.openai.com/api/docs/pricing',
      sourceLabel: 'OpenAI API pricing'
    },
    anthropic: {
      name: 'Anthropic',
      source: 'https://platform.claude.com/docs/en/about-claude/pricing',
      sourceLabel: 'Claude Platform pricing'
    },
    google: {
      name: 'Google',
      source: 'https://ai.google.dev/gemini-api/docs/pricing',
      sourceLabel: 'Gemini Developer API pricing'
    },
    xai: {
      name: 'xAI',
      source: 'https://docs.x.ai/docs/models',
      sourceLabel: 'xAI Models & pricing'
    }
  };

  /* Standard pay-as-you-go list prices in USD per 1M tokens (verified Dec 28, 2026). */
  var MODELS = [
    /* OpenAI — Standard tier, short context (prompts up to 272,000 input tokens) */
    { id: 'gpt-6-3-astra', provider: 'openai', name: 'GPT-6.3 Astra', input: 8.00, output: 40.00, note: '' },
    { id: 'gpt-6-2-sol', provider: 'openai', name: 'GPT-6.2 Sol', input: 2.00, output: 10.00, note: '' },
    { id: 'gpt-6-1-terra', provider: 'openai', name: 'GPT-6.1 Terra', input: 1.00, output: 5.00, note: '' },
    { id: 'gpt-6-luna', provider: 'openai', name: 'GPT-6 Luna', input: 0.10, output: 0.50, note: '' },

    /* Anthropic — Claude Platform standard rates */
    { id: 'claude-fable-5-2', provider: 'anthropic', name: 'Claude Fable 5.2', input: 8.00, output: 40.00, note: '' },
    { id: 'claude-opus-5-6', provider: 'anthropic', name: 'Claude Opus 5.6', input: 4.00, output: 20.00, note: '' },
    { id: 'claude-sonnet-5-6', provider: 'anthropic', name: 'Claude Sonnet 5.6', input: 2.00, output: 10.00, note: '' },
    { id: 'claude-haiku-5-5', provider: 'anthropic', name: 'Claude Haiku 5.5', input: 0.10, output: 0.50, note: 'Prompts up to 100K tokens; over 100K: $0.50 / $2.50' },

    /* Google — Gemini Developer API paid tier, Standard */
    { id: 'gemini-4-carbon', provider: 'google', name: 'Gemini 4 Carbon', input: 4.00, output: 20.00, note: 'No free tier' },
    { id: 'gemini-4-neon', provider: 'google', name: 'Gemini 4 Neon', input: 3.00, output: 15.00, note: 'No free tier' },
    { id: 'gemini-4-helium', provider: 'google', name: 'Gemini 4 Helium', input: 1.50, output: 7.50, note: 'Free tier available' },
    { id: 'gemini-3-8-flash', provider: 'google', name: 'Gemini 3.8 Flash', input: 0.75, output: 3.75, note: 'Through Dec 31, 2026; $1.50 / $7.50 from Jan 1, 2027' },
    { id: 'gemini-3-5-flash-lite', provider: 'google', name: 'Gemini 3.5 Flash-Lite', input: 0.30, output: 2.50, note: 'Free tier available' },

    /* xAI */
    { id: 'grok-4-7', provider: 'xai', name: 'Grok 4.7', input: 2.00, output: 6.00, note: '500K context' }
  ];

  var DEFAULTS = { inputTokens: 15000000, outputTokens: 3000000, requestsPerDay: 100 };
  var LIMITS = { tokensMax: 1000000000000, reqMin: 1, reqMax: 10000000 };
  var ERROR_TEXT = 'Enter token totals from 0 to 1,000,000,000,000, and requests per day from 1 to 10,000,000.';

  /* ---- formatting helpers ---- */

  function round2(x) {
    var scaled = Number(x) * 100;
    if (!isFinite(scaled)) return 0;
    var r = Math.round(scaled + (scaled >= 0 ? 1e-7 : -1e-7));
    return r === 0 ? 0 : r / 100;
  }

  function formatUSD(value) {
    var v = round2(Number(value) || 0);
    var neg = v < 0;
    v = Math.abs(v);
    var parts = v.toFixed(2).split('.');
    var whole = parts[0];
    var out = '';
    var count = 0;
    for (var i = whole.length - 1; i >= 0; i--) {
      out = whole.charAt(i) + out;
      count += 1;
      if (count % 3 === 0 && i > 0) out = ',' + out;
    }
    return (neg ? '-$' : '$') + out + '.' + parts[1];
  }

  function formatRate(value) {
    var v = Number(value) || 0;
    return '$' + v.toFixed(2);
  }

  function formatInt(value) {
    var n = Math.round(Number(value) || 0);
    var s = String(Math.abs(n));
    var out = '';
    var count = 0;
    for (var i = s.length - 1; i >= 0; i--) {
      out = s.charAt(i) + out;
      count += 1;
      if (count % 3 === 0 && i > 0) out = ',' + out;
    }
    return (n < 0 ? '-' : '') + out;
  }

  function formatPercent(value, digits) {
    var d = typeof digits === 'number' ? digits : 1;
    var v = Number(value) || 0;
    var f = Math.pow(10, d);
    return (Math.round((v + 1e-9) * f) / f).toFixed(d) + '%';
  }

  function escHtml(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  /* ---- parsing & validation ---- */

  function parseNumber(raw) {
    if (typeof raw === 'number') return isFinite(raw) ? raw : NaN;
    var s = String(raw == null ? '' : raw).trim().replace(/,/g, '').replace(/\s+/g, '');
    if (s === '') return NaN;
    if (!/^\d+(\.\d+)?$/.test(s)) return NaN;
    return parseFloat(s);
  }

  function validate(input) {
    var inp = parseNumber(input && input.inputTokens);
    var out = parseNumber(input && input.outputTokens);
    var req = parseNumber(input && input.requestsPerDay);
    var errors = {};
    if (!isFinite(inp) || inp < 0 || inp > LIMITS.tokensMax) errors.inputTokens = true;
    if (!isFinite(out) || out < 0 || out > LIMITS.tokensMax) errors.outputTokens = true;
    if (!isFinite(req) || req < LIMITS.reqMin || req > LIMITS.reqMax) errors.requestsPerDay = true;
    var ok = !errors.inputTokens && !errors.outputTokens && !errors.requestsPerDay;
    return { ok: ok, errors: errors, inputTokens: inp, outputTokens: out, requestsPerDay: req };
  }

  /* ---- core calculation ---- */

  function calc(input) {
    var v = validate(input || {});
    if (!v.ok) {
      return { ok: false, error: ERROR_TEXT, errors: v.errors };
    }

    var inp = v.inputTokens;
    var out = v.outputTokens;
    var req = v.requestsPerDay;
    var reqMonth = req * DAYS_PER_MONTH;

    var rows = MODELS.map(function (m, idx) {
      var monthly = round2((inp / 1e6) * m.input + (out / 1e6) * m.output);
      var annual = round2(monthly * 12);
      var per1000 = round2((monthly / reqMonth) * 1000);
      return {
        id: m.id,
        provider: m.provider,
        providerName: PROVIDERS[m.provider].name,
        providerSource: PROVIDERS[m.provider].source,
        name: m.name,
        inputRate: m.input,
        outputRate: m.output,
        note: m.note,
        monthly: monthly,
        annual: annual,
        per1000: per1000,
        _idx: idx
      };
    });

    rows.sort(function (a, b) {
      if (a.monthly !== b.monthly) return a.monthly - b.monthly;
      return a._idx - b._idx;
    });

    var minMonthly = rows[0].monthly;
    var maxMonthly = rows[rows.length - 1].monthly;
    var noUsage = maxMonthly === 0;

    var cheapest = noUsage ? [] : rows.filter(function (r) { return Math.abs(r.monthly - minMonthly) < 1e-9; });
    var priciest = noUsage ? [] : rows.filter(function (r) { return Math.abs(r.monthly - maxMonthly) < 1e-9; });

    var cheapestIds = {};
    for (var i = 0; i < cheapest.length; i++) cheapestIds[cheapest[i].id] = true;

    var savings = round2(maxMonthly - minMonthly);
    var savingsPct = maxMonthly > 0 ? (savings / maxMonthly) * 100 : 0;
    var maxAnnual = round2(maxMonthly * 12);

    return {
      ok: true,
      inputTokens: inp,
      outputTokens: out,
      requestsPerDay: req,
      requestsPerMonth: reqMonth,
      rows: rows,
      cheapest: cheapest,
      cheapestIds: cheapestIds,
      priciest: priciest,
      minMonthly: minMonthly,
      maxMonthly: maxMonthly,
      maxAnnual: maxAnnual,
      savings: savings,
      savingsPct: savingsPct,
      noUsage: noUsage,
      modelCount: MODELS.length,
      providerCount: 4
    };
  }

  function joinNames(list, sep) {
    var s = sep || ' and ';
    if (!list || !list.length) return '';
    if (list.length === 1) return list[0];
    if (list.length === 2) return list[0] + s + list[1];
    return list.slice(0, -1).join(', ') + s + list[list.length - 1];
  }

  function cheapestNames(r) {
    if (r.noUsage) return 'No usage entered';
    return joinNames(r.cheapest.map(function (m) { return m.name; }));
  }

  function describeResult(r) {
    if (r.noUsage) {
      return 'All ' + MODELS.length + ' models cost $0.00 with no tokens entered — add your monthly token volume to compare.';
    }
    var who = joinNames(r.cheapest.map(function (m) { return m.name; }));
    var verb = r.cheapest.length === 1 ? ' is' : ' are';
    var tied = r.cheapest.length > 1 ? ' tied as' : '';
    return who + verb + tied + ' the cheapest at your volume — ' +
      formatInt(r.inputTokens) + ' input + ' + formatInt(r.outputTokens) + ' output tokens per month.';
  }

  function buildNote(r) {
    if (r.noUsage) {
      return 'Enter your input and output token totals above to estimate a monthly bill. Based on a 30-day month and published standard list prices.';
    }
    return 'Based on ' + formatInt(r.inputTokens) + ' input tokens and ' + formatInt(r.outputTokens) +
      ' output tokens per month, with ' + formatInt(r.requestsPerDay) + ' requests/day over a 30-day month. ' +
      'Bars use a linear scale — the longest bar is the most expensive model (' + formatUSD(r.maxMonthly) + ').';
  }

  /* ---- HTML builders (used by the browser; the page is also server pre-rendered) ---- */

  function buildRowsHtml(r) {
    var html = '';
    for (var i = 0; i < r.rows.length; i++) {
      var m = r.rows[i];
      var isLow = !!r.cheapestIds[m.id];
      var badge = isLow ? ' <span class="ai-badge">Lowest</span>' : '';
      var note = m.note ? '<span class="ai-model-note">' + escHtml(m.note) + '</span>' : '';
      html += '<tr class="ai-row' + (isLow ? ' is-lowest' : '') + '" data-model="' + escHtml(m.id) + '">' +
        '<th scope="row">' +
        '<span class="ai-model-name">' + escHtml(m.name) + badge + '</span>' +
        '<span class="ai-model-sub"><a href="' + escHtml(m.providerSource) + '" target="_blank" rel="noopener noreferrer">' + escHtml(m.providerName) + '</a>' + note + '</span>' +
        '</th>' +
        '<td class="num">' + formatRate(m.inputRate) + '</td>' +
        '<td class="num">' + formatRate(m.outputRate) + '</td>' +
        '<td class="num">' + formatUSD(m.monthly) + '</td>' +
        '<td class="num">' + formatUSD(m.annual) + '</td>' +
        '<td class="num">' + formatUSD(m.per1000) + '</td>' +
        '</tr>';
    }
    return html;
  }

  function buildBarsHtml(r) {
    var html = '';
    var max = r.maxMonthly;
    for (var i = 0; i < r.rows.length; i++) {
      var m = r.rows[i];
      var isLow = !!r.cheapestIds[m.id];
      var pct = max > 0 ? Math.max(1.2, Math.min(100, (m.monthly / max) * 100)) : 0;
      var badge = isLow ? '<span class="ai-badge">Lowest</span>' : '';
      html += '<li class="ai-bar-row' + (isLow ? ' is-lowest' : '') + '" data-model="' + escHtml(m.id) + '">' +
        '<span class="ai-bar-label"><span class="ai-bar-name">' + escHtml(m.name) + '</span>' + badge +
        '<span class="ai-bar-provider">' + escHtml(m.providerName) + '</span></span>' +
        '<span class="ai-bar-track" aria-hidden="true"><span class="ai-bar-fill" style="width:' + pct.toFixed(2) + '%"></span></span>' +
        '<span class="ai-bar-value">' + formatUSD(m.monthly) + '</span>' +
        '</li>';
    }
    return html;
  }

  /* ---- browser page controller ---- */

  function byId(id) {
    return typeof document !== 'undefined' ? document.getElementById(id) : null;
  }

  function setText(el, text) {
    if (el) el.textContent = text;
  }

  function cheapestRateNote(r) {
    if (r.noUsage) return 'Enter a token volume to compare';
    var first = r.cheapest[0];
    var same = r.cheapest.every(function (m) {
      return m.inputRate === first.inputRate && m.outputRate === first.outputRate;
    });
    if (same) return 'Rate: ' + formatRate(first.inputRate) + ' input / ' + formatRate(first.outputRate) + ' output per 1M tokens';
    return 'Tied across different per-token rates at your input/output mix';
  }

  function initPage() {
    var form = byId('ai-form');
    if (!form) return;
    var inputEl = byId('ai-input');
    var outputEl = byId('ai-output');
    var reqEl = byId('ai-req');
    var errorEl = byId('ai-error');
    var resetBtn = byId('ai-reset');
    var presetsEl = byId('ai-presets');
    var barsEl = byId('ai-bars');
    var rowsEl = byId('ai-rows');

    /* GA4 — calculator use event (once per page view) and reset event. Must never break the calculator. */
    var useTracked = false;
    var lastResetAt = 0;
    function trackCalc(eventName) {
      try {
        if (typeof gtag === 'function') {
          gtag('event', eventName, { calculator_name: 'ai-api-cost', site_sub: 'tech' });
        }
      } catch (e) { /* analytics must never break the calculator */ }
    }
    function trackUse() {
      if (useTracked) return;
      useTracked = true;
      trackCalc('calculator_use');
    }
    function trackReset() {
      var now = Date.now();
      if (now - lastResetAt < 1000) return;
      lastResetAt = now;
      trackCalc('calculator_reset');
    }

    function markInvalid(el, bad) {
      if (!el) return;
      if (bad) el.setAttribute('aria-invalid', 'true');
      else el.removeAttribute('aria-invalid');
    }

    function paint(r) {
      setText(byId('ai-kicker'), r.noUsage ? 'Monthly cost at zero usage' : 'Lowest estimated monthly cost');
      setText(byId('ai-big'), formatUSD(r.minMonthly));
      setText(byId('ai-sub'), describeResult(r));

      setText(byId('ai-fact-cheapest'), r.noUsage ? '—' : cheapestNames(r));
      setText(byId('ai-fact-cheapest-note'), cheapestRateNote(r));

      setText(byId('ai-fact-range'), formatUSD(r.minMonthly) + ' – ' + formatUSD(r.maxMonthly));
      setText(byId('ai-fact-range-note'), r.modelCount + ' models · ' + r.providerCount + ' providers · lowest to highest');

      setText(byId('ai-fact-savings'), formatUSD(r.savings) + ' / mo');
      setText(byId('ai-fact-savings-note'),
        r.maxMonthly > 0 ? formatPercent(r.savingsPct, 1) + ' less than the priciest model' : 'No difference at zero usage');

      var firstLow = r.cheapest[0] || null;
      setText(byId('ai-fact-per1k'), firstLow ? formatUSD(firstLow.per1000) : '—');
      setText(byId('ai-fact-per1k-note'),
        'Cheapest model at ' + formatInt(r.requestsPerDay) + ' requests/day (' + formatInt(r.requestsPerMonth) + ' a month)');

      setText(byId('ai-fact-annual'), formatUSD(round2(r.minMonthly * 12)));
      setText(byId('ai-fact-annual-note'), 'Cheapest model · 12 × the monthly estimate');

      setText(byId('ai-fact-expensive'), formatUSD(r.maxMonthly) + ' / mo');
      setText(byId('ai-fact-expensive-note'),
        r.noUsage ? 'No tokens entered' : joinNames(r.priciest.map(function (m) { return m.name; })));

      setText(byId('ai-note'), buildNote(r));

      if (barsEl) barsEl.innerHTML = buildBarsHtml(r);
      if (rowsEl) rowsEl.innerHTML = buildRowsHtml(r);
    }

    var lastValid = null;

    function update() {
      var res = calc({
        inputTokens: inputEl ? inputEl.value : DEFAULTS.inputTokens,
        outputTokens: outputEl ? outputEl.value : DEFAULTS.outputTokens,
        requestsPerDay: reqEl ? reqEl.value : DEFAULTS.requestsPerDay
      });
      if (!res.ok) {
        markInvalid(inputEl, !!res.errors.inputTokens);
        markInvalid(outputEl, !!res.errors.outputTokens);
        markInvalid(reqEl, !!res.errors.requestsPerDay);
        if (errorEl) {
          errorEl.textContent = res.error;
          errorEl.hidden = false;
        }
        return false;
      }
      markInvalid(inputEl, false);
      markInvalid(outputEl, false);
      markInvalid(reqEl, false);
      if (errorEl) {
        errorEl.textContent = '';
        errorEl.hidden = true;
      }
      lastValid = res;
      paint(res);
      return true;
    }

    if (form) {
      form.addEventListener('submit', function (ev) {
        ev.preventDefault();
        if (update()) trackUse();
      });
      form.addEventListener('input', function () { if (update()) trackUse(); });
      form.addEventListener('change', function () { if (update()) trackUse(); });
    }

    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        if (inputEl) inputEl.value = formatInt(DEFAULTS.inputTokens);
        if (outputEl) outputEl.value = formatInt(DEFAULTS.outputTokens);
        if (reqEl) reqEl.value = formatInt(DEFAULTS.requestsPerDay);
        update();
        trackReset();
      });
    }

    if (presetsEl) {
      presetsEl.addEventListener('click', function (ev) {
        var btn = ev.target && ev.target.closest ? ev.target.closest('button[data-preset]') : null;
        if (!btn) return;
        if (inputEl) inputEl.value = formatInt(btn.getAttribute('data-input'));
        if (outputEl) outputEl.value = formatInt(btn.getAttribute('data-output'));
        if (reqEl) reqEl.value = formatInt(btn.getAttribute('data-req'));
        if (update()) trackUse();
      });
    }

    update();
  }

  root.AIAPICostCalc = {
    MODELS: MODELS,
    PROVIDERS: PROVIDERS,
    DEFAULTS: DEFAULTS,
    LIMITS: LIMITS,
    DAYS_PER_MONTH: DAYS_PER_MONTH,
    VERIFIED: VERIFIED,
    ERROR_TEXT: ERROR_TEXT,
    parseNumber: parseNumber,
    validate: validate,
    calc: calc,
    round2: round2,
    formatUSD: formatUSD,
    formatRate: formatRate,
    formatInt: formatInt,
    formatPercent: formatPercent,
    describeResult: describeResult,
    cheapestNames: cheapestNames,
    cheapestRateNote: cheapestRateNote,
    buildNote: buildNote,
    buildRowsHtml: buildRowsHtml,
    buildBarsHtml: buildBarsHtml,
    joinNames: joinNames
  };

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initPage);
    else initPage();
  }
})(typeof window !== 'undefined' ? window : globalThis);
