#!/usr/bin/env python3
"""Townforge: settlements planned from a short description, emitted as ordinary Map Factory specs.

    python3 townforge.py town TOWN.json [--out DIR] [--seed N]       exterior + interior specs, integration plan
    python3 townforge.py preview TOWN.json --png P [--seed N]        render the exterior (no files written)
    python3 townforge.py combine TOWN.json DUNGEON.json --out DIR    both, linked, in one integration plan
    python3 townforge.py tour GEN --town ID --dungeon ID --out S.json the runner scenario that plays it (after integrate)

Everything it writes is a normal Map Factory spec (`mapfab.py build/check/repair`) and a normal integration
plan (`integrate.py plan/apply`), so a generated town stays fully editable: change a section's ops by hand,
rebuild one district with `mapfab.py build SPEC --only <district>`, or protect hand-made areas with the spec's
`locked` rectangles, which every rebuild copies from disk untouched.

TOWN.json (see specs/town_harbor_demo.json):
  id, label, seed, size [w, h] cells (each side 24..64), library (exterior, composite allowed),
  interior_library, family (scene_gen family block), entry {"from": "<scene or WorldMap>", "entrance": n},
  waterfront {"width": rows of water, "docks": n}     water along the south edge, boardwalk and piers
  districts [{"name", "kind": residential|commercial|maritime, "buildings": [prefab, ...]?, "count": n?}]
  plaza {"feature": prefab}?, vegetation 0..1, clutter 0..1, locked [[x, y, w, h]], npcs (per district),
  messages {role: text} (optional overrides of the role lines below; every line goes through scene_gen's
  27x3 wrapping and quest_gen's message checks).

Layout (all from the seed; one rng stream per district so regenerating one never moves another):
  north band (residential row facing the upper street) / middle band (commercial row facing the main street,
  plaza on the central cross street) / harbor band (yard, crates, boardwalk, piers) / water.
  Each band is one spec section with a rect: `--only north` rebuilds just that band.
  Buildings face south onto their street; each door gets a numbered exit, a matching street entrance and a
  furnished interior chosen by the building's kind, so every door is linked both ways.
"""
import argparse, copy, json, random, sys  # noqa: E401
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab  # noqa: E402

need = mapfab.need

ROLE_LINES = {
    'residential': ['The tide sets the hours here, not the bell.', 'My husband mends nets past dark most nights.',
                    'Ash on the wind again. Close the shutters.', 'We came for the fish. We stay for the quiet.'],
    'commercial': ['Prices rise with every ship that fails to come in.', 'Everything here came across the water.',
                   'Buy now. Nobody knows what next week brings.'],
    'maritime': ['No boat has left this harbor in days.', 'The crates on the pier are waiting for a ship.',
                 'Mind the planks. The salt eats them.'],
    'interior_house': ['Make yourself at home, traveler.', 'Sit by the window. The harbor light is kind today.'],
    'interior_shop': ['Look around. The counter is open.', 'Fresh stock from the morning boat.'],
    'interior_inn': ['Rooms are cheap while the ships stay away.', 'Rest here. The road will wait.'],
}
SPRITES = ['SPRITE_OLD_MAN_IN_BLUE', 'SPRITE_WOMAN_IN_GREEN_DRESS']
BUILDING_POOLS = {'residential': ['house'], 'commercial': ['inn', 'shop'], 'maritime': ['house']}


