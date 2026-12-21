#!/usr/bin/env python3
"""ashcol - Ashfall collision toolkit CLI. See README.md. Evidence levels are printed on every report.
  ashcol.py overlay  MAP [--out f.png] [--scale 3] [--crop x0,z0,x1,z1] [--opacity .45] [--flag]
  ashcol.py audit    MAP [--json f] [--png f] [--known known_defects.json] [--min-class heuristic|probable]
  ashcol.py inspect  MAP GX GZ
  ashcol.py edit     MAP --set "26,18=walk" ... [--spec edits.json] [--apply] [--before-after prefix]
  ashcol.py undo     MAP
  ashcol.py reach    MAP --config reach.json [--png f] [--json f]
  ashcol.py serve    [MAP] [--port 8770]            (browser editor, Windows friendly: ashcol-editor.bat)
  ashcol.py accept   --config accept.json [--json f]  (independent gate statuses)
  ashcol.py traverse --plan plan.json ...            (mGBA live-coordinate traversal; see traverse.py)
MAP = row label or path-style alias, e.g. alderwatch/exterior, Field_Alderwatch_Exterior."""
import argparse, hashlib, json, sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core, sim, edit
EVID = 'evidence=STATIC (host model of terrain.c + artwork); not gameplay acceptance'
RANK = {'confirmed': 3, 'confirmed-static': 3, 'probable': 2, 'heuristic': 1}

def defect_scope(m, cells):
    """Hash the authored geometry/art around a defect, NOT its behavior byte.

    A collision-only repair keeps the scope; a relocated or rebuilt map does
    not turn historical evidence into a confirmed defect at unrelated cells.
    """
    h = hashlib.sha256()
    for gx, gz in sorted({(x+dx,z+dz) for x,z in cells
                         for dx in (-1,0,1) for dz in (-1,0,1)}):
        if not m.in_bounds(gx,gz):
            h.update(f"{gx},{gz}:outside;".encode())
            continue
        cell = m.cell(gx,gz)
        h.update(json.dumps([gx,gz,cell['shape_def']],separators=(',',':')).encode())
        # Preserve legacy scope hashes: these are historical fixture identities,
        # not the elevation-aware visual comparison used by the audit.
        x, z = gx * 16 - m.x0, gz * 16 - m.z0
        h.update(m.artwork().crop((x, z, x + 16, z + 16)).tobytes())
    return h.hexdigest()


def known_for_map(m, known):
    active, stale = [], []
    for record in known or []:
        if record['map'].lower() not in m.label.lower():
            continue
        # Intentional barriers are registered evidence, not confirmed defects
        # and not waivers for other heuristic findings.
        if record.get('classification') == 'intentional_barrier':
            continue
        scope = record.get('scope_sha256')
        if scope and defect_scope(m,record['cells']) != scope:
            stale.append(record['id'])
        else:
            active.append(record)
    return active, stale


