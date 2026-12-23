#!/usr/bin/env python3
"""The ground outside the observatory. It stands by Suhalla Gate, on grass between grey mountains with the desert's sand blowing
in, so its land is made of the gate's own cliffs, scrub and boulders (map row 0x9c), set down as our own valley."""
import sys
from collections import Counter, deque
import mapfab
W, H, ROW = 32, 36, 0x9c

class Land:
    def __init__(s):
        s.d = mapfab.project().load(ROW); s.at = [[None]*W for _ in range(H)]; s.turned = set(); s.shut = set()
        for z in range(H):
            for x in range(W): s.at[z][x] = (41+x % 6, 3+z % 6)
    def words(s, li, x, z):
        a = s.d['layers'][li]; return tuple(s.d['mt'][s.d['cells'][(a[1]//2+z)*128+a[0]//2+x][0] & 4095])
    def patch(s, x0, z0, x1, z1, tx, tz, skip=(), mirror=False):
        """source squares x0..x1, z0..z1 to (tx, tz)"""
        for z in range(z0, z1+1):
            for x in range(x0, x1+1):
                a, b = tx+(x1-x if mirror else x-x0), tz+z-z0
                if (x, z) in skip or not (0 <= a < W and 0 <= b < H): continue
                s.at[b][a] = (x, z); (s.turned.add if mirror else s.turned.discard)((a, b))
    def cell(s, x, z, li):
        w = s.words(li, *s.at[z][x]); return tuple(w[i] ^ 0x400 if w[i] & 1023 else w[i] for i in (1, 0, 3, 2)) if (x, z) in s.turned else w

def valley():
    s = Land()
    # The mountain the tower leans on: one rock face the whole way across, with a ledge along it.
    s.patch(21, 2, 31, 9, 0, 0, skip=[(31, 8), (31, 9)])
    for x in range(11, W):
        s.at[0][x] = (27+(x-11) % 4, 2); s.at[1][x] = (29+x % 2, 3)
        if x > 23:
            for z in range(2, 6): s.at[z][x] = (13+x % 4, z+2)
    # Foothills down the west side, each lower than the last.
    s.patch(32, 3, 45, 24, 0, 7, skip=[(x, z) for x in (45,) for z in range(21, 25)])
    for x in range(0, 7):
        for z in range(20, 24): s.at[z+4][x] = ((36 if z == 20 else 38)+x % 4, z)
        s.at[28][x] = (41+x % 4, 5)
    # A ledge on the east side.
    s.patch(27, 3, 36, 13, 22, 17, skip=[(x, z) for x in (27, 28, 29, 30) for z in range(10, 14)]+[(27, z) for z in range(6, 10)])
    # Loose rock and scrub, where nobody has cleared the road.
    s.patch(40, 13, 41, 14, 29, 11); s.patch(44, 14, 45, 15, 2, 31); s.patch(39, 15, 39, 15, 27, 14); s.patch(28, 27, 28, 27, 25, 32); s.patch(28, 27, 28, 27, 6, 32); s.patch(32, 27, 33, 27, 28, 33); s.patch(28, 27, 28, 27, 3, 28); s.patch(39, 15, 39, 15, 6, 28); s.patch(28, 27, 28, 27, 28, 6)
    return s

# ---- grass, painted into the sand -------------------------------------------------------------------------------------
import math, random
MIX = [(248, 0, 248), (128, 152, 48), (144, 160, 48), (152, 176, 48), (176, 184, 80), (240, 224, 152), (232, 216, 144), (224, 208, 136), (216, 192, 120),
       (64, 32, 32), (88, 64, 40), (112, 88, 56), (136, 96, 56), (152, 128, 88), (176, 144, 88), (192, 160, 112)]
def lattice(n, r=random.Random(664)): return [[r.random() for _ in range(n)] for _ in range(n)]
_N = [lattice(64), lattice(64)]
def noise(x, y, k, step):
    a, b = x/step, y/step; i, j = int(a), int(b); u, v = a-i, b-j; u, v = u*u*(3-2*u), v*v*(3-2*v); g = _N[k]
    f = lambda p, q: g[q % 64][p % 64]
    return (f(i, j)*(1-u)+f(i+1, j)*u)*(1-v)+(f(i, j+1)*(1-u)+f(i+1, j+1)*u)*v
def road(y): return 296 if y < 330 else 296-56*min(1, (y-330)/190)**1.4              # the way up from the edge of the map
def grassy(x, y):
    """grass lies along the foot of the mountain, as on the world map, and thins out toward the open sand"""
    g = 1.25-max(0, y-250)/150-max(0, 90-x)/260                                         # the strip, fading south and west
    g = max(g, .95-math.hypot((x-90)/80, (y-520)/44), .95-math.hypot((x-430)/84, (y-480)/62))   # two late patches
    if y > 262: g -= 1.5*max(0, 1-abs(x-road(y)-10*math.sin(y/37))/(30+(y-262)/9))        # trodden sand
    return g+.62*(noise(x, y, 0, 42)-.5)+.30*(noise(x, y, 1, 13)-.5)+.10*(noise(x, y, 0, 3)-.5) > .42

THIN = {(200, 200, 112), (176, 184, 80), (152, 160, 88), (200, 184, 88), (208, 192, 96)}          # where sand and grass met before
def is_sand(c): return c in THIN or c[0] >= 200 and c[1] >= 176 and c[0]-c[2] > 64
def grey(c, rock=False):
    """the mountains here are grey on the world map"""
    r, g, b = c
    if not rock and (is_sand(c) or g > r): return c
    l = .3*r+.55*g+.15*b; return tuple(min(248, int(round((v*.22+l*k*.78)/8))*8) for v, k in zip(c, (.95, 1.03, 1.22)))

def paint(s):
    """(palette for the gate's own art, {(layer, x, z, corner): 64 colour indices into MIX}) after the grass has grown"""
    import viewer
    d = s.d; pal = [tuple(c) for c in d['palette']]; out = {}; near = {}
    grass = {}                                                                          # the gate's own grass, 32 pixels square
    for a, (x, z) in enumerate(((36, 26), (37, 26), (37, 26), (36, 26))):
        for i, e in enumerate(s.words(0, x, z)):
            v = viewer.tile_pixels(d['art'], d['header'][7]*512+(e & 1023), e)
            for k, q in enumerate(v): grass[a % 2*16+i % 2*8+k % 8, a//2*16+i//2*8+k//8] = pal[(e >> 12)*16+q]
    def mix(c):
        if c not in near: near[c] = min(range(1, 16), key=lambda j: sum((MIX[j][n]-c[n])**2 for n in range(3)))
        return near[c]
    for li in (0, 1):
        for z in range(H):
            for x in range(W):
                for i, e in enumerate(s.cell(x, z, li)):
                    if not e & 1023 or e >> 12 == 6: continue
                    v = viewer.tile_pixels(d['art'], d['header'][7+li]*512+(e & 1023), e); hit, px = False, []
                    for k, q in enumerate(v):
                        X, Y = x*16+i % 2*8+k % 8, z*16+i//2*8+k//8; c = pal[(e >> 12)*16+q]
                        if q and is_sand(c) and grassy(X, Y): hit = True; px.append(mix(grass[X % 32, Y % 32]))
                        else: px.append(mix(c) if q else 0)
                    if hit: out[li, x, z, i] = tuple(px)
    return [grey(c, i//16 == 6) for i, c in enumerate(pal)], [MIX[0]]+[grey(c) for c in MIX[1:]], out

def is_grass(grown, c): return sum(sum(1 for k in grown.get((0, *c, i), ()) if 1 <= k <= 4) for i in range(4)) > 128

def picture(s):
    from PIL import Image
    import viewer
    im = Image.new('RGBA', (W*16, H*16)); d = s.d; pal, mixed, over = paint(s)
    for li in (0, 1, 2):
        for z in range(H):
            for x in range(W):
                for i, e in enumerate(s.cell(x, z, li)):
                    if (li, x, z, i) in over: cs = [(*mixed[k], 255) if k else (0, 0, 0, 0) for k in over[li, x, z, i]]
                    elif e & 1023: cs = [(*pal[(e >> 12)*16+k], 255) if k else (0, 0, 0, 0) for k in viewer.tile_pixels(d['art'], d['header'][7+li]*512+(e & 1023), e)]
                    else: continue
                    q = Image.new('RGBA', (8, 8)); q.putdata(cs); im.alpha_composite(q, (x*16+i % 2*8, z*16+i//2*8))
    print('painted tiles', len(set(over.values())), 'of', len(over)); return im.convert('RGB')
def ground(s, start):
    """what can be walked on: everything joined to the way in that shows nothing but sand, grass and small stones"""
    im = picture(s).load(); ok = lambda x, z: sum(sum(im[x*16+a, z*16+b]) < 330 for a in range(16) for b in range(16)) < 14
    seen, q = {start}, deque([start])
    while q:
        x, z = q.popleft()
        for c in ((x+1, z), (x-1, z), (x, z+1), (x, z-1)):
            if c not in seen and 0 <= c[0] < W and 0 <= c[1] < H and ok(*c): seen.add(c); q.append(c)
    return seen
if __name__ == '__main__':
    from PIL import ImageDraw, Image
    s = valley(); im = picture(s); walk = ground(s, (20, 34)); old = Image.open(sys.argv[2]).convert('RGB') if len(sys.argv) > 2 else None
    im = im.resize((W*32, H*32), 0); g = ImageDraw.Draw(im)
    for x, z in walk: g.rectangle((x*32+14, z*32+14, x*32+17, z*32+17), fill=(255, 0, 0))
    for x in range(W): g.text((x*32+2, 1), str(x), fill='yellow')
    for z in range(H): g.text((1, z*32+1), str(z), fill='cyan')
    im.save(sys.argv[1])
