#!/usr/bin/env python3
"""Townforge: settlements planned from a short description, emitted as ordinary Map Factory specs.

    python3 townforge.py town TOWN.json [--out DIR] [--seed N]       exterior + interior specs, integration plan
    python3 townforge.py preview TOWN.json --png P [--seed N]        render the exterior (no files written)
    python3 townforge.py settlement SPEC.json --out DIR --best N    detached land-first settlement candidate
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
  layout "organic" or "organic_terrace"? (inland neighborhoods; legacy bands remain default),
  spaces [{"district", "kind": garden|courtyard, "size": [w,h], "feature": prefab, "terrain": name, "solid_cells": [[dx,dy],...]?}]?,
  organic_terrace: terrace {height, edge_y?, cliff, stairs, treads, columns?}; district tier upper|lower,
  landscaping [{district, size:[w,h], props:[reviewed outdoor donors], count?}]? (organic modes),
  connected_blocks: true (flat organic only; conservative public-ground connectivity),
  districts[].min_distinct_buildings (opt-in minimum number of different prefab donors),
  districts[].region [x,y,w,h] (all districts must declare nonoverlapping regions, organic modes),
  street_network: {entry_y, paths: [[[x,y],...],...]} (flat organic; connected interior branches),
  quality_limits: stricter settlement composition thresholds (organic modes),
  resource_budget: explicit Map Factory composite resource budget,
  palette_strategy: tile_exact (opt-in unlocked zero-error composite packing),
  avoid_adjacent_repeats: true (organic modes; prevent identical adjacent fronts),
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


def connected_public_ground(allowed, reserved, network):
    """Conservative cardinal planning graph. Whole lots are unavailable, not
    collision-edited; the emitted native-art map still needs a separate audit."""
    free = allowed - reserved
    starts = free & network
    if not starts:
        return False
    todo = [min(starts)]; seen = set(todo)
    while todo:
        x,y = todo.pop()
        for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
            c=(x+dx,y+dy)
            if c in free and c not in seen:
                seen.add(c); todo.append(c)
    return seen == free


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

    def organic(self, terraced=False):
        """Plan compact inland neighborhoods around connected lanes, not building rows.

        Opt-in: legacy bands and harbor plans retain their old layout. The
        planner reserves whole lots and explicit paths, and fails if a requested
        building cannot fit. Physical perimeter and visual review are still required.
        """
        from collections import deque, Counter
        t = self.t; W, H = self.W, self.H
        need(not t.get('waterfront', {}).get('width') and not self.locked and (terraced or not t.get('terrace')),
             'organic layout currently supports flat inland unlocked sites only unless organic_terrace is selected')
        need(not t.get('plaza'), 'organic layout: use explicit spaces for garden/courtyard lots')
        clustered=t.get('clustered',False)
        need(type(clustered) is bool, 'organic layout: clustered must be boolean')
        connected=t.get('connected_blocks',False)
        need(type(connected) is bool and not (connected and terraced),
             'connected_blocks requires flat organic layout')
        avoid_repeats=t.get('avoid_adjacent_repeats',False)
        need(type(avoid_repeats) is bool, 'avoid_adjacent_repeats must be boolean')
        placed_buildings=[]
        self.block_rejections=Counter()
        def block_ok(stage,allowed,blocked,network):
            if connected and not connected_public_ground(allowed,blocked,network):
                self.block_rejections[stage]+=1
                return False
            return True
        districts = t['districts']
        need(1 <= len(districts) <= 3 and all(d['kind'] in ('residential', 'commercial') for d in districts),
             'organic layout: one to three inland districts required')
        need(len({d['name'] for d in districts}) == len(districts), 'organic layout: duplicate district names')
        self.elev = 0; self.edge_y = None; self.cross = []
        rng = self.rng('organic-spine'); mid = H // 2
        ground = t.get('ground','ground'); paving = t.get('paving','cobble')
        self.arrival = (1, mid)
        def line(points):
            route = [points[0]]
            for bx, by in points[1:]:
                ax, ay = route[-1]
                while ax != bx:
                    ax += 1 if bx > ax else -1; route.append((ax, ay))
                while ay != by:
                    ay += 1 if by > ay else -1; route.append((ax, ay))
            return route
        def cells(rect):
            x,y,w,h=rect
            return {(a,b) for a in range(x,x+w) for b in range(y,y+h)}
        def route_to(start, network, allowed, blocked):
            q=deque([start]); prev={start:None}; goal=None
            while q:
                c=q.popleft()
                if c in network: goal=c; break
                for ox,oy in ((1,0),(0,1),(-1,0),(0,-1)):
                    n=(c[0]+ox,c[1]+oy)
                    if n in allowed and n not in blocked and n not in prev:
                        prev[n]=c; q.append(n)
            if goal is None: return None
            route=[]
            while goal is not None: route.append(goal); goal=prev[goal]
            return route
        zones={}; networks={}; paths_by={}; ops_by={}; walk_by={}; heights={}
        need(not terraced or not t.get('layered_boundary'), 'organic layout: layered boundary currently flat only')
        if terraced:
            need('street_network' not in t, 'street_network requires flat organic layout')
            tr=t.get('terrace') or {}; h=tr.get('height'); ey=tr.get('edge_y',H//2)
            need(type(h) is int and h in (2,4,6,8), 'organic_terrace: height must be 2, 4, 6 or 8')
            need(type(ey) is int and h//2+10 <= ey <= H-11, 'organic_terrace: insufficient depth on either tier')
            cliff=tr.get('cliff','cliff'); stair=tr.get('stairs','stairs')
            need(cliff in self.lib.prefabs and stair in self.lib.prefabs, 'organic_terrace: cliff and stair prefabs required')
            sw,sh=self.lib.prefabs[stair]['rect'][2:]; ch=self.lib.prefabs[cliff]['rect'][3]
            treads=tr.get('treads',[1,2]); cols=tr.get('columns',[W//4,3*W//4-sw])
            need(isinstance(treads,list) and treads and all(type(c) is int and 0<=c<sw for c in treads)
                 and sorted(set(treads))==treads and treads==list(range(treads[0],treads[-1]+1)), 'organic_terrace: contiguous valid stair treads required')
            need(isinstance(cols,list) and cols and all(type(c) is int and 2<=c and c+sw<=W-2 for c in cols)
                 and all(b-a>=sw+2 for a,b in zip(sorted(cols),sorted(cols)[1:])), 'organic_terrace: overlapping or out-of-bounds stairs')
            # Keep lots off the entire cliff picture band, including elevated screen shift.
            up_end=ey-max(sh,ch)-1; upper_y=up_end-1; lower_y=ey+4
            need(upper_y>h//2+3 and lower_y<H-4, 'organic_terrace: cliff art leaves no district depth')
            self.elev=h; self.edge_y=ey; self.cross=[c+treads[0] for c in cols]
            self.arrival=(1,lower_y); mid=lower_y
            self.terrace_op=dict(op='terrace',height=h,edge_y=ey,cliff=cliff,stairs_prefab=stair,stairs=cols,treads=treads)
            zones={'upper':(0,h//2,W,ey-h//2+1),'lower':(0,ey+1,W,H-ey-1)}
            heights={'upper':h,'lower':0}
            walk_by={'upper':cells((1,h//2+1,W-2,up_end-h//2)), 'lower':cells((1,ey+1,W-2,H-ey-2))}
            paths_by={'upper':[line([(2,upper_y),(W-3,upper_y)])],
                      'lower':[line([(0,lower_y),(W//3,lower_y),(W//3,lower_y+2),(W-3,lower_y+2)])]}
            for c in cols:
                for tread in treads:
                    x=c+tread
                    paths_by['upper'].append(line([(x,upper_y),(x,ey)]))
                    # Route to existing lower spine, not across the stair side walls.
                    y=lower_y if x<=W//3 else lower_y+2
                    paths_by['lower'].append(line([(x,ey+1),(x,y)]))
            need(all(d.get('tier') in zones for d in districts) and {d['tier'] for d in districts}==set(zones),
                 'organic_terrace: districts on both upper and lower tiers required')
        else:
            points=[(0,mid),(W//4,mid),(W//4,mid+rng.choice((-2,2))),
                    (W//2,mid+rng.choice((-2,2))),(3*W//4,mid-1),(W-3,mid-1)]
            zones={'flat':(0,0,W,H)}; heights={'flat':0}
            frame=t.get('layered_boundary'); north=south=1
            if frame is not None:
                import boundary_profile
                review=boundary_profile.review(frame['profile'])
                need(review['sha256']==frame.get('reviewed_sha256'), 'organic layout: stale layered boundary review')
                north,south=review['north'],review['south']
                need(north<=mid-2 and mid+2<H-south,'organic layout: boundary leaves no street depth')
            paths_by={'flat':[line(points)]}; walk_by={'flat':cells((1,north,W-2,H-north-south))}
            if 'street_network' in t:
                streets=t['street_network']
                need(isinstance(streets,dict) and set(streets)=={'entry_y','paths'}, 'organic street network: invalid fields')
                mid=streets['entry_y']; routes=streets['paths']
                need(type(mid) is int and (1,mid) in walk_by['flat'] and isinstance(routes,list) and
                     1<=len(routes)<=16, 'organic street network: invalid entry or path count')
                self.arrival=(1,mid); entry=(0,mid); graph=set(); compiled=[]
                for i,route in enumerate(routes):
                    need(isinstance(route,list) and 2<=len(route)<=64 and all(isinstance(p,list) and
                         len(p)==2 and all(type(v) is int for v in p) for p in route),
                         'organic street network: invalid waypoints')
                    pts=list(map(tuple,route))
                    need(all(a!=b and (a[0]==b[0] or a[1]==b[1]) for a,b in zip(pts,pts[1:])),
                         'organic street network: waypoints require nonzero cardinal segments')
                    need((pts[0]==entry and pts[1][1]==mid and pts[1][0]>0) if i==0 else pts[0] in graph,
                         'organic street network: paths must begin at entry or an existing street')
                    need(all(c in walk_by['flat'] for c in pts[1:] if c!=entry) and
                         all(c!=entry for c in pts[1:]), 'organic street network: waypoint outside usable interior')
                    walk=line(pts)
                    need(set(walk)<=walk_by['flat']|{entry}, 'organic street network: crosses boundary')
                    need(i==0 or set(walk)-graph, 'organic street network: redundant branch')
                    graph.update(walk); compiled.append(walk)
                paths_by={'flat':compiled}
        for tier in zones:
            networks[tier]=set().union(*map(set,paths_by[tier])); ops_by[tier]=[]
        def district_zone(d):
            tier=d.get('tier','flat') if terraced else 'flat'
            peers=[a for a in districts if (a.get('tier','flat') if terraced else 'flat')==tier]
            j=peers.index(d)
            return tier,1+(W-2)*j//len(peers),1+(W-2)*(j+1)//len(peers)
        # Authored districts constrain whole lots and residents, not public paths.
        # Preserve legacy seed behavior when no region is specified.
        self.district_regions = {}
        if any('region' in d for d in districts):
            claimed=set()
            for d in districts:
                region=d.get('region'); tier,_,_=district_zone(d)
                need(isinstance(region,list) and len(region)==4 and
                     all(type(v) is int for v in region) and
                     1<=region[2]<=W and 1<=region[3]<=H and
                     0<=region[0]<=W-region[2] and 0<=region[1]<=H-region[3],
                     'organic district region: all districts require valid rectangles')
                area=cells(region)
                need(area<=walk_by[tier], 'organic district region: outside usable tier or boundary')
                need(not area&claimed, 'organic district region: overlapping regions')
                claimed.update(area); self.district_regions[d['name']]=list(region)
        def district_bounds(d):
            tier,lo,hi=district_zone(d)
            if self.district_regions:
                x,y,w,h=self.district_regions[d['name']]
                return tier,x,x+w,y,y+h
            return tier,lo,hi,0,H
        # Reserve functional lots before houses. Their accessible ring is part of
        # the same route graph, and their feature is never painted over by a lane.
        occupied=set(); lots_by={k:[] for k in zones}; usage=Counter(); fronts=Counter()
        self.public_spaces=[]
        spaces=t.get('spaces',[])
        need(isinstance(spaces,list) and all(isinstance(s,dict) for s in spaces), 'organic spaces: expected a list of lot descriptions')
        for j,space in enumerate(spaces):
            d=next((d for d in districts if d['name']==space.get('district')),None)
            need(d is not None and space.get('kind') in ('garden','courtyard'), 'organic spaces: known district and garden/courtyard kind required')
            tier,lo,hi,top,bottom=district_bounds(d); network=networks[tier]; allowed=walk_by[tier]
            size=space.get('size'); name=space.get('feature')
            need(isinstance(size,list) and len(size)==2 and all(type(a) is int and a>=3 for a in size), 'organic spaces: size must be at least 3x3')
            w,h=size
            need(isinstance(name,str) and name in self.lib.prefabs and 'building' not in self.lib.prefabs[name]['tags'], 'organic spaces: non-building feature prefab required')
            fw,fh=self.lib.prefabs[name]['rect'][2:]
            need(fw<=w-2 and fh<=h-2, 'organic spaces: feature needs a full walking ring')
            solid=space.get('solid_cells',[])
            need(isinstance(solid,list) and all(isinstance(c,list) and len(c)==2 and all(type(a) is int for a in c)
                 and 0<=c[0]<fw and 0<=c[1]<fh for c in solid), 'organic spaces: invalid authored solid footprint')
            footprint={tuple(c) for c in solid}
            # Foreign scene triggers are not portable. A reviewed explicit solid
            # footprint may replace them; never let a trigger become walkable by accident.
            triggers={(dx,dy) for dx,dy,li,c in self.lib.prefab_cells(name)[1] if li==0 and 1<=c[1]<=239}
            need(triggers<=footprint, 'organic spaces: feature has a scene exit without an authored solid replacement')
            terrain=space.get('terrain',ground if space['kind']=='garden' else paving)
            need(terrain in self.lib.terrains or terrain in self.lib.textures, 'organic spaces: unknown terrain')
            r=self.rng('organic-space:'+str(j)); candidates=[]
            for y in range(max(1,top),min(H-h,bottom-h+1)):
                for x in range(lo,hi-w+1):
                    lot=cells((x,y,w,h)); ring={c for c in lot if c[0] in (x,x+w-1) or c[1] in (y,y+h-1)}
                    if not lot<=allowed or lot&(occupied|network): continue
                    access=min(ring,key=lambda c:(min(abs(c[0]-a)+abs(c[1]-b) for a,b in network),c))
                    distance=min(abs(access[0]-a)+abs(access[1]-b) for a,b in network)
                    candidates.append((distance+r.random()*3,x,y,lot,ring,access))
            chosen=None
            for _,x,y,lot,ring,access in sorted(candidates,key=lambda c:c[0]):
                route=route_to(access,network,allowed,occupied|(lot-ring))
                if route and block_ok("public_space",allowed,occupied|(lot-ring),network):
                    chosen=(x,y,lot,ring,access,route);break
            need(chosen is not None, f'organic spaces: cannot fit {space["kind"]} in {d["name"]}')
            x,y,lot,ring,access,route=chosen
            fx,fy=x+(w-fw)//2,y+(h-fh)//2
            occupied.update(lot-ring); network.update(ring|set(route)); paths_by[tier].append(route)
            # Fill the lot before routes. Clear reserves the ring for later furnishing/scatter.
            ops_by[tier].append(dict(op='fill',terrain=terrain,rect=[x,y,w,h]))
            lots_by[tier].append(dict(op='place',prefab=name,at=[fx,fy],whole_prefab=True))
            for dx,dy in sorted(footprint):
                lots_by[tier].append(dict(op='stash',at=[fx+dx,fy+dy],cells=[['wall']]))
            # Preserve the full lot from scatter after the feature placement.
            lots_by[tier].append(dict(op='clear',rect=[x,y,w,h]))
            self.public_spaces.append(dict(kind=space['kind'],district=d['name'],tier=tier,rect=[x,y,w,h],feature=name,feature_at=[fx,fy],access=list(access),walking_ring=[list(c) for c in sorted(ring)],solid_cells=solid))
        # Reserve complete furnishing lots before architecture and actors consume
        # the remaining open cells. The actual Assetforge operation still checks
        # native artwork, projected layers, elevation, and the walking ring.
        self.landscape_lots=[]
        landscaping=t.get('landscaping',[])
        need(isinstance(landscaping,list) and all(isinstance(s,dict) for s in landscaping),
             'organic landscaping: expected lot descriptions')
        import assetforge
        anchor_halo=assetforge.anchor_halo([self.arrival]+[tuple(p['access']) for p in self.public_spaces])
        for j,space in enumerate(landscaping):
            d=next((d for d in districts if d['name']==space.get('district')),None)
            need(d is not None, 'organic landscaping: unknown district')
            tier,lo,hi,top,bottom=district_bounds(d); allowed=walk_by[tier]; network=networks[tier]
            size=space.get('size'); props=space.get('props'); count=space.get('count',1)
            need(isinstance(size,list) and len(size)==2 and all(type(a) is int and a>=3 for a in size),
                 'organic landscaping: invalid lot size')
            need(isinstance(props,list) and props and all(isinstance(p,dict) for p in props)
                 and type(count) is int and 1<=count<=64, 'organic landscaping: invalid donor pool/count')
            w,h=size
            for prop in props:
                assetforge.verify_outdoor(prop)
                need(prop['w']+2<=w and prop['h']+2<=h, 'organic landscaping: donor needs complete approach ring')
            r=self.rng('organic-landscaping:'+str(j)); candidates=[]
            for y in range(max(1,top),min(H-h,bottom-h+1)):
                for x in range(lo,hi-w+1):
                    lot=cells((x,y,w,h))
                    if not lot<=allowed or lot&(occupied|network) or lot&anchor_halo: continue
                    # The lot stays clear of door/actor anchor protection. Keep
                    # its planning footprint out of subsequent lanes/buildings.
                    distance=min(abs(x+w//2-a)+abs(y+h//2-b) for a,b in network)
                    if clustered:
                        # Group landscaping near a district's functional space,
                        # rather than exiling every lot to the map margin.
                        centres=[(p['rect'][0]+p['rect'][2]//2,p['rect'][1]+p['rect'][3]//2)
                                 for p in self.public_spaces if p['district']==d['name']]
                        centres.extend((p['rect'][0]+p['rect'][2]//2,p['rect'][1]+p['rect'][3]//2)
                                       for p in self.landscape_lots if p['district']==d['name'])
                        proximity=min((abs(x+w//2-a)+abs(y+h//2-b) for a,b in centres),default=distance)
                        score=proximity+abs(distance-3)*0.5+r.random()*2
                    else: score=-distance+r.random()*4
                    candidates.append((score,x,y,lot))
            choice=next((c for c in sorted(candidates,key=lambda c:c[0])
                         if block_ok('landscape',allowed,occupied|c[3],network)),None)
            need(choice is not None, f'organic landscaping: cannot fit lot in {d["name"]}')
            _,x,y,lot=choice; occupied.update(lot)
            self.landscape_lots.append(dict(district=d['name'],tier=tier,rect=[x,y,w,h],
                                            elevation=heights[tier],props=copy.deepcopy(props),count=count))
        landscape_cells=set().union(*(cells(p['rect']) for p in self.landscape_lots))
        def landscape_clearance(c):
            return not landscape_cells or not (assetforge.anchor_halo([c]) & landscape_cells)
        for j, d in enumerate(districts):
            r = self.rng('organic:' + d['name']); pool = self.pool(d)
            count = d.get('count', 3)
            need(type(count) is int and 1 <= count <= 12, 'organic layout: building count must be 1..12')
            need(pool and all(n in self.lib.prefabs and 'building' in self.lib.prefabs[n]['tags'] and self.prefab_door(n)
                              for n in pool), 'organic layout: district requires valid doorway prefabs')
            distinct=d.get('min_distinct_buildings',0)
            need(type(distinct) is int and 0<=distinct<=min(count,len(set(pool))),
                 'organic layout: impossible min_distinct_buildings')
            district_used=set()
            tier,lo,hi,top,bottom=district_bounds(d); network=networks[tier]; walk_area=walk_by[tier]; paths=paths_by[tier]
            for k in range(count):
                candidates = []
                for name in pool:
                    if name in district_used and distinct-len(district_used)>=count-k:
                        continue
                    w, h = self.lib.prefabs[name]['rect'][2:]; dx, dy = self.prefab_door(name)
                    for y in range(max(2,top), min(H-h-1,bottom-h+1)):
                        for x in range(max(2,lo), min(hi-w+1,W-w-1)):
                            rect = {(xx, yy) for xx in range(x, x+w) for yy in range(y, y+h)}
                            if avoid_repeats and any(n==name and ty==y and abs(tx-x)<=w+2
                                                     for n,tx,ty in placed_buildings): continue
                            # Keep a buffer between buildings, but let a lane run right to a door.
                            if not rect <= walk_area or rect & (occupied | network): continue
                            if any((xx+ox, yy+oy) in occupied for xx, yy in rect for ox, oy in ((1,0),(-1,0),(0,1),(0,-1))): continue
                            door = (x+dx,y+dy); arrival = (door[0],door[1]+1)
                            if arrival in rect or arrival not in walk_area or arrival in occupied or not landscape_clearance(arrival): continue
                            if self.district_regions and not (lo<=arrival[0]<hi and top<=arrival[1]<bottom): continue
                            # Different facade depths, avoid repeated donors, stay within easy walking distance.
                            distance = min(abs(arrival[0]-a)+abs(arrival[1]-b) for a,b in network)
                            if clustered:
                                anchors=[(a['x'],a['y']) for a in self.doors if a['district']==d['name']]
                                anchors.extend(tuple(p['access']) for p in self.public_spaces if p['district']==d['name'])
                                proximity=min((abs(arrival[0]-a)+abs(arrival[1]-b) for a,b in anchors),default=distance)
                                score=7*usage[name]+9*fronts[door[1]]+abs(distance-2)+0.75*proximity+r.random()*2
                            else:
                                score = 7*usage[name]+9*fronts[door[1]]+abs(distance-4)+r.random()*4
                            candidates.append((score,name,x,y,rect,door,arrival))
                chosen = None
                for _,name,x,y,rect,door,arrival in sorted(candidates,key=lambda c:c[0]):
                    # Route from this actual doorway to the existing connected network.
                    route=route_to(arrival,network,walk_area,occupied|rect)
                    if route is None or not block_ok("building",walk_area,occupied|rect,network): continue
                    chosen=(name,x,y,rect,door,route); break
                need(chosen is not None, f'organic layout: district {d["name"]} cannot fit building {k+1}/{count}; enlarge or reduce count')
                name,x,y,rect,door,route=chosen
                occupied |= rect; network.update(route); paths.append(route)
                placed_buildings.append((name,x,y))
                usage[name]+=1; fronts[door[1]]+=1; district_used.add(name)
                self.doors.append(dict(district=d['name'],prefab=name,x=door[0],y=door[1],kind=self.kind_of(name)))
                lots_by[tier].append(dict(op='place',prefab=name,at=[x,y],door=len(self.doors)+1,whole_prefab=True))
        # Protect path cells and place residents beside lanes, on their own tier.
        r=self.rng('organic-npcs'); taken=set(); arrivals={(d['x'],d['y']+1) for d in self.doors}|{self.arrival}
        npc_ops={k:[] for k in zones}
        for j,d in enumerate(districts):
            tier,lo,hi,top,bottom=district_bounds(d); network=networks[tier]; walk_area=walk_by[tier]
            fringe={c for c in walk_area-network-occupied if any((c[0]+dx,c[1]+dy) in network for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)))
                    and all(abs(c[0]-a)+abs(c[1]-b)>2 for a,b in arrivals)}
            for k in range(t.get('npcs',2)):
                options=sorted(c for c in fringe if lo<=c[0]<hi and top<=c[1]<bottom and landscape_clearance(c) and all(abs(c[0]-a)+abs(c[1]-b)>2 for a,b in taken))
                if not options: self.notes.append(f'{d["name"]}: insufficient safe NPC anchors'); break
                x,y=r.choice(options); taken.add((x,y)); self.npcs.append(dict(band=d['name'],role=d['kind'],x=x,y=y))
                npc_ops[tier].append(dict(op='clear',rect=[x,y,1,1]))
        self.sections=[]
        if terraced:
            self.sections.append(dict(name='base',ops=[dict(op='fill',terrain=ground)]))
        for tier,rect in zones.items():
            ops=[dict(op='fill',terrain=ground)]+ops_by[tier]
            for path in paths_by[tier]:
                if len(path)>1: ops.append(dict(op='path',terrain=paving,points=[list(c) for c in path],width=1))
            # Reserve the complete public walking rings before any future scatter.
            for space in self.public_spaces:
                if space['tier']==tier:
                    x,y,w,h=space['rect']
                    for rx,ry,rw,rh in [(x,y,w,1),(x,y+h-1,w,1),(x,y+1,1,h-2),(x+w-1,y+1,1,h-2)]:
                        ops.append(dict(op='clear',rect=[rx,ry,rw,rh]))
            ops+=lots_by[tier]+npc_ops[tier]
            if not terraced and not landscaping and t.get('vegetation',0.5)>0:
                ops+=self.scatter_ops((1,1,W-2,H-2),self.rng('organic-vegetation'),t.get('vegetation',0.5),['tree','bush'],5)
            if tier in ('flat','lower'):
                ops.append(dict(op='exit',id=1,rect=[0,mid,1,1]))
            sec=dict(name='neighborhoods' if tier=='flat' else tier,rect=list(rect),ops=ops)
            if heights[tier]: sec['elevation']=heights[tier]; ops.append(self.terrace_op)
            self.sections.append(sec)
        if t.get('layered_boundary'):
            self.sections.append(dict(name='perimeter',ops=[dict(op='layered_boundary',**copy.deepcopy(t['layered_boundary']))]))
        if self.landscape_lots:
            self.sections.append(dict(name='landscaping',ops=[dict(op='furnish_outdoor',rect=p['rect'],
                elevation=p['elevation'],props=p['props'],count=p['count']) for p in self.landscape_lots]))
        if terraced and t.get('vegetation',0.5)>0:
            self.notes.append('Terraced vegetation deferred: use reviewed elevation-aware donors, not legacy scatter.')
        self.organic_review=dict(entry_id=1,edge_exits=[dict(cell=[0,mid],id=1)],
                                 max_aligned_fronts=2,max_open_square=12,min_occupied_share=0.20)
        if 'quality_limits' in t:
            limits=t['quality_limits']
            need(isinstance(limits,dict) and bool(limits) and set(limits)<=
                 {'max_aligned_fronts','max_open_square','min_occupied_share','min_interior_occupied_share'},
                 'quality_limits: invalid settlement thresholds')
            for k,v in limits.items():
                if k.startswith('max_'):
                    need(type(v) is int and 1<=v<=self.organic_review[k], 'quality_limits: '+k+' cannot relax default')
                else:
                    need(type(v) in (int,float) and self.organic_review.get(k,0)<=v<=1,
                         'quality_limits: '+k+' invalid or relaxes default')
                self.organic_review[k]=v
        if connected:
            self.organic_review['connected_blocks']=True
        required_walk={tuple(c) for p in self.public_spaces for c in p['walking_ring']}
        if 'street_network' in t:
            required_walk.update(graph)
        if required_walk:
            self.organic_review['required_walk_cells']=[list(c) for c in sorted(required_walk)]
        return self

    def build(self):
        mode = self.t.get('layout', 'bands')
        need(mode in ('bands', 'organic','organic_terrace'), 'town layout must be bands, organic or organic_terrace')
        if mode in ('organic','organic_terrace'):
            return self.organic(terraced=mode=='organic_terrace')
        need('quality_limits' not in self.t, 'quality_limits require organic layout')
        need('avoid_adjacent_repeats' not in self.t, 'avoid_adjacent_repeats requires organic layout')
        need(not any('region' in d for d in self.t['districts']), 'district regions require organic layout')
        need('street_network' not in self.t, 'street_network requires flat organic layout')
        need(not self.t.get('layered_boundary'), 'layered_boundary requires flat organic layout')
        need(not self.t.get('landscaping'), 'landscaping lots require organic layout')
        need(not self.t.get('clustered'), 'clustered layout requires organic layout')
        need(not self.t.get('connected_blocks'), 'connected_blocks requires flat organic layout')
        need(not any(d.get('min_distinct_buildings') for d in self.t['districts']), 'min_distinct_buildings requires organic layout')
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
            if not 0 <= y < self.H:  # no harbor boardwalk in an inland town
                continue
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
        if hasattr(self, 'organic_review'):
            spec['settlement_review'] = self.organic_review
            spec['generator']['layout'] = t.get('layout','organic')
            if t.get('clustered'): spec['generator']['clustered']=True
            if t.get('avoid_adjacent_repeats'): spec['generator']['avoid_adjacent_repeats']=True
            if 'street_network' in t: spec['generator']['street_network']=copy.deepcopy(t['street_network'])
            if self.district_regions:
                spec['generator']['district_regions']=copy.deepcopy(self.district_regions)
                spec['generator']['district_assignments']={d['name']:dict(
                    doors=[i+2 for i,a in enumerate(self.doors) if a['district']==d['name']],
                    actors=[i for i,a in enumerate(self.npcs) if a['band']==d['name']]) for d in t['districts']}
            if t.get('connected_blocks'):
                spec['generator']['block_rejections']=dict(self.block_rejections)
            if any('min_distinct_buildings' in d for d in t['districts']):
                spec['generator']['district_building_diversity']={d['name']: {
                    'minimum':d['min_distinct_buildings'],
                    'door_ids':[k+2 for k,a in enumerate(self.doors) if a['district']==d['name']],
                    'donors':sorted({a['prefab'] for a in self.doors if a['district']==d['name']})}
                    for d in t['districts'] if 'min_distinct_buildings' in d}
            if self.landscape_lots:
                spec['generator']['landscape_lots'] = self.landscape_lots
            if self.public_spaces:
                spec['generator']['public_spaces'] = self.public_spaces
                spec['targets'] = [dict(kind='public_space', x=p['access'][0], y=p['access'][1]) for p in self.public_spaces]
            if 'terrain_review' in t:
                spec['terrain_review'] = copy.deepcopy(t['terrain_review'])
            spec['generator']['notes'] = self.notes
        if self.lib.tilesets > 1:
            spec['composite'] = True
        if 'resource_budget' in t:
            need(spec.get('composite') is True, 'resource_budget requires composite map')
            mapfab.validate_resource_budget(t['resource_budget'])
            spec['resource_budget']=copy.deepcopy(t['resource_budget'])
        if self.locked:
            spec['locked'] = [list(r) for r in self.locked]
        if 'palette_strategy' in t:
            need(t['palette_strategy']=='tile_exact' and spec.get('composite') is True and not self.locked
                 and spec.get('resource_budget',{}).get('max_channel_error')==0,
                 'palette_strategy requires unlocked zero-error composite tile_exact')
            spec['palette_strategy']=t['palette_strategy']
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


def plan_candidates(town, seeds):
    """Try an explicit, bounded ordered seed list without weakening constraints.

    This is planning only: a successful plan must still be built and reviewed.
    Input/asset/contract errors are not recoverable seed-fit failures.
    """
    need(town.get('layout') in ('organic','organic_terrace'), 'seed candidates require organic layout')
    need(isinstance(seeds,(list,tuple)) and 1<=len(seeds)<=16 and
         all(type(s) is int for s in seeds) and len(set(seeds))==len(seeds),
         'seed candidates require 1..16 distinct integers')
    attempts=[]
    for seed in seeds:
        try:
            p=Plan(town,seed).build()
        except mapfab.FabError as e:
            if 'cannot fit' not in str(e) or not str(e).startswith('organic '):
                raise
            attempts.append(dict(seed=seed,status='rejected',reason=str(e)))
        else:
            attempts.append(dict(seed=seed,status='planned'))
            return p,attempts
    raise mapfab.FabError('no seed fits: '+json.dumps(attempts))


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
    need('architecture' not in dun, 'detached Dunforge architecture cannot be combined into an installable plan')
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
    v.add_argument('--try-seeds', nargs='+', type=int, help='ordered diagnostic seed candidates (max 16; first feasible plan)')
    tr = sub.add_parser('tour'); tr.add_argument('gen'); tr.add_argument('--town', required=True); tr.add_argument('--dungeon', required=True)
    tr.add_argument('--prefix', default='Northroad'); tr.add_argument('--out', required=True)
    organic = sub.add_parser('settlement', help='land-first detached candidate; never modifies game files')
    organic.add_argument('spec', type=Path)
    organic.add_argument('--out', type=Path, required=True)
    organic.add_argument('--seed', type=int)
    organic.add_argument('--best', type=int, default=0)
    organic.add_argument('--map', action='store_true')
    c = sub.add_parser('combine'); c.add_argument('town'); c.add_argument('dungeon'); c.add_argument('--out', required=True)
    c.add_argument('--id', default='forge_demo')
    a = ap.parse_args(argv)
    if a.cmd == 'settlement':
        import settlement
        args = [str(a.spec), '--out', str(a.out), '--best', str(a.best)]
        if a.seed is not None:
            args.extend(['--seed', str(a.seed)])
        if a.map:
            args.append('--map')
        return settlement.main(args)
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
            need(a.try_seeds is None or a.seed is None, '--seed and --try-seeds are mutually exclusive')
            p, attempts = plan_candidates(town,a.try_seeds) if a.try_seeds is not None else (Plan(town,a.seed).build(),None)
            ext = p.exterior_spec()
            b = mapfab.Builder(ext); b.build(); mapfab.render(b, path=a.png, sections=True, scale=a.scale)
            r = dict(town=town['id'], png=a.png, doors=len(p.doors), warnings=b.warnings,
                     composite=mapfab.composite_budget(b))
            if attempts is not None: r.update(seed=p.seed,attempts=attempts,note='Planning only; independent QA/native review required')
    except mapfab.FabError as e:
        print(json.dumps(dict(error=str(e)))); return 2
    print(json.dumps(r, indent=1))
    return 0


if __name__ == '__main__':
    sys.exit(main())
