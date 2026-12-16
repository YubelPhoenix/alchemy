#!/usr/bin/env python3
"""Dry-run a pass integration and prove neither side's work is lost.

    python3 tools/qa/integration_check.py --base BASE --main MAIN --candidate CAND [--json]

Merges CAND into MAIN in memory (git merge-tree --write-tree; no branch,
index or worktree changes) and checks the merged tree:

- every path only MAIN changed since BASE is byte-identical to MAIN;
- every path only CAND changed since BASE is byte-identical to CAND;
- every path both changed is listed as identical, merged or conflicted, so a
  person reviews exactly those and nothing else.

Exit status: 0 when the merge is clean and nothing was lost, 1 otherwise.
Building, host tests and emulator acceptance are still separate steps.
"""
import argparse, json, subprocess, sys


def git(*args, ok=(0,)):
    p = subprocess.run(['git', *args], capture_output=True, text=True)
    if p.returncode not in ok:
        raise SystemExit(f'git {" ".join(args)} failed: {p.stderr.strip()}')
    return p


def changed(a, b):
    out = git('diff', '--name-only', '--no-renames', a, b).stdout
    return set(filter(None, out.splitlines()))


def blob(tree, path):
    p = git('rev-parse', '--verify', '--quiet', f'{tree}:{path}', ok=(0, 1))
    return p.stdout.strip() or None  # None: the path is absent (deleted)


def check(base, main, cand):
    res = dict(base=git('rev-parse', base).stdout.strip(), main=git('rev-parse', main).stdout.strip(),
               candidate=git('rev-parse', cand).stdout.strip())
    if git('merge-base', '--is-ancestor', base, main, ok=(0, 1)).returncode:
        res['error'] = 'base is not an ancestor of main'; return res
    if git('merge-base', '--is-ancestor', base, cand, ok=(0, 1)).returncode:
        res['error'] = 'base is not an ancestor of the candidate'; return res
    m = git('merge-tree', '--write-tree', '--name-only', '--no-messages', main, cand, ok=(0, 1))
    lines = m.stdout.splitlines()
    tree, conflicts = lines[0].strip(), [l for l in lines[1:] if l.strip()]
    res.update(mergedTree=tree, conflicts=sorted(set(conflicts)))
    mp, cp = changed(base, main), changed(base, cand)
    lost = []
    for side, ref, paths in (('main', main, mp - cp), ('candidate', cand, cp - mp)):
        for p in sorted(paths):
            if blob(tree, p) != blob(ref, p): lost.append(dict(side=side, path=p))
    shared = []
    for p in sorted(mp & cp):
        a, b, t = blob(main, p), blob(cand, p), blob(tree, p)
        kind = 'conflict' if p in conflicts else 'identical' if a == b else 'merged'
        shared.append(dict(path=p, state=kind, keepsMain=t == a, keepsCandidate=t == b))
    res.update(mainOnly=len(mp - cp), candidateOnly=len(cp - mp), shared=shared, lost=lost,
               ok=not conflicts and not lost)
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--base', required=True); ap.add_argument('--main', required=True)
    ap.add_argument('--candidate', required=True); ap.add_argument('--json', action='store_true')
    a = ap.parse_args(argv)
    r = check(a.base, a.main, a.candidate)
    if a.json: print(json.dumps(r, indent=2)); return 0 if r.get('ok') else 1
    if 'error' in r: print('ERROR', r['error']); return 1
    print(f"main {r['main'][:8]} + candidate {r['candidate'][:8]} -> tree {r['mergedTree']}")
    print(f"main-only paths: {r['mainOnly']}   candidate-only paths: {r['candidateOnly']}   lost: {len(r['lost'])}")
    for x in r['lost']: print(f"  LOST {x['side']}: {x['path']}")
    print(f"shared paths: {len(r['shared'])} (review the merged and conflicted ones)")
    for s in r['shared']:
        if s['state'] != 'identical': print(f"  {s['state']:<9} {s['path']}")
    print('OK: clean merge, nothing lost' if r['ok'] else 'NOT OK: resolve the items above')
    return 0 if r['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
