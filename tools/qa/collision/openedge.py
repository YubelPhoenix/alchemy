"""openedge - floor that runs straight into black, with no wall drawn: a room that looks unfinished, and a wall nobody can see.

    openedge.py SCENE [SCENE ...] [--fill]      --fill puts the map's own commonest wall on every such black square

A square counts when it is pure black and touches a square the player can stand on, sideways, above, below or at a corner."""
import argparse, collections, glob, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE+'/../map_graphics']
import numpy as np, core, viewer, worldscan
ROOT = str(core._find_root(None))

def look(scene):
    P = viewer.Project(ROOT); i = worldscan.tables(ROOT)[scene][0]; d = P.load(i); label = P.rows[i][0]; a = np.asarray(P.render(i)[0].convert('RGB')).astype(int); H, W = a.shape[0]//16, a.shape[1]//16; c = d['cells']
    src = next(s for s in glob.glob(ROOT+'/games/tbs/src/map/**/map.s', recursive=True) if re.search(r'\b'+label+r':', open(s).read())); off = [(int(x)//2, int(z)//2) for x, z in re.findall(r'map_layer (\d+), (\d+)', open(src).read())]
    black = lambda x, z: a[z*16:z*16+16, x*16:x*16+16].max() < 12; walk = lambda x, z: 0 <= x < W and 0 <= z < H and c[z*128+x][1] != 255 and not black(x, z)
    edge = [(x, z) for z in range(H) for x in range(W) if c[z*128+x][1] == 255 and black(x, z) and any(walk(x+i, z+j) for i in (-1, 0, 1) for j in (-1, 0, 1))]
    stack = lambda x, z: tuple(tuple(c[(z+oz)*128+x+ox]) for ox, oz in off)
    wall = collections.Counter(stack(x, z) for z in range(H) for x in range(W) if c[z*128+x][1] == 255 and not black(x, z)).most_common(1); wall = wall[0][0] if wall else None                  # a map walled by height alone has none to copy
    return os.path.dirname(src)+'/map.txt', off, edge, wall

def fill(scene):
    f, off, edge, wall = look(scene); L = open(f).read().split('\n'); g = next(i for i, r in enumerate(L) if r.startswith('grid:'))+1; R = {}
    if wall is None: return 0
    for x, z in edge:
        for (ox, oz), w in zip(off, wall): r = R.setdefault(z+oz, L[g+z+oz].split()); r[x+ox] = '%x:%x:%x' % w
    for z, r in R.items(): L[g+z] = ' '.join(r)
    open(f, 'w').write('\n'.join(L)); return len(edge)
if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('scenes', nargs='+'); ap.add_argument('--fill', action='store_true'); a = ap.parse_args()
    for s in a.scenes: e = look(s)[2]; print(s, len(e), e[:60]); a.fill and e and print('   filled', fill(s), 'left', len(look(s)[2]))
