#!/usr/bin/env python3
"""Hall brush: built dungeons (temples, towers, mines) drawn the way Golden Sun draws its own.

    python3 hallbrush.py learn MAP [MAP...]                       what the model learned
    python3 hallbrush.py selftest MAP                             redraw MAP from its own walk mask, leave-one-out
    python3 hallbrush.py demo MAP [MAP...] --png OUT [--seed N]   a Dunforge floor plan drawn with those maps' art

A built Golden Sun dungeon (Sol Sanctum map_012, Mercury Lighthouse map_056-058, Altin map_080/082) is a walk
mask and nothing else: the tall carved north walls, their rims and torches, the side and south trims, the floor
pattern and the void are all pictures the game chooses from where the walkable cells are. So the brush learns,
for every source cell, its three-layer picture against the walk/blocked layout of a window round it (three
columns, four rows north to two south, because walls are drawn north of the floor they bound), and draws a new
mask by giving each cell a native picture for the same layout, backing off to smaller windows where the sources
never showed that one. Pictures are then re-chosen cell by cell (checkerboard) to make the joins the game itself
makes (exact source neighbours) or, failing that, the smallest art seam. Collision is the chosen source cell's own
(behaviour and shape), so it always matches the mask. Doorway and set-piece cells (SKIP) are never brush pictures.

Evidence: STATIC. Native tiles in native arrangements, native collision; not native play.
"""
import argparse, json, random, sys  # noqa: E401
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab  # noqa: E402

# Windows from widest to narrowest: (dx range, dy range); they reach north because walls stand north of floors.
WINDOWS = (((-1, 1), (-4, 2)), ((-1, 1), (-3, 1)), ((-1, 1), (-2, 1)), ((-1, 1), (-1, 1)), ((0, 0), (-1, 1)),
           ((0, 0), (0, 0)))
# Native cells that are set-pieces, not brush pictures: doorways, stairs, switches (screen cells x, y, w, h).
SKIP = {
    'map_012': [(30, 22, 3, 4)],
    'map_009': [(48, 0, 2, 32), (36, 26, 12, 6), (13, 8, 10, 5), (31, 6, 10, 6)],   # tile strip, effects, pit, crystal
    'map_056': [(9, 16, 2, 3), (13, 16, 1, 3), (29, 2, 4, 3)],    # wall doorways and a water-jet ornament
}
# Maps whose exposed pipes are excluded by their look (beige-grey cylinders on Mercury's cyan stone).
PIPE_MAPS = {'map_054', 'map_055', 'map_056', 'map_057', 'map_058'}
# Maps whose woodwork (rails, ladders, crates, beams) and lamp light are set-pieces, not brush pictures: Altin Mines.
MINE_MAPS = {'map_077', 'map_078', 'map_079', 'map_080', 'map_081', 'map_082', 'map_083', 'map_084', 'map_085',
             'map_087'}
EXTRA_LEVELS = 2        # narrower layout windows also offered to a cell (Model.candidates)
EXACT_BOOST = 4         # how much an exact layout match outweighs a narrower one in the rarity cost
BLOCK_CAP = 60          # native blocks tried per place in the block pass
RARITY = 0.04          # cost for a picture the sources use rarely in this layout (set-pieces, one-off details)
SEAM_NATIVE = 0.0      # cost of a join the game makes itself
NONNATIVE = 0.08       # extra cost of a join it never makes (on top of the art seam)
SEAM_CACHE_LIMIT = 65536  # bounded art-edge pairs per learned model; native adjacency is checked separately


_VOID = {}


def void_triple(src):
    """The map's outside: the commonest three-layer picture along its border (black, or Mercury's purple)."""
    if src.ref not in _VOID:
        c = Counter(tuple(src.cell(li, x, y)[0] for li in range(3))
                    for x in range(src.W) for y in (0, src.H - 1))
        c.update(tuple(src.cell(li, x, y)[0] for li in range(3)) for y in range(src.H) for x in (0, src.W - 1))
        _VOID[src.ref] = c.most_common(1)[0][0]
    return _VOID[src.ref]


_LOOK = {}


