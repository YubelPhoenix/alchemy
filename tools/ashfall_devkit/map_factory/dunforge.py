#!/usr/bin/env python3
"""Dunforge: multi-floor dungeons planned from a short description, emitted as ordinary Map Factory specs.

    python3 dunforge.py dungeon DUNGEON.json [--out DIR] [--seed N]    floor specs, integration plan, quest, report
    python3 dunforge.py preview DUNGEON.json --png P [--floor N]        render one floor (no files written)

Each floor is one map: rooms placed without overlap, joined by two-cell corridors along a spanning tree of the
rooms plus `loops` extra links (optional routes and shortcuts), all walled by the library's bordered `hall`
autotile (mapfab op `slice`). A floor's way in is a corridor from its south edge, its way down a corridor to
its north edge; floors chain by scene exits. Rooms get roles from the graph, not at random:
  entry (where the corridor arrives), boss (farthest room on the last floor), key (a dead end that is not on
  the way to the boss), treasure (other dead ends), and furnished rooms (archive, cells, storage) in between.
The progression is a quest_gen config: a keeper in the entry room asks for help, a prisoner in the key room
hands over the warden's key, the warden in the boss room fights only a party carrying it (an existing
formation), and the keeper rewards the victory. `report` checks it is solvable: every NPC the quest needs is
reachable from the floor's way in on the collision model, the key room is reachable without passing through
the boss room, and every floor is connected; failures are listed, never hidden.

DUNGEON.json (see specs/dungeon_gaol_demo.json): id, label, owner (claude or gpt: whose flag range), seed, library, size [w, h], floors, rooms
(per floor), loops, family (scene_gen family block), entry {"to": scene, "entrance": n}, battle (quest_gen
battle block for the warden), enter_hook (quest_gen: the scene initializer line its battle check follows), reward {"coins": n} or {"item": "ITEM_...", "count": n}.
"""
import argparse, json, random, sys  # noqa: E401
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab  # noqa: E402

need = mapfab.need
FURNISH = {
    'archive': [('shelves', 'north'), ('shelves_b', 'north'), ('desk', 'middle')],
    'cells': [('bars', 'north'), ('bed', 'north'), ('bed', 'north')],
    'storage': [('crate_pair', 'any'), ('crate', 'any'), ('crate', 'any')],
}
DETAIL = ['grate', 'crack', 'crack_b']


