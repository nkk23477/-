import json, math, random, base64

W, H = 1080, 1350
random.seed(11)
geo = json.load(open('world.geojson'))

# ---------- projection (same frame as the snow map) ----------
lam0, phi0 = math.radians(18), math.radians(53)
def proj(lon, lat):
    l, p = math.radians(lon), math.radians(lat)
    k = math.sqrt(2 / (1 + math.sin(phi0)*math.sin(p) + math.cos(phi0)*math.cos(p)*math.cos(l-lam0)))
    return k*math.cos(p)*math.sin(l-lam0), k*(math.cos(phi0)*math.sin(p) - math.sin(phi0)*math.cos(p)*math.cos(l-lam0))
xl, xr = proj(-10.2, 38.5)[0], proj(50.8, 40.3)[0]
MX0, MX1 = 22, W-50
s = (MX1-MX0)/(xr-xl)
cx = (MX0+MX1)/2 - s*(xl+xr)/2
cy = 760 + s*proj(16, 53)[1]
def P(lon, lat):
    x, y = proj(lon, lat); return cx + s*x, cy - s*y

# ---------- astronomy: daylight on 21 Dec (sunrise->sunset, refraction + solar disc) ----------
DEC, H0 = math.radians(-23.437), math.radians(-0.833)
def daylen(lat):
    p = math.radians(lat)
    c = (math.sin(H0) - math.sin(p)*math.sin(DEC)) / (math.cos(p)*math.cos(DEC))
    if c >= 1: return 0.0
    return 2*math.degrees(math.acos(max(-1, c)))/15
def lat_for(hours):
    lo, hi = 20.0, 67.5            # daylen decreasing with lat
    for _ in range(60):
        m = (lo+hi)/2
        if daylen(m) > hours: lo = m
        else: hi = m
    return (lo+hi)/2
def hm(h):
    t = round(h*60); return f'{t//60}:{t%60:02d}'
POLAR = lat_for(0.001)

# ---------- colours ----------
def lerp(a, b, t): return tuple(round(a[i]+(b[i]-a[i])*t) for i in range(3))
STOPS = [(4, (40, 44, 110)), (5.5, (74, 64, 150)), (7, (150, 84, 150)), (8.2, (226, 112, 96)), (9.2, (247, 170, 70)), (10, (255, 214, 110))]
def col(h):
    if h <= STOPS[0][0]: c = STOPS[0][1]
    elif h >= STOPS[-1][0]: c = STOPS[-1][1]
    else:
        for (h1, c1), (h2, c2) in zip(STOPS, STOPS[1:]):
            if h1 <= h <= h2: c = lerp(c1, c2, (h-h1)/(h2-h1)); break
    return '#%02x%02x%02x' % c

# ---------- land ----------
def ringpath(ring):
    return 'M' + 'L'.join('%.1f,%.1f' % P(lo, la) for lo, la in ring) + 'Z'
land = []
for f in geo['features']:
    g = f['geometry']
    for poly in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
        lons = [c[0] for c in poly[0]]; lats = [c[1] for c in poly[0]]
        if max(lats) < 25 or min(lons) > 75 or max(lons) < -35: continue
        land.append(''.join(ringpath(r) for r in poly))
LAND = ''.join(land)

def band(lat1, lat2):  # lat1 < lat2
    a = [P(lo, lat1) for lo in range(-45, 81)]
    b = [P(lo, lat2) for lo in range(80, -46, -1)]
    return 'M' + 'L'.join('%.1f,%.1f' % q for q in a + b) + 'Z'

# bands every 15 minutes from 10h down to 4h, then polar
bands = []
hs = [10 - 0.25*i for i in range(0, 25)]  # 10.0 .. 4.0
prev = 20.0
for h in hs:
    lt = lat_for(h)
    bands.append((prev, lt, col(h + 0.125)))
    prev = lt
bands.append((prev, POLAR, col(3.5)))
bands.append((POLAR, 89.5, '#141633'))

