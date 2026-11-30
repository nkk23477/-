"""Compose the 1080x1350 Facebook post SVG (Georgian, Mtavruli headings).
usage: build_post.py <art_dir> religion|denomination <font.ttf>
Writes <art_dir>/post.svg (editable, embeds images) and <art_dir>/post.html (for rendering).
"""
import base64, json, sys
from xml.sax.saxutils import escape

ART, MODE, FONT = sys.argv[1:4]
meta = json.load(open(f"{ART}/meta.json"))
W, H = 1080, 1350
DEEP, ACC, INK, BG = "#1f2d4a", "#46597c", "#2b2b2b", "#f7f4ee"
FAM = "Google Sans"


def M(s):  # Mkhedruli -> Mtavruli
    out = []
    for ch in s:
        o = ord(ch)
        if 0x10D0 <= o <= 0x10FA or 0x10FD <= o <= 0x10FF:
            o += 0x1C90 - 0x10D0
        out.append(chr(o))
    return "".join(out)


def b64(p):
    return "data:image/png;base64," + base64.b64encode(open(p, "rb").read()).decode()


def text(x, y, s, size, weight=400, fill=DEEP, anchor="start", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{FAM}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


if MODE == "religion":
    title = "სალოცავების რუკა"
    legend = [("christian", "#3b5ba9", "ქრისტიანობა"), ("muslim", "#2e8b57", "ისლამი"),
              ("jewish", "#3fa0dc", "იუდაიზმი"), ("buddhist", "#8b2a4e", "ბუდიზმი"),
              ("hindu", "#e2702f", "ინდუიზმი"), ("sikh", "#d4a52a", "სიქჰიზმი"),
              ("pagan", "#9a7d55", "წარმართობა")]
    colour_word = "რელიგია"
else:
    title = "სალოცავები და კონფესიები"
    legend = [("catholic", "#3b5ba9", "კათოლიციზმი"), ("protestant", "#46a5c9", "პროტესტანტიზმი"),
              ("orthodox", "#7b4fb0", "მართლმადიდებლობა"), ("apostolic", "#d6457a", "სომხური სამოციქულო"),
              ("christian", "#9aa7c7", "ქრისტიანული (დაუზუსტ.)"), ("muslim", "#2e8b57", "ისლამი"),
              ("jewish", "#e0a02a", "იუდაიზმი"), ("buddhist", "#8b2a4e", "ბუდიზმი"),
              ("hindu", "#e2702f", "ინდუიზმი")]
    colour_word = "რელიგია ან ქრისტიანული კონფესია"

total = sum(meta["totals"].values())
MAP_X, MAP_Y, MAP_W, MAP_H = 18, 168, 1044, 905
IN_X, IN_Y, IN_W, IN_H = 36, 1086, 360, 232

art, txt = [], []
art.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
art.append(f'<image x="{MAP_X}" y="{MAP_Y}" width="{MAP_W}" height="{MAP_H}" xlink:href="{b64(ART + "/main.png")}" preserveAspectRatio="none"/>')
rx, ry, rw, rh = meta["inset_rect_main"]
art.append(f'<rect x="{MAP_X + rx:.1f}" y="{MAP_Y + ry:.1f}" width="{rw:.1f}" height="{rh:.1f}" fill="none" stroke="{DEEP}" stroke-width="2.5"/>')
art.append(f'<image x="{IN_X}" y="{IN_Y}" width="{IN_W}" height="{IN_H}" xlink:href="{b64(ART + "/inset.png")}" preserveAspectRatio="none"/>')
art.append(f'<rect x="{IN_X}" y="{IN_Y}" width="{IN_W}" height="{IN_H}" fill="none" stroke="{DEEP}" stroke-width="2.5"/>')
# connector from map box to inset
# soft white panel behind title so dots of Scandinavia don't fight the heading
art.append(f'<rect x="18" y="18" width="1044" height="150" fill="{BG}"/>')

# title
txt.append(text(60, 92, M(title), 58, 700))
txt.append(text(62, 140, M(f"ევროპა და კავკასია · {total / 1000:.0f} ათასი სალოცავი"), 26, 600, ACC,
                extra='letter-spacing="1.5"'))

# legend over the North Atlantic
lx, ly = 58, 228
for i, (_, c, name) in enumerate(legend):
    y = ly + i * 31
    art.append(f'<circle cx="{lx}" cy="{y - 6}" r="8.5" fill="{c}"/>')
    txt.append(text(lx + 18, y, M(name), 17, 700, INK, extra=f'stroke="{BG}" stroke-width="3.5" stroke-linejoin="round" paint-order="stroke"'))

# country labels in the inset
halo = f'stroke="{BG}" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'
names = {"georgia": "საქართველო", "armenia": "სომხეთი", "azerbaijan": "აზერბაიჯანი",
         "turkey": "თურქეთი"}
for k, nm in names.items():
    px, py = meta["labels"][k]
    if 8 < px < IN_W - 8 and 12 < py < IN_H - 4:
        txt.append(text(IN_X + px, IN_Y + py, M(nm), 13, 700, INK, "middle", halo))
txt.append(text(IN_X + 10, IN_Y + 24, M("კავკასია"), 18, 700, DEEP, extra=halo))

# right column: the point + method + source
cx = 428
txt.append(text(cx, 1112, M("ქრისტიანული „კუნძული“"), 26, 700, DEEP))
txt.append(text(cx, 1146, M("კავკასიაში: საქართველო და სომხეთი"), 21, 700, ACC))
body = ["ყოველი წერტილი 0,25°×0,25° უჯრაა (≈25 კმ).",
        f"ფერი — უჯრაში ყველაზე ხშირი {colour_word};" if MODE == "religion" else "ფერი — უჯრაში ყველაზე ხშირი კონფესია;",
        "ზომა — სალოცავების რაოდენობა.",
        "ითვლება შენობები და არა მორწმუნეები."]
for i, line in enumerate(body):
    txt.append(text(cx, 1190 + i * 27, line, 19, 400, INK))
txt.append(text(cx, 1312, "წყარო: OpenStreetMap-ის მონაწილეები (ODbL), 2026 წ. ნოემბერი", 15, 400, ACC))

frame = f'<rect x="9" y="9" width="1062" height="1332" fill="none" stroke="{DEEP}" stroke-width="18"/>'
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
       f'xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" '
       f'xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
       f'<g inkscape:groupmode="layer" inkscape:label="ARTWORK (locked)" sodipodi:insensitive="true">{"".join(art)}{frame}</g>'
       f'<g inkscape:groupmode="layer" inkscape:label="TEXT (edit here)">{"".join(txt)}</g></svg>')
open(f"{ART}/post.svg", "w", encoding="utf-8").write(svg)
open(f"{ART}/post.html", "w", encoding="utf-8").write(
    f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:"{FAM}";src:url("file://{FONT}");'
    f'font-weight:400 700}}html,body{{margin:0;background:{BG}}}svg{{display:block}}</style>{svg}')
print("ok", total)
