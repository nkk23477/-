"""ვინ ხვდება ახალ წელს საქართველოზე ადრე? — usage: make_map.py <skill_scripts_dir> <natural_earth_dir> <out_dir> [scale]"""
import sys, os, json, math, random
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, TZPATH
from importlib import resources
SK, NE, OUT = sys.argv[1:4]; SCALE = int(sys.argv[4]) if len(sys.argv) > 4 else 2
sys.path.insert(0, SK)
from mapkit import FONT_FILE, W, H, svg_open, frame_border, logo_image, render_png
from PIL import ImageFont
from shapely.geometry import shape, box
from shapely.ops import unary_union
from shapely.affinity import translate

YEAR = 2027
TB = ZoneInfo('Asia/Tbilisi')
def tb_time(tz):  # Tbilisi clock when midnight of 1 Jan strikes in tz
    return datetime(YEAR, 1, 1, tzinfo=ZoneInfo(tz)).astimezone(TB)
def cls(tz):
    d = tb_time(tz) - datetime(YEAR, 1, 1, tzinfo=TB).astimezone(TB)
    s = tb_time(tz).replace(tzinfo=None) - datetime(YEAR, 1, 1)
    return 'E' if s < timedelta(0) else 'S' if s == timedelta(0) else 'L'

# ---- classify every ISO country with the tz database ----
zones = {}
for ln in resources.files('tzdata').joinpath('zoneinfo/zone.tab').read_text().splitlines():
    if ln and ln[0] != '#':
        c, _, z = ln.split('\t')[:3]; zones.setdefault(c, []).append(z)
iso_cls = {c: {cls(z) for z in zs} for c, zs in zones.items()}

load = lambda n: json.load(open(f'{NE}/{n}.geojson', encoding='utf-8'))['features']
adm0 = load('ne_50m_admin_0_countries')
def code(p):
    for k in ('ISO_A2', 'ISO_A2_EH', 'WB_A2'):
        if p.get(k) and p[k] != '-99': return p[k]
G = {'E': [], 'S': [], 'L': []}; dots = []; russia = ukraine = None
un = {'E': set(), 'S': set(), 'L': set(), 'mixed': set()}
for f in adm0:
    p = f['properties']; g = shape(f['geometry']).buffer(0); c = code(p)
    if p['ADMIN'] == 'Antarctica': continue
    if c == 'RU': russia = g; continue
    if c == 'UA': ukraine = g; continue
    k = iso_cls.get(c)
    if k is None or len(k) > 1:
        print('manual', p['ADMIN'], c, k)
        k = {'L'} if p['ADMIN'] in ('Kosovo', 'Northern Cyprus', 'Somaliland') else k or {'E' if g.centroid.x > 60 else 'L'}
    k = next(iter(k))
    if c == 'FR':   # Réunion shares Georgia's time
        re = box(54, -22, 57, -20); G['S'].append(g & re); dots.append((55.5, -21.1, 'S')); g = g - re
    G[k].append(g)
    if g.area < .6: q = g.representative_point(); dots.append((q.x, q.y, k))
# Crimea belongs to Ukraine
cr = box(32.3, 44.2, 36.65, 46.25); ukraine = (ukraine | (russia & cr)).buffer(.02).buffer(-.02); russia = russia - cr
G['L'].append(ukraine)
EAST = 'BA PER SVE CHE ORE KGN TYU KHM YAN OMS TOM NVS ALT AL KEM KYA TY KK IRK BU ZAB AMU SA PRI KHA YEV SAK MAG CHU KAM'.split()
SAME = 'SAM UD AST SAR ULY'.split()
reg = {}
for f in load('ne_10m_admin_1_states_provinces'):
    q = f['properties']['iso_3166_2'] or ''
    if q.startswith('RU-'): reg.setdefault(q[3:], []).append(shape(f['geometry']).buffer(0))
print('missing RU', [r for r in EAST+SAME if r not in reg], 'later', sorted(set(reg)-set(EAST)-set(SAME)))
u = lambda ks: unary_union([x for k in ks for x in reg.get(k, [])])
S_ = u(SAME); L_ = u([k for k in reg if k not in EAST+SAME]); E_ = u(EAST)
rs = russia & S_; re_ = (russia & E_.buffer(.4)) - S_ - L_
G['S'].append(rs); G['E'].append(re_); G['L'].append(russia - rs - re_)

