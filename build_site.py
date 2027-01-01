#!/usr/bin/env python3
"""
AuroraPulse Static SEO Site Generator.
Writes a complete, zero-JS-framework, GitHub Pages / Cloudflare Pages ready site into ./dist/
including index.html, 50 programmatic US state aurora pages, privacy.html, api/latest.json, sitemap.xml, robots.txt.
"""

import html
import json
import os
import shutil
import subprocess
from pathlib import Path
from core import collect_space_weather

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SITE_URL = os.environ.get("AURORA_SITE_URL", "https://astonejr1-glitch.github.io/aurora-pulse").rstrip("/")
GOOGLE_SITE_VERIFICATION = os.environ.get("GOOGLE_SITE_VERIFICATION", "").strip()
ADSENSE_CLIENT_ID = os.environ.get("ADSENSE_CLIENT_ID", "").strip()
APIFY_URL = os.environ.get("AURORA_APIFY_URL", "").strip()
PAY_WALLETS = [
    ("btc", "BTC", "Bitcoin Network", "#f7931a", os.environ.get("PAY_BTC_ADDR", "").strip()),
    ("sol", "SOL", "Solana Network", "#14f195", os.environ.get("PAY_SOL_ADDR", "").strip()),
    ("eth", "ETH", "Ethereum Mainnet", "#627eea", os.environ.get("PAY_ETH_ADDR", "").strip()),
]


BASE_CSS = """
:root{--bg:#060b14;--card:#0e1726;--border:#1e2d45;--text:#e6edf7;--muted:#94a3b8;--accent:#38bdf8;--green:#4ade80}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--bg);color:var(--text);font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.55;padding:18px 14px 64px}
a{color:var(--accent);text-decoration:none}
a:hover{text-decoration:underline}
.wrap{max-width:960px;margin:0 auto}
header{border-bottom:1px solid var(--border);padding-bottom:16px;margin-bottom:20px;display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:10px}
.brand{font-size:1.5rem;font-weight:700;letter-spacing:-0.02em;color:#f8fafc}
.brand span{color:var(--green)}
.meta{font-size:12px;color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:18px}
.card{background:var(--card);border:1px solid var(--border);border-radius:10px;padding:15px}
.k-label{font-size:11px;text-transform:uppercase;letter-spacing:0.08em;color:var(--muted)}
.k-val{font-size:1.9rem;font-weight:800;margin:4px 0}
.pill{display:inline-block;padding:3px 9px;border-radius:999px;font-size:11px;font-weight:700;letter-spacing:0.05em}
.ad-wrap{margin:18px 0;min-height:90px;text-align:center}
.cta-bar{background:linear-gradient(135deg,#0d1b2e,#10253a);border:1px solid #1f3b5c;border-radius:10px;padding:14px 16px;margin:18px 0;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;font-size:13px}
.btn{display:inline-block;background:var(--accent);color:#04111d;font-weight:700;padding:7px 14px;border-radius:7px;font-size:12.5px}
.btn:hover{text-decoration:none;opacity:0.92}
h2{font-size:1.15rem;margin:24px 0 10px;color:#f1f5f9}
.bars{display:flex;align-items:flex-end;gap:4px;height:120px;padding:10px 6px 4px;background:#09111f;border-radius:8px;overflow-x:auto}
.bar-col{flex:1;min-width:18px;display:flex;flex-direction:column;align-items:center;gap:4px}
.bar{width:100%;border-radius:3px 3px 0 0;min-height:4px}
.bar-lbl{font-size:9px;color:var(--muted)}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:left;padding:9px 8px;border-bottom:1px solid var(--border)}
th{color:var(--muted);font-size:11px;text-transform:uppercase;letter-spacing:0.06em}
input.search{width:100%;padding:10px 12px;border-radius:8px;border:1px solid var(--border);background:#09111f;color:var(--text);font-size:14px;margin-bottom:10px}
.alert-item{border-left:3px solid #f5be36;padding:8px 12px;background:#0c1424;margin-bottom:8px;border-radius:0 6px 6px 0;font-size:13px}
.faq-q{font-weight:700;color:#f8fafc;margin-top:10px;font-size:14px}
.faq-a{font-size:13.5px;color:var(--muted);margin-top:3px}
.pay-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin-top:10px}
.pay-card{background:#09111f;border:1px solid var(--border);border-radius:10px;padding:12px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:8px}
.pay-qr{width:116px;height:116px;background:#fff;padding:6px;border-radius:8px;display:block}
.pay-addr{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:10.5px;color:#cbd5e1;word-break:break-all;background:#0e1726;padding:6px 8px;border-radius:6px;border:1px solid var(--border);width:100%}
.copy-btn{cursor:pointer;background:#16243a;color:#e2e8f0;border:1px solid #2b4163;border-radius:6px;padding:6px 12px;font-size:12px;font-weight:600;width:100%}
.copy-btn:hover{background:#1e3250}
footer{margin-top:36px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
"""


