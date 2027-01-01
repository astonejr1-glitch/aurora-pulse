#!/usr/bin/env python3
"""
AuroraPulse Static SEO Site Generator.
Writes a complete, zero-JS-framework, Cloudflare Pages / GitHub Pages ready site into ./dist/
including index.html, 50 programmatic US state aurora pages, api/latest.json, sitemap.xml, robots.txt.
"""

import html
import json
import os
from pathlib import Path
from core import collect_space_weather

ROOT = Path(__file__).resolve().parent
DIST = ROOT / "dist"
SITE_URL = os.environ.get("AURORA_SITE_URL", "https://aurorapulse.pages.dev").rstrip("/")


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
.ad-slot{border:1px dashed #263650;border-radius:8px;padding:14px;text-align:center;color:#526580;font-size:12px;margin:18px 0}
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
footer{margin-top:36px;padding-top:16px;border-top:1px solid var(--border);font-size:12px;color:var(--muted);display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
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
<title>Live Aurora Forecast Tonight &amp; Kp Index ({cur["kp"]:.2f}) — AuroraPulse</title>
<meta name="description" content="Live NOAA Kp index ({cur["kp"]:.2f}), 24h peak Kp ({cur["peak_24h_kp"]:.2f}), solar wind speed, 50-state Aurora Borealis visibility forecast, and drone GPS storm risk updated automatically.">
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

  <!-- AdSense / Display Ad Slot (Replace with AdSense script after domain approval) -->
  <div class="ad-slot">Display Ad Slot — Top Leaderboard</div>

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

  <footer>
    <span>Data source: Official NOAA Space Weather Prediction Center (public domain).</span>
    <span>Auto-generated static build · <a href="api/latest.json">Download Live JSON</a></span>
  </footer>
</div>
<script>
function filterStates(q){{
  q = q.trim().toLowerCase();
  document.querySelectorAll('#stateBody tr').forEach(tr => {{
    tr.style.display = (!q || tr.dataset.name.includes(q)) ? '' : 'none';
  }});
}}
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

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aurora Forecast Tonight in {html.escape(st["state"])} ({st["abbr"]}) — Live Kp {cur["kp"]:.1f} | AuroraPulse</title>
<meta name="description" content="Can you see the Northern Lights in {html.escape(st["state"])} tonight? Live NOAA Kp is {cur["kp"]:.2f} (24h peak {cur["peak_24h_kp"]:.2f}). {html.escape(st["state"])} requires Kp {st["min_kp_horizon"]:.1f}+ for horizon views.">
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

  <div class="ad-slot">Display Ad Slot — State Forecast Unit</div>

  <h2>48-Hour NOAA Kp Forecast</h2>
  <div class="card">{render_forecast_bars(data["forecast_3day"])}</div>

  <h2>Viewing Tips for {html.escape(st["state"])}</h2>
  <div class="card">
    <p style="font-size:14px;color:var(--muted)">
      In <strong>{html.escape(st["state"])}</strong>, faint auroral arcs typically appear low on the northern horizon once planetary geomagnetic activity reaches <strong>Kp {st["min_kp_horizon"]:.1f}</strong> or higher, and expand overhead near <strong>Kp {st["min_kp_overhead"]:.1f}</strong>. Best viewing occurs between 10 PM and 2 AM local time away from city light pollution when IMF Bz turns southward (negative nT).
    </p>
  </div>

  <h2>Nearby &amp; Similar-Latitude States</h2>
  <div class="card" style="font-size:13px">{links}</div>

  <footer>
    <span>Official NOAA SWPC feed · Auto-refreshed</span>
    <span><a href="../index.html">Back to Live Dashboard</a></span>
  </footer>
</div>
</body>
</html>"""


def main():
    data = collect_space_weather()
    (DIST / "states").mkdir(parents=True, exist_ok=True)
    (DIST / "api").mkdir(parents=True, exist_ok=True)

    (DIST / "api" / "latest.json").write_text(json.dumps(data, indent=2))
    (DIST / "index.html").write_text(build_index(data))

    urls = [f"{SITE_URL}/"]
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

    print(f"Built AuroraPulse static site in {DIST}: index.html + {len(data['us_states'])} state pages + api/latest.json")


if __name__ == "__main__":
    main()
