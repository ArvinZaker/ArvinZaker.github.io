"""Draws the small animated food sprites used on the Cooking cards (own artwork).
Run: python3 make_gifs.py   (needs ImageMagick `magick`). Output: one 64x64 GIF per dish."""
import subprocess, tempfile, os
from pathlib import Path

KEY = (255, 0, 255)  # becomes transparent
OUT = Path(__file__).parent
BASE = {"o": (62, 38, 22), "s": (246, 234, 214)}  # outline, steam

SPR = {
 "bowl": ["................", "................", "................", "................", "................",
          "....ffffffff....", "...ffffffffff...", "..oooooooooooo..", "..obbbbbbbbbbo..",
          "..obbbbbbbbbbo..", "...obbbbbbbbo...", "...obbbbbbbbo...", "....obbbbbbo....",
          "....oooooooo....", "................", "................"],
 "pot":  ["................", "................", "................", "................", "................",
          "................", "...oooooooooo...", "...offffffffo...", "..oooooooooooo..", "oo.obbbbbbbbo.oo",
          "o..obbbbbbbbo..o", "...obbbbbbbbo...", "...obbbbbbbbo...", "....oooooooo....",
          "................", "................"],
 "cake": ["................", "................", "................", "................", "................",
          "................", "..oooooooooooo..", ".offffffffffffo.", ".oaabbaabbaabbo.", ".obbbbbbbbbbbbo.",
          ".offffffffffffo.", ".obbbbaabbbbbbo.", ".obbbbbbbbbbbbo.", "..oooooooooooo..",
          "................", "................"],
 "salad": ["................", "................", "................", "................", "................",
          "...g.rg.gg.r....", "..ggrggggrggg...", ".gggggrgggggrg..", "..oooooooooooo..", "..obbbbbbbbbbo..",
          "...obbbbbbbbo...", "...obbbbbbbbo...", "....obbbbbbo....", "....oooooooo....",
          "................", "................"],
 "pepper": ["................", "................", "......g.........", ".....gg.........", "....gggg........",
          "...gggggggg.....", "..ggGgggggggg...", "..gGgggggggggg..", "..gGggggggggggg.", "..gGggggggggggg.",
          "..gggggggggggg..", "...ggggggggggg..", "....ggggggggg...", ".....ggggggg....",
          "................", "................"],
}
# steam wiggle per frame: list of (x, y)
STEAM = [[(6, 3), (7, 2), (9, 4), (10, 3)], [(7, 3), (6, 2), (10, 4), (9, 3)], [(6, 4), (7, 3), (9, 3), (10, 2)]]
SPRITE_STEAM = {"bowl", "pot", "cake", "salad"}

DISHES = {  # file: (sprite, fill, body)
 "carbonara": ("bowl", (240, 214, 140), (246, 234, 214)),
 "bechamel": ("pot", (246, 232, 196), (150, 150, 150)),
 "apple-cake": ("cake", (250, 244, 232), (214, 168, 106), (200, 70, 60)),
 "chicken-salad": ("salad", None, (246, 234, 214)),
 "dolmeh": ("pepper", None, None),
 "gheime": ("pot", (200, 110, 50), (150, 150, 150)),
 "kateh": ("bowl", (250, 246, 236), (246, 234, 214)),
 "macarooni": ("bowl", (170, 70, 40), (246, 234, 214)),
 "meatballs": ("pot", (120, 70, 40), (150, 150, 150)),
 "mushroom-soup": ("bowl", (210, 180, 140), (246, 234, 214)),
 "rice-pudding": ("bowl", (244, 220, 214), (246, 234, 214)),
 "shevid-polo": ("bowl", (190, 220, 150), (246, 234, 214)),
 "tahdig": ("bowl", (222, 170, 60), (246, 234, 214)),
}

def frame(name, k):
    spr, fill, body, *rest = DISHES[name]
    pal = dict(BASE); pal["f"] = fill; pal["b"] = body
    pal["a"] = rest[0] if rest else (200, 70, 60)
    pal["g"] = (96, 150, 70); pal["G"] = (140, 190, 110); pal["r"] = (200, 70, 60)
    px = [[KEY] * 16 for _ in range(16)]
    for y, row in enumerate(SPR[spr]):
        for x, c in enumerate(row):
            if c != "." and pal.get(c): px[y][x] = pal[c]
    if spr in SPRITE_STEAM:
        for x, y in STEAM[k]: px[y][x] = BASE["s"]
    return b"P6 16 16 255\n" + bytes(v for r in px for p in r for v in p)

for name in DISHES:
    with tempfile.TemporaryDirectory() as d:
        files = []
        for k in range(3):
            f = os.path.join(d, f"{k}.ppm"); open(f, "wb").write(frame(name, k)); files.append(f)
        subprocess.run(["magick", "-delay", "35", "-dispose", "background", *files, "-transparent", "rgb(255,0,255)",
                        "-filter", "point", "-resize", "400%", "-loop", "0", str(OUT / f"{name}.gif")], check=True)
print(sorted(p.name for p in OUT.glob("*.gif")))
