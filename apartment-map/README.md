# Apartment Atlas: NYC apartment hunt

An open-source CesiumJS 3D map of the apartment-search CSV. Application code is MIT licensed. The saved shortlist is bundled with the dashboard and its cloud deployment.

Cloud dashboard: https://apartment-atlas-nyc-2026.vercel.app/ (published November 12, 2026). This static deployment includes the saved listings and contact routes; browser-local outreach drafts remain separate between the local preview and cloud URL.

## Listings and navigation

- Reviewed the twelve named rental sites and recorded site-level findings in `data/site_review.json`. This is a targeted screening of accessible search pages and relevant provider terms, not a claim that every live ad on those sites was individually opened. Craigslist and SpareRoom alone contain thousands of ads. The Ohana search landing page could not be fully inspected.
- Added eleven SharedEasy room-type leads at five UWS, Columbia-area, and Williamsburg homes. Each provider page lists a dishwasher, utilities/Wi-Fi, and a starting rate based on a 12-month contract. SharedEasy advertises a deposit-free program for a recurring, nonrefundable fee equal to 10% of monthly rent. The estimated all-in prices in the CSV and map add that fee to the starting rate. Final quotes and eligibility can differ.
- All 80 entries are visible by default in each view. The dashboard has no verification, archive, or sources tabs. Search controls include price, location, source, home type, dishwasher, deposit, credit, lease, utilities, and laundry.
- Top navigation uses distinct URLs: **Map search** opens a full-width map, **Shortlist** emphasizes the listing cards, and **Rentals** restores the standard split. On narrow screens, the navigation remains visible and scrolls to the relevant section. The app fetches listing data with `cache: no-store` to avoid stale browser copies.
- **Contacts** opens a searchable list of all 80 opportunities. It includes the contact or provider named in the saved listing, a Craigslist post ID where available, a source link, and a copyable inquiry. Download `data/apartment_contacts_2026.csv` from that view; a separate saved copy is at `~/Documents/Codex/apartment_contacts_2026.csv`. Sixty-four rows link to a direct source page; sixteen older Craigslist rows use a title search with the post ID shown for confirmation. The saved records contain no confirmed email addresses or phone numbers, so those fields are blank rather than guessed. The CSV includes outreach status and follow-up columns for later use.
- **Compose message** on each contact card opens an editable initial inquiry, tour request, or follow-up. Recipient email, draft, and a manually marked sent status are saved in browser storage by listing ID; **Export outreach CSV** downloads a separate copy. **Open email draft** hands the message to the user's email app when an address is entered. For listings that use a site reply form, copy the message and open the source page. The dashboard does not send messages or confirm delivery.
- Canonical CSV: `../apartment_search_2026/apartment_search_2026.csv`. Its 12 new screening columns keep original listing fields intact. The dashboard's Download CSV and the Documents/Codex copy are synchronized.

## Run

From this directory:

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

Open http://127.0.0.1:8765. Internet access is required for CesiumJS and map imagery. The map uses Esri World Imagery aerial photography by default; **Street map** switches to OpenStreetMap. The map shows its bundled building shapes until a Cesium ion token is entered through **Buildings**. It then loads **New York City 3D Buildings** (asset ID `75343`). If ion access fails, the bundled shapes remain visible. No token is needed for the bundled fallback.

## Included

