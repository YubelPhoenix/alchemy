"""The pictures of Nereth's places on its map: Golden Sun's own world map icons (The Lost Age's, games/tla), altered for a world without a sun
(the author, 23 December 2026: use the originals and alter them). Moonlight on the walls, dusk on the green, purple water, lamps in the
windows, and what each place needs besides. Held to the icons' own colours (spr_267). Usage: nereth_icons.py [--png F] [--write]"""
import argparse, colorsys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; S = ROOT/'games/tbs/src/graphics/sprite'; T = ROOT/'games/tla/src/graphics/sprite'
LAMP, GLOW = (248, 224, 96), (248, 152, 40)
def ramp(l, *stops): return np.array([np.interp(l, [k for k, _ in stops], [c[i] for _, c in stops]) for i in range(3)])
GREEN = ((0, (10, 22, 32)), (90, (26, 62, 66)), (170, (56, 104, 96)), (255, (104, 156, 140))); WATER = ((0, (30, 18, 62)), (120, (74, 48, 128)), (255, (142, 112, 200)))
VIOLET = ((0, (16, 10, 32)), (110, (70, 44, 116)), (190, (116, 82, 172)), (255, (184, 150, 226))); STONE = ((0, (14, 12, 28)), (110, (70, 66, 98)), (190, (116, 112, 148)), (255, (172, 168, 204)))
def moon(c, keep=.5, dim=.8, blue=WATER, all_=None):
    """one colour by moonlight: how much of its own hue it keeps, how bright it stays"""
    c = np.asarray(c, float); l = c @ [.3, .59, .11]; h, s, v = colorsys.rgb_to_hsv(*(c/255)); h *= 360
    if all_: return ramp(l, *all_)
    if s > .3 and 66 <= h <= 172: return ramp(l, *GREEN)
    if s > .45 and 172 < h < 235 and blue: return ramp(l, *blue)
    cold = np.array([.93, .92, 1.12])*l; return (cold*(1-keep)+c*keep)*dim
def eldermere(p): p.lamps((10, 12), (10, 13), (22, 24), (22, 25), (21, 24))
def port_veylan(p): p.lamps((9, 10), (8, 10), (10, 10), (9, 11), (21, 13), (24, 13)); p.put([(9, 9)], LAMP)
def caer_vareth(p):
    for y, x in np.argwhere(p.on):                                                                # its domes are blue
        r, g, b = p.src[y, x]
        if r > 150 and b < 40 and g < 190 and y < 20: p.out[y, x] = ramp(.3*r+.59*g+.11*b, (70, (30, 30, 82)), (140, (62, 66, 140)), (200, (118, 122, 190)))
    p.lamps((16, 12), (15, 12), (9, 20), (13, 20), (25, 19))
def dunrath(p):
    for y, x in np.argwhere(p.on):                                                                # the citadel's red cloth where the ivy hung
        r, g, b = p.src[y, x]
        if 11 <= x <= 18 and 7 <= y <= 14: p.out[y, x] = ramp(.3*r+.59*g if x not in (11, 18) else 60, (60, (52, 8, 26)), (200, (126, 20, 46)))
    p.lamps((9, 13), (20, 13), (9, 14), (20, 14))
def sepulcher(p):
    for x in (9, 10, 22, 23): p.put([(x, y) for y in range(16, 29)], (196, 192, 224) if x in (9, 22) else (108, 104, 140))
    p.put([(x, 14) for x in range(8, 25)], (216, 212, 240)); p.put([(x, 15) for x in range(8, 25)], (124, 120, 156)); p.put([(x, 13) for x in range(11, 22)], (176, 172, 206)); p.put([(x, 12) for x in range(14, 19)], (150, 146, 180)); p.lamps((6, 21), (26, 21))
def harbour_mercy(p):
    white = (240, 238, 250); p.put([(19, y) for y in range(10, 16)]+[(20, y) for y in range(10, 16)]+[(x, y) for x in range(17, 23) for y in (12, 13)], white); p.lamps((14, 20), (20, 21), (20, 22))
def way_up(p):
    for cx, top, h in ((5, 11, 8), (9, 4, 7), (16, 0, 6), (23, 4, 7), (27, 11, 8)):
        for k in range(h):
            w = 0 if k < 2 else 1; p.put([(cx, top+k)], (232, 204, 255)); p.put([(cx+w, top+k)], (112, 60, 184)) if w else None; p.put([(cx-w, top+k)], (176, 124, 244)) if w else None
    p.put([(x, 27) for x in range(12, 22)], (150, 104, 216)); p.put([(x, 25) for x in range(13, 21)], (104, 68, 168)); p.put([(x, 23) for x in range(14, 20)], (66, 42, 116))
