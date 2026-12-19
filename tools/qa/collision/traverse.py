"""traverse - mGBA traversal tester (evidence: diagnostic-emulator; start is a patched save, MOVEMENT is ordinary key presses).
Uses LIVE actor coordinates (gFieldWork -> party leader actor), never gSaveBlock. Each probe walks to the centre of a cell (natural keys), presses a
direction, and records where the actor really ends up; the host model's prediction (sim.py) is compared with the observation.
  ashcol.py traverse --plan plans/alderwatch_well_east.json --rom out/tbs-en/tbs-en.gba [--out DIR] [--resume] [--dry-run]
Statuses per probe: passed | failed | unverified (could not reach the start cell / timeout / crash). A timeout is NEVER a pass.
Plan keys: name,map,start{scene,entrance,xz,flags},probes[{name,from:[gx,gz],dir:E|S|W|N|NE|NW|SE|SW,expect:pass|blocked|predicted|observe (observe: record only, e.g. audit triage),note}],limits{total_s,probe_s,presses},
           base_save (optional), coverage_png (optional), entry_state (optional source-bound profile)."""
import argparse, hashlib, json, math, os, sys, time
from collections import deque
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import core, sim, entry_state

DIRECTIONS = dict(sim.CARD, SE=(2,1,1), SW=(6,-1,1), NW=(10,-1,-1), NE=(14,1,-1))
KEYS = {"E":"RIGHT", "W":"LEFT", "N":"UP", "S":"DOWN"}

def _runner():
    cands = [os.environ.get('ASHFALL_RUNNER_DIR'), HERE.parent.parent / 'ashfall_devkit/runner']
    for c in cands:
        if c and (Path(c) / 'ashfall_runner.py').is_file(): sys.path.insert(0, str(c)); import ashfall_runner; return ashfall_runner
    raise SystemExit('ashfall_runner.py not found (set ASHFALL_RUNNER_DIR)')

def position(run, tx, tz, tol=5, tries=30, axis=None, deadline=None):
    """coarse runner walk, then small corrective key taps (ordinary inputs) until within tol px of (tx,tz)"""
    scene = run.snap()['scene']
    st = run.walk(tx, tz, tol=8, budget=25, deadline=deadline)
    for _ in range(tries):
        if deadline is not None and time.monotonic() >= deadline: break
        st = run.snap()
        if st['scene'] != scene: return st
        dx, dz = tx - st['x'], tz - st['z']
        if abs(dx) <= tol and abs(dz) <= tol: break
        if axis == 'x' and abs(dz) <= 7 and abs(dx) <= 9: break      # lane (perpendicular offset) matters, distance along the walk does not
        if axis == 'z' and abs(dx) <= 7 and abs(dz) <= 9: break
        ax = 'z' if abs(dz) > abs(dx) else 'x'; err = dz if ax == 'z' else dx
        run.s.press(('DOWN' if err > 0 else 'UP') if ax == 'z' else ('RIGHT' if err > 0 else 'LEFT'), 0.12, hold=max(0.1, min(0.5, abs(err) / 75)))
    return run.snap()

def route_cells(m, start, target):
    """Strict host-model route, not a native traversal certificate.

    Never route through unrelated trigger cells. The actual actor must still
    reach each waypoint using normal controls; moving NPCs are not modeled.
    """
    if start is None or target is None or not m.in_bounds(*start) or not m.in_bounds(*target): return None
    if start == target: return [start]
    q = deque([start]); parent = {start: None}
    while q:
        c = q.popleft()
        for d, (_, dx, dz) in sim.CARD.items():
            n = (c[0]+dx,c[1]+dz)
            if n in parent or not m.in_bounds(*n): continue
            if m.kind(m.cell(*n)) == 'event': continue
            if not sim.edge(m,*c,d): continue
            parent[n] = c
            if n == target:
                path = [n]
                while parent[path[-1]] is not None: path.append(parent[path[-1]])
                return path[::-1]
            q.append(n)
    return None