class Plan:
    def __init__(self, town, seed=None):
        self.t = town; self.seed = town.get('seed', 0) if seed is None else seed
        self.W, self.H = town['size']; need(24 <= self.W <= 64 and 24 <= self.H <= 64, 'size: each side 24..64 cells')
        self.lib = mapfab.Library(town['library'], mixed=True)
        self.ilib = mapfab.Library(town['interior_library']) if town.get('interior_library') else None
        self.locked = [tuple(r) for r in town.get('locked', [])]
        self.doors = []; self.npcs = []; self.sections = []; self.notes = []

    def rng(self, name):
        return random.Random(f'townforge:{self.seed}:{name}')

    def free(self, x, y, w, h):
        return all(x + w <= lx or lx + lw <= x or y + h <= ly or ly + lh <= y for lx, ly, lw, lh in self.locked)

    def prefab_door(self, name):
        _, cells = self.lib.prefab_cells(name)
        tr = sorted(((dy, dx) for dx, dy, li, c in cells if li == 0 and 1 <= c[1] <= 239), reverse=True)
        return (tr[0][1], tr[0][0]) if tr else None

    def pool(self, district):
        if district.get('buildings'):
            return list(district['buildings'])
        tags = BUILDING_POOLS.get(district['kind'], ['house'])
        return [n for n in self.lib.with_tag(tags) if 'building' in self.lib.prefabs[n]['tags'] and self.prefab_door(n)]

    # -- layout
    def layout(self):
        W, H = self.W, self.H; wf = self.t.get('waterfront', {}); wh = wf.get('width', 0)
        self.water_y = H - wh if wh else H
        self.board_y = self.water_y - 2 if wh else H
        self.main_y = self.board_y - 6 if wh else H - 4            # main street rows main_y, main_y + 1
        dk = {d['kind']: d for d in self.t['districts']}
        mid = dk.get('commercial') or dk.get('residential'); north = dk.get('residential') or mid
        tallest = max(self.lib.prefabs[n]['rect'][3] for n in self.pool(mid))
        tallest_n = max(self.lib.prefabs[n]['rect'][3] for n in self.pool(north))
        tr = self.t.get('terrace')
        self.cliff_rows = self.lib.prefabs[tr.get('cliff', 'cliff')]['rect'][3] if tr else 0
        # Two levels ("levels": 2): the middle band stands `lower` above the harbor too, with its own retaining
        # wall and stairs below the main street; the north band then stands `height` above the middle band.
        self.lower = (tr.get('lower', tr['height']) if tr and tr.get('levels', 1) == 2 else 0)
        if self.lower:
            need(self.lower % 2 == 0 and self.lower > 0, 'terrace lower: an even height above the harbor')
            self.main_y -= self.cliff_rows + 3                      # room below the main street for the lower wall
            self.edge2_y = self.main_y + 1 + self.cliff_rows + 1
            need(self.edge2_y < self.board_y - 1, 'map too short for two terrace levels')
        self.elev = (tr['height'] + self.lower) if tr else 0; self.shift = self.elev // 2
        # with a terrace the north band stands `height` higher: below its street, two rows of ground and the
        # cliff (its last ground row is the retaining wall, `edge_y`), then the middle band
        self.upper_y = self.main_y - tallest - 3 - (self.cliff_rows + 1 if tr else 0) - 2   # upper street rows upper_y, upper_y + 1
        self.edge_y = self.upper_y + 1 + self.cliff_rows + 1 if tr else None
        need(self.upper_y - tallest_n - self.shift - 2 >= 0, f'map too short for two rows of buildings (tallest {tallest_n}/{tallest} rows)')
        xs = [W // 2 - 1]
        if W >= 40:
            xs += [W // 5, W - W // 5 - 2]
        self.cross = sorted(xs)                                     # cross streets, 2 cells wide
        nb = (self.edge_y + 1) if tr else self.upper_y + 2
        mb = (self.edge2_y + 1) if self.lower else self.main_y + 2
        self.bands = dict(north=(0, 0, W, nb), middle=(0, nb, W, mb - nb),
                          harbor=(0, mb, W, self.water_y - mb))
        if wh:
            self.bands['water'] = (0, self.water_y, W, H - self.water_y)

    def street_ops(self, band, rect, terrain='cobble'):
        x0, y0, w, h = rect; ops = []
        for y in (self.upper_y, self.main_y):
            if y0 <= y < y0 + h:
                ops.append(dict(op='path', terrain=terrain, points=[[0, y], [self.W - 1, y]], width=2, wobble=0.0))
        for cx in self.cross:
            top = max(y0, self.upper_y if band != 'harbor' else self.main_y)
            bottom = min(y0 + h - 1, self.board_y if band == 'harbor' else self.main_y + 1)
            if band == 'north':
                top = max(y0, self.upper_y)
                if self.elev:
                    bottom = self.edge_y                    # down to the stairs
            if band == 'middle' and self.lower:
                bottom = self.edge2_y                       # down to the lower stairs
            if band == 'harbor' and self.lower:
                top = max(y0, self.edge2_y + 1)
            if top <= bottom:
                ops.append(dict(op='path', terrain=terrain, points=[[cx, top], [cx, bottom]], width=2, wobble=0.0))
        return ops

    def row_of_buildings(self, name, rect, street_y, district, rng, ops, reserved):
        """Fill a band's row with buildings whose doorways sit on the street's top row."""
        pool = self.pool(district); need(pool, f'district {district["name"]}: no building prefab with a doorway')
        uses = {n: 0 for n in pool}; x = 1 + rng.randrange(3); prev = None; placed = 0
        limit = district.get('count', 99); gardens = self.t.get('gardens', 0.2)
        while x < self.W - 2 and placed < limit:
            if placed and rng.random() < gardens and self.garden(x, street_y, rect, rng, ops, reserved):
                x += 6 + rng.randrange(2); continue
            # Least-used first, never the same prefab twice running: variety without a fixed rotation.
            order = sorted(pool, key=lambda n: (uses[n], rng.random()))
            choice = next((n for n in order if n != prev), order[0])
            pw, ph = self.lib.prefabs[choice]['rect'][2:]; dx, dy = self.prefab_door(choice)
            setback = rng.choice([0, 0, 1, 2])                    # not every front on the street line
            bx, by = x, street_y - 1 - dy - setback
            while by - self.shift * (rect[1] == 0 and self.elev > 0) < rect[1] and setback:
                setback -= 1; by += 1
            span = set(range(bx - 1, bx + pw + 1))
            if any(c in span or c + 1 in span for c in self.cross) or by < rect[1] or not self.free(bx, by, pw, ph):
                x += 1; continue
            if bx + pw > self.W - 1:
                break
            self.doors.append(dict(district=district['name'], prefab=choice, x=bx + dx, y=by + dy, kind=self.kind_of(choice)))
            door_id = len(self.doors) + 1                      # exit 1 is the town's own way out
            ops.append(dict(op='place', prefab=choice, at=[bx, by], door=door_id))
            if setback:                                          # a front path from the door to the street
                ops.append(dict(op='path', terrain='cobble', points=[[bx + dx, by + dy + 1], [bx + dx, street_y - 1]], width=1))
            reserved.append((bx, by, pw, ph)); uses[choice] += 1; prev = choice; placed += 1
            x = bx + pw + rng.choice([1, 2, 2, 3, 4, 5])
        return placed

    def garden(self, x, street_y, rect, rng, ops, reserved):
        """An empty lot between houses: a small grove (and a fence where the library has one) set back from
        the street, so a row of buildings breaks up as a real street does."""
        if any(c in range(x - 1, x + 7) for c in self.cross) or x + 6 > self.W - 2:
            return False
        trees = [n for n in self.lib.with_tag(['tree']) if self.lib.prefabs[n]['rect'][2] <= 5]
        if not trees:
            return False
        h = max(self.lib.prefabs[n]['rect'][3] for n in trees) + 1
        lot = [x, max(rect[1] + self.shift, street_y - 1 - h), 6, h]
        ops.append(dict(op='scatter', prefabs=trees, count=2, rect=lot, spacing=0, cluster=0.8))
        if 'fence_h' in self.lib.prefabs:
            ops.append(dict(op='place', prefab='fence_h', at=[x + 1, street_y - 1]))
        reserved.append(tuple(lot)); return True

    def kind_of(self, prefab):
        tags = self.lib.prefabs[prefab]['tags']
        return 'inn' if 'inn' in tags else 'shop' if 'shop' in tags else 'house'

    def scatter_ops(self, rect, rng, density, tags, count_per_100=4):
        x0, y0, w, h = rect; n = max(1, round(w * h / 100 * count_per_100 * density))
        names = [p for p in self.lib.with_tag(tags)]
        return [dict(op='scatter', prefabs=names, count=n, rect=list(rect), spacing=1, cluster=0.6)] if names else []

    def grass_ops(self, rect, rng, share=0.18):
        x0, y0, w, h = rect; ops = []
        for _ in range(max(1, round(w * h * share / 12))):
            pw, ph = rng.randint(2, 5), rng.randint(2, 3)
            px, py = rng.randrange(x0, max(x0 + 1, x0 + w - pw)), rng.randrange(y0, max(y0 + 1, y0 + h - ph))
            ops.append(dict(op='fill', terrain='grass', rect=[px, py, pw, ph]))
        return ops

    def build(self):
        self.layout(); t = self.t; veg = t.get('vegetation', 0.5); clutter = t.get('clutter', 0.5)
        dmap = {d['kind']: d for d in t['districts']}
        ground = t.get('ground', 'ground')
        # entrance: the west end of the main street, exit 1 at the map edge
        self.arrival = (1, self.main_y)
        for band, rect in self.bands.items():
            rng = self.rng(band); ops = []
            if band == 'water':
                ops.append(dict(op='tile', prefab='water'))
                self.sections.append(dict(name=band, rect=list(rect), ops=ops)); continue
            ops.append(dict(op='fill', terrain=ground))
            ops += self.street_ops(band, rect)
            reserved = []
            if band == 'north' and 'residential' in dmap:
                self.row_of_buildings(band, rect, self.upper_y, dmap['residential'], rng, ops, reserved)
            if band == 'middle':
                d = dmap.get('commercial') or dmap.get('residential')
                if t.get('plaza'):
                    cx = self.cross[len(self.cross) // 2]; px, py = cx - 2, self.main_y - 4
                    ops.append(dict(op='fill', terrain='cobble', rect=[px, py, 6, 4]))
                    feat = t['plaza'].get('feature')
                    if feat:
                        fw, fh = self.lib.prefabs[feat]['rect'][2:]
                        ops.append(dict(op='place', prefab=feat, at=[cx + 1 - fw // 2 + 1, py]))
                    ops.append(dict(op='clear', rect=[px, py, 6, 4]))
                if d:
                    self.row_of_buildings(band, rect, self.main_y, d, rng, ops, reserved)
            if band == 'harbor' and not self.t.get('waterfront', {}).get('width'):
                # an inland town: the south band is a green edge (gardens, trees) instead of a harbor yard
                ops += self.scatter_ops(rect, rng, veg, ['tree', 'bush'], 4)
            elif band == 'harbor':
                ops.append(dict(op='fill', terrain='planks', rect=[0, self.board_y, self.W, 2]))
                ops.append(dict(op='clear', rect=[0, self.board_y, self.W, 2]))
                yt = (self.edge2_y + 1) if self.lower else self.main_y + 2
                yard = [0, yt, self.W, self.board_y - yt]
                ops += self.scatter_ops(yard, rng, clutter, ['crate', 'jar'], 6)
            if band != 'harbor':
                ops += self.scatter_ops(rect, rng, veg, ['tree', 'bush'], 3)
            ops.append(dict(op='exit', id=1, rect=[0, self.main_y, 1, 2])) if band == 'middle' else None
            sec = dict(name=band, rect=list(rect), ops=ops)
            if band == 'north' and self.elev:
                tr = t['terrace']; sw = self.lib.prefabs[tr.get('stairs', 'stairs')]['rect'][2]
                treads = tr.get('treads', [1, 2])
                sec['elevation'] = self.elev
                ops.append(dict(op='terrace', height=self.elev, base=self.lower, edge_y=self.edge_y,
                                cliff=tr.get('cliff', 'cliff'), stairs_prefab=tr.get('stairs', 'stairs'), treads=treads,
                                stairs=[c - treads[0] for c in self.cross]))
            if band == 'middle' and self.lower:
                tr = t['terrace']; treads = tr.get('treads', [1, 2])
                sec['elevation'] = self.lower
                ops.append(dict(op='terrace', height=self.lower, edge_y=self.edge2_y, cliff=tr.get('cliff', 'cliff'),
                                stairs_prefab=tr.get('stairs', 'stairs'), treads=treads,
                                stairs=[c - treads[0] for c in self.cross]))
            self.sections.append(sec)
        wf = t.get('waterfront', {})
        if wf.get('docks') and 'water' in self.bands:
            rng = self.rng('water'); sec = next(s for s in self.sections if s['name'] == 'water')
            dw, dh = self.lib.prefabs['dock_long']['rect'][2:]
            spots = [self.W * (k + 1) // (wf['docks'] + 1) - dw // 2 for k in range(wf['docks'])]
            for sx in spots:
                if all(abs(sx - c) > 3 for c in self.cross) or True:
                    sec['ops'].append(dict(op='place', prefab='dock_long', at=[sx, self.water_y]))
            if 'pier_posts' in self.lib.prefabs:
                sec['ops'].append(dict(op='place', prefab='pier_posts', at=[min(self.W - 3, spots[-1] + dw + 2), self.water_y]))
        # NPCs: a few per band on the streets, never on a doorway
        # residents never stand in front of a doorway (two cells out, one either side): nobody blocks a door
        rng = self.rng('npcs'); taken = {(d['x'] + ox, d['y'] + oy) for d in self.doors for ox in (-1, 0, 1) for oy in (1, 2)}
        for band, y, role in (('north', self.upper_y + 1, 'residential'), ('middle', self.main_y + 1, 'commercial'),
                              ('harbor', self.board_y, 'maritime')):
            for k in range(t.get('npcs', 2)):
                for _ in range(40):
                    x = rng.randrange(3, self.W - 3)
                    if (x, y) not in taken and all(abs(x - tx) > 1 or ty != y for tx, ty in taken):
                        taken.add((x, y)); self.npcs.append(dict(band=band, role=role, x=x, y=y)); break
        return self

    # -- emitted specs
    def exterior_spec(self):
        t = self.t
        spec = dict(id=t['id'], label=t['label'], library=t['library'], size=[self.W, self.H], seed=self.seed,
                    note=t.get('note', 'Generated by townforge.py; isolated development map.'), sections=self.sections,
                    entrances=[dict(id=1, x=self.arrival[0], y=self.arrival[1])] +
                              [dict(id=k + 2, x=d['x'], y=d['y'] + 1) for k, d in enumerate(self.doors)],
                    npcs=[dict(x=n['x'], y=n['y']) for n in self.npcs],
                    generator=dict(tool='townforge', town=t['id'], seed=self.seed,
                                   terrace=dict(height=self.elev, edge_y=self.edge_y,
                                                stairs=list(self.cross)) if self.elev else None))
        if self.lib.tilesets > 1:
            spec['composite'] = True
        if self.locked:
            spec['locked'] = [list(r) for r in self.locked]
        return spec

    def interior_specs(self):
        out = []
        if not self.ilib:
            return out
        rooms = {k: [n for n in self.ilib.with_tag([k])] for k in ('house', 'shop', 'inn')}
        if not rooms['house']:
            rooms['house'] = self.ilib.with_tag(['room'])           # a library that does not sort its rooms by use
        uses = {}
        for k, d in enumerate(self.doors):
            pool = rooms.get(d['kind']) or rooms['house']
            room = min(pool, key=lambda n: (uses.get(n, 0), pool.index(n))); uses[room] = uses.get(room, 0) + 1
            rw, rh = self.ilib.prefabs[room]['rect'][2:]
            _, cells = self.ilib.prefab_cells(room)
            tr = sorted(((dy, dx) for dx, dy, li, c in cells if li == 0 and 1 <= c[1] <= 239), reverse=True)
            ddy, ddx = tr[0]
            sid = f'{self.t["id"]}_in{k + 1:02d}'
            spec = dict(id=sid, label='Probe', library=self.t['interior_library'], size=[rw + 2, rh + 2], seed=0,
                        sections=[dict(name='base', ops=[dict(op='fill', terrain='void')]),
                                  dict(name='room', rect=[1, 1, rw, rh], ops=[dict(op='place', prefab=room, at=[1, 1], door=1)])],
                        entrances=[dict(id=1, x=1 + ddx, y=1 + ddy - 1)])
            npc, sealed = self.room_spots(spec, (1 + ddx, 1 + ddy - 1))
            out.append(dict(id=sid, label=self.t['label'] + f'In{k + 1:02d}', library=self.t['interior_library'],
                            size=[rw + 2, rh + 2], seed=self.seed,
                            note=f'Interior of {d["prefab"]} (door {k + 2}) in {self.t["id"]}; generated by townforge.py.',
                            sections=[dict(name='base', ops=[dict(op='fill', terrain='void')]),
                                      dict(name='room', rect=[1, 1, rw, rh], ops=[dict(op='place', prefab=room, at=[1, 1], door=1)])],
                            entrances=[dict(id=1, x=1 + ddx, y=1 + ddy - 1)], npcs=[dict(x=npc[0], y=npc[1])],
                            intended_unreachable=sealed,
                            generator=dict(tool='townforge', town=self.t['id'], door=k + 2, kind=d['kind'], room=room)))
        return out

    @staticmethod
    def room_spots(spec, entrance):
        """Where the room's keeper stands (a floor cell the party can walk beside, well away from the door,
        not on the entrance column) and which native search spots the collision model finds sealed in by
        furniture. The sealed ones are listed in the spec's intended_unreachable and the report, not hidden."""
        import sim
        b = mapfab.Builder(spec); b.build(); fm = mapfab.FabMap(b)
        seen, _ = sim.reach(fm, [entrance]); W, H = b.m.W, b.m.H; L0 = b.m.layers[0]
        def floor(x, y):
            return (x, y) in seen and L0[y * W + x][1] == 0
        best = None
        for (x, y) in seen:
            if not floor(x, y) or x == entrance[0] or not all(floor(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1))):
                continue
            score = abs(y - entrance[1]) * 2 - abs(x - W // 2)
            if best is None or score > best[0]:
                best = (score, (x, y))
        sealed = []
        for k, c in enumerate(L0):
            x, y = k % W, k // W
            if 242 <= c[1] <= 247 and not any((x + dx, y + dy) in seen for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))):
                sealed.append([x, y])
        return (best[1] if best else (W // 2, H // 2)), sealed

    def plan(self, ext, ints, prefix):
        """Integration plan: one scene per map, every door linked both ways, role lines as messages."""
        t = self.t; lines = dict(ROLE_LINES); lines.update(t.get('messages', {}))
        px = lambda c: c * 16 + 8                                   # noqa: E731
        msgs = {}; rng = self.rng('lines')
        ext_scene = prefix + t['label']
        actors = []
        for k, n in enumerate(self.npcs):
            key = f'{t["id"]}_{n["role"]}_{k}'; msgs[key] = rng.choice(lines[n['role']])
            actors.append(dict(sprite=SPRITES[k % len(SPRITES)], x=px(n['x']), z=px(n['y']), say=key))
        entry = t.get('entry')
        exits = [dict(id=k + 2, to=prefix + s['label'], entrance=1) for k, s in enumerate(ints)]
        if entry:
            exits.insert(0, dict(id=1, to=entry['to'], entrance=entry['entrance']))
        scenes = [dict(name=ext_scene, map=ext['id'],
                       entrances=[dict(id=e['id'], x=px(e['x']), z=px(e['y']), facing='EAST' if e['id'] == 1 else 'SOUTH')
                                  for e in ext['entrances']],
                       exits=exits, actors=actors)]
        for k, s in enumerate(ints):
            kind = s['generator']['kind']; key = f'{t["id"]}_in{k + 1:02d}'
            msgs[key] = rng.choice(lines['interior_' + kind]); e = s['entrances'][0]; n = s['npcs'][0]
            scenes.append(dict(name=prefix + s['label'], map=s['id'],
                               entrances=[dict(id=1, x=px(e['x']), z=px(e['y']), facing='NORTH')],
                               exits=[dict(id=1, to=ext_scene, entrance=k + 2)],
                               actors=[dict(sprite=SPRITES[(k + 1) % len(SPRITES)], x=px(n['x']), z=px(n['y']), say=key)]))
        return dict(id=t['id'], note=t.get('note', 'Generated by townforge.py.'),
                    maps=[f'{ext["id"]}.json'] + [f'{s["id"]}.json' for s in ints],
                    scenes=dict(id=t['id'], family=t['family'], messages=msgs, scenes=scenes))


def generate(town, out, seed=None):
    p = Plan(town, seed).build(); ext = p.exterior_spec(); ints = p.interior_specs()
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    prefix = town['family']['prefix']
    for s in [ext] + ints:
        (out / f'{s["id"]}.json').write_text(json.dumps(s, indent=1) + '\n')
    plan = p.plan(ext, ints, prefix)
    (out / f'{town["id"]}_plan.json').write_text(json.dumps(plan, indent=1) + '\n')
    return p, ext, ints, plan


def combine(town_path, dungeon_path, out, plan_id='forge_demo'):
    """One integration plan for a town and a dungeon that lead into each other (scene_gen checks exits in both
    directions, so linked scenes must arrive in one transaction)."""
    import dunforge
    town = json.loads(Path(town_path).read_text()); dun = json.loads(Path(dungeon_path).read_text())
    _, ext, ints, tplan = generate(town, out); g, specs, dplan, rep = dunforge.generate(dun, out)
    need(town['family'] == dun['family'], 'town and dungeon must share one scene family')
    msgs = dict(tplan['scenes']['messages']); msgs.update(dplan['scenes']['messages'])
    need(dun.get('owner') in ('claude', 'gpt'), f'{dungeon_path}: "owner" (claude or gpt) says whose flag range its quest uses')
    plan = dict(id=plan_id, owner=dun['owner'], note=f'{town["id"]} and {dun["id"]}: generated, isolated development maps; not campaign content.',
                maps=tplan['maps'] + dplan['maps'],
                scenes=dict(id=plan_id, family=town['family'], messages=msgs,
                            scenes=tplan['scenes']['scenes'] + dplan['scenes']['scenes']),
                quest=dplan['quest'])
    (Path(out) / f'{plan_id}_plan.json').write_text(json.dumps(plan, indent=1) + '\n')
    return plan, rep


def tour(gen_dir, town_id, dungeon_id, prefix, out, doors=None):
    """A runner scenario that plays the integrated demo with ordinary keys from one diagnostic start: every
    door in and out, a street conversation, the walk into the dungeon, the whole quest (offer, key, warden
    battle, reward), a native save and a power cycle. Flags are read from flags.h as the integration
    allocated them."""
    import re
    g = Path(gen_dir); town = json.loads((g / f'{town_id}.json').read_text())
    floors = sorted(g.glob(f'{dungeon_id}_f*.json')); floors = [json.loads(f.read_text()) for f in floors]
    flags_h = (mapfab.ROOT / 'games/tbs/include/flags.h').read_text(); q = dungeon_id.upper()
    fl = {m[1].lower(): m[2] for m in re.finditer(r'#define FLAG_' + q + r'_(\w+)\s+(0x[0-9a-f]+)', flags_h)}
    need({'has_key', 'rewarded', 'stage_asked', 'warden_won'} <= set(fl), f'flags for {dungeon_id} not in flags.h: integrate first')
    px = lambda c: c * 16 + 8                                                    # noqa: E731
    harbor = prefix + town['label']; tmap = f'fab_{town_id}'
    ents = {e['id']: e for e in town['entrances']}; door_ids = sorted(k for k in ents if k > 1)
    steps = [dict(expect=dict(scene=f'SceneId_{harbor}', near=[px(ents[1]['x']), px(ents[1]['y']), 8], dialogue='closed'),
                  label='arrived in the generated harbor'), dict(shot='harbor-arrival')]
    others = lambda k: [d for d in door_ids if d != k] + [1]                    # noqa: E731
    npc_px = [[px(n['x']), px(n['y'])] for n in town['npcs']]                  # residents stand in the street: walk round them
    gen = town.get('generator', {})
    water = next((s for s in town['sections'] if s['name'] == 'water'), None)
    if water:                                           # two frames of the waterfront: the animation must change them
        wy = water['rect'][1] - 1
        steps += [dict(walk_to=[px(6), px(wy)], map=tmap, avoid=npc_px, avoid_behaviors=door_ids + [1], tol=6, budget=120),
                  dict(wait=0.5), dict(shot='water-a'), dict(wait=0.3), dict(shot='water-b')]
    if gen.get('terrace'):
        tr = gen['terrace']; sx = tr['stairs'][0]; ey = tr['edge_y']; H = tr['height']
        steps += [dict(walk_to=[px(sx), px(ey + 2)], map=tmap, avoid=npc_px, avoid_behaviors=door_ids + [1], tol=4, budget=120),
                  dict(expect=dict(scene=f'SceneId_{harbor}', height=[0, 3]), label='below the terrace: ground height 0'),
                  dict(shot='terrace-below'),
                  dict(walk_to=[px(sx), px(ey - 3)], map=tmap, avoid=npc_px, avoid_behaviors=door_ids + [1], tol=4, budget=60),
                  dict(expect=dict(scene=f'SceneId_{harbor}', near=[px(sx), px(ey - 3), 8], height=[H * 8 - 3, H * 8 + 3]),
                       label=f'up the stairs: the leader stands {H * 8} pixels higher on the terrace'),
                  dict(shot='terrace-above'),
                  dict(press='LEFT', hold=1.0, wait=0.6), dict(press='DOWN', hold=1.2, wait=0.6),
                  dict(expect=dict(scene=f'SceneId_{harbor}', height=[H * 8 - 3, H * 8 + 3]),
                       label='the retaining wall: walking south off the terrace edge (not at the stairs) stays on top'),
                  dict(shot='terrace-edge')]
    for k in (doors or door_ids):
        e = ents[k]; inner = json.loads((g / f'{town_id}_in{k - 1:02d}.json').read_text())
        ie = inner['entrances'][0]; iname = prefix + inner['label']
        # stop two cells short of the doorway (a walk can carry one cell past its target) and route around every
        # doorway, then walk in
        steps += [dict(walk_to=[px(e['x']), px(e['y'] + 1)], map=tmap, avoid=npc_px, avoid_behaviors=door_ids + [1], tol=4, budget=90),
                  dict(press='UP', hold=0.9, wait=2.0),
                  dict(expect=dict(scene=f'SceneId_{iname}', near=[px(ie['x']), px(ie['y']), 16]), label=f'door {k} leads into its furnished interior'),
                  dict(shot=f'interior-{k}'),
                  dict(press='DOWN', hold=0.5, wait=2.0),
                  dict(expect=dict(scene=f'SceneId_{harbor}', near=[px(e['x']), px(e['y']), 16]), label=f'interior {k} returns to its door')]
    n = town['npcs'][0]
    steps += [dict(walk_to=[px(n['x'] - 1), px(n['y'])], map=tmap, avoid=npc_px, avoid_behaviors=door_ids + [1], tol=4, budget=90),
              dict(press='RIGHT', hold=0.05, wait=0.4), dict(press='A', wait=1.0),
              dict(expect=dict(dialogue='open'), label='a harbor resident speaks (generated line)'), dict(shot='harbor-npc'),
              dict(free=True, max=20), dict(expect=dict(dialogue='closed'))]
    f1, f2 = floors[0], floors[-1]; n1, n2 = prefix + f1['label'], prefix + f2['label']
    steps += [dict(walk_to=[px(ents[1]['x']), px(ents[1]['y'])], map=tmap, avoid=npc_px, avoid_behaviors=door_ids, tol=4, budget=90),
              dict(press='LEFT', hold=0.6, wait=2.5),
              dict(expect=dict(scene=f'SceneId_{n1}', near=[px(f1['entrances'][0]['x']), px(f1['entrances'][0]['y']), 16]),
                   label='the harbor road leads into the generated dungeon'), dict(shot='dungeon-f1-arrival')]
    fl_npcs = {f'fab_{f["id"]}': [[px(n['x']), px(n['y'])] for n in f['npcs']] +
               ([[px(f['generator']['puzzle']['pillar'][0]), px(f['generator']['puzzle']['pillar'][1])]]
                if (f.get('generator') or {}).get('puzzle') else []) for f in floors}

    def talk(fmap, npc, label, until=None, battle=False):
        out = [dict(walk_to=[px(npc['x']), px(npc['y'] + 1)], map=fmap, avoid=fl_npcs.get(fmap, []), tol=4, budget=120),
               dict(press='UP', hold=0.05, wait=0.4), dict(press='A', wait=1.0), dict(shot=label)]
        if until:
            out.append(dict(until=dict(flags=until), press='A', max=14, wait=0.9))
        out.append(dict(free=True, max=24, or_battle=True) if battle else dict(free=True, max=24))
        return out
    keeper, prisoner = f1['npcs'][0], f1['npcs'][1]; warden = f2['npcs'][-1]
    steps += talk(f'fab_{f1["id"]}', keeper, 'keeper-offer', {fl['stage_asked']: 1})
    steps += [dict(expect=dict(flags={fl['stage_asked']: 1, fl['has_key']: 0}), label='the keeper asks for help (stage asked)')]
    steps += talk(f'fab_{f1["id"]}', prisoner, 'prisoner')
    steps += [dict(expect=dict(flags={fl['has_key']: 1}), label='the prisoner hands over the key')]
    down = next(e for e in f1['entrances'] if e['id'] == 2)
    pz = (f1.get('generator') or {}).get('puzzle')
    if pz:
        fmap = f'fab_{f1["id"]}'; avoid = fl_npcs[fmap]; P = pz['pillar']; T = pz['target']
        steps += [dict(expect=dict(flags={fl['gate_open']: 0}), label='the bars close the way down'), dict(shot='puzzle-start')]
        for k in range(T[0] - P[0]):                     # each cast slides the pillar one cell east
            steps += [dict(walk_to=[px(P[0] + k - 1), px(P[1])], map=fmap, avoid=avoid + [[px(P[0] + k), px(P[1])]], tol=4, budget=120),
                      dict(press='RIGHT', hold=0.05, wait=0.4), dict(press='L', wait=2.5), dict(press='RIGHT', hold=0.1, wait=2.5),
                      dict(shot=f'puzzle-push-{k + 1}')]
        steps += [dict(expect=dict(flags={fl['gate_open']: 1}, dialogue='closed'),
                       label='Move: the stone pillar on the plate opens the bars (native cast, generated event)'),
                  dict(shot='puzzle-solved')]
    def to_way_down(avoid):
        # The route planner reads the map on disk, where the puzzle's bars are shut: walk to the cell below the
        # gate, then on up the corridor by hand (the game has opened it) to the exit at the map's north edge.
        if not pz:
            return [dict(walk_to=[px(down['x']), px(down['y'])], map=f'fab_{f1["id"]}', avoid=avoid, tol=4, budget=150),
                    dict(press='UP', hold=0.8, wait=2.5)]
        gx, gy = pz['gate'][0], pz['gate'][1]
        return [dict(walk_to=[px(gx), px(gy + 1)], map=f'fab_{f1["id"]}', avoid=avoid, tol=4, budget=150),
                dict(press='UP', hold=round(0.3 * (gy + 2) + 0.6, 1), wait=2.5)]
    steps += to_way_down(fl_npcs[f'fab_{f1["id"]}'] + ([[px(pz['target'][0]), px(pz['target'][1])]] if pz else []))
    steps += [dict(expect=dict(scene=f'SceneId_{n2}'), label='the way down (through the opened bars) leads to the lower floor'),
              dict(shot='dungeon-f2-arrival')]
    steps += talk(f'fab_{f2["id"]}', warden, 'warden', battle=True)
    steps += [dict(fight=dict(ending='victory')), dict(free=True, max=20),
              dict(expect=dict(scene=f'SceneId_{n2}', flags={fl['warden_won']: 1}), label='the warden is beaten (exact return)'),
              dict(shot='warden-beaten')]
    e1 = f2['entrances'][0]
    steps += [dict(walk_to=[px(e1['x']), px(e1['y'])], map=f'fab_{f2["id"]}', avoid=fl_npcs[f'fab_{f2["id"]}'], tol=4, budget=150),
              dict(press='DOWN', hold=0.8, wait=2.5),
              dict(expect=dict(scene=f'SceneId_{n1}', near=[px(down['x']), px(down['y']), 16]), label='back up the stairs to the first floor'),
              dict(remember_coins=True)]
    if pz:                                     # back down the corridor through the opened bars, by hand (as above)
        steps += [dict(press='DOWN', hold=round(0.3 * (pz['gate'][1] - down['y'] + 2) + 0.3, 1), wait=1.0)]
    steps += talk(f'fab_{f1["id"]}', keeper, 'keeper-reward')
    steps += [dict(expect=dict(flags={fl['rewarded']: 1}, coins_delta=120, dialogue='closed'), label='the keeper pays the reward once'),
              dict(native_save=dict(flags=[fl['rewarded'], fl['warden_won'], fl['has_key']])), dict(reload=True),
              dict(expect=dict(scene=f'SceneId_{n1}', flags={fl['rewarded']: 1, fl['warden_won']: 1}, coins_delta=120),
                   label='after a native save and power cycle the quest stays done and paid once'),
              dict(shot='after-reload')]
    if pz:
        steps += to_way_down(fl_npcs[f'fab_{f1["id"]}'] + [[px(pz['target'][0]), px(pz['target'][1])]])
        steps += [
                  dict(expect=dict(scene=f'SceneId_{n2}'), label='after the power cycle the solved puzzle keeps the bars open (entry event)'),
                  dict(shot='puzzle-persists')]
    sc = dict(name='forge-demo-tour', note='Townforge harbor + Dunforge dungeon demonstration. Diagnostic start (patched save) in the '
                                           'isolated harbor, then ordinary keys only. Not campaign content; not natural progression.',
              requires_symbols=[f'SceneId_{harbor}', f'SceneId_{n1}', f'SceneId_{n2}'],
              start=dict(mode='diagnostic', scene=f'SceneId_{harbor}', entrance=1, xz=[px(ents[1]['x']), px(ents[1]['y'])], flags=[],
                         coins=100, shortcut_l='0x8c'),
              steps=steps)
    Path(out).write_text(json.dumps(sc, indent=1) + '\n')
    return sc


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    g = sub.add_parser('town'); g.add_argument('town'); g.add_argument('--out'); g.add_argument('--seed', type=int)
    v = sub.add_parser('preview'); v.add_argument('town'); v.add_argument('--png', required=True); v.add_argument('--seed', type=int)
    v.add_argument('--scale', type=int, default=1)
    tr = sub.add_parser('tour'); tr.add_argument('gen'); tr.add_argument('--town', required=True); tr.add_argument('--dungeon', required=True)
    tr.add_argument('--prefix', default='Northroad'); tr.add_argument('--out', required=True)
    c = sub.add_parser('combine'); c.add_argument('town'); c.add_argument('dungeon'); c.add_argument('--out', required=True)
    c.add_argument('--id', default='forge_demo')
    a = ap.parse_args(argv)
    if a.cmd == 'tour':
        sc = tour(a.gen, a.town, a.dungeon, a.prefix, a.out)
        print(json.dumps(dict(scenario=a.out, steps=len(sc['steps'])), indent=1)); return 0
    if a.cmd == 'combine':
        plan, rep = combine(a.town, a.dungeon, a.out, a.id)
        print(json.dumps(dict(plan=f'{a.out}/{a.id}_plan.json', maps=plan['maps'], scenes=len(plan['scenes']['scenes']),
                              dungeon_report=rep['status'], problems=rep['problems']), indent=1))
        return 0 if rep['status'] == 'passed' else 1
    town = json.loads(Path(a.town).read_text())
    try:
        if a.cmd == 'town':
            out = Path(a.out) if a.out else Path(a.town).resolve().parent / f'{town["id"]}_gen'
            p, ext, ints, plan = generate(town, out, a.seed)
            r = dict(town=town['id'], seed=p.seed, out=str(out), exterior=ext['id'], interiors=[s['id'] for s in ints],
                     doors=len(p.doors), npcs=len(p.npcs), sections=[s['name'] for s in ext['sections']])
        else:
            p = Plan(town, a.seed).build(); ext = p.exterior_spec()
            b = mapfab.Builder(ext); b.build(); mapfab.render(b, path=a.png, sections=True, scale=a.scale)
            r = dict(town=town['id'], png=a.png, doors=len(p.doors), warnings=b.warnings,
                     composite=mapfab.composite_budget(b))
    except mapfab.FabError as e:
        print(json.dumps(dict(error=str(e)))); return 2
    print(json.dumps(r, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