def head_extras(title: str, desc: str, canonical: str, ld_json: dict) -> str:
    parts = [
        f'<link rel="canonical" href="{html.escape(canonical)}">',
        f'<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="AuroraPulse">',
        f'<meta property="og:title" content="{html.escape(title)}">',
        f'<meta property="og:description" content="{html.escape(desc)}">',
        f'<meta property="og:url" content="{html.escape(canonical)}">',
        f'<meta name="twitter:card" content="summary">',
        f'<meta name="twitter:title" content="{html.escape(title)}">',
        f'<meta name="twitter:description" content="{html.escape(desc)}">',
    ]
    if GOOGLE_SITE_VERIFICATION:
        parts.append(f'<meta name="google-site-verification" content="{html.escape(GOOGLE_SITE_VERIFICATION)}">')
    if ADSENSE_CLIENT_ID:
        parts.append(
            f'<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={html.escape(ADSENSE_CLIENT_ID)}" crossorigin="anonymous"></script>'
        )
    parts.append(f'<script type="application/ld+json">{json.dumps(ld_json, separators=(",", ":"))}</script>')
    return "\n".join(parts)


def render_ad_unit(slot_name: str) -> str:
    if not ADSENSE_CLIENT_ID:
        return ""
    return (
        f'<div class="ad-wrap" data-slot="{html.escape(slot_name)}">'
        f'<ins class="adsbygoogle" style="display:block" data-ad-client="{html.escape(ADSENSE_CLIENT_ID)}" data-ad-format="auto" data-full-width-responsive="true"></ins>'
        f'<script>(adsbygoogle = window.adsbygoogle || []).push({{}});</script>'
        f'</div>'
    )


def render_api_cta(rel_api_path: str) -> str:
    if APIFY_URL:
        btn = f'<a class="btn" href="{html.escape(APIFY_URL)}" rel="noopener" target="_blank">Use Hosted Apify API →</a>'
    else:
        btn = f'<a class="btn" href="{html.escape(rel_api_path)}">Open Live JSON Feed →</a>'
    return (
        '<div class="cta-bar">'
        '<div><strong>Building a drone pre-flight check, aurora alert bot, or weather dashboard?</strong>'
        '<div class="meta">Consume normalized NOAA Kp, solar wind, IMF Bz &amp; 50-state visibility JSON automatically.</div></div>'
        f'{btn}'
        '</div>'
    )


def render_crypto_pay(rel_prefix: str = "") -> str:
    active = [w for w in PAY_WALLETS if w[4]]
    if not active:
        return ""
    cards = []
    for key, sym, net, color, addr in active:
        qr_path = f"{rel_prefix}qr/{key}.svg"
        cards.append(
            f'<div class="pay-card">'
            f'<span class="pill" style="background:{color}22;color:{color}">{sym} · {html.escape(net)}</span>'
            f'<img class="pay-qr" src="{qr_path}" alt="{sym} payment QR code" loading="lazy">'
            f'<div class="pay-addr">{html.escape(addr)}</div>'
            f'<button class="copy-btn" type="button" onclick="copyWallet(this,\'{html.escape(addr)}\')">Copy {sym} Address</button>'
            f'</div>'
        )
    return (
        '<h2 id="support">Support AuroraPulse / Commercial API (BTC · SOL · ETH)</h2>'
        '<div class="card">'
        '<div class="meta">Keep live 30-minute NOAA telemetry free and ad-light — or fund commercial API usage directly via crypto:</div>'
        f'<div class="pay-grid">{"".join(cards)}</div>'
        '</div>'
    )