def route_waypoints(path):
    """Compress straight runs; retain the turns and final cell."""
    if not path or len(path) < 2: return []
    out = []
    for i in range(1,len(path)-1):
        a,b,c = path[i-1:i+2]
        if (b[0]-a[0],b[1]-a[1]) != (c[0]-b[0],c[1]-b[1]): out.append(b)
    return out+[path[-1]]

def route_position(run,m,target,axis,deadline):
    state = run.snap(); scene=state['scene']; start = sample_cell(m,(state['x'],state['z']))
    path=route_cells(m,start,target); log=dict(path=path,waypoints=[],status='unverified')
    if path is None: return state,log
    for cell in route_waypoints(path):
        if time.monotonic() >= deadline: return state,log
        state=run.walk(cell[0]*16+8,cell[1]*16+8,tol=4,budget=30,deadline=deadline)
        reached=sample_cell(m,(state['x'],state['z']))
        log['waypoints'].append(dict(target=cell,actual=reached,position=[state['x'],state['z']],scene=state['scene']))
        if state['scene'] != scene or reached != cell or abs(state['x']-(cell[0]*16+8))>5 or abs(state['z']-(cell[1]*16+8))>5: return state,log
    state=position(run,target[0]*16+8,target[1]*16+8,axis=axis,deadline=deadline)
    if state['scene']==scene and sample_cell(m,(state['x'],state['z']))==target: log['status']='reached-cell'
    return state,log

def predict(m, probe):
    gx, gz = probe['from']; h, dx, dz = DIRECTIONS[probe['dir']]; w = sim.walk(m, gx * 16 + 8, gz * 16 + 8, h, 24 if len(probe['dir']) == 2 else 16)
    cell = m.actor_cell(*w['final']); return dict(enters=cell == (gx + dx, gz + dz) and w['blocked_at'] is None, final_px=w['final'], results=sorted(set(w['results'])))

def verdict(expect, predicted, observed_enters):
    if expect == 'observe': return 'observed'
    want = {'pass': True, 'blocked': False, 'predicted': predicted['enters']}[expect]
    return 'passed' if observed_enters == want else 'failed'

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def sample_cell(m, sample):
    # Keep full Q16-derived coordinates until cell classification. Rounding
    # 415.98 to 416 would turn a successful westward crossing into a failure.
    return m.actor_cell(math.floor(sample[0]), math.floor(sample[1]))

def observed_outcome(m, source, target, trace, stationary):
    """Only a sampled destination or confirmed stable source is decisive."""
    if not trace: return None
    end = sample_cell(m, trace[-1])
    if end == target: return True
    if stationary and end == source: return False
    return None

def movement_sample(run):
    """Live leader height and event state; not a claim that a stationary actor hit terrain."""
    st = run.snap()
    return dict(x=st['x'], y=st['y'], z=st['z'], scene=st['scene'], facing=st['facing'],
                dialogue=run.dialogue_open())


def guarded_outcome(m, source, target, samples, stationary, actors=(), radius=16):
    """Classify sampled motion, preserving actor proximity and interruptions as unknown.

    Actor proximity is deliberately conservative, not a reconstruction of native hitboxes.
    Only actors explicitly monitored in the probe contract are covered.
    """
    if not samples or any(s['facing'] is None or s['dialogue'] for s in samples):
        return None, 'invalid live actor or active event/dialogue'
    if len({s['scene'] for s in samples}) != 1:
        return None, 'scene changed'
    trace = [(s['x'], s['z']) for s in samples[1:]]
    # Same X/Z while rising or falling is not evidence of a stable obstruction.
    stable_height = len(samples)>=3 and len({s['y'] for s in samples[-3:]}) == 1
    result = observed_outcome(m, source, target, trace, stationary and stable_height)
    if result is False:
        # A nearby monitored actor is a competing explanation, even if motion stopped.
        for a in actors:
            if a['position'] is not None and any(max(abs(a['position'][0]-s['x']), abs(a['position'][1]-s['z'])) <= radius for s in samples):
                return None, f"possible actor {a['actor']} interference"
    return result, 'sampled movement' if result is not None else 'inconclusive movement'


