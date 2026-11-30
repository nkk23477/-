"""Text-free map layers for the Facebook post (1080x1350 canvas, rendered at 2x).
usage: post_art.py <tsv_dir> <topojson> <out_dir> religion|denomination
Writes main.png, inset.png and meta.json (pixel positions for the SVG overlay).
"""
import glob, json, sys, collections, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from matplotlib.collections import PatchCollection
from pyproj import Transformer

TSV, TOPO, OUT, MODE = sys.argv[1:5]
os.makedirs(OUT, exist_ok=True)
BG, LAND, BORDER = "#f7f4ee", "#e6e0d1", "#ffffff"

REL = {"christian": "#3b5ba9", "muslim": "#2e8b57", "jewish": "#3fa0dc", "buddhist": "#8b2a4e",
       "hindu": "#e2702f", "sikh": "#d4a52a", "pagan": "#9a7d55"}
DEN = {"catholic": "#3b5ba9", "orthodox": "#7b4fb0", "protestant": "#46a5c9", "apostolic": "#d6457a",
       "christian": "#9aa7c7", "muslim": "#2e8b57", "jewish": "#e0a02a", "buddhist": "#8b2a4e",
       "hindu": "#e2702f"}
PAL = REL if MODE == "religion" else DEN
PROT = set(("protestant lutheran evangelical reformed calvinist anglican methodist baptist pentecostal "
            "presbyterian adventist seventh_day_adventist mennonite church_of_england church_of_scotland "
            "united free_church evangelical_lutheran charismatic quaker moravian").split())


def cls(rel, den):
    rel = rel.strip().lower()
    if MODE == "religion":
        return rel if rel in REL else None
    if rel != "christian":
        return rel if rel in DEN else None
    d = den.strip().lower()
    if ("armenian" in d and "catholic" not in d) or d == "apostolic":
        return "apostolic"
    if "orthodox" in d:
        return "orthodox"
    if "catholic" in d and "old_catholic" not in d:
        return "catholic"
    if d in PROT or any(p in d for p in ("lutheran", "evangel", "reformed", "baptist", "pentecost", "methodist", "anglican")):
        return "protestant"
    return "christian"


cells = collections.defaultdict(collections.Counter)
totals = collections.Counter()
seen = set()
for f in glob.glob(f"{TSV}/*.tsv"):
    for line in open(f, encoding="utf-8", errors="replace"):
        p = line.rstrip("\n").split("\t")
        if len(p) < 3 or not p[0]:
            continue
        try:
            lat, lon = float(p[0]), float(p[1])
        except ValueError:
            continue
        k = (round(lat, 6), round(lon, 6))
        if k in seen:
            continue
        seen.add(k)
        c = cls(p[2], p[3] if len(p) > 3 else "")
        if c:
            totals[c] += 1
            cells[(int(np.floor(lat * 4)), int(np.floor(lon * 4)))][c] += 1

tr = Transformer.from_crs("EPSG:4326", "+proj=laea +lat_0=52 +lon_0=20 +datum=WGS84", always_xy=True)

topo = json.load(open(TOPO))
sc, tl = topo["transform"]["scale"], topo["transform"]["translate"]
arcs = []
for a in topo["arcs"]:
    x = y = 0; pts = []
    for dx, dy in a:
        x += dx; y += dy; pts.append((x * sc[0] + tl[0], y * sc[1] + tl[1]))
    arcs.append(pts)


def ring(idx):
    out = []
    for i in idx:
        seg = arcs[i] if i >= 0 else arcs[~i][::-1]
        out.extend(seg if not out else seg[1:])
    return out


polys = []  # (country id, xy)
for g in topo["objects"]["countries"]["geometries"]:
    rings = [g["arcs"][0]] if g["type"] == "Polygon" else [p[0] for p in g["arcs"]] if g["type"] == "MultiPolygon" else []
    for r in rings:
        a = np.array(ring(r))
        if a[:, 0].max() < -40 or a[:, 0].min() > 100 or a[:, 1].max() < 20:
            continue
        if a[:, 0].max() - a[:, 0].min() > 180:
            a = a[a[:, 0] > 0]
            if len(a) < 3:
                continue
        x, y = tr.transform(a[:, 0], a[:, 1])
        polys.append((g.get("id"), np.c_[x, y]))

keys = list(cells)
la = np.array([k[0] for k in keys]) / 4 + 0.125
lo = np.array([k[1] for k in keys]) / 4 + 0.125
n = np.array([sum(cells[k].values()) for k in keys])
col = np.array([PAL[cells[k].most_common(1)[0][0]] for k in keys])
X, Y = tr.transform(lo, la)
size = np.minimum(4 + 4.5 * np.sqrt(n), 70)
order = np.argsort(-n)


def render(path, wpx, hpx, xlim, ylim, dot_scale, border_lw, highlight=()):
    fig = plt.figure(figsize=(wpx / 100, hpx / 100), dpi=200, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_facecolor(BG)
    ax.add_collection(PatchCollection([MPoly(p, closed=True) for _, p in polys], facecolor=LAND,
                                      edgecolor=BORDER, linewidth=border_lw, zorder=1))
    ax.scatter(X[order], Y[order], s=size[order] * dot_scale, c=col[order], linewidths=0, alpha=0.92, zorder=2)
    if highlight:
        ax.add_collection(PatchCollection([MPoly(p, closed=True) for _, p in polys], facecolor="none",
                                          edgecolor="#4a4a4a", linewidth=0.8, zorder=3))
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    fig.savefig(path, facecolor=BG)
    plt.close(fig)


# main map: 1044 x 830 px box
MW, MH = 1044, 905
x0 = tr.transform(-17, 52)[0]; x1 = tr.transform(51.5, 44)[0]
y0 = tr.transform(20, 34.6)[1]
y1 = y0 + (x1 - x0) * MH / MW
render(f"{OUT}/main.png", MW, MH, (x0, x1), (y0, y1), 0.75, 0.5)

# inset: Caucasus
IW, IH = 360, 232
cx, cy = tr.transform(45.0, 41.6)
half_w = 470e3; half_h = half_w * IH / IW
ix = (cx - half_w, cx + half_w); iy = (cy - half_h, cy + half_h)
render(f"{OUT}/inset.png", IW, IH, ix, iy, 2.2, 0.9, highlight=True)


def to_main(lon, lat):
    x, y = tr.transform(lon, lat)
    return (x - x0) / (x1 - x0) * MW, (y1 - y) / (y1 - y0) * MH


def to_inset(lon, lat):
    x, y = tr.transform(lon, lat)
    return (x - ix[0]) / (ix[1] - ix[0]) * IW, (iy[1] - y) / (iy[1] - iy[0]) * IH


meta = {
    "totals": dict(totals),
    "inset_rect_main": [(ix[0] - x0) / (x1 - x0) * MW, (y1 - iy[1]) / (y1 - y0) * MH,
                        (ix[1] - ix[0]) / (x1 - x0) * MW, (iy[1] - iy[0]) / (y1 - y0) * MH],
    "labels": {k: to_inset(*v) for k, v in {
        "georgia": (43.6, 42.45), "armenia": (44.9, 40.55), "azerbaijan": (48.2, 40.25),
        "turkey": (41.6, 39.55), "russia": (43.2, 43.95), "iran": (47.8, 38.9)}.items()},
}
json.dump(meta, open(f"{OUT}/meta.json", "w"), indent=1)
print(meta["totals"], meta["inset_rect_main"])
