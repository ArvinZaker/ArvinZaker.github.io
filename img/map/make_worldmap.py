"""Builds the smooth vector world map used on the site from Natural Earth via the world-atlas TopoJSON (public domain).
Usage: python3 -I make_worldmap.py countries-50m.json out.json
Download: https://cdn.jsdelivr.net/npm/world-atlas@2/countries-50m.json
Borders are shared arcs in TopoJSON. Each arc is simplified once and reused by both neighbours,
so shared borders line up exactly at any zoom."""
import json, math, sys
W = 1000
X = lambda lon: (lon + 180) * W / 360
Y = lambda lat: (84 - lat) * W / 360
H = round(Y(-58))
VIS = {"Iran": "iran", "United Kingdom": "uk", "Tanzania": "tanzania", "United Arab Emirates": "uae", "Italy": "italy",
       "Austria": "austria", "Canada": "canada", "United States of America": "usa", "Germany": "germany",
       "Lebanon": "lebanon", "Syria": "syria"}
STEP = 0.8   # minimum spacing between kept points, in map units (1000 across the world)
topo = json.load(open(sys.argv[1]))
sx, sy = topo["transform"]["scale"]; tx, ty = topo["transform"]["translate"]
arcs = []
for arc in topo["arcs"]:
    x = y = 0; pts = []
    for dx, dy in arc:
        x += dx; y += dy
        pts.append((round(X(x * sx + tx), 1), round(Y(y * sy + ty), 1)))
    keep = [pts[0]]
    for p in pts[1:-1]:
        if math.hypot(p[0] - keep[-1][0], p[1] - keep[-1][1]) >= STEP: keep.append(p)
    if len(pts) > 1: keep.append(pts[-1])
    arcs.append(keep)
def ring_pts(idx):
    out = []
    for i in idx:
        a = arcs[i] if i >= 0 else arcs[~i][::-1]
        out += a if not out else a[1:]
    return out
def draw(r, off):
    d = f"M{r[0][0] + off:g} {r[0][1]:g}"; px, py = r[0][0] + off, r[0][1]
    for x, y in r[1:]:
        x += off; d += f"l{round(x - px, 1):g} {round(y - py, 1):g}"; px, py = x, y
    return d + "z"
def d_of(rings):
    d = ""
    for r in rings:
        if len(r) < 4: continue
        # A ring that crosses the 180 degree line jumps from one map edge to the other. Unwrap it so it
        # stays one continuous shape, then draw it once per edge it reaches so nothing is cut or striped.
        un = [r[0]]; shift = 0.0; wrapped = False
        for (x0, _), (x1, y1) in zip(r, r[1:]):
            if x1 - x0 > W / 2: shift -= W; wrapped = True
            elif x0 - x1 > W / 2: shift += W; wrapped = True
            un.append((round(x1 + shift, 1), y1))
        if not wrapped: d += draw(r, 0); continue
        lo = min(p[0] for p in un); hi = max(p[0] for p in un)
        for off in (-W, 0, W):
            if hi + off > 0 and lo + off < W: d += draw(un, off)
    return d
def rings_of(g):
    polys = g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]
    return [ring_pts(poly[0]) for poly in polys]
other = ""; vis = {}
for g in topo["objects"]["countries"]["geometries"]:
    n = g["properties"]["name"]
    if n == "Antarctica" or "arcs" not in g: continue
    if n in VIS: vis[VIS[n]] = d_of(rings_of(g))
    else: other += d_of(rings_of(g))
json.dump({"w": W, "h": H, "other": other, "vis": vis}, open(sys.argv[2], "w"))
print(len(other) // 1024, "KB other;", {k: len(v) // 1024 for k, v in vis.items()})
