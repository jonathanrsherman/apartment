"""Add source-checked housing leads and screening metadata to Apartment Atlas."""
import csv
import json
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parent
CSV = ROOT.parent / 'apartment_search_2026' / 'apartment_search_2026.csv'
DATA = ROOT / 'data'
EXTRA = ['Source URL', 'Checked On', 'Screening Status', 'Listing Type',
         'Estimated All-in Monthly', 'Dishwasher', 'Laundry', 'Utilities & Internet',
         'Lease Term', 'Credit Check', 'Size Verification', 'Screening Notes']

HOMES = [
    ('Manhattan Central Park Home', 'Upper West Side / Manhattan Valley, Manhattan',
     'Exact street address not stated; Manhattan Valley, UWS',
     'https://sharedeasy.club/the-manhattan-central-park-home/',
     'Upper West Side (neighborhood only)', -73.9716, 40.7994,
     [('Economy Private Room', 1959), ('Regular Private Room', 2019), ('Comfort Private Room', 2119)],
     'Dishwasher; washer and dryer in shared home; furnished; Wi-Fi; utilities; weekly common-area cleaning',
     'Washer and dryer in shared home'),
    ('Manhattan Morningside Home', 'Columbia University / Morningside Heights, Manhattan',
     'Exact street address not stated; near Columbia University',
     'https://sharedeasy.club/manhattan-morningside-home/',
     'Columbia University area (approximate)', -73.9658, 40.8078,
     [('Regular Private Room', 1840), ('Comfort Private Room', 1940)],
     'Dishwasher; laundry listed; furnished; Wi-Fi; utilities; weekly common-area cleaning',
     'Laundry listed; placement not stated'),
    ('Manhattan Central Park West Home', 'Upper West Side, Manhattan',
     'Exact street address not stated; Upper West Side',
     'https://sharedeasy.club/manhattan-central-park-west-home/',
     'Central Park West Home (UWS area only)', -73.9719, 40.8001,
     [('Queen-size bed no table / full-size bed and desk', 1850), ('Comfort room', 1950)],
     'Dishwasher; washer and dryer listed; furnished; Wi-Fi; utilities; weekly common-area cleaning',
     'Washer and dryer listed; placement not stated'),
    ('Lorimer Williamsburg Home', 'Williamsburg, Brooklyn',
     'Exact street address not stated; Lorimer Williamsburg area',
     'https://sharedeasy.club/lorimer-williamsburg-home/',
     'Lorimer Williamsburg Home (area only)', -73.9499, 40.7126,
     [('Regular Private Room', 1919), ('Suite + Bathroom', 2369)],
     'Dishwasher; washer and dryer listed; furnished; Wi-Fi; utilities; weekly common-area cleaning',
     'Washer and dryer listed; placement not stated'),
    ('The Meserole Williamsburg Home', 'Williamsburg, Brooklyn',
     'Exact street address not stated; Williamsburg area',
     'https://sharedeasy.club/the-meserole-williamsburg-home/',
     'Meserole Williamsburg Home (area only)', -73.9560, 40.7152,
     [('Regular Private Room', 1919), ('Private Room + Terrace', 2069)],
     'Dishwasher; washer and dryer listed; furnished; Wi-Fi; utilities; weekly common-area cleaning',
     'Washer and dryer listed; placement not stated'),
]

with CSV.open(newline='', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    old_fields = reader.fieldnames
    rows = list(reader)
fields = list(dict.fromkeys(old_fields + EXTRA))
for row in rows:
    row.setdefault('Screening Status', 'Archive — not screened to current criteria')

data = json.loads((DATA / 'listings.json').read_text())
locations = {loc['key']: loc for loc in data['locations']}
for home, neighborhood, address, url, key, lon, lat, rooms, amenities, laundry in HOMES:
    locations[key] = dict(key=key, precision='Approximate area', longitude=lon,
                          latitude=lat, geocode_source='Neighborhood reference only; the provider does not publish the exact address on this page.')
    for room_name, base in rooms:
        title = f'{home} — {room_name}'
        if any(r['Title'] == title and r.get('Source URL') == url for r in rows):
            continue
        all_in = round(base * 1.10, 2)
        row = {field: '' for field in fields}
        row.update({
            'Title': title, 'Neighborhood': neighborhood, 'Street Address': address,
            'No of Beds': 'Private room in shared home', 'No of Baths': 'Private bathroom' if room_name == 'Suite + Bathroom' else '1+ shared bathrooms',
            'Price/Month': str(base), 'Utilities/Amenities': amenities,
            'Access to Subway': 'Nearby subway; exact line and walk time not confirmed for this room',
            'Date Available': 'Current room availability and move-in date require provider confirmation',
            'Square Footage': 'Not stated for this room type',
            'Listing Source': 'SharedEasy (provider page; checked 2026-11-11)',
            'Security Deposit': 'Deposit-free program offered; adds nonrefundable 10% of monthly rent each month; eligibility to confirm',
            'Broker': 'SharedEasy', "Broker's Fee": 'None per provider FAQ',
            'Advertised Price': f'From ${base:,}/month; final quote varies',
            'Description': 'Provider lists this private room type in a furnished shared home. The page confirms a dishwasher and utilities/Wi-Fi. Quoted starting rates are based on a 12-month contract, but current room availability, a 12-month commitment, exact room area, and deposit-free eligibility need confirmation. The estimated all-in figure adds the provider’s 10% recurring deposit-free fee to the starting rent; the final quote may differ.',
            'Source URL': url, 'Checked On': '2026-11-11',
            'Screening Status': 'Needs verification', 'Listing Type': 'Private room',
            'Estimated All-in Monthly': f'{all_in:.2f}', 'Dishwasher': 'Yes — provider page',
            'Laundry': laundry, 'Utilities & Internet': 'Included per provider FAQ',
            'Lease Term': 'Starting price based on 12-month contract; available term unconfirmed',
            'Credit Check': 'Provider says no U.S. credit history required; background check applies',
            'Size Verification': 'Room square footage not published',
            'Screening Notes': 'Confirm 90–150 ft², live availability, 12+ months, written all-in quote, deposit-free eligibility and fee, and no credit check. No exact address is published.'
        })
        rows.append(row)

with CSV.open('w', newline='', encoding='utf-8-sig') as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
copyfile(CSV, DATA / 'apartment_search_2026.csv')
copyfile(CSV, Path('/Users/jonathanrsherman/Documents/Codex/apartment_search_2026.csv'))

old_by_title = {(r['Title'], r.get('Source URL', '')): r for r in data['listings']}
for i, row in enumerate(rows, start=1):
    base = dict(row, id=str(i))
    old = old_by_title.get((row['Title'], row.get('Source URL', '')))
    if old:
        base['locationKey'] = old['locationKey']
    else:
        for home, _, _, url, key, *_ in HOMES:
            if row.get('Source URL') == url:
                base['locationKey'] = key
                break
    rows[i-1] = base
payload = {'listings': rows, 'locations': list(locations.values())}
(DATA / 'listings.json').write_text(json.dumps(payload, indent=2, ensure_ascii=False))
(DATA / 'apartments.geojson').write_text(json.dumps({'type': 'FeatureCollection', 'features': [
    {'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [loc['longitude'], loc['latitude']]}, 'properties': loc}
    for loc in locations.values() if 'longitude' in loc]}, indent=2, ensure_ascii=False))
print(f'{len(rows)} listings; {len(locations)} locations; {sum(r["Screening Status"] == "Needs verification" for r in rows)} new leads')
