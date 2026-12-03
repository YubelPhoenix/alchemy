#!/usr/bin/env python3
"""Self-verifying workspace bootstrap for Ashfall (Linux / macOS / Windows-via-WSL). Never modifies source.
  python3 tools/qa/bootstrap_verify.py [--build] [--rom PATH] [--json out.json]
Checks (each reported PASS/FAIL/SKIP; a check that cannot run is SKIP, never PASS; exit 1 on any FAIL):
 1 tools present (python>=3.9, git, make, cc, arm-none-eabi-as/ld/objcopy, pkg-config) + libpng/libutf8proc via pkg-config
 2 git: clean/known HEAD, branch, submodules pinned & initialised (alchemy-gcc is REQUIRED to build)
 3 rom.sha1 present and well-formed; base ROM is NOT required (tbs builds from source) and is never read or copied
 4 static gates: NULL-table lint, flag registry tests, allocation checker + tests, effective catalogue (materialized), story contract
 5 with --build: make bootstrap + make tbs-en, ROM hash recorded, overlay capacity policy, linked-dialogue decode
 6 with --rom: SHA-256/SHA-1 of a ROM you already have is recorded next to the git HEAD (reproducibility record)
Note: official production CI stamps each build with UTC time, so an official ROM is not byte-reproducible; dev builds are (no stamp)."""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
R = []
def rec(name, status, detail=''):
    R.append(dict(check=name, status=status, detail=detail)); print(f'{status:5} {name}' + (f'  - {detail}' if detail else ''))
def sh(cmd, **kw): return subprocess.run(cmd, cwd=kw.pop('cwd', ROOT), capture_output=True, text=True, **kw)
def tools():
    if sys.version_info < (3, 9): rec('python>=3.9', 'FAIL', sys.version.split()[0])
    else: rec('python>=3.9', 'PASS', sys.version.split()[0])
    for t in ('git', 'make', 'cc', 'arm-none-eabi-as', 'arm-none-eabi-ld', 'arm-none-eabi-objcopy', 'pkg-config', 'patch'):
        rec(f'tool {t}', 'PASS' if shutil.which(t) else 'FAIL', shutil.which(t) or 'not found (see INSTALL.md; Windows: use WSL Ubuntu)')
    for lib in ('libpng', 'libutf8proc'):
        r = sh(['pkg-config', '--exists', lib]) if shutil.which('pkg-config') else None
        rec(f'lib {lib}', 'SKIP' if r is None else ('PASS' if r.returncode == 0 else 'FAIL'))
def gitcheck():
    h = sh(['git', 'rev-parse', 'HEAD']).stdout.strip(); b = sh(['git', 'branch', '--show-current']).stdout.strip()
    rec('git HEAD', 'PASS' if re.fullmatch('[0-9a-f]{40}', h) else 'FAIL', f'{b or "(detached)"} @ {h}')
    dirty = sh(['git', 'status', '--porcelain', '--untracked-files=no']).stdout.splitlines()
    rec('git tracked files unmodified', 'PASS' if not dirty else 'FAIL', f'{len(dirty)} modified' if dirty else '')
    for l in sh(['git', 'submodule', 'status']).stdout.splitlines():
        ok = l[:1] not in ('-', '+', 'U'); name = l.split()[1]
        if not ok and name != 'alchemy-gcc': rec('submodule ' + name, 'SKIP', 'not needed to build tbs-en'); continue
        rec('submodule ' + name, 'PASS' if ok else 'FAIL', 'initialised at pinned commit' if ok else ('NOT initialised: git submodule update --init --recursive -- alchemy-gcc' if l[0] == '-' else 'differs from pinned commit'))
    return h
def romsha():
    p = ROOT / 'rom.sha1'
    if not p.exists(): rec('rom.sha1', 'FAIL', 'missing'); return
    m = re.search(r'^([0-9a-f]{40})\s+out/tbs-en/tbs-en\.gba', p.read_text(), re.M); rec('rom.sha1 (tbs-en baseline)', 'PASS' if m else 'FAIL', m.group(1) if m else 'no tbs-en line')