COPY_JS = """
function copyWallet(btn, addr){
  const orig = btn.textContent;
  const done = () => { btn.textContent = 'Copied ✓'; setTimeout(() => { btn.textContent = orig; }, 1600); };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(addr).then(done).catch(() => { prompt('Copy address:', addr); });
  } else {
    prompt('Copy address:', addr);
  }
}
"""


def kp_bar_color(kp: float) -> str:
    if kp >= 7:
        return "#ff5e3a"
    if kp >= 5:
        return "#4ade80"
    if kp >= 4:
        return "#38bdf8"
    return "#475569"


def render_forecast_bars(forecast_rows: list) -> str:
    cols = []
    for row in forecast_rows[:16]:
        kp = float(row["kp"])
        h_pct = max(6, min(100, int((kp / 9.0) * 100)))
        col = kp_bar_color(kp)
        t_lbl = (row.get("time_tag") or "")[5:13].replace("T", " ")
        cols.append(
            f'<div class="bar-col" title="{html.escape(row["time_tag"])} UTC: Kp {kp}">'
            f'<div style="font-size:10px;color:{col};font-weight:700">{kp:.1f}</div>'
            f'<div class="bar" style="height:{h_pct}px;background:{col}"></div>'
            f'<div class="bar-lbl">{html.escape(t_lbl)}</div>'
            f'</div>'
        )
    return '<div class="bars">' + "".join(cols) + "</div>"


def build_index(data: dict) -> str:
    cur = data["current"]
    sw = cur["solar_wind"]
    drone = data["drone_gps_risk"]
    ham = data["ham_radio"]
    storm = cur["storm"]

    title = f'Live Aurora Forecast Tonight & Kp Index ({cur["kp"]:.2f}) — AuroraPulse'
    desc = (
        f'Live NOAA Kp index ({cur["kp"]:.2f}), 24h peak Kp ({cur["peak_24h_kp"]:.2f}), '
        f'solar wind speed, 50-state Aurora Borealis visibility forecast, and drone GPS storm risk updated every 30 minutes.'
    )
    canonical = f"{SITE_URL}/"
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebSite",
                "name": "AuroraPulse",
                "url": canonical,
                "description": desc,
            },
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "What is the live Kp index right now?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f'The current planetary Kp index from NOAA SWPC is {cur["kp"]:.2f} ({storm["code"]} - {storm["label"]}), with a 24-hour forecast peak of Kp {cur["peak_24h_kp"]:.2f}.',
                        },
                    },
                    {
                        "@type": "Question",
                        "name": "Is it safe to fly a GPS drone right now?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": f'Current drone/UAV geomagnetic GPS interference risk is {drone["level"]}: {drone["summary"]}',
                        },
                    },
                ],
            },
        ],
    }

    rows_html = []
    for st in data["us_states"]:
        t24 = st["tonight"]
        t72 = st["next_72h"]
        rows_html.append(
            f'<tr data-name="{html.escape(st["state"].lower())} {html.escape(st["abbr"].lower())}">'
            f'<td><a href="states/{st["slug"]}.html"><strong>{html.escape(st["state"])}</strong> ({st["abbr"]})</a></td>'
            f'<td><span class="pill" style="background:{t24["color"]}22;color:{t24["color"]}">{html.escape(t24["status"])}</span></td>'
            f'<td><span style="color:{t72["color"]};font-size:12px">{html.escape(t72["status"])}</span></td>'
            f'<td>Kp {st["min_kp_horizon"]:.1f}+</td>'
            f'</tr>'
        )

    alerts_html = "".join(
        f'<div class="alert-item"><strong>{html.escape(a["headline"])}</strong><div class="meta">{html.escape(str(a["issued_utc"]))} UTC · {html.escape(str(a["product_id"]))}</div></div>'
        for a in data["alerts"]
    ) or '<div class="meta">No active NOAA Space Weather alerts.</div>'

    wind_str = f'{sw["speed_km_s"]} km/s' if sw["speed_km_s"] is not None else "—"
    bz_str = f'{sw["bz_nt"]} nT' if sw["bz_nt"] is not None else "—"
    flux_str = f'{ham["f107_flux"]}' if ham["f107_flux"] is not None else "—"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{head_extras(title, desc, canonical, ld)}
