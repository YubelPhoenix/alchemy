"""Sunken Aqueduct gallery: the approved plan built as one map with four mechanism states and packed state strips.

States follow the existing flags and strips (gaol.c): 0 initial, 1 West (sAqueductWest), 2 Outlet (sAqueductOutlet),
3 East (sAqueductEast). The culvert behind the falls runs dry with the east basin (the existing East message already
says "A passage opens"), so no game code changes. Writes OUT/map.txt, metatiles.tsv, shapes.tsv, aqueduct_gallery_strips.inc,
state previews and report.json. Static evidence only; nothing is written into games/.

    python3 gallery_build.py OUT [--plans DIR]
"""
import argparse, json, sys
from pathlib import Path
HERE = Path(__file__).resolve()
ap = argparse.ArgumentParser(); ap.add_argument('out', type=Path)
ap.add_argument('--plans', type=Path, default=HERE.parents[5] / 'docs/dungeon-designs/sunken-aqueduct')
a = ap.parse_args()
sys.path[:0] = [str(HERE.parents[2]), str(a.plans), str(HERE.parents[4] / 'qa/collision')]
import mapfab, hallbrush, statepack, plans, sim  # noqa: E402

W, H = 32, 28
st = hallbrush.STYLES['mercury_lighthouse']
m = hallbrush.Model(st['maps'])
grate = lambda r: hallbrush.tile_grate('map_057', 5, 31, 30, (6, 7, 8, 9), (7, 8, 9), r)  # noqa: E731
WEST, EAST = (4, 11, 8, 3), (20, 11, 8, 3)


def classes_for(s):
    """State s of 0..3 (plan states 0, 1, 2, and 4 for 3: east isolated with the culvert dry)."""
    ps = 4 if s == 3 else s
    c = hallbrush.plan_from_chars([''.join(r) for r in plans.gallery(ps)], m.band())
    pins = hallbrush.pin_rect(m, 'map_057', (3, 2, 31, 9), (0, 0), c)
    for y in range(9, 11):
        for x in (14, 15, 16, 17):
            c[x, y] = hallbrush.FLOOR
    pins.update(hallbrush.pin_rect(m, 'map_056', (29, 2, 4, 3), (14, 0), c))
    for y in range(3, 9):
        for x in (14, 15, 16, 17):
            pins.pop((x, y), None)
    for y in range(3, 7):
        for x in (15, 16):
            c[x, y] = hallbrush.FLOOR if s >= 3 else hallbrush.WATER
        for x in (14, 17):
            c[x, y] = hallbrush.WALL
    for x in (15, 16):                               # the arch: sealed until the culvert is dry, then the passage
        c[x, 0] = c[x, 1] = c[x, 2] = hallbrush.FLOOR if s >= 3 else hallbrush.WALL
    extra = {}
    if s >= 3:
        extra.update(hallbrush.pin_rect(m, 'map_056', (29, 5, 4, 4), (14, 3), c))
    if s >= 1:
        extra.update(grate(WEST))
    if s >= 3:
        extra.update(grate(EAST))
    for (x, y) in extra:
        if c.get((x, y)) not in (hallbrush.WALL, hallbrush.VOID) or y > 8:
            c[x, y] = hallbrush.FLOOR
    if s >= 3:                                       # the dry passage, arch to culvert, two cells wide
        for y in range(0, 7):
            for x in (15, 16):
                c[x, y] = hallbrush.FLOOR
    # The way in (exit 1 on the south edge) is floor the party stands on, drawn as floor: without this the brush
    # drew its two cells as void (black) under the exit trigger (caught by test_pass457_aqueduct_access, Dec 8).
    for x in (15, 16):
        c[x, 27] = hallbrush.FLOOR
    return c, pins, extra


# Triggers, as the current gallery keeps them: examine behaviours on the control cells (50 West, 51 Outlet,
# 52 East, 53 Inspect, 54 Notice, flat shape), exit 1 behaviour on the south edge, exit 2 on the passage top.
TRIGGERS = {'S_west': 50, 'O': 51, 'S_east': 52, 'I': 53, 'N': 54}


