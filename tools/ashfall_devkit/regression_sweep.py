#!/usr/bin/env python3
"""Bounded, offline SDK host-test sweep. No gameplay or remote operations.

Each shard is collected and executed separately. A timeout, collection error,
missing/inconsistent XML or skip prevents a complete-green result. Logs and
receipts are external to the checkout; this is not CI or native certification.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
FREEZE_BASE = 'c22cd4ba3be93346a66936657c9ce1189edefa69'


def identity(root, baseline=FREEZE_BASE):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root, text=True).strip()
    return dict(head=git('rev-parse', 'HEAD'), games=git('rev-parse', 'HEAD:games'),
                baseline=baseline,
                frozen_games=git('rev-parse', baseline + ':games'),
                dirty=git('status', '--porcelain', '--untracked-files=normal'))


def shards(root):
    base = root / 'tools/ashfall_devkit'
    groups = {'sdk': sorted(base.glob('test_*.py'))}
    for name in ('battleforge', 'quest', 'scene', 'worldforge'):
        groups[name] = [base / name]
    # Separate historical runner tests from native harness and map-heavy suites.
    groups['runner'] = sorted((base / 'runner').glob('test_*.py'))
    groups['headless'] = [base / 'runner/headless']
    maps = sorted((base / 'map_factory').glob('test_*.py'))
    for i in range(4):
        groups[f'map-{i+1}'] = maps[i::4]
    groups['collision'] = [root / 'tools/qa/collision/tests']
    return {k: [str(p.relative_to(root)) for p in paths] for k, paths in groups.items()}


def run_command(args, root, log, timeout, env=None):
    start = time.monotonic()
    with log.open('wb') as out:
        p = subprocess.Popen(args, cwd=root, stdout=out, stderr=subprocess.STDOUT,
                             start_new_session=True, env=env)
        try:
            code = p.wait(timeout=timeout)
            timed_out = False
        except subprocess.TimeoutExpired:
            timed_out = True
            os.killpg(p.pid, signal.SIGTERM)
            try:
                p.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            code = p.returncode
    return {'command': args, 'exit': code, 'timeout': timed_out,
            'seconds': round(time.monotonic()-start, 3), 'log': log.name,
            'sha256': hashlib.sha256(log.read_bytes()).hexdigest()}


def receipt_id(node):
    # Pytest JUnit xunit2 encodes the module/class as classname and the final
    # function plus parameter suffix as name. Do not split parameter contents.
    address, bracket, params = node.partition('[')
    parts = address.split('::')
    if len(parts) < 2 or not parts[0].endswith('.py'):
        raise ValueError(f'unsupported collected node ID: {node}')
    module = parts[0][:-3].replace('/', '.')
    return ('.'.join([module, *parts[1:-1]]), parts[-1] + bracket + params)


def fixture_identity(path):
    if path is None:
        return None
    path = Path(path).resolve()
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=path, text=True).strip()
    if Path(git('rev-parse', '--show-toplevel')).resolve() != path:
        raise ValueError('fixture tree must be a Git checkout root')
    dirty = git('status', '--porcelain', '--untracked-files=normal')
    if dirty:
        raise ValueError('fixture tree must be clean')
    for rel in ('games/tbs/src/field/scenes.s', 'tools/ashfall_qa/flag_registry.py'):
        if not (path / rel).is_file():
            raise ValueError(f'fixture tree missing {rel}')
    return dict(path=str(path), head=git('rev-parse', 'HEAD'), tree=git('rev-parse', 'HEAD^{tree}'))


def classify(collected, collect, run, xml, node_ids=None):
    """Use completed JUnit cases only, never infer counts from progress dots."""
    result = dict(collected=collected, passed=0, failed=0, errors=0, skipped=0, recorded=0)
    if collect['exit'] != 0 or collect['timeout'] or collected <= 0:
        return dict(result, status='unverified', reason='collection incomplete')
    if run is None:
        return dict(result, status='unverified', reason='execution absent')
    try:
        cases = ET.parse(xml).getroot().findall('.//testcase')
    except (OSError, ET.ParseError):
        return dict(result, status='unverified', reason='missing or invalid JUnit receipt')
    for case in cases:
        if case.find('error') is not None:
            result['errors'] += 1
        elif case.find('failure') is not None:
            result['failed'] += 1
        elif case.find('skipped') is not None:
            result['skipped'] += 1
        else:
            result['passed'] += 1
    result['recorded'] = len(cases)
    if result['errors'] or result['failed']:
        return dict(result, status='failed', reason='reported test failure or error')
    if node_ids is not None:
        try:
            expected = Counter(receipt_id(n) for n in node_ids)
        except ValueError:
            return dict(result, status='unverified', reason='unsupported collection identity')
        observed = Counter((c.get('classname'), c.get('name')) for c in cases)
        if expected != observed or any(v != 1 for v in expected.values()):
            return dict(result, status='unverified', reason='JUnit identity mismatch')
    if run['timeout'] or run['exit'] != 0 or len(cases) != collected or result['skipped']:
        return dict(result, status='unverified', reason='execution incomplete, count mismatch or skipped test')
    return dict(result, status='pass')


def baseline_identity(root, checkpoint=None):
    """Keep the old freeze default; active work requires an exact clean HEAD."""
    if checkpoint is not None and not re.fullmatch(r'[0-9a-f]{40}', checkpoint):
        raise ValueError('active checkpoint must be a full lowercase commit ID')
    try:
        before = identity(root, checkpoint or FREEZE_BASE)
    except subprocess.CalledProcessError as exc:
        raise ValueError('baseline gameplay tree unavailable; supply the verified active --checkpoint') from exc
    if before['dirty'] or before['games'] != before['frozen_games']:
        raise ValueError('clean checkout with matching baseline gameplay tree required')
    if checkpoint is not None and before['head'] != checkpoint:
        raise ValueError('active checkpoint must match HEAD exactly')
    return before


def sweep(root, out, timeout, selected, fixture=None, checkpoint=None):
    before = baseline_identity(root, checkpoint)
    # Make the documented current-checkout fixture opt-in, and pin its Git
    # identity. A missing historical fixture stays explicitly unverified.
    env = os.environ.copy()
    env.pop('PYTEST_ADDOPTS', None)  # prevent hidden -k/-m/deselection
    env.pop('PYTEST_CURRENT_TEST', None)
    if env.get('ASHFALL_ROOT') and Path(env['ASHFALL_ROOT']).resolve() != root.resolve():
        raise ValueError('ASHFALL_ROOT points outside the checked source')
    fixture_path = fixture or env.get('ASHFALL_TREE')
    if fixture_path is None and Path('/home/claude/native245').is_dir():
        fixture_path = '/home/claude/native245'
    fixture_before = fixture_identity(fixture_path)
    if fixture_before:
        env['ASHFALL_TREE'] = fixture_before['path']
    groups = shards(root)
    if not selected:
        selected = list(groups)
    if len(set(selected)) != len(selected) or set(selected) - groups.keys():
        raise ValueError('unknown or duplicate shard')
    rows = []
    for name in selected:
        paths = groups[name]
        prefix = [sys.executable, '-m', 'pytest', '-q', '-p', 'no:cacheprovider']
        cl = out / (name + '-collect.log')
        collect = run_command(prefix + ['--collect-only', *paths], root, cl, timeout, env)
        ids = re.findall(r'^tools/[^\n]+::[^\n]+$', cl.read_text(errors='replace'), re.M)
        xml = out / (name + '.xml')
        run = None
        if collect['exit'] == 0 and not collect['timeout'] and ids:
            run = run_command(prefix + ['--junitxml=' + str(xml), *paths], root, out / (name + '.log'), timeout, env)
        row = dict(name=name, paths=paths, collection=collect, execution=run,
                   **classify(len(ids), collect, run, xml, ids))
        if xml.is_file():
            row['receipt_sha256'] = hashlib.sha256(xml.read_bytes()).hexdigest()
        rows.append(row)
        print(name, row['status'], row['passed'], '/', row['collected'], flush=True)
    after = identity(root, before['baseline'])
    try:
        fixture_after = fixture_identity(fixture_path)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        fixture_after = {'error': str(exc)}
    complete_scope = set(selected) == set(groups)
    status = ('failed' if any(r['status'] == 'failed' for r in rows) else
              'pass' if complete_scope and before == after and fixture_before == fixture_after and all(r['status'] == 'pass' for r in rows)
              else 'unverified')
    report = dict(schema=1, scope='SDK and collision host tests; not full CI or native gameplay',
                  status=status, complete_scope=complete_scope, source_before=before, source_after=after,
                  rows=rows, fixture_before=fixture_before, fixture_after=fixture_after,
                  python=sys.version, worldforge_reference=os.environ.get('ASHFALL_WORLDFORGE_REFERENCE'))
    (out / 'report.json').write_text(json.dumps(report, indent=2)+'\n')
    return status


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--timeout', type=int, default=180)
    p.add_argument('--shard', action='append', default=[])
    p.add_argument('--checkpoint', help='full verified active HEAD; default preserves historical freeze gate')
    p.add_argument('--fixture-tree', type=Path, help='clean checkout for legacy scene/quest fixtures (e.g. current source)')
    a = p.parse_args()
    out = a.out.resolve()
    if a.timeout <= 0 or out.is_relative_to(ROOT):
        p.error('positive timeout and new external output directory required')
    try:
        out.mkdir(parents=True, exist_ok=False)
        status = sweep(ROOT, out, a.timeout, a.shard, a.fixture_tree, a.checkpoint)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        p.exit(2, str(exc)+'\n')
    return {'pass': 0, 'failed': 1, 'unverified': 2}[status]


if __name__ == '__main__':
    sys.exit(main())