<style>{BASE_CSS}</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="brand">Aurora<span>Pulse</span></div>
      <div class="meta">Live NOAA SWPC Aurora Forecast, Solar Wind &amp; Drone GPS Risk</div>
    </div>
    <div class="meta">Updated: <strong>{html.escape(data["generated_utc"])}</strong> · <a href="api/latest.json">JSON API</a></div>
  </header>

  <div class="grid">
    <div class="card">
      <div class="k-label">Live Planetary Kp Index</div>
      <div class="k-val" style="color:{storm["color"]}">{cur["kp"]:.2f}</div>
      <span class="pill" style="background:{storm["color"]}22;color:{storm["color"]}">{storm["code"]} · {html.escape(storm["label"])}</span>
      <div class="meta" style="margin-top:6px">24h Peak: <strong>Kp {cur["peak_24h_kp"]:.2f}</strong> · 72h Peak: <strong>Kp {cur["peak_72h_kp"]:.2f}</strong></div>
    </div>
    <div class="card">
      <div class="k-label">Solar Wind &amp; IMF Bz</div>
      <div class="k-val">{wind_str}</div>
      <div class="meta">IMF Bz: <strong>{bz_str}</strong> ({html.escape(sw["bz_orientation"])})</div>
      <div class="meta" style="margin-top:4px">NOAA Scales: R{cur["scales"]["R"]} · S{cur["scales"]["S"]} · G{cur["scales"]["G"]}</div>
    </div>
    <div class="card">
      <div class="k-label">Drone / UAV GPS Risk</div>
      <div class="k-val" style="color:{drone["color"]}">{drone["level"]}</div>
      <div class="meta">{html.escape(drone["summary"])}</div>
    </div>
    <div class="card">
      <div class="k-label">Ham Radio HF Propagation</div>
      <div class="k-val" style="font-size:1.35rem">F10.7: {flux_str}</div>
      <div class="meta">{html.escape(ham["summary"])}</div>
    </div>
  </div>

  {render_ad_unit("top-leaderboard")}

  <h2>48-Hour NOAA Kp Index Forecast (3-Hour Blocks, UTC)</h2>
  <div class="card">{render_forecast_bars(data["forecast_3day"])}</div>

  <h2>Can You See the Northern Lights Tonight? (All 50 US States)</h2>
  <div class="card">
    <input class="search" id="stateFilter" type="search" placeholder="Search state (e.g., Montana, Michigan, NY, Alaska)..." oninput="filterStates(this.value)">
    <div style="overflow-x:auto">
      <table>
        <thead><tr><th>State</th><th>Tonight (24h Peak Kp {cur["peak_24h_kp"]:.1f})</th><th>72-Hour Outlook</th><th>Min Kp Needed</th></tr></thead>
        <tbody id="stateBody">{"".join(rows_html)}</tbody>
      </table>
    </div>
  </div>

  <h2>Official NOAA Space Weather Warnings &amp; Alerts</h2>
  <div class="card">{alerts_html}</div>

  {render_api_cta("api/latest.json")}
  {render_crypto_pay("")}

  <footer>
    <span>Data source: Official NOAA Space Weather Prediction Center (public domain).</span>
    <span><a href="api/latest.json">Live JSON</a> · <a href="#support">Pay with BTC/SOL/ETH</a> · <a href="privacy.html">About &amp; Privacy</a></span>
  </footer>
