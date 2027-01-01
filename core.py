#!/usr/bin/env python3
"""
AuroraPulse Core Engine — Zero-dependency NOAA SWPC live data collector & normalizer.
Powers both the static SEO utility website and the Apify Store Actor.
"""

import json
import urllib.request
from datetime import datetime, timezone

URLS = {
    "kp_observed": "https://services.swpc.noaa.gov/products/noaa-planetary-k-index.json",
    "kp_forecast": "https://services.swpc.noaa.gov/products/noaa-planetary-k-index-forecast.json",
    "scales": "https://services.swpc.noaa.gov/products/noaa-scales.json",
    "solar_wind": "https://services.swpc.noaa.gov/json/rtsw/rtsw_wind_1m.json",
    "solar_mag": "https://services.swpc.noaa.gov/json/rtsw/rtsw_mag_1m.json",
    "flux_107": "https://services.swpc.noaa.gov/json/f107_cm_flux.json",
    "alerts": "https://services.swpc.noaa.gov/products/alerts.json",
}

# All 50 US states: (name, slug, abbr, min_kp_horizon, min_kp_overhead)
US_STATES = [
    ("Alaska", "alaska", "AK", 1.0, 2.0),
    ("Montana", "montana", "MT", 4.0, 5.5),
    ("North Dakota", "north-dakota", "ND", 4.0, 5.5),
    ("Minnesota", "minnesota", "MN", 4.0, 5.5),
    ("Washington", "washington", "WA", 4.5, 6.0),
    ("Idaho", "idaho", "ID", 4.5, 6.0),
    ("Wisconsin", "wisconsin", "WI", 4.5, 6.0),
    ("Michigan", "michigan", "MI", 4.5, 6.0),
    ("Maine", "maine", "ME", 4.5, 6.0),
    ("South Dakota", "south-dakota", "SD", 5.0, 6.5),
    ("Wyoming", "wyoming", "WY", 5.0, 6.5),
    ("Vermont", "vermont", "VT", 5.0, 6.5),
    ("New Hampshire", "new-hampshire", "NH", 5.0, 6.5),
    ("New York", "new-york", "NY", 5.0, 6.5),
    ("Oregon", "oregon", "OR", 5.0, 6.5),
    ("Iowa", "iowa", "IA", 5.5, 7.0),
    ("Nebraska", "nebraska", "NE", 5.5, 7.0),
    ("Illinois", "illinois", "IL", 5.5, 7.0),
    ("Indiana", "indiana", "IN", 5.5, 7.0),
    ("Ohio", "ohio", "OH", 5.5, 7.0),
    ("Pennsylvania", "pennsylvania", "PA", 5.5, 7.0),
    ("Massachusetts", "massachusetts", "MA", 5.5, 7.0),
    ("Connecticut", "connecticut", "CT", 5.5, 7.0),
    ("Rhode Island", "rhode-island", "RI", 5.5, 7.0),
    ("New Jersey", "new-jersey", "NJ", 6.0, 7.5),
    ("Colorado", "colorado", "CO", 6.0, 7.5),
    ("Utah", "utah", "UT", 6.0, 7.5),
    ("Nevada", "nevada", "NV", 6.0, 7.5),
    ("Kansas", "kansas", "KS", 6.0, 7.5),
    ("Missouri", "missouri", "MO", 6.0, 7.5),
    ("Kentucky", "kentucky", "KY", 6.5, 8.0),
    ("West Virginia", "west-virginia", "WV", 6.5, 8.0),
    ("Virginia", "virginia", "VA", 6.5, 8.0),
    ("Maryland", "maryland", "MD", 6.5, 8.0),
    ("Delaware", "delaware", "DE", 6.5, 8.0),
    ("California", "california", "CA", 6.5, 8.0),
    ("Tennessee", "tennessee", "TN", 7.0, 8.5),
    ("North Carolina", "north-carolina", "NC", 7.0, 8.5),
    ("Arkansas", "arkansas", "AR", 7.0, 8.5),
    ("Oklahoma", "oklahoma", "OK", 7.0, 8.5),
    ("New Mexico", "new-mexico", "NM", 7.0, 8.5),
    ("Arizona", "arizona", "AZ", 7.5, 9.0),
    ("South Carolina", "south-carolina", "SC", 7.5, 9.0),
    ("Georgia", "georgia", "GA", 7.5, 9.0),
    ("Alabama", "alabama", "AL", 7.5, 9.0),
    ("Mississippi", "mississippi", "MS", 7.5, 9.0),
    ("Louisiana", "louisiana", "LA", 8.0, 9.0),
    ("Texas", "texas", "TX", 8.0, 9.0),
    ("Florida", "florida", "FL", 8.5, 9.0),
    ("Hawaii", "hawaii", "HI", 9.0, 9.0),
]


