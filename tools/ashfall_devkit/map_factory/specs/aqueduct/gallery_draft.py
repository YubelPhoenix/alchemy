"""Sunken Aqueduct gallery draft: the approved plan (docs/dungeon-designs/sunken-aqueduct) drawn with Mercury
Lighthouse art, native intake pinned north, drained basins as native grate, five water states drawn incrementally.
Static preview only; writes /tmp/aqr*.png and /tmp/aq_states5.png. The plans module lives on claude/dungeon-designs."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve()
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parents[5] / 'docs/dungeon-designs/sunken-aqueduct')]
import hallbrush, plans
from PIL import Image
st = hallbrush.STYLES['mercury_lighthouse']
m = hallbrush.Model(st['maps'])
REF, RECT, AT = 'map_057', (3, 2, 31, 9), (0, 0)
grate = lambda r: hallbrush.tile_grate('map_057', 5, 31, 30, (6, 7, 8, 9), (7, 8, 9), r)
WEST, EAST = (4, 9, 8, 8), (20, 9, 8, 8)
cls, sp = [], []
for s in range(5):
    c = hallbrush.plan_from_chars([''.join(r) for r in plans.gallery(s)], m.band())
    pins = hallbrush.pin_rect(m, REF, RECT, AT, c)
    for y in range(9, 11):
        for x in (14, 15, 16, 17):
            c[x, y] = hallbrush.FLOOR
    extra = {}
    if s >= 1: extra.update(grate(WEST))
    if s >= 3: extra.update(grate(EAST))
    for (x, y) in extra: c[x, y] = hallbrush.FLOOR
    cls.append(c); sp.append(extra)
res = hallbrush.draw_states(m, cls, 32, 28, seed=7, pins=pins, state_pins=sp)
ims = []
for k, (pics, level, ch) in enumerate(res):
    print(k, 'redrawn', len(ch), hallbrush.quality(m, pics, 32, 28))
    hallbrush.preview(m, pics, 32, 28, f'/tmp/aqr{k}.png'); ims.append(Image.open(f'/tmp/aqq{k}.png'))
sheet = Image.new('RGB', (sum(i.width for i in ims) + 40, ims[0].height), 'white'); x = 0
for i in ims: sheet.paste(i, (x, 0)); x += i.width + 10
sheet.save('/tmp/aq_states5.png')
