#!/usr/bin/env python3
"""The four homes of Moonlight Village from the stucco rooms of the original game (map row 0x60): our own rooms, built as in
house_rooms.py. It is always night here, so no daylight falls in: only lamps, the hearth and the door give light.

`python3 moonlight_rooms.py [--write] [--sheet FILE]`"""
import argparse, re
import house_rooms as h
from house_rooms import Donor, House, ROOT, WALL
STONE = ((0x65, 0x66, 0x67, 0x68), (0x81, 0x82, 0x83, 0x84))
BED = (38, 48, 3, 3)
TABLE, TABLE_BOWL, STOOL, STOOL_B = (5, 8, 3, 2), (40, 9, 3, 3), (8, 8, 1, 2), (20, 10, 1, 2)
BARRELS, CHEST, CRATE, POT, STOVE, MAT = (5, 5, 2, 2), (24, 5, 2, 2), (10, 20, 1, 2), (19, 7, 1, 1), (20, 5, 2, 2), (22, 6, 2, 2)
CUPBOARD, BASKET, RUG, RUG_LONG, LAMP = (49, 47, 3, 3), (22, 11, 2, 2), (52, 50, 3, 2), (38, 12, 3, 4), (23, 47, 1, 1)

def moss(s, cells, left):
    """the moss that hangs off a side wall over the floor; the left wall's is the right wall's in a mirror"""
    for (px, pz), x, z in cells: s.art[2][z, x] = int(s.D.lay[2][pz, px, 0]) | (4096 if left else 0)
def edge(s, x, z, left): moss(s, (((11, 11), x, z), ((11, 12), x, z+1)), left)
def corner(s, x, z, left):
    moss(s, (((26, 6), x, z),), left); g = s.D.lay[0][6, 4 if left else 11, 1:]; s.ground[z, x] = g
def low(s, z, x0, x1, door=()):
    """the last half row of floor in front of the outer wall"""
    k = s.D.shapes.index((9, 0, 4, 0))
    for x in range(x0, x1): s.ground[z, x] = (0, 0) if x in door else (0, k)

def small(D):
    s = House(D, 2, 3, 12, 11); s.boards((2, 3, 8, 6)); low(s, 9, 2, 10, (6, 7))
    for l, x in ((True, 2), (False, 9)): corner(s, x, 3, l); edge(s, x, 5, l); edge(s, x, 8, l)
    s.glow((8, 11, 2, 3), 6, 8); s.close((2, 3, 8, 7)); return s