# ---------- capitals ----------
caps = [  # name, lon, lat, label dx, dy, anchor, size
 ('რეიკიავიკი', -21.9, 64.15, 0, 30, 'middle', 1),
 ('ოსლო', 10.75, 59.91, -14, -2, 'end', 1),
 ('სტოკჰოლმი', 18.07, 59.33, 0, 30, 'middle', 0),
 ('ჰელსინკი', 24.94, 60.17, 12, -10, 'start', 1),
 ('ტალინი', 24.75, 59.44, None, 0, '', 0),
 ('რიგა', 24.11, 56.95, 12, 4, 'start', 0),
 ('მოსკოვი', 37.62, 55.76, 12, 4, 'start', 1),
 ('ვილნიუსი', 25.28, 54.69, None, 0, '', 0),
 ('მინსკი', 27.56, 53.90, 12, 12, 'start', 0),
 ('დუბლინი', -6.26, 53.35, -12, 4, 'end', 0),
 ('ლონდონი', -0.13, 51.51, -12, 12, 'end', 1),
 ('ამსტერდამი', 4.90, 52.37, None, 0, '', 0),
 ('ბრიუსელი', 4.35, 50.85, None, 0, '', 0),
 ('ბერლინი', 13.40, 52.52, 0, -30, 'middle', 0),
 ('ვარშავა', 21.01, 52.23, 0, -30, 'middle', 0),
 ('კიევი', 30.52, 50.45, 12, 4, 'start', 0),
 ('პარიზი', 2.35, 48.86, -12, 8, 'end', 0),
 ('პრაღა', 14.42, 50.08, None, 0, '', 0),
 ('ვენა', 16.37, 48.21, 0, 30, 'middle', 0),
 ('ბუდაპეშტი', 19.04, 47.50, None, 0, '', 0),
 ('ბერნი', 7.45, 46.95, None, 0, '', 0),
 ('კიშინიოვი', 28.86, 47.01, None, 0, '', 0),
 ('ბუქარესტი', 26.10, 44.43, 12, 4, 'start', 0),
 ('ბელგრადი', 20.46, 44.79, None, 0, '', 0),
 ('სოფია', 23.32, 42.70, None, 0, '', 0),
 ('რომი', 12.50, 41.90, -12, 8, 'end', 0),
 ('მადრიდი', -3.70, 40.42, 12, 12, 'start', 0),
 ('ლისაბონი', -9.14, 38.72, 4, -12, 'start', 0),
 ('ათენი', 23.73, 37.98, 0, 30, 'middle', 1),
 ('ანკარა', 32.85, 39.93, 0, 30, 'middle', 0),
 ('თბილისი', 44.79, 41.72, -14, -22, 'end', 2),
 ('ერევანი', 44.51, 40.18, None, 0, '', 0),
 ('ბაქო', 49.87, 40.41, None, 0, '', 0),
 ('ნიქოსია', 33.36, 35.17, 0, 30, 'middle', 1),
]

def sun(x, y, r, rays=True, col='#ffd36b'):
    out = []
    if rays:
        for i in range(8):
            a = math.radians(i*45)
            out.append(f'M{x+r*1.45*math.cos(a):.1f},{y+r*1.45*math.sin(a):.1f}L{x+r*2.05*math.cos(a):.1f},{y+r*2.05*math.sin(a):.1f}')
    ray = f'<path d="{"".join(out)}" stroke="{col}" stroke-width="{max(1.6, r*.32):.1f}" stroke-linecap="round"/>' if rays else ''
    return ray + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" stroke="#1b1033" stroke-width="1.6"/>'