def gate(name, cmd):
    if not (ROOT / cmd[1]).exists(): rec(name, 'FAIL', f'required gate {cmd[1]} missing from this tree'); return
    r = sh([sys.executable] + cmd[1:], env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1')); rec(name, 'PASS' if r.returncode == 0 else 'FAIL', ((r.stdout + r.stderr).strip().splitlines() or ['no output'])[-1][:160] if r.returncode else '')
def build():
    for name, cmd in (('make bootstrap', ['make', 'bootstrap', 'CARGO=false']), ('make tbs-en', ['make', f'-j{os.cpu_count() or 2}', 'tbs-en', 'CARGO=false'])):
        t = time.time(); r = sh(cmd); rec(name, 'PASS' if r.returncode == 0 else 'FAIL', f'{time.time()-t:.0f}s' + ('' if r.returncode == 0 else ' ' + r.stderr[-200:]))
        if r.returncode: return
    rom = ROOT / 'out/tbs-en/tbs-en.gba'
    if not rom.exists() or rom.stat().st_size == 0: rec('ROM produced', 'FAIL'); return
    d = rom.read_bytes(); rec('ROM produced', 'PASS', f'{len(d)} bytes sha256 {hashlib.sha256(d).hexdigest()}')
    ov = sorted((ROOT / 'out/tbs-en/overlays').glob('resource_[0-9a-f][0-9a-f][0-9a-f].elf'))
    if ov: gate_cmd = [sys.executable, str(ROOT / 'tools/ags-overlays/check_capacity.py')] + [str(x) for x in ov]; r = sh(gate_cmd); rec('overlay capacity (32768 B incl. BSS)', 'PASS' if r.returncode == 0 else 'FAIL', 'advisory/blocked bands: see tool output' if r.returncode else '')
    else: rec('overlay capacity', 'SKIP', 'no overlay ELFs (missing measurement is never a pass)')
    dump = ROOT / 'out/dump_catalog_symbols'
    r = sh(['cc', '-std=c11', '-O2', *sh(['pkg-config', '--cflags', 'libutf8proc']).stdout.split(), 'tools/dark_story/dump_catalog_symbols.c', 'tools/ags-text/catalog.c', 'tools/ags-text/symbols.c', 'tools/common/common.c', 'tools/common/files.c', 'tools/common/strings.c', 'tools/common/assembly.c', *sh(['pkg-config', '--libs', 'libutf8proc']).stdout.split(), '-o', str(dump)]) if (ROOT / 'tools/dark_story/dump_catalog_symbols.c').exists() else None
    if r is not None and r.returncode == 0:
        r = sh([sys.executable, 'tools/dark_story/audit_compiled_dialogue.py', '.', '--dump', str(dump)]); rec('linked dialogue decode', 'PASS' if r.returncode == 0 else 'FAIL')
    else: rec('linked dialogue decode', 'SKIP', 'decoder not built')
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--build', action='store_true'); ap.add_argument('--rom'); ap.add_argument('--json'); a = ap.parse_args()
    os.chdir(ROOT); tools(); head = gitcheck(); romsha()
    gate('NULL-table lint', ['x', 'tools/ashfall_qa/scene_null_table_lint.py', 'games/tbs'])
    gate('flag registry tests', ['x', 'tools/ashfall_qa/test_flag_registry.py'])
    gate('allocation tests', ['x', 'tools/qa/test_alloc_manifest.py']); gate('allocation check', ['x', 'tools/qa/alloc_manifest.py', 'check', '.'])
    gate('effective catalogue (materialized)', ['x', 'tools/dark_story/verify_effective_catalogue.py']); gate('story contracts', ['x', 'tools/dark_story/check_story_contract.py'])
    if a.build:
        if any(x['status'] == 'FAIL' for x in R): rec('build', 'SKIP', 'earlier FAIL: fix tools/submodules first')
        else: build()
    if a.rom:
        d = Path(a.rom).read_bytes(); rec('ROM record', 'PASS', f'{a.rom}: sha1 {hashlib.sha1(d).hexdigest()} sha256 {hashlib.sha256(d).hexdigest()} at {head[:10]}')
    bad = [x for x in R if x['status'] == 'FAIL']; print(f'\nbootstrap verify: {len(R)-len(bad)} ok/skip, {len(bad)} FAIL')
    if a.json: Path(a.json).write_text(json.dumps(dict(head=head, results=R), indent=1))
    sys.exit(1 if bad else 0)
if __name__ == '__main__': main()