</div>
<script>
function filterStates(q){{
  q = q.trim().toLowerCase();
  document.querySelectorAll('#stateBody tr').forEach(tr => {{
    tr.style.display = (!q || tr.dataset.name.includes(q)) ? '' : 'none';
  }});
}}
{COPY_JS}
</script>
</body>
</html>"""


def build_state_page(data: dict, st: dict) -> str:
    cur = data["current"]
    t24 = st["tonight"]
    t72 = st["next_72h"]
    drone = data["drone_gps_risk"]
    sw = cur["solar_wind"]
    neighbors = [x for x in data["us_states"] if abs(x["min_kp_horizon"] - st["min_kp_horizon"]) <= 0.5 and x["slug"] != st["slug"]][:8]
    links = " · ".join(f'<a href="{n["slug"]}.html">{html.escape(n["state"])}</a>' for n in neighbors)

    title = f'Aurora Forecast Tonight in {st["state"]} ({st["abbr"]}) — Live Kp {cur["kp"]:.1f} | AuroraPulse'
    desc = (
        f'Can you see the Northern Lights in {st["state"]} tonight? Live NOAA Kp is {cur["kp"]:.2f} '
        f'(24h peak {cur["peak_24h_kp"]:.2f}). {st["state"]} requires Kp {st["min_kp_horizon"]:.1f}+ for horizon views.'
    )
    canonical = f'{SITE_URL}/states/{st["slug"]}.html'
    ld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": f'Can you see the Northern Lights in {st["state"]} tonight?',
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f'Tonight\'s aurora outlook for {st["state"]} is "{t24["status"]}" based on a live NOAA Kp index of {cur["kp"]:.2f} and a 24-hour peak forecast of Kp {cur["peak_24h_kp"]:.2f}.',
                },
            },
            {
                "@type": "Question",
                "name": f'What Kp index is needed to see the aurora in {st["state"]}?',
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": f'{st["state"]} typically requires a geomagnetic Kp index of {st["min_kp_horizon"]:.1f}+ to spot auroras low on the northern horizon, and Kp {st["min_kp_overhead"]:.1f}+ for overhead displays.',
                },
            },
        ],
    }

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{head_extras(title, desc, canonical, ld)}
<style>{BASE_CSS}</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="brand"><a href="../index.html" style="color:inherit;text-decoration:none">Aurora<span>Pulse</span></a></div>
      <div class="meta"><a href="../index.html">← All 50 States &amp; Live Space Weather</a></div>
    </div>
    <div class="meta">Updated: <strong>{html.escape(data["generated_utc"])}</strong></div>
  </header>

  <h1 style="font-size:1.55rem;margin-bottom:12px">Aurora Borealis Forecast Tonight: {html.escape(st["state"])} ({st["abbr"]})</h1>

  <div class="grid">
    <div class="card">
      <div class="k-label">Tonight's Outlook in {html.escape(st["state"])}</div>
      <div class="k-val" style="font-size:1.3rem;color:{t24["color"]}">{html.escape(t24["status"])}</div>
      <div class="meta">72-Hour Outlook: <strong style="color:{t72["color"]}">{html.escape(t72["status"])}</strong></div>
    </div>
    <div class="card">
      <div class="k-label">Kp Threshold for {html.escape(st["state"])}</div>
      <div class="k-val">Kp {st["min_kp_horizon"]:.1f}+</div>
      <div class="meta">Overhead aurora: Kp {st["min_kp_overhead"]:.1f}+ · Current Kp: <strong>{cur["kp"]:.2f}</strong> (24h Peak: <strong>{cur["peak_24h_kp"]:.2f}</strong>)</div>
    </div>
    <div class="card">
      <div class="k-label">Solar Wind &amp; Drone GPS Risk</div>
      <div class="k-val" style="font-size:1.35rem;color:{drone["color"]}">GPS Risk: {drone["level"]}</div>
      <div class="meta">Wind: {sw["speed_km_s"] or "—"} km/s · IMF Bz: {sw["bz_nt"] if sw["bz_nt"] is not None else "—"} nT</div>
    </div>
  </div>

  {render_ad_unit("state-forecast-unit")}

  <h2>48-Hour NOAA Kp Forecast</h2>
  <div class="card">{render_forecast_bars(data["forecast_3day"])}</div>

  <h2>{html.escape(st["state"])} Northern Lights FAQ &amp; Viewing Tips</h2>
  <div class="card">
    <div class="faq-q">Can you see the Northern Lights in {html.escape(st["state"])} tonight?</div>
    <div class="faq-a">Current outlook: <strong>{html.escape(t24["status"])}</strong> (72-hour outlook: {html.escape(t72["status"])}). Live NOAA planetary Kp is {cur["kp"]:.2f} with a 24-hour peak forecast of Kp {cur["peak_24h_kp"]:.2f}.</div>
    <div class="faq-q">What Kp index is needed for {html.escape(st["state"])}?</div>
    <div class="faq-a">In <strong>{html.escape(st["state"])}</strong>, faint auroral arcs typically appear low on the northern horizon at <strong>Kp {st["min_kp_horizon"]:.1f}+</strong> and expand overhead near <strong>Kp {st["min_kp_overhead"]:.1f}+</strong>. Best viewing occurs between 10 PM and 2 AM local time away from city light pollution when IMF Bz turns southward (negative nT).</div>
  </div>

  <h2>Nearby &amp; Similar-Latitude States</h2>
  <div class="card" style="font-size:13px">{links}</div>

  {render_api_cta("../api/latest.json")}
  {render_crypto_pay("../")}

  <footer>
    <span>Official NOAA SWPC feed · Auto-refreshed every 30 min</span>
    <span><a href="../index.html">Live Dashboard</a> · <a href="#support">BTC/SOL/ETH</a> · <a href="../privacy.html">About &amp; Privacy</a></span>
  </footer>
</div>
<script>{COPY_JS}</script>
</body>
</html>"""


