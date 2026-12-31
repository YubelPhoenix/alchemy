"""sim - native-terrain movement model + cell reachability (STATIC evidence only).
Uses terrain.movement_probe (pinned player_control.c five-probe rule). No actor/NPC/event/jump simulation;
dynamic obstacles come from an explicit config list. Disagreement with mGBA traversal => the emulator wins."""
import re, json
from pathlib import Path
import core
Q = 65536
SIN16 = (0, 25080, 46341, 60547, 65536, 60547, 46341, 25080, 0, -25080, -46341, -60547, -65536, -60547, -46341, -25080)
CARD = {'E': (0, 1, 0), 'S': (4, 0, 1), 'W': (8, -1, 0), 'N': (12, 0, -1)}   # name: (heading, dgx, dgz)

def ground_at(m, x, z, layer=0, ground=0):
    return m.terrain.ground_height(m.d, m.lookup, layer, x, z, ground)

def probe(m, xq, zq, ground, heading, layer=0):
    return m.terrain.movement_probe(m.d, m.lookup, layer, xq, zq, ground, heading)

def walk(m, x, z, heading, pixels, step=2, layer=0, ground=None):
    """Walk from actor pixel (x,z) along heading for `pixels`; returns dict(final=(x,z), moved, results[], blocked_at)"""
    xq, zq = x * Q, z * Q
    g = ground_at(m, x, z, layer) if ground is None else ground
    res = []; moved = 0
    while moved < pixels:
        r = probe(m, xq, zq, g, heading, layer); res.append(r['result'])
        if r['result'] not in ('clear', 'slide'): return dict(final=(xq // Q, zq // Q), moved=moved, results=res, blocked_at=(xq // Q, zq // Q), result=r['result'])
        h = r['selectedHeading']; xq += step * SIN16[(h + 4) % 16]; zq += step * SIN16[h]; moved += step
        g = ground_at(m, xq // Q, zq // Q, layer, g)
    return dict(final=(xq // Q, zq // Q), moved=moved, results=res, blocked_at=None, result='ok')

MB_CLIMB = 253


def edge(m, gx, gz, d, strict=True, layer=0):
    """Can the actor walk from the centre of cell (gx,gz) one cell in cardinal direction d? strict: every step 'clear' (no slide).
    Ladders: two climb cells (MB_CLIMB) one above the other connect their heights north-south, as the engine's climb
    controller does (map_020's ladders); this is the only climbing modelled, and it is static evidence."""
    h, dx, dz = CARD[d]; x, z = gx * 16 + 8, gz * 16 + 8
    if d in ('N', 'S'):
        a, b = m.cell(gx, gz), m.cell(gx + dx, gz + dz)
        if a and b and a['behavior'] == MB_CLIMB and b['behavior'] == MB_CLIMB:
            return True
    w = walk(m, x, z, h, 16, step=2, layer=layer)
    if w['blocked_at'] is not None: return False
    if strict and any(r != 'clear' for r in w['results']): return False
    return m.actor_cell(*w['final'], layer) == (gx + dx, gz + dz)

def reach(m, starts, dynamic_blocked=(), strict=True, layer=0):
    """BFS over cells from start cells; returns (reached set, parent map)"""
    seen = set(starts); par = {s: None for s in starts}; q = list(starts); blocked = set(map(tuple, dynamic_blocked))
    while q:
        gx, gz = q.pop(0)
        for d, (_, dx, dz) in CARD.items():
            n = (gx + dx, gz + dz)
            if n in seen or n in blocked or not m.in_bounds(*n): continue
            if edge(m, gx, gz, d, strict, layer): seen.add(n); par[n] = (gx, gz); q.append(n)
    return seen, par

# -------- scene table helpers --------
def parse_entrances(root, path, array):
    t = Path(root, path).read_text(encoding='utf-8', errors='replace')
    mm = re.search(r'struct\s+SceneEntrance\s+' + re.escape(array) + r'\[\]\s*=\s*\{(.*?)\n\};', t, re.S)
    if not mm: raise SystemExit(f'entrance array {array} not found in {path}')
    out = []
    for r in re.finditer(r'\{\s*(\w+),\s*(\w+),\s*(-?\d+),\s*(-?\d+),\s*(-?\d+),', mm[1]):
        if r[1] != 'SCENE_TABLE_END': out.append(dict(name=r[1], pixel=[int(r[3]), int(r[5])], kind='entrance'))
    return out

def parse_actors(root, path, array):
    """NPC templates (+ scripted SC_MOVE waypoints) from an actor table .inc. Returns [{name,pixel,route,waypoints}]"""
    t = Path(root, path).read_text(encoding='utf-8', errors='replace')
    mm = re.search(r'struct\s+ActorTemplate\s+' + re.escape(array) + r'\[\]\s*=\s*\{(.*?)\n\};', t, re.S)
    if not mm: raise SystemExit(f'actor array {array} not found in {path}')
    # Resolve numeric sign coordinates from the same scene's services.
    # Unknown expressions still trigger the row-count check below.
    constants = Path(root, path).with_name('alderwatch_services.inc')
    body = mm[1]
    if Path(path).name == 'alderwatch_actor_tables.inc' and constants.exists():
        for key, value in re.findall(r'^#define (ALDERWATCH_SIGN_[XZ])\s+(-?\d+)\s*$', constants.read_text(), re.M):
            body = body.replace('PIXELS(' + key + ')', 'PIXELS(' + value + ')')
    out = []
    # Elevation may be a raw integer or PIXELS(n); never drop a template row
    # because its Y coordinate is expressed in fixed-point pixel units.
    elevation = r'(?:-?\d+|PIXELS\(-?\d+\))'
    for r in re.finditer(r'\{\s*(SPRITE_\w+),\s*(\w+(?:\(\w+\))?),\s*(?:ALDERWATCH_SCRIPT\((\w+)\)|\w+),\s*PIXELS\((-?\d+)\),\s*' + elevation + r',\s*PIXELS\((-?\d+)\)[^}]*\}\s*,?\s*(?:/\*\s*([\w ]+?)\s*\*/)?', body):
        wp = []
        if r[3]:
            rt = re.search(r'static\s+s32\s+' + re.escape(r[3]) + r'\[\]\s*=\s*\{(.*?)\n\};', t, re.S)
            if not rt:
                raise ValueError(f'actor route {r[3]} not found in {path}')
            wp = [(int(a), int(b)) for a, b in re.findall(r'SC_MOVE\(PIXELS\((-?\d+)\),\s*' + elevation + r',\s*PIXELS\((-?\d+)\)\)', rt[1])]
            if len(wp) != len(re.findall(r'\bSC_MOVE\s*\(', rt[1])):
                raise ValueError(f'unparsed movement waypoint in {r[3]}')
        out.append(dict(name=(r[6] or r[1]).strip(), sprite=r[1], condition=r[2], pixel=[int(r[4]), int(r[5])], route=r[3], waypoints=wp, kind='npc'))
    expected = len(re.findall(r'\{\s*SPRITE_\w+,', mm[1]))
    if len(out) != expected:
        raise ValueError(f'{array}: parsed {len(out)} of {expected} actor rows in {path}')
    return out

def run(m, cfg, root):
    """cfg: {start:{pixel|entrance}, entrances:{file,array}, targets:[{name,pixel,kind,required}], dynamic_blocked:[[gx,gz]], intended_regions:[...]}"""
    targets = list(cfg.get('targets', []))
    if cfg.get('entrances'): targets += parse_entrances(root, cfg['entrances']['file'], cfg['entrances']['array'])
    actors = parse_actors(root, cfg['actors']['file'], cfg['actors']['array']) if cfg.get('actors') else []
    targets += [dict(name='npc:' + a['name'], pixel=a['pixel'], kind='npc', required=True) for a in actors]
    st = cfg['start']; spx = st['pixel'] if 'pixel' in st else next(t['pixel'] for t in targets if t['name'] == st['entrance'])
    s0 = m.actor_cell(*spx)
    strict = cfg.get('strict', True)
    seen, par = reach(m, [s0], cfg.get('dynamic_blocked', []), strict)
    rpt = dict(map=m.label, start=dict(pixel=spx, cell=s0), strict=strict, reachable_cells=len(seen), targets=[], findings=[])
    for t in targets:
        c = m.actor_cell(*t['pixel']); ok = c in seen
        near = None
        if not ok and c:                     # interaction positions (doors/NPCs) may be one cell off: accept a reached 4-neighbour cell
            near = [(c[0] + dx, c[1] + dz) for _, dx, dz in CARD.values() if (c[0] + dx, c[1] + dz) in seen]
        rpt['targets'].append(dict(name=t['name'], kind=t.get('kind', ''), pixel=t['pixel'], cell=c, reachable=ok, adjacent_reached=bool(near)))
        if not ok and not near and t.get('required', True):
            rpt['findings'].append(dict(kind='R1_target_unreachable', cls='confirmed-static', target=t['name'], cell=c, why=f"{t['name']} at {t['pixel']} cell {c} is not reachable from start under the native terrain model"))
    for a in actors:           # scripted movement: every waypoint must be on non-blocked ground connected to the start region
        for wp in a['waypoints']:
            c = m.actor_cell(*wp)
            if c is None or m.kind(m.cell(*c)) == 'blocked': rpt['findings'].append(dict(kind='R4_route_waypoint_in_blocked_cell', cls='probable', actor=a['name'], waypoint=wp, cell=c, why=f"{a['name']} route {a['route']} waypoint {wp} lies in a blocked/outside cell"))
            elif c not in seen: rpt['findings'].append(dict(kind='R4_route_waypoint_unreachable', cls='probable', actor=a['name'], waypoint=wp, cell=c, why=f"{a['name']} route {a['route']} waypoint {wp} cell {c} is not reachable by the player region (check actor-only ground)"))
    # event cells (exits/doors/signs) reachable?
    ev = {}
    for gz in range(m.gz0, m.gz1):
        for gx in range(m.gx0, m.gx1):
            b = m.cell(gx, gz)['behavior']
            if 1 <= b <= 239: ev.setdefault(b, []).append((gx, gz))
    for b, cs in sorted(ev.items()):
        ok = any(c in seen or any((c[0] + dx, c[1] + dz) in seen for _, dx, dz in CARD.values()) for c in cs)
        rpt.setdefault('event_ids', []).append(dict(id=b, cells=cs, reachable=ok))
        if not ok: rpt['findings'].append(dict(kind='R2_event_cell_unreachable', cls='probable', event=b, cells=cs, why=f'scene event id {b} cells {cs} cannot be reached or touched'))
    # unreachable open cells (areas) -> components
    walk_cells = {(x, z) for z in range(m.gz0, m.gz1) for x in range(m.gx0, m.gx1) if m.kind(m.cell(x, z)) in ('walkable', 'event', 'elevation')}
    rest = walk_cells - seen; comps = []
    while rest:
        a = rest.pop(); comp = [a]; stk = [a]
        while stk:
            x, z = stk.pop()
            for _, dx, dz in CARD.values():
                n = (x + dx, z + dz)
                if n in rest: rest.discard(n); comp.append(n); stk.append(n)
        comps.append(sorted(comp))
    intended = [set(map(tuple, r['cells'])) for r in cfg.get('intended_unreachable', [])]
    for comp in sorted(comps, key=len, reverse=True):
        if any(set(comp) <= i for i in intended): continue
        if len(comp) >= cfg.get('min_area_cells', 2):
            rpt['findings'].append(dict(kind='R3_unreachable_open_area', cls='heuristic', cells=len(comp), first=comp[0], bbox=[min(c[0] for c in comp), min(c[1] for c in comp), max(c[0] for c in comp), max(c[1] for c in comp)],
                                        why=f'{len(comp)} open cell(s) not reachable from start; confirm intended (decor/behind fence) or repair'))
    rpt['_seen'] = seen
    return rpt
