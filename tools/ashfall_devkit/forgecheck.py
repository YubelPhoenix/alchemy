#!/usr/bin/env python3
"""Are the tools still in step with the game? Runs every forge's own tests, several at once, and says which tool has fallen behind and why.

The author, 24 December 2026, on finding the battle, quest and map tools pinned to a game weeks old: "that should not happen". So this runs before
every push. A test may be listed in forgecheck_known.json with the reason it cannot pass here; anything else that fails stops the push.

    forgecheck.py            only the tools whose files, or the game files they name, changed since they last passed
    forgecheck.py --all      every tool
Exit 1 when a tool is behind."""
import argparse, concurrent.futures as cf, hashlib, json, os, re, subprocess, sys, time
from pathlib import Path
KIT = Path(__file__).resolve().parent; ROOT = KIT.parents[1]; KNOWN = KIT / 'forgecheck_known.json'; MEMORY = ROOT / 'tools/out/forgecheck.json'


def stamp(test):
    """the test, the tools beside it and every game file they name: a change in any of them asks for a new run"""
    h = hashlib.sha256(); files = {test, *test.parent.glob('*.py')}; named = set()
    for f in sorted(files):
        t = f.read_bytes(); h.update(t); named |= set(re.findall(rb"[\w/]+\.(?:c|h|s|tsv|inc|po|json)\b", t))
    game = {p.name: p for p in GAME}
    for n in sorted(named):
        p = game.get(os.path.basename(n.decode()))
        if p: h.update(p.read_bytes())
    return h.hexdigest()


def run(test):
    t = time.time(); r = subprocess.run([sys.executable, '-m', 'pytest', '-q', '--tb=line', '-p', 'no:warnings', '-p', 'no:cacheprovider', str(test)], cwd=ROOT, env={**os.environ, 'ASHFALL_TREE': str(ROOT)}, capture_output=True, text=True)
    out = r.stdout; bad = re.findall(r'^(?:FAILED|ERROR) (\S+?)(?: - (.*))?$', out, re.M); return test, r.returncode, bad, out, time.time() - t


def main():
    global GAME
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('--all', action='store_true'); a = ap.parse_args(); GAME = [p for p in (ROOT / 'games/tbs').rglob('*') if p.suffix in ('.c', '.h', '.s', '.tsv', '.inc', '.po', '.json') and 'graphics' not in p.parts]
    known = json.loads(KNOWN.read_text()) if KNOWN.exists() else {}; seen = json.loads(MEMORY.read_text()) if MEMORY.exists() else {}; tests = sorted(KIT.rglob('test_*.py')); marks = {t: stamp(t) for t in tests}; todo = [t for t in tests if a.all or seen.get(str(t.relative_to(ROOT))) != marks[t]]; behind = 0
    with cf.ThreadPoolExecutor(max(1, os.cpu_count() or 2)) as pool:
        for t, code, bad, out, took in pool.map(run, todo):
            name = str(t.relative_to(ROOT)); new = [(n, why) for n, why in bad if n not in known]
            if code not in (0, 5) and not bad: new = [(name, out.strip().split('\n')[-1])]
            if new:
                behind += 1; print(f'BEHIND  {t.parent.name}/{t.name}', flush=True); [print('        ', n.split('::')[-1], '-', (why or '')[:140]) for n, why in new[:6]]
            else: seen[name] = marks[t]
    MEMORY.parent.mkdir(parents=True, exist_ok=True); MEMORY.write_text(json.dumps(seen, indent=0)); print(f'{len(tests)} test files, {len(todo)} run, {behind} behind the game, {len(known)} known and explained'); return bool(behind)


if __name__ == '__main__': sys.exit(main())