def hollow_crown(p): p.lamps((5, 14), (25, 14)); p.put([(15, 14), (16, 14), (15, 15), (16, 15)], (150, 24, 52))
def bleakwatch(p): p.lamps((12, 13), (13, 13), (19, 12), (19, 13))
def mirehaven(p):
    for y in range(26, 32):                                                                      # the sea under its legs
        for x in range(1, 31):
            if (y, x) in EDGE: continue
            if not p.on[y, x] or y > 28: p.put([(x, y)], ramp(70+46*((x+2*y) % 5 == 0)+70*(y == 26 and x % 3 == 0), *WATER))
    p.lamps((13, 18), (14, 18))
def deep_berth(p):
    for y, x in np.argwhere(p.on):                                                                # the pool under its cliff goes black toward the middle: the hole
        r, g, b = p.src[y, x]
        if b > 120 and b > r+30 and b > g: p.out[y, x] = np.array(ramp(.3*r+.59*g+.11*b, *WATER))*(.35 if 13 <= x <= 25 and 17 <= y <= 24 else 1)
    p.lamps((9, 17), (10, 17), (9, 20), (27, 20), (6, 25), (20, 28))
def shoal(p):
    for y, x in np.argwhere(p.on):                                                                # its orange sand goes the dun of the flats
        r, g, b = p.src[y, x]; l = .3*r+.59*g+.11*b
        if r > b+34 and r >= g: p.exact[y, x] = (tuple(ramp(l, (60, (56, 48, 40)), (150, (88, 80, 56)), (230, (120, 112, 64)))) if r-b > 88 else tuple(ramp(l, (100, (80, 80, 96)), (190, (160, 156, 164)), (240, (190, 186, 190)))))
    p.lamps((9, 9), (10, 9), (22, 12), (13, 19), (23, 20), (24, 20))
def sign(p): pass
def lockworks(p): p.lamps((8, 9), (23, 9), (11, 20), (20, 20))
def last_quays(p):
    for y, x in np.argwhere(p.on):                                                                # driftwood roofs where they were blue, and the falls behind them
        r, g, b = p.src[y, x]; l = .3*r+.59*g+.11*b
        if b > r+30 and x < 20: p.out[y, x] = ramp(l, (0, (20, 20, 32)), (120, (74, 84, 100)), (255, (150, 160, 170)))
    p.lamps((8, 22), (14, 22), (4, 27))
def undertow_drain(p):
    for y, x in np.argwhere(p.on):                                                                # its foot stands in what it cannot let out
        if y >= 26: p.out[y, x] = ramp(.3*p.src[y, x][0]+.59*p.src[y, x][1]+40*((x+2*y) % 5 == 0), *WATER)
    p.put([(x, y) for y in range(19, 28) for x in range(11, 21) if (x-15.5)**2+(y-23.5)**2*(.9 if y < 24 else .3) < 19], (10, 8, 20))                    # the mouth of the drain, and the bars across it
    p.put([(x, y) for y in range(20, 27) for x in (13, 16, 18)], (70, 110, 96)); p.lamps((9, 20), (22, 20))
def high_roost(p):
    im = Image.open(T/'spr_481.png').crop((0, 0, 32, 32)); a = np.array(im.convert('RGB')).astype(float); on = np.array(im) > 0      # two huts of the Lost Age's own village, in old straw, on a bare rock
    for (x0, y0, x1, y1), X, Y in (((12, 1, 22, 13), 11, 0), ((2, 10, 12, 23), 3, 12), ((21, 7, 31, 19), 19, 15)):
        for y in range(y0, y1):
            for x in range(x0, x1):
                r, g, b = a[y, x]; l = .3*r+.59*g+.11*b
                if on[y, x] and not (g > r*1.05 or b > r): p.put([(X+x-x0, Y+y-y0)], ramp(l, (20, (20, 16, 24)), (110, (92, 74, 48)), (190, (172, 146, 92))))
    p.lamps((13, 9), (24, 25))
def reedhaven(p):
    for y, x in np.argwhere(p.on):                                                                # its yellow domes are tents of pale canvas, its fields sand
        r, g, b = p.src[y, x]; l = .3*r+.59*g+.11*b
        if y < 18 and r > b+40 and r > g-10: p.out[y, x] = ramp(l, (60, (56, 52, 60)), (150, (120, 114, 118)), (240, (196, 188, 184)))
        elif y >= 18: p.out[y, x] = ramp(l, (40, (48, 44, 44)), (150, (104, 94, 78)), (240, (146, 134, 110))) if y < 27 else ramp(l, *WATER)
    p.lamps((8, 14), (21, 14), (15, 21))
