"""საშობაო თუ საახალწლო დეკორაციები? — Europe + Caucasus (+ Central Asia edge)."""
import sys, os, math, random
sys.path.insert(0, '/home/user/-/skills/geografiis-droa-maps/scripts')
from mapkit import *
random.seed(5)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
CHECK = '--check' in sys.argv

NEWYEAR = {'RUS', 'BLR', 'GEO', 'ARM', 'AZE', 'TUR', 'CYN', 'SRB', 'MNE', 'MKD', 'BIH', 'ALB', 'XKX',
           'KAZ', 'UZB', 'KGZ', 'TJK', 'TKM'}
BOTH = {'UKR', 'MDA', 'SVN'}
CHRISTMAS = {'ISL', 'IRL', 'GBR', 'PRT', 'ESP', 'FRA', 'BEL', 'NLD', 'LUX', 'CHE', 'DEU', 'AUT', 'ITA', 'DNK',
             'NOR', 'SWE', 'FIN', 'EST', 'LVA', 'LTU', 'POL', 'CZE', 'SVK', 'HUN', 'HRV', 'ROU', 'BGR', 'GRC',
             'CYP', 'MLT', 'AND', 'MCO', 'LIE', 'SMR', 'VAT', 'FRO', 'ALA', 'IMN', 'GGY', 'JEY', 'GRL'}

RED = ('#e0475a', '#9e1f33')     # Christmas
GOLD = ('#ffd56a', '#d18a1c')    # New Year

groups = {'ny': [], 'xm': [], 'both': [], 'other': []}
for f in geo['features']:
    i = f['properties']['iso']
    k = 'ny' if i in NEWYEAR else 'both' if i in BOTH else 'xm' if i in CHRISTMAS else 'other'
    groups[k].append(feature_path(f))
G = {k: ''.join(v) for k, v in groups.items()}

def bauble(x, y, r, c1, c2, half=None):
    """Christmas-tree ball: cap + hook, radial fill, gloss. half=(c1b,c2b) -> split ball."""
    gid = f'g{int(x)}{int(y)}{int(r)}'
    s = f'<radialGradient id="{gid}" cx=".35" cy=".35" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".25" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient>'
    if half:
        gid2 = gid + 'b'
        s += f'<radialGradient id="{gid2}" cx=".35" cy=".35" r=".75"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".25" stop-color="{half[0]}"/><stop offset="1" stop-color="{half[1]}"/></radialGradient>'
    out = f'<defs>{s}</defs>'
    out += f'<path d="M{x:.1f},{y-r-r*.55:.1f} q{r*.25:.1f},{-r*.35:.1f} {r*.5:.1f},0" stroke="#e8e8e8" stroke-width="{max(1.2, r*.09):.1f}" fill="none"/>'
    out += f'<rect x="{x-r*.28:.1f}" y="{y-r-r*.32:.1f}" width="{r*.56:.1f}" height="{r*.38:.1f}" rx="{r*.08:.1f}" fill="#d9d9d9" stroke="#3a2a10" stroke-width="1"/>'
    if half:
        out += f'<path d="M{x:.1f},{y-r:.1f} A{r},{r} 0 0 0 {x:.1f},{y+r:.1f} Z" fill="url(#{gid})"/>'
        out += f'<path d="M{x:.1f},{y-r:.1f} A{r},{r} 0 0 1 {x:.1f},{y+r:.1f} Z" fill="url(#{gid2})"/>'
        out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="#2a1a08" stroke-width="1.4"/>'
    else:
        out += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="url(#{gid})" stroke="#2a1a08" stroke-width="1.4"/>'
    out += f'<path d="M{x-r*.7:.1f},{y+r*.05:.1f} Q{x:.1f},{y+r*.35:.1f} {x+r*.7:.1f},{y+r*.05:.1f}" stroke="#fff" stroke-opacity=".55" stroke-width="{max(1, r*.1):.1f}" fill="none"/>'
    return out

