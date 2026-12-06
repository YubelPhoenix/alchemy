#!/usr/bin/env python3
"""Cavern brush: natural caves learned from Golden Sun's own cave maps.

    python3 cavern.py learn MAP [MAP...] [--json OUT]          what the model learned (pattern counts, coverage)
    python3 cavern.py selftest MAP                             resynthesize MAP from its own layout; % cells identical
    python3 cavern.py demo MAP [MAP...] --png OUT [--seed N]   a new cave from those maps' art (static preview)

Golden Sun's caves are built the same way everywhere (Goma Cave, map_021/022/024): flat floor at height 0, a one-cell
ring of raised rock at height 4 round it (diagonal shapes at the corners), blocked cells for water and rock inside, and
void beyond. The picture of a cell depends on the layout round it, shifted by the projection (raised rock is drawn two
rows north of its collision). So the brush classifies every collision cell of the source maps as floor, ring, water or
void, and learns, for each screen cell, the pictures (all three layers) that native maps draw over each neighbourhood
of classes (a window round the cell, reaching four rows south for the projection). A new cave is a floor mask: the
ring and void follow from it, each ring cell takes the corner shape native caves use for its neighbourhood, and each
screen cell takes native pictures for the same neighbourhood, backing off to smaller windows where the sources never
showed that exact layout. Learned from one tileset family, so the result is drawn entirely with that tileset's own
tiles and animations (water keeps its animation).

Evidence: STATIC. The pictures are native tiles in native arrangements; the collision follows the native rule.
"""
import argparse, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab  # noqa: E402

FLOOR, RING, WATER, VOID = '.', '^', '~', ' '
# Windows (dx range, dy range) from widest to narrowest: the projection reaches south, so they extend further south.
WINDOWS = (((-2, 2), (-2, 4)), ((-1, 1), (-1, 3)), ((-1, 1), (0, 2)), ((0, 0), (0, 2)), ((0, 0), (0, 0)))


_RENDERS = {}


def source_render(src):
    if src.ref not in _RENDERS:
        im, _ = mapfab.project().render(src.row); _RENDERS[src.ref] = im.convert('RGB')
    return _RENDERS[src.ref]


def look(src, x, y):
    """'black', 'water' or 'other' from the cell's rendered pixels."""
    px = list(source_render(src).crop((x * 16, y * 16, x * 16 + 16, y * 16 + 16)).getdata())
    r, g, b = (sum(p[i] for p in px) / len(px) for i in range(3))
    if r + g + b < 40:
        return 'black'
    return 'water' if b > r + 25 and b >= g - 10 else 'other'


def classify(src):
    """Class grid of a native cave map. Collision gives the ring: raised or sloped cells round the walkable floor.
    The floor is what the ring encloses: a flood from the map border over non-ring cells, with gaps of up to two
    cells in the ring (exits, stairs) closed first, never reaches it. Outside the ring a cell is water if its
    picture is water, void otherwise (rock walls and black alike: the picture model tells them apart by distance
    to the ring). Blocked cells (255) inside are water."""
    W, H = src.W, src.H
    ring, wall = set(), set()
    for y in range(H):
        for x in range(W):
            _, b, z = src.cell(0, x, y); r = src.d['shapes'][z]; k = r[0] & 15
            h = r[1] if r[1] < 128 else r[1] - 256
            if b == mapfab.MB_WALL:
                wall.add((x, y))
            elif k not in (0, 14, 15) or h > 0:
                ring.add((x, y))
    shut = set(ring)
    for (x, y) in [(x, y) for x in range(W) for y in range(H)]:
        if (x, y) in ring:
            continue
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            if any((x - dx * i, y - dy * i) in ring for i in (1, 2)) and any((x + dx * i, y + dy * i) in ring for i in (1, 2)):
                shut.add((x, y)); break
    outside = set()
    todo = [(x, y) for x in range(W) for y in (0, H - 1)] + [(x, y) for y in range(H) for x in (0, W - 1)]
    while todo:
        c = todo.pop()
        if c in outside or not (0 <= c[0] < W and 0 <= c[1] < H) or c in shut:
            continue
        outside.add(c)
        todo += [(c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)]
    g = {}
    for y in range(H):
        for x in range(W):
            c = (x, y)
            if c in ring:
                g[c] = RING
            elif c in outside:
                g[c] = WATER if look(src, x, y) == 'water' else VOID
            elif c in wall:
                g[c] = WATER
            else:
                g[c] = FLOOR   # includes closed gap cells that are not ring: the floor of exits
    return g


def key(grid, x, y, win):
    (x0, x1), (y0, y1) = win
    return tuple(grid.get((x + dx, y + dy), VOID) for dy in range(y0, y1 + 1) for dx in range(x0, x1 + 1))


