#!/usr/bin/env python3
"""Cavern brush: natural caves learned from Golden Sun's own cave maps.

    python3 cavern.py learn MAP [MAP...] [--json OUT]          what the model learned (pattern counts, coverage)
    python3 cavern.py selftest MAP                             resynthesize MAP from its own layout; % cells identical
    python3 cavern.py demo MAP [MAP...] --png OUT [--seed N]   a new cave from those maps' art (static preview)
    python3 cavern.py check SPEC [--png OUT]                   build a spec; flag torch glow, water on floor, seam holes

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

FLOOR, RING, WATER, VOID, ROCK = '.', '^', '~', ' ', '%'
# Windows (dx range, dy range) from widest to narrowest: the projection reaches south, so they extend further south.
# Features in the source caves, never used as brush pictures: light orbs (torches) and doorways, in screen cells
# (x, y, w, h). Water and the cells next to it are kept out too, except where the brush is asked for water.
FEATURES = {
    'map_021': [(9, 0, 5, 5), (20, 3, 4, 5), (1, 9, 4, 5), (23, 17, 4, 5), (6, 2, 3, 3), (24, 4, 3, 4)],
    'map_022': [(15, 0, 5, 5), (22, 0, 5, 5), (7, 10, 5, 5), (18, 9, 5, 5), (33, 12, 5, 5), (22, 15, 5, 5),
                (26, 23, 5, 5), (32, 21, 5, 5), (2, 11, 3, 4), (4, 6, 3, 4), (13, 6, 3, 4), (34, 6, 3, 4),
                (19, 2, 6, 9)],
    'map_024': [(32, 9, 5, 5), (32, 20, 5, 4), (27, 10, 6, 4), (34, 14, 4, 4)],
}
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
    if sum(1 for p in px if p[0] > 230 and p[1] > 200) > len(px) // 8:
        return 'glow'   # a torch or light: a feature, never a brush picture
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
    # Enclosed regions are walkable floor, except small ones (16 cells or fewer) whose pictures are mostly not the
    # big regions' floor pictures: those are blocks of rock (a cliff face or pillar the ring runs round).
    comps, seen = [], set()
    for c0 in [(x, y) for y in range(H) for x in range(W)]:
        if c0 in seen or c0 in ring or c0 in outside or c0 in wall:
            continue
        comp, todo = [], [c0]
        while todo:
            c = todo.pop()
            if c in seen or c in ring or c in outside or c in wall or not (0 <= c[0] < W and 0 <= c[1] < H):
                continue
            seen.add(c); comp.append(c)
            todo += [(c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], c[1] + 1), (c[0], c[1] - 1)]
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    rock = set()
    if comps:
        big = [c for comp in comps if len(comp) > 16 for c in comp] or comps[0]
        words = Counter(src.cell(0, *c)[0] for c in big)
        main_words = {w for w, n in words.items() if n >= 2}
        for comp in comps:
            if len(comp) <= 16 and sum(src.cell(0, *c)[0] in main_words for c in comp) * 2 < len(comp):
                rock.update(comp)
    g = {}
    for y in range(H):
        for x in range(W):
            c = (x, y)
            if c in rock:
                g[c] = ROCK
            elif c in ring:
                g[c] = RING
            elif c in outside:
                g[c] = WATER if look(src, x, y) == 'water' else VOID
            elif c in wall or look(src, x, y) == 'water':
                g[c] = WATER   # blocked, or pictured as water (native pools are ringed like floor and drawn as water)
            else:
                g[c] = FLOOR   # includes closed gap cells that are not ring: the floor of exits
    return g


def base_period(src):
    """(px, py): the period of the ground layer's repeating pattern, if a large share of cells repeat at 2, 3 or 4."""
    out = []
    for dx, dy in ((1, 0), (0, 1)):
        best = 1
        for p in (2, 3, 4):
            pairs = [(x, y) for y in range(src.H - p * dy) for x in range(src.W - p * dx)]
            same = sum(src.cell(0, x, y)[0] == src.cell(0, x + p * dx, y + p * dy)[0] for x, y in pairs)
            if same > 0.4 * len(pairs):   # walls and water cover the rest
                best = p; break
        out.append(best)
    return tuple(out)


def key(grid, x, y, win):
    (x0, x1), (y0, y1) = win
    return tuple(grid.get((x + dx, y + dy), VOID) for dy in range(y0, y1 + 1) for dx in range(x0, x1 + 1))


