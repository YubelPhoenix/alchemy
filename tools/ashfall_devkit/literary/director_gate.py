"""Live full-scene literary regression adapter. A baseline is review debt, not approval."""
import argparse
import collections
import json
from pathlib import Path
import re
import subprocess

from . import review

BASELINE = 'docs/narrative/literary-regression-baseline.json'
DECISIONS = 'docs/narrative/literary-decisions.json'


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args])


def committed_json(root, name):
    p = root / name
    raw = p.read_bytes()
    if raw != git(root, 'show', 'HEAD:' + name):
        raise ValueError('literary policy input must match committed HEAD: ' + name)
    return json.loads(raw), review.filehash(p)


def inventory(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError('empty literary finding inventory')
    result = {}
    for row in rows:
        fid, fp = row['id'], row['fingerprint']
        if not re.fullmatch(r'[0-9a-f]{24}', fid) or not re.fullmatch(r'[0-9a-f]{64}', fp) or fid in result:
            raise ValueError('invalid or duplicate literary finding fingerprint')
        result[fid] = fp
    return result


def capture(report):
    if (report['schema'] != 2 or report['status'] != 'static_review_required'
            or report['errors'] or report['scope']['unresolved_displays'] or report['eventforge']):
        raise ValueError('full clean non-event literary audit required for baseline')
    inventory(report['findings'])
    return dict(schema=1, source_commit=report['source_commit'], scope={'scene_names': report['scope']['scene_names']},
                eventforge=[], findings=[{k:f[k] for k in ('id','fingerprint')} for f in report['findings']],
                note='Regression reference only. Every undisposed finding remains open for editorial review.')


def validate_baseline(root, baseline):
    if baseline['schema'] != 1 or baseline['eventforge'] != []:
        raise ValueError('unsupported literary baseline')
    commit = baseline['source_commit']
    if not re.fullmatch(r'[0-9a-f]{40}', commit):
        raise ValueError('baseline requires exact source commit')
    git(root, 'merge-base', '--is-ancestor', commit, 'HEAD')
    paths = git(root, 'ls-tree', '--name-only', commit + ':games/tbs/src/scene').decode().splitlines()
    if baseline['scope']['scene_names'] != sorted(p for p in paths if p.endswith('.c')):
        raise ValueError('baseline omits scene files at its source checkpoint')
    inventory(baseline['findings'])


def evaluate(root=review.ROOT):
    root = Path(root).resolve()
    baseline, bh = committed_json(root, BASELINE)
    decisions, dh = committed_json(root, DECISIONS)
    validate_baseline(root, baseline)
    if not isinstance(decisions, list):
        raise ValueError('literary decisions must be a list')
    # No cached report, no caller-selected scene scope, no manifest-selected baseline.
    current = review.audit(root)
    live = capture(current)
    expected = sorted(p.name for p in (root/'games/tbs/src/scene').glob('*.c'))
    if live['scope']['scene_names'] != expected:
        raise ValueError('live literary audit omitted scene files')
    result = review.gate(current, decisions, root, baseline)
    inputs = {str(root / p): h for p,h in current['inputs'].items()}
    inputs.update({str(root/BASELINE):bh, str(root/DECISIONS):dh, str(Path(__file__).resolve()):review.filehash(Path(__file__))})
    counts = dict(collections.Counter(f['concern'] for f in current['findings']))
    accepted = {d['id'] for d in decisions if d.get('disposition')=='intentional' and any(f['id']==d['id'] and f['fingerprint']==d.get('fingerprint') for f in current['findings'])}
    open_rows = [dict(id=f['id'], fingerprint=f['fingerprint'], concern=f['concern'], module=f['module'], anchor=f['anchor']) for f in current['findings'] if f['id'] not in accepted]
    return dict(**result, schema=1, source_commit=current['source_commit'], baseline_commit=baseline['source_commit'], inputs=inputs,
                scope=current['scope'], counts_by_concern=counts, findings=len(current['findings']), open_findings=open_rows,
                removed_since_baseline=sorted(set(inventory(baseline['findings']))-set(inventory(current['findings']))),
                note='Static regression comparison only; open findings and N1–N9 editorial acceptance remain separate.')


def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args(argv)
    try:
        result=evaluate()
    except (OSError,ValueError,TypeError,KeyError,subprocess.SubprocessError) as e:
        result=dict(status='failed',errors=[str(e)],literary_acceptance='not_evaluated',native_status='unverified')
    a.out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    return int(result['status']=='failed')