def probe_actors(run, ids):
    return [dict(actor=i, position=run.actor_position(i)) for i in ids]


def validate_plan(plan):
    probes = plan['probes']
    if not probes or len({p['name'] for p in probes}) != len(probes):
        raise ValueError('empty or duplicate probe inventory')
    if plan['start'].get('layer', 0) != 0:
        raise ValueError('only layer 0 traversal is currently modeled')
    if plan['start'].get('mode', 'diagnostic') != 'diagnostic':
        raise ValueError('traversal requires a diagnostic fixture')
    for p in probes:
        if p['dir'] not in DIRECTIONS or p.get('expect','predicted') not in ('observe','pass','blocked','predicted'):
            raise ValueError('invalid probe direction or expectation')
        ids = p.get('monitor_actors', [])
        if not isinstance(ids,list) or any(type(i) is not int or not 8 <= i < 66 for i in ids) or len(set(ids)) != len(ids):
            raise ValueError('invalid monitored actor IDs')
        radius = p.get('actor_clearance_px', 16)
        if type(radius) is not int or not 1 <= radius <= 64: raise ValueError('invalid actor clearance radius')
        y = p.get('target_y_range')
        if y is not None and (not isinstance(y,list) or len(y)!=2 or any(type(n) not in (int,float) or not math.isfinite(n) for n in y) or y[0]>y[1]):
            raise ValueError('invalid target height range')


def checkpoint(rep, rf):
    """Atomic report snapshot, including explicit incomplete coverage."""
    probes=rep['probes']
    rep['summary']={k:sum(v['status']==k for v in probes.values()) for k in ('passed','failed','unverified','observed')}
    rep['coverage']=dict(planned=len(probes),tested=sum(v['status'] in ('passed','failed','observed') for v in probes.values()),untested=[k for k,v in probes.items() if v['status']=='unverified'])
    rep['model_disagreements']=[k for k,v in probes.items() if v.get('model_agrees') is False]
    tmp=rf.with_suffix('.tmp'); tmp.write_text(json.dumps(rep,indent=1,default=str)); os.replace(tmp,rf)

