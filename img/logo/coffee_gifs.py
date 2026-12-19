"""Animated pixel-art coffee GIFs (own artwork), 64x64 sprites with shading, outlines and steam, shown at 5x.
Run: python3 coffee_gifs.py OUTDIR   (needs ImageMagick `magick`)"""
import math, os, subprocess, sys, tempfile
N, SCALE, FRAMES = 64, 5, 12
OL = (44, 25, 15)
def mix(c, d, t): return tuple(round(c[i] + (d[i] - c[i]) * t) for i in range(3))
def lighter(c, t=.3): return mix(c, (255, 244, 224), t)
def darker(c, t=.3): return mix(c, (30, 14, 8), t)

CREAM, TERRA, STEEL, GLASS = (238, 222, 192), (200, 118, 66), (168, 170, 178), (196, 226, 232)
COF, COF2, FOAM = (92, 52, 30), (128, 78, 46), (232, 206, 164)

class G:
    def __init__(s): s.p = [[None] * N for _ in range(N)]
    def put(s, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < N and 0 <= y < N: s.p[y][x] = c
    def get(s, x, y): return s.p[y][x] if 0 <= x < N and 0 <= y < N else None
    def rect(s, x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): s.put(x, y, c)
    def shaded(s, x0, y0, x1, y1, c, shape=None):
        """Cylinder shading: bright left, dark right, highlight line. shape(x,y)->bool clips."""
        w = max(1, x1 - x0)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if shape and not shape(x, y): continue
                t = (x - x0) / w
                col = lighter(c, .35) if t < .14 else lighter(c, .12) if t < .3 else c if t < .62 else darker(c, .16) if t < .85 else darker(c, .3)
                s.put(x, y, col)
    def ell(s, cx, cy, rx, ry, c):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1: s.put(x, y, c)
    def line(s, x0, y0, x1, y1, c, th=1):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; y = y0 + (y1 - y0) * i / n
            for dx in range(th):
                for dy in range(th): s.put(x + dx, y + dy, c)
    def outline(s):
        out = [[None] * N for _ in range(N)]
        for y in range(N):
            for x in range(N):
                if s.p[y][x] is None and any(s.get(x + dx, y + dy) is not None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))): out[y][x] = OL
        for y in range(N):
            for x in range(N):
                if out[y][x]: s.p[y][x] = OL

def steam(g, x, y, k, n=3, spread=7, h=16):
    """Wavy rising wisps, continuous and fading as they climb; frame 0 equals frame FRAMES so the loop is seamless."""
    for i in range(n):
        ph = (k / FRAMES + i / n) % 1
        for j in range(h):
            t = j / h
            wx = x + (i - (n - 1) / 2) * spread + math.sin((t * 1.6 + ph * 2) * math.pi) * 2.4
            a = 1 - t
            col = mix((232, 226, 218), (178, 170, 162), t)
            if a > .15 and not (t > .55 and (j + i) % 2): g.put(wx, y - j, col); g.put(wx + 1, y - j, col)

def mug(k):
    g = G()
    body = lambda x, y: y < 52 or ((x - 31) ** 2 / 17 ** 2 + (y - 52) ** 2 / 9 ** 2 <= 1)
    g.shaded(14, 26, 48, 52, TERRA, body)
    g.ell(31, 26, 17, 5, mix(TERRA, (255, 236, 210), .35))
    g.ell(31, 26, 14, 3.6, COF); g.ell(28, 25, 6, 1.4, COF2)
    for yy in range(26, 51):  # handle: a thick ring on the right
        for xx in range(46, 62):
            d = math.hypot(xx - 47, (yy - 38) * .85)
            if 7.5 <= d <= 11.5 and xx >= 47: g.put(xx, yy, lighter(TERRA, .15) if d < 9 else darker(TERRA, .12))
    g.rect(24, 36, 40, 38, CREAM); g.rect(24, 40, 40, 40, CREAM)  # stripe
    g.outline(); steam(g, 31, 20, k); return g

