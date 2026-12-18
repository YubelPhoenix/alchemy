"""Full-source mechanical narrative continuity gate (not editorial or native acceptance)."""
import argparse
import collections
import json
from pathlib import Path
import subprocess

from . import review
from .director_gate import committed_json
from narrative.engine import Engine, CANON, BASELINE, VANILLA, new_proven_findings
from narrative.catalogue import PO


def evaluate(root=review.ROOT):
    root = Path(root).resolve()
    canon, canon_hash = committed_json(root, CANON)
    baseline, baseline_hash = committed_json(root, BASELINE)
    if not isinstance(baseline.get('findings'), dict) or not canon.get('facts'):
        raise ValueError('canonical continuity policy or baseline is incomplete')
    # Use the same entire scene scope as the live engine; never accept an
    # imported report, a caller-selected subset, or a manifest-selected baseline.
    scene_dir = root / 'games/tbs/src/scene'
    scenes = sorted(scene_dir.glob('*.c'))
    if not scenes:
        raise ValueError('no scene files found')
    paths = set(scenes) | {root / PO, root / CANON, root / BASELINE,
                           root / 'tools/qa/continuity_validator.py',
                           root / 'games/tbs/src/window/window/decode.c', Path(__file__).resolve()}
    paths.update(scene_dir.rglob('*.inc'))
    paths.update((root / 'games/tbs/include').rglob('*.h'))
    paths.update((root / 'tools/qa/narrative').glob('*.py'))
    paths.update(root / p for p in canon.get('external_flag_clears', {}).values())
    fingerprints = {str(p.resolve()): review.filehash(p) for p in sorted(paths)}
    if fingerprints[str(root / CANON)] != canon_hash or fingerprints[str(root / BASELINE)] != baseline_hash:
        raise ValueError('policy changed before analysis')
    head = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    eng = Engine(root=root, canon=canon, vanilla=VANILLA)
    findings = eng.run(semantic=False)
    new = new_proven_findings(findings, baseline['findings'])
    errors = []
    if not eng.cat.vanilla_available:
        errors.append('vanilla comparison unavailable')
    if set(eng.model.units) != {p.name for p in scenes}:
        errors.append("modeled scene inventory differs from full source inventory")
    unresolved = [dict(scene=d.file, function=d.func, line=d.line, symbol=d.symbol, offset=d.offset)
                  for d, _, _ in eng.model.displays() if eng.cat.resolve(d.symbol, d.offset) is None]
    if unresolved:
        errors.append('unresolved modeled dialogue references')
    stale = [p for p, h in fingerprints.items() if not Path(p).is_file() or review.filehash(Path(p)) != h]
    if stale or sorted(scene_dir.glob('*.c')) != scenes or subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip() != head:
        errors.append('source or inputs changed during continuity analysis')
    proven = [f for f in findings if f['cls'] == 'proven']
    # Full-SDK acceptance refuses even a baselined proven finding. The legacy
    # baseline remains useful for regression identity, not for granting waivers.
    return dict(schema=1, status='failed' if errors or proven else 'static_gate_pass',
                source_commit=head, inputs=fingerprints, scope=dict(scene_files=len(scenes),
                scene_names=[p.name for p in scenes], catalogue=len(eng.cat.entries),
                display_sites=len(eng.shown), unresolved_displays=unresolved),
                errors=errors, findings=findings, counts=dict(collections.Counter(f['cls'] for f in findings)),
                proven_findings=proven, new_proven_findings=new, changed_inputs=stale,
                literary_acceptance='not_evaluated', native_status='unverified',
                note='Mechanical modeled continuity only; conservative path limits and semantic review remain separate.')


def main(argv):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args(argv)
    try:
        r = evaluate()
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError) as e:
        r = dict(status='failed', errors=[str(e)], literary_acceptance='not_evaluated', native_status='unverified')
    a.out.write_text(json.dumps(r, indent=2, ensure_ascii=False)+'\n')
    return int(r['status'] == 'failed')
