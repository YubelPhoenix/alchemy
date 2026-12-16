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


def review_district_regions(spec, buildings, width, height):
    """Check actual emitted building bounds and anchor records, not planning scores."""
    g=spec.get('generator',{}); regions=g.get('district_regions'); assigned=g.get('district_assignments')
    problems=[]; observed={}; claimed=set(); used_doors=set(); used_actors=set()
    def fail(message):
        problems.append(message)
    def valid_rect(rect):
        return (isinstance(rect,list) and len(rect)==4 and all(type(v) is int for v in rect)
                and 0<=rect[0]<rect[0]+rect[2]<=width and 0<=rect[1]<rect[1]+rect[3]<=height)
    def contains(outer,inner):
        x,y,w,h=outer; a,b,c,d=inner
        return x<=a and y<=b and a+c<=x+w and b+d<=y+h
    if not isinstance(regions,dict) or not regions or not isinstance(assigned,dict) or set(regions)!=set(assigned):
        return dict(status='failed',problems=['invalid or incomplete district region contract'])
    entrances={e['id']:e for e in spec.get('entrances',[])}; actors=spec.get('npcs',[])
    for name,region in regions.items():
        a=assigned[name]
        if not valid_rect(region) or not isinstance(a,dict):
            fail(f'{name}: invalid region or assignment'); continue
        x,y,w,h=region; area={(i,j) for i in range(x,x+w) for j in range(y,y+h)}
        if area&claimed: fail(f'{name}: overlapping regions')
        claimed.update(area)
        doors=a.get('doors'); indices=a.get('actors')
        if (not isinstance(doors,list) or not doors or any(type(i) is not int or i<2 for i in doors)
                or len(set(doors))!=len(doors) or used_doors.intersection(doors)
                or not isinstance(indices,list) or any(type(i) is not int or not 0<=i<len(actors) for i in indices)
                or len(set(indices))!=len(indices) or used_actors.intersection(indices)):
            fail(f'{name}: invalid or duplicate assignments'); continue
        used_doors.update(doors); used_actors.update(indices)
        for door in doors:
            matches=[p for p in buildings if p['door']==door]; e=entrances.get(door)
            if (len(matches)!=1 or not e or not contains(region,[e['x'],e['y'],1,1])
                    or not contains(region,[matches[0][k] for k in ('x','y','w','h')])):
                fail(f'{name}: building or entrance {door} outside assigned region')
        for index in indices:
            p=actors[index]
            if not contains(region,[p['x'],p['y'],1,1]): fail(f'{name}: actor {index} outside assigned region')
        observed[name]=dict(region=region,doors=doors,actors=indices)
    if len(used_doors)!=len(buildings) or used_doors!={p['door'] for p in buildings}:
        fail('district assignments do not cover all buildings')
    if used_actors!=set(range(len(actors))): fail('district assignments do not cover all actors')
    for key in ('public_spaces','landscape_lots'):
        for lot in g.get(key,[]):
            region=regions.get(lot.get('district')); rect=lot.get('rect')
            if not valid_rect(region) or not valid_rect(rect) or not contains(region,rect):
                fail(f'{key}: lot outside assigned region')
    return dict(status='failed' if problems else 'passed',districts=observed,problems=problems,
                note='Checks declared regions, building bounds, entrances, actor anchors and lot bounds; not visual or native acceptance.')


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
        res['puzzle'] = dict(status='unverified', note='checked open only; requires separate solver and native proof',
                             gate=pz['gate'], target=pz['target'])
    if getattr(b,'outdoor_furnishing',None):
        res['outdoor_furnishing']=dict(status='review-required',placements=b.outdoor_furnishing,
            note='Reviewed static donor and projected footprint only; native rendering, actor priority and movement still required')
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
        # Terrain/texture boundary donors carry tags too, not only prefabs.
        donor = lib.prefabs.get(name) or lib.terrains.get(name) or lib.textures.get(name) or {}
        tags = donor.get('tags', [])
        if 'water' in tags:
            return 'water'
        if name == 'planks' or {'dock', 'quay', 'maritime'} & set(tags):
            return 'shore'
        return 'ground'
    # A directional shoreline is still a water-side cell. Only the exact
    # authored directions, with surviving provenance, count as transitions.
    directions=(('E',1,0),('W',-1,0),('S',0,1),('N',0,-1))
    transition=getattr(b,'shoreline_cells',{})
    def active(x,y):
        rec=transition.get((x,y))
        remap=getattr(b.tables,'fill_remap',{})
        if rec and any(m.layers[li][y*W+x][0] != ((word&0xf000)|remap.get(word&4095,word&4095))
                       for li,word in rec.get('upper',{}).items()): return None
        return rec if (rec and m.owner[y*W+x]==rec['owner'] and m.layers[0][y*W+x][1]==mapfab.MB_WALL
                       and m.solid[y*W+x] and tuple(b.tables.shapes[m.layers[0][y*W+x][2]])==(0,0,0,0)) else None
    edges=[]; directional=[]
    for y in range(H):
        for x in range(W):
            rec=active(x,y)
            if kind(x,y)!='water' and rec is None: continue
            for d,dx,dy in directions:
                xx,yy=x+dx,y+dy
                if not m.inside(xx,yy) or active(xx,yy) or kind(xx,yy)!='ground': continue
                if rec and d in rec['mask']: continue
                directional.append(dict(cell=[x,y],direction=d))
            if directional and directional[-1]['cell']==[x,y]: edges.append([x,y])
    res['water_edges'] = dict(status='failed' if edges else 'passed', cells=edges[:20], count=len(edges),
                              directions=directional[:80])
    if transition:
        stale=[list(c) for c in transition if not active(*c)]
        # A surviving metatile is not sufficient: later geometry can change
        # which sides touch land, leaving a visually wrong directional donor.
        changed=[]
        for (x,y),rec in transition.items():
            if not active(x,y): continue
            mask=''.join(d for d,dx,dy in (('N',0,-1),('E',1,0),('S',0,1),('W',-1,0))
                         if m.inside(x+dx,y+dy) and not active(x+dx,y+dy) and kind(x+dx,y+dy)!='water')
            if mask!=rec['mask']: changed.append(dict(cell=[x,y],expected=rec['mask'],actual=mask))
        res['shoreline']=dict(status='failed' if stale or changed else 'review-required',
            cells=len(transition),overwritten=stale,changed_masks=changed,
            note='Directional native-art contracts only; visual and native review required.')
    if getattr(b,'boundary_cells',None):
        remap=getattr(b.tables,'fill_remap',{}); damaged=[]
        for (x,y),rec in b.boundary_cells.items():
            k=y*W+x
            if (m.owner[k]!=rec['owner'] or not m.solid[k] or m.layers[0][k][1]!=mapfab.MB_WALL or
                tuple(b.tables.shapes[m.layers[0][k][2]])!=(0,0,0,0) or
                any(m.layers[li][k][0]!=((word&0xf000)|remap.get(word&4095,word&4095)) for li,word in enumerate(rec['words']))):
                damaged.append([x,y])
        res['layered_boundary']=dict(status='failed' if damaged else 'review-required',cells=len(b.boundary_cells),damaged=damaged,
                                      note='Exact surviving frame artwork and flat solid cells; native review required.')
    # entrances and reachability
    fm = mapfab.FabMap(b); ents = spec.get('entrances', [])
    start = next((e for e in ents if e['id'] == spec.get('settlement_review', {}).get('entry_id')), ents[0] if ents else None)
    valid = lambda e: fm.in_bounds(e['x'], e['y']) and fm.kind(fm.cell(e['x'], e['y'])) != 'blocked'
    seen, _ = sim.reach(fm, [(start['x'], start['y'])]) if start and valid(start) else (set(), None)
    arch = spec.get('generator', {}).get('architecture')
    if arch is not None:
        import dunforge, dungeon_architecture, random
        try:
            k = spec['generator']['floor'] - 1
            count = arch['floor_count']
            mapfab.need(type(count) is int and 0 <= k < count <= 64, 'invalid architectural floor metadata')
            plans = [None] * count; plans[k] = arch['plan']
            f = dunforge.ArchitecturalFloor({'architecture':plans},k,random.Random(0),W,H)
            review = dungeon_architecture.review(f,fm,spec,seen)
            res['dungeon_architecture'] = dict(status='failed' if review['problems'] else 'review-required', **review)
        except (mapfab.FabError,KeyError,TypeError,ValueError,IndexError) as e:
            res['dungeon_architecture'] = dict(status='failed',problems=[str(e)])
    stuck = [e['id'] for e in ents if (e['x'], e['y']) not in seen or not valid(e)]
    res['entrances'] = dict(status='failed' if stuck else 'passed', unreachable_or_blocked=stuck, entrances=len(ents))
    r = mapfab.reachability(b); res['reachability'] = {k: r.get(k) for k in ('status', 'unreachable_triggers', 'unreachable_targets', 'intended_unreachable', 'reachable_cells')}
    if 'settlement' in r:
        res['reachability']['settlement'] = r['settlement']
        res['settlement_composition'] = mapfab.settlement_composition(b)
    # Strict settlement review includes every non-special, potentially walkable
    # isolated cell, not just 6+ flat cells. Group using the same movement model
    # as entrance reachability (not mere geometric adjacency).
    strict='settlement_review' in spec
    allw=set()
    for y in range(H):
        for x in range(W):
            c=m.layers[0][y*W+x]
            if (x,y) in seen: continue
            if strict:
                if fm.kind(fm.cell(x,y)) in ('walkable','event','elevation'): allw.add((x,y))
            elif not m.solid[y*W+x] and c[1]==0 and (b.tables.shapes[c[2]][0]&15) in (0,14,15):
                allw.add((x,y))
    islands=[]; done=set()
    for c in sorted(allw):
        if c in done: continue
        q=[c]; done.add(c); comp=[]
        while q:
            x,y=q.pop(); comp.append((x,y))
            for d,(_,dx,dy) in sim.CARD.items():
                n=(x+dx,y+dy)
                if n not in allw or n in done: continue
                if strict and not (sim.edge(fm,x,y,d) and sim.edge(fm,*n,{'N':'S','S':'N','E':'W','W':'E'}[d])): continue
                done.add(n); q.append(n)
        if strict or len(comp)>=6 and not all('wall' in lib.terrains.get(m.owner[y*W+x][2] if m.owner[y*W+x] else '',{}).get('tags',[]) for x,y in comp):
            islands.append(dict(cells=len(comp),at=list(comp[0]),**({'positions':sorted(comp)} if strict else {})))
    res['islands']=dict(status=('review-required' if strict else 'warning') if islands else 'passed',
                        found=islands if strict else islands[:10],count=len(islands),isolated_cells=sum(i['cells'] for i in islands))
    if strict:
        # Ownership is diagnostic, not permission to hide roof/feature findings.
        # Only an exact surviving placement owner and in-footprint position count.
        placements={}
        for p in m.placements:
            placements.setdefault((p['section'],p['op'],p['prefab']),[]).append(p)
        public_cells=[]; prefab_cells=[]
        for island in islands:
            owners={}
            for x,y in island['positions']:
                k=y*W+x; owner=m.owner[k]
                matching=[p for p in placements.get(owner,[]) if p['x']<=x<p['x']+p['w'] and p['y']<=y<p['y']+p['h']]
                p=matching[0] if len(matching)==1 else None
                cell=m.layers[0][k]
                record=dict(cell=[x,y],behavior=cell[1],shape=list(b.tables.shapes[cell[2]]))
                if p:
                    record.update(prefab=p['prefab'],placement=[p['x'],p['y']],local=[x-p['x'],y-p['y']])
                    prefab_cells.append(record)
                    key=f"{p['prefab']}@{p['x']},{p['y']}"
                else:
                    public_cells.append(record); key='non-prefab'
                owners[key]=owners.get(key,0)+1
            island['owner_counts']=owners
        res['islands'].update(prefab_owned_cells=len(prefab_cells),non_prefab_cells=len(public_cells),
                              note='Ownership is attribution only; all candidates remain unresolved.')
        res['island_provenance']=dict(status='review-required' if islands else 'passed',
            prefab_cells=prefab_cells,non_prefab_cells=public_cells)
        if spec['settlement_review'].get('connected_blocks'):
            res['block_topology']=dict(status='failed' if public_cells else 'review-required' if prefab_cells else 'passed',
                disconnected_non_prefab_cells=len(public_cells),unresolved_prefab_cells=len(prefab_cells),
                note='Native-terrain static model; no roof collision exemptions or native approval.')
    # repetition
    blds = [p for p in m.placements if 'building' in lib.prefabs[p['prefab']]['tags']]
    if any(k in spec.get('generator',{}) for k in ('district_regions','district_assignments')):
        res['district_regions']=review_district_regions(spec,blds,W,H)
    diversity=spec.get('generator',{}).get('district_building_diversity')
    if diversity is not None:
        problems=[]; observed={}; used_ids=set()
        if not isinstance(diversity,dict) or not diversity:
            problems.append('invalid district diversity contract')
            diversity={}
        for district,contract in diversity.items():
            ids=contract.get('door_ids') if isinstance(contract,dict) else None
            minimum=contract.get('minimum') if isinstance(contract,dict) else None
            declared=contract.get('donors') if isinstance(contract,dict) else None
            names=[]
            if (not isinstance(ids,list) or not ids or any(type(i) is not int or i<2 for i in ids)
                    or len(ids)!=len(set(ids)) or used_ids.intersection(ids)
                    or type(minimum) is not int or not 0<=minimum<=len(ids)
                    or not isinstance(declared,list) or not declared or any(not isinstance(n,str) for n in declared)):
                problems.append(f'{district}: invalid diversity contract')
                continue
            used_ids.update(ids)
            for id_ in ids:
                matches=[p for p in blds if p['door']==id_]
                if len(matches)!=1:
                    problems.append(f'{district}: door {id_} does not resolve to exactly one building')
                else:
                    names.append(matches[0]['prefab'])
            donors=sorted(set(names)); observed[district]=dict(minimum=minimum,donors=donors)
            if len(donors)<minimum or donors!=declared:
                problems.append(f'{district}: building donor diversity changed or below minimum')
        res['building_diversity']=dict(status='failed' if problems else 'passed',districts=observed,problems=problems,
            note='Distinct donor names are not semantic visual diversity or author approval.')
    use = {}
    for p in blds:
        use[p['prefab']] = use.get(p['prefab'], 0) + 1
    heavy = [n for n, k in use.items() if len(blds) >= 4 and k / len(blds) > 0.4]
    sidebyside = [[a['prefab'], [a['x'], a['y']], [c['x'], c['y']]] for i, a in enumerate(blds) for c in blds[i + 1:]
                  if a['prefab'] == c['prefab'] and a['y'] == c['y'] and abs(a['x'] - c['x']) <= a['w'] + 2]
    res['repetition'] = dict(status='failed' if heavy or sidebyside else 'passed', building_use=use, dominant=heavy,
                             side_by_side=sidebyside, composition=mapfab.composition(b))
    if b.terrain_reviews:
        res['terrain_review'] = mapfab.terrain_review_summary(b)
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
    if built is not None:
        out = Path(built) / mapfab.dirname(spec)
        res['disk_build'] = disk_review(spec, out)
    status = review_status(res)
    return dict(spec=spec['id'], status=status, checks=res)