def triggers_for(s):
    rows = plans.gallery(4 if s == 3 else s)
    out = {}
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            key = ('S_west' if x < 16 else 'S_east') if ch == 'S' else ch
            if key in TRIGGERS:
                out[x, y] = TRIGGERS[key]
    out[15, 27] = out[16, 27] = 1
    if s >= 3:
        out[15, 0] = out[16, 0] = 2
    return out


cls, sp = [], []
for s in range(4):
    c, pins, extra = classes_for(s)
    cls.append(c); sp.append(extra)
res = hallbrush.draw_states(m, cls, W, H, seed=7, pins=pins, state_pins=sp)

spec = dict(id='aqueduct_gallery', label='AqueductGallery', library='mercury_lighthouse', tileset='map_054',
            size=[W, H], seed=7, sections=[dict(name='floor', ops=[dict(op='fill', terrain='void')])],
            entrances=[dict(id=1, x=15, y=26), dict(id=2, x=15, y=1)])
b = mapfab.Builder(spec); b.build()
flat = b.tables.shape(next(r for r in b.primary.d['shapes'] if (r[0] & 15) == 0 and r[1] == 0))
states, report = [], dict(states=[])
for s, (pics, level, changed) in enumerate(res):
    floor = {k for k, v in cls[s].items() if v == hallbrush.FLOOR}
    trig = triggers_for(s)
    missing = hallbrush.write_pics(b, m, pics, floor | set(trig), (0, 0), flat)
    for (x, y), beh in trig.items():
        k = y * W + x
        b.m.layers[0][k] = (b.m.layers[0][k][0], beh, flat)
    layers = [list(l) for l in b.m.layers]
    states.append(layers)
    fm = mapfab.FabMap(b, layers)
    seen, _ = sim.reach(fm, [(15, 26)])
    seen = set(seen)
    q = hallbrush.quality(m, pics, W, H)
    report['states'].append(dict(state=s, redrawn=len(changed), missing=missing, **q,
                                 reached=len(seen), off_plan=sorted(seen - floor - set(trig))[:10], n_off_plan=len(seen - floor - set(trig)),
                                 regulator_passage_reached=(15, 0) in seen or (16, 0) in seen,
                                 controls={f'{beh}@{x},{y}': any((x + dx, y + dy) in seen for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
                                           for (x, y), beh in trig.items()}))
    hallbrush.preview(m, pics, W, H, str(a.out / f'state{s}.png')) if a.out.mkdir(parents=True, exist_ok=True) is None else None

spare, strips = statepack.pack(states, W, H)
problems = statepack.verify(states, spare, strips, W, H)
names = ['sAqueductWest', 'sAqueductOutlet', 'sAqueductEast']
(a.out / 'aqueduct_gallery_strips.inc').write_text(statepack.strips_c(names, strips,
    'Sunken Aqueduct gallery state strips, generated by statepack.py from specs/aqueduct/gallery_build.py'))
fill = b.tables.adopt(b.primary, mapfab.resolve_fill(b.primary)[0], 0)
(a.out / 'map.txt').write_text(statepack.grid_text(states[0], spare, W, H, fill))
hdr = lambda n: (mapfab.ROOT / mapfab.project().headers[b.primary.labels[0]][0]).with_name(n).read_text().splitlines()[0]  # noqa: E731
(a.out / 'metatiles.tsv').write_text(mapfab.table_text(hdr('metatiles.tsv'), b.tables.mt, True))
(a.out / 'shapes.tsv').write_text(mapfab.table_text(hdr('shapes.tsv'), b.tables.shapes, False))
report.update(strips=[len(x) for x in strips], spare_cells=len(spare), replay_problems=problems,
              metatiles=len(b.tables.mt), shapes=len(b.tables.shapes))
(a.out / 'report.json').write_text(json.dumps(report, indent=1) + '\n')
print(json.dumps(report, indent=1))
