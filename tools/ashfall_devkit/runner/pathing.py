"""Collision-aware routes for the runner's walk_to: breadth-first search over the native map's cells with the
collision model in tools/qa/collision (sim.edge: wall behavior, shapes and step heights), then the corner cells of
that route as waypoints for the ordinary straight-line walker. Static map collision only: NPCs that stand in the way
are not known from the map: pass their positions as `avoid`."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
_MAPS = {}

def _modules():
    p = str(ROOT / 'tools/qa/collision')
    if p not in sys.path: sys.path.insert(0, p)
    import core, sim
    return core, sim

def load(label):
    """A map by its row label or by its folder under games/tbs/src/map (labels need not match folders)."""
    core, _ = _modules()
    if label not in _MAPS:
        try: _MAPS[label] = core.Map(str(ROOT), label)
        except SystemExit:
            sys.path.insert(0, str(ROOT / 'tools/qa/map_graphics')); import viewer
            P = viewer.Project(str(ROOT)); folder = label.rstrip('/')
            hits = [r[0] for r in P.rows if r[0] in P.headers and Path(P.headers[r[0]][0]).parent.name == Path(folder).name]
            if not hits: raise ValueError(f'no map row for {label!r} (neither a label nor a map folder)')
            _MAPS[label] = core.Map(str(ROOT), hits[0])
    return _MAPS[label]

def cell_pixel(m, cell, layer=0):
    """Centre pixel of a layer cell (inverse of terrain.cell_index)."""
    ox, oy = m.d['layers'][layer][:2]
    return (cell[0] - ox // 2) * 16 + 8, (cell[1] - oy // 2) * 16 + 8

def route(label, start_px, goal_px, layer=0, avoid=(), avoid_behaviors=()):
    """Waypoints in pixels from start to goal (goal last), or raise ValueError when the map has no route.
    `avoid`: pixel positions of things standing on the map (NPCs), whose cells the route must not cross.
    `avoid_behaviors`: cell behaviors the route must not cross (a scene's exits and doors), except at the goal."""
    _, sim = _modules(); m = load(label)
    a = m.actor_cell(int(start_px[0]), int(start_px[1]), layer); b = m.actor_cell(int(goal_px[0]), int(goal_px[1]), layer)
    if a is None or b is None: raise ValueError(f'{label}: position outside the map ({start_px} -> {goal_px})')
    blocked = {m.actor_cell(int(x), int(z), layer) for x, z in avoid} - {a, b, None}
    if avoid_behaviors:
        want = set(avoid_behaviors)
        blocked |= {(gx, gz) for gx in range(m.gx0, m.gx1) for gz in range(m.gz0, m.gz1)
                    if (c := m.cell(gx, gz)) is not None and c['behavior'] in want} - {a, b}
    seen, par = sim.reach(m, [a], dynamic_blocked=blocked, layer=layer)
    if b not in seen: raise ValueError(f'{label}: no route from cell {a} to cell {b} in the collision model')
    path = [b]
    while par[path[-1]] is not None: path.append(par[path[-1]])
    path.reverse()
    # Corners only: a waypoint wherever the direction changes.
    pts = [path[i] for i in range(1, len(path) - 1)
           if (path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]) != (path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1])]
    return [cell_pixel(m, c, layer) for c in pts] + [tuple(goal_px)], len(path)
