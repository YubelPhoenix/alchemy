"""Runs the official build's own checks that need no compiler, straight from the workflow file, so a refusal shows here and not ten minutes later.
Usage: prebuild.py        Steps which rewrite pictures run in a throwaway copy."""
import shutil, subprocess, sys, tempfile
from pathlib import Path
import yaml
ROOT = Path(__file__).resolve().parents[2]
SKIP = ('Refuse build', 'Initialize', 'Install', 'Stamp')
def main():
    w = yaml.safe_load((ROOT/'.github/workflows/build-ashfall.yml').read_text()); steps = [s for s in w['jobs']['build-and-patch']['steps'] if 'run' in s]; bad = 0
    with tempfile.TemporaryDirectory() as t:
        c = Path(t)/'c'; subprocess.run(['git', 'clone', '-q', '--shared', str(ROOT), str(c)], check=True)
        for p in subprocess.run(['git', 'ls-files', '-mo', '--exclude-standard'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n'):
            if p and (ROOT/p).is_file(): (c/p).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT/p, c/p)
        for p in subprocess.run(['git', 'ls-files', '-d'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n'):
            if p: (c/p).unlink(missing_ok=True)
        for s in steps:
            n = s.get('name', '')
            if n.startswith('Build pinned'): continue
            if n.startswith('Compile'): break
            if n.startswith(SKIP) or n.startswith('Fetch'): continue
            run = '\n'.join(l for l in s['run'].split('\n') if 'pip install' not in l)
            r = subprocess.run(['bash', '-e', '-c', run], cwd=c, capture_output=True, text=True, env={**__import__('os').environ, 'RUNNER_TEMP': t})
            print('ok  ' if r.returncode == 0 else 'FAIL', n)
            if r.returncode: bad = 1; print('     '+(r.stdout+r.stderr).strip()[-600:].replace('\n', '\n     '))
        bad |= dry_run(c)
    return bad
def dry_run(c):
    """The whole build, named but not run, on a copy with nothing left over from earlier builds: a file that something needs and nothing makes shows here
    (25 December 2026: a map's old generated files hid a missing one from the practice build, and the official build refused it)."""
    for d in ('/tmp/lb/tools/out', str(ROOT/'tools/out')):
        if (Path(d)/'ags-deps').is_file(): break
    else: print('ok   Dry run left out: the host tools are not built here'); return 0
    shutil.copytree(d, c/'tools/out', dirs_exist_ok=True, symlinks=True, ignore=shutil.ignore_patterns('beforeafter')); (c/'out/tbs-en').mkdir(parents=True, exist_ok=True)
    r = subprocess.run(['make', '-n', 'tbs-en', 'CARGO=false'], cwd=c, capture_output=True, text=True); miss = [l for l in r.stderr.split('\n') if '***' in l]
    print('ok   Dry run of the whole build' if not r.returncode else 'FAIL Dry run of the whole build'); [print('     '+l[:300]) for l in miss]; return int(r.returncode != 0)
if __name__ == '__main__': sys.exit(main())