class Model:
    def __init__(self, refs):
        self.refs = list(refs); self.pics = [defaultdict(Counter) for _ in WINDOWS]; self.shapes = defaultdict(Counter)
        self.sources = {}; self.grids = {}; self.freq = Counter(); self.looks = {}
        self.banned, self.shore = set(), set(); self.period = {}; self.base = {}
        for ref in self.refs:
            src = mapfab.Source.get(ref); self.sources[ref] = src; g = classify(src); self.grids[ref] = g
            self.period[ref] = base_period(src)
            per = self.period[ref]
            if per != (1, 1):   # the ground block: the most common layer-0 word at each phase
                ph = defaultdict(Counter)
                for y in range(src.H):
                    for x in range(src.W):
                        ph[x % per[0], y % per[1]][src.cell(0, x, y)[0]] += 1
                self.base[ref] = {k: c.most_common(1)[0][0] for k, c in ph.items()}
            for fx, fy, fw, fh in FEATURES.get(ref, ()):
                self.banned |= {(ref, x, y) for x in range(fx, fx + fw) for y in range(fy, fy + fh)}
            wet = {(x, y) for x in range(src.W) for y in range(src.H) if look(src, x, y) == 'water'}
            self.shore |= {(ref, x + dx, y + dy) for x, y in wet for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
            for y in range(src.H):
                for x in range(src.W):
                    self.freq[tuple(src.cell(li, x, y)[0] for li in range(3))] += 1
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

    def score(self, pic, grid, x, y):
        """How many cells of the widest window agree between the source cell's layout and the target's."""
        g = self.grids[pic[0]]; w = WINDOWS[0]
        return sum(p == q for p, q in zip(key(g, pic[1], pic[2], w), key(grid, x, y, w)))

    def picture(self, grid, x, y, rng, west=None, north=None):
        """A native picture for screen cell (x, y). The widest window the sources know gives the candidates; when
        that is a narrower window, the candidates closest to the target over the widest window win (nearest match).
        Rare pictures (features such as torches, stairs or doorways, seen once in the sources) are skipped while a
        common one fits. Among the best, the one continuing the west or north neighbour's native patch wins, so
        neighbouring cells come from one coherent native patch wherever the layout allows."""
        want = grid[x, y]
        near = set(key(grid, x, y, WINDOWS[0]))
        if want == VOID and near == {VOID}:
            want = 'black'
        elif want != WATER and WATER in near:
            want = want + '~'   # beside water: shore pictures allowed
        common, cands, i = [], Counter(), 0
        for i, win in enumerate(WINDOWS):
            cands = self.pics[i].get(key(grid, x, y, win)) or Counter()
            ok = [c for c in cands if self.looks_right(c, want)]
            common = [c for c in ok if self.common(c)] or ok
            if common:
                break
        else:
            i = len(WINDOWS); cands = self.allowed_with_center(grid[x, y], want)
            common = list(cands)
            if i and common:
                sc = {c: self.score(c, grid, x, y) for c in common}; top = max(sc.values())
                common = [c for c in common if sc[c] == top]
            if not common:
                return None, i
        if i > 0:
            sc = {c: self.score(c, grid, x, y) for c in common}; top = max(sc.values())
            common = [c for c in common if sc[c] == top]
        best = set(common)
        for prev, (dx, dy) in ((west, (1, 0)), (north, (0, 1))):
            if prev:
                cand = (prev[0], prev[1] + dx, prev[2] + dy)
                if cand in best:
                    return cand, i
        common.sort()
        return rng.choices(common, weights=[cands[c] for c in common])[0], i

    def in_phase(self, pic, x, y):
        """Whether a source cell has the same phase of the ground pattern as target cell (x, y)."""
        px, py = self.period.get(pic[0], (1, 1))
        return (pic[1] - x) % px == 0 and (pic[2] - y) % py == 0

    def allowed_with_center(self, cls, want):
        """Every source cell of class cls whose picture is allowed for want (the last fallback; scored by caller)."""
        return Counter({(ref, x, y): 1 for ref, g in self.grids.items() for (x, y), v in g.items()
                        if v == cls and self.looks_right((ref, x, y), want)}) or Counter({(ref, x, y): 1
                        for ref, g in self.grids.items() for (x, y), v in g.items() if v == cls})

    def void_cell(self):
        if getattr(self, '_void', None) is None:
            c = Counter()
            for ref, g in self.grids.items():
                s = self.sources[ref]
                for (x, y) in g:
                    if self.looks_right((ref, x, y), 'black'):
                        c[tuple(s.cell(li, x, y)[0] for li in range(3)), ref] += 1
            (words, ref), _ = c.most_common(1)[0]
            s = self.sources[ref]
            self._void = next((ref, x, y) for (x, y) in self.grids[ref] if tuple(s.cell(li, x, y)[0] for li in range(3)) == words)
        return self._void

    def looks_right(self, pic, want):
        """Water pictures only for water; no torch glow anywhere."""
        k = self.looks.get(pic)
        if k is None:
            k = self.looks[pic] = look(self.sources[pic[0]], pic[1], pic[2])
        if want == 'black':
            return k == 'black'
        wet = want.endswith('~') and want != WATER
        want = want.rstrip('~') if wet else want
        if pic in self.banned or (want != WATER and not wet and pic in self.shore):
            return False
        return k != 'glow' and ((k == 'water') == (want == WATER) or want == VOID and k == 'black')

    def common(self, pic):
        src = self.sources[pic[0]]
        return self.freq[tuple(src.cell(li, pic[1], pic[2])[0] for li in range(3))] >= 2 \
            and src.cell(0, pic[1], pic[2])[1] in (0, mapfab.MB_WALL)

    def ring_shape(self, grid, x, y):
        got = self.shapes.get(key(grid, x, y, ((-1, 1), (-1, 1))))
        return got.most_common(1)[0][0] if got else (0, 4, 0, 0)


def grid_from_mask(floor, water=(), W=None, H=None, ring=1, rock=()):
    """Floor cells (and blocked water cells inside) -> full class grid: ring round them, void beyond. Native Goma
    caves mostly put two ring cells between floor and void (measured per side over map_021/022/024), so that is
    the default thickness."""
    floor, water, rock = set(map(tuple, floor)), set(map(tuple, water)), set(map(tuple, rock))
    inside = floor | water
    g = {}
    W = W or max(x for x, _ in inside) + 3; H = H or max(y for _, y in inside) + 3
    for y in range(H):
        for x in range(W):
            c = (x, y)
            if c in rock and c not in floor:
                g[c] = ROCK if not any((x + dx, y + dy) in floor for dx in (-1, 0, 1) for dy in (-1, 0, 1)) else RING
            elif c in water:
                g[c] = WATER
            elif c in floor:
                # Native pools lie below the floor, behind a bank of raised cells: floor beside water is bank.
                g[c] = RING if any((x + dx, y + dy) in water for dx in (-1, 0, 1) for dy in (-1, 0, 1)) else FLOOR
            elif any((x + dx, y + dy) in inside for dx in range(-ring, ring + 1) for dy in range(-ring, ring + 1)):
                g[c] = RING
            else:
                g[c] = VOID
    return g, W, H


def repair(model, floor, water, W, H, ring=1, rock=(), fixed=(), passes=4):
    """Nudge a floor mask toward layouts the native caves actually show. Golden Sun's cave walls have a vocabulary
    (their diagonals step in particular ways); a mask that asks for a layout no native cave has can only be drawn
    from a poor match, which shows as a seam. Each pass tries adding or removing single floor cells on the boundary
    and keeps a change when it lowers the total backoff over the cells it affects (keeping the floor connected and
    every `fixed` cell as given). Returns the new floor set and the cells still drawn from narrow windows."""
    floor = set(floor); fixed = set(fixed)

    def levels(fl, cells):
        g, _, _ = grid_from_mask(fl, water, W, H, ring, rock)
        return sum(model.level(g, x, y) ** 2 for x, y in cells if 0 <= x < W and 0 <= y < H)

    def area(c):
        x, y = c
        return [(x + dx, y + dy) for dx in range(-3, 4) for dy in range(-5, 4)]

    def connected(fl):
        if not fl:
            return True
        start = next(iter(fl)); seen = {start}; todo = [start]
        while todo:
            x, y = todo.pop()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in fl and n not in seen:
                    seen.add(n); todo.append(n)
        return len(seen) == len(fl)

    for _ in range(passes):
        changed = 0
        edge = {(x + dx, y + dy) for x, y in floor for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        for c in sorted(edge):
            if c in fixed or c in water or not (2 <= c[0] < W - 2 and 3 <= c[1] < H - 2):
                continue
            nb = sum((c[0] + dx, c[1] + dy) in floor for dx in (-1, 0, 1) for dy in (-1, 0, 1)) - (c in floor)
            # Only smoothing moves: remove a protruding cell (few floor neighbours), fill a notch (many); never bite
            # into a straight wall or grow a spur.
            if c in floor and nb > 4 or c not in floor and nb < 4:
                continue
            new = floor - {c} if c in floor else floor | {c}
            cells = area(c)
            if levels(new, cells) < levels(floor, cells) and (c not in floor or connected(new)):
                floor = new; changed += 1
        if not changed:
            break
    g, _, _ = grid_from_mask(floor, water, W, H, ring, rock)
    weak = [(x, y) for y in range(H) for x in range(W) if model.level(g, x, y) >= 3]
    return floor, weak


def synthesize(model, grid, W, H, seed=0, pinned=None):
    """{(x, y): ((ref, sx, sy), window index)} pictures and {(x, y): shape row} collision for the ring. `pinned`
    {(x, y): (ref, sx, sy)} cells are native set-pieces copied as they are (their classes already in grid)."""
    rng = random.Random(seed); pics, shapes = {}, {}; pinned = pinned or {}
    for y in range(H):
        for x in range(W):
            if (x, y) in pinned:
                pics[x, y] = (pinned[x, y], -1)
                continue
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
    "pins": native rectangles copied in ({"from", "rect", "at"}; "only": "water" for water and shores; "layers":
    [1, 2] to copy only the wall/prop layers, e.g. a doorway, keeping this map's ground and its phase).
    "rooms": ready-made rooms drawn into the mask first (arena, treasure, hidden, outcrop; see shape_rooms); their
    spots (guardian, chest, hidden neck) are kept on the builder as b.spots for events.
    "mask": rows of characters over the rect: "." floor, "~" water (blocked), "!" floor the repair pass must not move (doorways, puzzle spots), "#" solid rock it must not
    open (the layer engine), "%" a block of
    rock standing in the cave (pillar or cliff face, ringed like native ones), anything else void; the ring of
    raised rock round the floor follows from the mask, as in native caves. Or "blob": {"rooms": n} for a test cave.
    "keep": characters of the mask whose cells the op leaves alone (for a later op's stairs or doorway).
    Pictures (all three layers) are native cells chosen per layout (cavern.Model); collision comes from the chosen
    native cell (floor, water, void as the source has them) except the ring, which takes the shape native caves give
    that neighbourhood of the ring."""
    if op.get('engine', 'layers') == 'layers':
        return op_cave_layers(b, sec, rect, i, op, rng)
    x0, y0, w, h = rect
    refs = op.get('maps') or ['map_022', 'map_024']
    m = model_for(refs)
    if op.get('mask'):
        rows = op['mask']
        mapfab.need(len(rows) <= h and all(len(r) <= w for r in rows), f'section {sec["name"]}: cavern mask larger than the rect')
        floor = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '.'}
        water = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '~'}
        rock = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '%'}
        keep = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in op.get('keep', '')}
    else:
        floor = blob_mask(w, h, rng.randrange(1 << 30), op.get('blob', {}).get('rooms', 4)); water = rock = keep = set()
    if op.get('repair', True):
        fixed = {(x, y) for y, r in enumerate(op.get('mask') or []) for x, ch in enumerate(r) if ch == '!'}
        floor, weak = repair(m, floor | fixed, water, w, h, op.get('ring', 1), rock, fixed)
        if weak:
            b.warnings.append(f'section {sec["name"]}: cavern has {len(weak)} cells drawn from narrow matches')
    grid, _, _ = grid_from_mask(floor, water, w, h, op.get('ring', 1), rock)
    # Set-pieces: native rectangles copied whole (a lake, a doorway), classes and all, so the brush continues
    # their walls and shores into the generated cave.
    pinned = {}
    for pin in op.get('pins', []):
        ref = pin['from']; mapfab.need(ref in m.sources, f'section {sec["name"]}: pin source {ref} is not one of the cavern maps')
        px, py, pw, ph = pin['rect']; ax, ay = pin['at']
        per = m.period.get(ref, (1, 1))
        mapfab.need((ax - px) % per[0] == 0 and (ay - py) % per[1] == 0,
                    f'section {sec["name"]}: pin at {ax},{ay} breaks the {ref} ground pattern (period {per}); move it by one cell')
        keep_cells = None
        if pin.get('only') == 'water':   # just the water and its shores, `margin` cells round it (default 1)
            g0 = m.grids[ref]; mg = pin.get('margin', 1)
            src0 = m.sources[ref]
            wet = [(px + dx, py + dy) for dy in range(ph) for dx in range(pw)
                   if g0.get((px + dx, py + dy)) == WATER or look(src0, px + dx, py + dy) == 'water']
            keep_cells = {(x + i, y + j) for x, y in wet for i in range(-mg, mg + 1) for j in range(-mg, mg + 1)}
        for dy in range(ph):
            for dx in range(pw):
                if (ref, px + dx, py + dy) in m.banned or keep_cells is not None and (px + dx, py + dy) not in keep_cells:
                    continue
                if 0 <= ax + dx < w and 0 <= ay + dy < h:
                    pinned[ax + dx, ay + dy] = (ref, px + dx, py + dy)
                    grid[ax + dx, ay + dy] = m.grids[ref][px + dx, py + dy]
    pics, shapes = synthesize(m, grid, w, h, rng.randrange(1 << 30), pinned)
    missing = 0
    for (x, y), (pic, lvl) in pics.items():
        if (x, y) in keep:
            continue
        X, Y = x0 + x, y0 + y
        if pic is None or not b.m.inside(X, Y):
            missing += pic is None
            continue
        src = m.sources[pic[0]]
        open_floor = lvl >= 0 and set(key(grid, x, y, ((-1, 1), (-1, 3)))) == {FLOOR}
        for li in range(3):
            sc = src.cell(li, pic[1], pic[2])
            if open_floor:
                # Open floor away from any wall: the plain ground block, nothing above (no stray wall shadow).
                per = m.period.get(pic[0], (1, 1))
                if pic[0] in m.base:
                    sc = (m.base[pic[0]][X % per[0], Y % per[1]], sc[1], sc[2]) if li == 0 else sc
                b.m.layers[li][Y * b.m.W + X] = b.tables.adopt(src, sc, 0) if li == 0 else b.fill[li]
                continue
            # Upper layers: a metatile that draws nothing in the source keeps the map's own empty cell (its tiles
            # can mean something else in this map's character bases).
            # Black: native caves black out the void with an upper-layer overlay over plain ground. Every black cell
            # takes the sources' most common black cell (all layers) so no stray rim piece shows from under it.
            if lvl >= 0 and m.looks_right(pic, 'black'):
                vref, vx, vy = m.void_cell()
                vs = m.sources[vref]; c = b.tables.adopt(vs, vs.cell(li, vx, vy), li)
                if li == 0:
                    c = (c[0], sc[1], b.tables.adopt(src, sc, 0)[2])
            else:
                if li == 0 and lvl >= 0 and pic[0] in m.base and sc[0] in m.base[pic[0]].values():
                    # Plain ground: the ground block's word for this cell's own phase, so the cobbles run on
                    # unbroken whichever native cell the walls above came from.
                    per = m.period[pic[0]]
                    sc = (m.base[pic[0]][X % per[0], Y % per[1]], sc[1], sc[2])
                c = b.fill[li] if li and src.transparent(li, sc[0] & 4095) else b.tables.adopt(src, sc, li)
            b.m.layers[li][Y * b.m.W + X] = c
        k = Y * b.m.W + X
        p0, b0, z0 = b.m.layers[0][k]
        if grid[x, y] == RING and (x, y) in shapes:
            b.m.layers[0][k] = (p0, 0, b.tables.shape(shapes[x, y]))
        b.m.solid[k] = grid[x, y] != FLOOR
        b.m.owner[k] = (sec['name'], i, 'cavern')
    if missing:
        b.warnings.append(f'section {sec["name"]}: cavern left {missing} cells unpictured (layouts no source shows)')


# --------------------------------------------------------------------------- layer engine (default)
#
# How Goma Cave is actually built (map_021, read layer by layer):
#   layer 0  one 2 x 2 cobble block repeated over the whole map (water bodies are drawn on this layer too);
#   layer 1  the walls: black (219) outside the cave, empty (2) over open floor, and between them a fixed set of
#            wall pieces: a three-to-four-row rock face on the north side, a one-row rim on the south, one column
#            on the west and east, and their corner and diagonal pieces;
#   layer 2  water shores and light orbs.
# So the walls are an autotile over one binary picture, inside versus outside. The layer engine learns, for each
# layout of outside cells round a cell (three columns, four rows north to one south: the north face is tall), the
# wall piece the game draws there, and draws a new cave the same way: the plain ground block on layer 0 in its
# own phase, the learned wall pieces on layer 1, nothing on layer 2. Walls never come from anywhere but layer 1 of
# the native map, so nothing else (torches, water, doorways) can turn up in them.

OUT_WORDS = {'map_021': (219, 216, 343), 'map_046': (1, 6), 'map_022': (151,), 'map_024': (157,)}
# Maps whose walls follow their collision rather than a band round the floor: the picture of a cell shows the
# collision `shift` rows south (raised walls are drawn north of where they stand). The Tret Tree interior draws
# its round room walls and the beams inside them this way, and its floor is a set of plank pieces on layer 1.
SHIFT = {'map_046': 2}
# Open-floor pieces chosen by eye where the map's own open floor is too rare to learn (the Tret Tree's rooms are
# mostly beams): its plain plank and the plank variants with knots and grain, plain plank most often.
FILL_WORDS = {'map_046': {53: 12, 85: 2, 89: 2, 86: 2, 84: 2, 83: 1, 88: 1, 130: 1}}
# Tile numbers the outside is drawn with (any flip): a layer-1 metatile made only of these is outside.
OUT_TILES = {'map_021': {0x82}, 'map_046': {45132 & 0x3ff}, 'map_022': {0x82}, 'map_024': {0x82}}
EMPTY_WORDS = {'map_021': 2, 'map_046': 53, 'map_022': 5, 'map_024': 0}
# Maps whose FEATURES rectangles (orbs, doorways, the bridge) are banned outright for wall pieces too: Goma Cave's
# other rooms, whose orbs sit away from the faces (map_021's orbs sit on faces, so it bans only the orb cells).
BAN_FEATURES = {'map_022', 'map_024'}
ORB_WORDS = {'map_021': set(range(8, 19))}
DOORS = {'map_021': [(6, 2, 3, 3), (24, 4, 3, 4)]}  # wall pieces with a doorway cut in them: not brush pieces
# (FEATURES, the light orbs, are banned too: the wall pieces behind an orb carry its glow.)
WALL_WINDOWS = (((-1, 1), (-4, 2)), ((-1, 1), (-4, 1)), ((-1, 1), (-3, 1)), ((-1, 1), (-2, 1)), ((-1, 1), (-1, 1)))
# Floor -> inside: the wall band each side takes (rows north, south; columns west, east), as Goma Cave draws it.
BAND = dict(north=3, south=1, west=2, east=2)
# Maps whose mirror image is also learned (used only where the map itself has no piece for a layout).
MIRROR = {'map_021': True}
WANDER = False   # let the band wander along walls (tried on floor 1: it fights the repair pass; off for now)


class MirrorSource:
    """A native map seen in a mirror (west <-> east): its metatiles with their four tiles swapped left-right and
    each tile flipped (the GBA's own horizontal-flip bit), so its east-wall pieces serve as west-wall pieces."""
    def __init__(self, src):
        self.base = src; self.ref = src.ref + '~mirror'; self.W, self.H = src.W, src.H
        self.d = dict(src.d); self.d['mt'] = [[r[1] ^ 0x400, r[0] ^ 0x400, r[3] ^ 0x400, r[2] ^ 0x400] if len(r) == 4 else r
                                              for r in src.d['mt']]

    def cell(self, li, x, y):
        return self.base.cell(li, self.W - 1 - x, y)

    def __getattr__(self, name):          # everything else (directory, art, palette...) is the map's own
        return getattr(self.base, name)


class WallModel:
    def __init__(self, refs):
        self.refs = list(refs); self.src = {}; self.out = {}; self.pics = [defaultdict(Counter) for _ in WALL_WINDOWS]
        self.period = {}; self.base = {}; self.banned = set(); self.mirrors = set(); self.darkish = set(); self.fill = {}
        for ref in self.refs:
            src = mapfab.Source.get(ref); self.src[ref] = src
            ow = OUT_WORDS.get(ref, (219,))
            ot = OUT_TILES.get(ref, set())
            dark = {wd for wd, row in enumerate(src.d['mt']) if ot and {e & 0x3ff for e in row} <= ot}
            out = {(x, y): (src.cell(1, x, y)[0] & 4095) in set(ow) | dark for y in range(src.H) for x in range(src.W)}
            if ref in SHIFT:
                sh = SHIFT[ref]
                for (x, y) in out:
                    if y + sh >= src.H or src.cell(0, x, y + sh)[1] == mapfab.MB_WALL:
                        out[x, y] = True
            self.out[ref] = out
            for c in out:
                row = src.d['mt'][src.cell(1, *c)[0] & 4095]
                if not out[c] and ot and sum((t & 0x3ff) in ot for t in row) >= 3:
                    self.darkish.add((ref,) + c)
                    self.darkish.add((ref + '~mirror', src.W - 1 - c[0], c[1]))
            banned = {(x, y) for fx, fy, fw, fh in DOORS.get(ref, ())
                      for x in range(fx - 1, fx + fw + 1) for y in range(fy - 1, fy + fh + 1)}
            if ref in BAN_FEATURES:
                banned |= {(x, y) for fx, fy, fw, fh in FEATURES.get(ref, ()) for x in range(fx, fx + fw) for y in range(fy, fy + fh)}
            # Wall torches: the wall piece under each light orb (layer-2 orb words) has the torch flame in it.
            orb = ORB_WORDS.get(ref, ())
            banned |= {c for c in out if (src.cell(2, *c)[0] & 4095) in orb}
            # Map-border bands (the top and bottom rows' own words) are outside but are not drawn as walls.
            banned |= {c for c in out if (src.cell(1, *c)[0] & 4095) in (set(ow[1:]) | dark) - {ow[0]}}
            # Wall pieces beside water carry bits of its shore: not brush pieces either.
            wet = {(x, y) for (x, y) in out if look(src, x, y) == 'water'}
            banned |= {(x + a, y + d) for x, y in wet for a in (-1, 0, 1) for d in (-1, 0, 1)}
            self.banned |= {(ref, x, y) for x, y in banned}
            for (x, y) in out:
                if (x, y) in banned:
                    continue
                for i, win in enumerate(WALL_WINDOWS):
                    self.pics[i][self.okey(out, x, y, win)][ref, x, y] += 1
            if MIRROR.get(ref):
                ms = MirrorSource(src); mref = ms.ref; self.src[mref] = ms; self.mirrors.add(mref)
                mout = {(src.W - 1 - x, y): o for (x, y), o in out.items()}; self.out[mref] = mout
                mban = {(src.W - 1 - x, y) for x, y in banned}
                self.banned |= {(mref, x, y) for x, y in mban}
                for (x, y) in mout:
                    if (x, y) in mban:
                        continue
                    for i, win in enumerate(WALL_WINDOWS):
                        self.pics[i][self.okey(mout, x, y, win)][mref, x, y] += 1
            # Open floor: the pieces the map draws where nothing round a cell is wall (Goma Cave: its empty
            # piece; the Tret Tree: plain planks and their knots), with how often each is used.
            self.fill[ref] = Counter(FILL_WORDS[ref]) if ref in FILL_WORDS else Counter(src.cell(1, x, y)[0] & 4095 for (x, y) in out
                                     if not any(out.get((x + a, y + d), True) for a, d in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
                                     and (x, y) not in banned)
            self.period[ref] = base_period(src); per = self.period[ref]
            # The ground block: the most common layer-0 word at each phase over open floor (under the black outside
            # some caves keep another pattern).
            ph = defaultdict(Counter); ew0 = EMPTY_WORDS.get(ref, 2)
            for y in range(src.H):
                for x in range(src.W):
                    if not out[x, y] and (src.cell(1, x, y)[0] & 4095) == ew0 and look(src, x, y) == 'other':
                        ph[x % per[0], y % per[1]][src.cell(0, x, y)[0]] += 1
            if len(ph) < per[0] * per[1]:
                for y in range(src.H):
                    for x in range(src.W):
                        ph[x % per[0], y % per[1]][src.cell(0, x, y)[0]] += 1
            self.base[ref] = {k: c.most_common(1)[0][0] for k, c in ph.items()}

    @staticmethod
    def okey(out, x, y, win):
        (x0, x1), (y0, y1) = win
        return tuple(out.get((x + dx, y + dy), True) for dy in range(y0, y1 + 1) for dx in range(x0, x1 + 1))

    def wid(self, ref, x, y):
        """Identity of the piece at a source cell: outside, empty, or (map, layer-1 word)."""
        o = self.out[ref]
        if (x, y) not in o or o[x, y]:
            return ('o',)
        wd = self.src[ref].cell(1, x, y)[0] & 4095
        return ('e',) if wd == EMPTY_WORDS.get(ref.split('~')[0], 2) else (ref, wd)

    def learn_pairs(self):
        """Which pieces Goma Cave puts side by side and one above the other."""
        self.hp, self.vp = set(), set()
        for ref, o in self.out.items():
            for (x, y) in o:
                a = self.wid(ref, x, y)
                self.hp.add((a, self.wid(ref, x + 1, y))); self.vp.add((a, self.wid(ref, x, y + 1)))

    def candidates(self, out, x, y, extra=1):
        """Pieces that fit (x, y) at the widest window any piece fits and at the next `extra` narrower ones."""
        got, first = [], None
        for i, win in enumerate(WALL_WINDOWS):
            c_ = self.pics[i].get(self.okey(out, x, y, win))
            if c_:
                first = i if first is None else first
                got += [c for c in c_ if c not in self.banned]
            if first is not None and i >= first + extra:
                break
        return got

    def piece(self, out, x, y, rng, west=None, north=None):
        """(ref, sx, sy) whose layer-1 word to draw at (x, y), and the window level it matched at."""
        k0 = self.okey(out, x, y, WALL_WINDOWS[0])
        if not any(k0):
            return 'empty', 0
        if all(k0):
            return 'outside', 0
        found = []
        for i, win in enumerate(WALL_WINDOWS):
            c_ = self.pics[i].get(self.okey(out, x, y, win)) or Counter()
            own = Counter({c: n for c, n in c_.items() if c[0] not in self.mirrors})
            found.append((own, c_))
        # The map's own pieces win unless the mirror matches a window two or more sizes wider: mixing mirrored
        # and unmirrored pieces up one wall shows as a change of light.
        a = next((i for i, (_, c_) in enumerate(found) if c_), None)
        o = next((i for i, (own, _) in enumerate(found) if own), None)
        if o is not None and (a is None or o <= a + 1):
            i = o; cands = found[o][0]
        elif a is not None:
            i = a; cands = found[a][1]
        else:
            i = len(WALL_WINDOWS)
            allc = Counter({(r, sx, sy): 1 for r, om in self.out.items() for (sx, sy) in om
                            if om[sx, sy] == out.get((x, y), True) and (r, sx, sy) not in self.banned})
            cands = allc
        if i >= 1:
            # A loose match must not be a wall tip that is mostly black (the end of a diagonal): out of its own
            # layout it reads as a hole. Take a solid piece instead when there is one.
            solid = Counter({c: n for c, n in cands.items() if c not in self.darkish})
            cands = solid or cands
        if i > 0:   # nearest match over the widest window
            sc = {c: sum(p == q for p, q in zip(self.okey(self.out[c[0]], c[1], c[2], WALL_WINDOWS[0]), k0)) for c in cands}
            top = max(sc.values()); cands = Counter({c: n for c, n in cands.items() if sc[c] == top})
        for prev, (dx, dy) in ((west, (1, 0)), (north, (0, 1))):
            if prev and prev not in ('empty', 'outside'):
                c = (prev[0], prev[1] + dx, prev[2] + dy)
                if c in cands:
                    return c, i
        best = sorted(cands)
        return rng.choices(best, weights=[cands[c] for c in best])[0], i


_WALL_MODELS = {}


def wall_model(refs):
    if refs not in _WALL_MODELS:
        m = WallModel(refs); m.learn_pairs(); _WALL_MODELS[refs] = m
    return _WALL_MODELS[refs]


def outside_raster(wm, floor, water, pinned, w, h, forced_out=()):
    """The inside/outside picture the wall pieces are chosen from: floor, water and set-pieces widened by the
    wall band; dents in the top of north faces filled; set-piece cells as their source has them. For a map in
    SHIFT, straight from the collision: a cell is outside when the cell `shift` rows south is not floor."""
    ref0 = wm.refs[0]
    if ref0 in SHIFT:
        sh = SHIFT[ref0]; inside = set(floor) | set(water)
        out = {(x, y): (x, y + sh) not in inside for y in range(h) for x in range(w)}
        for c, (pref, sx, sy) in pinned.items():
            out[c] = wm.out[pref][sx, sy]
        for c in forced_out:
            out[c] = True
        return out
    # Inside = floor and water widened by the wall band; pinned cells count as inside unless their source cell is
    # outside.
    # The band wanders a little along each wall (a slow random walk per row for the side walls, per column for
    # the north and south ones), so long walls come out with the irregular line native caves have rather than
    # ruler-straight, which Goma Cave never draws.
    def walk(n, lo, hi, seed):
        r = random.Random(seed); v = (lo + hi) // 2; out_ = []
        for _ in range(n):
            if r.random() < 0.35:
                v = min(hi, max(lo, v + r.choice((-1, 1))))
            out_.append(v)
        return out_
    if WANDER:
        jw = walk(h + 8, BAND['west'] - 1, BAND['west'] + 1, 'w'); je = walk(h + 8, BAND['east'] - 1, BAND['east'] + 1, 'e')
        jn = walk(w + 8, BAND['north'], BAND['north'] + 1, 'n'); js = walk(w + 8, BAND['south'], BAND['south'] + 1, 's')
    else:
        jw, je, jn, js = [BAND['west']], [BAND['east']], [BAND['north']], [BAND['south']]
    inside = set()
    for (x, y) in floor | water | set(pinned):
        n_, s_ = jn[x % len(jn)], js[x % len(js)]; w_, e_ = jw[y % len(jw)], je[y % len(je)]
        for dy in range(-n_, s_ + 1):
            for dx in range(-w_, e_ + 1):
                inside.add((x + dx, y + dy))
    out = {(x, y): (x, y) not in inside for y in range(h) for x in range(w)}
    # Native north faces have no notches: an outside cell (or two side by side) with inside on both sides and
    # inside below is a dent in the top of a face, which no face piece can draw: fill it. A gap that runs down
    # between two rooms has outside below, so it stays.
    for _ in range(4):
        for (x, y), o in sorted(out.items(), key=lambda t: (-t[0][1], t[0][0])):
            if not o or out.get((x, y + 1), True):
                continue
            for gap in (1, 2):
                run = [(x + j, y) for j in range(gap)]
                if all(out.get(c, True) for c in run) and not out.get((x - 1, y), True) and not out.get((x + gap, y), True) \
                        and all(not out.get((c[0], y + 1), True) for c in run):
                    for c in run:
                        out[c] = False
                    break
    for c, (pref, sx, sy) in pinned.items():
        out[c] = wm.out[pref][sx, sy]
    for c in forced_out:
        out[c] = True
    return out


def wall_cost(wm, out, cells):
    """How far wall pieces at these cells fall from native layouts: 0 exact, more for each narrower window."""
    t = 0
    for (x, y) in cells:
        k0 = wm.okey(out, x, y, WALL_WINDOWS[0])
        if not any(k0) or all(k0):
            continue
        for i, win in enumerate(WALL_WINDOWS):
            if wm.okey(out, x, y, win) in wm.pics[i]:
                break
        else:
            i = len(WALL_WINDOWS) + 1
        t += i * i
    return t


def repair_layers(wm, floor, water, pinned, w, h, fixed, passes=3, forced_out=()):
    """Smoothing moves on the floor mask (drop a protruding cell, fill a notch) kept when they bring the wall
    pieces round them closer to layouts Goma Cave really has. Floor stays connected; fixed cells stay."""
    floor = set(floor)

    def connected(fl):
        start = next(iter(fl)); seen = {start}; todo = [start]
        while todo:
            x, y = todo.pop()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in fl and n not in seen:
                    seen.add(n); todo.append(n)
        return seen

    comps0 = len(floor) and _components(floor)
    for _ in range(passes):
        changed = 0
        out = outside_raster(wm, floor, water, pinned, w, h, forced_out)
        edge = sorted({(x + a, y + d) for x, y in floor for a in (-1, 0, 1) for d in (-1, 0, 1)} - set(pinned) - set(fixed) - set(water) - set(forced_out))
        for c in edge:
            if not (2 <= c[0] < w - 2 and 5 <= c[1] < h - 3):
                continue
            nb = sum((c[0] + a, c[1] + d) in floor for a in (-1, 0, 1) for d in (-1, 0, 1)) - (c in floor)
            if c in floor and nb > 4 or c not in floor and nb < 4:
                continue
            new = floor - {c} if c in floor else floor | {c}
            area = [(c[0] + a, c[1] + d) for a in range(-3, 4) for d in range(-5, 7)]
            o2 = outside_raster(wm, new, water, pinned, w, h, forced_out)
            if wall_cost(wm, o2, area) < wall_cost(wm, out, area) and _components(new) == comps0:
                floor = new; out = o2; changed += 1
        if not changed:
            break
    return floor


def _components(fl):
    fl = set(fl); n = 0
    while fl:
        n += 1; todo = [fl.pop()]
        while todo:
            x, y = todo.pop()
            for c in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if c in fl:
                    fl.discard(c); todo.append(c)
    return n


ROOM_KINDS = ('arena', 'treasure', 'hidden', 'outcrop')


def shape_rooms(rows, rooms, w, h):
    """Ready-made cave rooms drawn into the mask before the brush runs; returns their named spots (cells events use).

    arena    {at, r}: a round open chamber, radius r (default 5); spot `<name>` is its centre (the guardian), kept.
    treasure {at, dir?}: a small alcove off the floor at `at` (the cell of the floor it opens from) in direction
             dir (north, south, east, west; default north), three cells deep through a one-cell neck; spot
             `<name>` is its far end (the chest), kept.
    hidden   {at, dir?, keep_at}: as treasure, but solid rock until a puzzle opens it: the open alcove is drawn at
             keep_at (a spare corner), and spots `<name>_cells` and `<name>_open_from` are a reveal_hollow's cells
             and open_from; `<name>` the chest.
    outcrop  {at, w?, h?}: a block of rock standing in the floor (the brush wraps it in native faces).
    Each room takes "name"; cells are in the section's own coordinates."""
    spots = {}
    d = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}

    def put(x, y, ch):
        if 0 <= x < w and 0 <= y < h:
            rows[y][x] = ch

    for r in rooms:
        kind = r.get('kind'); name = r.get('name', kind)
        mapfab.need(kind in ROOM_KINDS, f'cavern room kind must be one of {ROOM_KINDS}')
        x0, y0 = r['at']
        if kind == 'arena':
            rad = r.get('r', 5)
            for y in range(y0 - rad, y0 + rad + 1):
                for x in range(x0 - rad - 1, x0 + rad + 2):
                    if ((x - x0) / (rad + 0.6)) ** 2 + ((y - y0) / (rad + 0.2)) ** 2 <= 1:
                        put(x, y, '.')
            put(x0, y0, '!'); spots[name] = (x0, y0)
            for y in range(y0 - rad, y0 + rad + 1):        # keep the arena round: the repair pass leaves it
                for x in range(x0 - rad - 1, x0 + rad + 2):
                    if 0 <= x < w and 0 <= y < h and rows[y][x] == '.' and ((x - x0) / (rad + 0.6)) ** 2 + ((y - y0) / (rad + 0.2)) ** 2 <= 1:
                        rows[y][x] = '!'
        elif kind in ('treasure', 'hidden'):
            dx, dy = d[r.get('dir', 'north')]
            # Neck one cell wide, then a three-by-three alcove; all kept by the repair pass ('!').
            cells_ = [(x0 + dx, y0 + dy)] + [(x0 + dx * k + s_ * dy, y0 + dy * k + s_ * dx) for k in (2, 3, 4) for s_ in (-1, 0, 1)]
            end = (x0 + dx * 3, y0 + dy * 3)
            if kind == 'treasure':
                for c in cells_:
                    put(*c, '!')
                spots[name] = end
            else:
                # Hidden: solid rock here; the open alcove is drawn at `keep_at` (a spare corner of the map, the
                # same shape at the same offset), which a reveal_hollow or force_topple puzzle copies over the rock:
                # cells = the alcove's box here, open_from = the same box there.
                kx, ky = r['keep_at']; ox, oy = kx - x0, ky - y0
                for c in cells_:
                    put(*c, '#'); put(c[0] + ox, c[1] + oy, '!')
                xs = [c[0] for c in cells_]; ys = [c[1] for c in cells_]
                box = (min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1)
                spots[name] = end; spots[name + '_cells'] = box; spots[name + '_open_from'] = (box[0] + ox, box[1] + oy)
        else:
            for y in range(y0, y0 + r.get('h', 2)):
                for x in range(x0, x0 + r.get('w', 3)):
                    put(x, y, '#')
    return spots


def op_cave_layers(b, sec, rect, i, op, rng):
    x0, y0, w, h = rect
    refs = tuple(op.get('maps') or ['map_021'])
    wm = wall_model(refs); ref = refs[0]; src = wm.src[ref]
    if not op.get('mask'):
        # No mask: a test cave of joined blobs (op "blob": {"rooms": n}).
        fl = blob_mask(w, h, rng.randrange(1 << 30), op.get('blob', {}).get('rooms', 4))
        op = dict(op, mask=[''.join('.' if (x, y) in fl else ' ' for x in range(w)) for y in range(h)])
    rows = [list(r.ljust(w)) for r in (op.get('mask') or [])]
    rows += [[' '] * w for _ in range(h - len(rows))]
    spots = shape_rooms(rows, op.get('rooms', []), w, h)
    b.spots = getattr(b, 'spots', {}); b.spots.update(spots)
    rows = [''.join(r) for r in rows]
    floor = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in '.!'}
    water = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '~'}
    pinned = {}
    forced_out = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '#'}   # solid rock, always
    upper_only = {}; pin_layers = {}   # cells pinned on some layers only (a doorway's wall pieces): ground stays
    doors = {}                         # cell -> exit id (doorway set-pieces with "door")
    for pin in [p_ for p_ in op.get('pins', []) if not p_.get('snap')]:
        pref = pin['from']; px, py, pw, ph = pin['rect']; ax, ay = pin['at']
        per = wm.period[pref]
        if pin.get('layers'):
            pin_layers[len(pin_layers)] = None
        mapfab.need(pin.get('layers') and 0 not in pin['layers'] or (ax - px) % per[0] == 0 and (ay - py) % per[1] == 0,
                    f'section {sec["name"]}: pin at {ax},{ay} breaks the {pref} ground pattern (period {per}); move it by one cell')
        ps = wm.src[pref]
        keep_cells = None
        if pin.get('only') == 'water':
            mg = pin.get('margin', 1)
            wet = [(px + dx, py + dy) for dy in range(ph) for dx in range(pw) if look(ps, px + dx, py + dy) == 'water']
            keep_cells = {(x + a, y + c) for x, y in wet for a in range(-mg, mg + 1) for c in range(-mg, mg + 1)}
        ew = EMPTY_WORDS.get(pref, 2)
        for dy in range(ph):
            for dx in range(pw):
                sx, sy = px + dx, py + dy
                if keep_cells is not None and (sx, sy) not in keep_cells:
                    continue
                # A water set-piece brings its water and shores only: a source cell that is the outside is left to
                # the brush, which draws walls to suit this cave instead of Goma Cave's.
                if keep_cells is not None and look(ps, sx, sy) != 'water':
                    wall_piece = (ps.cell(1, sx, sy)[0] & 4095) != ew
                    by_water = any(look(ps, sx + a, sy + d) == 'water' for a, d in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                    on_outline = any(wm.out[pref].get((sx + a, sy + d), True) for a in (-1, 0, 1) for d in (-1, 0, 1))
                    # Wall pieces of the source cave's own outline (they border its outside) are its walls, not shore.
                    # The source cave's own outline (outside cells, and wall pieces that border them) stays out:
                    # the brush draws this cave's walls there, to its own mask.
                    if wm.out[pref][sx, sy] or wall_piece and on_outline:
                        continue
                    if wall_piece and not by_water and pin.get('strict'):
                        continue
                if 0 <= ax + dx < w and 0 <= ay + dy < h:
                    pinned[ax + dx, ay + dy] = (pref, sx, sy)
                    if pin.get('layers'):
                        upper_only[ax + dx, ay + dy] = set(pin['layers'])
    if op.get('repair', True):
        fixed = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch == '!'}
        floor = repair_layers(wm, floor, water, pinned, w, h, fixed, forced_out=forced_out)
        floor -= forced_out
    out = outside_raster(wm, floor, water, pinned, w, h, forced_out)
    seed = rng.randrange(1 << 30); r2 = random.Random(seed)
    choice = {}; weak = 0; levels = {}
    for y in range(h):
        for x in range(w):
            if (x, y) in pinned:
                choice[x, y] = pinned[x, y]; continue
            west = choice.get((x - 1, y)); north = choice.get((x, y - 1))
            if west in pinned.values():
                west = None
            if north in pinned.values():
                north = None
            choice[x, y], lvl = wm.piece(out, x, y, r2, west, north)
            levels[x, y] = lvl
    # Doorways and other face set-pieces with "snap": slid up or down their columns until the top of their rock
    # face meets the top of the face the brush drew there, then laid on the wall layers only.
    for pin in [p_ for p_ in op.get('pins', []) if p_.get('snap')]:
        pref = pin['from']; px, py, pw, ph = pin['rect']; ax, ay = pin['at']; ps = wm.src[pref]
        mid = px + pw // 2
        top_src = next((j for j in range(ph) if not wm.out[pref][mid, py + j]), 0)
        col = ax + pw // 2
        tops = [y for y in range(max(0, ay - 4), min(h, ay + 6))
                if all(not out.get((col + e, y + d), True) for d in range(3) for e in (-1, 0, 1))]
        if not tops:
            b.warnings.append(f'section {sec["name"]}: no rock face at column {col} for the set-piece at {ax},{ay}')
            continue
        ay2 = tops[0] - top_src
        for dy in range(ph):
            for dx in range(pw):
                c = (ax + dx, ay2 + dy)
                if 0 <= c[0] < w and 0 <= c[1] < h and not wm.out[pref][px + dx, py + dy]:
                    pinned[c] = (pref, px + dx, py + dy); choice[c] = pinned[c]
                    upper_only[c] = set(pin.get('layers', [1, 2]))
                    # "door": this scene's exit id goes on the cell where the source map has its own doorway
                    # trigger (Goma Cave puts it on the doorway's lower cell); the cell becomes walkable floor.
                    if 'door' in pin and 1 <= wm.src[pref].cell(0, px + dx, py + dy)[1] <= 239:
                        doors[c] = pin['door']
    # Second pass: every wall piece is checked against all four neighbours, now that they are all known. Goma
    # Cave only ever puts certain pieces side by side (a diagonal's two halves, a face's left and right ends);
    # the piece kept is the one, among those that fit the layout, that makes the most of its four joins pairs
    # the game itself uses, so a corner never stands without its partner.
    def ident(c, x, y):
        if c == 'outside':
            return ('o',)
        if c == 'empty':
            return ('e',)
        return wm.wid(c[0], c[1], c[2])

    def joins(c, x, y):
        me = ident(c, x, y); k = 0
        for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = choice.get((x + dx, y + dy))
            if n is None:
                continue
            if (x + dx, y + dy) in pinned:
                nid = wm.wid(n[0], n[1], n[2])
            else:
                nid = ident(n, x + dx, y + dy)
            pair = (me, nid) if dx + dy > 0 else (nid, me)
            k += pair in (wm.hp if dx else wm.vp)
        return k

    for _ in range(6):
        changed = 0
        for (x, y), lvl in sorted(levels.items(), key=lambda t: (t[0][1], t[0][0])):
            c0 = choice[x, y]
            if c0 in ('empty', 'outside') or (x, y) in pinned:
                continue
            if joins(c0, x, y) == 4:
                continue
            pool = set(wm.candidates(out, x, y))
            for (dx, dy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = choice.get((x + dx, y + dy))
                if n and n not in ('empty', 'outside'):
                    c = (n[0], n[1] - dx, n[2] - dy)
                    if c in wm.out.get(c[0], {}) and not wm.out[c[0]][c[1], c[2]] and c not in wm.banned:
                        pool.add(c)
            if not pool:
                continue
            k0 = wm.okey(out, x, y, WALL_WINDOWS[0])

            def score(c):
                fit = sum(p == q for p, q in zip(wm.okey(wm.out[c[0]], c[1], c[2], WALL_WINDOWS[0]), k0))
                return (joins(c, x, y) * 6 + fit - (6 if c in wm.darkish else 0), c not in wm.mirrors, c == c0)
            best = max(sorted(pool), key=score)
            if best != c0:
                choice[x, y] = best; changed += 1
        if not changed:
            break
    bad = []
    for (x, y), c in choice.items():
        if c in ('outside',) or (x, y) in pinned:
            continue
        if joins(c, x, y) < sum(1 for d in ((1, 0), (-1, 0), (0, 1), (0, -1)) if (x + d[0], y + d[1]) in choice):
            bad.append((x, y))
    if bad:
        b.warnings.append(f'section {sec["name"]}: cavern has {len(bad)} wall joins the source map never makes, e.g. {bad[:8]}')
    weak = sum(1 for c, l in levels.items() if l >= 3 and choice[c] not in ('empty', 'outside'))
    ow, ew = OUT_WORDS.get(ref, (219,))[0], EMPTY_WORDS.get(ref, 2)
    outside_cell = next(c for c in wm.out[ref] if wm.out[ref][c] and (src.cell(1, *c)[0] & 4095) == ow)
    empty_cell = next(c for c in wm.out[ref] if (src.cell(1, *c)[0] & 4095) == ew)
    per = wm.period[ref]
    for y in range(h):
        for x in range(w):
            X, Y = x0 + x, y0 + y
            if not b.m.inside(X, Y):
                continue
            k = Y * b.m.W + X; c = choice[x, y]
            if (x, y) in pinned:
                pref, sx, sy = c; ps = wm.src[pref]
                if (x, y) in upper_only:
                    b.m.layers[0][k] = b.tables.adopt(src, (wm.base[ref][X % per[0], Y % per[1]], 0, 0), 0)
                    p0 = b.m.layers[0][k][0]
                    b.m.layers[0][k] = (p0, 0, b.tables.shape((0, 0, 0, 0) if (x, y) in floor else (0, 4, 0, 0)))
                for li in range(3):
                    if (x, y) in upper_only and li not in upper_only[x, y]:
                        continue
                    pc = ps.cell(li, sx, sy)
                    if li == 2 and (pc[0] & 4095) in ORB_WORDS.get(pref, ()):
                        b.m.layers[2][k] = b.tables.adopt(src, src.cell(2, *empty_cell), 2)   # no stray orb
                        continue
                    b.m.layers[li][k] = b.tables.adopt(ps, pc, li)
                if look(ps, sx, sy) == 'water':
                    # Water stays blocked here whatever the source's ring did round it (the drain event clears it).
                    p0, _, z0 = b.m.layers[0][k]; b.m.layers[0][k] = (p0, mapfab.MB_WALL, z0)
                    b.m.solid[k] = True; b.m.owner[k] = (sec['name'], i, 'cavern')
                    continue
            else:
                g0 = (wm.base[ref][X % per[0], Y % per[1]], 0, 0)
                b.m.layers[0][k] = b.tables.adopt(src, g0, 0)
                cell1 = outside_cell if c == 'outside' else empty_cell if c == 'empty' else (c[1], c[2])
                cs = src if c in ('outside', 'empty') else wm.src[c[0]]
                c1 = cs.cell(1, *cell1)
                if c == 'empty' and ref in FILL_WORDS:
                    fl = sorted(wm.fill[ref].items())
                    wd = r2.choices([f for f, _ in fl], weights=[n for _, n in fl])[0]
                    c1 = (wd | (c1[0] & 0xf000), c1[1], c1[2])
                b.m.layers[1][k] = b.tables.adopt(cs, c1, 1)
                b.m.layers[2][k] = b.tables.adopt(src, src.cell(2, *empty_cell), 2)
                # Collision: floor flat at 0; a ring of raised rock (height 4) round it, as native caves; the rest
                # flat and unreachable.
                ring = (x, y) not in floor and any((x + a, y + d) in floor for a in (-1, 0, 1) for d in (-1, 0, 1))
                p0 = b.m.layers[0][k][0]
                if ref in SHIFT:   # the Tret Tree blocks its walls outright
                    b.m.layers[0][k] = (p0, 0 if (x, y) in floor else mapfab.MB_WALL, b.tables.shape((0, 0, 0, 0)))
                else:
                    b.m.layers[0][k] = (p0, 0, b.tables.shape((0, 4, 0, 0) if ring else (0, 0, 0, 0)))
            b.m.solid[k] = (x, y) not in floor
            if (x, y) in doors:
                p0 = b.m.layers[0][k][0]
                b.m.layers[0][k] = (p0, doors[x, y], b.tables.shape((0, 0, 0, 0))); b.m.solid[k] = False
            b.m.owner[k] = (sec['name'], i, 'cavern')
    # A doorway snapped to a deeper face can sit a row above the floor: the cells between it and the floor are
    # its threshold, walkable flat ground.
    for (dx_, dy_), _ in doors.items():
        for step in (1, 2):
            c = (dx_, dy_ + step)
            if c in floor or not b.m.inside(x0 + c[0], y0 + c[1]):
                break
            k = (y0 + c[1]) * b.m.W + x0 + c[0]
            p0 = b.m.layers[0][k][0]
            b.m.layers[0][k] = (p0, 0, b.tables.shape((0, 0, 0, 0))); b.m.solid[k] = False
    missing_doors = [p_['door'] for p_ in op.get('pins', []) if 'door' in p_ and p_['door'] not in doors.values()]
    mapfab.need(not missing_doors, f'section {sec["name"]}: doorway set-piece(s) for exit(s) {missing_doors} carry no trigger cell')
    if weak:
        b.warnings.append(f'section {sec["name"]}: cavern has {weak} wall cells drawn from narrow matches')
    # Props on the rock faces ("face_props": [{"prefab", "count"}]): laid where a north face is three rows tall above
    # floor across the prop's width, so a hanging vine always hangs on rock, never in the void.
    if op.get('face_props'):
        lib = b.lib; taken = set()
        faces = sorted((x, y) for (x, y) in floor if all((x, y - d) not in floor and not out.get((x, y - d), True)
                                                         for d in (1, 2, 3)) and (x, y - 4) not in floor)
        r3 = random.Random(seed + 7)
        for fp in op['face_props']:
            psrc, pcells = lib.prefab_cells(fp['prefab']); pw = lib.prefabs[fp['prefab']]['rect'][2]
            ok = [(x, y) for (x, y) in faces if all((x + d, y) in faces for d in range(pw))]
            r3.shuffle(ok); placed = 0
            for (x, y) in ok:
                if placed >= fp.get('count', 1) or any((x + d, y) in taken for d in range(-2, pw + 2)):
                    continue
                b.op_overlay(sec, rect, i, {'prefab': fp['prefab'], 'at': [x0 + x, y0 + y - 3], 'layers': fp.get('layers', [2])}, rng)
                taken |= {(x + d, y) for d in range(pw)}; placed += 1


def audit(b, im):
    """Artifact check of a built map's render, independent of how the brush chose its pictures: torch glow anywhere
    the brush drew, water pictures on cells whose collision is walkable, and black holes (a black cell with three or
    four drawn 4-neighbours: a seam). Returns [(kind, x, y)]."""
    W, H = b.m.W, b.m.H

    def kind(x, y):
        px = im.crop((x * 16, y * 16, x * 16 + 16, y * 16 + 16)).getdata()
        px = list(px); r, g, bl = (sum(p[i] for p in px) / len(px) for i in range(3))
        if r + g + bl < 40:
            return 'black'
        if sum(1 for p in px if p[0] > 230 and p[1] > 200) > len(px) // 8:
            return 'glow'
        return 'water' if bl > r + 25 and bl >= g - 10 else 'other'

    looks = {(x, y): kind(x, y) for y in range(H) for x in range(W)}
    out = []
    for (x, y), k in looks.items():
        own = b.m.owner[y * W + x]
        if not (own and own[2] == 'cavern'):
            continue
        if k == 'glow':
            out.append(('glow', x, y))
        _, beh, z = b.m.layers[0][y * W + x]
        if k == 'water' and beh != mapfab.MB_WALL and not b.m.solid[y * W + x]:
            out.append(('water_on_floor', x, y))
        if k == 'black' and sum(looks.get(n) not in (None, 'black') for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))) >= 3:
            out.append(('hole', x, y))
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('learn'); a.add_argument('maps', nargs='+'); a.add_argument('--json')
    a = sub.add_parser('selftest'); a.add_argument('map')
    a = sub.add_parser('check'); a.add_argument('spec'); a.add_argument('--png')
    a = sub.add_parser('demo'); a.add_argument('maps', nargs='+'); a.add_argument('--png', required=True)
    a.add_argument('--seed', type=int, default=1); a.add_argument('--size', default='40,32')
    args = p.parse_args(argv)
    if args.cmd == 'learn':
        m = Model(args.maps)
        r = dict(maps=args.maps, patterns=[len(t) for t in m.pics], ring_patterns=len(m.shapes))
        print(json.dumps(r, indent=1)); return 0
    if args.cmd == 'check':
        b = mapfab.Builder(mapfab.load_spec(args.spec)); b.build()
        im = mapfab.render(b, path=args.png)
        found = audit(b, im)
        print(json.dumps(dict(spec=args.spec, warnings=b.warnings, artifacts=len(found), cells=found[:40]), indent=1))
        return 1 if found else 0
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
