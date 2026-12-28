#!/usr/bin/env python3
"""The Wraith in battle with her hood down (both eyes clear of each other and of her hair: the author, 26 December 2026, "looks like she has 1 eye"): the author's own frames (monster/wraith.png), with a head drawn by hand after the author's Dark Dawn model of
Karis, and the hood lying on her shoulders. `karis_battle.py OUT.png` (kept as assets/wraith/unhooded_battle.png; not in the game yet)"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(R/'tools/ashfall_devkit/battleforge/arms')); from hold import nearest
G = R/'games/tbs/src/graphics'
# frame: where her neck is, how far she is turned to our right, how far she bows, the tilt; how far down the old hood goes; and whether her face shows
POSE = {0: (33, 25.5, 40, 6, 0, 24, 'open'), 2: (39, 16.5, 42, 18, -6, 15, 'open'), 4: (37.5, 37.5, 45, 16, -10, 36, 'open'), 6: (32.5, 25.5, 40, 4, 0, 24, 'open'), 7: (32, 26, 215, 4, 0, 25, None), 8: (30, 25.5, 40, -14, 12, 24, 'open'), 10: (33, 26.5, 40, 6, 0, 25, 'open')}
SAME = {1: 0, 3: 2, 5: 4, 9: 8, 11: 10}
def build():
    W = Image.open(G/'monster/wraith.png'); pal = W.getpalette(); a = np.asarray(W).reshape(-1, 64, 64); rgb = np.array(pal).reshape(-1, 3); near = lambda c: int(nearest(np.array([[c]], float), pal[:672])[0, 0]); out = a.copy()
    for f, (nx, ny, yaw, bow, tilt, cut, eyes) in POSE.items():
        s = a[f]; c = rgb[s]; dark = (s > 0) & (c.max(-1)-c.min(-1) < 40) & (c.max(-1) < 105); o = s.copy(); Y, X = np.mgrid[:64, :64]; hood = dark & (Y < cut) & (abs(X-nx) < 14)
        tex = s[hood]; o[hood] = 0; keep = (s > 0) & ~dark
        roll = ((X-(nx-(2.5 if yaw < 90 else -1)))/10.5)**2+((Y-(ny-1))/4.6)**2 < 1; rim = roll & ~(((X-(nx-(2.5 if yaw < 90 else -1)))/9.2)**2+((Y-(ny-.6))/3.6)**2 < 1); rng = np.random.default_rng(f)
        fold = roll & ~keep; o[fold] = rng.choice(tex, fold.sum()); o[rim & ~keep & (Y < ny)] = near((72, 72, 72)); o[rim & ~keep & (Y >= ny)] = near((8, 8, 8))
        K = {**{str(k): near(c) for k, c in enumerate(RAMP)}, 'R': near((248, 104, 160)), 'r': near((168, 48, 96)), 'S': near((248, 224, 184)), 's': near((232, 184, 136)), 'm': near((184, 120, 88)), 'k': near((24, 24, 24)), 'd': near((56, 0, 56)),
             'v': near((112, 56, 176)), 'V': near((168, 64, 224)), 'w': near((248, 248, 248)), 'L': near((184, 96, 88)), 'g': near((248, 216, 0)), 'E': near((112, 56, 176)), 'B': near((176, 88, 248)), 'P': near((224, 176, 248)), 'D': near((56, 0, 88)), 'h': near((112, 112, 112)), 'i': near((152, 144, 136)), 'x': near((96, 64, 96)), 'j': near((184, 120, 88))}
        if eyes:
            for r, row in enumerate(HEAD):
                for i, ch in enumerate(row):
                    y, x = int(ny)-15+r, int(nx)-12+i
                    if ch != '.' and 0 <= y < 64 and 0 <= x < 64 and not (f == 2 and keep[y, x] and i < 8): o[y, x] = K[ch]
        else:                                                                                             # from behind: the ponytail down the middle of her back
            for r, row in enumerate(BACK):
                for i, ch in enumerate(row):
                    if ch != '.': o[int(ny)-14+r, int(nx)-8+i] = K[ch]
        rowsT, dx, dy = TAILS[f]; ox, oy = (int(nx)-12, int(ny)-15) if eyes else (int(nx)-8, int(ny)-14)
        for r, row in enumerate(rowsT):
            sway = 1 if f == 10 and r > 9 else 0                                                          # she breathes, and it moves
            for i, ch in enumerate(row):
                y, x = oy+dy+r, ox+dx+i+sway
                if ch != '.' and 0 <= y < 64 and 0 <= x < 64 and not (f in (2, 7) and keep[y, x]): o[y, x] = K[ch]
        out[f] = o
    for k, v in SAME.items(): out[k] = out[v]
    return out, pal
EYE = {}
# Her head by hand, turned to our right as the party's are drawn. Her eye is made as Mia's is (the author, 24 December), in three upright lines: the
# colour, from middling to bright to pale; its dark half, a deep violet and not black; and a soft grey. A glint over it, white under, no lid, open in
# every pose (smaller, darker and under a lower fringe since 28 December 2026: the author, "her face looks weird in contrast to everyone else's"); the far eye at the edge of the face. 0 to 5 the green of her hair, R r her band, S m s skin, g her earring.
HEAD = ('.........1221......',
        '.......12233432.1...',
        '......13rR234432....',
        '.......3rR23454431.',
        '........123455544321',
        '.......0123455544331',
        '.......0122344544332',
        '.......0112234323432',
        '.......0112m333S3321',
        '........1mskkkSSkk..',
        '........0mswBDSSBD..',
        '........0gmwEDSSED..',
        '.........0mssSSSSs..',
        '..........0msSLs....',
        '...........0mss.....',
        '...........0ms.....')
# Her tail, in separate strands as Jenna's and Mia's are drawn (the author, 26 December 2026: "her ponytail isnt good. mia and jenna have ponytails you could reference"):
# hanging, streaming behind a leap, lifted by a spell, and down her back; where each starts from the corner of HEAD (of BACK)
REST = ('......1231..',
        '....12343321',
        '...124432321',
        '..1243421210',
        '..13432231..',
        '.124313421..',
        '.13421243...',
        '.13420343...',
        '.13421342...',
        '.12431341...',
        '.02431331...',
        '..1342131...',
        '..1243121...',
        '..0134212...',
        '...1243121..',
        '...0134021..',
        '....124211..',
        '....0132.1..',
        '.....1211...',
        '.....0131...',
        '......121...',
        '.......12...',
        '.......01...',
        '........1...')
STREAM = ('...1121...........',
        '..012332111.......',
        '....01234332111...',
        '..11122334443321..',
        '.0122332223443321.',
        '....0112332123321.',
        '...1121.0122101...',
        '..011.....0111....')
SWAY = ('......11221....',
        '...1123343321..',
        '..123443332321.',
        '.1244322112310.',
        '.1343101..120..',
        '12431..1.......',
        '1342..11.......',
        '1341.121.......',
        '0242.131.......',
        '.1342121.......',
        '.013421........',
        '..01231........',
        '....0121.......',
        '......11.......')
DOWN = ('.12rR1..',
        '.123321.',
        '.1342421',
        '.1342431',
        '.1342431',
        '.1342431',
        '.0342431',
        '.0341431',
        '.0341341',
        '..341341',
        '..241341',
        '..241331',
        '..141321',
        '..141231',
        '..031231',
        '...31221',
        '...21121',
        '...2012.',
        '...1.12.',
        '.....11.',
        '.....1..')
TAILS = {0: (REST, -3, 1), 10: (REST, -3, 1), 8: (REST, -3, 1), 2: (STREAM, -8, 0), 4: (STREAM, -8, 0), 6: (SWAY, -5, 1), 7: (DOWN, 4, 1)}
BACK = ('.....1221.......', '...12233221.....', '..1233RR344321..', '.12343rR3445431.', '.123431223445431', '.1234432123444321', '.1234432123344321', '.1234432112334321', '..123432112333321', '..12343211223321.',
        '..12343210122321.', '...1234321012210.', '...1233210.0110..', '....123210..0....', '....12210........', '.....010.........')
RAMP = [(0, 80, 72), (24, 120, 88), (56, 168, 104), (112, 192, 88), (168, 224, 104), (224, 248, 152)]
if __name__ == '__main__':
    o, pal = build(); im = Image.fromarray(o.reshape(-1, 64).astype('uint8'), 'P'); im.putpalette(pal); im.save(sys.argv[1])
