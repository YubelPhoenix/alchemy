#!/usr/bin/env python3
"""Lighting membership, deterministic animation-flow review and detached landscape generation.
Uses existing map renderer; not a native effects or artistic acceptance test.
"""
import argparse
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/qa/map_graphics'))
import viewer
import animation

HEADER = 'games/tbs/include/ashfall_day_night.h'
SCENES = 'games/tbs/include/scene_ids.h'


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def policy(header, scene_header):
    groups = {}
    lines = header.splitlines()
    for key in ('TOWN', 'DUNGEON'):
        found = [i for i, line in enumerate(lines) if line.startswith('#define ASHFALL_OUTDOOR_' + key + '(scene) ')]
        require(len(found) == 1, 'missing or duplicate outdoor policy ' + key)
        i = found[0]; block = lines[i]
        while lines[i].endswith('\\'):
            i += 1
            require(i < len(lines), 'unterminated policy')
            block += '\n' + lines[i]
        expression = block.split('(scene) ',1)[1].replace('\\\n','').strip()
        require(expression.startswith('(') and expression.endswith(')'), 'unsupported policy expression')
        terms = expression[1:-1].split('||')
        matches = [re.fullmatch(r'\s*\(scene\) == \(s16\)\(s32\)&SceneId_(\w+)\s*', term) for term in terms]
        require(all(matches), 'unsupported policy condition')
        names = [m.group(1) for m in matches]
        require(names and len(names) == len(set(names)), 'empty or duplicate outdoor policy entries')
        groups[key.lower()] = names
    declared = set(re.findall(r'extern char SceneId_(\w+)\s*;', scene_header))
    require(not set(groups['town']) & set(groups['dungeon']), 'overlapping town/dungeon policy')
    require(set(groups['town'] + groups['dungeon']) <= declared, 'unknown outdoor scene symbol')
    default = re.findall(r'^#define ASHFALL_DAY_NIGHT ([01])$', header, re.M)
    require(len(default) == 1, 'unknown day/night source default')
    return groups, declared, int(default[0])


def trace(start, step):
    """Follow deterministic command state through waits until halt or repeat."""
    seen = {}; pc = start; waits = 0; count = 0
    while pc not in seen:
        seen[pc] = (waits, count)
        pc, delay = step(pc)
        count += 1; waits += delay
        if pc is None:
            return dict(termination='stop', commands=count, wait_frames=waits)
    previous, first = seen[pc]
    require(waits > previous, f'zero-wait cycle at command {pc}')
    return dict(termination='loop', commands=count, wait_frames=waits,
                cycle_commands=count-first, cycle_wait_frames=waits-previous)


def animation_flow(text):
    if text is None: return []
    commands, channels, scan_end, words = animation.program(text)
    require(scan_end == words-1 and commands.get(scan_end, ('', []))[0] == 'end', 'premature animation end marker')
    markers = [(pc, v[0] & 15) for pc, (op, v) in commands.items() if op == 'channel']
    require(len(markers) == len(channels), 'duplicate/aliased animation channel')
    require((markers and markers[0][0] == 0) or (not markers and words == 1), 'commands before first animation channel')
    rows = []
    for index, (start, paused) in sorted(channels.items()):
        targets = set(); sources = set()
        limit = min([pc for pc, _ in markers if pc >= start] + [scan_end])
        def step(pc):
            require(start <= pc <= limit and pc in commands, f'channel {index}: cursor outside own command boundaries: {pc}')
            op, v = commands[pc]
            if op == 'end': return start, 0
            if op == 'stop' or (op == 'jump' and v[0] == 255): return None, 0
            if op == 'jump': return start + 2*v[0], 0
            require(op == 'frame', f'channel {index}: reached another channel marker')
            a, n, b, delay = v
            sources.update(range(a, a+n)); targets.update(range(b, b+n))
            return pc+4, delay
        row = trace(start, step) # Includes initially paused channels.
        rows.append(dict(channel=index, initially_paused=paused, sources=sorted(sources), destinations=sorted(targets), **row))
    return rows


