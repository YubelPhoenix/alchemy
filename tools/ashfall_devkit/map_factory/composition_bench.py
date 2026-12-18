#!/usr/bin/env python3
"""Report-only composition benchmark: measures authored maps against vanilla Golden Sun settlements.

    composition_bench.py report SCENE... [--json FILE] [--markdown FILE]   measure, and place each in the vanilla range
    composition_bench.py baseline                                         the vanilla settlements' own ranges
    composition_bench.py screens SCENE --png FILE                          outline a scene's weakest screens on its art

SCENE is a scene name from the scene table (Kalay, NorthroadMoonlightVillage), or SCENE=ARRAY to name its entrance table.

Nothing here generates, edits or gates a map. The numbers are ADVISORY: they point a reviewer at places to look,
and a map inside every vanilla range can still be dull. Landmarks, mood and purpose are judged by eye.
Evidence level: STATIC (the host terrain model and the static first frame of the art).

Model. The play area is every cell the native movement model (tools/qa/collision/sim.py) joins to one of the
scene's own entrances; NPCs, events, ladders' scripts and opened doors are not simulated. A screen is the 15 x 10 cells the GBA shows with the camera
on a walkable cell, held inside the map. A look is the exact picture of one 16-pixel cell, so metatiles that
draw the same count once. Ground looks are the looks some walkable cell shows; anything else is an object.
"""
import argparse, json, os, re, statistics, sys
from collections import Counter, deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get('ASHFALL_ROOT') or HERE.parents[2]).resolve()
for p in ('tools/qa/map_graphics', 'tools/qa/collision'):
    sys.path.insert(0, str(ROOT / p))
import core, sim, terrain, viewer  # noqa: E402

# Outdoor settlements of the original game. Left out: Vault (Ashfall has edited its map) and Altin (its static picture
# is the flooded village, which hides most of the ground the party later walks on).
VANILLA = ('Vale', 'ValePlaza', 'ValeKradensCottage', 'Bilibin', 'Kolima', 'Imil', 'FuchinTempleGrounds',
           'LamaTemple', 'Kalay', 'Lunpa', 'Tolbi', 'Suhalla', 'Lalivero')
SCREEN = (15, 10)
Q = 65536
CARD = ((1, 0, 'E'), (0, 1, 'S'), (-1, 0, 'W'), (0, -1, 'N'))

# name: (what it says, which side of the vanilla range deserves a look)
METRICS = {
    'walkable_share': ('walkable cells / map cells', 'both'),
    'levels': ('standing heights holding at least 2% of the play area', 'low'),
    'off_main_level': ('share of the play area not on its commonest height', 'low'),
    'relief_px': ('highest less lowest standing height, in pixels', 'low'),
    'climbs': ('separate stairs, ramps and ladders', 'low'),
    'screen_levels': ('median heights in play on one screen', 'low'),
    'path_width': ('median width of the way through a walkable cell, in cells', 'high'),
    'wide_open': ('share of walkable cells at least 6 cells clear both ways', 'high'),
    'open_square': ('median largest empty square on a screen, in cells', 'high'),
    'islands_per_100': ('obstacles one can walk around, per 100 walkable cells', 'low'),
    'object_share': ('median share of a screen that is not ground', 'low'),
    'looks': ('median distinct looks on a screen of 150 cells', 'low'),
    'looks_weakest': ('distinct looks on the 10th-percentile screen', 'low'),
    'repeat_objects': ('share of 2 x 2 object pictures that occur elsewhere on the map', 'high'),
    'invisible_wall': ('share of blocked cells that look like open ground', 'high'),
    'mirror': ('left-right agreement of the walkable shape', 'high'),
    'ways': ('distinct event ids the play area touches (exits, doors, things to examine)', 'low'),
}


