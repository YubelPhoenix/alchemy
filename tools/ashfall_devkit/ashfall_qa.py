#!/usr/bin/env python3
"""Read-only editorial and custom doorway QA. Findings are review queues, not acceptance."""
import argparse
import collections
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/qa'), str(ROOT / 'tools/qa/collision'),
                str(ROOT / 'tools/qa/map_graphics')]
from narrative.catalogue import parse_po, plain, PO
import core
import sim
import viewer

CONVERSATIONAL = re.compile(r'^Msg(?:Moonlight|Nythera|Jezera|DarkAsh|WeyardAsh|DarkSarah|WeyardSarah|DarkIsaac)')
CUSTOM = re.compile(r'^Msg(?:Moonlight|Nythera|Jezera|Dark|Weyard)')
FORMAL = {'babi', 'iodem', 'hama', 'mystery', 'aja'}
STIFF = re.compile(r'\b(?:cannot|(?:do|does|did|will) not|I am|it is)\b', re.I)
COUNT = re.compile(r'\b(?:\d+|zero|one(?=\s+(?:person|villager|resident|survivor|man|woman|child|of us|of them)\b)|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|hundred|thousand)\b', re.I)
PEOPLE = re.compile(r'\b(?:person|villager|resident|survivor|man|woman|child|people|villagers|residents|survivors|dead|died|killed|lost|bodies|victims|children|women|men|of us|of them|families|settlers|inhabitants)\b', re.I)
CHARACTERS = ('jezera', 'isaac', 'ash-jenna', 'sarah', 'aja', 'kegare', 'heart', 'mystery')
TOWNS = ('NorthroadMoonlightVillage', 'Alderwatch', 'NorthroadPortVeylan', 'Blackmere',
         'Mournhollow', 'Veilrest', 'ForsakenParish', 'NorthroadEldermere', 'NorthroadCaerVareth')

def editorial(entries, speakers=None):
    speakers = speakers or {}
    contractions, counts = [], []
    for ctx, (mid, raw) in sorted(entries.items(), key=lambda item: item[1][0]):
        if not CUSTOM.match(ctx):
            continue
        line = plain(raw)
        chars = set(speakers.get(ctx, ()))
        # A formal exemption requires a known speaker; mixed/unknown is reviewable.
        if CONVERSATIONAL.match(ctx) and not (chars and chars <= FORMAL):
            hits = [m.group() for m in STIFF.finditer(line)]
            if hits:
                contractions.append(dict(context=ctx, id=mid, text=line, matches=hits, speakers=sorted(chars)))
        hits = [m.group() for m in COUNT.finditer(line)]
        if hits and (PEOPLE.search(line) or any(h.isalpha() and h.lower() not in ('one','two','three') for h in hits)):
            counts.append(dict(context=ctx, id=mid, text=line, matches=hits, speakers=sorted(chars)))
    return dict(stiff_contractions=contractions, unverified_headcounts=counts)

def actor_identity(sprite):
    """Identify only explicit named sprite constants; generic NPCs stay unknown."""
    if sprite == 'SPRITE_MOONLIGHT_BURGUNDY':
        return 'jezera'
    for pattern, identity in ((r'ASH_JENNA|ASHJENNA', 'ash-jenna'),
                              (r'JEZERA', 'jezera'), (r'SARAH', 'sarah'),
                              (r'AJA', 'aja'), (r'KEGARE', 'kegare'),
                              (r'HEART', 'heart'), (r'MYSTERY', 'mystery'),
                              (r'BABI', 'babi'), (r'IODEM', 'iodem'), (r'HAMA', 'hama')):
        if re.search(pattern, sprite):
            return identity
    return None


def placed_actor_identity(unit, token):
    """Resolve a constant slot only when every possible static table agrees.

    Dynamic spawned actors and conflicting table rows remain unresolved.
    Party sprite rows do not consume placed actor slots (actors.c).
    """
    if unit is None or token in unit.dynamic_actors:
        return None
    token = token.strip().strip('()').strip()
    n = unit.actor_ids.get(token)
    if n is None:
        match = re.fullmatch(r'(ACTOR_FIRST_PLACED|8)\s*\+\s*(\d+)', token)
        if match:
            n = 8 + int(match[2])
        elif token.isdecimal():
            n = int(token)
    if n is None or n < 8:
        return None
    identities = set()
    for rows in unit.actor_tables.values():
        placed = [r['sprite'] for r in rows if r['sprite'] != 'SCENE_TABLE_END'
                  and not re.fullmatch(r'(?:[0-7]|SPRITE_(?:ISAAC|GARET|IVAN|MIA|FELIX|JENNA|SHEBA|PIERS))', r['sprite'])]
        if n - 8 < len(placed):
            identities.add(actor_identity(placed[n - 8]))
    return next(iter(identities)) if len(identities) == 1 and None not in identities else None