def blend_flow(text):
    if text is None: return dict(termination='absent')
    words, starts, _ = viewer.blend_program(text)
    if words[0] == 0xffff:
        require(len(words) == 1, 'premature blend end marker')
        return dict(termination='absent')
    def step(pc):
        require(pc in starts, f'blend cursor outside command boundaries: {pc}')
        w = words[pc]
        if w == 0xffff: return 0, 0
        if w == 0xfeff: return None, 0
        if w & 0xff00 == 0xfe00: return (w & 255)*2, 0
        if w & 0xf000 == 0x3000: return pc+1, 0
        return pc+2, words[pc+1]
    return trace(0, step)


def furnishing_visibility(before, after, ticks):
    """Map-only visibility diagnostic using two *generated* scene-data records.

    Compare identical sampled times, with/without props. Raw and blended
    differences are diagnostic contrast, not native actor visibility or alpha
    reconstruction. Unknown pixels and missing scripts remain explicit.
    """
    import mapfab
    import numpy as np
    require(isinstance(ticks,list) and 2<=len(ticks)<=16 and ticks==sorted(set(ticks)) and ticks[0]==0
            and all(type(t) is int and 0<=t<=animation.MAX_TICKS for t in ticks), 'invalid visibility sample ticks')
    require(before.primary.row==after.primary.row and (before.m.W,before.m.H)==(after.m.W,after.m.H), 'visibility requires matching map dimensions and source')
    a,b=mapfab.scene_data(before),mapfab.scene_data(after)
    require(a['blendText']==b['blendText'] and a['animText']==b['animText'], 'visibility requires matching environmental scripts')
    flow=blend_flow(b['blendText'])
    project=mapfab.project(); rows=[]; frames=[]
    for t in ticks:
        raw=[]; blended=[]; missing=[]; reports=[]
        for d in (a,b):
            img,m,_=project.render_detailed(after.primary.row,scene_data=d,animation_ticks=t)
            raw.append(np.asarray(img.convert('RGB'),dtype=np.int16)); missing.append(m)
            br={}; im,m,_=project.render_detailed(after.primary.row,scene_data=d,animation_ticks=t,blend_report=br,dynamic_blend=True)
            blended.append(np.asarray(im.convert('RGB'),dtype=np.int16)); missing.append(m); reports.append(br)
            if d is b: frames.append(im.convert('RGB'))
        delta=np.abs(raw[1]-raw[0]); visible=np.any(delta,axis=2)
        mod=np.abs(blended[1]-blended[0]); raw_sum=int(delta[visible].sum()); blend_sum=int(mod[visible].sum())
        rows.append(dict(tick=t,raw_changed_pixels=int(visible.sum()),blended_changed_pixels=int(np.any(mod,axis=2).sum()),
                         raw_region_delta=raw_sum,blended_region_delta=blend_sum,
                         contrast_ratio=round(blend_sum/raw_sum,4) if raw_sum else None,
                         blend_state=reports[-1]['state'],missing_resources=missing))
    return dict(status='unverified',native_status='unverified',flow=flow,samples=rows,
                note='Map-only timed contrast; no actor, scene, window or native rendering approval.'),frames


