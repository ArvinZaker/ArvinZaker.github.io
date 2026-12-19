"""Exports the two world maps as standalone SVG files (light theme colours).
Usage: python3 -I export_svg.py worldmap.json out_dir   (worldmap.json comes from make_worldmap.py)"""
import json, math, sys
wm = json.load(open(sys.argv[1])); OUT = sys.argv[2].rstrip("/") + "/"; W, H = wm["w"], wm["h"]
X = lambda lon: (lon + 180) * W / 360; Y = lambda lat: (84 - lat) * W / 360
C = {"Tehran": (35.69, 51.39), "Isfahan": (32.65, 51.67), "Saghez": (36.25, 46.27), "Cardiff": (51.48, -3.18), "London": (51.51, -0.13),
     "Manchester": (53.48, -2.24), "Millport": (55.75, -4.93), "Ottawa": (45.42, -75.70), "Toronto": (43.65, -79.38), "Vancouver": (49.28, -123.12),
     "Los Angeles": (34.05, -118.24), "San Diego": (32.72, -117.16), "New York City": (40.71, -74.01), "Detroit": (42.33, -83.05), "Chicago": (41.88, -87.63)}
P = {n: (X(lo), Y(la)) for n, (la, lo) in C.items()}
LAND, MARK, PANEL, SHADOW, INK = "#c9a074", "#6b4630", "#f6ead6", "#7d5a3d", "#2e1b0c"
def svg(hl, extra):
    vis = "".join(f'<path d="{wm["vis"][k]}" fill="{MARK if k in hl else LAND}" stroke="{PANEL}" stroke-width="0.8" stroke-linejoin="round"/>' for k in wm["vis"])
    allp = wm["other"] + "".join(wm["vis"].values())
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W*2}" height="{H*2}"><rect width="{W}" height="{H}" fill="{PANEL}"/>'
            f'<path d="{allp}" fill="{SHADOW}" transform="translate(2 1.5)"/><path d="{wm["other"]}" fill="{LAND}" stroke="{PANEL}" stroke-width="0.8" stroke-linejoin="round"/>{vis}{extra}</svg>')
dots = lambda ns: "".join(f'<circle cx="{P[n][0]:.1f}" cy="{P[n][1]:.1f}" r="4" fill="#fff3dc" stroke="{MARK}" stroke-width="1.5"/>' for n in ns)
open(OUT + "world-map-visited.svg", "w").write(svg({"iran", "uk", "tanzania", "uae", "italy", "austria", "canada", "usa", "germany"},
    dots(["Isfahan", "London", "Manchester", "Millport", "Los Angeles", "San Diego", "New York City", "Detroit", "Chicago"])))
ROUTE = ["Tehran", "Saghez", "Tehran", "Toronto", "Tehran", "Cardiff", "Ottawa", "Toronto", "Vancouver"]
ln = ""
for a, b in zip(ROUTE, ROUTE[1:]):
    (x1, y1), (x2, y2) = P[a], P[b]; dx, dy = x2 - x1, y2 - y1; k = 0.22 if math.hypot(dx, dy) > 60 else 0.5
    ln += f'<path d="M{x1:.1f} {y1:.1f}Q{(x1+x2)/2+dy*k:.1f} {(y1+y2)/2-dx*k:.1f} {x2:.1f} {y2:.1f}" fill="none" stroke="{INK}" stroke-width="1.6" stroke-dasharray="6 5"/>'
open(OUT + "world-map-route.svg", "w").write(svg({"iran", "uk", "canada"}, ln + dots(["Tehran", "Saghez", "Cardiff", "Ottawa", "Toronto", "Vancouver"])))