def grotto(p):
    for y in range(5, 29):                                                                        # a cave, and the water that comes down across it
        for x in range(12 - (y > 24), 19 + (y > 24)):
            if p.on[y, x] or y > 24: p.put([(x, y)], ((74, 60, 140), (112, 96, 190), (164, 152, 226), (214, 210, 244))[(x*7+y//3*5+(x*y) % 3) % 4 if y < 25 else 3-(x+y) % 2])
    p.put([(x, y) for y in range(28, 31) for x in range(6, 26) if (x-15.5)**2/100+(y-28)**2/9 < 1], (44, 34, 104))
def duskwatch(p):
    for y, x in np.argwhere(p.on):                                                                # marble round a light, and snow where the light stops
        r, g, b = p.src[y, x]; l = .3*r+.59*g+.11*b; d = np.hypot(x-15.5, (y-17)*1.2)
        p.out[y, x] = ramp(l, (30, (60, 32, 44)), (140, (168, 132, 96)), (240, (248, 224, 168))) if d < 11 else ramp(l, (30, (40, 44, 88)), (140, (112, 124, 184)), (240, (208, 220, 248)))
    p.lamps((15, 20), (12, 17), (19, 17), (15, 13), (16, 20))
def solace(p):
    for y, x in np.argwhere(p.on):                                                                # round huts in the snow; the fir is a violet one, and no window is lit
        r, g, b = p.src[y, x]; l = .3*r+.59*g+.11*b
        if g > b+8 and g > r: p.out[y, x] = ramp(l, *VIOLET)
        elif r > b+30: p.out[y, x] = ramp(l, *STONE)
def canyon(p):
    p.put([(x, y) for y in range(12, 30) for x in range(13, 19) if abs(x-15.6-np.sin(y*.7)) < 1.6+(y-12)*.05], (14, 10, 32))                     # split down the middle, with a rope over it
    p.put([(x, 17+(x in (13, 14, 15, 16, 17))) for x in range(10, 21)], (208, 176, 120))
def cathedral(p): p.lamps((15, 14), (16, 14), (15, 15), (16, 15), (15, 16), (16, 16), (8, 17), (23, 17))                                 # the light in its middle
def foundry(p): p.lamps((15, 18), (16, 18), (15, 19), (16, 19), (10, 20), (21, 20))                                          # the works, through the door
def cinderpost(p):
    glass = ((20, (10, 6, 22)), (110, (52, 38, 76)), (190, (112, 88, 148)), (250, (188, 164, 216)))                                  # a burnt-out mountain of black glass, its fire showing over the rim
    for y, x in np.argwhere(p.on): r, g, b = p.src[y, x]; p.out[y, x] = ramp(.3*r+.59*g+.11*b, *glass) if r > g or y < 24 else ramp(.3*r+.59*g+.11*b, (40, (22, 16, 32)), (200, (84, 70, 100)))
    rim = min(y for y, x in np.argwhere(p.on)); p.put([(x, y) for y in range(rim+2, rim+6) for x in range(8, 24) if ((x-15.5)/7.6)**2+((y-rim-3.5)/2.2)**2 < 1], (232, 88, 24)); p.put([(x, rim+3) for x in range(11, 21)], (255, 176, 56)); p.put([(12, y) for y in range(rim+6, rim+11)] + [(13, y) for y in range(rim+9, rim+14)], (232, 88, 24)); p.lamps((18, 26), (22, 25))
def infirmary(p):
    p.put([(x, y) for y in range(17, 23) for x in (14, 15, 16)], (22, 18, 34)); p.put([(x, 19) for x in range(12, 19)], (150, 96, 60)); p.put([(x, 20) for x in range(12, 19)], (92, 54, 44)); p.lamps((9, 11))   # its door, and the bar across it
def threshold(p):
    for y, x in np.argwhere(p.on):                                                                # two stumps on a green: stones in the sea
        r, g, b = p.src[y, x]; l = .3*r+.59*g+.11*b
        p.out[y, x] = ramp(l, *WATER) if g > r+6 or y > 25 else ramp(l*.92, *STONE)
    p.lamps((17, 25), (17, 26))
EDGE = {(y, x) for y in range(26, 32) for x in list(range(0, 2+(y-26)*(y-26)//3))+list(range(30-(y-26)*(y-26)//3, 32))}
#            sprite number, the original (Lost Age), its light, what is done to it
ICONS = {'PORT_VEYLAN': (0x11a, 453, dict(keep=.45), port_veylan), 'ELDERMERE': (0x130, 480, dict(keep=.6), eldermere), 'CAER_VARETH': (0x132, 481, dict(keep=.3), caer_vareth), 'DUNRATH': (0x133, 455, dict(keep=.35, dim=.74), dunrath),
         'SEPULCHER': (0x134, 444, dict(all_=STONE), sepulcher), 'HARBOUR_MERCY': (0x135, 458, dict(keep=.55), harbour_mercy), 'WAY_UP': (0x136, 444, dict(all_=VIOLET), way_up), 'HOLLOW_CROWN': (0x63, 456, dict(all_=STONE), hollow_crown), 'BLEAKWATCH': (0x137, 486, dict(keep=.1, dim=.86), bleakwatch),
         'MIREHAVEN': (0x138, 474, dict(keep=.5, dim=.86), mirehaven),
         'THRESHOLD': (0x139, 440, dict(), threshold), 'DEEP_BERTH': (0x13a, 468, dict(keep=.45), deep_berth),
         'SHOAL_MARKET': (0x13b, 482, dict(keep=.5), shoal), 'LOCKWORKS': (0x13f, 454, dict(keep=.35, dim=.78), lockworks), 'LAST_QUAYS': (0x2aa, 443, dict(keep=.35), last_quays), 'UNDERTOW_DRAIN': (0x2ab, 448, dict(all_=STONE), undertow_drain), 'INFIRMARY': (0x2b1, 439, dict(keep=.3, dim=.72), infirmary), 'HIGH_ROOST': (0x2bb, 476, dict(keep=.12, dim=.62), high_roost), 'REEDHAVEN': (0x2cc, 484, dict(keep=.35, dim=.8), reedhaven), 'CASCADE_GROTTO': (0x2d0, 444, dict(all_=STONE), grotto),
         'DUSKWATCH': (0x2dc, 481, dict(keep=.5), duskwatch),
         'SOLACE': (0x2dd, 459, dict(keep=.7, dim=.9, blue=None), solace),
         'CANYON': (0x2e0, 447, dict(all_=VIOLET), canyon),
         'CATHEDRAL': (0x2e2, 456, dict(keep=.3, dim=.8), cathedral),
         'FOUNDRY': (0x2e3, 454, dict(keep=.25, dim=.62), foundry),
         'CINDERPOST': (0x320, 465, dict(keep=.3), cinderpost),
         'ALDERWATCH_SIGN': (0x13c, 450, dict(keep=.75, dim=.72), sign)}
class Icon:
    def __init__(s, n, light):
        im = Image.open(T/f'spr_{n:03d}.png').crop((0, 0, 32, 32)); a = np.array(im); s.on = a > 0; s.src = np.array(im.convert('RGB')).astype(int); s.out = np.zeros((32, 32, 3))
        for y, x in np.argwhere(s.on): s.out[y, x] = moon(s.src[y, x], **light)
        s.exact = {}
    def put(s, pts, c):
        for x, y in pts: s.out[y, x] = c; s.on[y, x] = True
    def lamps(s, *pts):
        for i, (x, y) in enumerate(pts): s.exact[y, x] = LAMP if i % 2 == 0 else GLOW; s.on[y, x] = True
    def done(s, pal):
        P = np.array(pal[:672]).reshape(-1, 3).astype(float); split = lambda c: (c @ np.array([.3, .59, .11]), c-(c @ np.array([.3, .59, .11]))[..., None]); PL, PC = split(P); out = np.zeros((32, 32), np.uint8)
        def near(c, boost): l, k = split(np.asarray(c, float)); return 1+int((((PL[1:]-l)**2)*1.2+((PC[1:]-k*boost)**2).sum(1)).argmin())
        for y, x in np.argwhere(s.on): out[y, x] = near(s.exact[y, x], 1) if (y, x) in s.exact else near(s.out[y, x], 1.35)
        im = Image.new('P', (32, 32)); im.putpalette(pal); im.putdata(out.ravel().tolist()); return im
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--png'); ap.add_argument('--write', action='store_true'); a = ap.parse_args(); pal = Image.open(S/'spr_267.png').getpalette(); made = {}
    for k, (_, n, light, alter) in ICONS.items(): i = Icon(n, light); alter(i); made[k] = i.done(pal)
    if a.png:
        o = Image.new('RGB', (5*330, 4*380), (58, 80, 78))
        for i, im in enumerate(made.values()): m = Image.fromarray(((np.array(im) > 0)*255).astype(np.uint8)); x, y = i % 5*330, i//5*380; o.paste(im.convert('RGB').resize((320, 320), 0), (x+5, y+5), m.resize((320, 320), 0)); o.paste(im.convert('RGB'), (x+150, y+338), m)
        o.save(a.png)
    if a.write:
        for k, (n, *_) in ICONS.items():
            made[k].save(S/f'spr_{n:03d}.png', transparency=0); (S/f'spr_{n:03d}.tsv').write_bytes((S/'spr_267.tsv').read_bytes())