def open_map(row, project):
    """A core.Map for a gMaps row, built without core's label lookup (rows may share a map)."""
    m = core.Map.__new__(core.Map)
    m.viewer, m.terrain, m.P, m.row = viewer, terrain, project, row
    m.label = project.rows[row][0]
    m.d = project.load(row)
    m.cells = m.d['cells']; m.lookup = project.terrain_tables(); m._art = None
    m.x0, m.z0, m.x1, m.z1 = terrain.bounds(m.d)
    m.gx0, m.gz0, m.gx1, m.gz1 = m.x0 // 16, m.z0 // 16, (m.x1 + 15) // 16, (m.z1 + 15) // 16
    return m


def find_row(scene, project):
    scene = scene.partition('=')[0]
    hits = [row for row, names in project.scenes.items() if scene in names]
    if len(hits) != 1:
        raise SystemExit(f'scene {scene!r} names {len(hits)} maps')
    return hits[0]


def components(cells, near=((1, 0), (-1, 0), (0, 1), (0, -1))):
    left = set(cells); out = []
    while left:
        c = left.pop(); q = [c]; comp = {c}
        while q:
            x, y = q.pop()
            for dx, dy in near:
                n = (x + dx, y + dy)
                if n in left:
                    left.discard(n); comp.add(n); q.append(n)
        out.append(comp)
    return out


