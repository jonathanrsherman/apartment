# Apartment

Housing, apartment searching, and application documentation.

## Apartment Atlas NYC 2026

An interactive map and dashboard of NYC listings from Listings Project, Roomrs, Craigslist, and SharedEasy, with contacts and screening fields.

- **Live:** https://apartment-atlas-nyc-2026.vercel.app/ (Vercel project `apartment-atlas-nyc-2026`)
- **Source:** `apartment-map/` (`index.html`, `app.js`, `style.css`, `data/`)
- **Run locally:** `cd apartment-map && python3 -m http.server 8765`, then open http://127.0.0.1:8765/
- **Rebuild data:** see `README.txt`. Run `build.py`, then `apartment-map/add_craigslist_listings.py`, then `apartment-map/update_search_2026_11_11.py`.
- **Weekly refresh:** a Codex automation (`weekly-apartment-atlas-refresh`) updates this folder every Monday at 9:00 a.m. ET.

| Path | Contents |
|---|---|
| `apartment-map/` | Dashboard source and data (listings, contacts, building footprints, geocodes) |
| `apartment-atlas-site/` | Vercel deployment notes. The built `dist/` is not committed. |
| `notes/`, `research-*.md` | Per-listing notes and research |
| `build.py`, `*.csv`, `apartment_map_handoff.json` | First-pass data build and handoff |

## Scheduled search

`automations/daily-nyc-sublet-scout.md` holds the prompt for the daily sublet search that runs in Claude.
