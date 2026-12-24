import json,pathlib
p=pathlib.Path(__file__).parent/'data';d=json.loads((p/'listings.json').read_text());i=0
for l in d['locations']:
 if l['precision']!='Unresolved':continue
 raw=json.loads((p/f'geocode-{i}.json').read_text());i+=1
 matches=raw['result']['addressMatches']
 if not matches:print('UNRESOLVED',l['key']);continue
 m=matches[0];l.update(longitude=m['coordinates']['x'],latitude=m['coordinates']['y'],matchedAddress=m['matchedAddress'],geocode_source='US Census Geocoder / Public_AR_Current; interpolated street address',precision='Supplied address' if l['key'].startswith(('99 John','949 West','396 East')) else 'Inferred address');l.pop('error',None)
(p/'listings.json').write_text(json.dumps(d,indent=2))
(p/'apartments.geojson').write_text(json.dumps({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[l['longitude'],l['latitude']]},'properties':l} for l in d['locations'] if 'longitude' in l]},indent=2))
print(json.dumps(d['locations']))
