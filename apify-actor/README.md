# AuroraPulse — Live NOAA Space Weather, Kp Index & Drone GPS Risk API

Clean, normalized JSON API wrapping official **NOAA Space Weather Prediction Center (SWPC)** telemetry in a single lightweight call.

Live web dashboard: https://astonejr1-glitch.github.io/aurora-pulse/

## What This Actor Returns
- **Live Planetary Kp Index** (`current.kp`), 24-hour & 72-hour forecast peaks, and NOAA storm scale (`G0`–`G5`, `R`, `S`)
- **Real-Time Solar Wind & IMF Bz** (`speed_km_s`, `bz_nt`, southward/northward orientation)
- **Drone / UAV GPS Interference Risk** (`LOW`, `MODERATE`, `HIGH`, `EXTREME`) for commercial drone pre-flight checks
- **Ham Radio HF Propagation** (F10.7 solar flux & band outlook)
- **50-State US Aurora Borealis Visibility** (`tonight` & `next_72h` status + horizon/overhead Kp thresholds for every US state)
- **3-Day 3-Hour NOAA Kp Forecast** + active NOAA Space Weather alerts

## Input Parameters
| Field | Type | Default | Description |
|---|---|---|---|
| `states` | `string[]` | `[]` | Optional 2-letter US state codes (e.g. `["AK", "MT", "MI"]`). Empty returns all 50 states. |
| `includeForecast` | `boolean` | `true` | Include the 72-hour 3-hour-block NOAA Kp forecast array. |

## Popular Use Cases
- Automated **drone/UAV pre-flight safety checks** (block flights during G2+ geomagnetic GPS storms)
- **Aurora alert bots** (Discord, Telegram, Slack, SMS notifications when local Kp thresholds are crossed)
- **Weather, photography, and travel apps** embedding live Northern Lights probability by US state
- **Amateur (ham) radio** HF propagation dashboards

## Data Source
Official public-domain feeds from the U.S. National Oceanic and Atmospheric Administration Space Weather Prediction Center (NOAA SWPC).
