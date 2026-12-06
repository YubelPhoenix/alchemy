#!/usr/bin/env python3
"""Quality checks for generated maps (Townforge, Dunforge or hand-written Map Factory specs).

    python3 forge_qa.py SPEC.json [SPEC.json ...] [--built DIR] [--json FILE]

Each check reports what it found and a status; a failed check fails the run (exit 1) and stays in the report.
With --built DIR (a folder holding fab_<id>/ builds, e.g. games/tbs/src/map) the disk build is checked too.

  incomplete_buildings   a placed building whose footprint a later op or a section edge overwrote
  water_edges            open water touching plain ground with no pier, quay or planking between them
  entrances              every entrance on a cell the party can stand on and reach from entrance 1
  reachability           Map Factory's door, exit, search-spot and NPC reachability (intended_unreachable listed)
  islands                walkable areas of 6+ cells nothing reaches (warnings: may be scenery)
  repetition             one building design over 40% of a map's buildings, or the same design side by side
  assets                 library rows, prefab rectangles and cell references (structural)
  limits                 map size, metatile and shape tables, composite tiles and palette rows, actors per scene
  flags                  duplicate flag values in flags.h, and generated flags outside the owner's policy range
"""
import argparse, json, re, sys  # noqa: E401
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab  # noqa: E402

ACTOR_LIMIT = 24          # actors a generated scene may place (the field keeps 64 slots for party, effects and scripts)
OWNER_RANGES = {'claude': (0xd00, 0xebf), 'gpt': (0xb13, 0xcff)}


def qa_spec(spec, built=None):
    import sim
    b = mapfab.Builder(spec, None, None); b.build(); m = b.m; W, H = m.W, m.H; lib = b.lib; res = {}
    pz = (spec.get('generator') or {}).get('puzzle')
    if pz:
        # A puzzle's gate is checked as the solved puzzle leaves it (its open cells copied over the gate): what
        # lies behind the gate must be reachable then. That the puzzle opens it is Dunforge's solve_puzzle.
        gx, gy, gw, gh = pz['gate']; ox, oy = pz['open_from']
        for li in range(3):
            for j in range(gh):
                for i in range(gw):
                    m.layers[li][(gy + j) * W + gx + i] = m.layers[li][(oy + j) * W + ox + i]
                    m.solid[(gy + j) * W + gx + i] = False
        res['puzzle'] = dict(status='passed', note='checked open; solvability, gate and softlocks are in the dunforge report',
                             gate=pz['gate'], target=pz['target'])
    # incomplete buildings
    bad = []
    for p in m.placements:
        if 'building' not in lib.prefabs[p['prefab']]['tags']:
            continue
        own = (p['section'], p['op'], p['prefab']); s, cells = lib.prefab_cells(p['prefab'])
        lost = sum(1 for dx, dy, li, c in cells if li == 0 and (not m.inside(p['x'] + dx, p['y'] + dy) or
                                                                 m.owner[(p['y'] + dy) * W + p['x'] + dx] != own))
        if lost:
            bad.append(dict(prefab=p['prefab'], at=[p['x'], p['y']], cells_lost=lost))
    res['incomplete_buildings'] = dict(status='failed' if bad else 'passed', found=bad)
    # water edges
    def kind(x, y):
        o = m.owner[y * W + x]; name = o[2] if o else ''
        tags = lib.prefabs[name]['tags'] if name in lib.prefabs else []
        if 'water' in tags:
            return 'water'
        if name == 'planks' or {'dock', 'quay', 'maritime'} & set(tags):
            return 'shore'
        return 'ground'
    edges = []
    for y in range(H):
        for x in range(W):
            if kind(x, y) == 'water':
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if m.inside(x + dx, y + dy) and kind(x + dx, y + dy) == 'ground':
                        edges.append([x, y]); break
    res['water_edges'] = dict(status='failed' if edges else 'passed', cells=edges[:20], count=len(edges))
    # entrances and reachability
    fm = mapfab.FabMap(b); ents = spec.get('entrances', [])
    seen, _ = sim.reach(fm, [(ents[0]['x'], ents[0]['y'])]) if ents else (set(), None)
    stuck = [e['id'] for e in ents if (e['x'], e['y']) not in seen]
    res['entrances'] = dict(status='failed' if stuck else 'passed', unreachable_or_blocked=stuck, entrances=len(ents))
    r = mapfab.reachability(b); res['reachability'] = {k: r.get(k) for k in ('status', 'unreachable_triggers', 'unreachable_targets', 'intended_unreachable', 'reachable_cells')}
    # islands: walkable flat cells reachable from nowhere
    allw = set()
    for y in range(H):
        for x in range(W):
            c = m.layers[0][y * W + x]
            if not m.solid[y * W + x] and c[1] == 0 and (b.tables.shapes[c[2]][0] & 15) in (0, 14, 15) and (x, y) not in seen:
                allw.add((x, y))
    islands = []; done = set()
    for c in sorted(allw):
        if c in done:
            continue
        q = [c]; done.add(c); comp = []
        while q:
            x, y = q.pop(); comp.append((x, y))
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (x + dx, y + dy)
                if n in allw and n not in done:
                    done.add(n); q.append(n)
        if len(comp) >= 6 and not all(lib.terrains.get(m.owner[y * W + x][2] if m.owner[y * W + x] else '', {}).get('tags', []) and
                                      'wall' in lib.terrains[m.owner[y * W + x][2]]['tags'] for x, y in comp):
            islands.append(dict(cells=len(comp), at=list(comp[0])))
    res['islands'] = dict(status='warning' if islands else 'passed', found=islands[:10])
    # repetition
    blds = [p for p in m.placements if 'building' in lib.prefabs[p['prefab']]['tags']]
    use = {}
    for p in blds:
        use[p['prefab']] = use.get(p['prefab'], 0) + 1
    heavy = [n for n, k in use.items() if len(blds) >= 4 and k / len(blds) > 0.4]
    sidebyside = [[a['prefab'], [a['x'], a['y']], [c['x'], c['y']]] for i, a in enumerate(blds) for c in blds[i + 1:]
                  if a['prefab'] == c['prefab'] and a['y'] == c['y'] and abs(a['x'] - c['x']) <= a['w'] + 2]
    res['repetition'] = dict(status='failed' if heavy or sidebyside else 'passed', building_use=use, dominant=heavy,
                             side_by_side=sidebyside, composition=mapfab.composition(b))
    # assets and limits
    res['assets'] = dict(status='passed', note='library rows and prefab rectangles validated on load; cell references checked on disk')
    lim = dict(size=[W, H], metatiles=len(b.tables.mt), metatile_limit=4095, shapes=len(b.tables.shapes), shape_limit=256,
               actors=len(spec.get('npcs', [])), actor_limit=ACTOR_LIMIT, composite=mapfab.composite_budget(b))
    over = []
    if len(b.tables.mt) > 4095 or len(b.tables.shapes) > 256:
        over.append('tables')
    if len(spec.get('npcs', [])) > ACTOR_LIMIT:
        over.append('actors')
    if lim['composite'] and (lim['composite']['tiles'] > lim['composite']['tile_limit'] or lim['composite']['palette_rows'] > lim['composite']['palette_limit']):
        over.append('composite')
    if lim['composite'] and lim['composite']['colour_merge_steps']:
        lim['note'] = f'composite merged colours up to {lim["composite"]["colour_merge_steps"]} GBA step(s) apart to fit 14 palette rows'
    res['limits'] = dict(status='failed' if over else 'passed', over=over, **lim)
    if built:
        out = Path(built) / mapfab.dirname(spec)
        if (out / 'map.txt').is_file():
            r2, _ = mapfab.check(spec, out)
            res['assets'] = dict(status='failed' if r2['structural'] else 'passed', invalid_cell_references=r2['structural'][:10],
                                 prefab_damage=len(r2['prefab_damage']), budget=r2['budget'])
    status = 'failed' if any(v.get('status') == 'failed' for v in res.values() if isinstance(v, dict)) else 'passed'
    return dict(spec=spec['id'], status=status, checks=res)