for c, k in iso_cls.items(): un['mixed' if len(k) > 1 else next(iter(k))].add(c)
# UN members + Vatican + Palestine: drop dependent territories
TERR = set('AI AQ AS AW AX BL BM BQ BV CC CK CW CX EH FK FO GF GG GI GL GP GS GU HK HM IM IO JE KY MF MO MP MQ MS NC NF NU PF PM PN PR RE SH SJ SX TC TF TK TW UM VG VI WF YT'.split())
cnt = {k: sorted(v - TERR) for k, v in un.items()}
for k, v in cnt.items(): print(k, len(v), v if k != 'L' else '')
print('total', sum(map(len, cnt.values())))

# ---- Mercator, central meridian 11°E ----
C0 = 11; R = 1036 / (2*math.pi); EQ = 712
def P(lo, la):
    lo = (lo - C0 + 180) % 360 - 180
    return W/2 + R*math.radians(lo), EQ - R*math.log(math.tan(math.pi/4 + math.radians(max(-60, min(83.6, la)))/2))
def path(g):
    cut = C0 - 180; out = []
    parts = [g & box(cut, -60, 180, 83.6), translate(g & box(-180, -60, cut, 83.6), 360)]
    for h in parts:
        for poly in getattr(h, 'geoms', [h]):
            if poly.geom_type != 'Polygon' or poly.is_empty: continue
            for r in [poly.exterior, *poly.interiors]:
                pts = []
                for lo, la in r.coords:
                    q = (W/2 + R*math.radians(lo - C0), P(0, la)[1])
                    if not pts or abs(q[0]-pts[-1][0]) + abs(q[1]-pts[-1][1]) > .35: pts.append(q)
                if len(pts) > 2: out.append('M' + 'L'.join('%.1f,%.1f' % q for q in pts) + 'Z')
    return ''.join(out)

COL = {'E': '#ffb224', 'S': '#f4553f', 'L': '#2c3654'}; EDGE = {'E': '#7a4d00', 'S': '#5e1409', 'L': '#4a5782'}
BG = '#070a18'
o = [svg_open('<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1026"/><stop offset="1" stop-color="#05070f"/></linearGradient>')]
o.append(f'<rect width="{W}" height="{H}" fill="url(#bg)"/>')
random.seed(7)
o.append('<g id="snow" fill="#fff">' + ''.join(f'<circle cx="{random.uniform(15,W-15):.0f}" cy="{random.uniform(15,H-15):.0f}" r="{random.uniform(.5,1.3):.1f}" opacity="{random.uniform(.15,.5):.2f}"/>' for _ in range(130)) + '</g>')
for k in 'LES':
    o.append(f'<g id="land_{k}" fill="{COL[k]}" stroke="{EDGE[k]}" stroke-width=".7" stroke-linejoin="round">' + ''.join(f'<path d="{path(g)}"/>' for g in G[k]) + '</g>')
o.append('<g id="islands">' + ''.join('<circle cx="%.1f" cy="%.1f" r="1.7" fill="%s"/>' % (*P(a, b), COL[k] if k != 'L' else '#4a5782') for a, b, k in dots) + '</g>')

# ---- pills: name, lon, lat, tz, pill centre x,y ----
pl = [('კირიბატი', -157.4, 1.9, 'Pacific/Kiritimati', 100, 768),
      ('ჰავაი', -157.8, 21.3, 'Pacific/Honolulu', 88, 588),
      ('ახ. ზელანდია', 174.8, -41.3, 'Pacific/Auckland', 962, 905),
      ('ამერ. სამოა', -170.7, -14.3, 'Pacific/Pago_Pago', 980, 690),
      ('სიდნეი', 151.2, -33.9, 'Australia/Sydney', 820, 868),
      ('ტოკიო', 139.7, 35.7, 'Asia/Tokyo', 978, 632),
      ('პეკინი', 116.4, 39.9, 'Asia/Shanghai', 800, 508),
      ('დელი', 77.2, 28.6, 'Asia/Kolkata', 742, 756),
      ('პარიზი', 2.35, 48.85, 'Europe/Paris', 398, 584),
      ('ლონდონი', -.1, 51.5, 'Europe/London', 398, 505),
      ('ნიუ-იორკი', -74, 40.7, 'America/New_York', 258, 648),
      ('ლოს-ანჯელესი', -118.2, 34, 'America/Los_Angeles', 190, 502),
      ('რიო', -43.2, -22.9, 'America/Sao_Paulo', 440, 830),
      ('საქართველო', 44.8, 41.7, 'Asia/Tbilisi', 508, 688)]
