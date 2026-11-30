"""Aggregate places of worship into 0.25-degree squares and draw Europe + Caucasus.
usage: plot.py <tsv_dir> <topojson> <out.png> [religion|denomination]
"""
import glob, json, sys, collections
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from matplotlib.collections import PatchCollection
from pyproj import Transformer

TSV, TOPO, OUT = sys.argv[1:4]
MODE = sys.argv[4] if len(sys.argv) > 4 else "religion"

BG, LAND, BORDER, TEXT = "#f7f4ee", "#e8e3d6", "#ffffff", "#333333"
REL = {  # label, colour
    "christian": ("Christian", "#3b5ba9"),
    "muslim": ("Muslim", "#2e8b57"),
    "jewish": ("Jewish", "#3fa0dc"),
    "buddhist": ("Buddhist", "#8b2a4e"),
    "hindu": ("Hindu", "#e2702f"),
    "sikh": ("Sikh", "#d4a52a"),
    "pagan": ("Pagan", "#9a7d55"),
}
DEN = {
    "orthodox": ("Orthodox Christian", "#7b4fb0"),
    "apostolic": ("Armenian Apostolic", "#d6457a"),
    "catholic": ("Catholic", "#3b5ba9"),
    "protestant": ("Protestant", "#46a5c9"),
    "christian": ("Other / untagged Christian", "#9aa7c7"),
    "muslim": ("Muslim", "#2e8b57"),
    "jewish": ("Jewish", "#e0a02a"),
    "buddhist": ("Buddhist", "#8b2a4e"),
    "hindu": ("Hindu", "#e2702f"),
}
PROT = ("protestant lutheran evangelical reformed calvinist anglican methodist baptist "
        "pentecostal presbyterian adventist seventh_day_adventist mennonite church_of_england "
        "church_of_scotland united free_church evangelical_lutheran baptist_union "
        "charismatic nondenominational non-denominational quaker moravian").split()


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


PAL = REL if MODE == "religion" else DEN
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
        key = (round(lat, 6), round(lon, 6))  # tiles touch at edges; drop duplicates
        if key in seen:
            continue
        seen.add(key)
        c = cls(p[2], p[3] if len(p) > 3 else "")
        if c is None:
            continue
        totals[c] += 1
        cells[(int(np.floor(lat * 4)), int(np.floor(lon * 4)))][c] += 1

print("places:", sum(totals.values()), dict(totals.most_common()), "cells:", len(cells))

tr = Transformer.from_crs("EPSG:4326", "+proj=laea +lat_0=52 +lon_0=22 +datum=WGS84", always_xy=True)

# --- topojson countries -> polygons
topo = json.load(open(TOPO))
sc, tl = topo["transform"]["scale"], topo["transform"]["translate"]
arcs = []
for a in topo["arcs"]:
    x = y = 0
    pts = []
    for dx, dy in a:
        x += dx; y += dy
        pts.append((x * sc[0] + tl[0], y * sc[1] + tl[1]))
    arcs.append(pts)


def ring(idx):
    out = []
    for i in idx:
        seg = arcs[i] if i >= 0 else arcs[~i][::-1]
        out.extend(seg if not out else seg[1:])
    return out


polys = []
for g in topo["objects"]["countries"]["geometries"]:
    if g["type"] == "Polygon":
        polys += [ring(r) for r in g["arcs"][:1]]
    elif g["type"] == "MultiPolygon":
        polys += [ring(p[0]) for p in g["arcs"]]

fig = plt.figure(figsize=(19, 12.5), dpi=200, facecolor=BG)
ax = fig.add_axes([0, 0.13, 0.72, 0.87])
ax.set_facecolor(BG)
patches = []
for r in polys:
    a = np.array(r)
    if a[:, 0].max() < -40 or a[:, 0].min() > 90 or a[:, 1].max() < 20:
        continue
    if a[:, 0].max() - a[:, 0].min() > 180:  # dateline-crossing rings (Russia's far east)
        a = a[a[:, 0] > 0] if (a[:, 0] > 0).sum() > len(a) / 2 else a[a[:, 0] < 0]
        if len(a) < 3:
            continue
    x, y = tr.transform(a[:, 0], a[:, 1])
    patches.append(MPoly(np.c_[x, y], closed=True))
