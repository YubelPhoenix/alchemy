"""Join live boot and optional Campaignforge evidence without granting release acceptance.

The caller supplies only results from this Director invocation and retained stage
output directories. A title diagnostic alone is never sufficient. The gate checks
one shared native build/toolchain and current source, not a feature's semantics.
"""
import json
from pathlib import Path
import native_boot
import native_scenario
import forge_review as review
import director_artifacts as artifacts

KINDS = {'native_boot', 'native_scenario'}


def verify(deps, rows, workdirs, source):
    joined = []
    common = None
    boot_count = scenario_count = 0
    for key in deps:
        row = rows[key]
        if row['kind'] not in KINDS:
            continue
        kind = row['kind']
        evidence = row.get('evidence', {})
        results = evidence.get('results', [])
        if row['status'] != 'static_pass' or len(results) != 1 or review.state(results[0], kind) != 'static_pass':
            raise ValueError(f'{key}: missing passing live native adapter')
        r = results[0]['report']
        expected = r['source']
        if expected['commit'] != source['head'] or expected['games_tree'] != source['games_tree'] or r['pairing']['source'] != expected:
            raise ValueError(f'{key}: native source identity mismatch')
        # Read back the live adapter's actual invocation and pinned input plan.
        plan_path = Path(results[0]['command'][2]).resolve(strict=True)
        plan = json.loads(plan_path.read_text())
        if kind == 'native_boot':
            native_boot.validate(plan)
        else:
            native_scenario.validate(plan)
        if r['inputs'].get(str(plan_path)) != review.digest(plan_path) or plan['games_tree'] != source['games_tree']:
            raise ValueError(f'{key}: native plan identity mismatch')
        hashes = {}
        for name, ref in plan['files'].items():
            p = (plan_path.parent / ref['path']).resolve(strict=True)
            h = ref['sha256']
            if r['inputs'].get(str(p)) != h or review.digest(p) != h:
                raise ValueError(f'{key}: native input fingerprint mismatch: {name}')
            hashes[name] = h
        if r['pairing']['sha256'] != {k: v for k,v in hashes.items() if k != 'host'}:
            raise ValueError(f'{key}: paired artifact hashes differ')
        if common is not None and common != hashes:
            raise ValueError('native stages do not use the same ROM, ELF and toolchain')
        common = hashes
        work = Path(workdirs[key])
        report_path = work / ('boot.json' if kind == 'native_boot' else 'scenario.json')
        if json.loads(report_path.read_text()) != r:
            raise ValueError(f'{key}: retained native report differs')
        images = []
        if kind == 'native_boot':
            # Require both independent sessions at every exact contract checkpoint.
            want = {(i, f['frame'], f['sha256']) for i in (0,1) for f in plan['frames']}
            got = {(f['session'], f['frame'], f['expected']) for f in r['frames']}
            if len(r['frames']) != len(want) or got != want:
                raise ValueError(f'{key}: incomplete boot checkpoints')
            images = [(f['image'], f['png_sha256']) for f in r['frames']]
            boot_count += 1
        elif plan['mode'] == 'existing-save' and r['mode'] == 'existing-save':
            if {s['session'] for s in r['runs']} != {0,1}:
                raise ValueError(f'{key}: missing independent scenario sessions')
            images = [(f['image'], f['sha256']) for s in r['runs'] for f in s['images']]
            scenario_count += 1
        else:
            images = [(f['image'], f['png_sha256']) for f in r['frames']]
        if len({name for name,_ in images}) != len(images) or not images:
            raise ValueError(f'{key}: missing or duplicate screenshot receipts')
        for name,h in images:
            if not isinstance(name,str) or Path(name).name != name or Path(name).suffix != '.png':
                raise ValueError(f'{key}: unsafe screenshot reference')
            p = work / 'frames' / name
            if p.is_symlink() or review.digest(p) != h:
                raise ValueError(f'{key}: native screenshot fingerprint mismatch')
        joined.append(dict(stage=key, kind=kind, scope=r['scope'], screenshots=len(images),
                           report_sha256=review.digest(report_path), evidence_files=artifacts.inventory(work)))
    if not boot_count or not scenario_count:
        raise ValueError('requires live paired boot and optional existing-save diagnostic; title alone is insufficient')
    return dict(status='passed', scope='shared-build boot and scoped optional existing-save diagnostics only',
                source=source['head'], games_tree=source['games_tree'], native_sha256=common,
                boot_stages=boot_count, optional_scenario_stages=scenario_count, stages=joined,
                gameplay_acceptance='not_evaluated', author_acceptance='not_evaluated')
