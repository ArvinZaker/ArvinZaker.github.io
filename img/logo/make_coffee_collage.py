"""Draws the 3x3 pixel coffee collage used as the logo (own artwork).
Run: python3 make_coffee_collage.py (needs ImageMagick `magick`). Output: coffee-collage.png (600x600)."""
import subprocess, tempfile, os
from pathlib import Path
OUT = Path(__file__).parent
PAL = {"o": (62, 38, 22), "c": (246, 234, 214), "k": (110, 66, 40), "f": (236, 214, 176), "s": (255, 250, 240),
       "r": (192, 57, 43), "g": (190, 220, 232), "i": (255, 255, 255), "d": (46, 30, 20), "m": (150, 150, 160),
       "y": (222, 170, 60), "h": (250, 236, 210), "b": (86, 52, 30), "e": (166, 110, 70), "w": (255, 255, 255), "a": (120, 80, 50)}
SP = {
"espresso": ["................", "................", "....s..s........", "...s..s.........", "................", "..oooooooo......", "..occccccco.oo..", "..ockkkkkco.o.o.", "..ockkkkkco.o.o.", "..occccccco.oo..", "...occccco......", "....oooo........", ".oooooooooooo...", ".occccccccccco..", "..oooooooooo....", "................"],
"latte":    ["................", "....s..s........", "...s..s.........", "................", "..oooooooooo....", "..okkkkkkkko.oo.", "..okkhkkhkko.o.o", "..okhhkhhkko.o.o", "..okkhhhhkko.o.o", "..okkkhhkkko.oo.", "..occccccccco...", "..occccccccco...", "...occccccco....", "....ooooooo.....", "................", "................"],
"iced":     ["........rr......", "........rr......", "........rr......", ".oooooooooo.....", ".oggggggggo.....", ".ogiggiggio.....", ".okkkkkkkko.....", ".okikkkikko.....", ".okkkkkkkko.....", "..okkikkkko.....", "..okkkkkko......", "..okkkkkko......", "...oooooo.......", "................", "................", "................"],
"takeaway": ["................", "...oooooooooo...", "...odddddddddo..", "...oooooooooooo.", "....occcccccco..", "....occcccccco..", "....orrrrrrrro..", "....orrwwrrrro..", "....orrrrrrrro..", "....occcccccco..", ".....occcccco...", ".....occcccco...", "......oooooo....", "................", "................", "................"],
"beans":    ["................", "..oooo..........", ".obbbbo...oooo..", ".obebbbo.obbbbo.", ".obbebbo.obebbo.", ".obbbebo.obbebo.", "..obbbo..obbbbo.", "...ooo....oooo..", "......oooo......", ".....obbbbo.....", ".....obebbbo....", ".....obbebbo....", ".....obbbbo.....", "......oooo......", "................", "................"],
"moka":     ["................", ".....oooo.......", "....oddddo......", "...oomoomoo.....", "....ommmmo..oo..", ".....ommo..o.o..", "....ommmmo.o.o..", "....ommmmo.oo...", "...ommmmmmo.....", "...ommmmmmo.....", "..oommmmmmoo....", "..oommmmmmoo....", "...oooooooo.....", "................", "................", "................"],
"press":    ["......oo........", "......oo........", "...oooddoooo....", "...oggggggggo.oo", "...ogkkkkkkgo.o.", "...ogkkkkkkgo.o.", "...ogkkkkkkgoo..", "...ogkkkkkkgo...", "...ogkkkkkkgo...", "...oooooooooo...", "..odddddddddd...", "..oooooooooooo..", "................", "................", "................", "................"],
"cezve":    ["................", "....oooooo......", "....oyyyyo......", ".....oyyo.......", "....oyyyyo...ooo", "...oyyyyyyo.oo..", "...oyyyyyyoooo..", "...oyyyyyyo.....", "...oyyyyyyo.....", "....oooooo......", "................", "................", "................", "................", "................", "................"],
"cappuccino": ["................", "....oooooooo....", "..ooccccccccoo..", ".occcooooooccco.", ".occoffffffocco.", ".occoffhhffocco.", ".occoffhhffocco.", ".occoffffffocco.", ".occcooooooccco.", "..ooccccccccoo..", "....oooooooo....", "................", "................", "................", "................", "................"],
}
ORDER = ["espresso", "latte", "iced", "takeaway", "cappuccino", "moka", "press", "cezve", "beans"]
BG = [(201, 160, 116), (246, 234, 214)]; LINE = (62, 38, 22)
N = 16 * 3 + 4
g = [[LINE] * N for _ in range(N)]
for t, name in enumerate(ORDER):
    tx, ty = 1 + (t % 3) * 17, 1 + (t // 3) * 17
    bg = BG[(t % 3 + t // 3) % 2]
    for y in range(16):
        for x in range(16):
            c = SP[name][y][x]
            g[ty + y][tx + x] = PAL[c] if c != "." and not (c == "s" and bg == BG[1]) else bg
with tempfile.TemporaryDirectory() as d:
    f = os.path.join(d, "c.ppm"); open(f, "wb").write(f"P6 {N} {N} 255\n".encode() + bytes(v for r in g for p in r for v in p))
    subprocess.run(["magick", f, "-filter", "point", "-resize", "1200%", str(OUT / "coffee-collage.png")], check=True)
print("ok")
