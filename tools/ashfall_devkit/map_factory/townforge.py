#!/usr/bin/env python3
"""Townforge: settlements planned from a short description, emitted as ordinary Map Factory specs.

    python3 townforge.py town TOWN.json [--out DIR] [--seed N]       exterior + interior specs, integration plan
    python3 townforge.py preview TOWN.json --png P [--seed N]        render the exterior (no files written)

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
        tallest = max(self.lib.prefabs[n]['rect'][3] for n in self.lib.with_tag(['building']))
        self.upper_y = self.main_y - tallest - 3                     # upper street rows upper_y, upper_y + 1
        need(self.upper_y - tallest >= 1, f'map too short for two rows of buildings (tallest {tallest} rows)')
        xs = [W // 2 - 1]
        if W >= 40:
            xs += [W // 5, W - W // 5 - 2]
        self.cross = sorted(xs)                                     # cross streets, 2 cells wide
        self.bands = dict(north=(0, 0, W, self.upper_y + 2), middle=(0, self.upper_y + 2, W, self.main_y + 2 - self.upper_y - 2),
                          harbor=(0, self.main_y + 2, W, self.water_y - self.main_y - 2))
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
            if top <= bottom:
                ops.append(dict(op='path', terrain=terrain, points=[[cx, top], [cx, bottom]], width=2, wobble=0.0))
        return ops

    def row_of_buildings(self, name, rect, street_y, district, rng, ops, reserved):
        """Fill a band's row with buildings whose doorways sit on the street's top row."""
        pool = self.pool(district); need(pool, f'district {district["name"]}: no building prefab with a doorway')
        uses = {n: 0 for n in pool}; x = 1 + rng.randrange(2); prev = None; placed = 0
        limit = district.get('count', 99)
        while x < self.W - 2 and placed < limit:
            # Least-used first, never the same prefab twice running: variety without a fixed rotation.
            order = sorted(pool, key=lambda n: (uses[n], rng.random()))
            choice = next((n for n in order if n != prev), order[0])
            pw, ph = self.lib.prefabs[choice]['rect'][2:]; dx, dy = self.prefab_door(choice)
            bx, by = x, street_y - 1 - dy
            span = set(range(bx - 1, bx + pw + 1))
            if any(c in span or c + 1 in span for c in self.cross) or by < rect[1] or not self.free(bx, by, pw, ph):
                x += 1; continue
            if bx + pw > self.W - 1:
                break
            self.doors.append(dict(district=district['name'], prefab=choice, x=bx + dx, y=by + dy, kind=self.kind_of(choice)))
            door_id = len(self.doors) + 1                      # exit 1 is the town's own way out
            ops.append(dict(op='place', prefab=choice, at=[bx, by], door=door_id))
            reserved.append((bx, by, pw, ph)); uses[choice] += 1; prev = choice; placed += 1
            x = bx + pw + 1 + rng.randrange(3)
        return placed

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
            if band == 'harbor':
                ops.append(dict(op='fill', terrain='planks', rect=[0, self.board_y, self.W, 2]))
                ops.append(dict(op='clear', rect=[0, self.board_y, self.W, 2]))
                yard = [0, self.main_y + 2, self.W, self.board_y - self.main_y - 2]
                ops += self.scatter_ops(yard, rng, clutter, ['crate', 'jar'], 6)
            if band != 'harbor':
                ops += self.scatter_ops(rect, rng, veg, ['tree', 'bush'], 3)
            ops.append(dict(op='exit', id=1, rect=[0, self.main_y, 1, 2])) if band == 'middle' else None
            self.sections.append(dict(name=band, rect=list(rect), ops=ops))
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
        rng = self.rng('npcs'); taken = {(d['x'], d['y'] + 1) for d in self.doors}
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
                    generator=dict(tool='townforge', town=t['id'], seed=self.seed))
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    g = sub.add_parser('town'); g.add_argument('town'); g.add_argument('--out'); g.add_argument('--seed', type=int)
    v = sub.add_parser('preview'); v.add_argument('town'); v.add_argument('--png', required=True); v.add_argument('--seed', type=int)
    v.add_argument('--scale', type=int, default=1)
    a = ap.parse_args(argv)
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