- All 80 CSV opportunity rows at 46 grouped locations. The data includes 25 Craigslist room options from 24 unique posts supplied in chat. One post was pasted twice and stored once; one Herald Towers post offers two separately priced rooms. Two occupied Roomrs rooms are included by default and can be hidden with the checkbox.
- 6 supplied street addresses, 14 inferred street addresses, and 26 approximate area references. Inferred numbers came from room IDs or image filenames and are not confirmed listing addresses. The new SharedEasy points are neighborhood references, not verified buildings.
- Census geocoding is street-range interpolation, not rooftop verification. Approximate-area circles are visual indicators, not statistical confidence boundaries.
- Cesium ion’s New York City 3D Buildings tileset, based on a 2014 aerial survey, when the browser can access it. Open **Buildings** on the map to enter a Cesium ion token with `assets:read` access to asset `75343`. The token is held in browser `sessionStorage` for that tab and is not bundled in this project or ZIP. This asset is untextured: it adds building geometry, not photographic building surfaces. **Hide buildings to view aerial photo** reveals the basemap unobstructed, and the saved token can restore the 3D layer.
- A fallback of 4,050 contextual building footprints around the original 22 locations, with roof heights extruded from feet into meters. Newer map points may have incomplete bundled building context. Buildings are not matched to individual listings; surrounding blocks beyond the downloaded patches are not included.
- StreetEasy-inspired search layout with a compact navigation header, horizontal filters, a split results-and-map view, and rental cards that use the CSV's real address, price, bed, bath, and size fields. The site remains Apartment Atlas and does not use StreetEasy branding or listing imagery. Listing-type toggles, sorting, full detail fields, and CSV download remain available. Map controls switch aerial/street imagery, show all locations, and switch between perspective and top-down views.
- Full dates retained, including 2027 listings. The user's stated January 1, 2026 target conflicts with the listing availability. No availability or eligibility filtering has been inferred.
- Craigslist post IDs are kept in `Listing Source`; their key description text is preserved in the CSV and detail panel. Nine original Craigslist URLs were matched by post ID. For sixteen other Craigslist posts, the UI offers a title search and displays the post ID so the user can confirm any result. Relative posting times remain relative because no exact posting timestamps were supplied. The East Village $400 post and an East 20th Street $2,584 post do not establish reliable monthly rates; they are excluded from monthly rent filters and marked for verification. Other conflicting location, bathroom, laundry, room-type and fee claims are recorded in their descriptions. The new street and intersection markers are approximate.

## Sources and licenses

- [CesiumJS](https://github.com/CesiumGS/cesium), version 1.146, Apache 2.0.
- [New York City 3D Buildings](https://ion.cesium.com/), Cesium ion asset `75343`; Cesium describes it as an untextured tileset derived from a 2014 aerial survey.
- [OpenStreetMap](https://www.openstreetmap.org/copyright) basemap, © OpenStreetMap contributors, ODbL. Follow the [tile usage policy](https://operations.osmfoundation.org/policies/tiles/); no prefetching or bulk tile download is implemented.
- [Esri World Imagery](https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer) aerial basemap. Attribution is supplied by the service and displayed through Cesium.
- [US Census Geocoder](https://geocoding.geo.census.gov/), Public_AR_Current benchmark. Raw responses in data/geocode-*.json.
- [NYC Building Footprint ArcGIS layer](https://services2.arcgis.com/IsDCghZ73NgoYoz5/ArcGIS/rest/services/NYC_Building_Footprint/FeatureServer/0), fields BIN and HEIGHTROOF. This hosted copy reports a December 2024 last data edit; it is not a current construction survey. [NYC metadata](https://github.com/CityOfNewYork/nyc-geo-metadata/blob/main/Metadata/Metadata_BuildingFootprints.md).
- Listings Project, Roomrs, and Craigslist text supplied by the user. Listing text and third-party datasets retain their own rights; the MIT license applies only to original application code.

## Cesium ion

The handoff records that the cesium-ion MCP was installed and authenticated in a separate Terminal session. MCP login is separate from a CesiumJS client access token. The app uses a client token only for the optional ion tileset. For local development, use a token with `assets:read` access to asset `75343`. The app does not embed or publish a token.

## Validation

JavaScript syntax, 80-row reconciliation, 46-location linkage, and data-copy consistency were checked. A runtime test exercised all four navigation URLs. Rentals, Map search, and Shortlist each render 80 entries across 46 location cards with a source action; Contacts renders 80 contact cards. Contact search, Copy inquiry, outreach draft persistence, email-app handoff, manual sent status, and CSV export were exercised. The three apartment CSV copies were updated only in their `Source URL` fields. The local HTTP preview returned 200 for the updated page and script. A live browser visual check remains open because the browser access host was unavailable.
