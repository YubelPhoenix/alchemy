#!/usr/bin/env python3
"""Our own scenes in the original's places: each place is played again (sweep.py) with one of our story flags on at a time, so that what waits for that flag happens; only what the place does not show without it is told.
(The author, 25 December 2026: "remember all the issues i found in less than an hr".)
    storyflags.py [SCENE ...] [--out DIR] [--count]"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import play, story, sweep
SRC = play.ROOT/'games/tbs/src/scene'; OURS = 0x880; SKIP = re.compile('PENDING|FOUGHT|SPEAKING|KEEP_PARTY|STAGE_BIT|_CHEST')
def plan():
    """[(scene, flag)]"""
    out = []
    for f in sorted(SRC.glob('*.c')):
        s = f.read_text(errors='replace'); near = ''.join((SRC/n).read_text(errors='replace') for n in re.findall(r'#include "(\w+\.inc)"', s) if (SRC/n).is_file()); t = s+near
        names = [n for n in dict.fromkeys(re.findall(r'SCENE_EXITS\((\w+)\)', t)) if n in play.SCENES and story.Story.rowof(n) < sweep.FIRST_OURS]
        flags = [n for n in dict.fromkeys(re.findall(r'\bFLAG_\w+', t)) if n in play.FLAGS and play.FLAGS[n] >= OURS and not SKIP.search(n)]
        for n in names: out += [(n, None)]+[(n, x) for x in flags]
    return out
def run(a):
    scene, flag, out = a; stage = f'{flag}'; sweep.STAGES[stage] = (['FLAG_COLOSSO_OVER']+([flag] if flag else []), []); d = Path(out)/(flag or 'plain') if out else None
    if d: d.mkdir(parents=True, exist_ok=True)
    try: f, n = sweep.visit(scene, stage, d, limit=45, budget=45)
    except (Exception, SystemExit) as e: f, n = [('the check itself', f'{type(e).__name__}: {str(e)[:90]}')], 0
    return scene, flag, [(k, re.sub(r', at \(.*', '', v)) for k, v in f], n
def main(a):
    out = None
    if '--out' in a: i = a.index('--out'); out = a[i+1]; del a[i:i+2]
    P = plan(); count = '--count' in a; a = [q for q in a if q != '--count']; P = [p for p in P if not a or p[0] in a]
    if count: print(len(P), 'runs in', len({p[0] for p in P}), 'places'); return 0
    missing = set(a) - {scene for scene, _ in P}
    if not P or missing:
        print('No test plan for:', sorted(missing) or 'any scene')
        return 1
    from multiprocessing import Pool
    plain = {}; bad = 0
    with Pool(2) as p:
        for scene, flag, found, n in p.imap(run, [(s, f, out) for s, f in sorted(P, key=lambda q: q[1] is not None)], 1):
            # Never subtract a coverage failure as a shared cosmetic finding.
            unique = list(dict.fromkeys(found))
            if flag is None:
                plain[scene] = set(unique)
            problems = [
                (k, v) for k, v in unique
                if k in ('starting', 'the check itself', 'incomplete', 'nothing')
                or v.startswith('cannot be reached')
                or (flag is not None and (k, v) not in plain.get(scene, ()))
            ]
            bad |= not n or bool(problems)
            status = 'NOT LOOKED AT' if not n else 'LOOK AT' if problems else 'ok'
            print(f'{status} {scene} {flag or "baseline"}: {n} things',
                  *(f'\n     {k}: {v}' for k, v in problems), flush=True)
    return bad
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