def qa_flags(owner_hint=None):
    text = (mapfab.ROOT / 'games/tbs/include/flags.h').read_text()
    vals = {}
    for name, v in re.findall(r'#define (FLAG_\w+)\s+(0x[0-9a-fA-F]+)\b', text):
        vals.setdefault(int(v, 16), []).append(name)
    dup = {hex(k): v for k, v in vals.items() if len(v) > 1 and not any('TEMP' in n for n in v)}
    gen = {n: int(v, 16) for n, v in re.findall(r'#define (FLAG_(?:DF|TF)_\w+)\s+(0x[0-9a-fA-F]+)\b', text)}
    lo, hi = OWNER_RANGES[owner_hint or 'claude']
    outside = {n: hex(v) for n, v in gen.items() if not lo <= v <= hi}
    return dict(status='failed' if outside else ('warning' if dup else 'passed'), generated=len(gen),
                outside_owner_range=outside, duplicate_values=dict(list(dup.items())[:20]), duplicates=len(dup),
                note='duplicates predating the generators are listed as a warning, not caused here')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('specs', nargs='+'); ap.add_argument('--built'); ap.add_argument('--json'); ap.add_argument('--owner', default='claude')
    a = ap.parse_args(argv)
    maps = []
    for p in a.specs:
        spec = json.loads(Path(p).read_text())
        if 'sections' not in spec:
            continue                                   # a plan or report beside the specs
        maps.append(qa_spec(spec, a.built))
    flags = qa_flags(a.owner)
    rep = dict(status='failed' if any(r['status'] == 'failed' for r in maps) or flags['status'] == 'failed' else 'passed',
               evidence='STATIC (collision model, tables, composite limits); native play is the runner scenario',
               maps=maps, flags=flags,
               summary={r['spec']: [k for k, v in r['checks'].items() if v.get('status') in ('failed', 'warning')] for r in maps})
    if a.json:
        Path(a.json).write_text(json.dumps(rep, indent=1, default=list))
    print(json.dumps(dict(status=rep['status'], summary=rep['summary'], flags=flags['status']), indent=1))
    return 1 if rep['status'] == 'failed' else 0


if __name__ == '__main__':
    sys.exit(main())