def build_privacy_page(data: dict) -> str:
    title = "About & Privacy Policy — AuroraPulse"
    desc = "About AuroraPulse live NOAA space weather telemetry, public-domain data attribution, and privacy policy."
    canonical = f"{SITE_URL}/privacy.html"
    ld = {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": canonical}
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{head_extras(title, desc, canonical, ld)}
<style>{BASE_CSS}</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <div class="brand"><a href="index.html" style="color:inherit;text-decoration:none">Aurora<span>Pulse</span></a></div>
      <div class="meta"><a href="index.html">← Back to Live Aurora Dashboard</a></div>
    </div>
    <div class="meta">Updated: <strong>{html.escape(data["generated_utc"])}</strong></div>
  </header>

  <h1 style="font-size:1.5rem;margin-bottom:14px">About AuroraPulse &amp; Privacy Policy</h1>
  <div class="card" style="font-size:14px;color:var(--muted)">
    <p style="margin-bottom:12px"><strong>About:</strong> AuroraPulse automatically aggregates public-domain space weather feeds published by the U.S. National Oceanic and Atmospheric Administration Space Weather Prediction Center (NOAA SWPC) every 30 minutes to provide accessible Kp index forecasts, 50-state aurora visibility estimates, drone GPS storm risk levels, and ham radio HF conditions.</p>
    <p style="margin-bottom:12px"><strong>No Personal Data Collected:</strong> AuroraPulse is a static informational site. We do not require accounts, do not collect or sell personal information, and do not store user location data.</p>
    <p style="margin-bottom:12px"><strong>Third-Party Advertising &amp; Hosting:</strong> Static pages are served via GitHub Pages. When third-party advertising networks (such as Google AdSense) are enabled, those partners may use cookies to serve relevant ads; visitors can manage ad personalization through Google Ad Settings.</p>
    <p><strong>Disclaimer:</strong> Space weather forecasts are informational only. Drone pilots, aviators, and radio operators should verify official NOAA and FAA advisories prior to operations.</p>
  </div>

  <footer>
    <span>Official NOAA SWPC public-domain telemetry</span>
    <span><a href="index.html">Back to Live Dashboard</a></span>
  </footer>
</div>
</body>
</html>"""


def generate_qr_assets() -> None:
    qr_dir = DIST / "qr"
    qr_dir.mkdir(parents=True, exist_ok=True)
    qrencode_bin = shutil.which("qrencode")
    for key, _sym, _net, _col, addr in PAY_WALLETS:
        if addr and qrencode_bin:
            subprocess.run(
                [qrencode_bin, "-t", "SVG", "-m", "2", "--svg-path", "-o", str(qr_dir / f"{key}.svg"), addr],
                check=True,
            )


def main():
    data = collect_space_weather()
    (DIST / "states").mkdir(parents=True, exist_ok=True)
    (DIST / "api").mkdir(parents=True, exist_ok=True)
    generate_qr_assets()

    (DIST / "api" / "latest.json").write_text(json.dumps(data, indent=2))
    (DIST / "index.html").write_text(build_index(data))
    (DIST / "privacy.html").write_text(build_privacy_page(data))

    urls = [f"{SITE_URL}/", f"{SITE_URL}/privacy.html"]
    for st in data["us_states"]:
        p = DIST / "states" / f"{st['slug']}.html"
        p.write_text(build_state_page(data, st))
        urls.append(f"{SITE_URL}/states/{st['slug']}.html")

    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for u in urls:
        sitemap += f"  <url><loc>{u}</loc><lastmod>{data['generated_utc']}</lastmod><changefreq>hourly</changefreq></url>\n"
    sitemap += "</urlset>\n"
    (DIST / "sitemap.xml").write_text(sitemap)
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")

    print(f"Built AuroraPulse static site in {DIST}: index.html + {len(data['us_states'])} state pages + privacy.html + api/latest.json")


if __name__ == "__main__":
    main()
