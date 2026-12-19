"""Builds the tile world map used on the site (inline SVG pieces) from Natural Earth 1:110m countries (public domain).
Usage: python3 -I make_tilemap.py countries.geojson out.json
Download: https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson"""
import json, math, sys
src = json.load(open(sys.argv[1]))
CELL, W = 8, 1000
X = lambda lon: (lon + 180) * W / 360
Y = lambda lat: (84 - lat) * W / 360
H = round(Y(-58)); COLS, ROWS = W // CELL, math.ceil(H / CELL)
LIVED = {"Iran", "United Kingdom", "Canada"}
LIVED_CITIES = {"Tehran", "Saghez", "Cardiff", "Ottawa", "Toronto", "Vancouver"}
VIS = {"Iran", "United Kingdom", "Tanzania", "United Arab Emirates", "Italy", "Austria", "Canada", "United States of America", "Germany"}
CITIES = {"Tehran": (35.69, 51.39), "Isfahan": (32.65, 51.67), "Saghez": (36.25, 46.27), "Cardiff": (51.48, -3.18),
  "London": (51.51, -0.13), "Manchester": (53.48, -2.24), "Millport": (55.75, -4.93), "Ottawa": (45.42, -75.70),
  "Toronto": (43.65, -79.38), "Vancouver": (49.28, -123.12), "Los Angeles": (34.05, -118.24), "San Diego": (32.72, -117.16),
  "New York City": (40.71, -74.01), "Detroit": (42.33, -83.05), "Chicago": (41.88, -87.63)}
def inside(x, y, ring):
    c = False; n = len(ring)
    for i in range(n):
        x1, y1 = ring[i]; x2, y2 = ring[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: c = not c
    return c
polys = []
for f in src["features"]:
    n = f["properties"]["NAME"]
    if n == "Antarctica": continue
    g = f["geometry"]; P = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for p in P:
        r = [(X(a), Y(b)) for a, b in p[0]]
        xs = [q[0] for q in r]; ys = [q[1] for q in r]
        polys.append((n, min(xs), max(xs), min(ys), max(ys), r))
land = set(); vis = set(); liv = set()
for cy in range(ROWS):
    for cx in range(COLS):
        px, py = cx * CELL + CELL / 2, cy * CELL + CELL / 2
        for n, x0, x1, y0, y1, r in polys:
            if x0 <= px <= x1 and y0 <= py <= y1 and inside(px, py, r):
                land.add((cx, cy))
                if n in VIS: vis.add((cx, cy))
                if n in LIVED: liv.add((cx, cy))
                break
cell = lambda lon, lat: (min(COLS - 1, int(X(lon) // CELL)), min(ROWS - 1, int(Y(lat) // CELL)))
for n, (la, lo) in CITIES.items():          # tiny countries: make sure each city sits on a visited tile
    c = cell(lo, la); land.add(c); vis.add(c)
    if n in LIVED_CITIES: liv.add(c)
vis -= liv; land -= vis | liv
path = lambda cs: "".join(f"M{x*CELL} {y*CELL}h{CELL}v{CELL}h-{CELL}z" for x, y in sorted(cs, key=lambda c: (c[1], c[0])))
json.dump({"w": W, "h": ROWS * CELL, "land": path(land), "vis": path(vis), "liv": path(liv),
           "pts": {n: [round(X(lo)), round(Y(la))] for n, (la, lo) in CITIES.items()}}, open(sys.argv[2], "w"))
print(len(land), "land tiles,", len(vis), "visited tiles,", len(liv), "lived tiles,", COLS, "x", ROWS)