def espresso(k):
    g = G()
    g.ell(32, 54, 26, 6, lighter(STEEL, .3)); g.ell(32, 53, 22, 4, STEEL)
    cup = lambda x, y: y < 46 or ((x - 32) ** 2 / 15 ** 2 + (y - 46) ** 2 / 9 ** 2 <= 1)
    g.shaded(17, 34, 47, 52, CREAM, cup)
    g.ell(32, 34, 15, 4.5, lighter(CREAM, .5)); g.ell(32, 34, 12.5, 3, COF2); g.ell(32, 34, 8, 1.6, COF)
    g.ell(30, 34, 3, .8, mix(COF2, FOAM, .5))
    for a in range(-80, 90, 8):
        r = a * math.pi / 180
        for t in (0, 1, 2): g.put(48 + math.cos(r) * (5 + t), 42 + math.sin(r) * (6 + t), CREAM if t else lighter(CREAM, .4))
    g.outline(); steam(g, 32, 28, k, n=2, spread=9, h=18); return g

def moka(k):
    g = G(); AL = (176, 180, 190)
    def lower(x, y): return abs(x - 32) <= 8 + (y - 34) * .35
    g.shaded(18, 34, 46, 56, AL, lower)
    def upper(x, y): return abs(x - 32) <= 7 + (36 - y) * .1
    g.shaded(24, 14, 40, 34, AL, lambda x, y: abs(x - 32) <= 6 + (y - 14) * .45)
    g.rect(20, 33, 44, 35, darker(AL, .35))
    g.shaded(25, 8, 39, 14, darker(AL, .15)); g.ell(32, 6, 3, 3, (60, 36, 24)); g.ell(31, 5, 1, 1, (120, 90, 70))
    g.rect(40, 12, 44, 13, darker(AL, .1)); g.put(45, 12, darker(AL, .3))  # spout
    for y in range(16, 52): g.put(48 + (4 if y in (16, 17, 50, 51) else 5), y, (60, 36, 24)); g.put(49 + (4 if y in (16, 17, 50, 51) else 5), y, (60, 36, 24))
    g.rect(47, 16, 53, 17, (60, 36, 24)); g.rect(47, 50, 53, 51, (60, 36, 24))
    for y in range(40, 52, 4): g.rect(25, y, 26, y + 1, lighter(AL, .6))  # shine
    g.outline(); steam(g, 43, 8, k, n=2, spread=6, h=12); return g

def beans(k):
    g = G()
    def bean(cx, cy, ang, sc=1):
        c, s_ = math.cos(ang), math.sin(ang)
        for y in range(-14, 15):
            for x in range(-14, 15):
                u, v = (x * c + y * s_) / (10 * sc), (-x * s_ + y * c) / (7 * sc)
                if u * u + v * v <= 1:
                    t = (v + 1) / 2
                    col = lighter(COF2, .25) if t < .22 else COF2 if t < .55 else COF if t < .85 else darker(COF, .3)
                    if abs(v) < .13 and abs(u) < .85: col = darker(COF, .55)  # centre crease
                    g.put(cx + x, cy + y, col)
    for i, (bx, by, a0) in enumerate(((20, 40, .5), (42, 38, -.4), (31, 22, .1))):
        ph = (k / FRAMES + i / 3) % 1
        hop = abs(math.sin(ph * math.pi)) * 7
        bean(bx, by - hop, a0 + math.sin(ph * 2 * math.pi) * .35)
    g.ell(31, 55, 22, 3, (190, 160, 120)); g.outline(); return g

