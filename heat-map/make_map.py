import os, sys, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from mapkit import W, H, font_face_css, logo_image, title, frame_border, render_png
random.seed(3)
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
HERE = OUT  # caps.json + grid.json from fetch_temperatures.py live here

# ---------- Equal Earth ----------
A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
M = math.sqrt(3) / 2
def ee(lon, lat):
    l, p = math.radians(lon), math.radians(lat)
    t = math.asin(M * math.sin(p)); t2 = t*t; t6 = t2**3
    x = 2*math.sqrt(3)*l*math.cos(t) / (3*(A1 + 3*A2*t2 + t6*(7*A3 + 9*A4*t2)))
    y = t*(A1 + A2*t2 + t6*(A3 + A4*t2))
    return x, y
SC = (W - 30) / (2*ee(180, 0)[0])
TOPLAT, BOTLAT = 84, -57
MAP_TOP = 262
OX = W/2
OY = MAP_TOP + SC*ee(0, TOPLAT)[1]
MAP_BOT = OY - SC*ee(0, BOTLAT)[1]
def P(lon, lat):
    x, y = ee(lon, lat); return OX + SC*x, OY - SC*y

# ---------- data ----------
caps = json.load(open(os.path.join(HERE, 'caps.json')))
drop = {'Yangon', 'Abidjan', 'Johannesburg', 'Bloemfontein', 'Cape Town', 'La Paz'}
caps = [c for c in caps if c['t'] is not None and c['name'] not in drop]
grid = json.load(open(os.path.join(HERE, 'grid.json')))
STAMP_UTC = caps[0]['time']  # e.g. 2026-12-12T05:45

STOPS = [(-30, (60, 40, 150)), (-15, (63, 120, 210)), (0, (150, 210, 240)), (10, (240, 238, 190)),
         (18, (255, 205, 100)), (24, (255, 150, 60)), (29, (240, 80, 45)), (34, (175, 20, 50))]
def col(t):
    if t <= STOPS[0][0]: c = STOPS[0][1]
    elif t >= STOPS[-1][0]: c = STOPS[-1][1]
    else:
        for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
            if a <= t <= b:
                k = (t-a)/(b-a); c = tuple(round(ca[i]+(cb[i]-ca[i])*k) for i in range(3)); break
    return '#%02x%02x%02x' % c

# ---------- land ----------
world = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'world.geojson')))
land = []
for f in world['features']:
    if f['properties'].get('name') == 'Antarctica': continue
    g = f['geometry']
    for poly in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
        for r in poly:
            land.append('M' + 'L'.join('%.1f,%.1f' % P(lo, max(BOTLAT-3, la)) for lo, la in r) + 'Z')
LAND = ''.join(land)

# heat cells (5 deg, centres in grid.json), drawn 1.6x larger and blurred for a smooth field
cells = []
for la, lo, t in grid:
    if t is None: continue
    pts = [P(lo-2.5, la+2.5), P(lo+2.5, la+2.5), P(lo+2.5, la-2.5), P(lo-2.5, la-2.5)]
    cells.append(f'<path d="M{"L".join("%.1f,%.1f" % q for q in pts)}Z" fill="{col(t)}"/>')

# ---------- texts ----------
KA = {  # Georgian names for capitals that can show up
 'Bangkok': ('ბანგკოკი', 'ტაილანდი'), 'Manila': ('მანილა', 'ფილიპინები'), 'Phnom Penh': ('პნომპენი', 'კამბოჯა'),
 'Bandar Seri Begawan': ('ბანდარ-სერი-ბეგავანი', 'ბრუნეი'), 'Singapore': ('სინგაპური', 'სინგაპური'),
 'Canberra': ('კანბერა', 'ავსტრალია'), 'Dili': ('დილი', 'აღმ. ტიმორი'), 'Port Louis': ('პორტ-ლუი', 'მავრიკი'),
 'Moroni': ('მორონი', 'კომორები'), 'Colombo': ('კოლომბო', 'შრი-ლანკა'), 'Jakarta': ('ჯაკარტა', 'ინდონეზია'),
 'Naypyidaw': ('ნეიპიდო', 'მიანმარი'), 'Vientiane': ('ვიენტიანი', 'ლაოსი'), 'Kuala Lumpur': ('კუალა-ლუმპური', 'მალაიზია'),
 'Hanoi': ('ჰანოი', 'ვიეტნამი'), 'Port Moresby': ('პორტ-მორსბი', 'პაპუა-ახ. გვინეა'),
}
caps.sort(key=lambda c: -c['t'])
TOPN = 8
top = caps[:TOPN]
coldest = caps[-1]
tbs = next(c for c in caps if c['name'] == 'Tbilisi')
COLD_KA = {'Ulaanbaatar': ('ულან-ბატორი', 'მონღოლეთი'), 'Moscow': ('მოსკოვი', 'რუსეთი'), 'Nur-Sultan': ('ასტანა', 'ყაზახეთი')}