o = [svg_open('''
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#071226"/><stop offset=".55" stop-color="#0c1d3d"/><stop offset="1" stop-color="#11284f"/></linearGradient>
<radialGradient id="glow" cx=".55" cy=".45" r=".6"><stop offset="0" stop-color="#ffcf6a" stop-opacity=".14"/><stop offset="1" stop-color="#ffcf6a" stop-opacity="0"/></radialGradient>
<linearGradient id="red" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="#e0475a"/><stop offset="1" stop-color="#a3243a"/></linearGradient>
<linearGradient id="gold" x1="0" y1="0" x2=".3" y2="1"><stop offset="0" stop-color="#ffd56a"/><stop offset="1" stop-color="#e0981f"/></linearGradient>
<pattern id="both" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
 <rect width="16" height="16" fill="#c8384c"/><rect width="8" height="16" fill="#f2b84a"/></pattern>
<filter id="soft" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7"/></filter>
<linearGradient id="topfade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#071226" stop-opacity=".95"/><stop offset=".75" stop-color="#071226" stop-opacity=".55"/><stop offset="1" stop-color="#071226" stop-opacity="0"/></linearGradient>
<linearGradient id="botfade" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#0b1a36" stop-opacity=".97"/><stop offset=".7" stop-color="#0b1a36" stop-opacity=".6"/><stop offset="1" stop-color="#0b1a36" stop-opacity="0"/></linearGradient>
''')]
o.append(f'<rect width="{W}" height="{H}" fill="url(#sky)"/><rect width="{W}" height="{H}" fill="url(#glow)"/>')
# snow dots
o.append('<g>' + ''.join(f'<circle cx="{random.uniform(0,W):.0f}" cy="{random.uniform(0,H):.0f}" r="{random.choice([.8,1.1,1.5,2,2.6])}" fill="#fff" opacity="{random.uniform(.2,.7):.2f}"/>' for _ in range(240)) + '</g>')
# graticule
g = []
for lon in range(-30, 61, 10): g.append('M' + 'L'.join('%.1f,%.1f' % P(lon, la) for la in range(30, 76)))
for lat in range(30, 76, 10): g.append('M' + 'L'.join('%.1f,%.1f' % P(lo, lat) for lo in range(-35, 66)))
o.append(f'<path d="{"".join(g)}" stroke="#4a78b8" stroke-opacity=".16" stroke-width="1" fill="none"/>')
# land
o.append(f'<path d="{G["xm"]}" fill="#ff5a6e" opacity=".28" filter="url(#soft)"/>')
o.append(f'<path d="{G["ny"]}" fill="#ffc94a" opacity=".28" filter="url(#soft)"/>')
o.append(f'<path d="{G["other"]}" fill="#16294d" stroke="#3e5f93" stroke-width=".8"/>')
o.append(f'<path d="{G["xm"]}" fill="url(#red)" stroke="#ffd9de" stroke-opacity=".7" stroke-width="1"/>')
o.append(f'<path d="{G["ny"]}" fill="url(#gold)" stroke="#fff3cf" stroke-opacity=".8" stroke-width="1"/>')
o.append(f'<path d="{G["both"]}" fill="url(#both)" stroke="#fff3cf" stroke-opacity=".8" stroke-width="1"/>')

# baubles on a few big countries (decoration, colour = group)
spots = [  # lon, lat, r, kind
 (40, 58, 17, 'ny'), (55, 49, 12, 'ny'), (34, 39.3, 13, 'ny'), (43.6, 42.1, 10, 'ny'), (28, 53.5, 9, 'ny'),
 (20.8, 44.2, 8, 'ny'),
 (31, 49, 12, 'both'),
 (10.3, 51, 12, 'xm'), (2.5, 46.8, 13, 'xm'), (-3.6, 40, 13, 'xm'), (19.3, 52.1, 11, 'xm'), (16, 62.5, 11, 'xm'),
 (-1.8, 52.8, 9, 'xm'), (12.5, 42.9, 9, 'xm'), (26, 64.3, 10, 'xm'), (24.9, 45.8, 9, 'xm'), (22, 39.6, 8, 'xm'),
 (-18.6, 64.9, 8, 'xm'), (19.4, 47.2, 7, 'xm'),
]
for lo, la, r, k in spots:
    x, y = P(lo, la)
    if k == 'ny': o.append(bauble(x, y, r, '#7fd3ff', '#1f5fb5'))
    elif k == 'xm': o.append(bauble(x, y, r, '#7ee08f', '#1d7a3a'))
    else: o.append(bauble(x, y, r, '#7ee08f', '#1d7a3a', half=('#7fd3ff', '#1f5fb5')))

# Georgia callout
gx, gy = P(43.6, 42.1)
geo_d = ''.join(feature_path(f) for f in geo['features'] if f['properties']['iso'] == 'GEO')
o.append(f'<path d="{geo_d}" fill="none" stroke="#ffffff" stroke-width="2.6"/>')
o.append(f'<line x1="{gx-10:.0f}" y1="{gy+2:.0f}" x2="{gx-34:.0f}" y2="{gy+12:.0f}" stroke="#fff" stroke-width="1.8"/>')
o.append(f'<text x="{gx-38:.0f}" y="{gy+22:.0f}" text-anchor="end" font-size="24" fill="#ffffff" stroke="#071226" stroke-width="5" paint-order="stroke">საქართველო</text>')

o.append(f'<rect x="0" y="0" width="{W}" height="300" fill="url(#topfade)"/><rect x="0" y="{H-250}" width="{W}" height="250" fill="url(#botfade)"/>')
o.append('<g id="text">')
o.append(title('საშობაო თუ საახალწლო', 'დეკორაციები?', '#ffffff', '#ffd56a'))
o.append(logo_image())
# legend
LY = H - 170
items = [('url(#red)', 'საშობაო დეკორაციები'), ('url(#gold)', 'საახალწლო დეკორაციები'), ('url(#both)', 'ორივე სიტყვა გავრცელებულია')]
for i, (fill, txt) in enumerate(items):
    y = LY + i*46
    o.append(f'<rect x="64" y="{y-22}" width="46" height="30" rx="6" fill="{fill}" stroke="#fff" stroke-opacity=".7"/>')
    o.append(f'<text x="128" y="{y}" font-size="23" fill="#ffffff">{txt}</text>')
o.append('</g>')
o.append(frame_border('#ffd9a0', .5))
o.append('</svg>')
svg = os.path.join(OUT, 'decorations_editable.svg')
open(svg, 'w', encoding='utf-8').write('\n'.join(o))
render_png(svg, os.path.join(OUT, 'check.png' if CHECK else 'decorations_final.png'), 1 if CHECK else 2)