def latte(k):
    g = G()
    g.ell(32, 55, 28, 6, lighter(STEEL, .3)); g.ell(32, 54, 24, 4, STEEL)
    bowl = lambda x, y: y < 36 or ((x - 32) ** 2 / 22 ** 2 + (y - 36) ** 2 / 16 ** 2 <= 1)
    g.shaded(10, 24, 54, 52, CREAM, bowl)
    g.ell(32, 24, 22, 6, lighter(CREAM, .5)); g.ell(32, 24, 19, 4.4, mix(COF2, FOAM, .55))
    heart = ('.XX...XX.', 'XXXX.XXXX', 'XXXXXXXXX', 'XXXXXXXXX', '.XXXXXXX.', '..XXXXX..', '...XXX...', '....X....')
    lift = round(math.sin(k / FRAMES * 2 * math.pi))  # the heart floats a pixel up and down
    for r, row in enumerate(heart):
        for c, ch in enumerate(row):
            if ch == 'X':
                for dx in range(2):
                    for dy in range(2): g.put(23 + c * 2 + dx, 19 + r * 1.2 + dy + lift, mix(COF, COF2, .25))
    for a in range(-70, 80, 8):
        r = a * math.pi / 180
        for t in (0, 1, 2): g.put(55 + math.cos(r) * (5 + t), 38 + math.sin(r) * (7 + t), CREAM if t else lighter(CREAM, .4))
    g.outline(); steam(g, 32, 18, k, n=2, spread=12, h=12); return g

def iced(k):
    g = G()
    tall = lambda x, y: abs(x - 32) <= 12 - (y - 12) * .06
    g.shaded(19, 12, 45, 56, GLASS, lambda x, y: tall(x, y) and True)
    for y in range(14, 56):  # layers: milk on top fading into coffee
        for x in range(22, 43):
            if not tall(x, y) or abs(x - 32) > 10 - (y - 12) * .05: continue
            t = (y - 18) / 36
            if y < 18: continue
            c = mix(FOAM, COF2, min(1, t * 1.6)) if t < .55 else mix(COF2, COF, (t - .55) * 1.4)
            g.put(x, y, c)
    for i, (cx, cy) in enumerate(((27, 24), (36, 30), (30, 38))):  # ice cubes bob
        o = math.sin((k / FRAMES + i / 3) * 2 * math.pi) * 1.6
        g.rect(cx - 4, int(cy + o) - 4, cx + 3, int(cy + o) + 3, (222, 240, 246)); g.rect(cx - 4, int(cy + o) - 4, cx - 2, int(cy + o) - 3, (255, 255, 255))
        g.rect(cx + 2, int(cy + o) - 1, cx + 3, int(cy + o) + 3, (170, 204, 214))
    g.line(36, 2, 41, 30, (232, 80, 70), 2); g.line(37, 2, 42, 30, (250, 130, 120))
    for i in range(3):  # condensation drips slide down the glass
        ph = (k / FRAMES + i / 3) % 1; g.put(20 + i * 9 % 24 + (1 if i else 0), 22 + ph * 26, (230, 246, 250))
    g.line(21, 14, 21, 52, (255, 255, 255)); g.outline(); return g

def press(k):
    g = G(); FR = (60, 56, 60)
    g.shaded(18, 22, 46, 56, GLASS, lambda x, y: True)
    for y in range(30, 56):
        for x in range(21, 44): g.put(x, y, COF if y > 36 else COF2)
    g.rect(21, 28, 43, 29, FOAM)
    g.rect(16, 52, 48, 58, FR); g.rect(16, 18, 48, 22, FR)
    g.rect(16, 18, 18, 58, FR); g.rect(46, 18, 48, 58, FR)
    for x, y in ((14, 24), (49, 24)): g.rect(x, y, x + 1, y + 28, FR)
    g.rect(48, 26, 55, 28, FR); g.rect(53, 26, 55, 44, FR); g.rect(48, 42, 55, 44, FR)  # handle
    lift = (math.sin(k / FRAMES * 2 * math.pi) * .5 + .5) * 8   # plunger rises and presses
    py = 24 + lift
    g.rect(31, 4, 33, int(py), STEEL); g.ell(32, 3, 6, 3, FR); g.ell(32, 2, 3, 1, lighter(FR, .4))
    g.rect(22, int(py) + 4, 42, int(py) + 5, STEEL); g.rect(22, int(py) + 6, 42, int(py) + 6, darker(STEEL, .3))
    g.line(23, 24, 23, 54, (255, 255, 255)); g.outline(); return g