class Model:
    def __init__(self, refs):
        self.refs = list(refs); self.pics = [defaultdict(Counter) for _ in WINDOWS]; self.shapes = defaultdict(Counter)
        self.sources = {}; self.grids = {}
        for ref in self.refs:
            src = mapfab.Source.get(ref); self.sources[ref] = src; g = classify(src); self.grids[ref] = g
            for y in range(src.H):
                for x in range(src.W):
                    cells = tuple(src.cell(li, x, y) for li in range(3))
                    pic = (ref, x, y)
                    for i, win in enumerate(WINDOWS):
                        self.pics[i][key(g, x, y, win)][pic] += 1
                    if g[x, y] == RING:
                        _, b, z = cells[0]
                        self.shapes[key(g, x, y, ((-1, 1), (-1, 1)))][tuple(src.d['shapes'][z])] += 1

    def level(self, grid, x, y):
        """Narrowest-index (widest) window whose layout round (x, y) the sources have shown."""
        for i, win in enumerate(WINDOWS):
            if key(grid, x, y, win) in self.pics[i]:
                return i
        return len(WINDOWS)

    def fits(self, pic, grid, x, y, i):
        ref, sx, sy = pic
        g = self.grids.get(ref)
        return g is not None and (sx, sy) in g and i < len(WINDOWS) and key(g, sx, sy, WINDOWS[i]) == key(grid, x, y, WINDOWS[i])

    def picture(self, grid, x, y, rng, west=None, north=None):
        """A native picture for screen cell (x, y): the widest window the sources know decides which pictures fit;
        among them the one continuing the west or north neighbour's source (the next cell of the same native
        picture) wins, so neighbouring cells come from one coherent native patch wherever the layout allows."""
        i = self.level(grid, x, y)
        if i == len(WINDOWS):
            return None, i
        for prev, (dx, dy) in ((west, (1, 0)), (north, (0, 1))):
            if prev:
                cand = (prev[0], prev[1] + dx, prev[2] + dy)
                if self.fits(cand, grid, x, y, i):
                    return cand, i
        got = sorted(self.pics[i][key(grid, x, y, WINDOWS[i])].items())
        return rng.choices([c for c, _ in got], weights=[n for _, n in got])[0], i

    def ring_shape(self, grid, x, y):
        got = self.shapes.get(key(grid, x, y, ((-1, 1), (-1, 1))))
        return got.most_common(1)[0][0] if got else (0, 4, 0, 0)


