"""Sunken Aqueduct gallery draft: the approved plan (docs/dungeon-designs/sunken-aqueduct) drawn with Mercury
Lighthouse art, native intake pinned north, drained basins as native grate, five water states drawn incrementally.
Static preview only; writes /tmp/aqt*.png and /tmp/aq_states6.png. The plans module lives on claude/dungeon-designs."""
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
WEST, EAST = (4, 11, 8, 3), (20, 11, 8, 3)   # one native three-row drain grate across each drained basin
cls, sp = [], []
for s in range(5):
    c = hallbrush.plan_from_chars([''.join(r) for r in plans.gallery(s)], m.band())
    pins = hallbrush.pin_rect(m, REF, RECT, AT, c)
    for y in range(9, 11):
        for x in (14, 15, 16, 17):
            c[x, y] = hallbrush.FLOOR
    # The culvert passage through the falls: Mercury's arched doorway (map_056) at the approved cell (15,1).
    # Until the east basin is drained and inspected the culvert carries water out of the arch; then it is dry.
    door = hallbrush.pin_rect(m, 'map_056', (29, 2, 4, 3), (14, 0), c)
    for (x, y) in door:
        pins[x, y] = door[x, y]
    for y in range(3, 9):                           # the culvert cuts through the curtain: those cells are drawn
        for x in (14, 15, 16, 17):
            pins.pop((x, y), None)
    for y in range(3, 7):
        for x in (15, 16):
            c[x, y] = hallbrush.FLOOR if s >= 4 else hallbrush.WATER
        for x in (14, 17):
            c[x, y] = hallbrush.WALL
    if s < 4:
        for x in (15, 16):
            c[x, 1] = c[x, 2] = hallbrush.WALL      # the arch is sealed in collision until the passage is clear
    extra = {}
    if s >= 4:   # the dry culvert: Mercury's own passage below that arch (map_056), floor 3 wide, edge east
        extra.update(hallbrush.pin_rect(m, 'map_056', (29, 5, 4, 4), (14, 3), c))
    if s >= 1: extra.update(grate(WEST))
    if s >= 3: extra.update(grate(EAST))
    for (x, y) in extra:
        if c.get((x, y)) not in (hallbrush.WALL, hallbrush.VOID) or y > 8: c[x, y] = hallbrush.FLOOR
    cls.append(c); sp.append(extra)
print("door pins", sorted((k, v) for k, v in pins.items() if 14 <= k[0] <= 17 and k[1] <= 3))
res = hallbrush.draw_states(m, cls, 32, 28, seed=7, pins=pins, state_pins=sp)
ims = []
for k, (pics, level, ch) in enumerate(res):
    print(k, 'redrawn', len(ch), hallbrush.quality(m, pics, 32, 28))
    hallbrush.preview(m, pics, 32, 28, f'/tmp/aqt{k}.png'); ims.append(Image.open(f'/tmp/aqq{k}.png'))
sheet = Image.new('RGB', (sum(i.width for i in ims) + 40, ims[0].height), 'white'); x = 0
for i in ims: sheet.paste(i, (x, 0)); x += i.width + 10
sheet.save('/tmp/aq_states6.png')