class Floor:
    def __init__(self, d, k, rng, W, H):
        self.k = k; self.rooms = []; self.edges = []; self.rng = rng; self.W, self.H = W, H
        n = d['rooms']; tries = 0
        need(type(n) is int and n >= 3, 'rooms must be an integer >= 3')
        need(type(d.get('loops', 1)) is int and d.get('loops', 1) >= 0, 'loops must be a non-negative integer')
        while len(self.rooms) < n and tries < 4000:
            tries += 1
            w, h = rng.randint(6, 11), rng.randint(5, 8)
            x, y = rng.randint(3, W - w - 3), rng.randint(5, H - h - 5)
            if all(x + w + 5 <= r[0] or r[0] + r[2] + 5 <= x or y + h + 5 <= r[1] or r[1] + r[3] + 5 <= y for r in self.rooms):
                self.rooms.append((x, y, w, h))
        need(len(self.rooms) >= 3, f'floor {k}: only {len(self.rooms)} rooms fit; make the map bigger or ask for fewer')
        if d.get('strict_layout'):
            need(len(self.rooms) == n, f'floor {k}: requested {n} rooms, fitted {len(self.rooms)}')
        self.requested_rooms = n
        self.rooms.sort(key=lambda r: (r[1] + r[3] / 2) * -1)          # south first: room 0 is nearest the way in
        c = [self.centre(i) for i in range(len(self.rooms))]
        # Prim spanning tree on centre distance, then `loops` extra short links
        inside = {0}; cand = []
        while len(inside) < len(self.rooms):
            a, b = min(((a, b) for a in inside for b in range(len(self.rooms)) if b not in inside),
                       key=lambda e: abs(c[e[0]][0] - c[e[1]][0]) + abs(c[e[0]][1] - c[e[1]][1]))
            self.edges.append((a, b)); inside.add(b)
        extra = sorted(((a, b) for a in range(len(self.rooms)) for b in range(a + 1, len(self.rooms))
                        if (a, b) not in self.edges and (b, a) not in self.edges),
                       key=lambda e: abs(c[e[0]][0] - c[e[1]][0]) + abs(c[e[0]][1] - c[e[1]][1]))
        self.edges += extra[:d.get('loops', 1)]

    def centre(self, i):
        x, y, w, h = self.rooms[i]
        return (x + w // 2, y + h // 2)

    def corridors(self):
        out = []
        for a, b in self.edges:
            (ax, ay), (bx, by) = self.centre(a), self.centre(b)
            out.append((min(ax, bx), ay, abs(bx - ax) + 2, 2))           # horizontal leg at a's row
            out.append((bx, min(ay, by), 2, abs(by - ay) + 2))           # vertical leg at b's column
        return out

    def neighbours(self, i):
        return [b if a == i else a for a, b in self.edges if i in (a, b)]

    def distances(self, start, avoid=None):
        dist = {start: 0}; q = [start]
        while q:
            n = q.pop(0)
            for m in self.neighbours(n):
                if m not in dist and m != avoid:
                    dist[m] = dist[n] + 1; q.append(m)
        return dist



class ArchitecturalFloor(Floor):
    """Opt-in authored footprints and links. The graph must agree with the carved mask.

    This is a layout contract, not an automatic art generator or runtime gate installer.
    """
    def __init__(self, d, k, rng, W, H):
        from dungeon_architecture import cells, connected, adjacent
        self.k, self.rng, self.W, self.H = k, rng, W, H
        plan = d['architecture'][k]
        rooms = plan['chambers']; self.requested_rooms = len(rooms)
        need(len(rooms) >= 3, 'architecture requires at least three chambers')
        self.ids = [r['id'] for r in rooms]
        need(all(isinstance(i, str) and i for i in self.ids) and len(set(self.ids)) == len(self.ids), 'duplicate or invalid chamber id')
        self.roles = [r['role'] for r in rooms]
        need(self.roles[0] == 'entry' and self.roles.count('entry') == 1, 'first chamber must be the sole entry')
        need(all(r in ('entry','key','boss','archive','cells','storage','treasure','plain') for r in self.roles), 'unknown chamber role')
        self.room_rects = [r['rects'] for r in rooms]
        self.room_masks = [cells(r, W, H) for r in self.room_rects]
        need(all(isinstance(r['anchor'],list) and len(r['anchor'])==2 and all(type(v) is int for v in r['anchor']) for r in rooms), 'chamber anchors require two integers')
        self.anchors = [tuple(r['anchor']) for r in rooms]
        self.rooms = []
        for i, mask in enumerate(self.room_masks):
            need(connected(mask) and self.anchors[i] in mask, f'chamber {self.ids[i]} disconnected or invalid anchor')
            x, y = min(c[0] for c in mask), min(c[1] for c in mask)
            self.rooms.append((x, y, max(c[0] for c in mask)-x+1, max(c[1] for c in mask)-y+1))
            need(all(not (mask & m or adjacent(mask, m)) for m in self.room_masks[:i]), 'chambers overlap or touch without a link')
        self.edges, self.link_rects, self.link_masks, self.shortcuts = [], [], [], []
        for link in plan['links']:
            ids = link['between']; need(len(ids) == 2 and all(i in self.ids for i in ids) and ids[0] != ids[1], 'invalid chamber link')
            a,b = sorted(self.ids.index(i) for i in ids)
            need((a,b) not in self.edges, 'duplicate chamber link')
            mask = cells(link['rects'], W, H)
            need(connected(mask), 'disconnected corridor')
            need(all(not (mask & m) for m in self.room_masks), 'corridor overlaps a chamber; end at its boundary')
            contacts = {i for i,m in enumerate(self.room_masks) if adjacent(mask,m)}
            need(contacts == {a,b}, f'corridor {ids} touches wrong chambers: {sorted(contacts)}')
            need(all(not (mask & m or adjacent(mask,m)) for m in self.link_masks), 'corridors intersect or touch without a chamber')
            self.edges.append((a,b)); self.link_rects += link['rects']; self.link_masks.append(mask)
            if 'closed' in link:
                cut = cells(link['closed'], W, H)
                need(cut <= mask, 'shortcut cut must be wholly inside its own corridor')
                # The cut must sever this specific corridor, not just put a prop inside it.
                need(not any(adjacent(part, self.room_masks[b]) for part in
                         connected(mask-cut, adjacent_to=self.room_masks[a], components=True)), 'shortcut cut leaves a direct corridor bypass')
                self.shortcuts.append(dict(between=[self.ids[a],self.ids[b]], a=self.anchors[a], b=self.anchors[b], cut=cut))
        need(len(self.distances(0)) == len(rooms), 'chamber graph disconnected')
        need('down' not in plan or plan['down'] in self.ids, 'unknown down chamber')
        self.down = self.ids.index(plan['down']) if 'down' in plan else None
        need((self.down is not None) == (k+1 < len(d['architecture'])), 'declare a down chamber on each non-final floor only')
        self.points = []
        for i,r in enumerate(rooms):
            for point in r.get('points', []):
                need(point['kind'] in ('clue','reward','encounter') and tuple(point['cell']) in self.room_masks[i], 'invalid room interest point')
                self.points.append(dict(point, chamber=r['id']))
        need(len({tuple(p['cell']) for p in self.points}) == len(self.points), 'overlapping interest points')
        self.room_geometry = [r for rects in self.room_rects for r in rects]

    def centre(self, i):
        return self.anchors[i]

    def corridors(self):
        return list(self.link_rects)

    def approaches(self, W, H):
        from dungeon_architecture import cells, adjacent
        # South edge / north edge approaches must not turn into undeclared shortcuts.
        ex,ey,ew,eh = self.rooms[0]; inx = self.anchors[0][0]
        rects = [(inx,ey+eh,2,H-ey-eh)]
        owners = [0]
        if self.down is not None:
            x,y,w,h = self.rooms[self.down]
            rects.append((self.anchors[self.down][0],0,2,y)); owners.append(self.down)
        used=[]
        for rect,owner in zip(rects,owners):
            mask=cells([rect],W,H,edge=True)
            need({i for i,m in enumerate(self.room_masks) if adjacent(mask,m)} == {owner}, 'approach does not meet its declared chamber alone')
            need(not any(mask&m or adjacent(mask,m) for m in self.link_masks+used), 'approach bypasses declared corridor topology')
            need(not any(mask&m for m in self.room_masks), 'approach intersects chamber')
            used.append(mask)
        return rects

def walk_mask(d, W, H, seed=0, k=0):
    """One floor's walkable cells (rooms, corridors, the way in from the south edge) as a set of (x, y):
    the plan the hall brush draws (hallbrush.py). Same placement as the floor specs."""
    f = (ArchitecturalFloor if 'architecture' in d else Floor)(d, k, random.Random(f'dunforge:{seed}:floor{k}'), W, H)
    if isinstance(f, ArchitecturalFloor):
        return {(x,y) for rx,ry,rw,rh in f.room_geometry+f.corridors()+f.approaches(W,H) for x in range(rx,rx+rw) for y in range(ry,ry+rh) if 0 <= y < H-1}
    rects = list(f.rooms) + f.corridors()
    ex, ey, ew, eh = f.rooms[0]
    rects.append((ex + ew // 2, ey + eh, 2, H - ey - eh))
    return {(x, y) for rx, ry, rw, rh in rects for x in range(rx, rx + rw) for y in range(ry, ry + rh)
            if 0 <= x < W and 0 <= y < H - 1}


def search_pillar(start, target, entry, exit_cell, room, region, can_move):
    """Search actual casting components, including a gate that opens at target.

    `region(opened, origin, pillar)` models walking with the pillar blocked.
    `can_move` checks the native terrain edge for the pillar. This is a static
    one-cell Move model, not an emulator or PP/ability acquisition proof.
    """
    from collections import deque
    initial = region(start == target, entry, start)
    q = deque([(start, initial, 0)]); seen = {(start, initial)}
    solved = None; trapped = set(); bypass = False
    dirs = {'E': (1, 0), 'W': (-1, 0), 'S': (0, 1), 'N': (0, -1)}
    while q:
        p, component, pushes = q.popleft()
        if entry not in component:
            trapped.add(p)
        if p == target:
            if exit_cell in component and entry in component and solved is None:
                solved = pushes
            continue
        if exit_cell in component:
            bypass = True
        for d, (dx, dy) in dirs.items():
            stand = (p[0] - dx, p[1] - dy); nxt = (p[0] + dx, p[1] + dy)
            if stand not in component or nxt not in room or not can_move(p, nxt, d):
                continue
            after = region(nxt == target, stand, nxt)
            state = (nxt, after)
            if state not in seen:
                seen.add(state); q.append((nxt, after, pushes + 1))
    return dict(pushes=solved, reachable_positions=len({p for p, _ in seen}),
                softlock_positions=len(trapped), closed_bypass=bypass)


class Dungeon:
    def __init__(self, d, seed=None):
        self.d = d; self.seed = d.get('seed', 0) if seed is None else seed
        self.W, self.H = d['size']; need(32 <= self.W <= 64 and 32 <= self.H <= 64, 'size: each side 32..64 cells')
        self.lib = mapfab.Library(d['library'])
        need(d.get('hall') or 'hall' in self.lib.autotiles,
             f'library {d["library"]} needs a bordered autotile named hall (or give the dungeon a "hall" brush)')
        need(type(d.get('floors', 1)) is int and d.get('floors', 1) >= 1, 'floors must be a positive integer')
        if 'architecture' in d:
            need(isinstance(d['architecture'], list) and len(d['architecture']) == d.get('floors',1), 'one architectural plan per floor required')
            need(d.get('puzzle') is False and not d.get('hall'), 'authored architecture currently requires slice walls and puzzle:false; shortcut cuts are diagnostic only')
        planner = ArchitecturalFloor if 'architecture' in d else Floor
        self.floors = [planner(d, k, random.Random(f'dunforge:{self.seed}:floor{k}'), self.W, self.H) for k in range(d.get('floors', 1))]
        if 'architecture' in d:
            roles = [r for f in self.floors for r in f.roles]
            need(roles.count('key') == roles.count('boss') == 1 and 'boss' in self.floors[-1].roles, 'architecture needs one key chamber and final-floor boss')
        else:
            self.assign_roles()

    def assign_roles(self):
        for f in self.floors:
            f.roles = ['plain'] * len(f.rooms); f.roles[0] = 'entry'
        last = self.floors[-1]; dist = last.distances(0)
        boss = max(dist, key=lambda r: (dist[r], -r)); last.roles[boss] = 'boss'
        # the key: a dead end reachable without the boss room, preferring the first floor (backtracking is a choice)
        for f in self.floors:
            reach = f.distances(0, avoid=boss if f is last else None)
            leaves = [r for r in range(len(f.rooms)) if len(f.neighbours(r)) == 1 and f.roles[r] == 'plain' and r in reach]
            if leaves and not any('key' in g.roles for g in self.floors):
                f.roles[max(leaves, key=lambda r: reach[r])] = 'key'
            for r in leaves:
                if f.roles[r] == 'plain':
                    f.roles[r] = 'treasure'
        if not any('key' in f.roles for f in self.floors):          # no dead end: any room off the boss path
            f = self.floors[0]; r = next(i for i in range(1, len(f.rooms)) if f.roles[i] == 'plain'); f.roles[r] = 'key'
        kinds = ['archive', 'cells', 'storage']
        for f in self.floors:
            for r in range(len(f.rooms)):
                if f.roles[r] == 'plain':
                    f.roles[r] = kinds[(r + f.k) % len(kinds)]
        # the way down: a corridor from the floor's northernmost room to the north edge
        for f in self.floors:
            f.down = min(range(len(f.rooms)), key=lambda r: f.rooms[r][1]) if f is not last else None

    # -- specs
    def floor_spec(self, k):
        f = self.floors[k]; d = self.d; rng = random.Random(f'dunforge:{self.seed}:dress{k}')
        authored = isinstance(f, ArchitecturalFloor)
        rects = (list(f.room_geometry) if authored else list(f.rooms)) + f.corridors()
        ex, ey, ew, eh = f.rooms[0]; inx = f.centre(0)[0] if authored else ex + ew // 2
        # Hall dungeons with stairs: floors after the first are entered by a native doorway in the entry room's
        # north wall, and every floor but the last left by one in the way-down room (hallbrush.doorways), not by
        # corridors off the map's edges. The first floor keeps its way in from the south edge (from outside).
        stairs = bool(d.get('hall') and d['hall'].get('stairs', True))
        if authored:
            rects += f.approaches(self.W,self.H)
        elif not (stairs and k > 0):
            rects.append((inx, ey + eh, 2, self.H - ey - eh))                # the way in, from the south edge
        ops = [dict(op='fill', terrain='void')]
        if f.down is not None:
            dx, dy, dw, dh = f.rooms[f.down]; outx = f.centre(f.down)[0] if authored else dx + dw // 2
            if not stairs and not authored:
                rects.append((outx, 0, 2, dy))
        self.puzzle = getattr(self, 'puzzle', {})
        pz = None
        if f.down is not None and d.get('puzzle', True) and not d.get('hall'):
            # Move puzzle (native): a stone pillar two cells west of a floor plate in the room with the way down;
            # cell bars close the corridor down until the pillar stands on the plate (quest_gen puzzles).
            rx, ry, rw, rh = f.rooms[f.down]; ty = ry + rh // 2; tx = rx + rw - 3
            gy = max(1, dy - 3)
            stash = next((c for c in ((2, 2), (self.W - 6, 2), (2, self.H - 4), (self.W - 6, self.H - 4))
                          if not any(r[0] - 3 < c[0] + 4 and c[0] - 3 < r[0] + r[2] + 3 and r[1] - 3 < c[1] + 3 and c[1] - 3 < r[1] + r[3] + 3
                                      for r in rects)), None)
            need(stash, f'floor {k}: no free corner for the puzzle\'s open-floor copy')
            pz = dict(target=[tx, ty], pillar=[tx - 2, ty], gate=[outx, gy, 2, 1], open_from=[stash[0], stash[1]], room=f.down)
            rects.append((stash[0], stash[1], 2, 1))              # an isolated copy of corridor floor, never reached
            self.puzzle[k] = pz
        if d.get('hall'):
            # Native architecture (hallbrush.py): the plan as a walk mask, drawn with the named maps' own art.
            walk = {(cx, cy) for rx, ry, rw, rh in rects for cx in range(rx, rx + rw) for cy in range(ry, ry + rh)}
            hall = dict(op='hall', maps=d['hall']['maps'],
                        mask=[''.join('.' if (cx, cy) in walk else ' ' for cx in range(self.W)) for cy in range(self.H)])
            self.doors = getattr(self, 'doors', {})
            if stairs:
                hall['doors'], arrive = self.plan_doors(k, f, walk)
                self.doors[k] = arrive
            ops = [hall]
        else:
            ops.append(dict(op='slice', autotile='hall', rects=[list(r) for r in rects]))
        if pz:
            ops.append(dict(op='place', prefab='grate', at=pz['target']))
            ops.append(dict(op='place', prefab='bars2', at=[pz['gate'][0], pz['gate'][1]]))
        if not (stairs and k > 0):
            ops.append(dict(op='exit', id=1, rect=[inx, self.H - 1, 2, 1]))
        if f.down is not None and not stairs:
            ops.append(dict(op='exit', id=2, rect=[outx, 0, 2, 1]))
        npcs = []; self.npc_rooms = getattr(self, 'npc_rooms', {})
        floor = set()
        for (rx, ry, rw, rh) in rects:
            floor |= {(cx, cy) for cx in range(rx, rx + rw) for cy in range(ry, ry + rh)}
        rooms_cells = set()
        for (rx, ry, rw, rh) in f.rooms:
            rooms_cells |= {(cx, cy) for cx in range(rx, rx + rw) for cy in range(ry, ry + rh)}
        passage = floor - rooms_cells                                     # corridors: keep their mouths clear

        keep = set()
        if pz:                                                    # the pillar's lane and the push spot stay clear
            keep = {(x, pz['target'][1] + o) for x in range(pz['pillar'][0] - 2, pz['target'][0] + 2) for o in (-1, 0, 1)}

        def clear_of_passages(px, py, pw, ph):
            return not any((cx + ax, cy + ay) in passage or (cx + ax, cy + ay) in keep for cx in range(px, px + pw)
                           for cy in range(py, py + ph) for ax in (-1, 0, 1) for ay in (-1, 0, 1))
        occupied = set()
        for r, (x, y, w, h) in enumerate(f.rooms):
            role = f.roles[r]
            if authored:
                # Do not stamp rectangular legacy furniture into irregular chambers.
                # Reserve explicit quest actors and interest cells for later Assetforge/Eventforge review.
                if role in ('key','boss') or (role == 'entry' and k == 0):
                    spot = f.centre(r)
                    need(not any(tuple(p['cell']) == spot for p in f.points), 'actor overlaps interest point')
                    if role == 'boss':
                        need((spot[0],spot[1]+2) in f.room_masks[r], 'boss return must be in its chamber')
                    npcs.append(dict(x=spot[0], y=spot[1], role=role)); self.npc_rooms[role]=(k,r,spot)
                continue
            if d.get('hall'):
                # The brush draws the native walls with their own torches and trims; furnishing from a native
                # library of the same tileset is a later step (Assetforge), so rooms keep only their NPCs.
                if role in ('key', 'boss') or (role == 'entry' and k == 0):
                    spot = (x + w // 2 + (2 if role == 'entry' else 0), y + 2)
                    npcs.append(dict(x=spot[0], y=spot[1], role=role)); self.npc_rooms[role] = (k, r, spot)
                continue
            for tx in range(x + 1, x + w - 1, 5):                         # torches along the north wall
                if (tx, y - 1) not in floor:
                    ops.append(dict(op='place', prefab='torch', at=[tx, y - 1]))
            for name, where in FURNISH.get(role, []):
                pw, ph = self.lib.prefabs[name]['rect'][2:]
                if pw > w - 2 or ph > h - 3:
                    continue
                if where == 'north':
                    px, py = rng.randint(x, x + w - pw), y
                elif where == 'middle':
                    px, py = x + w // 2 - pw // 2, y + h // 2 - 1
                else:
                    px, py = rng.choice([x, x + w - pw]), rng.randint(y + 1, y + h - ph)
                footprint = {(cx, cy) for cx in range(px, px + pw) for cy in range(py, py + ph)}
                if clear_of_passages(px, py, pw, ph) and not footprint & occupied:
                    ops.append(dict(op='place', prefab=name, at=[px, py]))
                    occupied |= footprint
            for _ in range(2):                                            # floor details are walkable
                at = [rng.randint(x + 1, x + w - 2), rng.randint(y + 2, y + h - 1)]
                if tuple(at) not in keep and tuple(at) not in occupied:
                    ops.append(dict(op='place', prefab=rng.choice(DETAIL), at=at))
            if role in ('key', 'boss') or (role == 'entry' and k == 0):    # the keeper waits on the first floor only
                spot = (x + w // 2 + (2 if role == 'entry' else 0), y + 2)
                if pz and spot in keep:
                    spot = (x + 1, y + 2)
                npcs.append(dict(x=spot[0], y=spot[1], role=role)); self.npc_rooms[role] = (k, r, spot)
        spec = dict(id=f'{d["id"]}_f{k + 1}', label=f'{d["label"]}F{k + 1}', library=d['library'], size=[self.W, self.H],
                    **({'tileset': d['hall']['tileset']} if d.get('hall') else {}),
                    seed=self.seed, note=d.get('note', 'Generated by dunforge.py; isolated development map.'),
                    sections=[dict(name='floor', ops=ops)],
                    entrances=self.entrances(k, f, inx, locals().get('outx'), stairs),
                    npcs=[dict(x=n['x'], y=n['y']) for n in npcs],
                    generator=dict(tool='dunforge', dungeon=d['id'], floor=k + 1, seed=self.seed, puzzle=pz,
                                   rooms=[dict(rect=list(r), role=f.roles[i]) for i, r in enumerate(f.rooms)],
                                   links=[list(e) for e in f.edges]))
        if authored:
            spec['generator']['architecture'] = dict(chambers=[dict(id=i,rects=r,anchor=list(a),role=role) for i,r,a,role in zip(f.ids,f.room_rects,f.anchors,f.roles)],
                points=f.points, shortcuts=[dict(between=c['between'],cut=[list(p) for p in sorted(c['cut'])]) for c in f.shortcuts],
                plan=d['architecture'][k], floor_count=len(self.floors),
                runtime='diagnostic only; no shortcut gates or point interactions installed')
            if 'furnishing' in d['architecture'][k]:
                from dungeon_architecture import furnishing_ops
                ops.extend(furnishing_ops(f,spec['entrances']+spec['npcs'],d['architecture'][k]['furnishing']))
        return spec, npcs

    def plan_doors(self, k, f, walk):
        """Where floor k's native doorways go: the way back up (exit 1) in the entry room's north wall from the
        second floor on, the way down (exit 2) in the way-down room's. Returns the hall op's door list (with
        fixed places) and {exit: arrival cell}."""
        import hallbrush
        refs = self.d['hall']['maps']
        m = hallbrush._MODELS.get(tuple(refs)) or hallbrush._MODELS.setdefault(tuple(refs), hallbrush.Model(refs))
        classes = hallbrush.plan_classes(walk, self.W, self.H, m.band())
        pieces = hallbrush.doorways(m)
        need(pieces, f'floor {k + 1}: no native doorway in {refs}')
        pick = self.d['hall'].get('door_pieces', [0, 1])
        doors, arrive, used = [], {}, set()
        wants = ([(1, 0)] if k > 0 else []) + ([(2, f.down)] if f.down is not None else [])
        for exit_id, room in wants:
            rx, ry, rw, rh = f.rooms[room]
            within = {(x, y) for x in range(rx, rx + rw) for y in range(ry, ry + rh)}
            for n in range(len(pieces)):                         # the chosen piece, else the next that fits
                piece = pieces[(pick[(exit_id - 1) % len(pick)] + n) % len(pieces)]
                pins, dcells = hallbrush.place_door(m, classes, piece, self.W, self.H, avoid=used, within=within)
                if pins:
                    break
            need(pins, f'floor {k + 1}: no native doorway fits the north wall of room {room}')
            ax = min(x for x, _ in pins); ay = min(y for _, y in pins)
            used |= {(x + dx, y + dy) for (x, y) in pins for dx in (-2, -1, 0, 1, 2) for dy in (-1, 0, 1, 2)}
            doors.append(dict(exit=exit_id, piece=pieces.index(piece), at=[ax, ay]))
            arrive[exit_id] = (dcells[0][0], dcells[0][1] + 1)
        return doors, arrive

    def entrances(self, k, f, inx, outx, stairs):
        """Entrance 1 is where the party arrives from above (the south edge on the first floor, below the way-up
        door after), entrance 2 where it arrives from below (below the way-down door, or the corridor's top); on
        the last floor entrance 2 is beside the boss, where the battle returns the party."""
        doors = getattr(self, 'doors', {}).get(k, {})
        one = dict(id=1, x=doors[1][0], y=doors[1][1]) if (stairs and k > 0) else dict(id=1, x=inx, y=self.H - 3)
        if f.down is not None:
            two = dict(id=2, x=doors[2][0], y=doors[2][1]) if stairs else dict(id=2, x=outx, y=2)
        else:
            two = dict(id=2, x=self.npc_rooms['boss'][2][0], y=self.npc_rooms['boss'][2][1] + 2)
        return [one, two]

    def report(self, specs):
        """Solvability on the collision model; failures stay in the list."""
        import sim
        out = dict(floors=[], problems=[])
        for k, s in enumerate(specs):
            b = mapfab.Builder(s); b.build(); fm = mapfab.FabMap(b)
            seen, _ = sim.reach(fm, [(s['entrances'][0]['x'], s['entrances'][0]['y'])])
            f = self.floors[k]; rooms = {}
            if isinstance(f, ArchitecturalFloor):
                from dungeon_architecture import review
                architecture = review(f, fm, s, seen)
                out.setdefault('architecture', []).append(architecture)
                out['problems'] += [f'floor {k+1} architecture: {p}' for p in architecture['problems']]

            for r, (x, y, w, h) in enumerate(f.rooms):
                rooms[r] = (f.centre(r) in seen if isinstance(f, ArchitecturalFloor) else any((cx, cy) in seen for cx in range(x, x + w) for cy in range(y, y + h)))
                if not rooms[r]:
                    out['problems'].append(f'floor {k + 1}: room {r} ({f.roles[r]}) unreachable from the way in')
            for n in s['npcs']:
                if not any((n['x'] + dx, n['y'] + dy) in seen for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    out['problems'].append(f'floor {k + 1}: NPC at {n["x"]},{n["y"]} cannot be reached')
            ups = [e for e in s['entrances'] if e['id'] == 2 and k not in getattr(self, 'puzzle', {})]   # a gated way down: solve_puzzle
            for e in ups:
                if (e['x'], e['y']) not in seen:
                    out['problems'].append(f'floor {k + 1}: the way down is not reachable')
            out['floors'].append(dict(floor=k + 1, rooms=len(f.rooms), reachable_rooms=sum(rooms.values()),
                                      roles=f.roles, requested_rooms=f.requested_rooms, room_shortfall=f.requested_rooms-len(f.rooms), links=len(f.edges), loops=len(f.edges) - (len(f.rooms) - 1),
                                      reachable_cells=len(seen), warnings=b.warnings))
        for k, pz in getattr(self, 'puzzle', {}).items():
            out['puzzles'] = out.get('puzzles', []) + [self.solve_puzzle(specs[k], pz, k)]
            for prob in out['puzzles'][-1]['problems']:
                out['problems'].append(f'floor {k + 1} puzzle: {prob}')
        last = self.floors[-1]; boss = last.roles.index('boss')
        kf, kr, _ = self.npc_rooms['key']
        if kf == len(self.floors) - 1 and kr not in last.distances(0, avoid=boss):
            out['problems'].append('the key room can only be reached through the boss room')
        out['status'] = 'failed' if out['problems'] else 'passed'
        out['evidence'] = 'STATIC (collision model and room graph); native play is the runner scenario'
        return out

    def solve_puzzle(self, spec, pz, k):
        """Search every pillar position the party can reach with Move (a cast slides it one cell in the direction
        the leader faces, onto walkable floor), on the collision model: solvable when the plate is reached; with
        the gate shut the way down must be out of reach; in no reachable state may the pillar cut the party off
        from the floor's way back (leaving and re-entering puts an unsolved pillar back: the reset)."""
        import sim
        b = mapfab.Builder(spec); b.build(); fm = mapfab.FabMap(b)
        ent = (spec['entrances'][0]['x'], spec['entrances'][0]['y']); down = next(e for e in spec['entrances'] if e['id'] == 2)
        start = tuple(pz['pillar']); target = tuple(pz['target']); probs = []
        actors = {(n['x'],n['y']) for n in spec.get('npcs', [])}
        if start in actors or target in actors:
            probs.append('pillar start or target overlaps an occupied actor cell')
        gx, gy, gw, gh = pz['gate']
        gate = {(gx + i, gy + j) for i in range(gw) for j in range(gh)}
        # Construct the two immutable collision views. The player remains at the
        # casting cell after Move; never restart the search at the entrance.
        ox, oy = pz['open_from']; W = b.m.W
        for li in range(3):
            for j in range(gh):
                for i in range(gw):
                    b.m.layers[li][(gy + j) * W + gx + i] = b.m.layers[li][(oy + j) * W + ox + i]
        opened_map = mapfab.FabMap(b)
        maps = {False: fm, True: opened_map}
        from functools import lru_cache

        @lru_cache(maxsize=None)
        def edge(opened, cell, direction):
            return sim.edge(maps[opened], *cell, direction)

        def valid(opened, cell):
            m = maps[opened]
            return cell not in actors and m.in_bounds(*cell) and m.kind(m.cell(*cell)) not in ('blocked', 'unknown')

        def region(opened, origin, pillar):
            if origin == pillar or not valid(opened, origin):
                return frozenset()
            reached = {origin}; queue = [origin]
            for cell in queue:
                for d, (_, dx, dy) in sim.CARD.items():
                    nxt = (cell[0] + dx, cell[1] + dy)
                    if nxt != pillar and nxt not in reached and valid(opened, nxt) and edge(opened, cell, d):
                        reached.add(nxt); queue.append(nxt)
            return frozenset(reached)

        rx, ry, rw, rh = self.floors[k].rooms[pz['room']]
        room = {(x, y) for x in range(rx, rx + rw) for y in range(ry, ry + rh)}
        exit_cell = (down['x'], down['y'])
        initial = region(False, ent, start)
        if not initial or start in actors:
            probs.append('invalid initial player or pillar position')
        blocked = exit_cell not in initial
        states = search_pillar(start, target, ent, exit_cell, room - gate, region,
                               lambda p, nxt, d: valid(False, nxt) and edge(False, p, d))
        if not blocked or states['closed_bypass']:
            probs.append('the way down is reachable with the gate shut')
        if states['pushes'] is None:
            probs.append('the pillar cannot be pushed onto the plate and reach the way down')
        if states['softlock_positions']:
            probs.append(f"{states['softlock_positions']} pillar positions cut the party off from the way back")
        return dict(floor=k + 1, kind='pillar_plate', psynergy='Move',
                    pushes=states['pushes'], reachable_positions=states['reachable_positions'],
                    gate_blocks_way_down=blocked and not states['closed_bypass'],
                    way_down_after_solving=states['pushes'] is not None,
                    softlock_positions=states['softlock_positions'], occupied_actor_cells=[list(p) for p in sorted(actors)], problems=probs,
                    reset='leaving and re-entering puts an unsolved pillar back where it started (actor templates)')

    def gate_flag(self, k):
        # Preserve the existing single-gate identifier; multi-floor gates must not share persistence.
        return 'gate_open' if k == min(self.puzzle) else f'gate{k + 1}_open'

    def quest(self, floor_tables):
        d = self.d; q = d['id']
        reward = d.get('reward', {'coins': 100})
        give = [dict(give_coins=reward['coins'], once_flag='rewarded')] if 'coins' in reward else \
               [dict(give_item=reward['item'], count=reward.get('count', 1), once_flag='rewarded', full_say='bag_full')]
        return dict(id=q, note='Dunforge progression for an isolated development dungeon; not campaign content.',
                    scene_file=d['family']['scene_file'], include_after=d.get('include_after', 'text/msg_ids.h'),
                    enter_hook=d['enter_hook'], stages=['asked', 'done'], flags=['has_key', 'rewarded'] + [self.gate_flag(k) for k in sorted(self.puzzle)],
                    puzzles={f'gate{k + 1}': dict(kind='pillar_plate', table=floor_tables[k], actor=pz['actor'],
                                                  scene=f'SceneId_{self.scene_names[k]}', target=pz['target'], gate=pz['gate'],
                                                  open_from=pz['open_from'], flag=self.gate_flag(k))
                             for k, pz in self.puzzle.items()},
                    battles=dict(warden=dict(d['battle'])),
                    messages=dict(offer='The warden locked the lower cells and kept the only key. Will you go down?',
                                  accepted='A prisoner in the archive stole a copy once. Ask for it.',
                                  declined='Then the cells stay shut.',
                                  prisoner_give='Take it. The warden never noticed the copy.',
                                  prisoner_after='Go. Before he notices it is gone.',
                                  warden_locked='You have no key. You have no business down here.',
                                  warden_ready='So you found the key. Then answer for it.',
                                  warden_after='The cells are open now.',
                                  reward='The warden is beaten? Then the cells are open. Take this.',
                                  after='Thank you. The lower cells are quiet now.',
                                  bag_full='Your bag is full.'),
                    npcs=[
                        dict(name='keeper', table=floor_tables[self.npc_rooms['entry'][0]], actor=8 + self.actor_index('entry'),
                             when=[dict({'if': {'flag': 'rewarded'}, 'script': [{'say': 'after'}]}),
                                   dict({'if': {'won': 'warden'}, 'script': [{'say': 'reward'}] + give + [{'stage': 'done'}]}),
                                   dict({'if': {'stage': 'asked'}, 'script': [{'say': 'accepted'}]})],
                             script=[{'ask': 'offer', 'yes': [{'stage': 'asked'}, {'say': 'accepted'}], 'no': [{'say': 'declined'}]}]),
                        dict(name='prisoner', table=floor_tables[self.npc_rooms['key'][0]], actor=8 + self.actor_index('key'),
                             when=[dict({'if': {'flag': 'has_key'}, 'script': [{'say': 'prisoner_after'}]})],
                             script=[{'say': 'prisoner_give'}, {'set': 'has_key'}]),
                        dict(name='warden', table=floor_tables[self.npc_rooms['boss'][0]], actor=8 + self.actor_index('boss'),
                             when=[dict({'if': {'won': 'warden'}, 'script': [{'say': 'warden_after'}]}),
                                   dict({'if': {'flag': 'has_key'}, 'script': [{'say': 'warden_ready'}, {'battle': 'warden'}]})],
                             script=[{'say': 'warden_locked'}])])

    def actor_index(self, role):
        k = self.npc_rooms[role][0]
        return [n['role'] for n in self.floor_npcs[k]].index(role)


def generate(d, out, seed=None):
    g = Dungeon(d, seed); specs = []; g.floor_npcs = []
    for k in range(len(g.floors)):
        s, npcs = g.floor_spec(k); specs.append(s); g.floor_npcs.append(npcs)
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    prefix = d['family']['prefix']; px = lambda c: c * 16 + 8                # noqa: E731
    scenes = []; names = [prefix + s['label'] for s in specs]
    roles = {'entry': 'SPRITE_OLD_MAN_IN_BLUE', 'key': 'SPRITE_WOMAN_IN_GREEN_DRESS', 'boss': 'SPRITE_OLD_MAN_IN_BLUE'}
    msgs = {}
    for k, s in enumerate(specs):
        exits = [dict(id=1, to=names[k - 1], entrance=2) if k else dict(id=1, to=d['entry']['to'], entrance=d['entry']['entrance'])]
        if k + 1 < len(specs):
            exits.append(dict(id=2, to=names[k + 1], entrance=1))
        stairs = bool(d.get('hall') and d['hall'].get('stairs', True))
        def facing(e):
            if stairs and (e['id'] == 1 and k > 0 or e['id'] == 2 and k + 1 < len(specs)):
                return 'SOUTH'                     # out of a doorway in a north wall
            return 'NORTH' if e['id'] == 1 or k + 1 == len(specs) else 'SOUTH'
        ents = [dict(id=e['id'], x=px(e['x']), z=px(e['y']), facing=facing(e)) for e in s['entrances']]
        actors = []
        for n in g.floor_npcs[k]:
            key = f'{d["id"]}_{n["role"]}_idle'; msgs[key] = '...'
            actors.append(dict(sprite=roles[n['role']], x=px(n['x']), z=px(n['y']), say=key))
        if k in g.puzzle:                                  # the stone pillar Move slides (native sprite and push)
            pz = g.puzzle[k]; pz['actor'] = 8 + len(actors); msgs[f'{d["id"]}_pillar'] = 'A heavy stone pillar.'
            actors.append(dict(sprite='SPRITE_STONE_PILLAR', x=px(pz['pillar'][0]), z=px(pz['pillar'][1]), say=f'{d["id"]}_pillar'))
        scenes.append(dict(name=names[k], map=s['id'], entrances=ents, exits=exits, actors=actors))
    for s in specs:
        (out / f'{s["id"]}.json').write_text(json.dumps(s, indent=1) + '\n')
    tables = [f's{n}Triggers' for n in names]
    g.scene_names = names
    need(d.get('owner') in ('claude', 'gpt'), 'dungeon: "owner" (claude or gpt) says whose flag range its quest uses')
    plan = dict(id=d['id'], owner=d['owner'], note=d.get('note', 'Generated by dunforge.py.'), maps=[f'{s["id"]}.json' for s in specs],
                scenes=dict(id=d['id'], family=d['family'], messages=msgs, scenes=scenes), quest=g.quest(tables))
    if 'architecture' in d:
        plan['note'] = 'DETACHED architecture review only; shortcuts and interest points are not installed runtime interactions.'
        plan['architecture_review_only'] = True
    (out / f'{d["id"]}_plan.json').write_text(json.dumps(plan, indent=1) + '\n')
    rep = g.report(specs); (out / f'{d["id"]}_report.json').write_text(json.dumps(rep, indent=1) + '\n')
    return g, specs, plan, rep


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    g = sub.add_parser('dungeon'); g.add_argument('dungeon'); g.add_argument('--out'); g.add_argument('--seed', type=int)
    v = sub.add_parser('preview'); v.add_argument('dungeon'); v.add_argument('--png', required=True); v.add_argument('--floor', type=int, default=1)
    v.add_argument('--seed', type=int); v.add_argument('--scale', type=int, default=1)
    a = ap.parse_args(argv); d = json.loads(Path(a.dungeon).read_text())
    try:
        if a.cmd == 'dungeon':
            out = Path(a.out) if a.out else Path(a.dungeon).resolve().parent / f'{d["id"]}_gen'
            gg, specs, plan, rep = generate(d, out, a.seed)
            r = dict(dungeon=d['id'], seed=gg.seed, out=str(out), floors=[s['id'] for s in specs], report=rep)
        else:
            gg = Dungeon(d, a.seed); gg.floor_npcs = []
            for k in range(len(gg.floors)):
                gg.floor_npcs.append(gg.floor_spec(k)[1])
            s, _ = gg.floor_spec(a.floor - 1); b = mapfab.Builder(s); b.build(); mapfab.render(b, path=a.png, scale=a.scale)
            r = dict(dungeon=d['id'], png=a.png, roles=gg.floors[a.floor - 1].roles, warnings=b.warnings)
    except mapfab.FabError as e:
        print(json.dumps(dict(error=str(e)))); return 2
    print(json.dumps(r, indent=1))
    return 1 if a.cmd == 'dungeon' and r['report']['status'] == 'failed' else 0


if __name__ == '__main__':
    sys.exit(main())
