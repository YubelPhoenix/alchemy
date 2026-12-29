"""The five hunted creatures, each on a real sheet with every pose of its own and something of its own built onto it: Wheelback (a crab that wears a grain cart),
the Dikeworm (eats the salt wall), the False Lamp (a deep fish with a harbour lamp on its brow), Old Thatch (a huge bird with torn roofs in its feathers) and
the one in the bakery (a mud newt with flour on its back). Run with `write` to save the sheets; the picture goes to /tmp/play/hunts.png."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); from palettes import *
from drains import M, frames
VV.R.update(wood=[(40, 20, 16), (104, 60, 36), (168, 112, 64), (232, 192, 128)], iron=[(16, 16, 32), (56, 56, 80), (112, 116, 144), (208, 212, 224)], straw=[(72, 44, 16), (152, 104, 40), (216, 176, 80), (255, 240, 168)],
            shellred=[(48, 8, 24), (128, 32, 40), (208, 88, 64), (255, 192, 144)], pale=[(64, 56, 80), (144, 132, 144), (208, 200, 196), (255, 252, 240)], salt=[(72, 96, 136), (152, 176, 208), (216, 232, 248), (255, 255, 255)],
            abyss=[(8, 12, 32), (32, 40, 80), (64, 84, 128), (136, 164, 192)], fin=[(56, 8, 40), (136, 32, 72), (208, 88, 112), (255, 184, 176)], bellyf=[(72, 48, 64), (152, 112, 112), (216, 184, 160), (255, 240, 216)],
            worm=[(56, 40, 72), (140, 108, 128), (212, 184, 180), (255, 244, 224)], soot=[(24, 16, 32), (72, 56, 80), (136, 112, 136), (208, 192, 208)], mud=[(40, 24, 24), (96, 64, 48), (152, 112, 80), (216, 184, 144)], gill=[(80, 16, 56), (168, 48, 96), (232, 112, 144), (255, 200, 208)], cream=[(96, 72, 64), (176, 144, 120), (232, 208, 176), (255, 248, 232)])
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


def wheelback(k, a):
    def f(x, y, h, s, v, l):
        if (h > 225 or h < 12) and s > 90: return 'shellred', l * 1.15
        if 100 < h < 190 and s > 90: return 'straw', 230                                # its eyes
        return 'shellred', l * .8
    b = recol(a, f); x0, x1, y0, y1 = bbox(a); cx, back = (x0 + x1) / 2, k % 2
    top = {0: 24, 1: 24, 2: 25, 3: 25, 4: 25, 5: 25, 6: 27, 7: 27, 8: 26, 9: 26, 10: 21, 11: 21}[k]
    c = cart(cx + (3 if back else -3), top - (2 if k in (10, 11) else 4), back, 3 if k in (8, 9) else -2 if k in (6, 7) else 0)
    return np.where(c > 0, c, b)


def big(a):
    """A 32-pixel sheet at twice the size, its steps rounded (Scale2x)."""
    p = np.pad(a, 1, mode='constant'); c = p[1:-1, 1:-1]; u, d, l, r = p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]; o = np.zeros((64, 64), 'uint8'); ok = (u != d) & (l != r)
    o[::2, ::2] = np.where(ok & (l == u), l, c); o[::2, 1::2] = np.where(ok & (u == r), r, c); o[1::2, ::2] = np.where(ok & (l == d), l, c); o[1::2, 1::2] = np.where(ok & (d == r), r, c); return o


def dikeworm(k, a):
    a = big(a); m = a > 0; o = np.zeros((64, 64), 'uint8'); H = np.array([VV.PH[i] if i < 224 else (0, 0, 0) for i in range(256)])[a]; red = m & ((H[..., 0] < 20) | (H[..., 0] > 235)) & (H[..., 1] > 90)
    x0, x1, y0, y1 = bbox(red); back, ball = k % 2, k in (8, 9, 10, 11); body = np.zeros_like(m); E = []
    for y in range(y0, y1 + 1):                                                         # its body whole, without the eyes and the horns
        xs = np.nonzero(red[y])[0]; E.append((xs.min(), xs.max()) if len(xs) else E[-1])
    E = np.array(E, float); wide = np.array([np.max(E[max(0, i - 3):i + 4, 1]) for i in range(len(E))]); thin = np.array([np.min(E[max(0, i - 3):i + 4, 0]) for i in range(len(E))])
    sm = lambda v: np.convolve(np.pad(v, 3, mode='edge'), np.ones(7) / 7, 'valid')
    if not ball: E = np.stack([sm(thin), sm(wide)], 1); E[0] += (4, -4); E[1] += (2, -2)
    if ball: E = np.array([((x0 + x1) / 2 - w, (x0 + x1) / 2 + w) for w in ((x1 - x0) / 2 * np.sqrt(np.clip(1 - ((np.arange(len(E)) - (len(E) - 1) / 2) / (len(E) / 2)) ** 2, .02, 1)))])
    for i, (l, r) in enumerate(E): body[y0 + i, max(0, int(round(l))):min(64, int(round(r)) + 1)] = True
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for y, x in zip(*np.nonzero(body)):
        l0, r0 = E[y - y0]; u = (x - l0) / max(1, r0 - l0); r = ((x - cx) ** 2 + (y - cy) ** 2) ** .5
        ring = (r + 1.2 * np.arctan2(y - cy, x - cx)) % 7 if ball else (y + int(4 * (1 - (2 * u - 1) ** 2))) % 7
        light = 250 - 330 * abs(u - .36) ** 1.6 - (95 if int(ring) == 6 else 35 if int(ring) == 5 else 0) - (0 if ball else (y - y0) * .6)
        o[y, x] = rc('worm', light)
    o = outline(o, 'worm', 0)

    def salt(px, py, g, L, w):                                                          # a crystal grown out of it at (px, py), pointing along g
        c, s = np.cos(g), np.sin(g); t = [(px - w * s, py + w * c), (px + L * .7 * c - w * s, py + L * .7 * s + w * c), (px + L * c, py + L * s), (px + L * .6 * c + w * s, py + L * .6 * s - w * c), (px + w * s, py - w * c)]
        return outline(poly(t, lambda x, y: ('salt', 255 if (x - px) * s - (y - py) * c > 0 else 150)), 'salt', 40)
    if ball:
        for t in range(5): g = np.radians(t * 72 + k * 31); q = salt(cx + 14 * np.cos(g), cy + 14 * np.sin(g), g, 12, 3); o = np.where(o > 0, o, q)
        return o
    d = -1 if back else 1; at = lambda y, side: E[y - y0][1 if side * d > 0 else 0]
    for dy, g, L, w in ((5, -115, 12, 3), (11, -140, 13, 3), (19, -155, 9, 2.5), (27, -150, 11, 3), (35, -160, 7, 2)):
        y = y0 + dy
        if y < y1 - 4: g = np.radians(g if d > 0 else -180 - g); o = np.where(o > 0, o, salt(at(y, -1) + 2 * d, y, g, L, w))
    if not back:                                                                        # a round mouth with teeth all the way round
        my = y0 + (20 if k == 6 else 11); l0, r0 = E[my - y0]; mx = r0 - 8
        for y in range(64):
            for x in range(64):
                r = (((x - mx) / 8.5) ** 2 + ((y - my) / 9) ** 2) ** .5
                if r < 1: o[y, x] = rc('gill', 225 if y < my else 150) if r > .84 else rc('salt', 255) if r > .5 and int(np.degrees(np.arctan2(y - my, x - mx)) // 20) % 2 else rc('gill', 25)
    for q, (p, L, w) in enumerate(((-15, 7, 4), (-9, 5, 4), (12, 5, 4), (17, 8, 4), (4, 4, 5), (-3, 3, 5))):  # the broken wall where it comes up
        c = salt(cx + p, 63, np.radians(-90 + p * 1.6), L + 3, w); o = np.where(c > 0, c, o)
    return o


LAMP = {0: (41, 7), 2: (39, 9), 4: (40, 9), 6: (32, 16), 8: (54, 6), 10: (46, 3), 1: (20, 7), 3: (21, 9), 5: (20, 9), 7: (30, 16), 9: (8, 7), 11: (18, 4)}
def false_lamp(k, a):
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
            if abs(x - lx) <= 4 and abs(y - ly) <= 5: g[y, x] = rc('iron', 60) if abs(x - lx) == 4 or abs(y - ly) == 5 else rc('straw', 255 if (x - lx) ** 2 + (y - ly) ** 2 < 6 else 205)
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


HUNTS = (('crawler', wheelback, 'wheelback'), ('red_worm', dikeworm, 'dikeworm'), ('winged_dragon', false_lamp, 'false_lamp'), ('vulture', thatch, 'old_thatch'), ('serpent', baker, 'baker'))
if __name__ == '__main__':
    o = Image.new('RGB', (12 * 130, len(HUNTS) * 130), (70, 62, 96))
    for r, (n, f, out) in enumerate(HUNTS):
        w, F = frames(n); G = [f(k, a) for k, a in enumerate(F)]
        for k, a in enumerate(G[:12]): o.paste(Image.fromarray(np.array([VV.pal[i] if i < 224 else (0, 0, 0) for i in range(256)], np.uint8)[a]).resize((128, 128), 0), (k * 130, r * 130), Image.fromarray(((a > 0) * 255).astype('uint8')).resize((128, 128), 0))
        if sys.argv[1:] == ['write']:
            im = Image.fromarray(np.vstack(G), 'P'); im.putpalette(Image.open(M + n + '.png').getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
    o.save('/tmp/play/hunts.png')