def source_spine(root, entries):
    from narrative.cflow import SceneModel
    from literary.review import profile_bindings, speaker_for, paths
    plan = json.loads((root / 'docs/narrative/literary-scope.json').read_text())
    ledger = json.loads((root / 'docs/narrative/encounters.json').read_text())
    order = {}
    for index, meeting in enumerate(ledger['meetings']):
        for site in meeting['source']:
            order.setdefault((site['scene'], site['function']), index)
    model = SceneModel(root, files=sorted((root / 'games/tbs/src/scene').glob('*.c')), mixed_predicates=True)
    by_id = {mid: ctx for ctx, (mid, _) in entries.items()}
    rows = collections.defaultdict(list)
    speakers = collections.defaultdict(set)
    unresolved = []
    bindings = profile_bindings(plan)
    for display, reach, _ in model.displays():
        if display.symbol not in entries or not reach:
            continue
        ctx = by_id.get(entries[display.symbol][0] + display.offset)
        if not ctx or not CUSTOM.match(ctx):
            continue
        char = speaker_for(display, bindings)
        token = str(display.speaker).split('|')[0].strip()
        # Explicit named actor constants are source evidence, unlike message prefixes.
        if not char and token.startswith('ACTOR_'):
            for pattern, identity in (
                (r'ASH_JENNA|ASHJENNA|ASH(?:_|$)', 'ash-jenna'),
                (r'JEZERA', 'jezera'), (r'SARAH', 'sarah'), (r'AJA', 'aja'),
                (r'KEGARE', 'kegare'), (r'HEART', 'heart'), (r'MYSTERY', 'mystery'),
                (r'BABI', 'babi'), (r'IODEM', 'iodem'), (r'HAMA', 'hama')):
                if re.search(pattern, token):
                    char = identity
                    break
        if not char:
            char = placed_actor_identity(model.units.get(display.file), token)
        mid, raw = entries[ctx]
        loc = (display.file, display.func)
        row = dict(context=ctx, id=mid, text=plain(raw), actor=token, scene=loc[0],
                   function=loc[1], line=display.line, conditions=paths(reach),
                   ledger_order=order.get(loc))
        if char:
            speakers[ctx].add(char)
        if char in CHARACTERS:
            if row not in rows[char]:
                rows[char].append(row)
        else:
            unresolved.append({**row, 'speaker': char})
    def key(r):
        i = r['ledger_order']
        return (i is None, i if i is not None else 0, r['scene'], r['function'], r['line'], r['id'])
    return speakers, dict(characters={c: sorted(rows[c], key=key) for c in CHARACTERS},
                          unresolved=unresolved, chronology='Ledger order where bound; unbound scenes listed last, not inferred chronology.')

