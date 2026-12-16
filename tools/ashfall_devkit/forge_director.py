#!/usr/bin/env python3
"""Dependency-aware, read-only Forge Review orchestration against a stable source checkout.

This orchestrates existing typed adapters, not arbitrary commands or cached
receipts. Dependencies describe execution ordering, not semantic equivalence
of assets or gameplay. Native, editor and author gates remain explicit until
proper adapters exist. No installation or release operation is provided.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import forge_review as review
import director_artifacts as artifacts
import director_native

GATES = {'editor_registration', 'native', 'visual', 'author'}
OPTIONAL_GATES = {'native_diagnostic'}
STATUSES = {'static_pass', 'failed', 'unverified', 'blocked'}
# First tool-only round followed this gameplay source checkpoint. Updating the
# freeze baseline requires an explicit policy decision, not a workflow flag.
FREEZE_BASE = 'c22cd4ba3be93346a66936657c9ce1189edefa69'
CONTENT_POLICY = Path('docs/forge-director-content-policy.json')


def content_policy(root):
    # Absence preserves historical behavior. A committed, explicit author
    # decision is required to transition; no per-run manifest/CLI override.
    path = root / CONTENT_POLICY
    if not path.exists():
        return {'mode': 'hold', 'policy_sha256': None}
    raw = path.read_bytes()
    data = json.loads(raw)
    if (not isinstance(data, dict) or set(data) != ({'schema', 'mode', 'historical_freeze_base', 'authority', 'approved_games_tree'} if data.get('mode') == 'remediation_hold' else {'schema', 'mode', 'historical_freeze_base', 'authority'})
            or type(data['schema']) is not int or data['schema'] != 1
            or data['mode'] not in ('hold', 'local_content_development', 'remediation_hold')
            or data['historical_freeze_base'] != FREEZE_BASE
            or not isinstance(data['authority'], str) or not data['authority'].strip()):
        raise ValueError('invalid committed Forge Director content policy')
    result = {'mode': data['mode'], 'policy_sha256': hashlib.sha256(raw).hexdigest()}
    if data['mode'] == 'remediation_hold':
        approved = data['approved_games_tree']
        if not isinstance(approved, str) or not re.fullmatch(r'[0-9a-f]{40}', approved):
            raise ValueError('invalid committed remediation tree')
        result['approved_games_tree'] = approved
    return result


def validate(manifest):
    if (not isinstance(manifest, dict) or not {'schema', 'name', 'stages'} <= set(manifest) <= {'schema', 'name', 'stages', 'profile'}
            or type(manifest['schema']) is not int or manifest['schema'] != 1
            or not isinstance(manifest['name'], str) or not manifest['name'].strip()):
        raise ValueError('expected named schema-1 director workflow')
    if manifest.get('profile', 'legacy') not in ('legacy', 'full_sdk'):
        raise ValueError('unknown director coverage profile')
    stages = manifest['stages']
    if not isinstance(stages, list) or not stages:
        raise ValueError('nonempty stage list required')
    by_id = {}
    gates = {}
    for stage in stages:
        if not isinstance(stage, dict) or set(stage) not in (
                {'id', 'depends_on', 'check'}, {'id', 'depends_on', 'gate'}, {'id', 'depends_on', 'generate'}):
            raise ValueError('each stage must contain id, depends_on and exactly one typed check, generation or gate')
        key = stage['id']
        if not isinstance(key, str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}', key) or key in by_id:
            raise ValueError('invalid or duplicate stage ID')
        deps = stage['depends_on']
        if (not isinstance(deps, list) or any(not isinstance(d, str) for d in deps)
                or len(set(deps)) != len(deps) or key in deps):
            raise ValueError('invalid dependencies: ' + key)
        if 'check' in stage:
            c = stage['check']
            if not isinstance(c, dict) or 'id' in c or not isinstance(c.get('kind'), str):
                raise ValueError('stage check must be typed and cannot supply its own ID')
            review.validate({'schema': 1, 'name': key, 'checks': [dict(c, id=key)]})
        elif 'generate' in stage:
            artifacts.validate_generation(stage['generate'])
        else:
            g = stage['gate']
            if not isinstance(g, str) or g not in GATES | OPTIONAL_GATES or g in gates:
                raise ValueError('unknown or duplicate deferred gate')
            gates[g] = key
        by_id[key] = stage
    for stage in stages:
        if set(stage['depends_on']) - by_id.keys():
            raise ValueError('unknown dependency: ' + stage['id'])
        artifacts.validate_links(stage, by_id)
    order = []
    remaining = set(by_id)
    while remaining:
        ready = [s for s in stages if s['id'] in remaining and not (set(s['depends_on']) & remaining)]
        if not ready:
            raise ValueError('dependency cycle')
        for stage in ready:
            order.append(stage)
            remaining.remove(stage['id'])
    ancestors = {}
    for stage in order:
        deps = stage['depends_on']
        ancestors[stage['id']] = set(deps).union(*(ancestors[d] for d in deps))
    # Full-pipeline gates must be ordered after the relevant upstream evidence.
    checks = {s['id'] for s in stages if 'check' in s or 'generate' in s}
    maps = {s['id'] for s in stages if s.get('check', {}).get('kind') == 'map'}
    required = {'editor_registration': maps, 'native': checks | ({gates['editor_registration']} if 'editor_registration' in gates else set()),
                'visual': {gates['native']} if 'native' in gates else set(),
                'author': {gates['visual']} if 'visual' in gates else set()}
    for gate, key in gates.items():
        if gate == 'native_diagnostic':
            kinds = {by_id[d].get('check', {}).get('kind') for d in by_id[key]['depends_on']}
            if not director_native.KINDS <= kinds:
                raise ValueError('native diagnostic gate requires direct boot and scenario dependencies')
            continue
        if not required[gate] <= ancestors[key]:
            raise ValueError('gate lacks required upstream dependencies: ' + gate)
    return order


def source_identity():
    identity = review.git_identity()
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=review.ROOT, text=True).strip()
    identity['games_tree'] = git('rev-parse', 'HEAD:games')
    identity['frozen_games_tree'] = git('rev-parse', FREEZE_BASE + ':games')
    identity['content_policy'] = content_policy(review.ROOT)
    # Fail closed if policy exists only as an untracked/ignored working file.
    if identity['content_policy']['policy_sha256'] is not None:
        committed = subprocess.check_output(['git', 'show', 'HEAD:' + str(CONTENT_POLICY)], cwd=review.ROOT)
        if hashlib.sha256(committed).hexdigest() != identity['content_policy']['policy_sha256']:
            raise ValueError('content policy must match committed HEAD')
    return identity


def input_changes(inputs):
    changed = []
    for name, value in inputs.items():
        p = Path(name)
        try:
            if not p.is_file() or review.digest(p) != value:
                changed.append(name)
        except OSError:
            changed.append(name)
    return sorted(changed)


def execute(manifest, timeout=45, artifact_dir=None):
    order = validate(manifest)
    generated = any('generate' in s for s in order)
    if (generated or any(s.get('gate') == 'native_diagnostic' for s in order)) and artifact_dir is None:
        raise ValueError('generation or native diagnostic gate requires a new external artifact directory')
    if artifact_dir is not None:
        artifact_dir = Path(artifact_dir).resolve()
        if artifact_dir.is_relative_to(review.ROOT.resolve()) or artifact_dir.exists():
            raise ValueError('artifact directory must be new and outside source checkout')
        artifact_dir.mkdir(parents=True, exist_ok=False)
    profile = manifest.get('profile', 'legacy')
    required_kinds = review.KINDS | review.OPTIONAL_KINDS if profile == 'full_sdk' else review.KINDS
    missing_kinds = sorted(required_kinds - {s['check']['kind'] for s in order if 'check' in s})
    missing_gates = sorted(GATES - {s['gate'] for s in order if 'gate' in s})
    before = source_identity()
    preflight = []
    if before['dirty_paths']:
        preflight.append('source checkout is dirty; commit the tool changes before running')
    if (before.get('content_policy', {}).get('mode', 'hold') == 'hold'
            and before['games_tree'] != before['frozen_games_tree']):
        preflight.append('game source tree differs from the content-freeze baseline')
    policy = before.get('content_policy', {})
    if policy.get('mode') == 'remediation_hold' and before['games_tree'] != policy.get('approved_games_tree'):
        preflight.append('game tree differs from the committed remediation checkpoint; review scoped repairs before re-pinning')
    rows = {}
    inputs = {}
    produced = {}
    directories = {}
    native_work = {}
    def artifact_changes():
        changed = []
        for path, saved in directories.items():
            try:
                if artifacts.inventory(path) != saved: changed.append(path)
            except (OSError, ValueError):
                changed.append(path)
        return changed
    invalidated = set()
    source_changed = False
    with tempfile.TemporaryDirectory(prefix='forge-director-') as tmp:
        for i, stage in enumerate(order):
            key = stage['id']; deps = stage['depends_on']
            row = {'id': key, 'depends_on': deps, 'kind': stage.get('gate', (stage.get('check') or stage.get('generate') or {}).get('kind'))}
            bad_deps = [d for d in deps if rows[d]['status'] != 'static_pass']
            invalidated.update(input_changes(inputs)); invalidated.update(artifact_changes())
            source_changed |= source_identity() != before
            if preflight or source_changed or invalidated:
                row.update(status='blocked', reason='preflight or evidence identity failed')
            elif bad_deps:
                row.update(status='blocked', reason='prerequisite not passed', blocked_by=bad_deps)
            elif stage.get('gate') == 'native_diagnostic':
                try:
                    joined = director_native.verify(deps, rows, native_work, before)
                    row.update(status='static_pass', diagnostic=joined)
                except (ValueError, KeyError, TypeError, IndexError, OSError) as exc:
                    row.update(status='failed', reason=str(exc))
            elif 'gate' in stage and profile == 'full_sdk' and (missing_kinds or missing_gates):
                row.update(status='blocked', reason='full SDK coverage incomplete')
            elif 'gate' in stage:
                row.update(status='unverified', reason='no live adapter for this gate; no receipt accepted')
            else:
                work = (artifact_dir / key if artifact_dir is not None else Path(tmp) / str(i)); work.mkdir()
                try:
                    if 'generate' in stage:
                        result = artifacts.run(artifacts.resolve(stage['generate'], produced), timeout, work)
                        if result.get('status') == 'static_pass':
                            out = result.get('artifacts', {})
                            if set(out) != artifacts.OUTPUTS[stage['generate']['kind']]:
                                raise ValueError('generation artifact inventory mismatch')
                            for path in out.values():
                                p = Path(path).resolve()
                                if not p.is_relative_to(work.resolve()): raise ValueError('generated artifact escaped stage directory')
                                snap = artifacts.inventory(p)
                                if any(result['inputs'].get(f) != h for f,h in snap.items()): raise ValueError('generated artifact fingerprint mismatch')
                                if p.is_dir(): directories[str(p)] = snap
                            produced[key] = out
                    else:
                        result = review.check_one(dict(artifacts.resolve(stage['check'], produced), id=key), timeout, work)
                        if stage['check']['kind'] in director_native.KINDS and artifact_dir is not None and result.get('status') == 'static_pass':
                            native_work[key] = work
                            directories[str(work)] = artifacts.inventory(work)
                except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
                    result = dict(status='unverified', inputs={}, reason=str(exc))
                status = result.get('status') if isinstance(result, dict) else None
                evidence = result.get('inputs') if isinstance(result, dict) else None
                if (not isinstance(status, str) or status not in STATUSES - {'blocked'}
                        or not isinstance(evidence, dict) or any(
                            not isinstance(k, str) or not isinstance(v, str)
                            or not re.fullmatch(r'[0-9a-f]{64}', v) for k, v in evidence.items())):
                    row.update(status='unverified', reason='malformed adapter result')
                else:
                    row.update(status=status, evidence=result)
                    for name, value in evidence.items():
                        p = str(Path(name).resolve())
                        if p in inputs and inputs[p] != value:
                            invalidated.add(p)
                        inputs[p] = value
                    invalidated.update(input_changes(inputs)); invalidated.update(artifact_changes())
                    source_changed |= source_identity() != before
                    if invalidated or source_changed:
                        row['observed_status'] = status
                        row.update(status='unverified', reason='source or input changed during execution')
            rows[key] = row
    after = source_identity()
    invalidated.update(input_changes(inputs)); invalidated.update(artifact_changes())
    source_changed |= after != before
    for row in rows.values():
        evidence = row.get('evidence', {}).get('inputs', {})
        if row['status'] == 'static_pass' and (source_changed or (row['kind'] == 'native_diagnostic' and invalidated) or
                (row['id'] in native_work and str(native_work[row['id']]) in invalidated) or
                any(str(Path(p).resolve()) in invalidated for p in evidence) or
                any(p in invalidated for p in produced.get(row['id'], {}).values()) or
                any(rows[d]['status'] != 'static_pass' for d in row['depends_on'])):
            row['observed_status'] = 'static_pass'
            row.update(status='unverified', reason='source or input no longer matches recorded evidence')
    checks = [rows[s['id']]['status'] for s in order if 'check' in s or 'generate' in s]
    static_status = ('failed' if 'failed' in checks else 'unverified'
                     if not checks or any(s != 'static_pass' for s in checks) or missing_kinds
                     or preflight or source_changed or invalidated else 'static_pass')
    native_diagnostic = next((r for r in rows.values() if r['kind'] == 'native_diagnostic'), None)
    # This gate's result must not promote the broader native or release gate.
    scoped_status = ('passed' if native_diagnostic and native_diagnostic['status'] == 'static_pass' and not invalidated and not source_changed
                     else 'failed' if native_diagnostic and native_diagnostic['status'] == 'failed' else 'unverified')
    return {'schema': 1, 'name': manifest['name'], 'freeze_base': FREEZE_BASE,
            'source_before': before, 'source_after': after, 'source_changed': source_changed,
            'preflight_problems': preflight, 'changed_inputs': sorted(invalidated),
            'profile': profile, 'required_static_kinds': sorted(required_kinds),
            'missing_static_kinds': missing_kinds, 'missing_gates': missing_gates,
            'static_status': static_status, 'pipeline_status': 'failed' if static_status == 'failed' or preflight or scoped_status == 'failed' else 'unverified',
            'native_diagnostic_status': scoped_status,
            'native_status': 'unverified', 'author_acceptance': 'not_evaluated',
            'release_status': 'not_evaluated', 'stages': list(rows.values()),
            'artifact_directory': str(artifact_dir) if artifact_dir else None,
            'note': 'Typed generation, static review, and optional shared-build native diagnostics; no feature-wide, author, or release acceptance.'}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--artifacts', type=Path, help='new external directory for generated artifacts and stage evidence')
    parser.add_argument('--timeout', type=int, default=45)
    args = parser.parse_args(argv)
    if not 1 <= args.timeout <= 600:
        parser.error('timeout must be 1..600 seconds per command')
    try:
        target = args.out.resolve()
        if target.is_relative_to(review.ROOT.resolve()) or target.exists():
            raise ValueError('report must be a new file outside the source checkout')
        raw = args.manifest.read_bytes()
        result = execute(json.loads(raw), args.timeout, args.artifacts)
        import hashlib
        result['manifest_sha256'] = hashlib.sha256(raw).hexdigest()
        if args.manifest.read_bytes() != raw:
            result['manifest_changed'] = True
            if result['pipeline_status'] != 'failed':
                result['pipeline_status'] = 'unverified'
            if result['static_status'] != 'failed':
                result['static_status'] = 'unverified'
            if result['native_diagnostic_status'] == 'passed':
                result['native_diagnostic_status'] = 'unverified'
        with target.open('x') as out:
            json.dump(result, out, indent=2); out.write('\n')
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        parser.error(str(e))
    for row in result['stages']:
        print(row['id'], row['status'])
    print('pipeline:', result['pipeline_status'])
    return 1 if result['pipeline_status'] == 'failed' else 2


if __name__ == '__main__':
    sys.exit(main())
