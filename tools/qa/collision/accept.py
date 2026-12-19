"""accept - permanent acceptance gate. Gate statuses are INDEPENDENT: passed | failed | unverified | not_applicable.
 static_audit        STATIC   artwork-vs-collision audit; confirmed/probable findings without a waiver => failed; only heuristics left => unverified
 reachability        STATIC   graph/native-terrain reachability of entrances, exits, NPCs, event cells, scripted waypoints; unreviewed open areas => unverified
 emulator_traversal  EMULATOR traverse reports (diagnostic start, ordinary keys, live coordinates); any failed => failed; missing/unverified/timeout => unverified
 natural_traversal   EMULATOR same but started from a natural new game; never satisfied by diagnostic reports
 textbox             STATIC   native dialogue box rules for the configured messages
A static pass is NOT gameplay approval; a timeout is NOT a pass. Exit code 0 only when every applicable gate passed."""
import json, sys, hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core, sim

ORDER = {'failed': 3, 'unverified': 2, 'passed': 1, 'not_applicable': 0}
def worst(*s): return max(s, key=lambda x: ORDER[x]) if s else 'not_applicable'

def gate_static(m, cfg, base):
    import ashcol
    known = json.loads(Path(base, cfg['known']).read_text()) if cfg.get('known') else None
    waive = {tuple(c) for w in (json.loads(Path(base, cfg['waivers']).read_text()) if cfg.get('waivers') else []) if w['map'].lower() in m.label.lower() for c in w['cells']}
    _, stale = ashcol.known_for_map(m, known)
    f, miss = ashcol.audit(m, known); f = [x for x in f if (x['gx'], x['gz']) not in waive]
    conf = [x for x in f if x['cls'] == 'confirmed'] + [dict(kind='missed_known', cls='confirmed', gx=x['cell'][0], gz=x['cell'][1], **x) for x in miss]; prob = [x for x in f if x['cls'] == 'probable']; heur = [x for x in f if x['cls'] == 'heuristic']
    st = 'failed' if conf else 'unverified' if (prob or heur or stale) else 'passed'   # only CONFIRMED defects fail; unreviewed probable/heuristic cells stay unverified until waived or traversal-tested
    return dict(status=st, evidence='STATIC', confirmed=len(conf), probable=len(prob), heuristic=len(heur), waived=len(waive), historical_scope_changed=stale, cells=[(x['gx'], x['gz'], x['cls']) for x in (conf + prob)[:40]])

def gate_reach(m, cfg, base):
    r = sim.run(m, json.loads(Path(base, cfg['reach']).read_text()), str(m.root)); r.pop('_seen'); kinds = {x['kind'][:2] for x in r['findings']}
    hard = [x for x in r['findings'] if x['kind'][:2] in ('R1', 'R2', 'R4')]; soft = [x for x in r['findings'] if x['kind'].startswith('R3')]
    return dict(status='failed' if hard else 'unverified' if soft else 'passed', evidence='STATIC', hard=[x['why'] for x in hard][:20], unreviewed_areas=len(soft), targets=f"{sum(t['reachable'] for t in r['targets'])}/{len(r['targets'])}")