def loft(D, more=0):
    """a raised wooden floor with a bed on it at one end; `more` squares of room at the other"""
    s = House(D, 2, 18, 15, 11); s.boards((2, 3, 7, 6), (9, 6, 4, 3)); low(s, 9, 2, 13, (5, 6))
    rail = [(11, 20, 5, 6)]
    for r in rail: s.put(r, r[0]-2, r[1]-18)
    if more:
        import numpy as np
        rep = list(range(9))+list(range(5, 9))*(more//4)+list(range(9, 15)); s.art = [a[:, rep] for a in s.art]; s.ground = s.ground[:, rep]; s.w = len(rep)
        for x in range(9, 9+more): s.art[0][10, x] = D.blank[0]; s.ground[10, x] = (WALL, 0)
        for x in range(9, 9+more): t = D.mt[STONE[(9+s.z0) % 2][(x+s.x0) % 4]]; s.art[0][9, x] = s.made((t[0], t[1])+(D.mt[D.blank[0]][0],)*2)
        low(s, 9, 2, 13+more, (5, 6))
    corner(s, 2, 3, True); edge(s, 2, 5, True); edge(s, 2, 8, True); edge(s, 12+more, 8, False); s.glow((7, 26, 2, 3), 5, 8); s.close((2, 3, 11+more, 7), (9+more, 2, 4, 1)); return s
def bent(D):
    """a room that turns a corner, with the hearth on its raised end"""
    s = House(D, 31, 3, 15, 14); s.boards((6, 5, 7, 7), (7, 3, 6, 2), (2, 6, 4, 3)); low(s, 9, 2, 6); low(s, 12, 6, 13, (7, 8))
    s.put((32, 4, 6, 5), 1, 1); s.glow((34, 3, 2, 3), 3, 0)
    corner(s, 12, 3, False)
    for z in (5, 8, 11): edge(s, 12, z, False)
    edge(s, 2, 8, True); s.glow((38, 14, 2, 3), 7, 11); s.close((2, 6, 4, 4), (6, 3, 7, 10), (2, 2, 4, 4))
    for x in range(s.w):
        if x not in (7, 8): s.art[0][13, x], s.art[2][13, x] = D.blank[0], D.blank[2]
    return s
def table(s, x, z, supper=False):
    """`supper` is laid for one; the other has two small pots of green on it"""
    p, (bx, bz, w, k) = (TABLE_BOWL, (40, 10, 2, 1)) if supper else (TABLE, (6, 8, 2, 2)); s.put(p, x, z, trim='R' if supper else 'L')
    for j in range(k):
        for i in range(w):
            assert (x+bx-p[0]+s.x0-bx) % 4 == 0 and (z+bz-p[1]+s.z0-bz) % 2 == 0      # or the stones around it would not meet
            s.art[0][z+bz-p[1]+j, x+bx-p[0]+i] = int(s.D.lay[0][bz+j, bx+i, 0])

def keeper_home(D):
    """She keeps the lantern burning: it hangs by the window, and her chair stands under it. Supper is laid for someone else."""
    s = loft(D); s.put(LAMP, 7, 1); s.glow((22, 46, 3, 3), 6, 0); s.put(STOOL_B, 7, 3); table(s, 2, 5, True); s.put(STOOL, 5, 5); s.put(CUPBOARD, 2, 1); s.put(POT, 2, 8)
    return s.flip(), dict(door=(5, 9), who=[(8, 4)])
def inn(D):
    """Ten coins a bed: one up the steps, two along the wall."""
    s = loft(D, 4); s.put(BED, 5, 2); s.put(BED, 9, 2); s.put(CHEST, 3, 2); s.put(BARRELS, 2, 7); s.put(POT, 8, 3); s.put(LAMP, 4, 0); s.glow((22, 46, 3, 3), 3, 0); s.put(RUG_LONG, 8, 6, block=False)
    return s, dict(door=(5, 9), who=[(4, 7)])
def western_home(D):
    """Nothing here makes a sound. One bed, one stool, and the wall he listens at."""
    s = small(D); s.put(BED, 7, 4); s.put(STOOL_B, 3, 4); s.put(BASKET, 8, 7); s.put(MAT, 3, 7); s.put(POT, 4, 3)
    return s.flip(), dict(door=(6, 9), who=[(3, 6)])
def eastern_home(D):
    """Night flowers in baskets wherever they fit, all of them shut."""
    s = bent(D); table(s, 10, 5); s.put(BARRELS, 11, 2)
    for x, z in ((2, 7), (9, 8), (11, 8), (10, 10), (4, 7)): s.put(BASKET, x, z)
    s.put(POT, 9, 3); s.put(POT, 12, 7); s.put(CRATE, 6, 10)
    return s.flip(), dict(door=(7, 12), who=[(8, 7)])

HOMES = {'KeeperHome': (keeper_home, 'keeper_home'), 'Inn': (inn, 'inn'), 'WesternHome': (western_home, 'western_home'), 'EasternHome': (eastern_home, 'eastern_home')}
def donor(): return Donor(0x60, 2, STONE)
def places(s, at): return dict(door=s.spot(at['door'][0]*16+16, at['door'][1]*16+8), who=[s.spot(x*16+8, z*16+8) for x, z in at['who']])

def write(s, folder):
    base = ROOT/'games/tbs/src/map'/('fab_moonlight_'+folder); m = (base/'map.s').read_text(); W, H = s.W, s.H
    m = re.sub(r'map_header [^\n]+', f'map_header 0, 0, {W*2}, {H*2}, 3, 1, 2, 0, 2, 2, 0, 0', m); m = re.sub(r'from moonlight_\w+\.json', 'by moonlight_rooms.py', m)
    m = re.sub(r'(\tmap_layer [^\n]+\n)+', ''.join(f'\tmap_layer {a}, {b}, 16, 16, 0, 0, 255, 255\n' for a, b in ((0, 0), (W*2, 0), (0, H*2))), m); (base/'map.s').write_text(m)
    (base/'metatiles.tsv').write_text((base/'metatiles.tsv').read_text().splitlines()[0]+'\n'+''.join('\t'.join('0x%x' % v for v in q)+'\n' for q in s.mt))
    (base/'shapes.tsv').write_text((base/'shapes.tsv').read_text().splitlines()[0]+'\n'+''.join('\t'.join(map(str, q))+'\n' for q in s.shapes))
    (base/'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n'+''.join(' '.join('%x:%x:%x' % s.grid[x, z] if (x, z) in s.grid else '0:ff:0' for x in range(W*2))+'\n' for z in range(H*2)))

if __name__ == '__main__':
    from PIL import Image, ImageDraw
    ap = argparse.ArgumentParser(); ap.add_argument('--write', action='store_true'); ap.add_argument('--sheet'); a = ap.parse_args(); D = donor(); ims = []; pal = D.P.load(0x104)['palette']
    for n, (make, folder) in HOMES.items():
        s, at = make(D); h.finish(s); at = places(s, at); shut = [p for p in at['who']+[at['door']] if (p[0]//16, p[1]//16) not in s.seen]
        print(n, (s.W, s.H), at, 'metatiles', len(s.mt), f'BLOCKED {shut}' if shut else '')
        if a.write: write(s, folder)
        im = h.picture(s, pal); d = ImageDraw.Draw(im)
        if not a.write:
            for x, z in s.seen: d.point((x*16+8, z*16+8), fill=(0, 255, 0))
            for p in at['who']+[at['door']]: d.ellipse((p[0]-3, p[1]-3, p[0]+3, p[1]+3), outline=(255, 0, 255))
        ims.append(im)
    if a.sheet:
        o = Image.new('RGB', (2*350, 2*270)); [o.paste(im, (k % 2*350, k//2*270)) for k, im in enumerate(ims)]; o.resize((1400, 1080), 0).save(a.sheet)
