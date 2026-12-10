import json, math, random, base64

W, H = 1080, 1350
random.seed(7)
geo = json.load(open('world.geojson'))

lam0, phi0 = math.radians(18), math.radians(53)
def proj(lon, lat):
    l, p = math.radians(lon), math.radians(lat)
    k = math.sqrt(2 / (1 + math.sin(phi0)*math.sin(p) + math.cos(phi0)*math.cos(p)*math.cos(l-lam0)))
    x = k*math.cos(p)*math.sin(l-lam0)
    y = k*(math.cos(phi0)*math.sin(p) - math.sin(phi0)*math.cos(p)*math.cos(l-lam0))
    return x, y

# fit: lon -24..50, lat 35..70 -> map box
ax0, ay0, ax1, ay1 = proj(-11, 49)[0], None, proj(50.5, 40)[0], None
top = proj(16, 71)[1]; bot = proj(16, 35)[1]
xl, xr = proj(-10.2, 38.5)[0], proj(50.8, 40.3)[0]
MX0, MX1, MY0, MY1 = 22, W-50, 260, 1180
s = (MX1-MX0)/(xr-xl)
cx = (MX0+MX1)/2 - s*(xl+xr)/2
cy = 760 + s*proj(16, 53)[1]
def P(lon, lat):
    x, y = proj(lon, lat)
    return cx + s*x, cy - s*y

# capitals: iso_a3 -> (name_ka, lon, lat, snow_date or None, label offset dx,dy, anchor)
caps = {
 'ISL': ('რეიკიავიკი', -21.9, 64.15, None),
 'IRL': ('დუბლინი', -6.26, 53.35, None),
 'GBR': ('ლონდონი', -0.13, 51.51, None),
 'PRT': ('ლისაბონი', -9.14, 38.72, None),
 'ESP': ('მადრიდი', -3.70, 40.42, None),
 'FRA': ('პარიზი', 2.35, 48.86, None),
 'BEL': ('ბრიუსელი', 4.35, 50.85, None),
 'NLD': ('ამსტერდამი', 4.90, 52.37, None),
 'LUX': ('', 6.13, 49.61, None),
 'CHE': ('ბერნი', 7.45, 46.95, None),
 'DEU': ('ბერლინი', 13.40, 52.52, None),
 'DNK': ('კოპენჰაგენი', 12.57, 55.68, None),
 'NOR': ('ოსლო', 10.75, 59.91, '10 ოქტ.'),
 'SWE': ('სტოკჰოლმი', 18.07, 59.33, None),
 'FIN': ('ჰელსინკი', 24.94, 60.17, None),
 'EST': ('ტალინი', 24.75, 59.44, None),
 'LVA': ('რიგა', 24.11, 56.95, None),
 'LTU': ('ვილნიუსი', 25.28, 54.69, None),
 'POL': ('ვარშავა', 21.01, 52.23, None),
 'CZE': ('პრაღა', 14.42, 50.08, None),
 'SVK': ('', 17.11, 48.15, None),
 'AUT': ('ვენა', 16.37, 48.21, '24 ნოე.'),
 'HUN': ('ბუდაპეშტი', 19.04, 47.50, None),
 'SVN': ('', 14.51, 46.06, None),
 'HRV': ('ზაგრები', 15.98, 45.81, None),
 'BIH': ('სარაევო', 18.41, 43.86, None),
 'SRB': ('ბელგრადი', 20.46, 44.79, '28 ნოე.'),
 'MNE': ('', 19.26, 42.44, None),
 'XKX': ('', 21.17, 42.66, None),
 'ALB': ('ტირანა', 19.82, 41.33, None),
 'MKD': ('სკოპიე', 21.43, 42.00, None),
 'GRC': ('ათენი', 23.73, 37.98, None),
 'BGR': ('სოფია', 23.32, 42.70, '29 ნოე.'),
 'ROU': ('ბუქარესტი', 26.10, 44.43, '28 ნოე.'),
 'MDA': ('კიშინიოვი', 28.86, 47.01, None),
 'UKR': ('კიევი', 30.52, 50.45, '6 ნოე.'),
 'BLR': ('მინსკი', 27.56, 53.90, '12 ნოე.'),
 'RUS': ('მოსკოვი', 37.62, 55.76, '3 ნოე.'),
 'ITA': ('რომი', 12.50, 41.90, None),
 'GEO': ('თბილისი', 44.79, 41.72, '7 დეკ.'),
 'ARM': ('ერევანი', 44.51, 40.18, '8 დეკ.'),
 'AZE': ('ბაქო', 49.87, 40.41, None),
 'TUR': ('ანკარა', 32.85, 39.93, None),
 'CYP': ('', 33.36, 35.17, None),
}
# label placement for snowed: (dx, dy, anchor)
snow_lab = {
 'NOR': (-34, -6, 'end'), 'RUS': (34, -4, 'start'), 'UKR': (34, 0, 'start'),
 'BLR': (30, -14, 'start'), 'AUT': (24, -26, 'start'), 'SRB': (-34, 2, 'end'),
 'ROU': (34, -6, 'start'), 'BGR': (-30, 38, 'end'), 'ARM': (-34, 30, 'end'), 'GEO': (-6, -48, 'middle'),
}
plain_lab = {
 'ISL': (0, 26, 'middle'), 'IRL': (-10, 4, 'end'), 'GBR': (-10, 6, 'end'), 'PRT': (-2, 24, 'start'),
 'ESP': (10, 6, 'start'), 'FRA': (-10, 4, 'end'), 'BEL': (0, 22, 'middle'), 'NLD': (-10, -6, 'end'),
 'CHE': (-10, 12, 'end'), 'DEU': (0, -12, 'middle'), 'DNK': (0, -12, 'middle'), 'SWE': (6, -14, 'middle'),
 'FIN': (10, -8, 'start'), 'EST': (12, 6, 'start'), 'LVA': (12, 6, 'start'), 'LTU': (-10, 6, 'end'),
 'POL': (10, 6, 'start'), 'CZE': (0, -12, 'middle'), 'HUN': (10, 14, 'start'), 
    'GRC': (0, 22, 'middle'),
 'MDA': (10, 12, 'start'), 'ITA': (-10, 4, 'end'), 'GEO': (-10, -8, 'end'), 'AZE': (-4, 24, 'middle'),
 'TUR': (0, 22, 'middle'),
}