def audit(m, known=None):
    """Ranked, clustered findings. Classes: confirmed (listed in known_defects.json WITH emulator/user evidence) > probable > heuristic.
    Cells with <2 walkable 4-neighbours are dropped (not 'intrusions into open ground')."""
    known, _ = known_for_map(m, known)
    walk = lambda x, z: m.in_bounds(x, z) and m.kind(m.cell(x, z)) in ('walkable', 'event', 'elevation')
    nbw = lambda x, z: [(x + dx, z + dz) for dx, dz in core.NB4 if walk(x + dx, z + dz)]
    byc = {}
    for x in core.suspects(m) + core.looks_open(m, min_sim=0.7, min_walk_nbrs=2):
        k = (x['gx'], x['gz']); n = len(nbw(*k))
        if x['kind'].startswith('H5') or x['kind'].startswith('H4'): byc.setdefault(k, x); continue
        if n < 2: continue
        edge_band = min(k[0] - m.gx0, k[1] - m.gz0, m.gx1 - 1 - k[0], m.gz1 - 1 - k[1]) < 2
        x['walkable_neighbours'] = n
        strong = (x['kind'].startswith('H6') and x.get('similarity', 0) >= 0.8) or (x['kind'].startswith('H1') and not edge_band and n >= 2 and x['kind'].startswith('H1'))
        x['cls'] = 'probable' if strong and not edge_band else 'heuristic'
        cur = byc.get(k)
        if cur is None or RANK[x['cls']] > RANK[cur['cls']]: byc[k] = x
        elif cur is not None: cur.setdefault('also', []).append(x['kind'])
    # H7 barrier continuation: blocked cell axis-adjacent to a flagged cell, with an open neighbour of similar art
    for (gx, gz), x in list(byc.items()):
        if x['kind'][:2] not in ('H1', 'H6'): continue
        for dx, dz in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            k = (gx + dx, gz + dz)
            if k in byc or m.kind(m.cell(*k)) != 'blocked': continue
            nb = nbw(*k)
            if not nb: continue
            h = core._hist(core._tile(m, *k)); best = max(core._inter(h, core._hist(core._tile(m, *q))) for q in nb)
            if best >= 0.3: byc[k] = dict(kind='H7_barrier_continuation', cls='heuristic', gx=k[0], gz=k[1], metatile=m.cell(*k)['metatile'], similarity=round(best, 3),
                                          why=f'blocked cell collinear with flagged cell ({gx},{gz}); art {best:.0%} like an open neighbour')
    # An untagged walkable cell adjacent to an edge exit can let the native
    # actor walk past map bounds; the bounded static reach model cannot see it.
    for z in range(m.gz0, m.gz1):
        for x in range(m.gx0, m.gx1):
            if x not in (m.gx0, m.gx1 - 1) and z not in (m.gz0, m.gz1 - 1):
                continue
            cell = m.cell(x, z)
            if m.kind(cell) not in ('walkable', 'elevation'):
                continue
            adjacent_exit = any(m.in_bounds(nx, nz) and
                                m.kind(m.cell(nx, nz)) == 'event'
                                for dx, dz in core.NB4
                                for nx, nz in [(x + dx, z + dz)]
                                if (nx in (m.gx0, m.gx1 - 1) or nz in (m.gz0, m.gz1 - 1)))
            byc[(x,z)] = dict(kind='H8_untagged_walkable_boundary',
                              cls='probable' if adjacent_exit else 'heuristic',
                              gx=x, gz=z, metatile=cell['metatile'],
                              why='ordinary walkable map-edge cell; verify intended transition or physical boundary in native play')
    out = sorted(byc.values(), key=lambda x: (-RANK[x['cls']], -x.get('similarity', 0), x['gz'], x['gx']))
    for x in out:
        for kn in (known or []):
            if kn['map'].lower() in m.label.lower() and (x['gx'], x['gz']) in {tuple(c) for c in kn['cells']}:
                x['known_defect'] = kn['id']
                if kn.get('evidence'): x['cls'] = 'confirmed'; x['evidence'] = kn['evidence']
    out.sort(key=lambda x: (-RANK[x['cls']], -x.get('similarity', 0), x['gz'], x['gx']))
    miss = []
    for kn in (known or []):
        if kn['map'].lower() in m.label.lower():
            for c in kn['cells']:
                if not any((x['gx'], x['gz']) == tuple(c) for x in out) and m.kind(m.cell(*c)) == 'blocked': miss.append(dict(id=kn['id'], cell=c))
    return out, miss

def approach_plan(m, findings, all_approaches=False):
    """Keep every candidate, even those with no testable neighbouring anchor. No automatic edits."""
    directions = dict(sim.CARD)
    if all_approaches:
        directions.update(SE=(2,1,1), SW=(6,-1,1), NW=(10,-1,-1), NE=(14,1,-1))
    probes=[]; unplanned=[]
    for finding in findings:
        gx,gz=finding['gx'],finding['gz']; count=0
        for d,(_,dx,dz) in directions.items():
            fx,fz=gx-dx,gz-dz
            if not m.in_bounds(fx,fz) or m.kind(m.cell(fx,fz)) not in ('walkable','event','elevation'):
                continue
            name=f'observe_{gx}_{gz}' + (f'_{d}' if all_approaches else '')
            probes.append(dict(name=name, **{'from':[fx,fz]}, dir=d, expect='observe', cls=finding['cls'], kind=finding['kind'], target=[gx,gz]))
            count+=1
            if not all_approaches: break
        if not count: unplanned.append(dict(cell=[gx,gz],kind=finding['kind'],reason='no walkable neighbouring anchor'))
    return probes,unplanned