def gate_traverse(cfg, base, key, natural, expected=None):
    paths = [Path(base, p) for p in cfg.get(key, [])]
    if not paths or any(not p.is_file() for p in paths):
        return dict(status='unverified', evidence='EMULATOR', note='missing traversal report')
    reps = [json.loads(p.read_text()) for p in paths]
    # The current traversal runner emits diagnostic evidence only. Natural approval
    # requires a separate continuous-play proof, not a string that happens to lack
    # the word diagnostic. Legacy reports without provenance are not approval.
    if natural:
        return dict(status='unverified', evidence='EMULATOR', note='continuous natural-route verification is not implemented by this runner')
    if not expected or not all(expected.get(k) for k in ('rom_sha256','elf_sha256','map_sha256','map')):
        return dict(status='unverified', evidence='EMULATOR', note='no exact candidate ROM/ELF/map binding supplied')
    plans = cfg.get('traversal_plans', {})
    for path, r in zip(cfg.get(key, []), reps):
        identity = r.get('identity', {})
        if identity.get('schema') != 2 or identity.get('mode') != 'diagnostic' or r.get('map') != expected['map'] or any(identity.get(k) != expected[k] for k in ('rom_sha256','elf_sha256','map_sha256')):
            return dict(status='unverified', evidence='EMULATOR', note='report belongs to a different or unidentified candidate')
        planpath = Path(base, plans[path]) if path in plans else None
        if not planpath or not planpath.is_file() or identity.get('plan_sha256') != hashlib.sha256(planpath.read_bytes()).hexdigest():
            return dict(status='unverified', evidence='EMULATOR', note='report not bound to configured probe plan')
        plan = json.loads(planpath.read_text())
        required = {p['name']:p for p in plan['probes']}
        if not required or len(required) != len(plan['probes']) or set(required) != set(r.get('probes', {})) or r.get('error') or r.get('plan') != plan['name']:
            return dict(status='unverified', evidence='EMULATOR', note='wrong probe inventory or interrupted run')
        for name, p in required.items():
            v = r['probes'][name]
            if v.get('cell') != p['from'] or v.get('dir') != p['dir'] or v.get('expect') != p.get('expect','predicted') or not v.get('trace') or not v.get('screenshot') or str(v['screenshot']).startswith('failed:') or not (Path(base,path).parent/v['screenshot']).is_file():
                return dict(status='unverified', evidence='EMULATOR', note='probe evidence missing or inconsistent')
            if 'screenshot_sha256' in v and hashlib.sha256((Path(base,path).parent/v['screenshot']).read_bytes()).hexdigest() != v['screenshot_sha256']:
                return dict(status='unverified', evidence='EMULATOR', note='probe screenshot hash mismatch')
        if not str(r.get('evidence','')).startswith('diagnostic-emulator:') or not r.get('probes'):
            return dict(status='unverified', evidence='EMULATOR', note='empty or non-emulator report')
        cov = r.get('coverage', {})
        if cov.get('planned') != len(r['probes']) or cov.get('untested') or cov.get('tested') != len(r['probes']):
            return dict(status='unverified', evidence='EMULATOR', note='incomplete traversal coverage')
    pr = [v for r in reps for v in r['probes'].values()]
    s = {k: sum(1 for v in pr if v.get('status') == k) for k in ('passed', 'failed', 'unverified', 'observed')}
    # Observe-only probes cannot certify traversal against explicit expectations.
    status = 'failed' if s['failed'] else 'passed' if s['passed'] == len(pr) else 'unverified'
    return dict(status=status, evidence='EMULATOR', **s)

def gate_text(cfg, root):
    import textbox, io, contextlib
    if not cfg: return dict(status='not_applicable')
    argv = ['--root', str(root)] + sum([[k, str(v)] for k, v in cfg.items()], []) + ['--strict']; buf = io.StringIO()
    with contextlib.redirect_stdout(buf): rc = textbox.main(argv)
    return dict(status='passed' if rc == 0 else 'unverified' if rc == 2 else 'failed', evidence='STATIC', summary=buf.getvalue().splitlines()[0])

def main(a):
    cfgp = Path(a.config); cfg = json.loads(cfgp.read_text()); base = cfgp.parent; out = dict(name=cfg['name'], maps={}, overall=None)
    root = core._find_root(a.root)
    for mc in cfg['maps']:
        m = core.Map(root, mc['map'])
        expected = dict(map=m.label,map_sha256=hashlib.sha256(Path(m.grid_path).read_bytes()).hexdigest())
        for k in ('rom','elf'):
            path = getattr(a,k,None)
            if path and Path(path).is_file(): expected[k+'_sha256'] = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        g = dict(static_audit=gate_static(m, mc, base), reachability=gate_reach(m, mc, base) if mc.get('reach') else dict(status='not_applicable'),
                 diagnostic_regression=gate_traverse(mc, base, 'traversal_reports', False, expected),
                 emulator_traversal=dict(status='unverified', evidence='EMULATOR', note='comprehensive native map route coverage gate not implemented; diagnostic probes alone cannot satisfy it'),
                 natural_traversal=gate_traverse(mc, base, 'natural_reports', True))
        out['maps'][m.label] = g
    out['textbox'] = gate_text(cfg.get('textbox'), root)
    allg = [g[k]['status'] for g in out['maps'].values() for k in g] + [out['textbox']['status']]
    out['overall'] = worst(*allg)
    for lab, g in out['maps'].items(): print(f"{lab:34}", '  '.join(f"{k}={v['status']}" for k, v in g.items()))
    print('textbox', out['textbox']['status'], '| OVERALL', out['overall'], '(static pass != gameplay approval; timeout != pass)')
    if a.json: Path(a.json).write_text(json.dumps(out, indent=1, default=str))
    return 0 if out['overall'] == 'passed' else 1
