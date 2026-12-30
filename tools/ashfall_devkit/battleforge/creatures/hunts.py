"""The five hunted creatures, each on a real sheet with every pose of its own and something of its own built onto it: Wheelback (a crab that wears a grain cart),
the Digger (a blind mole as big as a bear, tunnelling through the salt wall), the False Lamp (a deep fish with a harbour lamp on its brow), Old Thatch (a huge bird with torn roofs in its feathers) and
the one in the bakery (a mud newt with flour on its back). Run with `write` to save the sheets; the picture goes to /tmp/play/hunts.png."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); from palettes import *
from drains import M, frames
VV.R.update(wood=[(40, 20, 16), (104, 60, 36), (168, 112, 64), (232, 192, 128)], iron=[(16, 16, 32), (56, 56, 80), (112, 116, 144), (208, 212, 224)], straw=[(72, 44, 16), (152, 104, 40), (216, 176, 80), (255, 240, 168)],
            shellred=[(48, 8, 24), (128, 32, 40), (208, 88, 64), (255, 192, 144)], pale=[(64, 56, 80), (144, 132, 144), (208, 200, 196), (255, 252, 240)], salt=[(72, 96, 136), (152, 176, 208), (216, 232, 248), (255, 255, 255)],
            abyss=[(8, 12, 32), (32, 40, 80), (64, 84, 128), (136, 164, 192)], fin=[(56, 8, 40), (136, 32, 72), (208, 88, 112), (255, 184, 176)], bellyf=[(72, 48, 64), (152, 112, 112), (216, 184, 160), (255, 240, 216)],
            worm=[(56, 40, 72), (140, 108, 128), (212, 184, 180), (255, 244, 224)], velvet=[(20, 16, 36), (60, 52, 88), (112, 100, 144), (196, 184, 216)], horn=[(56, 40, 40), (152, 128, 104), (224, 208, 176), (255, 252, 236)], soot=[(24, 16, 32), (72, 56, 80), (136, 112, 136), (208, 192, 208)], mud=[(40, 24, 24), (96, 64, 48), (152, 112, 80), (216, 184, 144)], gill=[(80, 16, 56), (168, 48, 96), (232, 112, 144), (255, 200, 208)], cream=[(96, 72, 64), (176, 144, 120), (232, 208, 176), (255, 248, 232)])
Y, X = np.mgrid[0:64, 0:64]


def outline(a, ramp, light=8):
    """A dark edge inside a piece, so that it reads against what it stands on."""
    s = np.pad(a > 0, 1); e = s[1:-1, 1:-1] & ~(s[:-2, 1:-1] & s[2:, 1:-1] & s[1:-1, :-2] & s[1:-1, 2:]); a = a.copy(); a[e] = rc(ramp, light); return a


def poly(pts, f):
    m = Image.new('1', (64, 64)); ImageDraw.Draw(m).polygon(pts, fill=1); m = np.asarray(m); a = np.zeros((64, 64), 'uint8')
    for y, x in zip(*np.nonzero(m)): a[y, x] = rc(*f(x, y))
    return a


def wheel(cx, cy, rx, ry):
    a = np.zeros((64, 64), 'uint8')
    for y in range(64):
        for x in range(64):
            u, v = (x - cx) / rx, (y - cy) / ry; r = (u * u + v * v) ** .5
            if r > 1.05: continue
            t = np.degrees(np.arctan2(v, u)) % 45
            if r > .74: a[y, x] = rc('iron', 150 - 90 * (u + v) / 1.5)
            elif r < .24: a[y, x] = rc('iron', 190)
            elif t < 13 or t > 32: a[y, x] = rc('wood', 190 - 60 * v)
            else: a[y, x] = rc('wood', 4)
    return a


def cart(cx, top, back, tilt=0):
    """A grain cart turned over on its back, seen from in front or behind: the boards, the irons, a wheel at the side, a sack still tied on."""
    d = -1 if back else 1; W = 21; x = lambda q: cx + d * q; k = lambda q: top + tilt * q / W
    side = poly([(x(-W), k(-W) + 6), (x(-W + 7), k(-W)), (x(W - 5), k(W) + 1), (x(W), k(W) + 9), (x(W - 1), k(W) + 19), (x(-W + 1), k(-W) + 18)],
                lambda px, py: ('wood', 215 - 7.5 * (py - top) - (95 if (py - int(k(0) + tilt * (px - cx) * d / W)) % 6 == 5 else 0) + (18 if (px * 5 + py * 3) % 11 < 2 else 0)))
    side = outline(side, 'wood', 0)
    for q in (-13, 10):                                                                 # iron bands
        for py in range(64):
            for px in (int(x(q)), int(x(q)) + 1):
                if 0 <= px < 64 and side[py, px]: side[py, px] = rc('iron', 200 - 6 * (py - top) if px == int(x(q)) else 60)
    w = wheel(x(-3), k(-3) + 11, 9.5, 9.5) if not back else wheel(x(-3), k(-3) + 10, 9, 9)
    shaft = poly([(x(W - 4), k(W) + 2), (x(W + 7), k(W) - 9), (x(W + 9), k(W) - 8), (x(W - 1), k(W) + 6)], lambda px, py: ('wood', 200 if (px + py) % 5 else 120))
    return stack(outline(shaft, 'wood', 10), side, w)


def bbox(m): ys, xs = np.nonzero(m); return xs.min(), xs.max(), ys.min(), ys.max()


def soft(k, a, b):
    """What the cart hid: a pale soft back in rings, a splinter or two still in it."""
    o = b.copy(); m = a > 0; H = np.array([VV.PH[i] if i < 224 else (0, 0, 0) for i in range(256)])[a]; x0, x1, y0, y1 = bbox(m)
    red = (((H[..., 0] > 225) | (H[..., 0] < 12)) & (H[..., 1] > 90)) | ((H[..., 0] > 100) & (H[..., 0] < 190) & (H[..., 1] > 90))
    w, h = x1 - x0, y1 - y0; cx = x0 + w * (.42 if k % 2 == 0 else .55); r = ((X - cx) / (w * .39)) ** 2 + ((Y - y0 - h * .3) / (h * .4)) ** 2
    for y, x in zip(*np.nonzero(m & ~red & (r < 1.12))):
        c = VV.pal[a[y, x]] if a[y, x] < 224 else (0, 0, 0); l = .3 * c[0] + .59 * c[1] + .11 * c[2]; o[y, x] = rc('flesh', 30 if r[y, x] > 1 else l * (1.3 - .45 * r[y, x]) + 14)
    return o


def wheelback(k, a, bare=False):
    def f(x, y, h, s, v, l):
        if (h > 225 or h < 12) and s > 90: return 'shellred', l * 1.15
        if 100 < h < 190 and s > 90: return 'straw', 230                                # its eyes
        return 'shellred', l * .8
    b = recol(a, f)
    if bare: return soft(k, a, b)
    x0, x1, y0, y1 = bbox(a); cx, back = (x0 + x1) / 2, k % 2
    top = {0: 24, 1: 24, 2: 25, 3: 25, 4: 25, 5: 25, 6: 27, 7: 27, 8: 26, 9: 26, 10: 21, 11: 21}[k]
    c = cart(cx + (3 if back else -3), top - (2 if k in (10, 11) else 4), back, 3 if k in (8, 9) else -2 if k in (6, 7) else 0)
    return np.where(c > 0, c, b)


# where its snout and its hands are in each pose: (x, y, which way it points in degrees)
SNOUT = {0: (50, 24, 10), 2: (50, 25, 10), 4: (52, 25, 10), 6: (48, 22, 0), 8: (57, 34, 20), 10: (28, 17, 90), 1: (13, 25, 170), 3: (13, 26, 170), 5: (12, 25, 170), 9: (6, 34, 160)}
HANDS = {0: ((29, 41, 95), (50, 42, 70)), 2: ((26, 44, 95), (51, 43, 70)), 4: ((23, 46, 95), (50, 43, 70)), 6: ((12, 11, 200), (51, 44, 75)), 8: ((51, 41, 25),), 10: ((20, 12, 240), (38, 13, 300)),
         1: ((13, 42, 110),), 3: ((13, 43, 110),), 5: ((12, 43, 110),), 7: ((50, 11, -15), (11, 44, 105)), 9: ((12, 41, 150),), 11: ((37, 12, 265),)}


def digger(k, a):
    """A blind mole as big as a bear: velvet fur, shovels for hands, a star of feelers for a nose, and the salt it digs through in its back."""
    def f(x, y, h, s, v, l):
        if s < 60 and v > 150 and (y > 54 or x < 60): return 'horn', l                   # its feet's claws
        return 'velvet', l * 1.25
    ey = next(((x, y) for y, x in zip(*np.nonzero(a)) if a[y, x] < 224 and 60 < VV.PH[a[y, x]][0] < 150 and VV.PH[a[y, x]][1] > 60 and VV.pal[a[y, x]][1] > 150), None)
    b = recol(a, f); m = a > 0
    x0, x1, y0, y1 = bbox(m); r = np.random.RandomState(3); o = b.copy(); back = k % 2
    for q in range(7):                                                                   # salt grown into the fur of its back and shoulders
        x = int(x0 + (x1 - x0) * ((.3 if back else .12) + .085 * q)); c = np.nonzero(m[:, min(63, x)])[0]
        if not len(c) or c[0] > y0 + 22 or k in SNOUT and abs(x - SNOUT[k][0]) < 12: continue
        y, h = c[0] + 1 + (q * 5) % 3, 3 + (q * 7) % 4
        for t in range(h + 3):
            for e in range(-2, 3):
                if abs(e) * 2 <= min(t, h + 3 - t) + 1 and 0 <= x + e < 64 and 0 <= y - h + t < 64: o[y - h + t, x + e] = rc('salt', 90 if abs(e) * 2 >= min(t, h + 3 - t) else 255 if e < 1 else 170)
    L = np.zeros((64, 64), 'uint8')
    for hx, hy, g in HANDS.get(k, ()):                                                   # shovels: a broad palm and four long claws
        P = np.zeros((64, 64), 'uint8'); g0 = np.radians(g); c0, s0 = np.cos(g0), np.sin(g0); u, v = (X - hx) * c0 + (Y - hy) * s0, -(X - hx) * s0 + (Y - hy) * c0
        for q in (-1, 0, 1):                                                            # claws first, the palm over their roots
            w = v - q * (2.6 + np.clip(u, 0, 9) * .22) + .035 * u * u * (1 if c0 * 1 >= 0 else -1) * .5; thick = np.where(u < 6, 1.5, 1.5 - (u - 6) * .28)
            inside = (np.abs(w) <= thick) & (u > 0) & (u < 11 - abs(q)); edge = (np.abs(w) <= thick + .8) & (u > 0) & (u < 11.6 - abs(q)) & ~inside
            P[edge & (P == 0)] = rc('velvet', 0); P[inside] = rc('horn', 250); P[inside & (w * (1 if c0 >= 0 else -1) > .3)] = rc('horn', 165)
        r2 = (u / 3.2) ** 2 + (v / 4) ** 2; P[(r2 < 1.35)] = rc('flesh', 20); P[r2 < 1] = rc('flesh', 110); P[(r2 < .6) & (X + Y < hx + hy + 1)] = rc('flesh', 175)
        L = np.where(P > 0, P, L)
    o = np.where(L > 0, L, o)
    if ey is not None:                                                                   # next to no eyes
        for y in range(ey[1] - 3, ey[1] + 5):
            for x in range(ey[0] - 3, ey[0] + 5):
                if 0 <= x < 64 and m[y, x] and a[y, x] < 224 and VV.PH[a[y, x]][0] > 40 and VV.PH[a[y, x]][1] > 30 and VV.pal[a[y, x]][1] > 110: o[y, x] = rc('velvet', 120)
        o[ey[1] + 1, ey[0] + 1] = rc('ink', 0); o[ey[1] + 1, ey[0]] = rc('ink', 0); o[ey[1], ey[0]] = rc('velvet', 210)
    if k in SNOUT:                                                                       # the star
        nx, ny, g = SNOUT[k]; n = 10 if k == 10 else 7; im = Image.new('L', (64, 64)); d = ImageDraw.Draw(im)
        for q in range(n):
            t = np.radians(q * 360 / n + 12); R = 5 if k == 10 else 4; sx = .75 if k != 10 else 1; d.line([(nx, ny), (nx + R * sx * np.cos(t), ny + R * np.sin(t))], fill=1 if q % 2 else 2, width=1)
            ex, ez = int(round(nx + R * sx * np.cos(t))), int(round(ny + R * np.sin(t))); d.point([(ex, ez)], fill=3)
        d.ellipse([nx - 2, ny - 2, nx + 2, ny + 2], fill=2); d.point([(nx, ny - 1), (nx, ny + 1)], fill=4); q = np.asarray(im)
        for v, c in ((1, rc('gill', 150)), (2, rc('gill', 200)), (3, rc('gill', 245)), (4, rc('gill', 10))): o[q == v] = c
    return o


def under(k):
    """While it is down there: a heap of broken salt, the star and two claws of it showing, or nothing but the salt from behind."""
    back = k % 2; p = k // 2; r = np.random.RandomState(40 + p % 3); o = np.zeros((64, 64), 'uint8'); cx = 31 + (0, 1, 0, 2, 4, 0)[p]; H = (13, 14, 15, 18, 17, 10)[p]
    for x in range(64):                                                                  # the heap
        u = abs(x - cx) / 24
        if u >= 1: continue
        t = int(61 - H * (1 - u ** 1.7) + (x * 7) % 3 - 1)
        for y in range(max(0, t), 62): o[y, x] = rc('velvet', 60) if (x * 3 + y * 5) % 17 == 0 else rc('salt', 235 - 7 * (y - t) - 60 * u * (x > cx))
    for q in range(11):                                                                  # and the blocks lying in it
        bx, by, w = int(cx + r.uniform(-20, 20)), 0, r.randint(3, 6); by = int(61 - H * (1 - min(1, abs(bx - cx) / 24) ** 1.7) * r.uniform(.35, 1.05))
        b = poly([(bx - w, by), (bx - 1, by - w), (bx + w, by - 1), (bx + w - 1, by + w - 1), (bx - w + 1, by + w)], lambda x, y: ('salt', 255 if x + y < bx + by - 1 else 170 if x < bx + 2 else 95))
        b = outline(b, 'salt', 30); b[62:] = 0; o = np.where(b > 0, b, o)
    if not back and p != 5:
        nx, ny = cx + 12, 61 - H + 3
        for hx in (nx - 13, nx + 8):
            for e in (-3, 0, 3):
                for t in range(6): o[ny + 6 - t, hx + e + (t > 3)] = rc('horn', 250 - 22 * (5 - t)); o[ny + 6 - t, hx + e + (t > 3) + 1] = rc('velvet', 0)
        for q in range(7):
            t = np.radians(q * 360 / 7 + 12)
            for R in (2, 3, 4): o[int(round(ny + R * np.sin(t))), int(round(nx + .8 * R * np.cos(t)))] = rc('gill', 150 + 25 * R)
        o[ny - 1:ny + 2, nx - 1:nx + 2] = rc('gill', 200); o[ny, nx] = rc('gill', 10)
    return o


LAMP = {0: (41, 7), 2: (39, 9), 4: (40, 9), 6: (32, 16), 8: (54, 6), 10: (46, 8), 1: (20, 7), 3: (21, 9), 5: (20, 9), 7: (30, 16), 9: (8, 7), 11: (18, 9), 12: (39, 15), 13: (22, 17), 14: (36, 14), 15: (18, 14)}
def false_lamp(k, a, out=False):
    def f(x, y, h, s, v, l):
        if (h > 195 or h < 12) and s > 60: return 'fin', l * 1.05
        if 105 <= h < 140 and s > 60: return 'bellyf', l * .95                          # its belly
        return 'abyss', l * .9
    b = recol(a, f); x0, x1, y0, y1 = bbox(a); hx, hy = LAMP.get(k, LAMP[k % 2]); d = -1 if k % 2 else 1; o = np.zeros((64, 64), 'uint8')
    # the stalk goes up from its brow and hangs over in front
    P = [(hx, hy + 5), (hx + d * 1, hy - 1), (hx + d * 5, hy - 4), (hx + d * 10, hy - 3), (hx + d * 13, hy + 1)]
    im = Image.new('1', (64, 64)); ImageDraw.Draw(im).line([(int(p), max(0, int(q))) for p, q in P], fill=1, width=2); st = np.asarray(im); o[st] = rc('abyss', 150)
    lx, ly = P[-1][0], max(2, P[-1][1]) + 4; lx = min(58, max(5, lx)); g = np.zeros((64, 64), 'uint8')
    for y in range(64):
        for x in range(64):
            if abs(x - lx) <= 4 and abs(y - ly) <= 5: g[y, x] = rc('iron', 60) if abs(x - lx) == 4 or abs(y - ly) == 5 else rc('abyss', 190 if x - lx == y - ly - 1 else 70) if out else rc('straw', 255 if (x - lx) ** 2 + (y - ly) ** 2 < 6 else 205)
            elif abs(x - lx) <= 2 and y == ly - 6: g[y, x] = rc('iron', 120)
    return stack(b, o, g)


def thatch(k, a):
    def f(x, y, h, s, v, l):
        if 15 <= h < 40 and s > 140 and v > 120: return 'straw', l * 1.1                # its ruff and the ends of its wings
        if h >= 150 and s > 60: return 'steel', l * 1.05                                # bill and claws
        if s < 45 and v > 130: return 'pale', l
        return 'soot', l * 1.02
    b = recol(a, f); r = np.random.RandomState(9); m = a > 0; H = np.array([VV.PH[i] if i < 224 else (0, 0, 0) for i in range(256)])[a]; x0, x1, y0, y1 = bbox(m); o = b.copy()
    dark = m & (H[..., 1] > 45) & (H[..., 0] > 20) & (H[..., 0] < 70) & (Y > y0 + 14) & (Y < y1 - 14); ys, xs = np.nonzero(dark)
    for q in r.permutation(len(ys))[:26 if len(ys) else 0]:                             # bundles of a roof, stuck through its feathers and hanging down
        x, y, L, s = xs[q], ys[q], r.randint(7, 13), r.uniform(-.7, .7)
        for t in range(L):
            px, py = int(x + s * t), y + t
            if 0 <= px < 64 and py < 62: o[py, px] = rc('straw', 245 - 14 * t if q % 3 else 150); 
            if 0 <= px + 1 < 64 and py < 62 and o[py, px + 1] and t > 1: o[py, px + 1] = rc('straw', 40)
    return o


def baker(k, a):
    def f(x, y, h, s, v, l):
        if 45 <= h < 120 and s > 60: return 'cream', l * 1.35                           # throat and belly
        if 130 <= h < 200 and s > 60: return ('ink', 20) if y < 54 else ('cream', l)    # eyes black and small, its nails pale
        if (h > 225 or h < 12) and s > 165 and y > 20: return 'gill', l * 1.45                     # the feathered gills
        return 'mud', l * 1.12
    b = recol(a, f); o = b.copy(); m = a > 0; x0, x1, y0, y1 = bbox(m)
    for x in range(64):                                                                 # flour still on its back
        c = np.nonzero(m[:, x])[0]
        if len(c) and c[0] < y1 - 10 and x % 9 < 6 and k not in (8, 9, 10, 11):
            for t in range(1, 3):
                if c[0] + t < 64 and m[c[0] + t, x]: o[c[0] + t, x] = rc('pale', 250 - 25 * t)
    return o


HUNTS = (('crawler', wheelback, 'wheelback'), ('bear', digger, 'digger'), ('winged_dragon', false_lamp, 'false_lamp'), ('vulture', thatch, 'old_thatch'), ('serpent', baker, 'baker'))
IN_GAME = ('wheelback', 'digger', 'false_lamp', 'old_thatch', 'baker')


def road_cart():
    """The cart as it lies upside down by the Eldermere road: 32 pixels, for the field."""
    c = cart(31, 24, False); o = np.zeros((32, 32), 'uint8')
    for y in range(32):
        for x in range(32): o[y, x] = c[min(63, 10 + int(y * 1.55)), min(63, 6 + int(x * 1.6))]
    return o


def field_things():
    """What stands in the field for each of the later four (sprites 771 to 774): the heap, the lamp over the water, the nest of roofs, the newt."""
    def small(a, t):                                                                     # half size (the newt is there as large as it is): of each two by two the dot that differs least from the four
        o = np.zeros((32, 32), 'uint8'); P = np.array([VV.pal[i] if i < 224 else (0, 0, 0) for i in range(256)], float)
        for y in range(32):
            for x in range(32):
                q = a[2 * y:2 * y + 2, 2 * x:2 * x + 2].ravel(); q = q[q > 0]
                if len(q) > 1: c = P[q]; o[y, x] = q[((c - c.mean(0)) ** 2).sum(1).argmin()]
        ys = np.nonzero(o.any(1))[0]; return np.roll(o, 24 - ys.max(), 0) if len(ys) else o
    heap = small(under(0), 0); newt = baker(0, frames('serpent')[1][0])
    lamp = np.zeros((32, 32), 'uint8')
    for y in range(32):
        for x in range(32):
            if abs(x - 16) <= 4 and abs(y - 11) <= 5: lamp[y, x] = rc('iron', 60) if abs(x - 16) == 4 or abs(y - 11) == 5 else rc('straw', 255 if (x - 16) ** 2 + (y - 11) ** 2 < 7 else 205)
            elif abs(x - 16) <= 2 and y == 5: lamp[y, x] = rc('iron', 120)
            elif 17 <= y <= 25 and abs(x - 16 - (y - 17) // 3) <= 0: lamp[y, x] = rc('abyss', 150)
            elif 25 < y < 29 and ((x - 18) / 7) ** 2 + ((y - 27) / 2) ** 2 < 1: lamp[y, x] = rc('abyss', 60 if y > 26 else 130)
    nest = np.zeros((32, 32), 'uint8'); r = np.random.RandomState(4)
    for y in range(32):
        for x in range(32):
            u, v = (x - 15.5) / 15, (y - 19) / 9
            if u * u + v * v < 1: nest[y, x] = rc('soot', 20) if (u / .62) ** 2 + ((v + .35) / .42) ** 2 < 1 else rc('straw', 60 + 90 * (1 - v) * .9)
    for q in range(60):                                                                  # straw laid every way, and three broken beams
        x, y, s = r.randint(1, 30), r.randint(12, 28), r.uniform(-.6, .6)
        for t in range(6):
            py, px = int(y + s * t), x + t
            if px < 32 and py < 32 and nest[py, px] and VV.pal[nest[py, px]][0] > 60: nest[py, px] = rc('straw', 235 - 20 * t if q % 4 else 30)
    for x0, y0, x1, y1 in ((2, 24, 10, 8), (28, 25, 23, 7), (12, 27, 27, 21)):
        im = Image.new('1', (32, 32)); ImageDraw.Draw(im).line([(x0, y0), (x1, y1)], fill=1, width=2); m = np.asarray(im); nest[m] = rc('wood', 130); e = m & ~np.roll(m, 1, 0); nest[e] = rc('wood', 215)
    nest = np.roll(nest, -4, 0)
    return heap, lamp, nest, newt


if __name__ == '__main__':
    o = Image.new('RGB', (32 * 130, len(HUNTS) * 130), (70, 62, 96))
    for r, (n, f, out) in enumerate(HUNTS):
        w, F = frames(n); G = [f(k, a) for k, a in enumerate(F)]
        if out != 'wheelback':                                                           # nothing runs off the sheet: a pose that touches one side is moved off it
            for k, a in enumerate(G):
                m = a > 0
                if m[:, 0].any() and not m[:, -2:].any(): G[k] = np.roll(a, 1, 1)
                elif m[:, -1].any() and not m[:, :2].any(): G[k] = np.roll(a, -1, 1)
        if out in ('wheelback', 'false_lamp'): G += [f(k, a, True) for k, a in enumerate(F)]
        if out == 'digger': G = G[:12] + [under(k) for k in range(12)]
        for k, a in enumerate(G[:32]): o.paste(Image.fromarray(np.array([VV.pal[i] if i < 224 else (0, 0, 0) for i in range(256)], np.uint8)[a]).resize((128, 128), 0), (k * 130, r * 130), Image.fromarray(((a > 0) * 255).astype('uint8')).resize((128, 128), 0))
        if sys.argv[1:] == ['write'] and out in IN_GAME:
            im = Image.fromarray(np.vstack(G), 'P'); im.putpalette(Image.open(M + n + '.png').getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
    things = field_things(); pal = Image.open(M + 'bear.png').getpalette()
    for i, a in enumerate(things):
        im = Image.fromarray(a, 'P'); im.putpalette(pal)
        if sys.argv[1:] == ['write']: im.save(f'games/tbs/src/graphics/sprite/spr_{771 + i}.png')
    Image.fromarray(np.array([VV.pal[i] if i < 224 else (70, 90, 80) for i in range(256)], np.uint8)[np.where(np.hstack([np.pad(a, ((0, 64 - len(a)), (0, 0))) for a in things]) > 0, np.hstack([np.pad(a, ((0, 64 - len(a)), (0, 0))) for a in things]), 255)]).resize((960, 384), 0).save('/tmp/play/things.png')
    o.save('/tmp/play/hunts.png')
