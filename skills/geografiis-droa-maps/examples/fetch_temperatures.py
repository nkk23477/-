"""Fetch current 2 m temperature (Open-Meteo, free, no key) for all capitals + a 5-degree world grid.
Usage: python3 fetch_temperatures.py <out_dir>  -> caps.json, grid.json"""
import json, urllib.request, time
def fetch(pts):
    out=[]
    for i in range(0,len(pts),150):
        ch=pts[i:i+150]
        url="https://api.open-meteo.com/v1/forecast?latitude="+",".join(f"{a:.2f}" for a,b in ch)+"&longitude="+",".join(f"{b:.2f}" for a,b in ch)+"&current=temperature_2m,is_day&timezone=UTC"
        for t in range(4):
            try:
                r=json.load(urllib.request.urlopen(url,timeout=60)); break
            except Exception as e:
                print('retry',e); time.sleep(3*(t+1))
        if isinstance(r,dict): r=[r]
        out+= [(x['current']['temperature_2m'], x['current']['is_day'], x['current']['time']) for x in r]
        time.sleep(0.5)
    return out
import sys, os
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
urllib.request.urlretrieve('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_populated_places_simple.geojson', os.path.join(OUT,'places.geojson'))
pl=json.load(open(os.path.join(OUT,'places.geojson')))
caps=[]
for f in pl['features']:
    p=f['properties']
    if 'Admin-0 capital' in p['featurecla'] and p['featurecla']!='Admin-0 capital alt' :
        caps.append({'name':p['name'],'iso':p['adm0_a3'],'country':p['adm0name'],'lat':p['latitude'],'lon':p['longitude']})
print(len(caps))
ct=fetch([(c['lat'],c['lon']) for c in caps])
for c,(t,d,tm) in zip(caps,ct): c['t']=t; c['day']=d; c['time']=tm
json.dump(caps,open(os.path.join(OUT,'caps.json'),'w'),ensure_ascii=False)
grid=[(la+2.5,lo+2.5) for la in range(-60,80,5) for lo in range(-180,180,5)]
gt=fetch(grid)
json.dump([[a,b,t] for (a,b),(t,d,tm) in zip(grid,gt)],open(os.path.join(OUT,'grid.json'),'w'))
print('grid',len(gt), 'time', ct[0][2])
