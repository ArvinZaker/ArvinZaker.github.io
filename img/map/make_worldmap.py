"""Builds the smooth vector world map used on the site from Natural Earth (public domain).
Usage: python3 -I make_worldmap.py ne_110m_admin_0_countries.geojson ne_50m_admin_0_countries.geojson out.json
Non-visited land comes from 110m; visited countries come from 50m so they stay smooth when zoomed."""
import json, math, sys
W = 1000
X = lambda lon: (lon + 180) * W / 360
Y = lambda lat: (84 - lat) * W / 360
H = round(Y(-58))
VIS = {"Iran": "iran", "United Kingdom": "uk", "Tanzania": "tanzania", "United Arab Emirates": "uae", "Italy": "italy",
       "Austria": "austria", "Canada": "canada", "United States of America": "usa", "Germany": "germany"}
STEP = {"canada": 0.9, "usa": 0.9}
def path(rings, step):
    out = []
    for r in rings:
        pts = [(X(a), Y(b)) for a, b in r]; keep = [pts[0]]
        for p in pts[1:]:
            if math.hypot(p[0] - keep[-1][0], p[1] - keep[-1][1]) >= step: keep.append(p)
        if len(keep) < 4: continue
        q = [(round(x, 1), round(y, 1)) for x, y in keep]
        d = f"M{q[0][0]:g} {q[0][1]:g}"; px, py = q[0]
        for x, y in q[1:]: d += f"l{x-px:.1f} {y-py:.1f}".replace(".0 ", " ").rstrip("0").rstrip(".") if False else f"l{round(x-px,1):g} {round(y-py,1):g}"; px, py = x, y
        out.append(d + "z")
    return "".join(out)
def rings(f):
    g = f["geometry"]; P = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    return [p[0] for p in P]
a110 = json.load(open(sys.argv[1])); a50 = json.load(open(sys.argv[2]))
other = "".join(path(rings(f), 2.0) for f in a110["features"] if f["properties"]["NAME"] not in VIS and f["properties"]["NAME"] != "Antarctica")
vis = {}
for f in a50["features"]:
    n = f["properties"]["NAME"]
    if n in VIS: vis[VIS[n]] = path(rings(f), STEP.get(VIS[n], 0.35))
json.dump({"w": W, "h": H, "other": other, "vis": vis}, open(sys.argv[3], "w"))
print(len(other) // 1024, "KB other;", {k: len(v) // 1024 for k, v in vis.items()})