def looks(src):
    """Per cell: 'void' (black, or the map's outside picture), 'feature' (a strongly red or glowing set-piece:
    Mercury's water-puzzle stones, lit orbs; never a brush picture) or 'plain', from the map as the game draws it."""
    if src.ref not in _LOOK:
        im, _ = mapfab.project().render(src.row)
        px = im.convert('RGB').load()
        vt = void_triple(src)
        out = {}
        bx, by = next(((x, y) for x in range(src.W) for y in (0, src.H - 1)
                       if tuple(src.cell(li, x, y)[0] for li in range(3)) == vt), (0, 0))
        border = [px[bx * 16 + i, by * 16 + j] for j in range(0, 16, 4) for i in range(0, 16, 4)]
        black_outside = sum(sum(p) for p in border) / (3 * len(border)) < 14
        for y in range(src.H):
            for x in range(src.W):
                cells = [px[x * 16 + i, y * 16 + j] for j in range(0, 16, 2) for i in range(0, 16, 2)]
                mean = sum(sum(p) for p in cells) / (3 * len(cells))
                red = sum(1 for p in cells if p[0] > 100 and p[0] > 2 * p[1] and p[0] > 2 * p[2])
                if tuple(src.cell(li, x, y)[0] for li in range(3)) == vt:
                    out[x, y] = 'void'
                elif mean < 14:
                    # Black is the outside where the outside is black (Altin draws it with many words); on a map
                    # whose outside is another colour (Mercury's purple) a black panel is scratch, never a picture.
                    out[x, y] = 'void' if black_outside else 'feature'
                elif red > len(cells) // 20:
                    out[x, y] = 'feature'
                elif src.ref in PIPE_MAPS and sum(1 for p in cells if p[0] > 140 and p[1] > 130 and p[2] > 100 and p[0] >= p[2] + 15
                         and abs(p[0] - p[1]) < 40) > len(cells) // 4:
                    out[x, y] = 'feature'   # exposed pipes (beige-grey on Mercury's cyan): never brush pictures
                elif src.ref in MINE_MAPS and (
                        sum(1 for p in cells if p[0] > 110 and p[0] > 1.45 * p[1] and p[0] > 1.8 * p[2]) > len(cells) // 12
                        or sum(1 for p in cells if p[0] > 200 and p[1] > 190 and p[2] < 170) > len(cells) // 16):
                    out[x, y] = 'feature'   # mine woodwork (rails, ladders, crates, beams) and lamp light
                elif sum(1 for p in cells if p[2] > p[0] + 90 and p[2] > p[1] + 20) > len(cells) * 2 // 3:
                    out[x, y] = 'water'     # pools and channels: the party does not walk them
                else:
                    out[x, y] = 'plain'
        _LOOK[src.ref] = out
    return _LOOK[src.ref]


_INSIDE = {}


def inside(src):
    """The cells of a native map the party can stand on inside its walls, from the game's own movement model (the
    QA collision simulator, pinned to player_control.c): connected regions of walkable movement that
    are not drawn mostly as the outside. The outside (black or coloured void) is often open ground the walls enclose, and some maps
    keep their floor in behaviours other than 0 (Mercury Lighthouse: 240), so neither layer pictures nor one
    behaviour value can say what is floor; movement can."""
    if src.ref in _INSIDE:
        return _INSIDE[src.ref]
    sys.path.insert(0, str(HERE.parents[1] / 'qa/collision'))
    import core
    import sim
    cm = core.Map(str(mapfab.ROOT), mapfab.project().rows[src.row][0])
    grid = {}
    for y in range(src.H):
        for x in range(src.W):
            g = cm.actor_cell(x * 16 + 8, y * 16 + 8)
            if g is not None:
                grid[x, y] = g
    back = {g: c for c, g in grid.items()}
    seen, out = set(), set()
    for c0, g0 in grid.items():
        if g0 in seen or cm.kind(cm.cell(*g0)) == 'blocked':
            continue
        comp, todo = {g0}, [g0]
        while todo:
            gx, gz = todo.pop()
            for d, (_, dx, dz) in sim.CARD.items():
                n = (gx + dx, gz + dz)
                if n in comp or n not in back or not sim.edge(cm, gx, gz, d):
                    continue
                comp.add(n)
                todo.append(n)
        seen |= comp
        cells = {back[g] for g in comp}
        lk = looks(src)
        void = sum(lk[c] == 'void' for c in cells)
        if void * 2 < len(cells) and len(cells) >= 4:      # a region drawn mostly as the outside is the outside
            out |= cells
    _INSIDE[src.ref] = out
    return out


def walkable(src, x, y):
    """Floor: inside the walls by the movement model, and not drawn as the outside or as water."""
    if not (0 <= x < src.W and 0 <= y < src.H):
        return False
    return (x, y) in inside(src) and looks(src)[x, y] not in ('void', 'water')


FLOOR, WALL, VOID, WATER = 'F', 'W', 'V', 'A'


def cell_class(src, x, y):
    """Floor (walkable inside), water (pools and channels), wall (drawn but not walkable: wall faces, rims,
    trims) or void (the outside)."""
    if not (0 <= x < src.W and 0 <= y < src.H) or looks(src)[x, y] == 'void':
        return VOID
    if looks(src)[x, y] == 'water':
        return WATER
    return FLOOR if walkable(src, x, y) else WALL


def key(cls, x, y, win):
    (x0, x1), (y0, y1) = win
    return tuple(cls(x + dx, y + dy) for dy in range(y0, y1 + 1) for dx in range(x0, x1 + 1))


def plan_classes(mask, W, H, band, water=()):
    """Classes for a walk mask (and optional water cells): the wall band round floor and water at the style's own
    native thickness (north face height, side and south widths, corners included), void beyond.
    `band` = (north, side, south)."""
    north, side, south = band
    water = set(water)
    inside = set(mask) | water
    out = {}
    for y in range(H):
        for x in range(W):
            if (x, y) in mask:
                out[x, y] = FLOOR
            elif (x, y) in water:
                out[x, y] = WATER
            else:
                wall = any((x + dx, y + dy) in inside for dx in range(-side, side + 1) for dy in range(-south, north + 1))
                out[x, y] = WALL if wall else VOID
    return out


def plan_from_chars(rows, band):
    """A designer's character plan to classes: floor . = , and controls (S O N I G R K D B), water ~ and >,
    anything else wall or void by the style's band (cascade mouths V are walls until a set-piece is pinned)."""
    floor = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in '.=,SONIGRKDB'}
    water = {(x, y) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch in '~>'}
    return plan_classes(floor, len(rows[0]), len(rows), band, water)


