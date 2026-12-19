"""Draws the small animated computer sprites on the Computers cards (own artwork).
Run: python3 make_gifs.py (needs ImageMagick `magick`). Output: server-rack.gif, old-pc.gif, modern-pc.gif, laptop.gif"""
import colorsys, os, subprocess, tempfile
from pathlib import Path
OUT = Path(__file__).parent
KEY = (255, 0, 255)
OL = (62, 38, 22)

def canvas(): return [[KEY] * 16 for _ in range(16)]
def rect(g, x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1): g[y][x] = c
def box(g, x0, y0, x1, y1, fill, line=OL):
    rect(g, x0, y0, x1, y1, line); rect(g, x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)

def rack(k):
    g = canvas(); box(g, 2, 0, 13, 15, (70, 74, 84))
    for i, y in enumerate((2, 5, 8, 11)):
        rect(g, 3, y, 12, y + 2, (44, 46, 54)); rect(g, 7, y + 1, 11, y + 1, (96, 100, 112))
        on = (k + i) % 4
        g[y + 1][4] = (80, 220, 110) if on != 0 else (30, 80, 40)
        g[y + 1][5] = (240, 170, 60) if on in (1, 2) else (90, 60, 20)
    return g
def oldpc(k):
    g = canvas(); beige = (222, 206, 170)
    box(g, 1, 0, 14, 10, beige); rect(g, 3, 2, 12, 8, OL); rect(g, 4, 3, 11, 7, (24, 44, 28))
    rect(g, 5, 4, 8, 4, (120, 220, 130)); rect(g, 5, 6, 6, 6, (120, 220, 130))
    if k % 2 == 0: rect(g, 9, 6, 10, 6, (190, 255, 200))
    rect(g, 6, 11, 9, 12, beige); box(g, 3, 13, 12, 15, beige)
    g[14][10] = (120, 220, 130) if k % 3 else (50, 90, 55)
    return g
def modern(k):
    g = canvas(); box(g, 4, 0, 11, 15, (34, 34, 42))
    rect(g, 5, 1, 10, 14, (20, 22, 28))
    for i, y in enumerate(range(2, 14)):
        r, gg, b = colorsys.hsv_to_rgb(((y * 0.08) + k * 0.25) % 1, 0.8, 1); g[y][5] = (int(r * 255), int(gg * 255), int(b * 255))
    rect(g, 7, 3, 9, 5, (60, 64, 76)); g[4 - (k % 2)][8] = (180, 190, 210)
    rect(g, 7, 9, 9, 12, (50, 54, 64)); g[10][8] = (110, 220, 150)
    return g
def laptop(k):
    g = canvas(); box(g, 2, 2, 13, 9, (60, 64, 76)); rect(g, 3, 3, 12, 8, (70, 120, 180))
    rect(g, 4, 4, 8, 4, (200, 225, 255)); rect(g, 4, 6, 6, 6, (200, 225, 255))
    if k % 2 == 0: rect(g, 8, 6, 9, 6, (255, 255, 255))
    box(g, 0, 10, 15, 13, (170, 172, 184)); rect(g, 2, 11, 13, 11, (110, 112, 124)); rect(g, 6, 12, 9, 12, (110, 112, 124))
    return g

def ppm(g): return b"P6 16 16 255\n" + bytes(v for r in g for p in r for v in p)
for name, fn in (("server-rack", rack), ("old-pc", oldpc), ("modern-pc", modern), ("laptop", laptop)):
    with tempfile.TemporaryDirectory() as d:
        files = []
        for k in range(4):
            f = os.path.join(d, f"{k}.ppm"); open(f, "wb").write(ppm(fn(k))); files.append(f)
        subprocess.run(["magick", "-delay", "45", "-dispose", "background", *files, "-transparent", "rgb(255,0,255)",
                        "-filter", "point", "-resize", "400%", "-loop", "0", str(OUT / f"{name}.gif")], check=True)
print(sorted(p.name for p in OUT.glob("*.gif")))