def iso(f):
    p = f['properties']
    a = p.get('ISO_A3')
    if a in (None, '-99'): a = p.get('ADM0_A3')
    if p.get('ADMIN') == 'Kosovo': a = 'XKX'
    return a

def ringpath(ring):
    pts = [P(lo, la) for lo, la in ring]
    return 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z'

snowed = {k for k, v in caps.items() if v[3]}
land, land_snow = [], []
for f in geo['features']:
    g = f['geometry']
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    d = ''
    for poly in polys:
        # skip far-away bits
        lons = [c[0] for c in poly[0]]; lats = [c[1] for c in poly[0]]
        if max(lats) < 25 or min(lons) > 75 or max(lons) < -35: continue
        d += ''.join(ringpath(r) for r in poly)
    if not d: continue
    (land_snow if iso(f) in snowed else land).append(d)

def flake(x, y, r, sw, col='#ffffff'):
    out = []
    for i in range(6):
        a = math.radians(i*60 - 90)
        ex, ey = x + r*math.cos(a), y + r*math.sin(a)
        out.append(f'M{x:.1f},{y:.1f}L{ex:.1f},{ey:.1f}')
        for t, bl in ((0.55, 0.38), (0.8, 0.25)):
            bx, by = x + r*t*math.cos(a), y + r*t*math.sin(a)
            for sgn in (-1, 1):
                b = a + sgn*math.radians(45)
                out.append(f'M{bx:.1f},{by:.1f}L{bx+r*bl*math.cos(b):.1f},{by+r*bl*math.sin(b):.1f}')
    return f'<path d="{"".join(out)}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" fill="none"/>'

def font64(p):
    return base64.b64encode(open(p, 'rb').read()).decode()

