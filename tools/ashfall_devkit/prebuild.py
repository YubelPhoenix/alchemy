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
    return bad
if __name__ == '__main__': sys.exit(main())
