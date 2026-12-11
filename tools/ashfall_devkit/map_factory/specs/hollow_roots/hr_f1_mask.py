"""Hollow Roots floor 1 (Root Hollow) mask -> Dunforge spec. Rooms per docs/ashfall-hollow-roots-plan.md."""
import json, math, random, sys

W, H = 50, 40
TOP = 2   # rows kept clear above everything for the north faces
rng = random.Random(11)
floor, water, fixed = set(), set(), set()


def blob(cx, cy, rx, ry, into, wob=0.18, seed=0):
    r = random.Random(seed)
    ph = [r.random() * 6.28 for _ in range(3)]
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            a = math.atan2(y - cy, x - cx)
            k = 1 + wob * (math.sin(3 * a + ph[0]) * .6 + math.sin(5 * a + ph[1]) * .4)
            if ((x - cx) / (rx * k)) ** 2 + ((y - cy) / (ry * k)) ** 2 <= 1:
                into.add((x, y))


def lane(pts, half, into):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay)) * 2
        for i in range(n + 1):
            x = ax + (bx - ax) * i / n; y = ay + (by - ay) * i / n
            for dx in range(-half, half + 1):
                for dy in range(-half, half + 1):
                    into.add((round(x + dx), round(y + dy)))


# 1A entry shelf, northwest: the ladder from Kolima Forest comes down at its north wall; the surveyors' camp.
blob(9, 8, 6, 4, floor, seed=1)
# 1A -> 1B: the way down off the shelf (the waterfall falls beside it in the finished floor).
lane([(11, 11), (10, 16)], 1, floor)
# 1B flooded root hall: floor round a native set-piece, Goma Cave's lake and the river leaving it east
# (map_021 x3..28, y5..17, water and shores only), pinned with its top-left at (6, 13).
blob(13, 23, 9, 6, floor, seed=2)
blob(28, 27, 7, 3, floor, seed=7)
lane([(20, 26), (24, 26)], 2, floor)
PIN2 = dict(**{'from': 'map_021'}, rect=[3, 14, 5, 5], at=[7, 22 + TOP])   # its south-west rock corner, whole
# Native doorways cut in a rock face, stairs inside (map_021): the way up to Kolima Forest from the entry shelf,
# and the way down to floor 2 from the stairs room.
DOOR_UP = dict(**{'from': 'map_021'}, rect=[6, 2, 2, 4], at=[9, 3], snap=True, door=1)
DOOR_DOWN = dict(**{'from': 'map_021'}, rect=[24, 5, 3, 3], at=[28, 1], snap=True, door=2)
# The river's south bank and the cliff under it, whole (map_021 x19..27, y11..13): the river runs along the top of a
# low cliff, and the hall lies below it, as in Goma Cave.
BANK = dict(**{'from': 'map_021'}, rect=[19, 11, 9, 3], at=[23, 21])
PIN = dict(**{'from': 'map_021'}, rect=[3, 5, 26, 13], at=[7, 13 + TOP], only='water')
# 1D north passage: a bank across the river (the bridge), then a short flooded cut (water HIGH) to the stairs.
blob(26, 15, 5, 2.5, floor, seed=4)
passage = set()
for i, (cx, cy) in enumerate([(27, 12.5), (29, 10.5), (27, 8.5)]):   # the passage winds, as native ones do
    blob(cx, cy, 2.0, 1.6, passage, wob=.2, seed=20 + i)
floor |= passage
blob(28, 4, 4, 2, floor, seed=5)
# 1C sprout ledge, east (optional): the Growth vine climbs to it from the hall's east end; the chest.
blob(44, 18, 3, 2.5, floor, seed=6)

# Goma Cave's lake meets rock at its south-west corner: the cave wall comes in there.
rock = set()   # (the lake's rock corner set-piece blocked the way down from the entry shelf: dropped for now)
# The river runs into rock at its east end, as Goma Cave's does, instead of stopping short on open floor.
rock |= {(x, y) for x in range(30, 32) for y in range(16, 20)}
# ...and the way round the river's mouth, east of that rock, joins the hall to the north bank (the solvability
# check found the stairs unreachable without it).
for c in [(x, y) for x in range(32, 35) for y in range(15, 25)]:
    fixed.add(c); floor.add(c)
floor -= water
# Cells the repair must keep: ladder foot, stairs, bridge ends, vine foot, chest.
for c in [(9, 5), (9, 6), (28, 3), (24, 22), (24, 17), (34, 26), (44, 17)]:
    fixed.add(c); floor.add(c)
water -= fixed
fixed |= passage   # keep the winding: the repair pass would straighten it
# Tret Tree vines creeping in from the roots above: they hang down rock faces and spill along the walls' feet,
# thickest toward the east, where floor 2's roots begin.
VINES = [('vine_hang', 5, 2), ('vine_hang', 42, 14), ('vine_creep', 21, 10), ('vine_creep', 34, 21),
         ('vine_low', 33, 22), ('vine_hang', 27, -1)]
# Goma Cave's own rock piles and pebbles, where the floor is open (layer 1 props).
ROCKS = [('rocks', 12, 25), ('rocks', 30, 27), ('rocks', 16, 8), ('pebble', 22, 28), ('pebble', 35, 25),
         ('pebble', 8, 10), ('pebble', 27, 14), ('rocks', 43, 19), ('pebble', 26, 2)]
rows = []
for y in range(-TOP, H - TOP):
    rows.append(''.join('#' if (x, y) in rock else '!' if (x, y) in fixed else '.' if (x, y) in floor else '~' if (x, y) in water else ' '
                        for x in range(W)))
spec = dict(id='hr_f1', label='HollowRootsF1',
            note='Hollow Roots floor 1 (Root Hollow), layout preview. Single level for now: the entry shelf (H8) and '
                 'sprout ledge (H4) are drawn at cave-floor height until the ledges are built. No events yet.',
            library='hollow_roots', tileset='map_021', composite=True, size=[W, H], seed=11,
            sections=[dict(name='cave', ops=[dict(op='cavern', maps=['map_021'], mask=rows, pins=[PIN, DOOR_UP, DOOR_DOWN])] + [
                dict(op='overlay', prefab=p, at=[x, y + TOP]) for p, x, y in VINES] + [
                dict(op='overlay', prefab=p, at=[x, y + TOP], layers=[1]) for p, x, y in ROCKS])])
json.dump(spec, open(sys.argv[1], 'w'), indent=1)
print('\n'.join(rows))
