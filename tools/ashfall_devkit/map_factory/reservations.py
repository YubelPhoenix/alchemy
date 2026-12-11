#!/usr/bin/env python3
"""Grid cells a Forge map's events and puzzles address absolutely.

The map editor's legacy relocation planner (GPT, Round 113) moves layer windows
and grows maps east/south. A Forge map keeps state inside its own windows:
  stash      collision kept for a Psynergy copy (mapfab `stash`, quest attrs_from)
  keep       an open picture kept for a copy (Dunforge hidden `keep_at`, open_from)
  target     cells an event copies onto (reveal/force/growth/frost cells, gates)
  spot       a cell an event names (plates, guardian, chest, topple landing)
  trigger    a trigger or search-spot cell (exits, doors, events)
Each entry gives map-cell [x, y, w, h] and the same rect in all three grid windows
(Forge layout: ground at 0,0; layer 1 at W,0; layer 2 at 0,H), so it can be passed
to `legacy_relocation.plan(reserved=...)`. Those cells lie inside active windows, so
the planner rejects them for manual review: a Forge map is grown by rebuilding its
spec at the new size, never by relocating its windows.
"""
import argparse
import json
from pathlib import Path


def _rect(v):
    v = list(v)
    return v if len(v) == 4 else v[:2] + [1, 1]


def from_builder(b):
    """Reservations from a built mapfab Builder (stashes, Dunforge spots, triggers)."""
    out = [dict(kind='stash', rect=list(r), source=f'stash@{r[0]},{r[1]}') for r in getattr(b, 'stashes', [])]
    spots = getattr(b, 'spots', {}) or {}
    for name, v in spots.items():
        if name.endswith('_open_from'):
            w, h = _rect(spots[name[:-len('_open_from')] + '_cells'])[2:]
            out.append(dict(kind='keep', rect=list(v)[:2] + [w, h], source=name))
        elif name.endswith('_cells'):
            out.append(dict(kind='target', rect=_rect(v), source=name))
        else:
            out.append(dict(kind='spot', rect=_rect(v), source=name))
    from mapfab import trigger_cells
    for beh, cells in trigger_cells(b).items():
        out += [dict(kind='trigger', rect=[x, y, 1, 1], source=f'behavior {beh}') for x, y in cells]
    return out


PUZZLE_FIELDS = (('cells', 'target'), ('gate', 'target'), ('open_from', 'keep'), ('attrs_from', 'stash'),
                 ('target', 'spot'), ('land', 'spot'))


def from_quest(cfg, scene=None):
    """Reservations from a quest_gen config's puzzles (optionally one scene's)."""
    out = []
    for key, p in cfg.get('puzzles', {}).items():
        if scene and p.get('scene') != scene:
            continue
        size = _rect(p.get('cells') or p.get('gate') or [0, 0, 1, 1])[2:]
        for field, kind in PUZZLE_FIELDS:
            if field in p:
                v = list(p[field])
                rect = v if len(v) == 4 else v + (size if kind in ('keep', 'stash') else [1, 1])
                out.append(dict(kind=kind, rect=rect, source=f'puzzle {key}.{field}', scene=p.get('scene')))
    return out


def with_grid(res, W, H):
    """Add each rect's grid-window rects (ground, layer 1, layer 2)."""
    for r in res:
        x, y, w, h = r['rect']
        if x < 0 or y < 0 or x + w > W or y + h > H:
            r['outside_map'] = True     # a Forge map should never need this: flag for review
        r['grid'] = [[x, y, w, h], [x + W, y, w, h], [x, y + H, w, h]]
    return res


def planner_cells(res):
    """Sorted unique [x, y] grid cells, the planner's `reserved` argument."""
    cells = {(x + i, y + j) for r in res for gx in r['grid'] for x, y, w, h in [gx]
             for j in range(h) for i in range(w)}
    return [list(c) for c in sorted(cells)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec', help='mapfab spec (built here, nothing written)')
    ap.add_argument('--quest', help='quest_gen config whose puzzles use this map')
    ap.add_argument('--scene', help='only puzzles of this scene')
    ap.add_argument('--planner', action='store_true', help='print only the planner cell list')
    a = ap.parse_args(argv)
    from mapfab import Builder, load_spec
    spec = load_spec(a.spec)
    b = Builder(spec)
    b.build()
    res = from_builder(b)
    if a.quest:
        res += from_quest(json.loads(Path(a.quest).read_text()), a.scene)
    W, H = spec['size']
    with_grid(res, W, H)
    print(json.dumps(planner_cells(res) if a.planner else
                     dict(spec=spec['id'], size=[W, H], reservations=res, planner_cells=len(planner_cells(res))),
                     indent=1))


if __name__ == '__main__':
    main()