ax.add_collection(PatchCollection(patches, facecolor=LAND, edgecolor=BORDER, linewidth=0.5, zorder=1))

# --- dots
keys = list(cells)
lat = np.array([k[0] for k in keys]) / 4 + 0.125
lon = np.array([k[1] for k in keys]) / 4 + 0.125
n = np.array([sum(cells[k].values()) for k in keys])
top = [cells[k].most_common(1)[0][0] for k in keys]
col = [PAL[t][1] for t in top]
x, y = tr.transform(lon, lat)
size = np.minimum(4 + 4.5 * np.sqrt(n), 70)
order = np.argsort(-n)
ax.scatter(x[order], y[order], s=size[order], c=np.array(col)[order], linewidths=0, alpha=0.9, zorder=2)

x0, _ = tr.transform(-24, 52); x1, _ = tr.transform(60, 50)
_, y0 = tr.transform(22, 33.5); _, y1 = tr.transform(22, 71.5)
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
ax.set_aspect("equal"); ax.axis("off")

# --- inset: Caucasus
ia = fig.add_axes([0.73, 0.36, 0.26, 0.36])
ia.set_facecolor(BG)
for s in ia.spines.values():
    s.set_edgecolor("#999"); s.set_linewidth(0.8)
ia.add_collection(PatchCollection([MPoly(p.get_xy(), closed=True) for p in patches],
                                  facecolor=LAND, edgecolor=BORDER, linewidth=0.8, zorder=1))
ia.scatter(x[order], y[order], s=size[order] * 3.6, c=np.array(col)[order], linewidths=0, alpha=0.9, zorder=2)
ia.add_collection(PatchCollection([MPoly(p.get_xy(), closed=True) for p in patches],
                                  facecolor="none", edgecolor="#555", linewidth=0.7, zorder=3))
cx0, cy0 = tr.transform(39.5, 38.8); cx1, cy1 = tr.transform(50.0, 44.3)
cx0b, _ = tr.transform(39.0, 44.3); cx1b, _ = tr.transform(50.5, 38.8)
ia.set_xlim(min(cx0, cx0b), max(cx1, cx1b)); ia.set_ylim(cy0, cy1)
ia.set_aspect("equal"); ia.set_xticks([]); ia.set_yticks([])
ia.set_title("Caucasus (zoomed)", fontsize=11, color=TEXT, family="monospace", loc="left")
from matplotlib.patches import Rectangle
ax.add_patch(Rectangle((min(cx0, cx0b), cy0), max(cx1, cx1b) - min(cx0, cx0b), cy1 - cy0,
                       fill=False, edgecolor="#777", linewidth=0.8, zorder=3))

# --- legend + caption
la = fig.add_axes([0, 0, 1, 0.13]); la.axis("off"); la.set_xlim(0, 1); la.set_ylim(0, 1)
items = [k for k, _ in totals.most_common() if k in PAL]
per_row = 4
for i, k in enumerate(items):
    r, c = divmod(i, per_row)
    xx, yy = 0.03 + c * 0.245, 0.84 - r * 0.2
    la.scatter([xx], [yy], s=160, c=PAL[k][1])
    la.text(xx + 0.015, yy, f"{PAL[k][0]} ({totals[k]:,})", va="center", fontsize=12.5,
            family="monospace", color=TEXT)
rows = (len(items) + per_row - 1) // per_row
la.text(0.03, 0.84 - rows * 0.2 - 0.02,
        "Each dot is a quarter degree square, coloured by its most common tagged "
        + ("religion" if MODE == "religion" else "religion / Christian denomination")
        + ",\nsized by the number of places of worship. Data: OpenStreetMap contributors (ODbL).",
        fontsize=9.5, family="monospace", color="#777", va="top")
fig.savefig(OUT, facecolor=BG)
print("wrote", OUT)