o.append('<g id="labels">')
for nm, lo, la, tz, px, py in pl:
    k = cls(tz); t = tb_time(tz).strftime('%H:%M'); x, y = P(lo, la)
    c = {'E': COL['E'], 'S': '#ff6a52', 'L': '#a9b8e6'}[k]; big = k == 'S'
    print(nm, t, k)
    fs = 21 if big else 16; w = ImageFont.truetype(FONT_FILE, fs*10).getlength(f'{nm} {t}')/10 + 26; h = 38 if big else 30
    px = min(max(px, 20+w/2), W-20-w/2)
    o.append(f'<path d="M{x:.1f},{y:.1f}L{px:.1f},{py}" stroke="{BG}" stroke-width="4.5"/><path d="M{x:.1f},{y:.1f}L{px:.1f},{py}" stroke="{c}" stroke-width="1.8"/>')
    o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{6 if big else 4.5}" fill="#fff" stroke="{BG if not big else c}" stroke-width="2"/>')
    o.append(f'<rect x="{px-w/2:.1f}" y="{py-h/2}" width="{w:.1f}" height="{h}" rx="{h/2}" fill="{c if big else BG}" stroke="{c}" stroke-width="1.8"/>')
    o.append(f'<text x="{px:.1f}" y="{py+fs*.34:.1f}" text-anchor="middle" font-size="{fs}" fill="#fff">{nm} <tspan fill="{"#fff" if big else c}">{t}</tspan></text>')
o.append('</g>')

# ---- header ----
def star(x, y, r):
    return 'M' + 'L'.join('%.1f,%.1f' % (x + (r if i % 2 == 0 else r*.42)*math.sin(i*math.pi/5), y - (r if i % 2 == 0 else r*.42)*math.cos(i*math.pi/5)) for i in range(10)) + 'Z'
o.append(f'<g id="tree" transform="translate(-6 0)"><rect x="88" y="178" width="12" height="14" fill="#b9bfd0"/><path d="M94,78L119,110H108L130,142H117L142,180H46L71,142H58L80,110H69Z" fill="#fff"/><path d="{star(94,66,19)}" fill="{COL["E"]}"/></g>')
o.append(f'<g id="title"><text x="158" y="112" font-size="47" fill="#fff">ვინ ხვდება ახალ წელს</text><text x="158" y="178" font-size="47" fill="{COL["E"]}">საქართველოზე ადრე?</text></g>')
o.append(logo_image())

# ---- legend ----
o.append('<g id="legend" transform="translate(0 14)">')
for x, k, a, b in [(60, 'E', 'საქართველოზე ადრე', f'{len(cnt["E"])} ქვეყანა'), (398, 'S', 'ჩვენთან ერთად', f'{len(cnt["S"])-1} ქვეყანა + რუსეთის ნაწილი'), (790, 'L', 'ჩვენ შემდეგ', f'{len(cnt["L"])} ქვეყანა')]:
    o.append(f'<rect x="{x}" y="966" width="30" height="30" rx="7" fill="{COL[k]}" stroke="{EDGE[k]}"/><text x="{x+42}" y="982" font-size="20" fill="#fff">{a}</text><text x="{x+42}" y="1007" font-size="16" fill="#aeb8d6">{b}</text>')
o.append(f'<text x="{W/2}" y="1062" text-anchor="middle" font-size="20" fill="#fff">საათი რუკაზე: რომელი საათია თბილისში, როცა იქ ახალი წელი დგება</text></g>')

# ---- three numbers ----
span = tb_time('Pacific/Pago_Pago') - tb_time('Pacific/Kiritimati')
lead = datetime(YEAR, 1, 1, tzinfo=TB) - tb_time('Pacific/Kiritimati')
hrs = lambda d: int(d.total_seconds() // 3600)
o.append('<g id="stats" transform="translate(0 32)">')
for x, n, a, b in [(200, f'{hrs(lead)} საათით', 'ადრე ხვდება ახალ წელს', 'კირიბატი'),
                   (540, f'{hrs(span)} საათი', 'გადის პირველ და ბოლო', 'დასახლებულ კუნძულს შორის'),
                   (880, f'{hrs(span)-hrs(lead)} საათით', 'გვიან ხვდება ახალ წელს', 'ამერიკის სამოა')]:
    o.append(f'<text x="{x}" y="1172" text-anchor="middle" font-size="43" fill="#fff">{n}</text><text x="{x}" y="1210" text-anchor="middle" font-size="18" fill="#d5dcf2">{a}</text><text x="{x}" y="1236" text-anchor="middle" font-size="18" fill="#d5dcf2">{b}</text>')
o.append('<path d="M370,1130V1240M710,1130V1240" stroke="#fff" stroke-opacity=".25"/></g>')
o.append(frame_border('#ffd9a0', .5) + '</svg>')
svg = os.path.join(OUT, 'new_year_editable.svg'); open(svg, 'w', encoding='utf-8').write('\n'.join(o))
render_png(svg, os.path.join(OUT, 'new_year_final.png'), SCALE)
