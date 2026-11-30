"""Download OSM places of worship with a religion tag, in 5x5 degree tiles."""
import os, sys, time, urllib.parse, urllib.request

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
SERVERS = ["https://maps.mail.ru/osm/tools/overpass/api/interpreter",
           "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
           "https://overpass.private.coffee/api/interpreter"]
Q = ('[out:csv(::lat,::lon,religion,denomination;false;"\\t")][timeout:180];'
     'nwr["amenity"="place_of_worship"]["religion"]({s},{w},{n},{e});out center;')

tiles = [(lat, lon) for lat in range(33, 72, 5) for lon in range(-25, 62, 5)]
for i, (lat, lon) in enumerate(tiles):
    path = f"{OUT}/{lat}_{lon}.tsv"
    if os.path.exists(path):
        continue
    q = Q.format(s=lat, w=lon, n=lat + 5, e=lon + 5)
    for attempt in range(6):
        url = SERVERS[attempt % len(SERVERS)]
        try:
            data = urllib.parse.urlencode({"data": q}).encode()
            req = urllib.request.Request(url, data=data, headers={"User-Agent": "religion-map/1.0"})
            body = urllib.request.urlopen(req, timeout=240).read()
            if b"runtime error" in body[:2000] or b"<html" in body[:200].lower():
                raise RuntimeError(body[:300])
            open(path, "wb").write(body)
            print(f"[{i+1}/{len(tiles)}] {lat},{lon}: {body.count(b'\n')} rows", flush=True)
            break
        except Exception as ex:
            print(f"  retry {lat},{lon} via {url}: {ex}", flush=True)
            time.sleep(10 * (attempt + 1))
