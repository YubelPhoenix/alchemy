#!/usr/bin/env python3
"""The town forge: a town out of whole pieces of the original games, on land that is bent pixel by pixel.

A town is a small module (mournhollow.py is one) that says where things go; this one knows how they are drawn and refuses what the
author has sent back before: two pictures running into each other, a door nobody can reach, a house standing in a road or on a stair,
a path with square corners, ground that is open but cannot be walked to.

    whole(map, box)            a thing without the ground it stood on      map is a number of The Broken Seal's or ('ours', name)
    Land(w, h, seed)           plan(), paint(), and the masks they leave behind
    settle(...)                walls read off the picture, then checked"""
import sys
from pathlib import Path
import colorsys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, label
import deepberth as D
from tla_import import MAPS
from tla_pieces import Canvas, pack
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'tools/qa'))
over, lone, recolour = D.over, D.lone, D.recolour
_maps, _views, _ground = {}, {}, {}
WEARS = {3: {4: 17, 8: 17}}                                            # Vale's houses in the colours of Vault's: the same tiles, so a town may have both for little more than one
CORNER = [0, 0]                                                       # where on its own map the last piece's corner was


def view(m):
    """A whole map of The Broken Seal (a number) or of ours (its name) as it is drawn, RGBA, without its animation."""
    if m not in _views and isinstance(m, str): _views[m] = np.array(Image.open(Path(__file__).parent / 'frozen' / m).convert('RGBA'))      # a picture kept from a map that is gone
    if m not in _views:
        import seamcheck as S
        if not _maps:
            P = S.viewer.Project(str(S.ROOT)); _maps.update({n: d for n, d in S.maps(P, False)}); _maps['ours'] = {n: d for n, d in S.maps(P)}
        d = _maps[f'Field_Map{m:03d}'] if isinstance(m, int) else _maps['ours'][m[0]]; W, H = S.size(d); a = S.Pictures(d); pal = np.array(d['palette'], np.uint8).reshape(-1, 3).copy()
        for row, n in WEARS.get(m, {}).items(): pal[row * 16:row * 16 + 16] = np.array(_maps[f'Field_Map{n:03d}']['palette'], np.uint8).reshape(-1, 3)[row * 16:row * 16 + 16]
        im = np.zeros((H * 16, W * 16, 4), np.uint8)
        for l in sorted((0, 1, 2) if isinstance(m, int) else m[1], key=lambda l: -d['header'][4 + l]):
            for z, x in np.ndindex(H, W):
                p = a.at(l, x, z); on = p > 0; q = im[z * 16:z * 16 + 16, x * 16:x * 16 + 16]; q[on, :3] = pal[np.minimum(p, len(pal) - 1)][on]; q[on, 3] = 255
        _views[m] = im
    return _views[m]


def bare(m, samples):
    """Which colours are that map's grass and the shade on it: read from places where there is nothing else."""
    _ground[m] = {tuple(c) for x0, y0, x1, y1 in samples for c in np.unique(view(m)[y0:y1, x0:x1, :3].reshape(-1, 3), axis=0) if (lambda h, l, q: .17 < h < .56 and q > .25)(*colorsys.rgb_to_hls(*(int(v) / 255 for v in c)))}


def on_squares(a, x0, y0):
    """The picture with open room round it, so that it keeps to the sixteen pixel squares it was drawn on: only then do its tiles repeat as they did there."""
    y, x = np.nonzero(a[..., 3]); l, t = (x0 + int(x.min())) // 16 * 16, (y0 + int(y.min())) // 16 * 16; e, b = -(-(x0 + int(x.max()) + 1) // 16) * 16, -(-(y0 + int(y.max()) + 1) // 16) * 16
    out = np.zeros((b - t, e - l, 4), np.uint8); q = a[y.min():y.max() + 1, x.min():x.max() + 1]; u, v = x0 + int(x.min()) - l, y0 + int(y.min()) - t; out[v:v + q.shape[0], u:u + q.shape[1]] = q; CORNER[:] = l, t; return out


def whole(m, box, rub=(), extra=lambda c: False, scraps=False, through=False):
    """The thing in this box (pixels), without what reaches the box's rim in the colours of the ground. `rub` are rectangles of the box to clear first."""
    x0, y0, x1, y1 = box; a = view(m)[y0:y1, x0:x1].copy()
    for u0, v0, u1, v1 in rub: a[v0:v1, u0:u1] = 0
    g = _ground.get(m, set()); flat = [tuple(c) for c in a[..., :3].reshape(-1, 3)]; soil = np.array([c in g or extra(c) for c in flat]).reshape(a.shape[:2]) | (a[..., 3] == 0)
    ids, _ = label(np.pad(soil, 1, constant_values=True)); a[(ids == ids[0, 0])[1:-1, 1:-1]] = 0; a[soil & through] = 0; a = a if scraps else lone(a)
    return on_squares(a, x0, y0)


