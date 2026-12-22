"""approve - no area is approved while its ground lies about itself: if it looks walkable, it is walkable.

    approve.py SCENE [SCENE ...]           pass or fail, listing every square that looks open and blocks, every invisible barrier,
                                           one-way step, hidden slope, blocked entrance and way off the map
    approve.py SCENE --review REASON       record what is left as looked at by a person, on the collision overlay, with the reason
    approve.py --all                       every area approved so far

A review names exact squares and is tied to the map file, so any later edit to the map voids it and the area must be looked at again.
A pass is static evidence. It does not replace walking the area in the game."""
import argparse, glob, hashlib, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/../map_graphics']
import core, viewer, worldscan
ROOT = str(core._find_root(None)); BOOK = HERE+'/approved.json'; KINDS = ('blocked_entrance', 'walk_off_edge', 'same_level_wall', 'hidden_slope', 'phantom', 'one_way')

def digest(scene):
    label = viewer.Project(ROOT).rows[worldscan.tables(ROOT)[scene][0]][0]
    for s in glob.glob(ROOT+'/games/tbs/src/map/**/map.s', recursive=True):
        if re.search(r'\b'+label+r':', open(s).read()): return hashlib.sha256(open(os.path.dirname(s)+'/map.txt', 'rb').read()).hexdigest()
    raise SystemExit('no map for '+scene)

def findings(scene):
    with tempfile.TemporaryDirectory() as t:
        subprocess.run([sys.executable, '-B', HERE+'/worldscan.py', '--only', scene, '--json', t+'/j'], check=True, stdout=subprocess.DEVNULL, cwd=ROOT)
        j = json.load(open(t+'/j'))
    r = next(s for s in j if s['scene'] == scene); out = set()
    for k in KINDS:
        for q in r[k]:
            c = q if isinstance(q, list) else q.get('cell') or q['a']+q['b']; out.add(k+' '+','.join(map(str, c)))
    return out

def check(scene, book):
    left = findings(scene); b = book.get(scene, {}); fresh = b.get('map_sha256') == digest(scene)
    return sorted(left-set(b.get('reviewed', []) if fresh else [])), bool(b.get('reviewed')) and not fresh

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('scenes', nargs='*'); ap.add_argument('--all', action='store_true'); ap.add_argument('--review')
    a = ap.parse_args(); book = json.load(open(BOOK)) if os.path.exists(BOOK) else {}; bad = 0
    for s in a.scenes or (sorted(book) if a.all else ap.error('name an area')):
        if a.review: book[s] = dict(map_sha256=digest(s), reason=a.review, reviewed=sorted(findings(s)))
        left, stale = check(s, book); bad += bool(left); print(s, 'FAILED' if left else 'approved', '(map changed since it was reviewed)' if stale else '', *('\n   '+q for q in left))
    if a.review: open(BOOK, 'w').write(json.dumps(book, indent=1, sort_keys=True)+'\n')
    raise SystemExit(bool(bad))
if __name__ == '__main__': main()