F = "'Dachi The Lynx'"
o = []
o.append(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<style>
@font-face{{font-family:'Dachi The Lynx';src:url(data:font/otf;base64,{font64('lynx.otf')})}}
text{{font-family:{F}}}
</style>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
 <stop offset="0" stop-color="#06122b"/><stop offset=".55" stop-color="#0b2147"/><stop offset="1" stop-color="#0f2c5a"/>
</linearGradient>
<radialGradient id="glowbg" cx=".62" cy=".42" r=".55">
 <stop offset="0" stop-color="#2b5ea8" stop-opacity=".45"/><stop offset="1" stop-color="#2b5ea8" stop-opacity="0"/>
</radialGradient>
<linearGradient id="snowland" x1="0" y1="0" x2=".4" y2="1">
 <stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#e3f1ff"/><stop offset="1" stop-color="#b9d8f5"/>
</linearGradient>
<radialGradient id="capglow">
 <stop offset="0" stop-color="#9fe3ff" stop-opacity=".9"/><stop offset=".45" stop-color="#5fc4ff" stop-opacity=".35"/><stop offset="1" stop-color="#5fc4ff" stop-opacity="0"/>
</radialGradient>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
<filter id="blur2"><feGaussianBlur stdDeviation="1.2"/></filter>
<clipPath id="mapclip"><rect x="0" y="0" width="{W}" height="{H}"/></clipPath>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="{H}" fill="url(#glowbg)"/>
''')
# graticule
g = []
for lon in range(-30, 61, 10):
    pts = [P(lon, la) for la in range(30, 76)]
    g.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts))
for lat in range(30, 76, 10):
    pts = [P(lo, lat) for lo in range(-35, 66)]
    g.append('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts))
o.append(f'<path d="{"".join(g)}" stroke="#4a78b8" stroke-opacity=".18" stroke-width="1" fill="none"/>')

o.append('<g id="map" clip-path="url(#mapclip)">')
o.append(f'<path d="{"".join(land + land_snow)}" fill="#7fb4ff" opacity=".35" filter="url(#soft)"/>')
o.append(f'<path d="{"".join(land)}" fill="#1d3f73" stroke="#5f8cc9" stroke-width="1" stroke-linejoin="round"/>')
o.append(f'<path d="{"".join(land_snow)}" fill="#3d74bd" stroke="#8fbbe6" stroke-width="1.1" stroke-linejoin="round"/>')
o.append('</g>')

# falling snow particles (behind labels)
parts = []
for _ in range(260):
    x, y = random.uniform(0, W), random.uniform(0, H)
    r = random.choice([0.9, 1.2, 1.5, 1.8, 2.4, 3.0])
    op = random.uniform(.25, .75)
    parts.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity="{op:.2f}"/>')
SC=[P(v[1],v[2]) for v in caps.values() if v[3]]
for _ in range(9):
    x, y = random.uniform(20, W-20), random.uniform(20, H-20)
    if any(abs(x-a)<150 and abs(y-b)<70 for a,b in SC): continue
    parts.append(flake(x, y, random.uniform(6, 13), 1.3).replace('/>', ' opacity=".35"/>'))
o.append('<g id="snowfall">' + ''.join(parts) + '</g>')

# capitals
o.append('<g id="capitals">')
for k, (nm, lo, la, dt) in caps.items():
    x, y = P(lo, la)
    if dt: continue
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="#0b2147" stroke="#a9c4e6" stroke-width="2"/>')
    if nm and k in plain_lab:
        dx, dy, an = plain_lab[k]
        o.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{an}" font-size="14" font-weight="400" fill="#c9daf2" stroke="#0b2147" stroke-width="4" paint-order="stroke" stroke-linejoin="round">{nm}</text>')
for k, (nm, lo, la, dt) in caps.items():
    if not dt: continue
    x, y = P(lo, la)
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="30" fill="url(#capglow)"/>')
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="17" fill="#0e3a7a" stroke="#ffffff" stroke-width="2.5"/>')
    o.append(flake(x, y, 11.5, 2.2))
    dx, dy, an = snow_lab[k]
    o.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{an}" font-size="24" font-weight="400" fill="#ffffff" stroke="#06122b" stroke-width="6" paint-order="stroke" stroke-linejoin="round">{nm}</text>')
    o.append(f'<text x="{x+dx:.1f}" y="{y+dy+25:.1f}" text-anchor="{an}" font-size="18" font-weight="400" fill="#8fd6ff" stroke="#06122b" stroke-width="5" paint-order="stroke" stroke-linejoin="round">{dt}</text>')
o.append('</g>')

# header panel fade
o.append(f'''<linearGradient id="topfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#06122b" stop-opacity=".95"/><stop offset=".75" stop-color="#06122b" stop-opacity=".6"/><stop offset="1" stop-color="#06122b" stop-opacity="0"/></linearGradient>
<rect x="0" y="0" width="{W}" height="300" fill="url(#topfade)"/>
<linearGradient id="botfade" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#06122b" stop-opacity=".95"/><stop offset=".7" stop-color="#06122b" stop-opacity=".55"/><stop offset="1" stop-color="#06122b" stop-opacity="0"/></linearGradient>
<rect x="0" y="{H-230}" width="{W}" height="230" fill="url(#botfade)"/>''')

# title
o.append('<g id="text">')
o.append(f'<text x="60" y="108" font-size="50" font-weight="400" fill="#ffffff">რომელ დედაქალაქებში</text>')
o.append(f'<text x="60" y="174" font-size="50" font-weight="400" fill="#8fd6ff">მოთოვა უკვე?</text>')

lw = 831*190/1065
o.append(f'<image x="{W-34-lw:.0f}" y="28" width="{lw:.0f}" height="190" xlink:href="data:image/png;base64,{base64.b64encode(open("logo_small.png","rb").read()).decode()}"/>')
# legend
ly = H - 150
o.append(f'<circle cx="92" cy="{ly}" r="19" fill="#0e3a7a" stroke="#fff" stroke-width="2.5"/>' + flake(92, ly, 12.5, 2.2))
o.append(f'<text x="124" y="{ly+8}" font-size="21" font-weight="400" fill="#ffffff">უკვე მოთოვა (პირველი თოვლის თარიღი)</text>')
ly2 = ly + 48
o.append(f'<circle cx="92" cy="{ly2}" r="6" fill="#0b2147" stroke="#a9c4e6" stroke-width="2.2"/>')
o.append(f'<text x="124" y="{ly2+8}" font-size="21" font-weight="400" fill="#c9daf2">ჯერ არ მოუთოვია / არ დასტურდება</text>')
o.append('</g>')
o.append(f'<rect x="9" y="9" width="{W-18}" height="{H-18}" fill="none" stroke="#bfe6ff" stroke-opacity=".55" stroke-width="2"/>')
o.append('</svg>')
open('snow.svg', 'w').write('\n'.join(o))
print('ok')
