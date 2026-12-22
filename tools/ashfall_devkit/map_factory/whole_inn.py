"""Give Alderwatch and Eldermere a whole inn. Both used Vault's inn, which the original game draws with a hole in its roof and a repair ladder.
Bilibin's inn is the same drawing, whole; its left wing replaces the damaged one, recoloured to the town's own thatch by comparing the two
buildings where they are identical. Doors, collision and every other cell stay as they are. Usage: whole_inn.py [--write] [--png DIR]"""
import argparse, os, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/qa/map_graphics'), str(ROOT/'tools/qa/collision')]
import viewer, worldscan
BILIBIN = (0x21, 280, 244); PLACES = {'Alderwatch': (248, 484, 'alderwatch/exterior'), 'NorthroadEldermere': (168, 324, 'fab_eldermere')}; WIDE, TALL = 48, 108

class Town:
    def __init__(self, P, row):
        self.d = P.load(row); self.hd = self.d['header']; self.pal = np.array(self.d['palette']).reshape(-1, 16, 3); self.art = [np.array(p).reshape(-1, w) for w, p in self.d['art']]
    def cell(self, l, x, y):
        """the map word under an 8 px square of layer l: grid cell, corner, tile entry"""
        ox, oy = self.d['layers'][l][:2]; gx, gy = ox+x+self.hd[0], oy+y+self.hd[1]; c = (gx//2 % 128, gy//2 % 128); k = gy % 2*2+gx % 2; return c, k, self.d['mt'][self.d['cells'][c[1]*128+c[0]][0] & 4095][k]
    def tile(self, l, e): a = self.hd[7+l]*512+(e & 1023); return np.array(viewer.tile_pixels(self.d['art'], a, e)).reshape(8, 8) if 1 <= a//512 <= 3 else np.zeros((8, 8), int)
    def square(self, l, x, y):
        """RGB and opacity of an 8 px square of one layer"""
        _, _, e = self.cell(l, x, y); t = self.tile(l, e); return self.pal[e >> 12][t] if e >> 12 < len(self.pal) else np.zeros((8, 8, 3), int), t > 0
    def area(self, x0, y0, w, h):
        """per layer RGB and opacity of a pixel rectangle"""
        a, b = x0//8, y0//8; W, H = (x0+w+7)//8-a, (y0+h+7)//8-b; C = np.zeros((3, H*8, W*8, 3), int); O = np.zeros((3, H*8, W*8), bool)
        for l in range(3):
            for j in range(H):
                for i in range(W): C[l, j*8:j*8+8, i*8:i*8+8], O[l, j*8:j*8+8, i*8:i*8+8] = self.square(l, a+i, b+j)
        s = np.s_[:, y0-b*8:y0-b*8+h, x0-a*8:x0-a*8+w]; return C[s], O[s]
    def order(self): return sorted(range(3), key=lambda j: (-self.hd[4+j], j))
def flat(C, O, order):
    out = np.zeros(C.shape[1:], int)
    for l in order: out[O[l]] = C[l][O[l]]
    return out

def repair(P, name, png=None, write=False):
    x0, y0, folder = PLACES[name]; row = worldscan.tables(str(ROOT))[name][0]; t = Town(P, row); s = Town(P, BILIBIN[0]); bx, by = BILIBIN[1:]
    TC, TO = t.area(x0, y0, 120, TALL); SC, SO = s.area(bx, by, 120, TALL); a, b = flat(TC, TO, t.order()), flat(SC, SO, s.order())
    key = lambda c: tuple(int(v) for v in c); grass = {key(c) for c in s.area(bx-8, by+60, 8, 24)[0][0].reshape(-1, 3)}
    pairs = defaultdict(Counter); hurt = np.zeros(a.shape[:2], bool); hurt[34:104, 20:44] = True
    for y in range(TALL):
        for x in range(120):
            if not hurt[y, x]: pairs[key(b[y, x])][key(a[y, x])] += 1
    colour = {c: n.most_common(1)[0][0] for c, n in pairs.items()}; ground = lambda c: key(c) in grass
    # a plain square of the town's own grass, by position in its 16 px pattern
    gx, gy = next((x, y) for y in range(0, t.hd[3]-2, 2) for x in range(0, t.hd[2]-2, 2) if all(len({t.cell(0, x+i+k*2, y+j)[2] for k in range(3)}) == 1 for i in (0, 1) for j in (0, 1)) and not any(t.square(l, x+i, y+j)[1].any() for l in (1, 2) for i in range(6) for j in (0, 1)) and t.square(0, x, y)[0][..., 1].mean() > 1.15*t.square(0, x, y)[0][..., 0].mean())
    G = np.zeros((16, 16, 3), int)
    for j in (0, 1):
        for i in (0, 1): G[j*8:j*8+8, i*8:i*8+8] = t.square(0, gx+i, gy+j)[0]
    target = a.copy(); touch = np.zeros(a.shape[:2], bool)
    def put(ys, xs, src): target[ys, xs] = src; touch[ys, xs] = True
    put(slice(35, 54), slice(20, 44), a[35:54, 44:68])                                              # the hole: the same thatch from beside it, no opening left
    put(slice(54, 71), slice(20, 44), a[54:71, 44:68])                                              # the ladder over the eaves
    for y in range(68, 104):                                                                        # window and wall from Bilibin, grass under the ladder
        for x in range(12 if y < 92 else 20, 44):
            if not SO[1:, y, x].any() and y < 92 and ground(b[y, x]): continue
            if y >= 92: target[y, x] = G[(y0+y) % 16, (x0+x) % 16] if x < 40 else a[y, x]
            elif not ground(b[y, x]): target[y, x] = colour.get(key(b[y, x]), key(a[y, x]))
            else: continue
            touch[y, x] = True
    touch &= np.abs(target-a).sum(-1) > 0; want_c, want_o = TC.copy(), TO.copy(); lay = t.order()
    for y, x in zip(*np.nonzero(touch)):
        solid = [l for l in lay if SO[l, y, x] and not ground(SC[l, y, x])] if y < 92 else [0]; home = solid[-1] if solid else 0
        for l in lay[lay.index(home)+1:]: want_o[l, y, x] = False
        want_c[home, y, x] = target[y, x]; want_o[home, y, x] = True
    now, new = a, flat(want_c, want_o, lay); assert np.array_equal(new[~touch], a[~touch]); diff = np.abs(now-new).sum(-1)
    # redraw only the 8 px squares that really differ
    X0, Y0 = x0//8, y0//8; ox, oy = x0-X0*8, y0-Y0*8; jobs = []
    for j in range((TALL+oy)//8):
        for i in range((WIDE+ox)//8):
            ys, xs = slice(max(0, j*8-oy), j*8-oy+8), slice(max(0, i*8-ox), i*8-ox+8)
            if (diff[ys, xs] > 0).sum() >= 1: jobs.append((i, j)) if (diff[ys, xs] > 0).sum() >= 1 else None
    d = t.d; anim = set(d['animationInventory']['destinationTiles']) if d['animationInventory'] else set(); taken = {(t.hd[7+l]*512+(e & 1023)) for r in d['mt'] for e in r for l in range(3)}; free = [n for n in range(1024) if t.hd[7]*512+n not in taken and t.hd[7]*512+n-512 not in anim and n > 0]
    sheets = {}; mt = [list(r) for r in d['mt']]; cells = [list(c) for c in d['cells']]; bank = {}; fresh = {}; worst = 0; art = [p.copy() for p in t.art]
    for i, j in jobs:
        for l in range(3):
            ys, xs = slice(j*8-oy, j*8-oy+8), slice(i*8-ox, i*8-ox+8); c, o = want_c[l, ys, xs], want_o[l, ys, xs]
            if c.shape[:2] != (8, 8): continue
            (cx, cy), k, e = t.cell(l, X0+i, Y0+j); oc, oo = t.square(l, X0+i, Y0+j)
            if np.array_equal(oo, o) and (not o.any() or np.abs(oc-c)[o].max() == 0): continue
            if not o.any(): ent = next(n for n in range(1024) if not t.tile(l, n).any())
            else:
                err = []; 
                for p in range(len(t.pal)): q = np.abs(c[:, :, None]-t.pal[p][None, None, 1:]).sum(-1); err.append((np.where(o, q.min(-1), 0).sum(), p, q.argmin(-1)+1))
                e_, p, q = min(err, key=lambda v: v[0]); worst = max(worst, e_/max(1, o.sum())); q = np.where(o, q, 0).astype(np.uint8); kk = q.tobytes()
                if kk not in bank: bank[kk] = free.pop(0)
                n = bank[kk]; ent = n | p << 12; ab = t.hd[7+l]*512+n; bl = ab//512-1; tt = ab % 512; cols = art[bl].shape[1]//8; art[bl][tt//cols*8:tt//cols*8+8, tt % cols*8:tt % cols*8+8] = q; sheets[bl] = True
            fresh.setdefault((cx, cy), {})[k] = ent
    rows = {}
    for (cx, cy), ch in fresh.items():
        w = cells[cy*128+cx]; r = list(mt[w[0] & 4095])
        for k, ent in ch.items(): r[k] = ent
        if tuple(r) not in rows: rows[tuple(r)] = len(mt); mt.append(r)
        w[0] = (w[0] & ~4095) | rows[tuple(r)]
    print(f'{name}: {len(jobs)} squares redrawn, {len(bank)} new tiles ({len(free)} still free), {len(rows)} new metatiles, worst colour error {worst:.1f}')
    if png: im = np.concatenate([now, new], 1).astype(np.uint8); Image.fromarray(im).resize((im.shape[1]*4, im.shape[0]*4), 0).save(Path(png)/f'inn_{name}.png')
    if write:
        base = ROOT/'games/tbs/src/map'/folder
        for bl in sheets:
            f = base/f'tiles_{"abcd"[bl]}.png'; im = Image.open(f); raw = np.array(im); assert raw.shape == art[bl].shape; hi = raw & 0xf0; out = Image.fromarray(np.where((raw & 15) == art[bl], raw, hi | art[bl]).astype(np.uint8), 'P'); out.putpalette(im.getpalette()); out.save(f)
        m = base/'metatiles.tsv'; m.write_text(m.read_text().rstrip('\n')+'\n'+''.join('\t'.join('0x%x' % v for v in r)+'\n' for r in mt[len(d['mt']):]))
        g = base/'map.txt'; L = g.read_text().split('\n'); h = next(n for n, r in enumerate(L) if r.startswith('grid:'))
        import re; at = re.search(r'at:(\d+),(\d+)', L[h]); ax, ay = (int(at[1]), int(at[2])) if at else (0, 0)
        for (cx, cy) in fresh: r = L[h+1+cy-ay].split(' '); q = r[cx-ax].split(':'); q[0] = format(cells[cy*128+cx][0], 'x'); r[cx-ax] = ':'.join(q); L[h+1+cy-ay] = ' '.join(r)
        g.write_text('\n'.join(L))
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--write', action='store_true'); ap.add_argument('--png'); a = ap.parse_args(); P = viewer.Project(str(ROOT))
    for n in PLACES: repair(P, n, a.png, a.write)
