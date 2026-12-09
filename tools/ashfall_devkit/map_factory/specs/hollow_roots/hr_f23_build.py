"""Hollow Roots floors 2 and 3, rebuilt with Dunforge's cave brush (Pascal's choice, 2026-12-06: the Tret Tree rooms
cannot be crossed without the Tret Tree's own cocoon jumps). Goma Cave walls with Tret Tree vines, as floor 1.

Floor 2 (HollowRootsSluices): arrival from floor 1 (doorway up, exit 1); 2A the root sluices (two Move knots drain
the water on floors 1 and 2); 2B the crossing (the drained channel, Frost pillars to stand on); 2C a hidden chamber
behind the roots (Reveal); the way down to floor 3 (doorway down, exit 2).
Floor 3 (HollowRootsHeart): arrival from floor 2 (doorway up, exit 1); 3A the guardian's arena; 3B the heart of the
roots (the reward); the shortcut back to floor 1 (doorway, exit 2)."""
import json, math, random, sys

def blob(cells, cx, cy, rx, ry, seed, wob=.18):
    r = random.Random(seed); ph = [r.random() * 6.28 for _ in range(3)]
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            a = math.atan2(y - cy, x - cx)
            k = 1 + wob * (math.sin(3 * a + ph[0]) * .6 + math.sin(5 * a + ph[1]) * .4)
            if ((x - cx) / (rx * k)) ** 2 + ((y - cy) / (ry * k)) ** 2 <= 1:
                cells.add((x, y))

def lane(cells, pts, half=1):
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(abs(bx - ax), abs(by - ay)) * 2
        for i in range(n + 1):
            x = ax + (bx - ax) * i / n; y = ay + (by - ay) * i / n
            for dx in range(-half, half + 1):
                for dy in range(-half, half + 1):
                    cells.add((round(x + dx), round(y + dy)))

def rows_of(W, H, floor, fixed=(), rock=()):
    return [''.join('#' if (x, y) in rock else '!' if (x, y) in fixed else '.' if (x, y) in floor else ' '
                    for x in range(W)) for y in range(H)]


def spec(id_, label, note, W, H, floor, fixed, pins, rooms, vines, seed, rocks=(), rock=()):
    ops = [dict(op='cavern', maps=['map_021'], mask=rows_of(W, H, floor, fixed, rock), pins=pins, rooms=rooms,
                face_props=[{'prefab': 'vine_hang', 'count': vines}, {'prefab': 'vine_creep', 'count': max(1, vines // 2)}])]
    ops += [dict(op='overlay', prefab=p, at=[x, y], layers=[1]) for p, x, y in rocks]
    return dict(id=id_, label=label, note=note, library='hollow_roots', tileset='map_021', composite=True,
                size=[W, H], seed=seed, sections=[dict(name='cave', ops=ops)])

DOOR_UP = lambda at, door: {'from': 'map_021', 'rect': [6, 2, 2, 4], 'at': at, 'snap': True, 'door': door}
DOOR_DOWN = lambda at, door: {'from': 'map_021', 'rect': [24, 5, 3, 3], 'at': at, 'snap': True, 'door': door}

# ---------------- floor 2: the sluices
W, H = 52, 34; f = set(); fx = set(); rk = set()
blob(f, 9, 8, 5, 3, 1)                   # arrival from floor 1 (doorway up in its north face)
lane(f, [(10, 11), (11, 15)])
blob(f, 12, 19, 6, 4, 2)                 # 2A the root sluices: two Move knots on plates
lane(f, [(18, 20), (25, 21)])
blob(f, 31, 17, 6, 5, 3)                 # 2B the crossing: the channel cuts it in two (Frost pillars cross it)
lane(f, [(34, 12), (40, 9)])
# Close the dry eastern bypass with a natural rock shoulder; the donor's
# continuous water row now reaches the cave wall.
rk |= {(x, y) for x in (22, 23) for y in range(15, 20)}
rk |= {(x, y) for x in range(33, 40) for y in range(15, 18)}
rk |= {(x, y) for x in (38, 39) for y in range(18, 20)}
blob(f, 42, 6, 5, 3, 4)                  # the stairs room: doorway down to floor 3
lane(f, [(30, 21), (30, 25)])
blob(f, 29, 28, 5, 2.5, 5)               # south hall, the hidden chamber in its west wall
for c in [(9, 6), (9, 7), (42, 4), (42, 5)]:
    fx.add(c); f.add(c)
F2 = spec('hr_f2', 'HollowRootsF2',
          'Hollow Roots floor 2 (the sluices), cavern brush: arrival (exit 1 up to floor 1), 2A root sluices, 2B the '
          'crossing over the pinned channel, 2C hidden chamber (Reveal), stairs room (exit 2 down to floor 3). '
          'Puzzles are events (quest_gen) at the spots the build reports.',
          W, H, f, fx, [DOOR_UP([9, 3], 1), DOOR_DOWN([41, 1], 2),
                        {'from': 'map_021', 'rect': [14, 9, 14, 4], 'at': [24, 15], 'only': 'water'}],
          [{'kind': 'hidden', 'name': 'rot_chamber', 'at': [25, 28], 'dir': 'west', 'keep_at': [3, 30]},
           {'kind': 'treasure', 'name': 'sluice_chest', 'at': [12, 23], 'dir': 'south'}],
          8, 22, rocks=[('rocks', 14, 17), ('pebble', 33, 19), ('pebble', 29, 28)], rock=rk)

# ---------------- floor 3: the heart
W, H = 52, 36; f = set(); fx = set()
blob(f, 9, 8, 5, 3, 11)                  # arrival from floor 2 (doorway up)
# Use two separate bent corridors into a deeper, larger guardian chamber.
lane(f, [(10, 10), (10, 16), (15, 19), (19, 20)], 1)
blob(f, 25, 20, 7, 5, 12)
lane(f, [(31, 20), (37, 17), (41, 12)], 1)
blob(f, 42, 8, 5, 3, 13)                 # shortcut room: doorway back to floor 1
lane(f, [(25, 24), (25, 27), (24, 29)], 1)
blob(f, 24, 31, 5, 2.5, 14)                # 3B the heart of the roots (reward)
for c in [(9, 6), (9, 7), (42, 6), (42, 7)]:
    fx.add(c); f.add(c)
F3 = spec('hr_f3', 'HollowRootsF3',
          'Hollow Roots floor 3 (the heart), cavern brush: arrival (exit 1 up to floor 2), 3A the guardian\'s arena, '
          '3B the heart of the roots (reward), the shortcut room (exit 2 up to floor 1\'s entry shelf).',
          W, H, f, fx, [DOOR_UP([9, 3], 1), DOOR_UP([42, 3], 2)],
          [{'kind': 'arena', 'name': 'guardian', 'at': [25, 20], 'r': 5},
           {'kind': 'treasure', 'name': 'heart_chest', 'at': [24, 33], 'dir': 'south'}],
          9, 33, rocks=[('rocks', 21, 20), ('rocks', 29, 21), ('pebble', 28, 31), ('pebble', 8, 10), ('pebble', 40, 10)])
out = sys.argv[1]
json.dump(F2, open(out + '/hr_f2.json', 'w'), indent=1); json.dump(F3, open(out + '/hr_f3.json', 'w'), indent=1)
