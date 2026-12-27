#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
StackBrief (tech.koreainsuranceinfo.com) — free calculator pages
(hub + AI API Token & Cost Comparison Calculator).

Imported and called by build.py. Uses build.py's head_block / page_shell /
in_article_ad / esc helpers so the existing header, footer, GA4 and AdSense
(slot 6550255881) stay intact. All math runs 100% client-side in
static/assets/calculators/ai-api-cost.js; no external scripts, no server
calls, no cookies or storage.

API rates were checked against each provider's official pricing page on
December 28, 2026. USD per 1M tokens, standard pay-as-you-go list prices.
"""

from __future__ import annotations

CALC_LASTMOD = "2026-12-28"
VERIFIED = "December 28, 2026"

DISCLAIMER = ("※ Pricing changes frequently. Estimate for planning only — verify latest rates "
              "on each provider's official pricing page.")

DAYS_PER_MONTH = 30

PROVIDERS = {
    "openai": {
        "name": "OpenAI",
        "source": "https://developers.openai.com/api/docs/pricing",
        "source_label": "OpenAI API pricing",
    },
    "anthropic": {
        "name": "Anthropic",
        "source": "https://platform.claude.com/docs/en/about-claude/pricing",
        "source_label": "Claude Platform pricing",
    },
    "google": {
        "name": "Google",
        "source": "https://ai.google.dev/gemini-api/docs/pricing",
        "source_label": "Gemini Developer API pricing",
    },
    "xai": {
        "name": "xAI",
        "source": "https://docs.x.ai/docs/models",
        "source_label": "xAI Models & pricing",
    },
}

# Standard pay-as-you-go list prices in USD per 1M tokens (verified December 28, 2026).
# Keep in sync with static/assets/calculators/ai-api-cost.js (a unit test compares both lists).
MODELS = [
    # OpenAI — Standard tier, short context (prompts up to 272,000 input tokens)
    {"id": "gpt-6-3-astra", "provider": "openai", "name": "GPT-6.3 Astra", "input": 8.00, "output": 40.00, "note": ""},
    {"id": "gpt-6-2-sol", "provider": "openai", "name": "GPT-6.2 Sol", "input": 2.00, "output": 10.00, "note": ""},
    {"id": "gpt-6-1-terra", "provider": "openai", "name": "GPT-6.1 Terra", "input": 1.00, "output": 5.00, "note": ""},
    {"id": "gpt-6-luna", "provider": "openai", "name": "GPT-6 Luna", "input": 0.10, "output": 0.50, "note": ""},
    # Anthropic — Claude Platform standard rates
    {"id": "claude-fable-5-2", "provider": "anthropic", "name": "Claude Fable 5.2", "input": 8.00, "output": 40.00, "note": ""},
    {"id": "claude-opus-5-6", "provider": "anthropic", "name": "Claude Opus 5.6", "input": 4.00, "output": 20.00, "note": ""},
    {"id": "claude-sonnet-5-6", "provider": "anthropic", "name": "Claude Sonnet 5.6", "input": 2.00, "output": 10.00, "note": ""},
    {"id": "claude-haiku-5-5", "provider": "anthropic", "name": "Claude Haiku 5.5", "input": 0.10, "output": 0.50,
     "note": "Prompts up to 100K tokens; over 100K: $0.50 / $2.50"},
    # Google — Gemini Developer API paid tier, Standard
    {"id": "gemini-4-carbon", "provider": "google", "name": "Gemini 4 Carbon", "input": 4.00, "output": 20.00, "note": "No free tier"},
    {"id": "gemini-4-neon", "provider": "google", "name": "Gemini 4 Neon", "input": 3.00, "output": 15.00, "note": "No free tier"},
    {"id": "gemini-4-helium", "provider": "google", "name": "Gemini 4 Helium", "input": 1.50, "output": 7.50, "note": "Free tier available"},
    {"id": "gemini-3-8-flash", "provider": "google", "name": "Gemini 3.8 Flash", "input": 0.75, "output": 3.75,
     "note": "Through Dec 31, 2026; $1.50 / $7.50 from Jan 1, 2027"},
    {"id": "gemini-3-5-flash-lite", "provider": "google", "name": "Gemini 3.5 Flash-Lite", "input": 0.30, "output": 2.50,
     "note": "Free tier available"},
    # xAI
    {"id": "grok-4-7", "provider": "xai", "name": "Grok 4.7", "input": 2.00, "output": 6.00, "note": "500K context"},
]

# Default example: 15,000,000 input + 3,000,000 output tokens per month, 100 requests/day.
DEFAULTS = {"inputTokens": 15000000, "outputTokens": 3000000, "requestsPerDay": 100}

# ---------------------------------------------------------------------------
# FAQ (on-page copy + FAQPage JSON-LD)
# ---------------------------------------------------------------------------

AI_FAQ = [
    (
        "How much do 15 million input tokens and 3 million output tokens cost per month?",
        "At the standard list prices checked on December 28, 2026, the cheapest options are GPT-6 Luna and Claude Haiku 5.5 "
        "at $3.00 a month each, followed by Gemini 3.5 Flash-Lite at $12.00 and Gemini 3.8 Flash at $22.50. Mid-range models "
        "cost more: GPT-6.1 Terra is $30.00, Gemini 4 Helium $45.00, Grok 4.7 $48.00, and GPT-6.2 Sol or Claude Sonnet 5.6 "
        "$60.00 a month. At the top end, GPT-6.3 Astra and Claude Fable 5.2 cost $240.00 a month. Enter your own totals above "
        "for a full comparison.",
    ),
    (
        "How does the calculator estimate each model's monthly cost?",
        "It multiplies your monthly input tokens (in millions) by the model's input price per million tokens, then adds your "
        "monthly output tokens (in millions) multiplied by the output price. For example, 15 million input tokens and 3 million "
        "output tokens on GPT-6.2 Sol at $2.00 input / $10.00 output comes to (15 × $2.00) + (3 × $10.00) = $30.00 + $30.00 = "
        "$60.00 a month. Annual cost is 12 times the monthly figure, and cost per 1,000 requests divides the monthly cost by "
        "requests per day × 30.",
    ),
    (
        "Which AI API is the cheapest in December 2026?",
        "GPT-6 Luna (OpenAI) and Claude Haiku 5.5 (Anthropic) tie at $0.10 per million input tokens and $0.50 per million output "
        "tokens — the lowest standard list prices among the 14 models compared here. The Haiku 5.5 rate applies to prompts up to "
        "100,000 tokens; prompts over 100,000 tokens bill at $0.50 input / $2.50 output. Gemini 3.5 Flash-Lite is next at "
        "$0.30 / $2.50, and Gemini 3.8 Flash is $0.75 / $3.75 through December 31, 2026.",
    ),
    (
        "Why does output cost more than input?",
        "Input tokens are processed together in one pass, while output tokens are generated one at a time, and each new token has "
        "to be fed back through the model. That makes generation more compute-intensive. In this table output prices are 3 to 8 "
        "times input prices: 5× on most OpenAI, Anthropic and Google models, 3× on Grok 4.7 ($2.00 to $6.00) and about 8× on "
        "Gemini 3.5 Flash-Lite ($0.30 to $2.50). On reasoning models, thinking tokens are also billed as output tokens.",
    ),
    (
        "Does the estimate include prompt caching, batch discounts or free tiers?",
        "No. Every figure uses the standard pay-as-you-go paid list price for normal, real-time requests. Prompt caching discounts "
        "(for repeated prompt prefixes), Batch API discounts for non-urgent jobs, free tiers, promotional credits and committed-use "
        "discounts are not included. On OpenAI, for example, cached input for GPT-6.3 Astra is $0.40 per million tokens instead of "
        "$8.00, and the Batch API is half of Standard. Use the calculator as a baseline, then check each provider's page for the "
        "discount that applies to your workload.",
    ),
    (
        "What happens if my prompts are longer than the standard context limit?",
        "OpenAI's Standard rate shown for GPT-6.3 Astra, GPT-6.2 Sol, GPT-6.1 Terra and GPT-6 Luna applies to requests with up to "
        "272,000 input tokens; above that, Long rates apply to all input and output tokens in the request (Astra $16 / $60, "
        "Sol $4 / $15, Terra $2 / $7.50, Luna $0.20 / $0.75 per million). Claude Haiku 5.5 bills $0.10 / $0.50 for prompts up to "
        "100,000 tokens and $0.50 / $2.50 above that. Trimming context before you send it is one of the simplest ways to avoid "
        "paying those higher rates.",
    ),
    (
        "Which prices change soon?",
        "Gemini 3.8 Flash (and Gemini 3.6 Flash) are listed at $0.75 input / $3.75 output per million tokens through "
        "December 31, 2026, and rise to $1.50 / $7.50 starting January 1, 2027. Google also says cache writes on all Gemini 4 "
        "models will cost 1.25× the service tier's base input rate starting January 12, 2027. Prices change often, so check the "
        "official pricing pages linked below before you budget.",
    ),
    (
        "Is my token data sent anywhere when I use this calculator?",
        "No. Everything runs in your browser with plain JavaScript — the numbers you type are not sent to a server, not stored and "
        "not tracked. This page is a static file with the same Google Analytics and AdSense setup as the rest of StackBrief.",
    ),
    (
        "Does changing requests per day change the monthly total?",
        "No. The monthly bill is set by your monthly input and output token totals. Requests per day (with a 30-day month) is used "
        "only to show the cost per 1,000 requests column so you can compare cost per conversation or per call. If more traffic "
        "means more tokens, raise the token totals as well.",
    ),
    (
        "Are taxes, regional pricing or priority tiers included?",
        "No. All prices are in US dollars, before tax, at each provider's standard tier. Regional processing or US-only data "
        "residency can add around 10% on some models, faster \"Fast\" or priority tiers cost more, and separate tool charges such "
        "as web search or Google Search grounding are not included. See the official pricing page for the exact conditions that "
        "apply to your account.",
    ),
]


# ---------------------------------------------------------------------------
# Python mirror of the JS math (used only to pre-render the default example)
# ---------------------------------------------------------------------------

def _round2(x: float) -> float:
    return int((x * 100 + 0.5 + 1e-9) // 1) / 100.0


def _usd(x: float) -> str:
    v = _round2(float(x))
    neg = v < 0
    whole, cents = f"{abs(v):,.2f}".split(".")
    return ("-$" if neg else "$") + whole + "." + cents


def _rate(x: float) -> str:
    return f"${float(x):.2f}"


def _int(n: float) -> str:
    return f"{int(round(n)):,}"


def _pct(x: float, digits: int = 1) -> str:
    return f"{x:.{digits}f}%"


def _join_names(names: list[str], sep: str = " and ") -> str:
    if not names:
        return ""
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return names[0] + sep + names[1]
    return ", ".join(names[:-1]) + sep + names[-1]


def _calc_ai(inp: float = DEFAULTS["inputTokens"], out: float = DEFAULTS["outputTokens"],
             req: float = DEFAULTS["requestsPerDay"]) -> dict:
    req_month = req * DAYS_PER_MONTH
    rows = []
    for idx, m in enumerate(MODELS):
        monthly = _round2((inp / 1e6) * m["input"] + (out / 1e6) * m["output"])
        rows.append({
            "id": m["id"],
            "provider": m["provider"],
            "providerName": PROVIDERS[m["provider"]]["name"],
            "providerSource": PROVIDERS[m["provider"]]["source"],
            "name": m["name"],
            "inputRate": m["input"],
            "outputRate": m["output"],
            "note": m["note"],
            "monthly": monthly,
            "annual": _round2(monthly * 12),
            "per1000": _round2((monthly / req_month) * 1000),
            "_idx": idx,
        })
    rows.sort(key=lambda r: (r["monthly"], r["_idx"]))
    min_monthly = rows[0]["monthly"]
    max_monthly = rows[-1]["monthly"]
    no_usage = max_monthly == 0
    cheapest = [] if no_usage else [r for r in rows if abs(r["monthly"] - min_monthly) < 1e-9]
    priciest = [] if no_usage else [r for r in rows if abs(r["monthly"] - max_monthly) < 1e-9]
    cheapest_ids = {r["id"] for r in cheapest}
    savings = _round2(max_monthly - min_monthly)
    savings_pct = (savings / max_monthly * 100) if max_monthly > 0 else 0.0
    return {
        "inputTokens": inp,
        "outputTokens": out,
        "requestsPerDay": req,
        "requestsPerMonth": req_month,
        "rows": rows,
        "cheapest": cheapest,
        "cheapestIds": cheapest_ids,
        "priciest": priciest,
        "minMonthly": min_monthly,
        "maxMonthly": max_monthly,
        "savings": savings,
        "savingsPct": savings_pct,
        "noUsage": no_usage,
        "modelCount": len(MODELS),
        "providerCount": len(PROVIDERS),
    }


def _describe_result(r: dict) -> str:
    if r["noUsage"]:
        return (f"All {r['modelCount']} models cost $0.00 with no tokens entered — add your monthly token "
                f"volume to compare.")
    who = _join_names([m["name"] for m in r["cheapest"]])
    verb = " is" if len(r["cheapest"]) == 1 else " are"
    tied = " tied as" if len(r["cheapest"]) > 1 else ""
    return (f"{who}{verb}{tied} the cheapest at your volume — {_int(r['inputTokens'])} input + "
            f"{_int(r['outputTokens'])} output tokens per month.")


def _cheapest_rate_note(r: dict) -> str:
    if r["noUsage"]:
        return "Enter a token volume to compare"
    first = r["cheapest"][0]
    same = all(m["inputRate"] == first["inputRate"] and m["outputRate"] == first["outputRate"]
               for m in r["cheapest"])
    if same:
        return (f"Rate: {_rate(first['inputRate'])} input / {_rate(first['outputRate'])} output "
                f"per 1M tokens")
    return "Tied across different per-token rates at your input/output mix"


def _build_note(r: dict) -> str:
    if r["noUsage"]:
        return ("Enter your input and output token totals above to estimate a monthly bill. "
                "Based on a 30-day month and published standard list prices.")
    return (f"Based on {_int(r['inputTokens'])} input tokens and {_int(r['outputTokens'])} output tokens "
            f"per month, with {_int(r['requestsPerDay'])} requests/day over a 30-day month. "
            f"Bars use a linear scale — the longest bar is the most expensive model "
            f"({_usd(r['maxMonthly'])}).")


def _rows_html(r: dict) -> str:
    parts = []
    for m in r["rows"]:
        is_low = m["id"] in r["cheapestIds"]
        badge = ' <span class="ai-badge">Lowest</span>' if is_low else ""
        note = m["note"]
        note_html = f'<span class="ai-model-note">{note}</span>' if note else ""
        parts.append(
            f'<tr class="ai-row{" is-lowest" if is_low else ""}" data-model="{m["id"]}">'
            f'<th scope="row"><span class="ai-model-name">{m["name"]}{badge}</span>'
            f'<span class="ai-model-sub"><a href="{m["providerSource"]}" target="_blank" rel="noopener noreferrer">'
            f'{m["providerName"]}</a>{note_html}</span></th>'
            f'<td class="num">{_rate(m["inputRate"])}</td>'
            f'<td class="num">{_rate(m["outputRate"])}</td>'
            f'<td class="num">{_usd(m["monthly"])}</td>'
            f'<td class="num">{_usd(m["annual"])}</td>'
            f'<td class="num">{_usd(m["per1000"])}</td>'
            f'</tr>'
        )
    return "\n".join(parts)


def _bars_html(r: dict) -> str:
    parts = []
    max_cost = r["maxMonthly"]
    for m in r["rows"]:
        is_low = m["id"] in r["cheapestIds"]
        pct = max(1.2, min(100.0, (m["monthly"] / max_cost) * 100)) if max_cost > 0 else 0.0
        badge = '<span class="ai-badge">Lowest</span>' if is_low else ""
        parts.append(
            f'<li class="ai-bar-row{" is-lowest" if is_low else ""}" data-model="{m["id"]}">'
            f'<span class="ai-bar-label"><span class="ai-bar-name">{m["name"]}</span>{badge}'
            f'<span class="ai-bar-provider">{m["providerName"]}</span></span>'
            f'<span class="ai-bar-track" aria-hidden="true"><span class="ai-bar-fill" style="width:{pct:.2f}%"></span></span>'
            f'<span class="ai-bar-value">{_usd(m["monthly"])}</span>'
            f'</li>'
        )
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Shared JSON-LD helpers
# ---------------------------------------------------------------------------

def _faq_jsonld(faqs):
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faqs
        ],
    }


def _breadcrumb_ld(base: str, items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": base + path}
            for i, (name, path) in enumerate(items)
        ],
    }


def _faq_html(faqs):
    return "\n".join(f"<h3>{q}</h3>\n<p>{a}</p>" for q, a in faqs)


def _guide_rate_rows() -> str:
    rows = []
    for m in MODELS:
        note = f" — {m['note']}" if m["note"] else ""
        rows.append(
            f"<tr><td>{m['name']}</td><td>{PROVIDERS[m['provider']]['name']}</td>"
            f"<td class=\"num\">{_rate(m['input'])}</td><td class=\"num\">{_rate(m['output'])}</td>"
            f"<td>{note.lstrip(' —') if note else '—'}</td></tr>"
        )
    return "\n".join(rows)


# ---------------------------------------------------------------------------
# Hub: /calculators/
# ---------------------------------------------------------------------------

def _hub_main(in_article_ad_html: str) -> str:
    tiles = (
        '<div class="hub-grid">'
        '<a class="calc-tile" href="/calculators/ai-api-cost/">'
        '<span class="calc-tile-icon" aria-hidden="true">AI</span>'
        '<span class="calc-tile-kicker">CALCULATOR 01 · AI API COST</span>'
        '<strong class="calc-tile-title">AI API Token &amp; Cost Comparison Calculator</strong>'
        '<span class="calc-tile-desc">Enter your monthly input and output tokens to compare 14 models from OpenAI, '
        'Anthropic, Google and xAI. See the monthly cost for every model, the cheapest pick for your workload and '
        'cost per 1,000 requests, using official list prices checked December 28, 2026.</span>'
        '<span class="calc-tile-more">Open the calculator <span aria-hidden="true">→</span></span>'
        '</a>'
        '</div>'
    )
    main = (
        '<section class="page-head wrap">\n'
        '  <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">›</span><span>Calculators</span></nav>\n'
        '  <p class="eyebrow">FREE CALCULATORS</p>\n'
        '  <h1>Free Calculators</h1>\n'
        '  <p class="lede">Practical tools for AI builders and everyday tech users. '
        'Nothing you type is sent to a server — every calculation happens in your browser.</p>\n'
        '</section>\n'
        '<section class="section wrap" aria-label="Calculator list">\n'
        f'  {tiles}\n'
        '</section>\n'
        f'{in_article_ad_html}\n'
        '<section class="section wrap">\n'
        '  <div class="calc-guide prose">\n'
        '    <h2>How these calculators work</h2>\n'
        '    <p>Every tool in this section is free and runs entirely on your device: the numbers you type stay in your '
        'browser and are never uploaded or stored. The <a href="/calculators/ai-api-cost/">AI API Token &amp; Cost '
        'Comparison Calculator</a> multiplies your monthly input and output tokens by each model\'s published '
        'per-million-token price and ranks the results from cheapest to most expensive.</p>\n'
        '    <p>Prices in the calculator are standard pay-as-you-go list rates in US dollars, checked against each '
        'provider\'s official pricing page on December 28, 2026. They change often, and taxes, caching discounts, batch '
        'rates and long-context surcharges are not included — verify the latest rate on the provider\'s page before you '
        'commit to a budget.</p>\n'
        '    <h2>Related reading</h2>\n'
        '    <ul>\n'
        '      <li><a href="/posts/ai-model-context-windows-explained-plain-english/">AI Model Context Windows Explained in Plain English: What Limits Mean for Your Files</a></li>\n'
        '      <li><a href="/posts/how-to-pick-an-ai-chatbot-for-customer-questions-on-a-small-site/">How to Pick an AI Chatbot for Customer Questions on a Small Site</a></li>\n'
        '      <li><a href="/posts/chatgpt-plus-vs-claude-pro-vs-google-ai-pro-2027/">ChatGPT Plus vs Claude Pro vs Google AI Pro: Which $20 Plan Is Worth It in 2027</a></li>\n'
        '      <li><a href="/posts/free-developer-credits-for-students-2027/">Free Developer Credits Students Can Claim Right Now: GitHub Pack and More</a></li>\n'
        '    </ul>\n'
        '  </div>\n'
        '</section>'
    )
    return main


# ---------------------------------------------------------------------------
# Calculator: /calculators/ai-api-cost/
# ---------------------------------------------------------------------------

def _ai_cost_main(site: dict, in_article_ad_html: str) -> str:
    r = _calc_ai()  # default example pre-rendered for no-JS / first paint
    rows_html = _rows_html(r)
    bars_html = _bars_html(r)
    cheapest_names = _join_names([m["name"] for m in r["cheapest"]])
    cheapest_short = ", ".join(m["name"] for m in r["cheapest"])
    priciest_names = _join_names([m["name"] for m in r["priciest"]])
    first_low = r["cheapest"][0]
    if r["minMonthly"] > 0:
        kicker = "Lowest estimated monthly cost"
        per1k_note = (f"Cheapest model at {_int(r['requestsPerDay'])} requests/day "
                      f"({_int(r['requestsPerMonth'])} a month)")
        savings_note = f"{_pct(r['savingsPct'], 1)} less than the priciest model"
    else:
        kicker = "Monthly cost at zero usage"
        per1k_note = "Cheapest model at your requests/day"
        savings_note = "No difference at zero usage"

    return f'''<section class="page-head wrap">
  <nav class="breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">›</span><a href="/calculators/">Calculators</a><span aria-hidden="true">›</span><span>AI API Cost Calculator</span></nav>
  <p class="eyebrow">FREE CALCULATOR · AI API COST</p>
  <h1>AI API Token &amp; Cost Comparison Calculator</h1>
  <p class="lede">Estimate your monthly API bill across today's major AI models. Enter your input and output tokens per month to compare <strong>14 models</strong> from OpenAI, Anthropic, Google and xAI, see the <strong>cheapest option</strong> for your workload and get the cost per 1,000 requests.</p>
  <p class="count">Free · no sign-up · everything is calculated in this browser — nothing you type is sent to a server · Rates checked December 28, 2026</p>
</section>

<section class="section wrap calc-layout" aria-label="AI API cost calculator">
  <div class="calc-card">
    <h2>Your monthly token volume</h2>
    <p class="calc-card-sub">Adjust any value — the comparison updates as you type.</p>
    <form class="calc-form" id="ai-form" novalidate>
      <div class="form-row">
        <div class="field">
          <label class="calc-label" for="ai-input">Input tokens per month</label>
          <div class="input-wrap">
            <input id="ai-input" name="inputTokens" type="text" inputmode="numeric" autocomplete="off" value="{_int(DEFAULTS['inputTokens'])}" aria-describedby="ai-input-help">
            <span class="unit">tokens</span>
          </div>
          <p class="field-help" id="ai-input-help">Prompts, context, documents and conversation history you send each month.</p>
        </div>
        <div class="field">
          <label class="calc-label" for="ai-output">Output tokens per month</label>
          <div class="input-wrap">
            <input id="ai-output" name="outputTokens" type="text" inputmode="numeric" autocomplete="off" value="{_int(DEFAULTS['outputTokens'])}" aria-describedby="ai-output-help">
            <span class="unit">tokens</span>
          </div>
          <p class="field-help" id="ai-output-help">Text the model writes back each month, including reasoning (thinking) tokens where billed.</p>
        </div>
      </div>

      <div class="form-row">
        <div class="field">
          <label class="calc-label" for="ai-req">Requests per day</label>
          <div class="input-wrap">
            <input id="ai-req" name="requestsPerDay" type="text" inputmode="numeric" autocomplete="off" value="{_int(DEFAULTS['requestsPerDay'])}" aria-describedby="ai-req-help">
            <span class="unit">req/day</span>
          </div>
          <p class="field-help" id="ai-req-help">Used only for the cost-per-1,000-requests column. A month is counted as 30 days.</p>
        </div>
        <div class="field ai-volume-hint">
          <p class="calc-label">This example</p>
          <p class="field-help">15M input + 3M output tokens a month is a typical small support bot or internal assistant. Try a preset below or type your own totals.</p>
        </div>
      </div>

      <div class="calc-actions">
        <button class="btn" type="submit">Calculate</button>
        <button class="btn btn-line" type="button" id="ai-reset">Reset</button>
      </div>
      <p class="calc-error" id="ai-error" role="alert" hidden></p>
    </form>
    <div class="chips ci-presets ai-presets" id="ai-presets" aria-label="Example presets">
      <button type="button" class="chip" data-preset="small" data-input="5000000" data-output="1000000" data-req="50">Small chatbot: 5M in / 1M out</button>
      <button type="button" class="chip" data-preset="support" data-input="15000000" data-output="3000000" data-req="100">Support bot: 15M in / 3M out</button>
      <button type="button" class="chip" data-preset="batch" data-input="60000000" data-output="12000000" data-req="500">Batch pipeline: 60M in / 12M out</button>
      <button type="button" class="chip" data-preset="agents" data-input="100000000" data-output="20000000" data-req="1000">Agent fleet: 100M in / 20M out</button>
    </div>
  </div>

  <div class="calc-card result-card" aria-live="polite" aria-atomic="false">
    <p class="calc-kicker" id="ai-kicker">{kicker}</p>
    <p class="calc-big" id="ai-big">{_usd(r["minMonthly"])}</p>
    <p class="calc-sub" id="ai-sub">{_describe_result(r)}</p>
    <div class="calc-facts calc-facts-3">
      <div><span>Cheapest model(s)</span><strong id="ai-fact-cheapest">{cheapest_short}</strong><small id="ai-fact-cheapest-note">{_cheapest_rate_note(r)}</small></div>
      <div><span>Monthly cost range</span><strong id="ai-fact-range">{_usd(r["minMonthly"])} – {_usd(r["maxMonthly"])}</strong><small id="ai-fact-range-note">{r["modelCount"]} models · {r["providerCount"]} providers · lowest to highest</small></div>
      <div><span>Savings vs. priciest</span><strong id="ai-fact-savings">{_usd(r["savings"])} / mo</strong><small id="ai-fact-savings-note">{savings_note}</small></div>
      <div><span>Cheapest: per 1,000 requests</span><strong id="ai-fact-per1k">{_usd(first_low["per1000"])}</strong><small id="ai-fact-per1k-note">{per1k_note}</small></div>
      <div><span>Cheapest: annual cost</span><strong id="ai-fact-annual">{_usd(_round2(r["minMonthly"] * 12))}</strong><small id="ai-fact-annual-note">Cheapest model · 12 × the monthly estimate</small></div>
      <div><span>Priciest model</span><strong id="ai-fact-expensive">{_usd(r["maxMonthly"])} / mo</strong><small id="ai-fact-expensive-note">{priciest_names}</small></div>
    </div>
    <div class="ci-chart-head">
      <p class="ci-chart-title">Monthly cost by model</p>
      <div class="ci-legend"><span><i class="ci-key ci-key-cost"></i>Monthly cost</span><span><i class="ci-key ci-key-lowest"></i>Lowest cost</span></div>
    </div>
    <ol class="ai-bars" id="ai-bars" aria-label="Estimated monthly cost by model, cheapest first">
{bars_html}
    </ol>
    <p class="ai-chart-note">Sorted cheapest first. Bar length is proportional to monthly cost.</p>
    <p class="calc-note" id="ai-note">{_build_note(r)}</p>
    <p class="calc-disclaimer">{DISCLAIMER}</p>
    <noscript><p class="calc-disclaimer">JavaScript is off, so the figures above show the default example: 15,000,000 input tokens and 3,000,000 output tokens per month, with 100 requests per day.</p></noscript>
  </div>
</section>

{in_article_ad_html}

<section class="section wrap" aria-labelledby="ai-table-title">
  <div class="section-head"><h2 id="ai-table-title">Full cost comparison</h2></div>
  <p class="calc-card-sub">Estimated monthly, annual and per-1,000-request cost for every model at your token volume. Standard pay-as-you-go list prices in USD, checked December 28, 2026.</p>
  <div class="table-wrap calc-table-wrap ai-table-wrap">
    <table class="calc-table ai-table">
      <caption class="sr-only">Estimated monthly and annual API cost for 14 models at 15,000,000 input tokens and 3,000,000 output tokens per month, sorted cheapest first</caption>
      <thead>
        <tr><th scope="col">Model</th><th scope="col" class="num">Input $/1M</th><th scope="col" class="num">Output $/1M</th><th scope="col" class="num">Monthly cost</th><th scope="col" class="num">Annual cost</th><th scope="col" class="num">Per 1,000 requests</th></tr>
      </thead>
      <tbody id="ai-rows">
{rows_html}
      </tbody>
    </table>
  </div>
  <ul class="ai-footnotes">
    <li><strong>OpenAI</strong> — Standard tier, short context: rates shown apply to requests with up to 272,000 input tokens. Above 272,000, Long rates apply to all input and output tokens (GPT-6.3 Astra $16 / $60, GPT-6.2 Sol $4 / $15, GPT-6.1 Terra $2 / $7.50, GPT-6 Luna $0.20 / $0.75 per 1M).</li>
    <li><strong>Anthropic</strong> — Claude Platform standard rates. Claude Haiku 5.5 is $0.10 / $0.50 for prompts up to 100,000 tokens and $0.50 / $2.50 over 100,000 tokens.</li>
    <li><strong>Google</strong> — Gemini Developer API paid tier. Gemini 3.8 Flash (and 3.6 Flash) are $0.75 / $3.75 through December 31, 2026 and $1.50 / $7.50 from January 1, 2027. Gemini 4 Carbon and Gemini 4 Neon have no free tier.</li>
    <li><strong>xAI</strong> — Grok 4.7 standard rate, 500K-token context.</li>
    <li>Prices exclude tax, prompt-caching discounts, Batch API discounts, free tiers and separate tool fees. Verify the latest rate on each provider's official pricing page.</li>
  </ul>
</section>

<section class="section wrap">
  <div class="calc-guide">
    <h2>How to use the calculator</h2>
    <ol>
      <li><strong>Input tokens per month</strong> — every token you send to the model: system prompts, user messages, retrieved documents, conversation history and tool outputs. If you only know your usage per request, multiply by your request count.</li>
      <li><strong>Output tokens per month</strong> — every token the model writes back, including reasoning (thinking) tokens where the provider bills them as output. Reasoning models can generate many more tokens than you see in the final answer.</li>
      <li><strong>Requests per day</strong> — how many API calls you make in a day. This does not change the monthly total; it is used to show the cost per 1,000 requests column over a 30-day month.</li>
      <li><strong>Compare</strong> — the table and bar chart re-rank every model from cheapest to most expensive as you type. The lowest-cost models at your volume are marked <strong>Lowest</strong>.</li>
    </ol>
    <p>Everything is calculated in your browser — nothing you type is sent to a server or stored. Prices are standard pay-as-you-go list rates in US dollars, checked against each provider's official pricing page on <strong>December 28, 2026</strong>.</p>

    <h2>What the results mean</h2>
    <ul>
      <li><strong>Lowest estimated monthly cost</strong> — the smallest monthly bill among the 14 models at your input/output mix. If two or more models tie, each is marked <strong>Lowest</strong>.</li>
      <li><strong>Input $/1M and Output $/1M</strong> — the provider's published price for one million input and one million output tokens.</li>
      <li><strong>Monthly cost</strong> — (input tokens ÷ 1,000,000 × input price) + (output tokens ÷ 1,000,000 × output price).</li>
      <li><strong>Annual cost</strong> — monthly cost × 12, assuming the same volume every month.</li>
      <li><strong>Per 1,000 requests</strong> — monthly cost ÷ (requests per day × 30) × 1,000. Useful for comparing cost per chat session, ticket or API call.</li>
    </ul>
    <p>With the default example — <strong>15,000,000 input tokens and 3,000,000 output tokens per month, 100 requests/day</strong> — GPT-6 Luna and Claude Haiku 5.5 are the cheapest at <strong>$3.00 a month</strong> each, while GPT-6.3 Astra and Claude Fable 5.2 are the most expensive at <strong>$240.00 a month</strong>. Choosing a budget model over a flagship saves $237.00 a month, or 98.8%.</p>

    <h2>How API cost is calculated</h2>
    <p>Providers bill input and output tokens separately, at different rates. The bill for one model is:</p>
    <div class="calc-formula">Monthly cost = (Input tokens ÷ 1,000,000 × Input price) + (Output tokens ÷ 1,000,000 × Output price)<br>Annual cost = Monthly cost × 12<br>Cost per 1,000 requests = Monthly cost ÷ (Requests per day × 30) × 1,000</div>
    <p>For example, GPT-6.2 Sol costs $2.00 per million input tokens and $10.00 per million output tokens. On 15 million input and 3 million output tokens a month: (15 × $2.00) + (3 × $10.00) = $30.00 + $30.00 = <strong>$60.00 a month</strong>, or $720.00 a year. The same volume at 100 requests/day works out to $20.00 per 1,000 requests.</p>
    <p>Prices are listed per 1M tokens because API bills themselves are tiny per call — a single request with 5,000 input tokens and 500 output tokens on GPT-6.2 Sol costs about $0.015. Monthly totals are simply the sum of those small per-token charges.</p>

    <h2>Current API prices (verified December 28, 2026)</h2>
    <p>These are the standard list prices used by the calculator, in US dollars per 1 million tokens. Every figure was read from the provider's own pricing page on December 28, 2026 — no third-party estimates or rumoured prices are included.</p>
    <div class="table-wrap">
      <table>
        <thead><tr><th>Model</th><th>Provider</th><th class="num">Input $/1M</th><th class="num">Output $/1M</th><th>Notes</th></tr></thead>
        <tbody>
{_guide_rate_rows()}
        </tbody>
      </table>
    </div>
    <p><strong>Price changes to watch.</strong> Gemini 3.8 Flash (and Gemini 3.6 Flash) are promotional at $0.75 / $3.75 through December 31, 2026 and double to $1.50 / $7.50 starting January 1, 2027. Google also lists cache writes on all Gemini 4 models at 1.25× the service tier's base input rate starting January 12, 2027 (with a 95% read discount, 0.05×). The calculator uses today's listed rates; if you are budgeting for 2027, model the Gemini 3.8 Flash increase separately.</p>

    <h2>Input vs. output tokens: why output costs more</h2>
    <p>Input tokens are processed together in a single pass, while output tokens are generated one at a time — each new token is fed back through the model to produce the next. That extra work is why output prices are 3 to 8 times input prices in this table: 5× on most OpenAI, Anthropic and Google models, 3× on Grok 4.7 ($2.00 input, $6.00 output) and about 8× on Gemini 3.5 Flash-Lite ($0.30 input, $2.50 output).</p>
    <p>For most chat and support workloads output is the smaller share of tokens but the larger share of the bill. On 15 million input and 3 million output tokens, GPT-6.3 Astra bills $120.00 for input and $120.00 for output — the two are equal even though output is only one-fifth of the tokens. If your app summarises long documents, input dominates; if it writes long answers or reasons at length, output dominates. Change the two totals above to see which way your own workload leans.</p>

    <h2>How to lower your API bill</h2>
    <ul>
      <li><strong>Route by task difficulty.</strong> Send classification, extraction, routing and short replies to budget models such as GPT-6 Luna, Claude Haiku 5.5 or Gemini 3.5 Flash-Lite, and reserve flagship models for work that actually needs them. On the default example, that switch cuts a $240.00 bill to $3.00.</li>
      <li><strong>Use prompt caching.</strong> Repeated system prompts, instructions and reference documents can be cached. OpenAI lists cached input at $0.40 per million for GPT-6.3 Astra (vs. $8.00 standard), and Anthropic bills cache hits at a fraction of the base input price. Check each provider's cache rules and minimum lengths.</li>
      <li><strong>Batch what is not urgent.</strong> OpenAI's Batch API is half of the Standard rate (GPT-6.3 Astra $4.00 / $20.00), and Google's Gemini Batch API is a 50% cost reduction on paid tier. Good for nightly summaries, backfills and evaluations.</li>
      <li><strong>Trim context before you send it.</strong> Long conversations, full web pages and large PDFs add input tokens on every call. Summarise history, retrieve only the relevant passages and avoid re-sending unchanged documents.</li>
      <li><strong>Limit thinking and output length.</strong> Reasoning tokens bill as output. Set reasoning effort and max output tokens per task instead of leaving them open.</li>
      <li><strong>Set budgets and alerts.</strong> Every major platform lets you set spend limits or billing alerts. Check the usage dashboard weekly — a single runaway loop or prompt can multiply your monthly estimate.</li>
    </ul>

    <h2>What the estimate leaves out</h2>
    <ul>
      <li><strong>Caching, batch and promotional rates.</strong> The calculator uses standard, real-time list prices only. Cache writes, cache hits, Batch API discounts, Flex/background tiers and temporary promotions are excluded.</li>
      <li><strong>Long-context surcharges.</strong> OpenAI requests above 272,000 input tokens bill at Long rates, and Claude Haiku 5.5 prompts over 100,000 tokens bill at $0.50 / $2.50 per million.</li>
      <li><strong>Regional and data-residency premiums.</strong> OpenAI adds 10% for regional processing on models released on or after March 5, 2026, and Anthropic's US-only inference adds a 1.1× multiplier on Claude 4.6 and later models.</li>
      <li><strong>Fast or priority tiers.</strong> OpenAI Fast mode is twice the Standard rate, Anthropic fast mode has its own higher prices, and Google sells priority inference separately.</li>
      <li><strong>Tool and platform fees.</strong> Web search, Google Search grounding, code execution containers, file storage and speech or image models are billed separately from text tokens.</li>
      <li><strong>Taxes.</strong> All amounts are pre-tax US dollars.</li>
    </ul>

    <h2>Frequently asked questions</h2>
    {_faq_html(AI_FAQ)}

    <div class="sources">
      <h2>Official pricing sources</h2>
      <ul>
        <li><a href="https://developers.openai.com/api/docs/pricing" target="_blank" rel="noopener noreferrer">OpenAI API — Pricing (checked December 28, 2026)</a></li>
        <li><a href="https://developers.openai.com/api/docs/models" target="_blank" rel="noopener noreferrer">OpenAI API — Models and per-token prices</a></li>
        <li><a href="https://platform.claude.com/docs/en/about-claude/pricing" target="_blank" rel="noopener noreferrer">Anthropic — Claude Platform pricing</a></li>
        <li><a href="https://ai.google.dev/gemini-api/docs/pricing" target="_blank" rel="noopener noreferrer">Google — Gemini Developer API pricing</a></li>
        <li><a href="https://docs.x.ai/docs/models" target="_blank" rel="noopener noreferrer">xAI — Grok models &amp; pricing</a></li>
      </ul>
    </div>
    <p class="calc-count">Last reviewed: December 28, 2026 · General information only — prices change frequently. Verify the latest rates on each provider's official pricing page before you budget.</p>
  </div>
</section>

<script src="/assets/calculators/ai-api-cost.js" defer></script>'''


# ---------------------------------------------------------------------------
# Assembly: called from build.py
# ---------------------------------------------------------------------------

def calculator_pages(site: dict, base: str, head_block, page_shell, in_article_ad, esc):
    """Return (list[(relpath, html)], list[(loc, lastmod, changefreq, priority)])."""
    client = site["adsense_client"]
    ad_html = in_article_ad(client)
    pages_out = []
    sitemap = []

    # ---- hub /calculators/ ----
    hub_url = f"{base}/calculators/"
    hub_ld = [
        {
            "@type": "CollectionPage",
            "name": f'Free Calculators — {site["name"]}',
            "url": hub_url,
            "description": "Free browser-based calculators from StackBrief, starting with an AI API token and cost comparison calculator.",
            "inLanguage": "en-US",
            "isPartOf": {"@type": "WebSite", "name": site["name"], "url": base + "/"},
        },
        {
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "AI API Token & Cost Comparison Calculator",
                 "url": f"{base}/calculators/ai-api-cost/"},
            ],
        },
        _breadcrumb_ld(base, [("Home", "/"), ("Calculators", "/calculators/")]),
    ]
    hub_head = head_block(
        site,
        title=f'Free Calculators — AI API Cost Comparison | {site["name"]}',
        description="Free browser-based calculators from StackBrief: compare monthly AI API costs across OpenAI, Anthropic, Google and xAI models using official list prices.",
        canonical=hub_url,
        og_type="website",
        og_image="/assets/images/og-default.jpg",
        jsonld=hub_ld,
    )
    pages_out.append(("calculators/index.html",
                      page_shell(site, head_html=hub_head, active="calculators", main_html=_hub_main(ad_html))))
    sitemap.append((hub_url, CALC_LASTMOD, "weekly", "0.9"))

    # ---- AI API Token & Cost Comparison Calculator ----
    ci_url = f"{base}/calculators/ai-api-cost/"
    ci_ld = [
        {
            "@type": "WebApplication",
            "name": "AI API Token & Cost Comparison Calculator",
            "url": ci_url,
            "applicationCategory": "DeveloperApplication",
            "operatingSystem": "Any (web browser)",
            "browserRequirements": "JavaScript",
            "inLanguage": "en-US",
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
            "description": "Compare monthly AI API costs across 14 models from OpenAI, Anthropic, Google and xAI. Enter monthly input and output tokens to see the cheapest model, a full cost table, annual cost and cost per 1,000 requests using official rates checked December 28, 2026.",
            "publisher": {"@type": "Organization", "name": site["name"], "url": base + "/"},
        },
        _breadcrumb_ld(base, [
            ("Home", "/"),
            ("Calculators", "/calculators/"),
            ("AI API Cost Calculator", "/calculators/ai-api-cost/"),
        ]),
        _faq_jsonld(AI_FAQ),
    ]
    ci_head = head_block(
        site,
        title=f'AI API Token & Cost Comparison Calculator (December 2026) | {site["name"]}',
        description="Free AI API cost calculator: enter monthly input and output tokens to compare GPT-6, Claude, Gemini and Grok pricing, find the cheapest model for your workload and see cost per 1,000 requests. Official rates checked December 28, 2026.",
        canonical=ci_url,
        og_type="website",
        og_image="/assets/images/og-default.jpg",
        jsonld=ci_ld,
    )
    pages_out.append(("calculators/ai-api-cost/index.html",
                      page_shell(site, head_html=ci_head, active="calculators", main_html=_ai_cost_main(site, ad_html))))
    sitemap.append((ci_url, CALC_LASTMOD, "weekly", "0.9"))

    return pages_out, sitemap


def home_calc_section() -> str:
    """Free calculators section placed near the top of the home page."""
    return (
        '\n<section class="section wrap" aria-labelledby="calc-title">\n'
        '  <div class="section-head"><h2 id="calc-title">Free calculators</h2>'
        '<div class="section-links"><a class="section-more" href="/calculators/">All calculators <span aria-hidden="true">→</span></a></div></div>\n'
        '  <div class="calc-grid calc-grid-single">'
        '<a class="calc-tile" href="/calculators/ai-api-cost/">'
        '<span class="calc-tile-icon" aria-hidden="true">AI</span>'
        '<span class="calc-tile-kicker">AI API COST · DEC 2026 RATES</span>'
        '<strong class="calc-tile-title">AI API Token &amp; Cost Comparison Calculator</strong>'
        '<span class="calc-tile-desc">Enter your monthly input and output tokens to compare 14 OpenAI, Anthropic, Google and xAI '
        'models — monthly cost for each, the cheapest pick for your workload and cost per 1,000 requests.</span>'
        '<span class="calc-tile-more">Open the calculator <span aria-hidden="true">→</span></span>'
        '</a>'
        '</div>\n'
        '</section>\n'
    )