def disk_review(spec, out):
    """Never turn a missing or damaged generated build into a structural-only pass."""
    missing = [n for n in ('map.txt', 'metatiles.tsv', 'shapes.tsv') if not (out / n).is_file()]
    if missing:
        return dict(status='unverified', missing=missing, path=str(out))
    r, _ = mapfab.check(spec, out)
    return dict(status=r['status'], invalid_cell_references=r.get('structural', []),
                prefab_damage=r.get('prefab_damage', []), reachability=r.get('reachability'),
                manual_edits=r.get('manual_edits', []), budget=r.get('budget'), terrain_review=r.get('terrain_review'))


def review_status(checks):
    states = {v.get('status') for v in checks.values() if isinstance(v, dict)}
    if 'failed' in states:
        return 'failed'
    if states & {'unverified', 'review-required'}:
        return 'unverified'
    return 'passed'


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
    ap.add_argument('specs', nargs='+'); ap.add_argument('--built'); ap.add_argument('--json'); ap.add_argument('--owner', default='claude'); ap.add_argument('--maps-only', action='store_true', help='review maps only; global flag ownership remains outside this run')
    a = ap.parse_args(argv)
    maps = []
    for p in a.specs:
        spec = json.loads(Path(p).read_text())
        if 'sections' not in spec:
            continue                                   # a plan or report beside the specs
        maps.append(qa_spec(spec, a.built))
    flags = dict(status='not_applicable', note='global flags not audited') if a.maps_only else qa_flags(a.owner)
    status = review_status({str(i): r for i, r in enumerate(maps + [flags])}) if maps else 'unverified'
    rep = dict(status=status,
               evidence='STATIC (collision model, tables, composite limits); native play is the runner scenario',
               maps=maps, flags=flags,
               summary={r['spec']: [k for k, v in r['checks'].items() if v.get('status') in ('failed', 'warning', 'unverified', 'review-required')] for r in maps})
    if a.json:
        Path(a.json).write_text(json.dumps(rep, indent=1, default=list))
    print(json.dumps(dict(status=rep['status'], summary=rep['summary'], flags=flags['status']), indent=1))
    return {'passed': 0, 'failed': 1, 'unverified': 2}[rep['status']]


if __name__ == '__main__':
    sys.exit(main())
