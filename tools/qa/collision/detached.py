#!/usr/bin/env python3
"""Validate detached editor grids; deliberately not an engine collision model.

Checks ground behavior/mask consistency, connected open areas, all declared
approaches, and diagonal routes with conservative corner clearance. Reports
edge openings and tight diagonals for native registration review, never edits.
"""
import argparse
import collections
import json
from pathlib import Path

CARD = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIAG = ((1, 1), (1, -1), (-1, 1), (-1, -1))


def audit(data, entrance):
    width, height = data['width'], data['height']
    if not (0 < width <= 64 and 0 < height <= 64):
        raise ValueError('invalid detached dimensions')
    if data.get('status') != 'detached':
        raise ValueError('detached-only audit; use native terrain tools otherwise')
    domain = {(x, y) for y in range(height) for x in range(width)}
    blocked = set(map(tuple, data['blocked']))
    errors = []
    if blocked - domain:
        errors.append('blocked mask outside map')
    if len(data['grid']) != 128 * 128 or data['header'][2:4] != [width*2, height*2]:
        raise ValueError('invalid packed grid or header dimensions')
    for layer in data['layers']:
        ox, oy = layer[0]//2, layer[1]//2
        if ox < 0 or oy < 0 or ox+width > 128 or oy+height > 128:
            raise ValueError('layer outside packed grid')
    ground = data['layers'][0]
    discrepancies = []
    for x, y in sorted(domain):
        cell = data['grid'][(y+ground[1]//2)*128+x+ground[0]//2]
        if cell[1] != (255 if (x,y) in blocked else 0):
            discrepancies.append([x,y])
    if discrepancies:
        errors.append('ground behavior disagrees with design mask')
    open_cells = domain - blocked
    objectives = {k:tuple(v) for k,v in data['objectives'].items()}
    if entrance not in objectives or objectives[entrance] not in open_cells:
        raise ValueError('invalid entrance objective')
    start = objectives[entrance]
    def neighbors(c, diagonal=False):
        x,y = c
        for dx,dy in CARD + (DIAG if diagonal else ()):
            n = (x+dx,y+dy)
            if n not in open_cells: continue
            if dx and dy and not {(x+dx,y),(x,y+dy)} <= open_cells: continue
            yield n
    def flood(diagonal=False):
        reached={start}; queue=collections.deque([start])
        while queue:
            for n in neighbors(queue.popleft(),diagonal):
                if n not in reached: reached.add(n);queue.append(n)
        return reached
    cardinal=flood(); diagonal=flood(True)
    unreachable = sorted(open_cells-cardinal)
    inaccessible = sorted(k for k,v in objectives.items() if v not in cardinal)
    if unreachable: errors.append('disconnected open cells')
    if inaccessible: errors.append('unreachable objective(s)')
    # Candidates are not confirmed defects: native engine actor footprint,
    # shapes, elevation, dynamic blockers and exit registration are absent.
    tight=[]; safe=0
    for x,y in sorted(open_cells):
        for dx,dy in ((1,1),(1,-1)):
            if (x+dx,y+dy) not in open_cells: continue
            if {(x+dx,y),(x,y+dy)} <= open_cells: safe+=1
            else: tight.append([[x,y],[x+dx,y+dy]])
    edges=sorted([x,y] for x,y in open_cells if x in (0,width-1) or y in (0,height-1))
    return dict(status='failed' if errors else 'design-pass', evidence='detached host mask; NOT native collision',
                errors=errors, walkable=len(open_cells), cardinal_reachable=len(cardinal),
                conservative_diagonal_reachable=len(diagonal), safe_diagonal_pairs=safe,
                tight_diagonal_candidates=tight, unreachable_cells=unreachable,
                unreachable_objectives=inaccessible, mask_disagreements=discrepancies,
                edge_openings_for_exit_review=edges, objectives=data['objectives'])


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('grid',type=Path);p.add_argument('--entrance',required=True);p.add_argument('--json',type=Path)
    a=p.parse_args(); r=audit(json.loads(a.grid.read_text()),a.entrance)
    if a.json:a.json.write_text(json.dumps(r,indent=2)+'\n')
    print(json.dumps({k:v for k,v in r.items() if k not in ('tight_diagonal_candidates','edge_openings_for_exit_review','objectives')}))
    return r['status']=='failed'

if __name__=='__main__':raise SystemExit(main())
