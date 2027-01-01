/* StackBrief — AI Subscription Cost Calculator (January 2027)
   - Monthly and annual list prices (USD, before tax) for the consumer AI plans people most often stack.
   - Prices checked against vendor pricing pages / price trackers on December 28–31, 2026:
       ChatGPT (OpenAI): Go $8/mo, Plus $20/mo, Pro from $100/mo (monthly only)
       Claude (Anthropic): Pro $20/mo or $200/yr, Max $100/mo, Ultra $200/mo
       Google AI (Gemini): AI Plus $4.99/mo, AI Pro $19.99/mo or $199.99/yr, AI Ultra 5x $99.99/mo, 20x $199.99/mo
       Perplexity: Pro $17/mo (billed annually, $204/yr), Max $167/mo (billed annually)
       Microsoft 365 Premium (with Copilot): $19.99/mo or $199.99/yr
   - Everything runs in the browser; nothing typed is uploaded or stored. */
(function (root) {
  'use strict';

  /* Each plan: id, label, monthly equivalent (USD), annual total (USD), billing ('monthly'|'annual'), and
     annualAlt = annual total of the same plan when billed yearly (for the switch-to-annual suggestion). */
  var SERVICES = [
    {
      id: 'chatgpt', name: 'ChatGPT (OpenAI)',
      plans: [
        { key: 'go', label: 'Go — $8/mo', monthly: 8, annual: 96, billing: 'monthly' },
        { key: 'plus', label: 'Plus — $20/mo', monthly: 20, annual: 240, billing: 'monthly' },
        { key: 'pro100', label: 'Pro — from $100/mo', monthly: 100, annual: 1200, billing: 'monthly' }
      ]
    },
    {
      id: 'claude', name: 'Claude (Anthropic)',
      plans: [
        { key: 'pro_m', label: 'Pro — $20/mo (monthly)', monthly: 20, annual: 240, billing: 'monthly', annualAlt: 200 },
        { key: 'pro_y', label: 'Pro — $17/mo ($200 billed yearly)', monthly: 200 / 12, annual: 200, billing: 'annual' },
        { key: 'max', label: 'Max — $100/mo', monthly: 100, annual: 1200, billing: 'monthly' },
        { key: 'ultra', label: 'Ultra — $200/mo', monthly: 200, annual: 2400, billing: 'monthly' }
      ]
    },
    {
      id: 'google', name: 'Google AI (Gemini)',
      plans: [
        { key: 'plus', label: 'AI Plus — $4.99/mo', monthly: 4.99, annual: 59.88, billing: 'monthly' },
        { key: 'pro_m', label: 'AI Pro — $19.99/mo (monthly)', monthly: 19.99, annual: 239.88, billing: 'monthly', annualAlt: 199.99 },
        { key: 'pro_y', label: 'AI Pro — $16.67/mo ($199.99 billed yearly)', monthly: 199.99 / 12, annual: 199.99, billing: 'annual' },
        { key: 'ultra5', label: 'AI Ultra 5x — $99.99/mo', monthly: 99.99, annual: 1199.88, billing: 'monthly' },
        { key: 'ultra20', label: 'AI Ultra 20x — $199.99/mo', monthly: 199.99, annual: 2399.88, billing: 'monthly' }
      ]
    },
    {
      id: 'perplexity', name: 'Perplexity',
      plans: [
        { key: 'pro', label: 'Pro — $17/mo (billed yearly, $204/yr)', monthly: 204 / 12, annual: 204, billing: 'annual' },
        { key: 'max', label: 'Max — $167/mo (billed yearly)', monthly: 167, annual: 2004, billing: 'annual' }
      ]
    },
    {
      id: 'm365', name: 'Microsoft 365 Premium (with Copilot)',
      plans: [
        { key: 'm', label: 'Premium — $19.99/mo (monthly)', monthly: 19.99, annual: 239.88, billing: 'monthly', annualAlt: 199.99 },
        { key: 'y', label: 'Premium — $16.67/mo ($199.99 billed yearly)', monthly: 199.99 / 12, annual: 199.99, billing: 'annual' }
      ]
    }
  ];

  function round2(x) { return Math.round(x * 100) / 100; }
  function toNumber(v) {
    if (typeof v === 'number') return isFinite(v) ? v : 0;
    var n = Number(String(v == null ? '' : v).replace(/[^0-9.\-]/g, ''));
    return isFinite(n) ? n : 0;
  }

  function findPlan(serviceId, planKey) {
    for (var i = 0; i < SERVICES.length; i++) {
      if (SERVICES[i].id !== serviceId) continue;
      for (var j = 0; j < SERVICES[i].plans.length; j++) {
        if (SERVICES[i].plans[j].key === planKey) return SERVICES[i].plans[j];
      }
    }
    return null;
  }

  function calculate(input) {
    input = input || {};
    var selections = input.selections || {};
    var customMonthly = Math.max(0, toNumber(input.customMonthly));
    var items = [];
    var totalMonthly = 0, totalAnnual = 0, paidCount = 0;
    var annualSwitchItems = [];
    var annualSwitchSavings = 0;

    SERVICES.forEach(function (svc) {
      var key = selections[svc.id];
      if (!key || key === 'none') return;
      var plan = findPlan(svc.id, key);
      if (!plan) return;
      var monthly = plan.monthly;
      var annual = plan.annual;
      items.push({
        serviceId: svc.id, service: svc.name, planLabel: plan.label,
        billing: plan.billing, monthly: monthly, annual: annual
      });
      totalMonthly += monthly;
      totalAnnual += annual;
      paidCount += 1;
      if (plan.annualAlt && plan.annualAlt < annual) {
        var save = annual - plan.annualAlt;
        annualSwitchItems.push({ service: svc.name, save: save, altAnnual: plan.annualAlt });
        annualSwitchSavings += save;
      }
    });

    if (customMonthly > 0) {
      items.push({
        serviceId: 'custom', service: 'Other AI tools', planLabel: 'Custom — $' + round2(customMonthly) + '/mo',
        billing: 'monthly', monthly: customMonthly, annual: customMonthly * 12
      });
      totalMonthly += customMonthly;
      totalAnnual += customMonthly * 12;
      paidCount += 1;
    }

    items.sort(function (a, b) { return b.monthly - a.monthly; });
    var mostExpensive = items.length ? items[0] : null;

    return {
      items: items, paidCount: paidCount,
      totalMonthly: totalMonthly, totalAnnual: totalAnnual,
      annualSwitchItems: annualSwitchItems, annualSwitchSavings: annualSwitchSavings,
      mostExpensive: mostExpensive
    };
  }

  /* ---------------- DOM ---------------- */
  function usd2(n) {
    var r = Math.round(n * 100) / 100;
    var parts = r.toFixed(2).split('.');
    return '$' + parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '.' + parts[1];
  }
  function usd0(n) {
    return '$' + String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  }
  function escHtml(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;')
      .replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function initDom() {
    var form = document.getElementById('as-form');
    if (!form) return;
    var customEl = document.getElementById('as-custom');
    var errEl = document.getElementById('as-error');
    var outBig = document.getElementById('as-big');
    var outSub = document.getElementById('as-sub');
    var outAnnual = document.getElementById('as-annual');
    var outAnnualSub = document.getElementById('as-annual-sub');
    var outCount = document.getElementById('as-count');
    var outCountSub = document.getElementById('as-count-sub');
    var outSwitch = document.getElementById('as-switch');
    var outSwitchSub = document.getElementById('as-switch-sub');
    var outMost = document.getElementById('as-most');
    var outMostSub = document.getElementById('as-most-sub');
    var outRows = document.getElementById('as-rows');
    var outNote = document.getElementById('as-note');

    var selects = {};
    SERVICES.forEach(function (svc) { selects[svc.id] = document.getElementById('as-' + svc.id); });

    var useTracked = false;
    var lastResetAt = 0;
    function trackCalc(eventName) {
      try {
        if (typeof gtag === 'function') {
          gtag('event', eventName, { calculator_name: 'ai-subscription-cost', site_sub: 'tech' });
        }
      } catch (e) { /* analytics must never break the calculator */ }
    }
    function trackUse() { if (useTracked) return; useTracked = true; trackCalc('calculator_use'); }
    function trackReset() {
      var now = Date.now();
      if (now - lastResetAt < 1000) return;
      lastResetAt = now;
      trackCalc('calculator_reset');
    }

    try {
      var params = new URLSearchParams(root.location ? root.location.search : '');
      SERVICES.forEach(function (svc) {
        var v = params.get(svc.id);
        if (v && selects[svc.id]) selects[svc.id].value = v;
      });
      if (params.get('custom') && customEl) customEl.value = params.get('custom');
    } catch (e) { /* ignore */ }

    function currentSelections() {
      var sel = {};
      SERVICES.forEach(function (svc) { sel[svc.id] = selects[svc.id] ? selects[svc.id].value : 'none'; });
      return sel;
    }

    function render() {
      var custom = toNumber(customEl ? customEl.value : 0);
      if (custom < 0) custom = 0;
      var r = calculate({ selections: currentSelections(), customMonthly: custom });
      if (errEl) errEl.hidden = true;

      outBig.textContent = usd2(r.totalMonthly) + '/mo';
      outSub.textContent = r.paidCount
        ? r.paidCount + ' paid AI ' + (r.paidCount === 1 ? 'tool' : 'tools') + ' · ' + usd2(r.totalAnnual) + ' per year at list price'
        : 'No paid plan selected yet — choose your plans above (free tiers are $0).';

      outAnnual.textContent = usd0(r.totalAnnual);
      outAnnualSub.textContent = 'Monthly equivalents × 12 (annual plans use their yearly price)';
      outCount.textContent = String(r.paidCount);
      outCountSub.textContent = r.paidCount ? 'Paid subscriptions selected' : 'All free tiers';
      if (r.annualSwitchSavings > 0) {
        outSwitch.textContent = usd2(r.annualSwitchSavings) + '/yr';
        outSwitchSub.textContent = 'Switch ' + r.annualSwitchItems.map(function (s) { return s.service; }).join(', ') + ' to yearly billing';
      } else {
        outSwitch.textContent = '$0.00/yr';
        outSwitchSub.textContent = 'No monthly plan selected that offers a cheaper yearly price';
      }
      if (outMost && outMostSub) {
        if (r.mostExpensive) {
          outMost.textContent = r.mostExpensive.service;
          outMostSub.textContent = usd2(r.mostExpensive.monthly) + '/mo · ' + r.mostExpensive.planLabel;
        } else {
          outMost.textContent = '—';
          outMostSub.textContent = 'No paid plan selected';
        }
      }

      if (!r.items.length) {
        outNote.textContent = 'Pick the plans you pay for above. The calculator adds monthly equivalents, yearly totals, and checks whether a cheaper yearly price exists for the same plan.';
        outRows.innerHTML = '<tr><td colspan="5">No paid plans selected.</td></tr>';
        return r;
      }

      outNote.textContent = r.mostExpensive
        ? 'Biggest line item: ' + r.mostExpensive.service + ' (' + usd2(r.mostExpensive.monthly) + '/mo). ' +
          (r.annualSwitchSavings > 0
            ? 'Choosing yearly billing where available would save ' + usd2(r.annualSwitchSavings) + ' a year. '
            : '') +
          'Prices are US list prices before tax, checked December 31, 2026.'
        : '';

      var html = '';
      r.items.forEach(function (it) {
        html += '<tr><th scope="row">' + escHtml(it.service) + '</th>' +
          '<td>' + escHtml(it.planLabel) + '</td>' +
          '<td>' + (it.billing === 'annual' ? 'Yearly' : 'Monthly') + '</td>' +
          '<td class="num">' + usd2(it.monthly) + '</td>' +
          '<td class="num">' + usd2(it.annual) + '</td></tr>';
      });
      outRows.innerHTML = html;
      return r;
    }

    form.addEventListener('submit', function (e) { e.preventDefault(); if (render()) trackUse(); });
    form.addEventListener('change', function () { if (render()) trackUse(); });
    if (customEl) customEl.addEventListener('input', function () { render(); });

    var resetEl = document.getElementById('as-reset');
    if (resetEl) {
      resetEl.addEventListener('click', function () {
        SERVICES.forEach(function (svc) { if (selects[svc.id]) selects[svc.id].value = 'none'; });
        if (customEl) customEl.value = '0';
        render();
        trackReset();
      });
    }

    render();
  }

  var api = {
    SERVICES: SERVICES,
    findPlan: findPlan,
    calculate: calculate,
    toNumber: toNumber
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.AiSubCost = api;

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initDom);
    else initDom();
  }
})(typeof window !== 'undefined' ? window : this);