EIGHT = tuple((dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy)


def entrances(scene):
    """Cells of the scene's entrance table (struct SceneEntrance: id, condition, x, height, z, ...)."""
    scene, _, table_name = scene.partition('=')
    if scene not in _ENTRANCES:
        want = {table_name} if table_name else {f'{a}{scene}{b}Entrances' for a in ('g', 's', '') for b in ('', '_', '_Town')}; loose = []; exact = []
        for p in sorted((ROOT / 'games/tbs/src/scene').rglob('*')):
            if p.suffix not in ('.c', '.inc'):
                continue
            for name, body in re.findall(r'struct SceneEntrance (\w+)\[\]\s*=\s*\{(.*?)\};', p.read_text(errors='replace'), re.S):
                (exact if name in want else loose if name.endswith(f'_{scene}Entrances') else []).append(body)
        hits = exact or loose
        if len(hits) != 1:
            raise SystemExit(f'scene {scene!r}: {len(hits)} entrance tables; name one as {scene}=ARRAY')
        rows = re.findall(r'\{\s*(\w+),\s*\w+(?:\([^)]*\))?,\s*(-?\d+),\s*-?\d+,\s*(-?\d+),', hits[0])
        rows += re.findall(r'\w+_ENTRANCE\((\w+),\s*(-?\d+),\s*(-?\d+),', hits[0])     # Lunpa's table is written in a macro
        _ENTRANCES[scene] = sorted({(int(x) // 16, int(z) // 16) for i, x, z in rows if i != 'SCENE_TABLE_END' and int(x) >= 0 and int(z) >= 0})
    return _ENTRANCES[scene]


_ENTRANCES = {}


def play_area(m, starts):
    """Cells joined to the starts by native movement, either way (a ledge one can only jump off joins too)."""
    free = {(x, z) for z in range(m.gz0, m.gz1) for x in range(m.gx0, m.gx1) if (m.cell(x, z) or {}).get('behavior', 255) != 255}
    link = {c: set() for c in free}
    for x, z in free:
        for dx, dz, d in CARD:
            n = (x + dx, z + dz)
            if n in free and n not in link[(x, z)] and sim.edge(m, x, z, d, strict=False):
                link[(x, z)].add(n); link[n].add((x, z))
    seen = {c for c in starts if c in free}; q = deque(seen)
    while q:
        for n in link[q.popleft()]:
            if n not in seen:
                seen.add(n); q.append(n)
    return seen


def largest_square(cells):
    best = 0; size = {}
    for x, y in sorted(cells, key=lambda c: (c[1], c[0])):
        size[(x, y)] = 1 + min(size.get((x - 1, y), 0), size.get((x, y - 1), 0), size.get((x - 1, y - 1), 0))
        best = max(best, size[(x, y)])
    return best


def run(cells, c, dx, dy):
    n = 1
    for s in (1, -1):
        x, y = c
        while (x + s * dx, y + s * dy) in cells:
            x += s * dx; y += s * dy; n += 1
    return n


def quantile(values, q):
    v = sorted(values)
    return v[min(len(v) - 1, int(q * len(v)))]


def analyse(m, starts):
    """(metrics, per-screen rows) of a core.Map or a compatible object with artwork(), walked from the start cells."""
    play = play_area(m, starts)
    if not play:
        raise ValueError(f'{m.label}: no walkable ground')
    W, H = m.gx1 - m.gx0, m.gz1 - m.gz0
    height = {c: sim.ground_at(m, c[0] * 16 + 8, c[1] * 16 + 8) / Q for c in play}
    # Ground at height h is drawn h pixels up the screen.
    shown = {}
    for (x, z), h in height.items():
        shown.setdefault((x - m.gx0, round(z - m.gz0 - h / 16)), (x, z))
    art = m.artwork().convert('RGB')
    look = {}
    for y in range(H):
        for x in range(W):
            look[(x, y)] = art.crop((x * 16, y * 16, x * 16 + 16, y * 16 + 16)).tobytes()
    ground = {look[c] for c in shown if c in look}
    objects = {c for c, l in look.items() if l not in ground}

    cams = set()
    for x, y in shown:
        cams.add((max(0, min(W - SCREEN[0], x - SCREEN[0] // 2)), max(0, min(H - SCREEN[1], y - SCREEN[1] // 2))))
    screens = []
    for cx, cy in sorted(cams):
        cells = [(x, y) for y in range(cy, min(H, cy + SCREEN[1])) for x in range(cx, min(W, cx + SCREEN[0]))]
        here = [c for c in cells if c in shown]
        hs = Counter(int(height[shown[c]] // 8) for c in here)
        screens.append(dict(at=[cx, cy], looks=len({look[c] for c in cells}),
                            objects=round(sum(c in objects for c in cells) / len(cells), 3),
                            levels=sum(n >= 3 for n in hs.values()), open_square=largest_square(here)))

    levels = Counter(int(h // 8) for h in height.values())
    # A climb is one run of sloped or ladder cells that meets flat play ground at two heights a step (16 px) apart.
    flat = {c for c in play if (m.cell(*c)['shape_def'][0] & 15) in (0, 14, 15) and m.cell(*c)['behavior'] != sim.MB_CLIMB}
    climbs = 0
    for run_ in components(play - flat):
        met = [height[n] for x, z in run_ for n in ((x + dx, z + dz) for dx, dz, _ in CARD) if n in flat]
        climbs += bool(met) and max(met) - min(met) >= 16
    width = {c: min(run(play, c, 1, 0), run(play, c, 0, 1)) for c in play}
    everything = {(x, z) for z in range(m.gz0, m.gz1) for x in range(m.gx0, m.gx1)}
    islands = [c for c in components(everything - play, EIGHT)
               if not any(x in (m.gx0, m.gx1 - 1) or z in (m.gz0, m.gz1 - 1) for x, z in c)]
    pairs = Counter()
    for x, y in objects:
        four = ((x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1))
        if all(c in objects for c in four):
            pairs[tuple(look[c] for c in four)] += 1
    closed = [c for c in look if c not in shown]
    half = [((x, z) in play) == ((m.gx0 + m.gx1 - 1 - x, z) in play) for z in range(m.gz0, m.gz1) for x in range(m.gx0, m.gx0 + W // 2)]
    touch = {m.cell(x + dx, z + dz)['behavior'] for x, z in play for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if m.cell(x + dx, z + dz)}
    med = lambda k: statistics.median(s[k] for s in screens)
    return dict(
        walkable_share=round(len(play) / (W * H), 3), levels=sum(n >= .02 * len(play) for n in levels.values()),
        off_main_level=round(1 - max(levels.values()) / len(play), 3), relief_px=int(max(height.values()) - min(height.values())),
        climbs=climbs, screen_levels=med('levels'), path_width=statistics.median(width.values()),
        wide_open=round(sum(w >= 6 for w in width.values()) / len(width), 3), open_square=med('open_square'),
        islands_per_100=round(100 * len(islands) / len(play), 2), object_share=round(med('objects'), 3), looks=med('looks'),
        looks_weakest=quantile([s['looks'] for s in screens], .1),
        repeat_objects=round(sum(n for n in pairs.values() if n > 1) / max(1, sum(pairs.values())), 3),
        invisible_wall=round(sum(look[c] in ground for c in closed) / max(1, len(closed)), 3),
        mirror=round(sum(half) / max(1, len(half)), 3), ways=len({b for b in touch if 1 <= b <= 239}),
    ), screens


def place(value, base, side):
    """Where a value falls among the vanilla settlements: '' inside their range, else low/high, with ! on the side to review."""
    if min(base) <= value <= max(base):
        return ''
    where = 'low' if value < min(base) else 'high'
    return where + ('!' if side in (where, 'both') else '')


def measure(scene, project):
    m = open_map(find_row(scene, project), project)
    return (m, *analyse(m, entrances(scene)))


def baseline(project):
    return {s: measure(s, project)[1] for s in VANILLA}


def table(base, measured):
    names = list(measured)
    out = ['| Metric | Vanilla min | median | max |' + ''.join(f' {n} |' for n in names), '| --- |' + ' ---: |' * (3 + len(names))]
    for k, (what, side) in METRICS.items():
        b = [r[k] for r in base.values()]
        row = [f'{what} (`{k}`)', min(b), round(statistics.median(b), 3), max(b)]
        for n in names:
            mark = place(measured[n][k], b, side); row.append(f'{measured[n][k]}' + (f' **{mark}**' if mark else ''))
        out.append('| ' + ' | '.join(map(str, row)) + ' |')
    return '\n'.join(out)


def weak_screens(m, screens, path, count=4):
    """Outline the screens with the fewest distinct looks, no two overlapping by more than half."""
    from PIL import ImageDraw
    im = m.artwork().convert('RGB').copy(); dr = ImageDraw.Draw(im); chosen = []
    for s in sorted(screens, key=lambda s: (s['looks'], s['objects'])):
        x, y = s['at']
        if all(max(0, 15 - abs(x - a)) * max(0, 10 - abs(y - b)) <= 75 for a, b in (c['at'] for c in chosen)):
            chosen.append(s)
            dr.rectangle([x * 16, y * 16, (x + 15) * 16 - 1, (y + 10) * 16 - 1], outline=(255, 220, 60), width=2)
            dr.text((x * 16 + 5, y * 16 + 4), f"{len(chosen)}: {s['looks']} looks, open {s['open_square']}", fill=(255, 255, 255))
        if len(chosen) == count:
            break
    im.save(path)
    return chosen


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('report'); p.add_argument('scenes', nargs='+'); p.add_argument('--json'); p.add_argument('--markdown')
    sub.add_parser('baseline')
    p = sub.add_parser('screens'); p.add_argument('scene'); p.add_argument('--png', required=True)
    a = ap.parse_args(argv)
    project = viewer.Project(str(ROOT))
    if a.cmd == 'screens':
        m, _, screens = measure(a.scene, project)
        print(json.dumps(weak_screens(m, screens, a.png))); return 0
    base = baseline(project)
    if a.cmd == 'baseline':
        print(json.dumps(base, indent=1)); return 0
    measured = {s: measure(s, project)[1] for s in a.scenes}
    text = table(base, measured)
    print(text)
    if a.markdown:
        Path(a.markdown).write_text(text + '\n')
    if a.json:
        Path(a.json).write_text(json.dumps(dict(evidence='STATIC', advisory=True, vanilla=base, measured=measured), indent=1) + '\n')
    return 0


if __name__ == '__main__':
    sys.exit(main())