def pourover(k):
    g = G()
    pot = lambda x, y: abs(x - 32) <= 14 - max(0, y - 52) * .6
    g.shaded(17, 38, 47, 60, GLASS, pot); g.rect(17, 36, 47, 38, STEEL)
    lvl = 56 - (k / FRAMES) * 10  # the carafe fills, then drops back to restart the loop smoothly
    lvl = 56 - 10 * (math.sin(k / FRAMES * math.pi))
    for y in range(int(lvl), 60):
        for x in range(19, 46):
            if pot(x, y) and abs(x - 32) <= 12 - max(0, y - 52) * .6: g.put(x, y, COF)
    for y in range(10, 33):  # cone dripper
        w = 22 - (y - 10) * .65
        for x in range(int(32 - w), int(32 + w) + 1): g.put(x, y, mix(TERRA, (255, 236, 210), .1) if abs(x - 32) > w - 2 else CREAM)
    g.rect(14, 8, 50, 10, TERRA); g.rect(27, 33, 37, 36, TERRA)
    g.ell(32, 14, 15, 3, COF2)
    ph = (k / FRAMES) % 1
    for i in range(2):
        y = 36 + ((ph + i / 2) % 1) * 18
        g.rect(31, int(y), 32, int(y) + 2, (120, 70, 40))
    g.line(18, 40, 18, 56, (255, 255, 255)); g.outline(); return g

def bag(k):
    g = G(); PAP = (214, 170, 120)
    sway = round(math.sin(k / FRAMES * 2 * math.pi) * 1.2)
    for y in range(10, 58):
        x0, x1 = 14 + (sway if y < 20 else 0) * 0, 50
        g.shaded(x0, y, x1, y, PAP)
    g.shaded(14, 10, 50, 58, PAP)
    g.rect(14, 8, 50, 14, darker(PAP, .25)); g.rect(14, 12, 50, 13, darker(PAP, .45))
    for x in range(16, 50, 3): g.put(x, 9, darker(PAP, .5))
    g.rect(20, 22, 44, 48, CREAM)  # label
    for sx, sy, a in ((32, 35, .6),):
        c, s_ = math.cos(a), math.sin(a)
        for y in range(-10, 11):
            for x in range(-10, 11):
                u, v = (x * c + y * s_) / 9, (-x * s_ + y * c) / 6
                if u * u + v * v <= 1: g.put(sx + x, sy + y, COF if abs(v) > .12 else darker(COF, .5))
    g.rect(24, 42, 40, 43, COF2); g.rect(26, 45, 38, 45, COF2)
    for i, (x, y) in enumerate(((12, 18), (52, 28), (46, 8))):  # sparkles twinkle
        ph = (k / FRAMES + i / 3) % 1; r = int(abs(math.sin(ph * math.pi)) * 3)
        if r: g.line(x - r, y, x + r, y, (255, 240, 180)); g.line(x, y - r, x, y + r, (255, 240, 180))
    g.outline(); return g

ITEMS = (('mug', mug), ('espresso', espresso), ('moka-pot', moka), ('beans', beans), ('latte', latte),
         ('iced-coffee', iced), ('french-press', press), ('pour-over', pourover), ('coffee-bag', bag))

def ppm(g, path, bg=(255, 0, 255)):
    with open(path, 'wb') as f:
        f.write(f'P6 {N} {N} 255\n'.encode()); f.write(bytes(v for r in g.p for c in r for v in (c or bg)))

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name, fn in ITEMS:
        with tempfile.TemporaryDirectory() as d:
            files = []
            for k in range(FRAMES):
                p = os.path.join(d, f'{k:02d}.ppm'); ppm(fn(k), p); files.append(p)
            subprocess.run(['magick', '-delay', '9', '-loop', '0', *files, '-filter', 'point', '-resize', f'{N * SCALE}x{N * SCALE}',
                            '-transparent', 'rgb(255,0,255)', '-layers', 'OptimizePlus', os.path.join(out, f'{name}.gif')], check=True)
        print(name)