def review(plan, root=ROOT):
    root = Path(root).resolve()
    require(set(plan) == {'schema','name','scene_policies','maps'} and plan['schema'] == 1 and isinstance(plan['name'], str), 'named schema-1 environment contract required')
    require(isinstance(plan['scene_policies'], dict) and isinstance(plan['maps'], list) and (plan['scene_policies'] or plan['maps']), 'nonempty environment contract required')
    files = {root/p for p in (HEADER, SCENES, 'games/tbs/src/game/ashfall_lighting.c','games/tbs/src/field/field/tile_animation.c', 'games/tbs/src/field/maps.c','games/tbs/src/field/scenes.s','games/tbs/src/system/resource/directory.s')}
    groups, declared, default = policy((root/HEADER).read_text(), (root/SCENES).read_text())
    scene_rows = []
    for scene, expected in plan['scene_policies'].items():
        require(scene in declared and expected in ('town','dungeon','excluded'), 'unknown scene or expected policy')
        actual = next((k for k, v in groups.items() if scene in v), 'excluded')
        scene_rows.append(dict(scene=scene, expected=expected, actual=actual, status='static_pass' if actual == expected else 'failed'))
    p = viewer.Project(root) if plan['maps'] else None
    maps = []; seen = set()
    for c in plan['maps']:
        require(isinstance(c, dict) and set(c) == {'row','label','ticks','expect_visible_animation'}, 'invalid map contract fields')
        i, ticks = c['row'], c['ticks']
        require(type(i) is int and i not in seen and 0 <= i < len(p.rows) and p.rows[i][0] == c['label'], 'invalid or stale map row/label')
        seen.add(i)
        require(isinstance(ticks,list) and 2 <= len(ticks) <= 16 and all(type(t) is int and 0 <= t <= animation.MAX_TICKS for t in ticks) and ticks == sorted(set(ticks)) and ticks[0] == 0, 'unique ordered sample ticks starting at zero required')
        require(type(c['expect_visible_animation']) is bool, 'explicit visible animation expectation required')
        row = dict(row=i,label=c['label'],issues=[],unresolved=[],samples=[])
        try:
            d = p.load(i)
            files.add(root/d['assembly']); files.update(root/f for f in d['dependencies'])
            if d['ramPath']: files.add(root/d['ramPath'])
            row['unresolved'].extend(d['issues'])
            row['channels'] = animation_flow(d['animText'])
            row['blend'] = blend_flow(d['blendText'])
            owners = defaultdict(list)
            for ch in row['channels']:
                for t in ch['destinations']: owners[t].append(ch['channel'])
            shared = {t: v for t,v in owners.items() if len(v)>1}
            if shared: row['unresolved'].append('multiple channels write the same tile; intentional ownership requires review')
            row['shared_destinations'] = shared
            for tick in ticks:
                ar = {}; im, missing, _ = p.render_detailed(i,animation_ticks=tick,animation_report=ar,scene_data=d)
                if missing: row['unresolved'].append(f'tick {tick}: unresolved render resources')
                row['samples'].append(dict(tick=tick, pixel_sha256=hashlib.sha256(im.tobytes()).hexdigest(), size=list(im.size), animation=ar, blend=p.blend_state(i,tick)))
            distinct = len({v['pixel_sha256'] for v in row['samples']})
            row['distinct_raw_frames'] = distinct
            if c['expect_visible_animation'] and distinct < 2: row['unresolved'].append('no visible raw animation in requested sample window')
            if not c['expect_visible_animation'] and distinct > 1: row['issues'].append('unexpected visible raw animation in sample window')
        except (ValueError, OSError, IndexError, KeyError) as e:
            row['issues'].append(str(e))
        row['status'] = 'failed' if row['issues'] else 'unverified' if row['unresolved'] else 'static_pass'
        maps.append(row)
    states = [r['status'] for r in scene_rows+maps]
    inputs = {str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(files) if f.is_file()}
    missing = [str(f) for f in files if not f.is_file()]
    status = 'failed' if 'failed' in states else 'unverified' if 'unverified' in states or missing else 'static_pass'
    return dict(name=plan['name'],status=status,default_global_clock_enabled=bool(default),policy_counts={k:len(v) for k,v in groups.items()},scene_policies=scene_rows,maps=maps,inputs=inputs,missing_inputs=missing,native_status='unverified',visual_acceptance='not_evaluated',note='Source membership and deterministic 4bpp script flows; raw sample pixels exclude scene effects, actors, weather and actual palette ownership. Default macro is not a built ROM configuration.')


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('plan',type=Path); ap.add_argument('--out',required=True,type=Path); ap.add_argument('--landscape',action='store_true',help='generate a detached landscape recipe in a new output directory'); args=ap.parse_args()
    try:
        plan=json.loads(args.plan.read_text())
        if args.landscape:
            from environment_landscape import generate
            result=generate(plan,args.plan.resolve().parent,args.out)
        else:
            result=review(plan)
            with args.out.open('x') as out: json.dump(result,out,indent=2); out.write('\n')
    except (OSError,ValueError,KeyError,TypeError) as e: ap.error(str(e))
    print(result['status']); return 0 if result['status']=='static_pass' else 1

if __name__=='__main__': sys.exit(main())