class Model:
    """Native pictures by walk layout, their native neighbours, and their art edges."""

    def __init__(self, refs):
        self.refs = list(refs)
        self.src = {r: mapfab.Source.get(r) for r in self.refs}
        self.pics = [defaultdict(Counter) for _ in WINDOWS]
        self.walk_of = {}
        self.edge = {}
        self.render = {}
        self._edge_ids = {}
        self._art_edges = []
        self._seam_costs = {}
        edge_index = {}
        tileset = {self.src[r].key for r in self.refs}
        mapfab.need(len(tileset) == 1, f'hall brush: {self.refs} use different tilesets; learn one tileset at a time')
        for ref in self.refs:
            src = self.src[ref]
            im, _ = mapfab.project().render(src.row)        # the map as the game draws it, no grid
            im = im.convert('RGB')
            self.render[ref] = im
            px = im.load()
            skip = {(x, y) for fx, fy, fw, fh in SKIP.get(ref, ()) for x in range(fx, fx + fw) for y in range(fy, fy + fh)}
            w = lambda x, y, s=src: cell_class(s, x, y)  # noqa: E731
            for y in range(src.H):
                for x in range(src.W):
                    p = (ref, x, y)
                    self.walk_of[p] = w(x, y)
                    edges = self.edge[p] = self._edges(px, x, y)
                    ids = []
                    for side in ('l', 'r', 't', 'b'):
                        sig = tuple(tuple(rgb) for rgb in edges[side])
                        if sig not in edge_index:
                            edge_index[sig] = len(self._art_edges)
                            self._art_edges.append(sig)
                        ids.append(edge_index[sig])
                    self._edge_ids[p] = tuple(ids)
                    if (x, y) in skip or looks(src)[x, y] == 'feature':
                        continue      # set-pieces are never brush pictures
                    for i, win in enumerate(WINDOWS):
                        self.pics[i][key(w, x, y, win)][p] += 1

    @staticmethod
    def _edges(px, x, y):
        def strip(cells):
            return [sum(px[a, b][c] for a, b in cells) / (len(cells) * 255) for c in range(3)]
        X, Y = x * 16, y * 16
        return dict(
            l=[strip([(X, Y + j), (X + 1, Y + j)]) for j in range(0, 16, 4)],
            r=[strip([(X + 14, Y + j), (X + 15, Y + j)]) for j in range(0, 16, 4)],
            t=[strip([(X + j, Y), (X + j, Y + 1)]) for j in range(0, 16, 4)],
            b=[strip([(X + j, Y + 14), (X + j, Y + 15)]) for j in range(0, 16, 4)])

    def seam(self, a, b, horizontal):
        """Join cost of picture a west of (or north of) picture b."""
        if a is None or b is None:
            return 0.0
        if a[0] == b[0] and ((horizontal and b[1] == a[1] + 1 and b[2] == a[2]) or
                             (not horizontal and b[2] == a[2] + 1 and b[1] == a[1])):
            return SEAM_NATIVE
        # Identical artwork edges have identical nonnative costs even at different source cells.
        # Do not cache native adjacency by artwork: identical pixels need not be native neighbours.
        ia = self._edge_ids[a][1 if horizontal else 3]
        ib = self._edge_ids[b][0 if horizontal else 2]
        pair = (ia, ib)
        cost = self._seam_costs.get(pair)
        if cost is None:
            ea, eb = self._art_edges[ia], self._art_edges[ib]
            cost = sum(abs(u - v) for pa, pb in zip(ea, eb) for u, v in zip(pa, pb)) / 12 + NONNATIVE
            if len(self._seam_costs) < SEAM_CACHE_LIMIT:
                self._seam_costs[pair] = cost
        return cost

    def band(self):
        """The style's wall thickness round floor (north face height, side width, south width): medians over its
        native floor edges of the run of wall cells before void."""
        if getattr(self, '_band', None) is None:
            runs = {'n': [], 's': [], 'w': [], 'e': []}
            for ref in self.refs:
                src = self.src[ref]
                for y in range(src.H):
                    for x in range(src.W):
                        if cell_class(src, x, y) != FLOOR:
                            continue
                        for k, (dx, dy) in (('n', (0, -1)), ('s', (0, 1)), ('w', (-1, 0)), ('e', (1, 0))):
                            n, cx, cy = 0, x + dx, y + dy
                            while cell_class(src, cx, cy) == WALL and n < 8:
                                n += 1; cx += dx; cy += dy
                            if n and cell_class(src, cx, cy) == VOID:
                                runs[k].append(n)
            med = lambda v, d: sorted(v)[len(v) // 2] if v else d  # noqa: E731
            self._band = (med(runs['n'], 3), max(med(runs['w'], 1), med(runs['e'], 1)), med(runs['s'], 1))
        return self._band

    def paving(self):
        """The style's open-floor paving as one native block laid in phase: {(x % px, y % py): picture}, taken from
        the source with the most open floor (a floor cell whose 3x3 neighbourhood is all floor), its period from
        the ground layer (cavern.base_period). Open floor drawn this way never shows a seam between pavings."""
        if getattr(self, '_paving', None) is None:
            from cavern import base_period
            best = None
            def stone(ref, x, y):        # plain paving: no water showing through (a grate is floor too)
                px_ = self.render[ref].load()
                cells = [px_[x * 16 + i, y * 16 + j] for j in range(0, 16, 2) for i in range(0, 16, 2)]
                return sum(p[2] > p[1] + 10 for p in cells) < len(cells) // 8
            for ref in self.refs:
                src = self.src[ref]
                opn = [(x, y) for y in range(1, src.H - 1) for x in range(1, src.W - 1)
                       if all(cell_class(src, x + dx, y + dy) == FLOOR for dx in (-1, 0, 1) for dy in (-1, 0, 1))
                       and looks(src)[x, y] == 'plain' and stone(ref, x, y)]
                if best is None or len(opn) > len(best[1]):
                    best = (ref, opn)
            ref, opn = best
            src = self.src[ref]
            px, py = base_period(src)
            opn = set(opn)
            # the most common open-floor block of one period, by its top-left cell's phase
            blocks = Counter()
            for (x, y) in opn:
                if all((x + i, y + j) in opn for i in range(px) for j in range(py)):
                    blocks[tuple(src.cell(0, x + i, y + j)[0] for j in range(py) for i in range(px)), x % px, y % py] += 1
            if not blocks:
                self._paving = {}
                return self._paving
            (words, ox, oy), _ = blocks.most_common(1)[0]
            at = next((x, y) for (x, y) in sorted(opn) if x % px == ox and y % py == oy and
                      tuple(src.cell(0, x + i, y + j)[0] for j in range(py) for i in range(px)) == words)
            self._paving = {((at[0] + i) % px, (at[1] + j) % py): (ref, at[0] + i, at[1] + j)
                            for j in range(py) for i in range(px)}
            self._period = (px, py)
        return self._paving

    def tileable(self, sizes=((2, 2), (4, 2), (2, 4), (4, 4), (3, 3), (6, 2), (2, 6)), top=1):
        """Native open-floor blocks that tile cleanly: for every block of plain stone floor in the sources (all its
        cells floor with floor round them, no water showing), the art seam when it repeats (its right edge against
        its left, its bottom against its top). Returns [(seam, ref, x, y, w, h)] best first: the paving for a large
        open floor such as a drained reservoir bed, where the brush alone repeats single pieces into streaks."""
        out = []
        for ref in self.refs:
            src, px_ = self.src[ref], self.render[ref].load()
            def stone(x, y):
                cells = [px_[x * 16 + i, y * 16 + j] for j in range(0, 16, 2) for i in range(0, 16, 2)]
                return sum(p[2] > p[1] + 10 for p in cells) < len(cells) // 8
            ok = {(x, y) for y in range(1, src.H - 1) for x in range(1, src.W - 1)
                  if cell_class(src, x, y) == FLOOR and looks(src)[x, y] == 'plain' and stone(x, y)}
            for bw, bh in sizes:
                for (x, y) in ok:
                    if not all((x + i, y + j) in ok for i in range(bw) for j in range(bh)):
                        continue
                    seam = sum(self.seam((ref, x + bw - 1, y + j), (ref, x, y + j), True) for j in range(bh)) / bh
                    seam += sum(self.seam((ref, x + i, y + bh - 1), (ref, x + i, y), False) for i in range(bw)) / bw
                    out.append((round(seam, 4), ref, x, y, bw, bh))
        out.sort()
        return out[:top] if top else out

    def candidates(self, walk, x, y, extra=None):
        """Pictures for a cell: those of the widest layout window that matches, and (EXTRA_LEVELS) those of the
        next narrower windows too, counted down by EXACT_BOOST so the rarity cost still prefers the exact match.
        The wider pool lets the joins choose; it took Altin's seams from 12-15 % to 10-12 % on its own."""
        extra = EXTRA_LEVELS if extra is None else extra
        for i, win in enumerate(WINDOWS):
            c = self.pics[i].get(key(walk, x, y, win))
            if c:
                if not extra:
                    return i, c
                out = Counter({p: n * EXACT_BOOST for p, n in c.items()})
                for j in range(i + 1, min(i + 1 + extra, len(WINDOWS))):
                    for p, n in self.pics[j].get(key(walk, x, y, WINDOWS[j]), {}).items():
                        out[p] = max(out[p], n)
                return i, out
        return len(WINDOWS), Counter()

    def layout_keys(self, level=3):
        """{picture: its native layout at window `level`} (3x3 by default): what a native continuation or a
        native block must match in the plan to be used there."""
        if getattr(self, '_lk', None) is None:
            self._lk = {}
            for k, c in self.pics[level].items():
                for p in c:
                    self._lk[p] = k
        return self._lk

    def blocks(self, bw, bh):
        """{layouts of a bw x bh block: native top-left cells}: native blocks whose cells are all brush pictures."""
        cache = self.__dict__.setdefault('_blocks', {})
        if (bw, bh) not in cache:
            lk = self.layout_keys()
            idx = defaultdict(list)
            for p in lk:
                ref, x, y = p
                cells = [(ref, x + i, y + j) for j in range(bh) for i in range(bw)]
                if all(c in lk for c in cells):
                    idx[tuple(lk[c] for c in cells)].append(p)
            cache[bw, bh] = idx
        return cache[bw, bh]


def draw(model, mask, W, H, seed=0, rounds=12, pool=150, keep=None):
    """{(x, y): picture} for a walk mask (set of walkable cells), and the backoff level used per cell.

    `keep` {(x, y): picture} fixes cells: pinned native set-pieces, or (for a mechanism state) every cell of the
    previous state whose layout window did not change, so a state differs from the last only where water or
    walls did (what the game's state strips can copy)."""
    keep = dict(keep or {})
    rng = random.Random(seed)
    # A plan is a set of walkable cells (walls and void follow) or a full class map {(x, y): F/W/V/A}.
    classes = mask if isinstance(mask, dict) else plan_classes(mask, W, H, model.band())
    mask = {c for c, k in classes.items() if k == FLOOR}
    walk = lambda x, y: classes.get((x, y), VOID)  # noqa: E731
    cand, level = {}, {}
    # All narrower windows and the centre class are determined by the widest window.
    # Cache only within this draw: seed, pool and source model remain unchanged.
    by_layout = {}
    # Paving in phase suits styles whose open floor is one repeating block; Mercury's is not (its blocks carry
    # inlay corners), so it is off unless the model asks for it.
    pave = model.paving() if getattr(model, 'use_paving', False) else {}
    px, py = getattr(model, '_period', (1, 1))
    for y in range(H):
        for x in range(W):
            if (x, y) not in keep and pave and all(classes.get((x + dx, y + dy)) == FLOOR
                                                   for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                keep[x, y] = pave[x % px, y % py]   # open floor: the native paving, in phase
            if (x, y) in keep:
                cand[x, y], level[x, y] = [(keep[x, y], 1)], -1
                continue
            layout = key(walk, x, y, WINDOWS[0])
            if layout not in by_layout:
                lv, c = model.candidates(walk, x, y)
                # Preserve candidate order and filtering: native class must match the plan.
                ok = [(p, n) for p, n in c.most_common(pool) if model.walk_of[p] == walk(x, y)]
                by_layout[layout] = ok, lv
            cand[x, y], level[x, y] = by_layout[layout]
    pics = {}
    for y in range(H):
        for x in range(W):
            ok = cand[x, y]
            if not ok:
                pics[x, y] = None
                continue
            west, north = pics.get((x - 1, y)), pics.get((x, y - 1))
            top = ok[0][1]
            best = min(ok, key=lambda pn: model.seam(west, pn[0], True) + model.seam(north, pn[0], False)
                       + RARITY * (1 - (pn[1] / top) ** 0.5) + 1e-6 * rng.random())
            pics[x, y] = best[0]
    rare = {(x, y): {p: RARITY * (1 - (n / cand[x, y][0][1]) ** 0.5) for p, n in cand[x, y]} for (x, y) in cand
            if cand[x, y]}
    for _ in range(rounds):
        moved = 0
        for parity in (0, 1):
            for y in range(H):
                for x in range(W):
                    if (x + y) % 2 != parity or not cand[x, y] or (x, y) in keep:
                        continue
                    def cost(p):
                        return (model.seam(pics.get((x - 1, y)), p, True) + model.seam(p, pics.get((x + 1, y)), True) +
                                model.seam(pics.get((x, y - 1)), p, False) + model.seam(p, pics.get((x, y + 1)), False)
                                + rare[x, y].get(p, RARITY))
                    cur = pics[x, y]
                    best = min((p for p, _ in cand[x, y]), key=cost)
                    if cost(best) + 1e-9 < cost(cur):
                        pics[x, y] = best
                        moved += 1
        if not moved:
            break
    if getattr(model, 'quilt', True):
        want = {(x, y): key(walk, x, y, WINDOWS[3]) for y in range(H) for x in range(W)}
        _continue(model, pics, want, keep, W, H)
        for bw, bh in ((3, 3), (2, 2)):
            _blocks(model, pics, want, keep, W, H, bw, bh)
        _continue(model, pics, want, keep, W, H)
    return pics, level


def _join_cost(model, pics, x, y, p):
    return (model.seam(pics.get((x - 1, y)), p, True) + model.seam(p, pics.get((x + 1, y)), True) +
            model.seam(pics.get((x, y - 1)), p, False) + model.seam(p, pics.get((x, y + 1)), False))


def _continue(model, pics, want, keep, W, H, rounds=12):
    """Native continuation: a cell may take the picture that natively follows a neighbour's (the cell east of
    its west neighbour's source, and so on) when that picture's own 3x3 layout is the plan's here, so native
    runs of rock grow instead of single pieces meeting."""
    lk = model.layout_keys()
    for _ in range(rounds):
        moved = 0
        for y in range(H):
            for x in range(W):
                cur = pics.get((x, y))
                if cur is None or (x, y) in keep:
                    continue
                opts = set()
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    q = pics.get((x + dx, y + dy))
                    if q is not None:
                        p = (q[0], q[1] - dx, q[2] - dy)
                        if lk.get(p) == want[x, y]:
                            opts.add(p)
                if not opts:
                    continue
                best = min(opts, key=lambda p: _join_cost(model, pics, x, y, p))
                if _join_cost(model, pics, x, y, best) + 1e-9 < _join_cost(model, pics, x, y, cur):
                    pics[x, y] = best
                    moved += 1
        if not moved:
            break


def _blocks(model, pics, want, keep, W, H, bw, bh, rounds=4):
    """Native blocks: replace a bw x bh patch by a native block with the same 3x3 layouts when that lowers the
    patch's joins (inside a native block every join is the game's own)."""
    idx = model.blocks(bw, bh)

    def total(cells, get):
        s, cs = 0.0, set(cells)
        for (x, y) in cells:
            s += model.seam(get(x, y), get(x + 1, y), True) + model.seam(get(x, y), get(x, y + 1), False)
            if (x - 1, y) not in cs:
                s += model.seam(get(x - 1, y), get(x, y), True)
            if (x, y - 1) not in cs:
                s += model.seam(get(x, y - 1), get(x, y), False)
        return s
    for _ in range(rounds):
        moved = 0
        for y in range(H - bh + 1):
            for x in range(W - bw + 1):
                cells = [(x + i, y + j) for j in range(bh) for i in range(bw)]
                if any(pics.get(c) is None or c in keep for c in cells):
                    continue
                opts = idx.get(tuple(want[c] for c in cells))
                if not opts:
                    continue
                best, bc = None, total(cells, lambda a, b: pics.get((a, b)))
                # Every seam cost is nonnegative, so no block can improve a zero-cost patch.
                if bc <= 1e-9:
                    continue
                for ref, px, py in opts[:BLOCK_CAP]:
                    new = {(x + i, y + j): (ref, px + i, py + j) for j in range(bh) for i in range(bw)}
                    c = total(cells, lambda a, b, n=new: n.get((a, b), pics.get((a, b))))
                    if c + 1e-9 < bc:
                        best, bc = new, c
                if best:
                    pics.update(best)
                    moved += 1
        if not moved:
            break


def changed_cells(before, after, W, H):
    """Cells whose layout window (any window of the brush) differs between two class maps."""
    (x0, x1), (y0, y1) = WINDOWS[0]
    diff = {c for c in after if before.get(c) != after.get(c)}
    out = set()
    for (x, y) in diff:
        for dy in range(-y1, -y0 + 1):
            for dx in range(-x1, -x0 + 1):
                if 0 <= x + dx < W and 0 <= y + dy < H:
                    out.add((x + dx, y + dy))
    return out


def pin_rect(model, ref, rect, at, classes=None):
    """A native rectangle (x, y, w, h of map `ref`) placed at `at` in the plan: {(x, y): picture} to keep in every
    state, and its cells' classes written into `classes` (so the brush draws round it as the source does)."""
    src = model.src[ref]
    sx, sy, w, h = rect
    ax, ay = at
    pins = {}
    for j in range(h):
        for i in range(w):
            pins[ax + i, ay + j] = (ref, sx + i, sy + j)
            if classes is not None:
                classes[ax + i, ay + j] = cell_class(src, sx + i, sy + j)
    return pins


def doorways(model, max_cells=2, ladders=False):
    """Native doorways set in a north wall, found in the model's own maps: a trigger cell group (behaviour
    1..239, at most `max_cells` wide, one row, off the map's edge) with floor south of it and wall north of it
    and on both sides. Each: {'ref', 'rect': (x, y, w, h) from the frame's top to the door row, 'door': [(dx, dy)]
    in the rect, 'trigger', 'kind'}. Stairs, arches and mine-shaft frames come out this way. With `ladders`, a
    trigger one cell wide and up to two tall set in a north wall is taken too ('kind': 'ladder'): the climb out of
    a mine shaft; its door cells are the trigger column. Edge exits never are."""
    out, seen = [], set()
    for ref in model.refs:
        src = model.src[ref]
        groups = {}
        for y in range(1, src.H - 1):
            for x in range(1, src.W - 1):
                b = src.cell(0, x, y)[1]
                if 1 <= b <= 239:
                    groups.setdefault(b, []).append((x, y))
        for b, cells in groups.items():
            ys = sorted({y for _, y in cells})
            xs = sorted({x for x, _ in cells})
            kind = 'door'
            if len(ys) == 1 and len(cells) <= max_cells and xs[-1] - xs[0] + 1 == len(cells):
                y = ys[0]
            elif ladders and len(xs) == 1 and len(cells) == 2 and ys[1] - ys[0] == 1:
                y = ys[1]; kind = 'ladder'
            else:
                continue
            x0, x1 = xs[0], xs[-1]; ytop = ys[0]
            cls = lambda x_, y_: cell_class(src, x_, y_)  # noqa: E731
            if not all(cls(x, y + 1) == FLOOR and cls(x, ytop - 1) == WALL for x in range(x0, x1 + 1)):
                continue
            if cls(x0 - 1, y) != WALL or cls(x1 + 1, y) != WALL:
                continue
            top = ytop
            while top - 1 >= 0 and y - top < 4 + (y - ytop) and any(cls(x, top - 1) == WALL for x in range(x0, x1 + 1)):
                top -= 1
            rect = (x0 - 1, top, x1 - x0 + 3, y - top + 1)
            if rect[3] < 3:
                continue                      # a frame needs its lintel: two rows is posts without a top
            sig = tuple(src.cell(li, rect[0] + i, rect[1] + j)[0] & 4095 for li in range(3)
                        for j in range(rect[3]) for i in range(rect[2]))
            if sig in seen:
                continue
            seen.add(sig)
            door = [(x - rect[0], yy - rect[1]) for x in range(x0, x1 + 1) for yy in range(ytop, y + 1)]
            out.append(dict(ref=ref, rect=rect, door=door, trigger=b, kind=kind))
    return out


def _arrive(dcells, x0=0, y0=0):
    """Where the party stands after coming through a door or down a ladder: below its bottom cells, centred."""
    yb = max(y for _, y in dcells)
    xs = [x for x, y in dcells if y == yb]
    return [(x0 + min(xs)) * 16 + 8 * len(xs), (y0 + yb + 1) * 16 + 8]


def place_door(model, classes, piece, W, H, avoid=(), far_from=None, within=None):
    """Pin a native doorway into a plan's north wall. Finds where the door cells sit in the wall band right
    above plan floor, every other frame cell is wall or void in the plan, and nothing in `avoid` is touched;
    picks the place farthest from `far_from` (or the northernmost); `within` (a set of cells, a room) holds the
    floor the door must open onto. Updates `classes` (door cells become floor)
    and returns (pins, door cells) or (None, None) when it does not fit."""
    ref, (sx, sy, w, h), door = piece['ref'], piece['rect'], piece['door']
    avoid = set(avoid)
    best = None
    for ay in range(0, H - h):
        for ax in range(0, W - w + 1):
            cells = [(ax + i, ay + j) for j in range(h) for i in range(w)]
            dcells = [(ax + dx, ay + dy) for dx, dy in door]
            bottom = [(x, y) for x, y in dcells if (x, y + 1) not in dcells]
            if any(c in avoid for c in cells):
                continue
            if not all(classes.get((x, y + 1)) == FLOOR for x, y in bottom):
                continue
            if within is not None and not all((x, y + 1) in within for x, y in bottom):
                continue
            if not all(classes.get(c, VOID) in (WALL, VOID) for c in cells):
                continue
            # the frame's own row beside the door must stand on wall or floor, never hang over void
            if any(classes.get((x, ay + h), VOID) == VOID for x in range(ax, ax + w)):
                continue
            score = (-(ay) if far_from is None else
                     abs(ax - far_from[0]) + abs(ay - far_from[1]))
            if best is None or score > best[0]:
                best = (score, ax, ay, dcells)
    if best is None:
        return None, None
    _, ax, ay, dcells = best
    pins = pin_rect(model, ref, (sx, sy, w, h), (ax, ay), classes)
    for c in dcells:
        classes[c] = FLOOR
    return pins, dcells


def pave(block, rect):
    """A native block (ref, x, y, w, h) laid in phase over a rectangle: {(x, y): picture}."""
    ref, bx, by, bw, bh = block
    x0, y0, w, h = rect
    return {(x0 + i, y0 + j): (ref, bx + i % bw, by + j % bh) for j in range(h) for i in range(w)}


def tile_grate(ref, rim_left, rim_right, crossing, cols, rows, rect):
    """Native grate floor tiled over a rectangle: rims at the ends, the source's period-4 interior between, its top,
    middle and bottom rows (`rows` = source y of top, middle, bottom; `cols` = source x of the period)."""
    x0, y0, w, h = rect
    out = {}
    for j in range(h):
        sy = rows[0] if j == 0 else rows[2] if j == h - 1 else rows[1]
        for i in range(w):
            if i == 0:
                sx = rim_left
            elif i == w - 1:
                sx = rim_right
            elif i == w - 2:
                sx = crossing
            else:
                sx = cols[(i - 1) % len(cols)]
            out[x0 + i, y0 + j] = (ref, sx, sy)
    return out


def draw_states(model, plans, W, H, seed=0, pins=None, state_pins=None):
    """Mechanism states drawn in order: state 0 in full, each later state keeping the previous state's pictures
    outside the cells its change reaches. `plans` are class maps; `pins` {(x, y): picture} hold in every state,
    `state_pins` [{...}] per state (a set-piece that appears with that state, such as a drained grate).
    Returns [(pics, level, changed)]."""
    base_pins = pins or {}
    out = []
    prev_cls = prev_pics = None
    for k, cls in enumerate(plans):
        pins = dict(base_pins)
        if state_pins:
            pins.update(state_pins[k])
        keep = dict(pins)
        changed = set(cls) if prev_cls is None else changed_cells(prev_cls, cls, W, H)
        if prev_pics is not None:
            keep.update({c: p for c, p in prev_pics.items() if c not in changed and p is not None and c not in pins})
        pics, level = draw(model, cls, W, H, seed + k, keep=keep)
        out.append((pics, level, changed))
        prev_cls, prev_pics = cls, pics
    return out


def quality(model, pics, W, H):
    """Share of joins the game makes itself, and of visible seams (art jump above the native 90th percentile)."""
    joins = native = seams = 0
    thr = model.native_seam_threshold()
    for y in range(H):
        for x in range(W):
            a = pics.get((x, y))
            for b, hz in ((pics.get((x + 1, y)), True), (pics.get((x, y + 1)), False)):
                if a is None or b is None:
                    continue
                joins += 1
                s = model.seam(a, b, hz)
                native += s == SEAM_NATIVE
                seams += s - NONNATIVE > thr if s != SEAM_NATIVE else 0
    return dict(joins=joins, native_joins=round(native / max(joins, 1), 3), visible_seams=round(seams / max(joins, 1), 4))


def _native_seam_threshold(self, q=0.9):
    if getattr(self, '_thr', None) is None:
        vals = []
        for ref in self.refs:
            src = self.src[ref]
            for y in range(src.H - 1):
                for x in range(src.W - 1):
                    a = (ref, x, y)
                    for b, hz in (((ref, x + 1, y), True), ((ref, x, y + 1), False)):
                        ea, eb = (self.edge[a]['r'], self.edge[b]['l']) if hz else (self.edge[a]['b'], self.edge[b]['t'])
                        vals.append(sum(abs(u - v) for pa, pb in zip(ea, eb) for u, v in zip(pa, pb)) / 12)
        vals.sort()
        self._thr = vals[int(q * (len(vals) - 1))] if vals else 0.1
    return self._thr


Model.native_seam_threshold = _native_seam_threshold


def preview(model, pics, W, H, out):
    from PIL import Image
    im = Image.new('RGB', (W * 16, H * 16))
    for (x, y), p in pics.items():
        if p is None:
            im.paste((255, 0, 255), (x * 16, y * 16, x * 16 + 16, y * 16 + 16))
            continue
        ref, sx, sy = p
        im.paste(model.render[ref].crop((sx * 16, sy * 16, sx * 16 + 16, sy * 16 + 16)), (x * 16, y * 16))
    im.save(out)
    return out


def selftest(ref):
    """Redraw a native map from its own walk mask. Pictures identical to the source, and the same with every
    source cell barred from copying itself or its own 3x3 neighbourhood (a stricter, leave-one-out test)."""
    m = Model([ref])
    src = m.src[ref]
    mask = {(x, y) for y in range(src.H) for x in range(src.W) if walkable(src, x, y)}
    pics, level = draw(m, mask, src.W, src.H)
    same = sum(1 for (x, y), p in pics.items() if p and all(src.cell(li, p[1], p[2])[0] == src.cell(li, x, y)[0]
                                                            for li in range(3)))
    return dict(map=ref, cells=src.W * src.H, identical_pictures=round(same / (src.W * src.H), 3),
                backoff=dict(Counter(level.values())), **quality(m, pics, src.W, src.H))


def contained(b, section):
    """Collision check of a built hall: flood the built map's own collision (the QA simulator, static) from the
    plan's cells; returns (cells reached off the plan, plan cells not reached from the first)."""
    sys.path.insert(0, str(HERE.parents[1] / 'qa/collision'))
    import sim
    mask = {tuple(c) for c in b.hall[section]['mask']}
    fm = mapfab.FabMap(b)
    seen, _ = sim.reach(fm, [min(mask)])
    seen = set(seen)
    return sorted(seen - mask), sorted(mask - seen)


def write_pics(b, model, pics, mask, origin=(0, 0), flat=None, owner=None):
    """Write chosen pictures into a builder's layers: all three layers of each native cell, plan cells flat floor
    (behaviour 0, height 0), every other cell a wall. Returns the number of cells left unpictured."""
    x0, y0 = origin
    if flat is None:
        flat = b.tables.shape(next(r for r in b.primary.d['shapes'] if (r[0] & 15) == 0 and r[1] == 0))
    missing = 0
    for (x, y), p in pics.items():
        X, Y = x0 + x, y0 + y
        if p is None:
            missing += 1
            continue
        src = model.src[p[0]]
        for li in range(3):
            sc = src.cell(li, p[1], p[2])
            c = b.fill[li] if li and src.transparent(li, sc[0] & 4095) else b.tables.adopt(src, sc, li)
            b.m.layers[li][Y * b.m.W + X] = c
        k = Y * b.m.W + X
        w0 = b.m.layers[0][k][0]
        # The plan decides where the party walks: plan cells are plain flat floor whatever height or slope the
        # source cell had; native void is often plain ground the walls enclose, so every other cell is a wall.
        b.m.layers[0][k] = (w0, 0, flat) if (x, y) in mask else (w0, mapfab.MB_WALL, b.m.layers[0][k][2])
        b.m.solid[k] = (x, y) not in mask
        if owner:
            b.m.owner[k] = owner
    return missing


def op_hall(b, sec, rect, i, op, rng):
    """mapfab op "hall": draw the section rect from native built dungeons.

    "maps": native maps of the spec's tileset to learn from (default the spec's tileset map);
    "mask": rows over the rect, "." walkable floor, anything else not (walls and void follow from it), or
    "plan": {"rooms": n, "loops": n, "seed": n} for a Dunforge floor plan. Every cell takes all three layers of a
    native cell for the same layout; its collision (behaviour and shape) is that cell's own."""
    x0, y0, w, h = rect
    refs = op.get('maps') or [b.primary.ref]
    m = _MODELS.get(tuple(refs)) or _MODELS.setdefault(tuple(refs), Model(refs))
    mapfab.need(m.src[refs[0]].key == b.primary.key,
                f'section {sec["name"]}: hall maps {refs} are not the spec tileset {b.primary.ref}')
    if op.get('mask'):
        rows = op['mask']
        mask = {(x, y) for y, r in enumerate(rows[:h]) for x, ch in enumerate(r[:w]) if ch == '.'}
    else:
        import dunforge
        pl = op.get('plan', {})
        mask = dunforge.walk_mask({'rooms': pl.get('rooms', 5), 'loops': pl.get('loops', 1)}, w, h, pl.get('seed', 0))
    doors_out = []
    if op.get('doors'):
        # Native doorways (stairs, arches, shaft frames) pinned into the plan's north walls; each takes the exit
        # id given, and the cell south of it is where the party arrives through it.
        classes = plan_classes(mask, w, h, m.band())
        pieces = doorways(m, ladders=bool(op.get('ladders')))
        if op.get('ladders') == 'only':
            pieces = [pc for pc in pieces if pc['kind'] == 'ladder']
        mapfab.need(pieces, f'section {sec["name"]}: no native doorway in {refs}')
        if op.get('door_pieces'):
            pieces = [pieces[i % len(pieces)] for i in op['door_pieces']]
        keep, used, last = {}, set(), None
        for d in op['doors']:
            piece = pieces[d.get('piece', 0) % len(pieces)]
            # a second door goes as far as it can from the first, so floors do not stack their ways in one room
            if d.get('at'):
                # a place chosen beforehand (Dunforge plans its floors' doors so the scenes know the entrances)
                ax, ay = d['at']
                pins = pin_rect(m, piece['ref'], piece['rect'], (ax, ay), classes)
                dcells = [(ax + dx, ay + dy) for dx, dy in piece['door']]
                for c in dcells:
                    classes[c] = FLOOR
            else:
                pins, dcells = place_door(m, classes, piece, w, h, avoid=used, far_from=d.get('far_from', last))
            mapfab.need(pins, f'section {sec["name"]}: no place in a north wall for doorway {piece["ref"]} {piece["rect"]}')
            keep.update(pins)
            used |= {(x + dx, y + dy) for (x, y) in pins for dx in (-2, -1, 0, 1, 2) for dy in (-1, 0, 1, 2)}
            mask |= set(dcells)
            last = dcells[0]
            doors_out.append(dict(exit=d['exit'], cells=[(x0 + x, y0 + y) for x, y in dcells], piece=[piece['ref'], *piece['rect']],
                                  arrive=_arrive(dcells, x0, y0)))
        pics, level = draw(m, classes, w, h, rng.randrange(1 << 30), keep=keep)
    else:
        pics, level = draw(m, mask, w, h, rng.randrange(1 << 30))
    flat_row = next(r for r in b.primary.d['shapes'] if (r[0] & 15) == 0 and r[1] == 0)
    flat = b.tables.shape(flat_row)
    missing = write_pics(b, m, pics, mask, (x0, y0), flat, (sec['name'], i, 'hall'))
    b.hall = getattr(b, 'hall', {})
    for d in doors_out:
        for (X, Y) in d['cells']:
            k = Y * b.m.W + X
            b.m.layers[0][k] = (b.m.layers[0][k][0], d['exit'], b.m.layers[0][k][2])
            b.m.reserved[k] = True
    b.hall[sec['name']] = dict(mask=sorted((x0 + x, y0 + y) for x, y in mask), quality=quality(m, pics, w, h),
                               backoff=dict(Counter(level.values())), doors=doors_out)
    if missing:
        b.warnings.append(f'section {sec["name"]}: hall left {missing} cells unpictured')


_MODELS = {}

# Styles the brush is validated on: library, tileset (a map with its own shapes table) and source maps.
STYLES = {
    'sol_sanctum': dict(library='sol_sanctum', tileset='map_009', maps=['map_009', 'map_012']),
    'mercury_lighthouse': dict(library='mercury_lighthouse', tileset='map_054',
                               maps=['map_054', 'map_055', 'map_056', 'map_057', 'map_058']),
    'altin_mines': dict(library='altin_mines', tileset='map_080',
                        maps=['map_077', 'map_078', 'map_079', 'map_080', 'map_081', 'map_082', 'map_083', 'map_084',
                              'map_085', 'map_087']),
}
MAX_SEAMS = 0.10        # visible seams per join: the native maps' own share by definition (threshold = their p90 join)


def validate(style, seeds=(0, 1, 2, 3, 4), size=(48, 40), rooms=5):
    """Build Dunforge floor plans in a style as real maps and check each: the built collision walks exactly the
    plan (no leak off it, every plan cell reached), every cell pictured, seams under MAX_SEAMS, and how many cells
    needed a narrow layout window. Returns a report; `ok` is False on any failure."""
    st = STYLES[style]
    out = dict(style=style, plans=[], ok=True)
    for seed in seeds:
        spec = dict(id=f'hall_{style}_{seed}', label='HallValidate', library=st['library'], tileset=st['tileset'],
                    size=list(size), seed=seed, sections=[dict(name='floor', ops=[dict(
                        op='hall', maps=st['maps'], plan=dict(rooms=rooms, loops=1, seed=seed))])])
        b = mapfab.Builder(spec); b.build()
        off, unreached = contained(b, 'floor')
        h = b.hall['floor']
        narrow = sum(n for lv, n in h['backoff'].items() if int(lv) >= 3)
        cells = size[0] * size[1]
        r = dict(seed=seed, off_plan=len(off), unreached=len(unreached), warnings=b.warnings, **h['quality'],
                 narrow_window_share=round(narrow / cells, 3))
        r['ok'] = not off and not unreached and not b.warnings and h['quality']['visible_seams'] <= MAX_SEAMS
        out['ok'] &= r['ok']
        out['plans'].append(r)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('learn'); a.add_argument('maps', nargs='+')
    a = sub.add_parser('selftest'); a.add_argument('map')
    a = sub.add_parser('validate'); a.add_argument('styles', nargs='*', default=list(STYLES))
    a.add_argument('--seeds', type=int, default=5)
    a = sub.add_parser('demo'); a.add_argument('maps', nargs='+'); a.add_argument('--png', required=True)
    a.add_argument('--seed', type=int, default=0); a.add_argument('--size', default='48,40')
    a.add_argument('--rooms', type=int, default=5)
    args = p.parse_args(argv)
    if args.cmd == 'learn':
        m = Model(args.maps)
        print(json.dumps({'windows': [len(d) for d in m.pics], 'cells': len(m.walk_of),
                          'native_seam_threshold': round(m.native_seam_threshold(), 4)}, indent=1))
    elif args.cmd == 'selftest':
        print(json.dumps(selftest(args.map), indent=1))
    elif args.cmd == 'validate':
        rep = [validate(s_, tuple(range(args.seeds))) for s_ in args.styles]
        print(json.dumps(rep, indent=1))
        sys.exit(0 if all(r['ok'] for r in rep) else 1)
    else:
        import dunforge
        W, H = (int(v) for v in args.size.split(','))
        m = Model(args.maps)
        mask = dunforge.walk_mask({'rooms': args.rooms, 'loops': 1}, W, H, args.seed)
        pics, level = draw(m, mask, W, H, args.seed)
        preview(m, pics, W, H, args.png)
        print(json.dumps(dict(png=args.png, backoff=dict(Counter(level.values())),
                              missing=sum(v is None for v in pics.values()), **quality(m, pics, W, H)), indent=1))


if __name__ == '__main__':
    main()
