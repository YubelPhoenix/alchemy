#!/usr/bin/env python3
"""Run independent current-source forge checks; no installation or acceptance.

Manifest schema 1: a named suite of typed checks with unique IDs. Required kinds
for a full static suite are map, quest, event, battle, world and collision.
No free-form shell commands or imported success receipts. Missing, timed-out,
malformed or incomplete evidence is never a pass. Each map runs both Forge QA
and Map Factory against its actual detached/built resources. Static results
are not native, visual, natural playthrough, or release approval.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
KINDS = {'map', 'quest', 'event', 'battle', 'world', 'collision'}
OPTIONAL_KINDS = {'dialogue_contract', 'quest_connected', 'quest_contract', 'visual_pixels', 'narrative', 'environment', 'progression', 'save', 'native_boot', 'native_scenario'}
COVERAGE = {'dialogue_contract': 'Full modeled dialogue sequence coverage across bound Eventforge plans; branch feasibility and native/literary acceptance unverified.', 'quest_connected': 'Source-bound abstract shared NPC quest state; no physical travel, save or native completion.', 'quest_contract': 'Quest Factory source generation, modeled progression and actual battle binding; not native quest completion.', 'native_scenario': 'Live scoped title controller or optional existing-save diagnostic; not natural progression or cross-build acceptance.', 'native_boot': 'Live pinned artifact pairing and blank-cartridge boot only; native gameplay and saves remain unverified.', 'save': 'Read-only cartridge record integrity and scoped persistence comparison; native migration outstanding.', 'map': 'Recipe QA and actual disk grid; artwork review, editor registration and native movement outstanding.',
            'quest': 'One-use static puzzle solution; clue quality, recovery and native progression outstanding.',
            'event': 'Eventforge authored beat checks; native choreography and visibility outstanding.',
            'battle': 'Enemy and formation allocation; optional source tactical contract; native AI and tactical balance outstanding.',
            'world': 'Proposed terrain connectivity and icon review; optional regional route and source-table contract; native travel outstanding.',
            'collision': 'Static artwork/collision findings; native directional reconciliation outstanding.',
            'progression': 'Source inventory and explicit diagnostic XP/equipment/shop budgets; natural acquisition, native rewards and balance outstanding.',
            'environment': 'Source lighting policy and deterministic animation flow; native effects and visual approval outstanding.',
            'narrative': 'Scoped witness/callback conditions and encounter coverage; semantic and native review outstanding.',
            'visual_pixels': 'Pinned pixel comparison, texture and reference-relative composition heuristics only; no native provenance or author approval.'}
FIELDS = {'dialogue_contract': {'plan'}, 'quest_connected': {'plan'}, 'quest_contract': {'plan', 'owner'}, 'map': {'spec', 'built'}, 'quest': {'plan'}, 'event': {'plan'},
          'battle': set(), 'world': {'plan'}, 'collision': {'map'}, 'visual_pixels': {'plan'}, 'narrative': {'plan'}, 'environment': {'plan'}, 'progression': {'plan'}, 'save': {'plan'}, 'native_boot': {'plan'}, 'native_scenario': {'plan'}}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate(manifest):
    if manifest.get('schema') != 1 or not isinstance(manifest.get('name'), str):
        raise ValueError('expected named schema-1 review manifest')
    checks = manifest.get('checks')
    if not isinstance(checks, list) or not checks:
        raise ValueError('nonempty check inventory required')
    seen = set()
    for c in checks:
        if not isinstance(c, dict) or c.get('kind') not in KINDS | OPTIONAL_KINDS:
            raise ValueError('unknown review kind')
        if not isinstance(c.get('id'), str) or not c['id'] or c['id'] in seen:
            raise ValueError('missing or duplicate check ID')
        seen.add(c['id'])
        required = {'kind', 'id'} | FIELDS[c['kind']]
        optional = {'contract'} if c['kind'] == 'battle' else set()
        if not required <= set(c) <= required | optional or any(
                not isinstance(c[k], str) or not c[k] for k in set(c) - {'kind', 'id'}):
            raise ValueError('incorrect check fields: ' + c['id'])
    return checks


def run_tool(script, args, timeout, report=None):
    command = [sys.executable, str(script), *map(str, args)]
    try:
        p = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired as e:
        return dict(status='unverified', command=command, reason='timeout', timeout_seconds=timeout,
                    stdout=(e.stdout or b'').decode(errors='replace') if isinstance(e.stdout, bytes) else e.stdout)
    result = dict(command=command, exit_code=p.returncode, stdout=p.stdout, stderr=p.stderr)
    try:
        result['report'] = json.loads(report.read_text() if report is not None else p.stdout)
    except (OSError, ValueError):
        result['report'] = None
    return result


def state(result, kind):
    if result.get('status') == 'unverified':
        return 'unverified'
    r, code = result.get('report'), result.get('exit_code')
    if kind == 'event':
        # Eventforge's present CLI is textual; successful output has a final beat-sheet summary.
        if code == 1 and 'PROBLEM:' in result.get('stdout', ''):
            return 'failed'
        return 'static_pass' if code == 0 and result.get('stdout', '').strip().endswith('s; ok') else 'unverified'
    if not isinstance(r, dict):
        return 'unverified'
    if kind in ('map', 'forge_qa', 'world'):
        if r.get('status') == 'failed':
            return 'failed'
        if code != 0 or r.get('status') not in ('passed', 'static_pass'):
            return 'unverified'
        if kind == 'map' and (r.get('manual_edits') or r.get('settlement_composition', {}).get('status') == 'review-required'):
            return 'unverified'
        return 'static_pass'
    if kind == 'dialogue_contract':
        if r.get('status') == 'failed' or r.get('changed_inputs'): return 'failed'
        return 'static_pass' if code == 0 and r.get('status') == 'static_pass' and r.get('inputs') and r.get('speaking_paths') and r.get('variants') and r.get('uncovered_paths') == [] and r.get('native_status') == 'unverified' and r.get('literary_acceptance') == 'not_evaluated' else 'unverified'
    if kind == 'quest_connected':
        if r.get('status') == 'failed' or r.get('changed_inputs'): return 'failed'
        return 'static_pass' if code == 0 and r.get('status') == 'static_pass' and r.get('inputs') and r.get('selected') and r.get('review', {}).get('status') == 'static_pass' and r.get('native_status') == 'unverified' else 'unverified'
    if kind == 'quest_contract':
        if code == 1 and r.get('ok') is False and r.get('errors'): return 'failed'
        return 'static_pass' if code == 0 and r.get('ok') is True and r.get('files') and r.get('flags') and r.get('progression_review', {}).get('status') == 'static_pass' and r.get('battle_bindings', {}).get('status') == 'static_pass' and r.get('battle_bindings', {}).get('bindings') else 'unverified'
    if kind == 'quest':
        return 'failed' if r.get('solvable') is False else 'static_pass' if code == 0 and r.get('solvable') is True else 'unverified'
    if kind == 'battle':
        problems = r.get('problems')
        return 'failed' if isinstance(problems, list) and problems else 'static_pass' if code == 0 and problems == [] and r.get('enemy_rows', 0) > 0 and r.get('formations', 0) > 0 else 'unverified'
    if kind == 'battle_tactics':
        if r.get('status') == 'failed':
            return 'failed'
        return 'static_pass' if code == 0 and r.get('status') == 'static_pass' and r.get('native_status') == 'unverified' and r.get('party_comparisons') and r.get('source_hashes') else 'unverified'
    if kind == 'native_boot':
        if r.get('status') == 'failed':
            return 'failed'
        frames = r.get('frames')
        return 'static_pass' if (code == 0 and r.get('status') == 'static_pass' and r.get('native_status') == 'unverified'
            and r.get('boot_status') == 'passed' and r.get('pairing', {}).get('status') == 'paired' and r.get('inputs')
            and isinstance(frames, list) and frames and all(isinstance(f, dict) and f.get('match') is True for f in frames)
            and r.get('gameplay_acceptance') == r.get('save_acceptance') == 'not_evaluated') else 'unverified'
    if kind == 'native_scenario':
        if r.get('status') == 'failed':
            return 'failed'
        if not (code == 0 and r.get('status') == 'static_pass' and r.get('native_status') == 'unverified'
                and r.get('inputs') and r.get('pairing', {}).get('status') == 'paired'
                and r.get('gameplay_acceptance') == r.get('migration_acceptance') == 'not_evaluated'):
            return 'unverified'
        if r.get('mode') == 'title':
            frames = r.get('frames')
            if (isinstance(frames,list) and len(frames)>=4 and len(frames)%2==0
                and all(isinstance(f,dict) and f.get('match') is True for f in frames)
                and {f.get('session') for f in frames}=={0,1} and r.get('timeline')
                and r.get('scenario_status')==r.get('save_status')=='not_evaluated'):
                return 'static_pass'
        elif r.get('mode') == 'existing-save':
            runs = r.get('runs')
            if (r.get('scenario_status')=='passed' and r.get('save_status') in ('passed','not_evaluated')
                and isinstance(runs,list) and len(runs)==2 and all(isinstance(x,dict) and x.get('steps',0)>0 and x.get('images') and x.get('evidence') for x in runs)
                and runs[0]['evidence']==runs[1]['evidence']):
                return 'static_pass'
        return 'unverified'
    if kind == 'save':
        if r.get('status') == 'failed':
            return 'failed'
        return 'static_pass' if code == 0 and r.get('status') == 'static_pass' and r.get('checks') and r.get('inputs') and r.get('contract') and r.get('native_status') == 'unverified' and r.get('migration_acceptance') == 'not_evaluated' else 'unverified'
    if kind == 'progression':
        if r.get('status') == 'failed':
            return 'failed'
        return 'static_pass' if code == 0 and r.get('status') == 'static_pass' and (r.get('budgets') or r.get('equipment') or r.get('routes')) and r.get('inventory') and r.get('inputs') and r.get('native_status') == 'unverified' and r.get('balance_acceptance') == 'not_evaluated' else 'unverified'
    if kind == 'environment':
        if r.get('status') == 'failed':
            return 'failed'
        return 'static_pass' if code == 0 and r.get('status') == 'static_pass' and (r.get('scene_policies') or r.get('maps')) and r.get('inputs') and r.get('native_status') == 'unverified' and r.get('visual_acceptance') == 'not_evaluated' else 'unverified'
    if kind == 'narrative':
        if r.get('status') == 'failed':
            return 'failed'
        return 'static_pass' if code == 0 and r.get('status') == 'static_pass' and r.get('contracts') and r.get('inputs') and r.get('native_status') == 'unverified' and r.get('author_acceptance') == 'not_evaluated' else 'unverified'
    if kind == 'visual_pixels':
        if r.get('status') == 'failed':
            return 'failed'
        return 'static_pass' if code == 0 and r.get('status') == 'static_pass' and r.get('checks') and r.get('inputs') and r.get('native_status') == 'unverified' and r.get('visual_acceptance') == 'not_evaluated' else 'unverified'
    if kind == 'collision':
        if not isinstance(r.get('findings'), list) or not isinstance(r.get('missed_known'), list):
            return 'unverified'
        if r['missed_known'] or any(f.get('cls') == 'confirmed' for f in r['findings']):
            return 'failed'
        return 'unverified' if code != 0 or r['findings'] else 'static_pass'
    raise ValueError(kind)


def worst(states):
    return 'failed' if 'failed' in states else 'unverified' if 'unverified' in states else 'static_pass'


def check_one(c, timeout, work):
    kind = c['kind']; results = []
    inputs = {}
    def path(key):
        p = Path(c[key]); p = p if p.is_absolute() else ROOT / p
        if p.is_file():
            inputs[str(p)] = digest(p)
        elif p.is_dir():
            for f in sorted(p.rglob('*')):
                if f.is_file(): inputs[str(f)] = digest(f)
        else:
            raise FileNotFoundError(p)
        return p
    def run(script, args, k, report=None):
        res = run_tool(HERE / script, args, timeout, report)
        res['status'] = state(res, k); results.append(res)
    try:
        if kind == 'map':
            spec, built = path('spec'), path('built')
            for required in ('map.txt', 'metatiles.tsv', 'shapes.tsv'):
                if not (built / required).is_file(): raise FileNotFoundError(built / required)
            rep = work / 'qa.json'
            run('map_factory/forge_qa.py', [spec, '--maps-only', '--json', rep], 'forge_qa', rep)
            run('map_factory/mapfab.py', ['check', spec, '--out', built], 'map')
        elif kind == 'quest':
            plan = path('plan')
            # Bind every referenced floor spec, not just the puzzle manifest.
            for v in json.loads(plan.read_text())['floors'].values():
                f = (plan.parent / v).resolve(); inputs[str(f)] = digest(f)
            run('quest/solve.py', [plan], kind)
        elif kind == 'quest_connected':
            plan=path('plan'); rep=work/'connected.json'
            run('quest/quest_factory.py',['connected',plan,ROOT,'--json',rep],kind,rep)
            for f,h in (results[-1].get('report') or {}).get('inputs',{}).items(): inputs[f]=h
            if any(not Path(f).is_file() or digest(Path(f)) != h for f,h in inputs.items()): results[-1]['status']='failed'
        elif kind == 'quest_contract':
            plan=path('plan'); rep=work/'quest.json'
            if c['owner'] not in ('gpt','claude'): raise ValueError('invalid owner')
            run('quest/quest_factory.py',['check',plan,ROOT,'--owner',c['owner'],'--json',rep],kind,rep)
            for f,h in (results[-1].get('report') or {}).get('battle_bindings',{}).get('inputs',{}).items(): inputs[f]=h
        elif kind == 'event':
            run('scene/eventforge.py', ['check', path('plan')], kind)
        elif kind == 'battle':
            run('battleforge/battleforge.py', ['allocate'], kind)
            if 'contract' in c:
                run('battleforge/battleforge.py', ['tactics', path('contract')], 'battle_tactics')
                for name, value in (results[-1].get('report') or {}).get('source_hashes', {}).items():
                    f = ROOT / name
                    inputs[str(f)] = value
        elif kind == 'world':
            run('worldforge/worldforge.py', ['sites', path('plan')], kind)
            for name, value in (results[-1].get('report') or {}).get('resource_hashes', {}).items():
                inputs[str(ROOT / name)] = value
        elif kind == 'native_boot':
            plan = path('plan'); rep = work / 'boot.json'
            run('native_boot.py', [plan, '--out', work / 'frames', '--report', rep], kind, rep)
            for f, h in (results[-1].get('report') or {}).get('inputs', {}).items():
                inputs[f] = h
        elif kind == 'native_scenario':
            plan = path('plan'); rep = work / 'scenario.json'
            run('native_scenario.py', [plan, '--out', work / 'frames', '--report', rep], kind, rep)
            for f, h in (results[-1].get('report') or {}).get('inputs', {}).items():
                inputs[f] = h
        elif kind == 'save':
            plan = path('plan'); rep = work / 'save.json'
            run('saveforge.py', [plan, '--out', rep], kind, rep)
            for f, h in (results[-1].get('report') or {}).get('inputs', {}).items():
                inputs[f] = h
        elif kind == 'progression':
            plan = path('plan'); rep = work / 'progression.json'
            run('progressionforge.py', [plan, '--out', rep], kind, rep)
            for f, h in (results[-1].get('report') or {}).get('inputs', {}).items():
                inputs[f] = h
        elif kind == 'environment':
            plan = path('plan'); rep = work / 'environment.json'
            run('environmentforge.py', [plan, '--out', rep], kind, rep)
            for f, h in (results[-1].get('report') or {}).get('inputs', {}).items():
                inputs[f] = h
        elif kind == 'dialogue_contract':
            plan = path('plan'); rep = work/'dialogue-contract.json'
            run('narrativeforge.py', ['dialogue-contract', plan, '--out', rep], kind, rep)
            for f,h in (results[-1].get('report') or {}).get('inputs', {}).items(): inputs[f]=h
            if any(not Path(f).is_file() or digest(Path(f)) != h for f,h in inputs.items()): results[-1]['status']='failed'
        elif kind == 'narrative':
            plan = path('plan'); rep = work / 'narrative.json'
            run('narrativeforge.py', [plan, '--out', rep], kind, rep)
            for f, h in (results[-1].get('report') or {}).get('inputs', {}).items():
                inputs[f] = h
        elif kind == 'visual_pixels':
            plan = path('plan'); rep = work / 'pixels.json'
            run('visualforge.py', [plan, '--out', rep], kind, rep)
            for f, h in (results[-1].get('report') or {}).get('inputs', {}).items():
                inputs[f] = h
        elif kind == 'collision':
            rep = work / 'ashcol.json'
            run('../qa/collision/ashcol.py', ['audit', c['map'], '--json', rep], kind, rep)
    except (OSError, ValueError, KeyError) as e:
        results.append(dict(status='unverified', reason=str(e)))
    return dict(id=c['id'], kind=kind, status=worst([r['status'] for r in results]),
                coverage=COVERAGE[kind], inputs=inputs, results=results)


def git_identity():
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=ROOT)
    return dict(head=git('rev-parse', 'HEAD').decode().strip(),
                tracked_diff_sha256=hashlib.sha256(git('diff', '--binary', 'HEAD')).hexdigest(),
                dirty_paths=git('status', '--porcelain', '--untracked-files=normal').decode().splitlines(),
                untracked_hashes={p: digest(ROOT / p) for p in git('ls-files', '--others', '--exclude-standard', '-z').decode().split('\0') if p and (ROOT / p).is_file()})


def review(manifest, timeout):
    checks = validate(manifest); before = git_identity(); results = []
    with tempfile.TemporaryDirectory(prefix='forge-review-') as tmp:
        for i, c in enumerate(checks):
            work = Path(tmp) / str(i); work.mkdir()
            results.append(check_one(c, timeout, work))
    after = git_identity()
    missing = sorted(KINDS - {c['kind'] for c in checks})
    changed_inputs = sorted({p for r in results for p,h in r['inputs'].items()
                             if not Path(p).is_file() or digest(Path(p)) != h})
    static_status = worst([r['status'] for r in results] + (['unverified'] if missing or before != after or changed_inputs else []))
    return dict(schema=1, name=manifest['name'], static_status=static_status, source_before=before, source_after=after,
                missing_check_kinds=missing, changed_inputs=changed_inputs, checks=results,
                native_status='unverified', author_acceptance='not_evaluated', release_status='not_evaluated',
                note='Independent regression samples, not proof of linked feature integration. No native, visual or natural acceptance.')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('manifest', type=Path)
    p.add_argument('--out', required=True, type=Path); p.add_argument('--timeout', type=int, default=45)
    a = p.parse_args(argv)
    if not 1 <= a.timeout <= 600: p.error('timeout must be 1..600 seconds per command')
    try:
        r = review(json.loads(a.manifest.read_text()), a.timeout)
    except (OSError, ValueError) as e:
        p.error(str(e))
    r['manifest_sha256'] = digest(a.manifest)
    a.out.write_text(json.dumps(r, indent=2)+'\n')
    print(json.dumps({k:r[k] for k in ('static_status','missing_check_kinds','native_status','author_acceptance')}, indent=2))
    for c in r['checks']: print(c['id'], c['status'])
    return {'static_pass':0,'failed':1,'unverified':2}[r['static_status']]


if __name__ == '__main__':
    sys.exit(main())