def fmt(t): return (f'{t:+.1f}°' if t < 0 else f'{t:.1f}°').replace('-', '−')

o = []
o.append(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs><style>{font_face_css()}</style>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#14070d"/><stop offset=".5" stop-color="#1f0a14"/><stop offset="1" stop-color="#2a0c15"/></linearGradient>
<radialGradient id="glow" cx=".62" cy=".42" r=".6"><stop offset="0" stop-color="#ff7a3c" stop-opacity=".28"/><stop offset="1" stop-color="#ff7a3c" stop-opacity="0"/></radialGradient>
<clipPath id="landclip"><path d="{LAND}"/></clipPath>
<filter id="smooth" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="soft" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="8"/></filter>
<linearGradient id="scale" x1="0" y1="0" x2="1" y2="0">''' +
 ''.join(f'<stop offset="{(t+30)/64:.3f}" stop-color="{col(t)}"/>' for t in range(-30, 35, 2)) + '''</linearGradient>
<radialGradient id="hot"><stop offset="0" stop-color="#ffdf8a" stop-opacity=".95"/><stop offset=".4" stop-color="#ff7a3c" stop-opacity=".45"/><stop offset="1" stop-color="#ff7a3c" stop-opacity="0"/></radialGradient>
</defs>''')
o.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#glow)"/>')
# faint dust dots
o.append('<g>' + ''.join(f'<circle cx="{random.uniform(0,W):.0f}" cy="{random.uniform(0,H):.0f}" r="{random.choice([.7,1,1.3])}" fill="#ffd2a8" opacity="{random.uniform(.15,.45):.2f}"/>' for _ in range(160)) + '</g>')
# sphere outline + graticule
outline = [P(-180, la) for la in range(BOTLAT, TOPLAT+1)] + [P(180, la) for la in range(TOPLAT, BOTLAT-1, -1)]
o.append(f'<path d="M{"L".join("%.1f,%.1f" % q for q in outline)}Z" fill="#250d18" stroke="#ff9f6a" stroke-opacity=".25" stroke-width="1.2"/>')
gr = []
for lo in range(-150, 181, 30):
    gr.append('M' + 'L'.join('%.1f,%.1f' % P(lo, la) for la in range(BOTLAT, TOPLAT+1, 2)))
for la in (-30, 0, 30, 60):
    gr.append('M' + 'L'.join('%.1f,%.1f' % P(lo, la) for lo in range(-180, 181, 5)))
o.append(f'<path d="{"".join(gr)}" stroke="#ffb38a" stroke-opacity=".12" stroke-width="1" fill="none"/>')
# equator / tropics labels? keep clean
o.append(f'<path d="{LAND}" fill="#ff8a4a" opacity=".18" filter="url(#soft)"/>')
o.append(f'<g clip-path="url(#landclip)"><g filter="url(#smooth)">{"".join(cells)}</g></g>')
o.append(f'<path d="{LAND}" fill="none" stroke="#2a0c15" stroke-opacity=".55" stroke-width=".7"/>')

# markers: top N (numbered), Tbilisi, coldest
lab = {  # rank -> label position offset for the number bubble (dx, dy)
}
SE_ASIA_COL_X = None
o.append('<g id="markers">')
pos = {c['name']: P(c['lon'], c['lat']) for c in caps}
# bubbles placed on a fan to avoid the SE-Asia cluster
bubble = {}
fan = {'Bangkok': (-70, -58), 'Phnom Penh': (-46, 46), 'Manila': (40, -48), 'Bandar Seri Begawan': (52, 14),
       'Singapore': (-58, 34), 'Canberra': (44, 6), 'Dili': (12, 42), 'Port Louis': (-40, 18), 'Moroni': (-40, -18),
       'Colombo': (-40, 20), 'Jakarta': (-40, 30), 'Naypyidaw': (-50, -30)}
for i, c in enumerate(top, 1):
    x, y = pos[c['name']]
    dx, dy = fan.get(c['name'], (30, -30))
    bx, by = x+dx, y+dy
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="url(#hot)"/>')
    o.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="#fff" stroke-width="1.6" stroke-opacity=".9"/>')
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#fff" stroke="#2a0c15" stroke-width="1.4"/>')
    o.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="14" fill="#b3122e" stroke="#fff" stroke-width="2"/>')
    o.append(f'<text x="{bx:.1f}" y="{by+6:.1f}" text-anchor="middle" font-size="17" fill="#fff">{i}</text>')
# Tbilisi + coldest callouts on map
for c, txt, colr, dx, dy, an in [(tbs, 'თბილისი', '#9fd8f0', -18, -26, 'end'), (coldest, COLD_KA.get(coldest['name'], (coldest['name'], ''))[0], '#9fd8f0', 16, -22, 'start')]:
    x, y = pos[c['name']]
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#fff" stroke="#2a0c15" stroke-width="1.6"/>')
    o.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x+dx*0.6:.1f}" y2="{y+dy*0.6:.1f}" stroke="#fff" stroke-width="1.4"/>')
    o.append(f'<text x="{x+dx:.1f}" y="{y+dy-18:.1f}" text-anchor="{an}" font-size="17" fill="#fff" stroke="#14070d" stroke-width="4" paint-order="stroke">{txt}</text>')
    o.append(f'<text x="{x+dx:.1f}" y="{y+dy+6:.1f}" text-anchor="{an}" font-size="24" fill="{colr}" stroke="#14070d" stroke-width="5" paint-order="stroke">{fmt(c["t"])}</text>')
o.append('</g>')

# ---------- title, logo ----------
o.append(title('სად ცხელა', 'ახლა?', '#ffffff', '#ffb347', size=62))
o.append(logo_image())

# ---------- ranking ----------
y0 = MAP_BOT + 88
o.append(f'<text x="60" y="{y0:.0f}" font-size="30" fill="#ffb347">ყველაზე ცხელი დედაქალაქები ახლა</text>')
colx = [60, 560]
for i, c in enumerate(top):
    nm, cn = KA.get(c['name'], (c['name'], c['country']))
    cx_ = colx[i // 4]; cy_ = y0 + 74 + (i % 4)*78
    fs = 26 if len(nm) <= 11 else max(15, round(26*11/len(nm)))
    o.append(f'<circle cx="{cx_+19}" cy="{cy_-9}" r="19" fill="#b3122e" stroke="#fff" stroke-width="2.2"/>')
    o.append(f'<text x="{cx_+19}" y="{cy_}" text-anchor="middle" font-size="22" fill="#fff">{i+1}</text>')
    o.append(f'<text x="{cx_+52}" y="{cy_-8}" font-size="{fs}" fill="#fff">{nm}</text>')
    o.append(f'<text x="{cx_+52}" y="{cy_+16}" font-size="16" fill="#ffcfa8" fill-opacity=".8">{cn}</text>')
    o.append(f'<text x="{cx_+452}" y="{cy_+4}" text-anchor="end" font-size="36" fill="#ffb347">{fmt(c["t"])}</text>')

# ---------- legend ----------
ly = H - 92
LX, LW = 80, 680
o.append(f'<rect x="{LX}" y="{ly}" width="{LW}" height="18" rx="9" fill="url(#scale)" stroke="#fff" stroke-opacity=".4"/>')
for t in (-30, -20, -10, 0, 10, 20, 30):
    x = LX + LW*(t+30)/64
    o.append(f'<text x="{x:.0f}" y="{ly+42}" text-anchor="middle" font-size="16" fill="#ffd9b8">{str(t).replace("-", "−")}°</text>')
hh = int(STAMP_UTC[11:13]); mm = STAMP_UTC[14:16]; day = int(STAMP_UTC[8:10])
tb_h = (hh + 4) % 24
o.append(f'<text x="{W-60}" y="{ly+14}" text-anchor="end" font-size="18" fill="#ffd9b8">{day} დეკ., {tb_h:02d}:{mm}</text>')
o.append(f'<text x="{W-60}" y="{ly+40}" text-anchor="end" font-size="14" fill="#ffd9b8" fill-opacity=".75">თბილისის დროით</text>')
o.append(frame_border('#ffb38a', .5))
o.append('</svg>')
svg = os.path.join(OUT, 'hot_now_editable.svg')
open(svg, 'w', encoding='utf-8').write('\n'.join(o))
render_png(svg, os.path.join(OUT, 'check.png' if '--check' in sys.argv else 'hot_now_final.png'), 1 if '--check' in sys.argv else 2)
print('map', MAP_TOP, round(MAP_BOT), 'stamp', STAMP_UTC)
for c in top: print(c['name'], c['t'])
print('tbs', tbs['t'], 'coldest', coldest['name'], coldest['t'])
