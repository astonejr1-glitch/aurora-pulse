# AuroraPulse — Automated NOAA Space Weather Site + Apify Actor

One zero-dependency Python engine (`core.py`) powering:
1. **Static SEO Utility Site** (`dist/`): Live dashboard + 50 programmatic US state pages + JSON API (`dist/api/latest.json`) ready for free Cloudflare Pages / GitHub Pages hosting + AdSense.
2. **Apify Store Actor** (`apify-actor/`): Monetized clean JSON wrapper over 7 official NOAA SWPC feeds.

## Quick Commands
- Build/refresh static site locally:
  ```bash
  python3 /srv/ideas/aurora-pulse/build_site.py
  ```
- Auto-refresh every 30 minutes via cron (pushing to Cloudflare Pages or GitHub Pages):
  ```cron
  */30 * * * * python3 /srv/ideas/aurora-pulse/build_site.py && npx wrangler pages deploy /srv/ideas/aurora-pulse/dist --project-name=aurorapulse
  ```
- Publish to Apify Store (free developer account, pay-per-event monetization):
  ```bash
  cp /srv/ideas/aurora-pulse/core.py /srv/ideas/aurora-pulse/apify-actor/src/core.py
  cd /srv/ideas/aurora-pulse/apify-actor && apify login && apify push
  ```