def reconcile_approaches(plan, report, identity):
    """Classify exact-build traversal evidence per target. An observation is not art/collision approval."""
    if report.get('identity') != identity or identity.get('mode') != 'diagnostic':
        raise ValueError('native report identity differs from exact plan, map, build or save')
    groups={}; expected={p['name'] for p in plan['probes']}
    if len(expected)!=len(plan['probes']) or set(report.get('probes',{}))-expected:
        raise ValueError('unexpected or duplicate probe names')
    for p in plan['probes']:
        if 'target' not in p: raise ValueError('use a triage approach plan with target cells')
        r=report.get('probes',{}).get(p['name'],{})
        if r and (r.get('cell')!=p['from'] or r.get('dir')!=p['dir'] or r.get('expect')!=p.get('expect','predicted')):
            raise ValueError('report probe metadata differs from plan: '+p['name'])
        decisive=r.get('status') in ('observed','passed','failed') and type(r.get('enters')) is bool
        row=dict(name=p['name'],direction=p['dir'],observation=('entered' if r['enters'] else 'blocked') if decisive else 'unverified',model_agrees=r.get('model_agrees') if decisive else None, note=r.get('note'))
        groups.setdefault(tuple(p['target']),[]).append(row)
    results=[]
    for cell,rows in sorted(groups.items()):
        observed={r['observation'] for r in rows}-{'unverified'}
        complete=all(r['observation']!='unverified' for r in rows)
        status='unverified' if not observed else 'mixed' if len(observed)>1 else next(iter(observed))
        results.append(dict(cell=list(cell),observation=status,coverage='complete' if complete else 'partial',approaches=rows,model_disagreement=any(r['model_agrees'] is False for r in rows),disposition='review-required'))
    for u in plan.get('unplanned',[]):
        results.append(dict(cell=u['cell'],observation='unverified',coverage='none',approaches=[],disposition='review-required',reason=u['reason']))
    return dict(identity=identity,results=results,evidence='Exact-build diagnostic movement only; artwork intent and actor interference require independent review. No finding automatically cleared.')


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == 'textbox':
        import textbox; return textbox.main(argv[1:])
    if argv and argv[0] == 'traverse':
        import traverse; return traverse.main(argv[1:])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--root', help='Ashfall checkout (default: auto / $ASHFALL_ROOT)')
    sp = ap.add_subparsers(dest='cmd', required=True)
    def add(n, **k): return sp.add_parser(n, **k)
    p = add('overlay'); p.add_argument('map'); p.add_argument('--out', default='collision.png'); p.add_argument('--scale', type=int, default=3); p.add_argument('--opacity', type=float, default=.45); p.add_argument('--crop'); p.add_argument('--flag', action='store_true'); p.add_argument('--hide', default='')
    p = add('audit'); p.add_argument('map'); p.add_argument('--json'); p.add_argument('--png'); p.add_argument('--known'); p.add_argument('--min-class', default='heuristic'); p.add_argument('--strict-exit', action='store_true', help='exit 1 if any probable/confirmed finding or missed known defect')
    p = add('inspect'); p.add_argument('map'); p.add_argument('gx', type=int); p.add_argument('gz', type=int)
    p = add('edit'); p.add_argument('map'); p.add_argument('--set', action='append', default=[]); p.add_argument('--spec'); p.add_argument('--apply', action='store_true'); p.add_argument('--before-after')
    p = add('plan'); p.add_argument('map'); p.add_argument('--out', required=True); p.add_argument('--min-class', default='probable'); p.add_argument('--scene'); p.add_argument('--known'); p.add_argument('--max', type=int, default=40); p.add_argument('--all-approaches', action='store_true', help='include every cardinal and diagonal approach, preserve unplanned candidates'); p.add_argument('--sweep', help='x0,z0,x1,z1 grid rectangle: probe every walkable cell edge E and S (predicted-vs-observed coverage sweep)')
    p = add('reconcile'); p.add_argument('map'); p.add_argument('--plan', required=True); p.add_argument('--report', required=True); p.add_argument('--rom', required=True); p.add_argument('--elf', required=True); p.add_argument('--save', required=True); p.add_argument('--json', required=True)
    p = add('undo'); p.add_argument('map')
    p = add('reach'); p.add_argument('map'); p.add_argument('--config', required=True); p.add_argument('--png'); p.add_argument('--json')
    p = add('serve'); p.add_argument('map', nargs='?'); p.add_argument('--port', type=int, default=8770)
    p = add('accept'); p.add_argument('--config', required=True); p.add_argument('--json'); p.add_argument('--rom'); p.add_argument('--elf')
    p = add('traverse'); p.add_argument('rest', nargs=argparse.REMAINDER)
    a = ap.parse_args(argv)
    if a.cmd == 'traverse':
        import traverse; return traverse.main(a.rest)
    if a.cmd == 'accept':
        import accept; return accept.main(a)
    if a.cmd == 'serve':
        import server; return server.main(a)
    m = core.Map(a.root, a.map)
    if a.cmd == 'overlay':
        show = tuple(k for k in ('walkable', 'blocked', 'event', 'special', 'elevation') if k not in a.hide.split(','))
        fl = {}
        if a.flag:
            for x in audit(m)[0]: fl[(x['gx'], x['gz'])] = (255, 140, 0) if x['cls'] == 'probable' else (255, 255, 0)
        im = core.overlay(m, a.opacity, a.scale, True, None, fl, show)
        if a.crop:
            x0, z0, x1, z1 = map(int, a.crop.split(',')); im = im.crop(((x0 * 16 - m.x0) * a.scale, (z0 * 16 - m.z0) * a.scale, (x1 * 16 - m.x0) * a.scale, (z1 * 16 - m.z0) * a.scale))
        im.save(a.out); print('wrote', a.out, EVID)
    elif a.cmd == 'audit':
        known = json.loads(Path(a.known).read_text()) if a.known else None
        _, stale = known_for_map(m, known)
        f, miss = audit(m, known); f = [x for x in f if RANK[x['cls']] >= RANK[a.min_class]]
        print(f'{m.label}: {len(f)} finding(s) | {EVID}')
        for x in f: print(f"  [{x['cls']:9}] {x['kind']:44} cell=({x['gx']},{x['gz']}) {x.get('known_defect','')} {x['why']}")
        for x in miss: print('  [MISSED KNOWN DEFECT]', x)
        for defect in stale: print('  [HISTORICAL DEFECT SCOPE CHANGED; REVIEW REQUIRED]',defect)
        if a.json: Path(a.json).write_text(json.dumps(dict(map=m.label, evidence=EVID, findings=f, missed_known=miss, historical_scope_changed=stale), indent=1))
        if a.png: core.overlay(m, .35, 3, True, None, {(x['gx'], x['gz']): ((255, 140, 0) if x['cls'] in ('probable', 'confirmed') else (255, 255, 0)) for x in f}).save(a.png)
        if a.strict_exit and (miss or stale or any(RANK[x['cls']] >= 2 for x in f)): return 1
    elif a.cmd == 'inspect':
        c = m.cell(a.gx, a.gz); c['kind'] = m.kind(c); c['neighbours'] = {d: m.kind(m.cell(a.gx + dx, a.gz + dz)) for d, (_, dx, dz) in sim.CARD.items()}
        c['edges'] = {d: sim.edge(m, a.gx, a.gz, d) for d in sim.CARD}
        c['behaviorName'] = m.terrain.behavior_name(c['behavior']); c['evidence'] = EVID; print(json.dumps(c, indent=1))
    elif a.cmd == 'edit':
        es = []
        for s in a.set: es += edit.parse_edit_spec(s)
        if a.spec: es += json.loads(Path(a.spec).read_text())
        if a.before_after: core.overlay(m, .45, 3).save(a.before_after + '_before.png')
        r = edit.commit(m, es, a.apply)
        print(json.dumps({k: v for k, v in r.items() if k != 'diff'}, indent=1))
        if a.apply and a.before_after:
            m2 = core.Map(a.root, a.map); core.overlay(m2, .45, 3).save(a.before_after + '_after.png')
    elif a.cmd == 'plan':      # audit triage -> traversal plan (observe-only probes into each suspect cell from its best open neighbour)
        f, _ = audit(m, json.loads(Path(a.known).read_text()) if a.known else None); f = [x for x in f if RANK[x['cls']] >= RANK[a.min_class]][:a.max]
        walk = lambda x, z: m.in_bounds(x, z) and m.kind(m.cell(x, z)) in ('walkable', 'event', 'elevation'); probes = []
        if a.sweep:
            x0, z0, x1, z1 = map(int, a.sweep.split(',')); f = []
            for z in range(z0, z1 + 1):
                for x in (range(x0, x1 + 1) if (z - z0) % 2 == 0 else range(x1, x0 - 1, -1)):      # snake order keeps walking short
                    if walk(x, z):
                        for d in ('E', 'S'):
                            _, dx, dz = sim.CARD[d]
                            if m.in_bounds(x + dx, z + dz): probes.append(dict(name=f'sweep_{x}_{z}_{d}', **{'from': [x, z]}, dir=d, expect='predicted'))
            Path(a.out).write_text(json.dumps(dict(name='sweep_' + m.label, map=a.map, start=dict(scene=a.scene or 'SceneId_FILL_ME_IN', entrance=1, flags=[]), probes=probes, limits=dict(total_s=3600, probe_s=40, presses=8)), indent=1)); print(f'wrote {a.out}: {len(probes)} sweep probes'); return 0
        probes,unplanned=approach_plan(m,f,a.all_approaches)
        Path(a.out).write_text(json.dumps(dict(name='triage_' + m.label, map=a.map, start=dict(scene=a.scene or 'SceneId_FILL_ME_IN', entrance=1, flags=[]), probes=probes, unplanned=unplanned, limits=dict(total_s=900, probe_s=40, presses=8)), indent=1))
        print(f'wrote {a.out}: {len(probes)} observe probes, {len(unplanned)} unplanned candidates (edit start.scene; run with traverse)')
    elif a.cmd == 'reconcile':
        import traverse
        identity=dict(schema=2,plan_sha256=traverse.digest(a.plan),map_sha256=traverse.digest(m.grid_path),mode='diagnostic',rom_sha256=traverse.digest(a.rom),elf_sha256=traverse.digest(a.elf),base_save_sha256=traverse.digest(a.save))
        try:
            r=reconcile_approaches(json.loads(Path(a.plan).read_text()),json.loads(Path(a.report).read_text()),identity)
        except ValueError as e:
            print('reconcile refused:', e); return 1
        Path(a.json).write_text(json.dumps(r,indent=1)); print(f"wrote {a.json}: {len(r['results'])} cells, all retain independent review requirement")
    elif a.cmd == 'undo':
        print(json.dumps(edit.undo(m), indent=1))
    elif a.cmd == 'reach':
        cfg = json.loads(Path(a.config).read_text()); r = sim.run(m, cfg, str(m.root)); seen = r.pop('_seen')
        print(f"{m.label}: reachable cells {r['reachable_cells']}, targets {sum(t['reachable'] for t in r['targets'])}/{len(r['targets'])} reachable | {EVID}")
        for x in r['findings']: print(f"  [{x['cls']}] {x['kind']} {x['why']}")
        if a.json: Path(a.json).write_text(json.dumps(r, indent=1))
        if a.png:
            fl = {c: (0, 255, 255) for c in seen}; im = core.overlay(m, .3, 3, True, [(*t['cell'], t['name'][:14]) for t in r['targets'] if t['cell']], {})
            im.save(a.png)
        return 1 if any(x['kind'] in ('R1_target_unreachable',) for x in r['findings']) else 0
    return 0
if __name__ == '__main__': sys.exit(main())