def fetch_json(url: str, timeout: int = 12):
    req = urllib.request.Request(url, headers={"User-Agent": "AuroraPulse/1.0 (NOAA SWPC Public Feed)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def kp_storm_level(kp: float) -> dict:
    if kp >= 9.0:
        return {"code": "G5", "label": "Extreme Storm", "color": "#ff3b5c"}
    if kp >= 8.0:
        return {"code": "G4", "label": "Severe Storm", "color": "#ff5e3a"}
    if kp >= 7.0:
        return {"code": "G3", "label": "Strong Storm", "color": "#ff8f2b"}
    if kp >= 6.0:
        return {"code": "G2", "label": "Moderate Storm", "color": "#f5be36"}
    if kp >= 5.0:
        return {"code": "G1", "label": "Minor Storm", "color": "#4ade80"}
    if kp >= 4.0:
        return {"code": "ACTIVE", "label": "Active Geomagnetic", "color": "#38bdf8"}
    return {"code": "QUIET", "label": "Quiet / Unsettled", "color": "#94a3b8"}


def drone_gps_risk(kp: float, r_scale: int) -> dict:
    if kp >= 6.0 or r_scale >= 3:
        return {
            "level": "HIGH",
            "color": "#ff3b5c",
            "summary": "Significant ionospheric scintillation & GPS drift risk. Avoid autonomous/BVLOS flights; verify compass calibration.",
        }
    if kp >= 5.0 or r_scale >= 2:
        return {
            "level": "ELEVATED",
            "color": "#ff8f2b",
            "summary": "Minor geomagnetic storm (G1). Expect reduced GPS lock accuracy and potential compass drift; keep VLOS.",
        }
    if kp >= 4.0 or r_scale >= 1:
        return {
            "level": "MODERATE",
            "color": "#f5be36",
            "summary": "Active geomagnetic field. Generally safe to fly with normal pre-flight satellite count checks.",
        }
    return {
        "level": "LOW",
        "color": "#4ade80",
        "summary": "Calm space weather. Optimal GPS satellite lock and compass stability for UAV/drone operations.",
    }


def ham_radio_status(r_scale: int, kp: float, flux: float) -> dict:
    if r_scale >= 3:
        band = "DEGRADED (HF Blackout Risk)"
    elif kp >= 5.0:
        band = "UNSETTLED (Polar/High-Lat HF Absorption)"
    elif flux and flux >= 130:
        band = "STRONG (High F10.7 — Upper HF 10m/15m Open)"
    elif flux and flux >= 95:
        band = "GOOD (Balanced Mid-Band HF 20m/17m)"
    else:
        band = "FAIR (Low Solar Flux — Lower Bands 40m/80m Favored)"
    return {
        "summary": band,
        "f107_flux": flux,
        "radio_blackout_scale": f"R{r_scale}",
    }


def state_visibility(peak_kp: float, min_horizon: float, min_overhead: float) -> dict:
    if peak_kp >= min_overhead:
        return {"status": "LIKELY OVERHEAD", "tier": "high", "color": "#4ade80"}
    if peak_kp >= min_horizon:
        return {"status": "VISIBLE ON NORTH HORIZON", "tier": "medium", "color": "#38bdf8"}
    if peak_kp >= min_horizon - 0.7:
        return {"status": "SLIGHT CHANCE (DARK SKIES)", "tier": "low", "color": "#f5be36"}
    return {"status": "UNLIKELY TONIGHT", "tier": "none", "color": "#64748b"}


def parse_kp_entry(entry):
    if isinstance(entry, dict):
        kp_val = entry.get("Kp", entry.get("kp"))
        return {
            "time_tag": entry.get("time_tag"),
            "kp": float(kp_val) if kp_val is not None else None,
            "observed": entry.get("observed", "observed"),
            "noaa_scale": entry.get("noaa_scale"),
        }
    return None


def collect_space_weather() -> dict:
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    kp_obs_raw = fetch_json(URLS["kp_observed"])
    kp_obs = [p for p in (parse_kp_entry(x) for x in kp_obs_raw) if p and p["kp"] is not None]
    latest_kp_row = kp_obs[-1] if kp_obs else {"time_tag": now_iso, "kp": 0.0}
    current_kp = round(float(latest_kp_row["kp"]), 2)

    kp_fc_raw = fetch_json(URLS["kp_forecast"])
    kp_fc_all = [p for p in (parse_kp_entry(x) for x in kp_fc_raw) if p and p["kp"] is not None]
    forecast_only = [x for x in kp_fc_all if x["observed"] != "observed"]
    next_24h = forecast_only[:8]
    next_72h = forecast_only[:24]
    peak_24h_kp = round(max([current_kp] + [x["kp"] for x in next_24h]), 2)
    peak_72h_kp = round(max([current_kp] + [x["kp"] for x in next_72h]), 2)

    scales_raw = fetch_json(URLS["scales"])
    cur_scale = scales_raw.get("0", {})
    r_now = int((cur_scale.get("R") or {}).get("Scale") or 0)
    s_now = int((cur_scale.get("S") or {}).get("Scale") or 0)
    g_now = int((cur_scale.get("G") or {}).get("Scale") or 0)

    # Solar wind (take most recent non-null entry)
    wind_speed = None
    wind_density = None
    wind_time = None
    try:
        wind_raw = fetch_json(URLS["solar_wind"])
        for row in wind_raw:
            if row.get("proton_speed") is not None:
                wind_speed = round(float(row["proton_speed"]), 1)
                wind_density = round(float(row["proton_density"]), 2) if row.get("proton_density") is not None else None
                wind_time = row.get("time_tag")
                break
    except Exception:
        pass

    # IMF Magnetic field Bt & Bz
    bt = None
    bz = None
    try:
        mag_raw = fetch_json(URLS["solar_mag"])
        for row in mag_raw:
            if row.get("bt") is not None and row.get("bz_gsm") is not None:
                bt = round(float(row["bt"]), 2)
                bz = round(float(row["bz_gsm"]), 2)
                break
            elif row.get("bt") is not None and row.get("bz_gse") is not None:
                bt = round(float(row["bt"]), 2)
                bz = round(float(row["bz_gse"]), 2)
                break
    except Exception:
        pass

    # F10.7 Solar Radio Flux
    flux_val = None
    try:
        flux_raw = fetch_json(URLS["flux_107"])
        for row in flux_raw:
            if row.get("flux") is not None:
                flux_val = round(float(row["flux"]), 1)
                break
    except Exception:
        pass

    # Recent official NOAA alerts (top 6)
    alerts = []
    try:
        alerts_raw = fetch_json(URLS["alerts"])
        for a in alerts_raw[:6]:
            msg = (a.get("message") or "").replace("\r\n", "\n").strip()
            headline = next((ln.strip() for ln in msg.splitlines() if ln.strip().startswith(("WARNING:", "EXTENDED WARNING:", "ALERT:", "WATCH:", "SUMMARY:"))), None)
            if not headline:
                lines = [ln.strip() for ln in msg.splitlines() if ln.strip()]
                headline = lines[3] if len(lines) > 3 else (lines[0] if lines else a.get("product_id", "ALERT"))
            alerts.append({
                "product_id": a.get("product_id"),
                "issued_utc": a.get("issue_datetime"),
                "headline": headline[:180],
                "message": msg[:900],
            })
    except Exception:
        pass

    # Compute 50-state aurora forecasts using 24h peak Kp
    states = []
    for name, slug, abbr, min_h, min_o in US_STATES:
        vis_24h = state_visibility(peak_24h_kp, min_h, min_o)
        vis_72h = state_visibility(peak_72h_kp, min_h, min_o)
        states.append({
            "state": name,
            "slug": slug,
            "abbr": abbr,
            "min_kp_horizon": min_h,
            "min_kp_overhead": min_o,
            "tonight": vis_24h,
            "next_72h": vis_72h,
        })

    return {
        "generated_utc": now_iso,
        "source": "NOAA Space Weather Prediction Center (SWPC)",
        "current": {
            "kp": current_kp,
            "kp_time_utc": latest_kp_row.get("time_tag"),
            "storm": kp_storm_level(current_kp),
            "peak_24h_kp": peak_24h_kp,
            "peak_72h_kp": peak_72h_kp,
            "scales": {"R": r_now, "S": s_now, "G": g_now},
            "solar_wind": {
                "speed_km_s": wind_speed,
                "density_p_cm3": wind_density,
                "bt_nt": bt,
                "bz_nt": bz,
                "bz_orientation": "SOUTHWARD (Aurora Favorable)" if (bz is not None and bz < -2.0) else ("SLIGHT SOUTH" if (bz is not None and bz < 0) else "NORTHWARD (Quiet)"),
                "time_utc": wind_time,
            },
        },
        "drone_gps_risk": drone_gps_risk(peak_24h_kp, r_now),
        "ham_radio": ham_radio_status(r_now, current_kp, flux_val),
        "forecast_3day": next_72h,
        "recent_observed_kp": kp_obs[-16:],
        "alerts": alerts,
        "us_states": states,
    }


if __name__ == "__main__":
    data = collect_space_weather()
    print(json.dumps({
        "generated_utc": data["generated_utc"],
        "kp": data["current"]["kp"],
        "peak_24h_kp": data["current"]["peak_24h_kp"],
        "peak_72h_kp": data["current"]["peak_72h_kp"],
        "wind_km_s": data["current"]["solar_wind"]["speed_km_s"],
        "bz_nt": data["current"]["solar_wind"]["bz_nt"],
        "drone_gps_risk": data["drone_gps_risk"]["level"],
        "visible_states_24h": [s["abbr"] for s in data["us_states"] if s["tonight"]["tier"] in ("high", "medium")],
    }, indent=2))
