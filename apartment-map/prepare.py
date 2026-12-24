import csv,json,re,subprocess,urllib.parse,concurrent.futures,pathlib
P=pathlib.Path(__file__).parent
rows=list(csv.DictReader(open(P.parent/'apartment_search_2026/apartment_search_2026.csv',encoding='utf-8-sig')))
def get(url):
 return json.loads(subprocess.check_output(['curl','-fsSL','--max-time','40',url]))
locations={}
anchors={0:('Near Metrograph (area only)',-73.9917,40.7144),2:('Park Ave & 34th St (intersection)',-73.9818,40.7477),3:('Union Square (area only)',-73.9904,40.7347),4:('Tompkins Square Park (area only)',-73.9819,40.7265),5:('Lower East Side (neighborhood only)',-73.987,40.718)}
for i,r in enumerate(rows):
 r['id']=str(i+1)
 if i in anchors:
  key,x,y=anchors[i];locations[key]={'key':key,'precision':'Approximate area','longitude':x,'latitude':y,'geocode_source':'Manually positioned neighborhood / landmark reference; not the apartment address'}
 else:
  s=r['Street Address']
  if 'inferred from room ID' in s:
   key=re.search(r'number (\d+)',s)[1]+' '+s.split(' #')[0]+', New York, NY';precision='Inferred address'
  elif 'image prefix' in s:
   key=re.search(r'image prefix (\d+)',s)[1]+' '+s.split(' #')[0]+', New York, NY';precision='Inferred address'
  else:
   key=re.sub(r' #\w+','',s);precision='Supplied address'
  locations.setdefault(key,{'key':key,'precision':precision})
 r['locationKey']=key

def geocode(loc):
 if 'longitude' in loc:return loc
 u='https://geocoding.geo.census.gov/geocoder/locations/onelineaddress?'+urllib.parse.urlencode({'address':loc['key'],'benchmark':'Public_AR_Current','format':'json'})
 try:
  raw=get(u);matches=raw['result']['addressMatches']
  if matches:
   m=matches[0];loc.update(longitude=m['coordinates']['x'],latitude=m['coordinates']['y'],matchedAddress=m['matchedAddress'],geocode_source=u)
  else:loc.update(precision='Unresolved',error='No Census address match')
 except Exception as e:loc.update(precision='Unresolved',error=str(e))
 return loc
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:locs=list(pool.map(geocode,locations.values()))
(P/'data/listings.json').write_text(json.dumps({'listings':rows,'locations':locs},indent=2))
print('Locations',len(locs),'unresolved',[x['key'] for x in locs if 'longitude' not in x],flush=True)
endpoint='https://services2.arcgis.com/IsDCghZ73NgoYoz5/ArcGIS/rest/services/NYC_Building_Footprint/FeatureServer/0/query'
def buildings(loc):
 if 'longitude' not in loc:return []
 q={'f':'geojson','geometry':f"{loc['longitude']},{loc['latitude']}",'geometryType':'esriGeometryPoint','inSR':4326,'spatialRel':'esriSpatialRelIntersects','distance':230,'units':'esriSRUnit_Meter','outFields':'FID,BIN,HEIGHTROOF','outSR':4326,'returnGeometry':'true','resultRecordCount':2000}
 try:return get(endpoint+'?'+urllib.parse.urlencode(q)).get('features',[])
 except Exception as e:print('Building query failed',loc['key'],str(e));return []
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:groups=list(pool.map(buildings,locs))
features={str(f['properties']['FID']):f for group in groups for f in group}
(P/'data/buildings.geojson').write_text(json.dumps({'type':'FeatureCollection','features':list(features.values())},separators=(',',':')))
(P/'data/apartments.geojson').write_text(json.dumps({'type':'FeatureCollection','features':[{'type':'Feature','geometry':{'type':'Point','coordinates':[l['longitude'],l['latitude']]},'properties':l} for l in locs if 'longitude' in l]},indent=2))
print('Buildings',len(features),flush=True)