def doorways(root):
    """Resolve actual scene map index and reciprocal SCENE_EXIT tables; test both edges."""
    proj = viewer.Project(str(root))
    scene_text = (root / 'games/tbs/src/field/scenes.s').read_text()
    maps = {m[0]: int(m[1], 0) for m in re.findall(
        r'^\s*scene\s+(\w+),\s*[^,]+,\s*[^,]+,\s*[^,]+,\s*(0x[0-9a-fA-F]+|\d+)', scene_text, re.M)}
    source = '\n'.join(p.read_text(errors='replace') for p in sorted((root/'games/tbs/src/scene').glob('*')) if p.suffix in ('.c','.inc'))
    constants = dict(re.findall(r'\b([A-Z][A-Z0-9_]+)\s*=\s*(\d+)\b', source))
    def num(token):
        return int(token) if token.isdecimal() else int(constants[token]) if token in constants else None
    exits = {}
    for m in re.finditer(r'SCENE_EXITS\(\s*(\w+)\s*\)(.*?)SCENE_EXITS_END', source, re.S):
        exits[m[1]] = [(num(a),b,num(c)) for a,b,c in re.findall(r'SCENE_EXIT\(\s*(\w+)\s*,\s*(\w+)\s*,\s*(\w+)\s*\)',m[2])]
    entrance_tables = {}
    for m in re.finditer(r'struct\s+SceneEntrance\s+(\w+)\[\]\s*=\s*\{(.*?)\};', source, re.S):
        entries = {}
        for tag,x,z in re.findall(r'\{\s*(\w+),\s*\w+,\s*(-?\d+),\s*-?\d+,\s*(-?\d+),',m[2]):
            if num(tag) is not None:
                entries[num(tag)]=(int(x),int(z))
        entrance_tables[m[1].lower()] = entries
    def entrance_spawn(scene, index):
        for name in (('s'+scene+'Entrances').lower(),(scene+'Entrances').lower()):
            if name in entrance_tables:
                return entrance_tables[name].get(index)
        return None
    cache = {}
    def map_for(scene):
        if scene not in maps or maps[scene] >= len(proj.rows):
            raise ValueError('unresolved scene map: '+scene)
        label = proj.rows[maps[scene]][0]
        if label not in cache:
            cache[label] = core.Map(root,label)
        return cache[label]
    def threshold(scene, event):
        m = map_for(scene)
        cells = [(x,z) for z in range(m.gz0,m.gz1) for x in range(m.gx0,m.gx1)
                 if m.cell(x,z)['behavior'] == event]
        approaches = []
        for x,z in cells:
            for direction,(_,dx,dz) in sim.CARD.items():
                nx,nz=x+dx,z+dz
                if not m.in_bounds(nx,nz) or m.kind(m.cell(nx,nz)) not in ('walkable','elevation'):
                    continue
                opp={'N':'S','S':'N','E':'W','W':'E'}[direction]
                if sim.edge(m,x,z,direction) and sim.edge(m,nx,nz,opp):
                    approaches.append([x,z,nx,nz])
        # ActorCameraTile.priority is bits 14..15 of the packed word.
        # A numerically larger priority draws behind the middle BG layer.
        middle_priority = m.d['header'][5]
        priority_review = []
        for x, z in sorted({tuple(a[2:]) for a in approaches} | set(cells)):
            priority = (m.cell(x, z)['flags'] >> 2) & 3
            if priority and priority > middle_priority:
                priority_review.append(dict(cell=[x, z], actor_priority=priority,
                                            middle_priority=middle_priority))
        return dict(map=m.label, cells=cells, bidirectional_approaches=approaches,
                    priority_review=priority_review)
    reports=[]
    roof_pattern = re.compile(r'\b(?:\w*Roof\w*|\w*Cutaway\w*|\w*Overhang\w*)\s*\(', re.I)
    for town in TOWNS:
        routes=exits.get(town,[])
        if not routes:
            reports.append(dict(town=town,status='unresolved',reason='missing exit table'))
        for event, dest, entrance in routes:
            # Only building/registered interior destinations, not world gates.
            if dest=='WorldMap' or dest in TOWNS or entrance!=1:
                continue
            if event is None:
                reports.append(dict(town=town,destination=dest,status='unresolved',reason='symbolic event ID'));continue
            ret = [(e,a) for e,d,a in exits.get(dest,[]) if d==town and e is not None and a is not None]
            candidates = []
            for file in sorted((root/'games/tbs/src/scene').glob('*')):
                if file.suffix not in ('.c','.inc'):
                    continue
                content = file.read_text(errors='replace')
                if not re.search(r'SCENE_EXITS\(\s*'+re.escape(town)+r'\s*\)',content):
                    continue
                for lineno,line in enumerate(content.splitlines(),1):
                    if roof_pattern.search(line):
                        candidates.append(dict(file=file.name,line=lineno,source=line.strip()))
            row=dict(town=town,destination=dest,event=event,return_events=[e for e,a in ret],return_entrances=[a for e,a in ret],roof_cutaway_candidates=candidates,
                     roof_overhang='native frame review required; static collision cannot certify layer cutaway',
                     camera_bounds='native review required')
            try:
                row['exterior']=threshold(town,event)
                row['interior']=[threshold(dest,e) for e,a in ret]
                approaches = {tuple(k[2:]) for k in row['exterior']['bidirectional_approaches']}
                return_checks=[]
                for e,a in ret:
                    spawn = entrance_spawn(town,a)
                    if spawn is not None:
                        cell = map_for(town).actor_cell(*spawn)
                        m = map_for(town)
                        nearby = {cell}
                        frontier = {cell}
                        for _ in range(2):
                            frontier = {(x+dx,z+dz) for x,z in frontier
                                        for direction,(_,dx,dz) in sim.CARD.items()
                                        if m.in_bounds(x+dx,z+dz)
                                        and m.kind(m.cell(x+dx,z+dz)) in ('walkable','elevation')
                                        and sim.edge(m,x,z,direction)} - nearby
                            nearby |= frontier
                        matched = bool(nearby & approaches)
                        return_checks.append(dict(entrance=a,pixel=spawn,cell=cell,approach_match=matched))
                    else:
                        return_checks.append(dict(entrance=a,approach_match=None))
                row['return_spawn_checks']=return_checks
                # A different numeric entrance ID is valid when its authored spawn
                # is at this door, rather than a similarly numbered door elsewhere.
                reciprocal = any((c['approach_match'] is True or
                                  (c['approach_match'] is None and a==event))
                                 and interior['bidirectional_approaches']
                                 for (e,a),c,interior in zip(ret,return_checks,row['interior']))
                row['status']='static_pass' if approaches and reciprocal else 'review'
            except (ValueError,SystemExit,KeyError) as exc:
                row.update(status='unresolved',reason=str(exc))
            reports.append(row)
    return reports

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--by-character',action='store_true',help='Include source-bound per-character spine')
    p.add_argument('--out',type=Path)
    a=p.parse_args(argv)
    entries=parse_po((ROOT/PO).read_text())
    speakers, spine=source_spine(ROOT,entries)
    report=editorial(entries,speakers)
    report['doorways']=doorways(ROOT)
    report['evidence']='STATIC review only; native geometry, roof/camera and literary acceptance not inferred'
    if a.by_character: report['spine']=spine
    body=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
    if a.out: a.out.write_text(body)
    else: print(body,end='')
    return 0

if __name__=='__main__':
    sys.exit(main())