def main(argv=None):
    ap = argparse.ArgumentParser(prog='traverse'); ap.add_argument('--plan', required=True); ap.add_argument('--rom'); ap.add_argument('--elf'); ap.add_argument('--appimage'); ap.add_argument('--backend', choices=('qt','headless'), default='qt')
    ap.add_argument('--out'); ap.add_argument('--root'); ap.add_argument('--resume', action='store_true'); ap.add_argument('--dry-run', action='store_true', help='host prediction only (no emulator)')
    a = ap.parse_args(argv); plan = json.loads(Path(a.plan).read_text()); m = core.Map(a.root, plan['map'])
    out = Path(a.out or HERE / 'runs' / plan['name']); out.mkdir(parents=True, exist_ok=True); rf = out / 'traverse_report.json'
    R = None; env = os.environ.get
    rom = a.rom or env('ASHFALL_ROM'); elf = a.elf or (next((str(c) for c in (Path(rom).with_suffix('.elf'), Path(rom).with_name('tbs-en.elf')) if c.is_file()), None) if rom else None); app = a.appimage or env('ASHFALL_MGBA')
    try: validate_plan(plan)
    except ValueError as e: raise SystemExit(str(e))
    try: modeled_state = entry_state.apply(m, plan)
    except (ValueError, OSError) as e: raise SystemExit(str(e))
    identity = dict(schema=2, plan_sha256=digest(a.plan), map_sha256=digest(m.grid_path), mode='static' if a.dry_run else 'diagnostic')
    if modeled_state is not None: identity['entry_state'] = modeled_state
    if not a.dry_run:
        R = _runner(); base = plan.get('base_save') or env('ASHFALL_BASE_SAVE') or str(Path(R.__file__).with_name('original.sav'))
        if not (rom and elf and (app or a.backend=='headless')): raise SystemExit('need matched ROM, ELF and mGBA')
        identity.update(rom_sha256=digest(rom), elf_sha256=digest(elf), base_save_sha256=digest(base))
    rep = json.loads(rf.read_text()) if a.resume and rf.is_file() else dict(plan=plan['name'], map=m.label, probes={}, evidence='diagnostic-emulator: patched-save START, ordinary-key movement, live actor coordinates; NOT natural progression, NOT hardware', identity=identity)
    if rep.get('identity') != identity: raise SystemExit('resume refused: plan/map/build/fixture or mode changed; use a new output directory')
    # Preserve old errors in history, but a successful resume must not inherit a stale terminal error.
    if rep.get('error'): rep.setdefault('prior_errors', []).append(rep.pop('error'))
    if a.resume and rep.get('backend', a.backend) != a.backend: raise SystemExit('resume refused: emulator backend changed')
    rep['backend'] = a.backend
    lim = plan.get('limits', {}); t0 = time.monotonic()
    todo = [p for p in plan['probes'] if rep['probes'].get(p['name'], {}).get('status') not in ('passed', 'failed', 'observed')]
    for p in todo: rep['probes'][p['name']] = dict(predicted=predict(m, p), expect=p.get('expect', 'predicted'), status='unverified', cell=p['from'], dir=p['dir'])
    checkpoint(rep,rf)
    if a.dry_run or not todo:
        for p in todo: rep['probes'][p['name']]['status'] = 'unverified'; rep['probes'][p['name']]['note'] = 'dry-run: host prediction only'
    else:
        first = todo[0]; start = dict(plan['start']); start.setdefault('mode', 'diagnostic'); start['xz'] = start.get('xz') or [first['from'][0] * 16 + 8, first['from'][1] * 16 + 8]
        run = R.Run(dict(name=plan['name'], start=start, steps=[]), rom, elf, app or '.', out, base, backend=a.backend)
        try:
            run.make_save(); run.s = None; run.start_session(run.save); run.boot(); rep['boot_state'] = run.rep.get('boot_state'); run.shot('start')
            for p in todo:
                if not entry_state.verify_live(run, modeled_state):
                    rep['error'] = 'live scene/flags no longer match modeled entry state'; break
                if time.monotonic() - t0 > lim.get('total_s', 900): break                      # remaining probes stay 'unverified' (timeout != pass)
                r = rep['probes'][p['name']]; t1 = time.monotonic(); gx, gz = p['from']; h, dx, dz = DIRECTIONS[p['dir']]; keys = [KEYS[d] for d in p['dir']]
                axis='x' if p['dir'] in ('E','W') else 'z' if p['dir'] in ('N','S') else None
                deadline=min(t0+lim.get('total_s',900),t1+lim.get('probe_s',40))
                if plan.get('navigation') == 'terrain-route':
                    st,r['navigation'] = route_position(run,m,(gx,gz),axis,deadline)
                else:
                    st = position(run, gx * 16 + 8, gz * 16 + 8, axis=axis, deadline=deadline)
                r['start_obs'] = [st['x'], st['z']]
                if time.monotonic() >= deadline or (r.get('navigation') and r['navigation']['status'] != 'reached-cell'):
                    r['note'] = 'positioning deadline or route not reached; not tested'; checkpoint(rep,rf); continue
                if st['scene'] != run.scene_id(start['scene']) or sample_cell(m, r['start_obs']) != (gx, gz) or abs(st['x'] - (gx * 16 + 8)) > (9 if p['dir'] in ('E','W') else 5 if len(keys) == 2 else 7) or abs(st['z'] - (gz * 16 + 8)) > (7 if p['dir'] in ('E','W') else 5 if len(keys) == 2 else 9):
                    r['note'] = f'could not position at cell centre (at {r["start_obs"]}); not tested'; checkpoint(rep,rf); continue
                if not entry_state.verify_live(run, modeled_state):
                    r['note'] = 'live scene/flags changed during positioning'; checkpoint(rep,rf); continue
                first_sample = movement_sample(run); samples = [first_sample]
                if first_sample['scene'] != st['scene'] or sample_cell(m,(first_sample['x'],first_sample['z'])) != (gx,gz):
                    r['note'] = 'actor moved before probe'; checkpoint(rep,rf); continue
                if first_sample['dialogue'] or first_sample['facing'] is None:
                    r['note'] = 'invalid live actor or active event/dialogue before probe'; checkpoint(rep,rf); continue
                ids = p.get('monitor_actors', []); actors = probe_actors(run, ids)
                trace = []; same = 0; prev = None
                for i in range(lim.get('presses', 8)):
                    if time.monotonic() >= deadline: r['note'] = 'probe timeout'; break
                    if len(keys) == 2: run.s.press_combo(keys, 0.15, hold=0.2)
                    else: run.s.press(keys[0], 0.15, hold=0.2)
                    s2 = movement_sample(run); samples.append(s2); trace.append((s2['x'], s2['z']))
                    actors.extend(probe_actors(run, ids))
                    if s2['dialogue'] or s2['facing'] is None: r['note'] = 'active event/dialogue or invalid actor during probe'; break
                    if time.monotonic() >= deadline: r['note'] = 'probe timeout'; break
                    if s2['scene'] != st['scene']: r['note'] = 'scene changed'; break
                    same = same + 1 if prev == trace[-1] else 0; prev = trace[-1]
                    if sample_cell(m, trace[-1]) == (gx + dx, gz + dz) or same >= 2: break
                r.update(samples=samples, monitored_actors=actors, actor_clearance_px=p.get('actor_clearance_px',16))
                if not trace or 'timeout' in r.get('note', '') or r.get('note') == 'scene changed':
                    r['trace']=trace[:30]; checkpoint(rep,rf); continue
                if not entry_state.verify_live(run, modeled_state):
                    r['note'] = 'live scene/flags changed during probe'; checkpoint(rep,rf); continue
                end = sample_cell(m, trace[-1]); enters, reason = guarded_outcome(m, (gx, gz), (gx + dx, gz + dz), samples, same >= 2, actors, p.get('actor_clearance_px',16))
                r.update(observed_end=trace[-1], observed_cell=end, enters=enters, trace=trace[:30])
                if enters is None or (enters is False and run.dialogue_open()):
                    r['note'] = reason + '; not evidence of terrain collision'
                    checkpoint(rep,rf); continue
                try:
                    r['screenshot'] = run.shot(p['name']); r['screenshot_sha256'] = digest(out / r['screenshot'])
                except Exception as e:
                    r['screenshot'] = f'failed: {e}'; r['note'] = 'screenshot missing'; checkpoint(rep,rf); continue
                r['status'] = verdict(r['expect'], r['predicted'], r['enters'])
                if enters and 'target_y_range' in p:
                    lo,hi=p['target_y_range']; r['height_agrees']=lo<=samples[-1]['y']<=hi
                    if not r['height_agrees']: r['status']='failed'; r['note']='entered target at unexpected height'
                r['model_agrees'] = r['predicted']['enters'] == r['enters']
                checkpoint(rep,rf)   # checkpoint after every probe
        except Exception as e:
            rep['error'] = f'{type(e).__name__}: {e}'
        finally:
            if getattr(run, 's', None): run.s.stop()
    if a.dry_run: rep['evidence'] = 'STATIC host prediction only (dry-run); nothing was run in the emulator'
    checkpoint(rep,rf); print(json.dumps(rep['summary']), 'model_disagreements:', rep['model_disagreements'], '|', rep['evidence'])
    if plan.get('coverage_png') or True:
        fl = {tuple(v['cell']): ((0, 220, 0) if v['status'] == 'passed' else (0, 160, 255) if v['status'] == 'observed' else (255, 0, 255) if v.get('model_agrees') is False else (255, 0, 0) if v['status'] == 'failed' else (150, 150, 150)) for v in rep['probes'].values()}
        core.overlay(m, .35, 3, True, None, fl).save(out / 'coverage.png')
    return 1 if rep['summary']['failed'] else (2 if rep['summary']['unverified'] or rep.get('error') else 0)
if __name__ == '__main__': sys.exit(main())
