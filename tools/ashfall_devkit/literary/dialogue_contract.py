"""Bind Eventforge plan dialogue to complete modeled source paths, read-only.

This does not prove branch feasibility, choreography, literary quality or native
execution. A silent early return may be explicitly inventoried; other paths
must be covered by at least one plan and every plan variant must match in full.
"""
import argparse
import json
from pathlib import Path
import subprocess

from . import review as r, trace


def compare(source, receipts, silent_returns):
    errors = []
    actual = {}
    silent = []
    if source.get('status') != 'ordered_candidates' or source.get('gaps') or not source.get('paths'):
        errors.append('source trace incomplete or unresolved')
    for i, p in enumerate(source.get('paths', [])):
        seq = [(s.get('context'), s.get('actor')) for s in p['steps'] if s['kind'] == 'dialogue']
        answers = [s.get('answer') for s in p['steps'] if s['kind'] == 'menu_response']
        if p.get('gaps') or any(not all(s) for s in seq) or any(a not in ('yes','no') for a in answers):
            errors.append(f'unresolved source path {i}')
        if not seq:
            if p.get('returned') is not True or any(s['kind'] == 'menu_response' for s in p['steps']):
                errors.append(f'non-dialogue path {i} is not a silent return')
            silent.append(i)
        else:
            actual[i] = (seq, answers)
    if len(silent) != silent_returns:
        errors.append(f'silent return count changed: expected {silent_returns}, got {len(silent)}')
    covered = set()
    variants = []
    if not receipts or not actual:
        errors.append('nonempty source dialogue and plan inventory required')
    for e in receipts:
        if e.get('status') != 'static_pass' or not e.get('paths'):
            errors.append(f'Eventforge plan failed or empty: {e["plan"]}')
        for p in e.get('paths', []):
            seq = [(d.get('context'), d.get('speaker')) for d in p['dialogue']]
            if any(not isinstance(key, (list, tuple)) or len(key) != 2 for key in p['branch']):
                errors.append(f'invalid Eventforge branch identity: {e["plan"]}')
                continue
            answers = [answer for _, answer in p['branch']]
            matches = [i for i, a in actual.items() if seq and all(all(s) for s in seq) and all(v in ('yes','no') for v in answers) and (seq, answers) == a]
            covered.update(matches)
            if not matches:
                errors.append(f'no full dialogue match: {e["plan"]} branch {p["branch"]}')
            variants.append(dict(plan=e['plan'], branch=p['branch'], messages=len(seq), answers=answers, matching_source_paths=matches))
    missing = sorted(set(actual) - covered)
    if missing:
        errors.append(f'uncovered speaking source paths: {missing}')
    return dict(status='failed' if errors else 'static_pass', errors=errors,
                source_paths=len(source.get('paths', [])), silent_paths=silent,
                speaking_paths=sorted(actual), uncovered_paths=missing, variants=variants,
                scope='Exact full dialogue IDs, actor order and ordered modeled yes/no answers only. Identical dialogue on multiple paths is not proof of condition or route equivalence.')


def evaluate(plan_path, root=r.ROOT):
    root = Path(root).resolve()
    plan_path = Path(plan_path).resolve()
    plan_raw = plan_path.read_bytes()
    plan_hash = r.filehash(plan_path)
    plan = json.loads(plan_raw)
    required={'schema', 'name', 'scene', 'function', 'event_plans', 'silent_returns', 'silent_reason'}
    native_scene=plan.get('native_scene')
    if (set(plan)-{'native_scene'} != required
            or ('native_scene' in plan and (not isinstance(native_scene,str) or not native_scene.startswith('SceneId_') or len(native_scene)<=8))
            or type(plan['schema']) is not int or plan['schema'] != 1
            or any(not isinstance(plan[k], str) or not plan[k].strip() for k in ('name','scene','function','silent_reason'))
            or type(plan['silent_returns']) is not int or plan['silent_returns'] < 0
            or not isinstance(plan['event_plans'], list) or not plan['event_plans']
            or any(not isinstance(p,str) or not p for p in plan['event_plans'])):
        raise ValueError('invalid dialogue contract')
    events = [(root / p).resolve() for p in plan['event_plans']]
    if len(set(events)) != len(events) or any(not p.is_relative_to(root) or not p.is_file() for p in events):
        raise ValueError('duplicate or unavailable local Eventforge plan')
    before = subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
    pinned = {str(p):r.filehash(p) for p in events}
    pinned[str(plan_path)] = plan_hash
    report = trace.audit(root, [(plan['scene'], plan['function'])], events, native_scene=native_scene)
    result = compare(report['traces'][0], report['eventforge'], plan['silent_returns'])
    inputs = {str(root / p): h for p,h in report['inputs'].items()}
    inputs.update(pinned)
    inputs[str(Path(__file__).resolve())] = r.filehash(Path(__file__))
    after = subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip()
    changed = [p for p,h in inputs.items() if not Path(p).is_file() or r.filehash(Path(p)) != h]
    if before != after or changed:
        result['status']='failed';result['errors'].append('source identity changed during review')
    return dict(**result,schema=1,source_commit=before,scene=plan['scene'],function=plan['function'],inputs=inputs,
                silent_reason=plan['silent_reason'],changed_inputs=changed,native_status='unverified',literary_acceptance='not_evaluated',
                native_scene=native_scene, scene_bindings=[dict(plan=e['plan'],**e['scene_binding']) for e in report['eventforge']],
                scene_binding_status=('static_pass' if all(e['scene_binding']['status']=='static_pass' for e in report['eventforge']) else 'failed') if native_scene else 'unverified')


def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('plan',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args(argv)
    try:
        result=evaluate(a.plan)
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as e:
        result=dict(status='failed',errors=[str(e)],native_status='unverified',literary_acceptance='not_evaluated')
    a.out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    return int(result['status']!='static_pass')
