"""Sunken Aqueduct regulator: approved plan (32 x 24) drawn with Mercury Lighthouse art, two states (before and after
the drain), a section of Mercury's native falls pinned over the reservoir. Static preview: OUT/state{0,1}.png."""
import argparse, json, sys
from pathlib import Path
HERE = Path(__file__).resolve()
ap = argparse.ArgumentParser(); ap.add_argument('out', type=Path)
ap.add_argument('--plans', type=Path, default=HERE.parents[5] / 'docs/dungeon-designs/sunken-aqueduct')
a = ap.parse_args()
sys.path[:0] = [str(HERE.parents[2]), str(a.plans)]
import hallbrush, plans  # noqa: E402

W, H = 32, 24
m = hallbrush.Model(hallbrush.STYLES['mercury_lighthouse']['maps'])
cls, sp = [], []
for d in (False, True):
    c = hallbrush.plan_from_chars([''.join(r) for r in plans.regulator(d)], m.band())
    pins = hallbrush.pin_rect(m, 'map_057', (11, 2, 16, 5), (14, 0), c)   # falls over the reservoir's north wall
    extra = {}
    if d:   # the drained bed: Mercury's plain flagstone (map_058), one native drain grate where the water left
        extra.update(hallbrush.pave(('map_058', 5, 7, 2, 4), (16, 6, 13, 13)))
        extra.update(hallbrush.tile_grate('map_057', 5, 31, 30, (6, 7, 8, 9), (7, 8, 9), (18, 11, 9, 3)))
        for k in extra:
            c[k] = hallbrush.FLOOR
    cls.append(c); sp.append(extra)
res = hallbrush.draw_states(m, cls, W, H, seed=11, pins=pins, state_pins=sp)
a.out.mkdir(parents=True, exist_ok=True)
for k, (pics, level, ch) in enumerate(res):
    print(k, 'redrawn', len(ch), hallbrush.quality(m, pics, W, H))
    hallbrush.preview(m, pics, W, H, str(a.out / f'state{k}.png'))