def grid_from_mask(floor, water=(), W=None, H=None):
    """Floor cells (and blocked water cells inside) -> full class grid: ring round them, void beyond."""
    floor, water = set(map(tuple, floor)), set(map(tuple, water))
    inside = floor | water
    g = {}
    W = W or max(x for x, _ in inside) + 3; H = H or max(y for _, y in inside) + 3
    for y in range(H):
        for x in range(W):
            c = (x, y)
            if c in water:
                g[c] = WATER
            elif c in floor:
                g[c] = FLOOR
            elif any((x + dx, y + dy) in inside for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                g[c] = RING
            else:
                g[c] = VOID
    return g, W, H


def synthesize(model, grid, W, H, seed=0):
    """{(x, y): ((ref, sx, sy), window index)} pictures and {(x, y): shape row} collision for the ring."""
    rng = random.Random(seed); pics, shapes = {}, {}
    for y in range(H):
        for x in range(W):
            west = pics.get((x - 1, y), (None,))[0]; north = pics.get((x, y - 1), (None,))[0]
            pics[x, y] = model.picture(grid, x, y, rng, west, north)
            if grid[x, y] == RING:
                shapes[x, y] = model.ring_shape(grid, x, y)
    return pics, shapes


def blob_mask(W, H, seed, rooms=4):
    """A test floor mask: overlapping irregular blobs joined by corridors (cellular smoothing)."""
    rng = random.Random(seed); cells = set(); centres = []
    for _ in range(rooms):
        cx, cy, r = rng.randint(6, W - 7), rng.randint(6, H - 7), rng.randint(3, 5)
        centres.append((cx, cy))
        for y in range(cy - r - 1, cy + r + 2):
            for x in range(cx - r - 1, cx + r + 2):
                if (x - cx) ** 2 + (y - cy) ** 2 * 1.3 <= r * r + rng.random() * 4:
                    cells.add((x, y))
    for (ax, ay), (bx, by) in zip(centres, centres[1:]):
        x, y = ax, ay
        while (x, y) != (bx, by):
            x += (bx > x) - (bx < x) if rng.random() < 0.6 else 0
            y += (by > y) - (by < y) if x == bx or rng.random() < 0.5 else 0
            cells |= {(x, y), (x + 1, y), (x, y + 1)}
    for _ in range(2):   # smooth: a cell is floor when most of its neighbours are
        nxt = set()
        for y in range(2, H - 2):
            for x in range(2, W - 2):
                n = sum((x + dx, y + dy) in cells for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                if n >= 5 or ((x, y) in cells and n >= 4):
                    nxt.add((x, y))
        cells = nxt
    return {c for c in cells if 2 <= c[0] < W - 2 and 3 <= c[1] < H - 2}


def render(model, pics, W, H, out):
    """Static preview: each cell's native picture copied from the source map's own render."""
    from PIL import Image
    renders = {}
    im = Image.new('RGB', (W * 16, H * 16))
    for (x, y), (pic, _) in pics.items():
        if pic is None:
            continue
        ref, sx, sy = pic
        if ref not in renders:
            renders[ref] = mapfab_render(ref)
        im.paste(renders[ref].crop((sx * 16, sy * 16, sx * 16 + 16, sy * 16 + 16)), (x * 16, y * 16))
    im.save(out)
    return out


def mapfab_render(ref):
    import tempfile, subprocess
    src = mapfab.Source.get(ref)
    f = Path(tempfile.mkdtemp()) / 'r.png'
    subprocess.run([sys.executable, str(HERE / 'mapfab.py'), 'view', ref, '--rect', f'0,0,{src.W},{src.H}', '--png', str(f),
                    '--plain'], capture_output=True)
    from PIL import Image
    if not f.exists():
        subprocess.run([sys.executable, str(HERE / 'mapfab.py'), 'view', ref, '--rect', f'0,0,{src.W},{src.H}', '--png', str(f)],
                       capture_output=True)
    return Image.open(f).convert('RGB')


def selftest(ref):
    m = Model([ref]); src = m.sources[ref]; g = classify(src)
    pics, _ = synthesize(m, g, src.W, src.H)
    same = sum(1 for (x, y), (pic, _) in pics.items() if pic and all(
        src.cell(li, *pic[1:]) [0] == src.cell(li, x, y)[0] for li in range(3)))
    return dict(map=ref, cells=src.W * src.H, identical_pictures=same, share=round(same / (src.W * src.H), 3))


_MODELS = {}


def model_for(refs):
    k = tuple(refs)
    if k not in _MODELS:
        _MODELS[k] = Model(k)
    return _MODELS[k]


def op_cavern(b, sec, rect, i, op, rng):
    """mapfab op "cavern": a natural cave over the section rect.

    "maps": native caves to learn from (same tileset as the spec's; default Goma Cave's map_022 and map_024).
    "mask": rows of characters over the rect: "." floor, "~" water (blocked), anything else rock/void; the ring of
    raised rock round the floor follows from the mask, as in native caves. Or "blob": {"rooms": n} for a test cave.
    "keep": characters of the mask whose cells the op leaves alone (for a later op's stairs or doorway).
    Pictures (all three layers) are native cells chosen per layout (cavern.Model); collision comes from the chosen
    native cell (floor, water, void as the source has them) except the ring, which takes the shape native caves give
    that neighbourhood of the ring."""
    x0, y0, w, h = rect
    refs = op.get('maps') or ['map_022', 'map_024']
    m = model_for(refs)
    if op.get('mask'):
        rows = op['mask']
        mapfab.need(len(rows) <= h and all(len(r) <= w for r in rows), f'section {sec["name"]}: cavern mask larger than the rect')
        floor = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '.'}
        water = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '~'}
        keep = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in op.get('keep', '')}
    else:
        floor = blob_mask(w, h, rng.randrange(1 << 30), op.get('blob', {}).get('rooms', 4)); water = set(); keep = set()
    grid, _, _ = grid_from_mask(floor, water, w, h)
    pics, shapes = synthesize(m, grid, w, h, rng.randrange(1 << 30))
    missing = 0
    for (x, y), (pic, lvl) in pics.items():
        if (x, y) in keep:
            continue
        X, Y = x0 + x, y0 + y
        if pic is None or not b.m.inside(X, Y):
            missing += pic is None
            continue
        src = m.sources[pic[0]]
        for li in range(3):
            c = b.tables.adopt(src, src.cell(li, pic[1], pic[2]), li)
            b.m.layers[li][Y * b.m.W + X] = c
        k = Y * b.m.W + X
        p0, b0, z0 = b.m.layers[0][k]
        if grid[x, y] == RING:
            b.m.layers[0][k] = (p0, 0, b.tables.shape(shapes[x, y]))
        b.m.solid[k] = grid[x, y] != FLOOR
        b.m.owner[k] = (sec['name'], i, 'cavern')
    if missing:
        b.warnings.append(f'section {sec["name"]}: cavern left {missing} cells unpictured (layouts no source shows)')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('learn'); a.add_argument('maps', nargs='+'); a.add_argument('--json')
    a = sub.add_parser('selftest'); a.add_argument('map')
    a = sub.add_parser('demo'); a.add_argument('maps', nargs='+'); a.add_argument('--png', required=True)
    a.add_argument('--seed', type=int, default=1); a.add_argument('--size', default='40,32')
    args = p.parse_args(argv)
    if args.cmd == 'learn':
        m = Model(args.maps)
        r = dict(maps=args.maps, patterns=[len(t) for t in m.pics], ring_patterns=len(m.shapes))
        print(json.dumps(r, indent=1)); return 0
    if args.cmd == 'selftest':
        print(json.dumps(selftest(args.map), indent=1)); return 0
    W, H = (int(v) for v in args.size.split(','))
    m = Model(args.maps); floor = blob_mask(W, H, args.seed)
    g, W, H = grid_from_mask(floor, W=W, H=H)
    pics, shapes = synthesize(m, g, W, H, args.seed)
    levels = Counter(i for _, i in pics.values())
    render(m, pics, W, H, args.png)
    print(json.dumps(dict(png=args.png, size=[W, H], floor=len(floor), window_use=dict(sorted(levels.items()))), indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
