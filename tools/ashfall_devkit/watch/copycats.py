#!/usr/bin/env python3
"""People and rooms that are the same as others. (The author: "npcs should not be identical", "not all facing one way", "no important characters' sprites on passers-by", "no carbon copy" rooms.)
    copycats.py            exit 1 when something is found that copycats_known.json does not list
twin    three or more people of one table with the same body
one way four or more people of one table who all stand facing the same way
room    two of our maps, on different rows, whose ground is nine tenths the same square for square"""
import collections, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import waived
ROOT = Path(__file__).resolve().parents[3]; S = ROOT/'games/tbs/src'; KNOWN = Path(__file__).with_name('copycats_known.json')
NOT_PEOPLE = re.compile(r'WORLD_MAP|PUDDLE|SPROUT|IVY|STUMP|TREE|PSYNERGY|NERETH_(?!.*(MAN|WOMAN|GIRL|BOY|CHILD|GUARD|SOLDIER))|DJINN|BOX|CHEST|JAR|DOOR|STONE|ROCK|PILLAR|SIGN|SHIP|BLANK|FLAME|LIGHT|LAMP|CAT|DOG|CHICKEN|LOG|STATUE|PLANT|ORB|STAR|CRATE|BARREL|TORCH|SWITCH|BED|FISH|BIRD|SPARK|CRYSTAL|GEM|LEVER|CRANK|GATE|WHEEL|BRIDGE|BOOK|CARGO|GOLEM')
def tables():
    for p in sorted([*(S/'scene').glob('*.c'), *(S/'scene').glob('*.inc'), *(S/'scene').glob('*.h')]):
        for name, body in re.findall(r'struct ActorTemplate (\w+)\[\w*\] *= *\{(.*?)\n\};', p.read_text(), re.S):
            rows = re.findall(r'\{\s*(SPRITE_\w+)\s*(?:\|[^,]*)?,\s*([^,]+),\s*([^,]+),\s*([^,]+),[^,]+,\s*([^,]+),\s*(FACING_\w+)', body); yield p.name, name, [r for r in rows if not NOT_PEOPLE.search(r[0])]
def furniture(P, name):
    """the drawn squares of a map's second and third layers, as pictures and not as numbers"""
    d = dict(MAPS)[name]; W, H = SIZE(d); f = []
    for l in d['layers'][1:]:
        for z in range(H):
            for x in range(W):
                c = d['cells'][((l[1]//2+z) % 128)*128+(l[0]//2+x) % 128]; t = tuple(e & 1023 for e in d['mt'][c[0] & 4095]); f.append(t)
        n = W*H; bare = collections.Counter(f[-n:]).most_common(1)[0][0]; f[-n:] = [None if t == bare else t for t in f[-n:]]      # the square a layer is mostly made of is nothing
    return f
MAPS, SIZE = [], None
def check():
    global SIZE
    out = []
    for f, t, rows in tables():
        if re.match(r'g[A-Z]', t) and 'Weyard' not in t: continue                 # the original's own people, who come in ranks and choirs
        # people who are never there together (each its own flag) do not count
        for (sprite, cond), n in collections.Counter((r[0], r[1].strip()) for r in rows).items():
            if n >= 3: out.append(f'twin    {f} {t}: {sprite} {n} times')
        for cond, n in collections.Counter(r[1].strip() for r in rows if 'WANDER' not in r[2]).items():
            face = {r[5] for r in rows if r[1].strip() == cond and 'WANDER' not in r[2]}
            if n >= 4 and len(face) == 1: out.append(f'one way {f} {t}: {n} people all look {face.pop()[7:].lower()}')
    sys.path.insert(0, str(ROOT/'tools/qa')); from eyecheck import viewer, maps, size; SIZE = size
    P = viewer.Project(str(ROOT)); g = {}
    MAPS[:] = list(maps(P))
    for n, d in MAPS: W, H = size(d); g[n] = (W, H, [[d['cells'][z*128+x][0] & 4095 for x in range(min(W, 128))] for z in range(min(H, 128))], tuple(d['header'][7:10]))
    N = list(g)
    for i, a in enumerate(N):
        for b in N[i+1:]:
            if g[a][:2] != g[b][:2]: continue
            q = [(u, v) for r, s in zip(g[a][2], g[b][2]) for u, v in zip(r, s)]; same = sum(u == v for u, v in q)/len(q); plain = max(collections.Counter(u for u, v in q).values())/len(q)
            if same > .9 and plain < .8:
                u, v = furniture(P, a), furniture(P, b); laid = sum(bool(x or y) for x, y in zip(u, v))      # the same walls are not the same room: what stands in it counts
                if laid and sum(bool(x or y) and x != y for x, y in zip(u, v)) > laid*.3: continue
                out.append(f'room    {a} and {b} are {same*100:.0f} in a hundred the same')
    return out
def main(a):
    known = json.loads(KNOWN.read_text()) if KNOWN.is_file() else []; out = check(); new = [l for l in out if l not in known]
    if a == ['--accept']: waived.save(KNOWN, out); return 0
    print('\n'.join(new) or f'nobody new is anybody\'s double ({len(out)} known)'); return bool(new)
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