def shades(m, box, hue, light, sat, spread=(.88, .96, 1.03, 1.12)):
    """A square of a map's own ground in four shades of another colour."""
    x0, y0, x1, y1 = box; a = view(m)[y0:y1, x0:x1, :3].astype(float) @ (.3, .59, .11); lo, hi = np.percentile(a, (2, 98)); level = np.clip(((a - lo) / max(1, hi - lo) * 4).astype(int), 0, 3)
    return np.array([[int(round(255 * v / 8)) * 8 for v in colorsys.hls_to_rgb(hue, light * k, sat)] for k in spread], np.uint8)[level]


def near(X, Z, lines):
    """how far every pixel is from the edge of a way: lines of (x, z, half width)"""
    far = np.full(X.shape, 99.)
    for line in lines:
        for (x0, z0, r0), (x1, z1, r1) in zip(line, line[1:]):
            t = np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); far = np.minimum(far, np.hypot(X - x0 - t * (x1 - x0), Z - z0 - t * (z1 - z0)) - r0 - t * (r1 - r0))
    return far


def bend(points):
    """a smooth line through (x, z) points"""
    from scipy.interpolate import PchipInterpolator
    x, z = zip(*points); return PchipInterpolator(x, z, extrapolate=True)


class Town:
    def __init__(self, w, h, seed):
        self.w, self.h = D.W, D.H = w, h; D.GLOW = np.zeros((h * 16, w * 16), bool); self.Z, self.X = np.mgrid[:h * 16, :w * 16] / 16 + 1 / 32; n = np.random.default_rng(seed)
        noise = lambda q: (lambda a: a / a.std())(gaussian_filter(n.standard_normal(self.X.shape), q)); self.slow, self.quick, self.fine = noise(30), noise(9), noise(2.2)
        self.low = np.zeros((h * 16, w * 16, 4), np.uint8); self.high = np.zeros_like(self.low); self.wall = np.zeros((h * 16, w * 16), bool); self.ways = self.wall.copy(); self.steps = np.zeros((h, w), bool); self.stood = []; self.soft = []

    def fill(self, mask, tile):
        a, b = tile.shape[:2]; self.low[mask] = np.dstack([np.tile(tile, (self.h * 16 // a + 1, self.w * 16 // b + 1, 1))[:self.h * 16, :self.w * 16], np.full(mask.shape, 255, np.uint8)])[mask]

    def edge(self, inside, colour, wide=1.6, below=False):
        """a line of shade along the rim of a kind of ground"""
        m = inside & (distance_transform_edt(inside) < wide)
        if below: m &= ~np.roll(inside, -1, 0) | ~np.roll(inside, -2, 0)
        self.low[m] = colour

    def soften(self, mask, waver=1):
        """The same patch with an edge made of few tiles: its shape is read every eight pixels and drawn round between them, with a waver that repeats."""
        H, W = self.h * 2, self.w * 2; at = lambda n, m: np.clip(np.arange(n + 1) * 8, 0, m - 1); c = gaussian_filter(mask.astype(float), 2.5)[np.ix_(at(H, H * 8), at(W, W * 8))] > .5; c = c.astype(float)
        z, x = np.mgrid[:H * 8, :W * 8]; i, j, v, u = z // 8, x // 8, (z % 8 + .5) / 8, (x % 8 + .5) / 8
        f = c[i, j] * (1 - v) * (1 - u) + c[i, j + 1] * (1 - v) * u + c[i + 1, j] * v * (1 - u) + c[i + 1, j + 1] * v * u
        return f + waver * (.13 * np.sin((x + .5) * np.pi / 8) * np.cos((z + .5) * np.pi / 8) + .10 * np.sin((x + 3 * z) * np.pi / 8)) > .5

    def cliff(self, line, strip):
        """A ledge: the game's own wall of rock, let down column by column. It climbs by eight pixels in eight or not at all, so its tiles repeat."""
        n = self.w * 2; want = [line(k / 2.) * 16 for k in range(n + 1)]; y = [round(want[0] / 8) * 8]
        for k in range(1, n + 1):
            d = want[k] - y[-1]; y.append(y[-1] + (8 if d > 5 else -8 if d < -5 else 0))
        at = np.array([y[c // 8] + (y[c // 8 + 1] - y[c // 8]) * (c % 8) // 8 for c in range(n * 8)])
        for c, y in enumerate(at):
            s = strip[:, c % strip.shape[1]]; on = s[:, 3] > 0; ys = np.arange(len(s)) + y; ok = on & (ys >= 0) & (ys < self.h * 16); self.low[ys[ok], c] = s[ok]; self.wall[ys[ok], c] = True
            foot = slice(max(0, y + len(s)), max(0, min(self.h * 16, y + len(s) + 5))); self.low[foot, c, :3] = (self.low[foot, c, :3] * .72).astype(np.uint8) & 248
        self.top = at; return at

    def stairs(self, a, x, wide=2):
        """steps in one straight flight down the ledge at column x"""
        y0 = int(self.top[x * 16:(x + wide) * 16].min()) // 8 * 8; y1 = -(-(int(self.top[x * 16:(x + wide) * 16].max()) + 36) // 8) * 8; over(self.low, a[np.arange(y1 - y0) % a.shape[0]], x * 16, y0)
        self.steps[y0 // 16:-(-y1 // 16), x:x + wide] = True; self.wall[y0 - 8:y1, x * 16:(x + wide) * 16] = False

    def stand(self, kind, a, x, z, shade=True, middle=None):
        """x, z: the pixel where its foot rests; `middle` is the column of the picture that comes there (a door), or its middle"""
        self.stood.append((kind, a, round((x - (a.shape[1] // 2 if middle is None else middle)) / 16) * 16, round((z - a.shape[0]) / 16) * 16, shade))

    def lay(self):
        """Everything that stands, back to front, with its shade on the ground; and nothing may run into anything else."""
        H, W = self.h * 16, self.w * 16; seen = np.zeros((H, W), int); names = ['']; wrong = []
        for kind, a, x, y, shade in self.stood:
            m = np.zeros((H, W, 4), np.uint8); over(m, a, x, y); m = m[..., 3] > 0; hit = np.bincount(seen[m], minlength=1); loose = kind == 'wood'
            bad = [(names[k], int(v)) for k, v in enumerate(hit) if k and v > 14 and not (loose and names[k].startswith('wood'))]
            if bad: wrong.append((kind, x // 16, y // 16, bad))
            if kind.startswith('house'):
                foot = m.copy(); foot[:y + a.shape[0] * 2 // 3] = False
                if (foot & self.wall).sum() > 20 or (m & np.kron(self.steps, np.ones((16, 16), bool))).sum() > 10: wrong.append((kind, 'on the ledge or the stairs'))
            names.append(f'{kind} {x // 16},{y // 16}'); seen[m] = len(names) - 1
        for q in wrong: print('RUNS INTO', q)
        for kind, a, x, y, shade in self.stood:
            if not shade: continue
            m = np.zeros((H, W, 4), np.uint8); q = a.copy(); q[:q.shape[0] * (1 if kind.startswith('house') else 2) // 3] = 0
            for u in range(0, 11 if kind.startswith('house') else 5, 2): over(m, q, x + u, y + u // 3)
            m = m[..., 3] > 0; self.low[m, :3] = (self.low[m, :3] * .70).astype(np.uint8) & 248
        for kind, a, x, y, shade in sorted(self.stood, key=lambda q: q[3] + q[1].shape[0]): over(self.high, a, x, y)
        self.drawn = seen; return wrong

    def free(self, x, y, a, room=0):
        """is there nothing yet where this picture would stand"""
        x0, y0 = int(x - a.shape[1] // 2), int(y - a.shape[0]); return not any(x0 - room < b + q.shape[1] and b - room < x0 + a.shape[1] and y0 - room < c + q.shape[0] and c - room < y0 + a.shape[0] for _, q, b, c, _ in self.stood)

    def settle(self, doors, exits, events, start, blocked=()):
        """255 is solid. Nothing is solid without a picture on it, nothing drawn is walked through, and every door is reached."""
        W, H = self.w, self.h; ev = np.full((H, W), 255); cell = lambda m: m.reshape(H, 16, W, 16).mean((1, 3)); wall = cell(self.wall); tree, thing = np.zeros((H * 16, W * 16, 4), np.uint8), np.zeros((H * 16, W * 16, 4), np.uint8); trunk = np.zeros((H, W), bool)
        for kind, a, x, y, _ in self.stood:                          # the tips of leaves stop nobody; a trunk does, and so does whatever has corners
            leafy = kind.startswith(('wood', 'pine', 'oak', 'bare')); dead = kind.startswith('bare')
            if not dead: over(tree if leafy else thing, a, x, y)         # a dead tree is its trunk: one goes behind the twigs, and its shade is drawn with it
            if leafy:
                last = int(np.nonzero(a[..., 3].any(1))[0][-1]); foot = np.nonzero(a[max(0, last - 7):last + 1, :, 3].any(0) if not dead else a[last - 13:last - 7, :, 3].any(0))[0]; f = (y + last) // 16
                part = np.bincount(np.maximum(0, (x + foot) // 16)); solid_ = [c for c in range(len(part)) if part[c] >= max(3, .38 * len(foot))] or [int(part.argmax())]
                for c in solid_:                             # the squares the trunk is in, not the one with a root or two (the author: what looks walkable is)
                    if 0 <= c < W and 0 <= f < H: trunk[f, c] = True
        ev[(cell(tree[..., 3] > 0) < .44) & ~trunk & (cell(thing[..., 3] > 0) < .2) & ((wall < .16) | self.steps)] = 0; ev[[0, H - 1]] = 255; ev[:, [0, W - 1]] = 255
        for x, z in blocked: ev[z, x] = 255
        for n, (x, z) in doors.items(): ev[z, x] = n; ev[z, x - 1] = ev[z, x + 1] = 255; ev[z + 1, x] = 0
        for n, squares in list(exits.items()) + list(events.items()):
            for x, z in squares: ev[z, x] = n
        seen = {start}; todo = [start]
        while todo:
            x, z = todo.pop()
            for q in ((x + 1, z), (x - 1, z), (x, z + 1), (x, z - 1)):
                if q not in seen and 0 <= q[0] < W and 0 <= q[1] < H and ev[q[1], q[0]] != 255:
                    seen.add(q)
                    if ev[q[1], q[0]] == 0: todo.append(q)
        lost = [(int(ev[z, x]), int(x), int(z)) for z, x in np.argwhere((ev != 255) & (ev != 0)) if (x, z) not in seen]; shut = [(int(x), int(z)) for z, x in np.argwhere(ev == 0) if (x, z) not in seen]
        print('ground nobody can reach', len(shut), shut[:14])
        if lost: print('SHUT OUT', lost)
        for x, z in shut: ev[z, x] = 255
        self.ev, self.lost = ev, lost; return ev

    def count(self):
        n = lambda a: len({min(q[::u, ::v].tobytes() for u in (1, -1) for v in (1, -1)) for q in (a * (a[..., 3:] > 0)).reshape(self.h * 2, 8, self.w * 2, 8, 4).swapaxes(1, 2).reshape(-1, 8, 8, 4)}); return n(self.low), n(self.high)

    def picture(self, name, k=2):
        im = self.low[..., :3].copy(); m = self.high[..., 3] > 0; im[m] = self.high[m][:, :3]
        Image.fromarray(im).resize((self.w * 16 * k, self.h * 16 * k), 0).save(name); D.overlay(im, self.ev, name.replace('.png', '_walk.png'), 1)

    def write(self, folder, label_, note, doors, thick=(), total=1498, rows=14, png=None, art=None):
        for x, z in doors.values():                                  # a door is behind whoever stands in it
            q = np.s_[z * 16 - 16:z * 16 + 16, x * 16:x * 16 + 16]; m = self.high[q][..., 3] > 0; self.low[q][m] = self.high[q][m]; self.high[q] = 0
        D.sink(self.low, self.high, self.ev); n = self.count(); print('tiles needed', n); low, high = (self.low, self.high) if n[0] <= 1010 and sum(n) <= 1530 else D.balance(self.low, self.high, total); c = Canvas(self.w, self.h); c.event = self.ev
        for x, z in thick: c.shape[z][x] = (0, 16, 0, 0)              # a thing to be examined: it stands in the way by its height
        found = []                                                   # the palettes come out better or worse with where the sorting starts: the best of eight
        for seed in range(8): c.tiles = D.tiles(low, high, rows, seed=seed); found.append((D.Mixed.error, seed))
        c.tiles = D.tiles(low, high, rows, seed=min(found)[1])
        if png: Image.fromarray(D.picture(c, np.zeros((self.h * 16, self.w * 16, 3), np.uint8))).resize((self.w * 32, self.h * 32), 0).save(png)
        print(pack(c, folder, label_, note, (D.Mixed, D.source(91)), recolour=lambda key, n, v: list(v), split=True))
        if art:                                                     # a town that takes an older one's place keeps the names its art goes by
            f = MAPS / folder / 'map.s'; f.write_text(f.read_text().replace(label_ + '_Palette', art + 'Palette').replace(label_ + '_Tiles', art + 'Tiles'))
            for old in ('blend.tsv', 'tileset_anims.tsv'): (MAPS / folder / old).unlink(missing_ok=True)