def font64(p): return base64.b64encode(open(p, 'rb').read()).decode()
F = "'Dachi The Lynx'"
o = [f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<style>@font-face{{font-family:'Dachi The Lynx';src:url(data:font/otf;base64,{font64('lynx.otf')})}} text{{font-family:{F}}}</style>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#070a22"/><stop offset=".55" stop-color="#121436"/><stop offset="1" stop-color="#1c1840"/>
</linearGradient>
<radialGradient id="sunglow" cx=".55" cy="1.05" r=".75">
 <stop offset="0" stop-color="#ff9a4a" stop-opacity=".45"/><stop offset=".6" stop-color="#b0457a" stop-opacity=".15"/><stop offset="1" stop-color="#b0457a" stop-opacity="0"/>
</radialGradient>
<clipPath id="landclip"><path d="{LAND}"/></clipPath>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7"/></filter>
<linearGradient id="topfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070a22" stop-opacity=".95"/><stop offset=".75" stop-color="#070a22" stop-opacity=".55"/><stop offset="1" stop-color="#070a22" stop-opacity="0"/></linearGradient>
<linearGradient id="botfade" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#140f30" stop-opacity=".97"/><stop offset=".7" stop-color="#140f30" stop-opacity=".6"/><stop offset="1" stop-color="#140f30" stop-opacity="0"/></linearGradient>
<linearGradient id="scale" x1="0" y1="0" x2="1" y2="0">
''' + ''.join(f'<stop offset="{(h-4)/6:.3f}" stop-color="{col(h)}"/>' for h in [4, 5, 5.5, 6, 7, 8, 8.2, 9, 9.2, 10]) + '''
</linearGradient>
</defs>''']
o.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/><rect width="{W}" height="{H}" fill="url(#sunglow)"/>')
# stars
st = []
for _ in range(220):
    x, y = random.uniform(0, W), random.uniform(0, H)
    st.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.choice([.7,.9,1.1,1.4,1.8])}" fill="#fff" opacity="{random.uniform(.2,.7):.2f}"/>')
o.append('<g id="stars">' + ''.join(st) + '</g>')
# land glow + bands
o.append(f'<path d="{LAND}" fill="#ffb070" opacity=".22" filter="url(#soft)"/>')
o.append('<g id="bands" clip-path="url(#landclip)">' + ''.join(f'<path d="{band(a, b)}" fill="{c}"/>' for a, b, c in bands) + '</g>')
o.append(f'<path d="{LAND}" fill="none" stroke="#ffe2c0" stroke-opacity=".35" stroke-width="1" stroke-linejoin="round"/>')
# isolines every hour
iso = []
for h in range(5, 10):
    lt = lat_for(h)
    pts = [P(lo, lt) for lo in range(-40, 76)]
    iso.append(f'<path d="M{"L".join("%.1f,%.1f" % q for q in pts)}" stroke="#ffffff" stroke-opacity=".55" stroke-width="1.4" stroke-dasharray="6 6" fill="none"/>')
# polar night boundary
pts = [P(lo, POLAR) for lo in range(-40, 76)]
iso.append(f'<path d="M{"L".join("%.1f,%.1f" % q for q in pts)}" stroke="#9fb0ff" stroke-opacity=".85" stroke-width="2" fill="none"/>')
o.append('<g id="isolines">' + ''.join(iso) + '</g>')

# capitals
o.append('<g id="capitals">')
for nm, lo, la, dx, dy, an, big in caps:
    x, y = P(lo, la)
    h = daylen(la)
    if dx is None:
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="#ffe6a8" stroke="#1b1033" stroke-width="1.6"/>')
        continue
    r = [4.5, 6, 8][big]
    o.append(sun(x, y, r, rays=big > 0))
    fs, ts = [(13, 17), (16, 21), (24, 34)][big]
    sw = 4 if big < 2 else 6
    o.append(f'<text x="{x+dx:.1f}" y="{y+dy-ts+3:.1f}" text-anchor="{an}" font-size="{fs}" fill="#ffffff" stroke="#140f30" stroke-width="{sw}" paint-order="stroke" stroke-linejoin="round">{nm}</text>' if dy > 0 else
             f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{an}" font-size="{fs}" fill="#ffffff" stroke="#140f30" stroke-width="{sw}" paint-order="stroke" stroke-linejoin="round">{nm}</text>')
    ty = (y + dy + fs*0.15) if dy > 0 else (y + dy + ts)
    o.append(f'<text x="{x+dx:.1f}" y="{ty:.1f}" text-anchor="{an}" font-size="{ts}" fill="#ffd36b" stroke="#140f30" stroke-width="{sw+1}" paint-order="stroke" stroke-linejoin="round">{hm(h)}</text>')
o.append('</g>')

# fades
o.append(f'<rect x="0" y="0" width="{W}" height="300" fill="url(#topfade)"/><rect x="0" y="{H-250}" width="{W}" height="250" fill="url(#botfade)"/>')

# isoline labels (left edge, over the sea)
o.append('<g id="text">')
for h in range(5, 10):
    lt = lat_for(h)
    # find x where line crosses x=?? -> place at lon where point is inside frame on the right side
    for lo in range(75, -40, -1):
        x, y = P(lo, lt)
        if x < W - 70: break
    o.append(f'<text x="{x+6:.0f}" y="{y-6:.0f}" font-size="16" fill="#ffffff" fill-opacity=".85" stroke="#140f30" stroke-width="4" paint-order="stroke">{h} სთ</text>')
x, y = P(-26, POLAR + 1.2)
o.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="17" fill="#c9d2ff" stroke="#070a22" stroke-width="4" paint-order="stroke">მზე საერთოდ არ ამოდის</text>')

# title + logo
o.append(f'<text x="60" y="108" font-size="50" fill="#ffffff">რამდენ საათს ანათებს</text>')
o.append(f'<text x="60" y="174" font-size="50" fill="#ffd36b">მზე 21 დეკემბერს?</text>')
lw = 831*190/1065
o.append(f'<image x="{W-34-lw:.0f}" y="28" width="{lw:.0f}" height="190" xlink:href="data:image/png;base64,{base64.b64encode(open("logo_small.png","rb").read()).decode()}"/>')

# legend: colour scale
LX, LY, LW = 70, H - 128, 560
o.append(f'<text x="{LX}" y="{LY-16}" font-size="20" fill="#ffffff">დღის ხანგრძლივობა (მზის ამოსვლიდან ჩასვლამდე)</text>')
o.append(f'<rect x="{LX}" y="{LY}" width="{LW}" height="20" rx="10" fill="url(#scale)" stroke="#ffffff" stroke-opacity=".5"/>')
for h in range(4, 11):
    x = LX + LW*(h-4)/6
    o.append(f'<text x="{x:.0f}" y="{LY+46}" text-anchor="middle" font-size="17" fill="#ffd9a0">{h} სთ</text>')
o.append(f'<rect x="{LX+LW+40}" y="{LY}" width="34" height="20" rx="10" fill="#141633" stroke="#9fb0ff"/>')
o.append(f'<text x="{LX+LW+84}" y="{LY+16}" font-size="17" fill="#c9d2ff">პოლარული ღამე</text>')
o.append('</g>')
o.append(f'<rect x="9" y="9" width="{W-18}" height="{H-18}" fill="none" stroke="#ffd9a0" stroke-opacity=".5" stroke-width="2"/>')
o.append('</svg>')
open('daylight.svg', 'w').write('\n'.join(o))
for nm, lo, la, *_ in caps: print(nm, hm(daylen(la)))
print('polar', POLAR)
