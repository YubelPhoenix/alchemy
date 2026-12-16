#!/usr/bin/env python3
"""Live pinned native boot diagnostic, not gameplay or save migration acceptance."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

import native_build_receipt as receipt
from runner.headless.headless_driver import HeadlessSession, HeadlessError
from runner.visual_pixels import decode_png, pixel_hash

KEYS = {'rom', 'elf', 'objcopy', 'header', 'nm', 'host'}


def valid_hash(h, size=64):
    return isinstance(h, str) and re.fullmatch('[0-9a-f]{%d}' % size, h) is not None


def validate(plan):
    if (not isinstance(plan, dict) or set(plan) != {'schema', 'games_tree', 'files', 'frames'}
            or type(plan['schema']) is not int or plan['schema'] != 1 or not valid_hash(plan['games_tree'], 40)):
        raise ValueError('invalid native boot contract')
    files = plan['files']
    if not isinstance(files, dict) or set(files) != KEYS:
        raise ValueError('require six pinned native inputs')
    for value in files.values():
        if (not isinstance(value, dict) or set(value) != {'path', 'sha256'}
                or not isinstance(value['path'], str) or not value['path'] or not valid_hash(value['sha256'])):
            raise ValueError('invalid native input')
    frames = plan['frames']
    if not isinstance(frames, list) or not 1 <= len(frames) <= 16:
        raise ValueError('require 1–16 native frame expectations')
    last = 0
    for f in frames:
        if (not isinstance(f, dict) or set(f) != {'frame','sha256'} or type(f['frame']) is not int
                or not last < f['frame'] <= 3600 or not valid_hash(f['sha256'])):
            raise ValueError('invalid or unordered frame expectation')
        last = f['frame']


def run(plan_path, out, root=receipt.ROOT, session_factory=HeadlessSession):
    plan_path = Path(plan_path).resolve(strict=True)
    out = Path(out).resolve()
    if out.exists() or out.is_relative_to(Path(root).resolve()):
        raise ValueError('output must be new and outside source checkout')
    raw = plan_path.read_bytes(); plan = json.loads(raw); validate(plan)
    before = receipt.identity(root)
    if before['games_tree'] != plan['games_tree']:
        raise ValueError('game tree differs from pinned boot contract')
    paths = {k: (plan_path.parent / v['path']).resolve(strict=True) for k,v in plan['files'].items()}
    inputs = {str(plan_path): hashlib.sha256(raw).hexdigest()}
    if len(set(paths.values())) != len(KEYS):
        raise ValueError('native inputs must be distinct files')
    for k,p in paths.items():
        h = receipt.digest(p)
        if h != plan['files'][k]['sha256']:
            raise ValueError('native input fingerprint mismatch: '+k)
        inputs[str(p)] = h
    paired = receipt.verify(**{k:paths[k] for k in KEYS-{'host'}}, root=root)
    if paired['source'] != before or any(paired['sha256'][k] != inputs[str(paths[k])] for k in KEYS-{'host'}):
        raise ValueError('paired build identity mismatch')
    out.mkdir(parents=True, exist_ok=False)
    rows = []
    with tempfile.TemporaryDirectory(prefix='ashfall-native-boot-') as tmp:
        for i in range(2):
            with session_factory(paths['rom'], Path(tmp)/str(i), host=str(paths['host'])) as s:
                for expected in plan['frames']:
                    f = expected['frame']; reached = s.run(f-s.frames)
                    if reached != f or s.timeline:
                        raise ValueError('unexpected boot frame or controller input')
                    shot = out/f'Boot-{i}-{f}.png'; s.frame(shot)
                    actual = pixel_hash(decode_png(shot.read_bytes(), 'native_frame'))
                    rows.append({'session':i,'frame':f,'expected':expected['sha256'],'actual':actual,
                                 'match':actual==expected['sha256'],'image':shot.name,'png_sha256':receipt.digest(shot)})
    if receipt.identity(root) != before or any(receipt.digest(p) != h for p,h in inputs.items()):
        raise ValueError('source or native inputs changed during boot')
    return {'schema':1,'status':'static_pass' if all(r['match'] for r in rows) else 'failed',
            'scope':'pinned live ROM/ELF pairing and blank-cartridge boot only',
            'native_status':'unverified','boot_status':'passed' if all(r['match'] for r in rows) else 'failed',
            'source':before,'inputs':inputs,'pairing':paired,'frames':rows,
            'gameplay_acceptance':'not_evaluated','save_acceptance':'not_evaluated'}


def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('plan',type=Path); p.add_argument('--out',required=True,type=Path); p.add_argument('--report',required=True,type=Path)
    a=p.parse_args()
    if a.report.exists(): p.error('report must be new')
    try:
        result=run(a.plan,a.out)
    except (ValueError,OSError,HeadlessError,subprocess.SubprocessError) as e:
        result={'schema':1,'status':'unverified','reason':str(e),'native_status':'unverified'}
    with a.report.open('x') as f: json.dump(result,f,indent=2); f.write('\n')
    return {'static_pass':0,'failed':1,'unverified':2}[result['status']]


if __name__=='__main__': raise SystemExit(main())
