"""Draws the small animated computer sprites on the Computers cards (own artwork).
Run: python3 make_gifs.py (needs ImageMagick `magick`). Output: server-rack, old-pc, modern-pc, laptop, router, phone, internet, tailscale, wifi (.gif)"""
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

def router(k):
    g = canvas(); box(g, 1, 8, 14, 13, (76, 82, 96)); rect(g, 2, 9, 13, 9, (110, 116, 132))
    for i, x in enumerate((3, 5, 7, 9)):
        g[11][x] = (80, 220, 110) if (k + i) % 4 != 0 else (30, 80, 40)
    g[11][12] = (240, 170, 60)
    rect(g, 3, 1, 3, 7, OL); rect(g, 12, 1, 12, 7, OL); rect(g, 4, 2, 4, 7, (110, 116, 132)); rect(g, 11, 2, 11, 7, (110, 116, 132))
    if k % 2: g[0][3] = (190, 255, 200); g[0][12] = (190, 255, 200)
    return g
def phone(k):
    g = canvas(); box(g, 4, 0, 11, 15, (34, 34, 42)); rect(g, 5, 2, 10, 13, (60, 120, 190))
    rect(g, 6, 3, 9, 3, (210, 230, 255)); rect(g, 6, 5, 8, 5, (210, 230, 255)); rect(g, 6, 7, 9, 7, (210, 230, 255))
    if k % 2: rect(g, 6, 9, 7, 9, (255, 255, 255))
    rect(g, 7, 14, 8, 14, (110, 112, 124)); rect(g, 7, 1, 8, 1, (110, 112, 124))
    return g
def internet(k):
    g = canvas(); w = (240, 244, 250)
    for (x0, x1, y) in ((5, 10, 3), (3, 12, 4), (2, 13, 5), (1, 14, 6), (1, 14, 7), (1, 14, 8), (2, 13, 9), (3, 12, 10)):
        rect(g, x0, y, x1, y, w)
    rect(g, 2, 11, 13, 11, (170, 180, 200))
    for x, y in ((4, 5), (8, 4), (11, 7), (6, 8)): g[y][x] = (150, 170, 210)
    base = [r[:] for r in g]
    for y in range(16):
        for x in range(16):
            if base[y][x] == KEY and any(0 <= y + dy < 16 and 0 <= x + dx < 16 and base[y + dy][x + dx] != KEY for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): g[y][x] = OL
    dot = [(3, 13), (7, 13), (11, 13), (7, 14)][k % 4]; g[dot[1]][dot[0]] = (90, 170, 255)  # traffic going out
    return g
def tailscale(k):
    g = canvas(); on = (244, 247, 255); dim = (96, 100, 128)
    for r in range(3):
        for c in range(3):
            lit = r > 0 and ((r * 3 + c + k) % 9) != 0
            if r == 0: lit = False
            box(g, 1 + c * 5, 1 + r * 5, 4 + c * 5, 4 + r * 5, on if lit else dim)
    return g
def wifi(k):
    g = canvas(); c = (60, 120, 190); dim = (190, 205, 225)
    for i, r in enumerate((4, 7, 10)):
        col = c if (k + 3 - i) % 4 != 0 else dim
        for y in range(0, 13):
            for x in range(16):
                d = ((x - 7.5) ** 2 + (y - 12.5) ** 2) ** .5
                if r - .7 <= d <= r + .7 and abs(x - 7.5) <= (12.5 - y) * 1.0: g[y][x] = col
    rect(g, 7, 12, 8, 13, c)
    return g

def cluster(k):
    g = canvas()
    for j, y in enumerate((0, 5, 10)):
        box(g, 0, y, 15, y + 4, (70, 74, 84)); rect(g, 6, y + 2, 14, y + 2, (96, 100, 112))
        g[y + 2][2] = (80, 220, 110) if (k + j) % 3 else (30, 80, 40)
        g[y + 2][3] = (240, 170, 60) if (k + j) % 2 else (90, 60, 20)
    return g
def lock(k):
    g = canvas(); gold = (236, 190, 70)
    rect(g, 4, 1, 11, 7, OL); rect(g, 5, 2, 10, 7, KEY); rect(g, 5, 2, 10, 2, (150, 154, 166)); rect(g, 5, 2, 6, 7, (150, 154, 166)); rect(g, 9, 2, 10, 7, (150, 154, 166))
    box(g, 2, 7, 13, 15, gold if k % 4 else (255, 224, 120)); rect(g, 7, 10, 8, 12, OL)
    return g

def ppm(g): return b"P6 16 16 255\n" + bytes(v for r in g for p in r for v in p)
for name, fn in (("server-rack", rack), ("old-pc", oldpc), ("modern-pc", modern), ("laptop", laptop), ("router", router), ("phone", phone), ("internet", internet), ("tailscale", tailscale), ("wifi", wifi), ("cluster", cluster), ("lock", lock)):
    with tempfile.TemporaryDirectory() as d:
        files = []
        for k in range(4):
            f = os.path.join(d, f"{k}.ppm"); open(f, "wb").write(ppm(fn(k))); files.append(f)
        subprocess.run(["magick", "-delay", "45", "-dispose", "background", *files, "-transparent", "rgb(255,0,255)",
                        "-filter", "point", "-resize", "400%", "-loop", "0", str(OUT / f"{name}.gif")], check=True)
print(sorted(p.name for p in OUT.glob("*.gif")))
