"""openfloor - open the false walls edgescan calls phantom: floor that looks open and is flat, but blocks the player.
Skipped on purpose: a room's front strip and corners, cells at a ledge or beside a house, and anything whose opening would let
the player walk off the map. Usage: openfloor.py SCENE [SCENE ...] [--cells x,z ...] [--write]"""
import argparse, os, re, sys
import core, edgescan, worldscan; ROOT = str(core._find_root(None)); sys.path.insert(0, ROOT+'/tools/qa/map_graphics')
import viewer

def plan(root, scene, rows=None):
    i, body = worldscan.tables(root)[scene]; m = core.Map(root, viewer.Project(root).rows[i][0]); pts = [(int(x)//16, int(z)//16) for x, z in re.findall(r'\{\s*\w+,\s*\w+,\s*(-?\d+),\s*-?\d+,\s*(-?\d+),', body)]
    seen = edgescan.reach(m, pts); front = max(z for x, z in seen if sum((x+d, z) in seen for d in range(-4, 5)) >= 7)
    can = {tuple(q['cell']): q['open'] for q in edgescan.scan(m, pts)['phantom'] if q['open'] >= .9 and q.get('height', 0) == 0 and m.gx0 < q['cell'][0] < m.gx1-1 and (q['cell'][1] < front if rows is None else q['cell'][1] in rows)}
    got = set(); grow = True
    while grow:                                                                                    # a pocket opens from its reachable side inwards
        new = {c for c in can if c not in got and any((c[0]+a, c[1]+b) in seen or (c[0]+a, c[1]+b) in got for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))}; grow = bool(new); got |= new
    return i, m, pts, seen, sorted(got)

def write(root, m, cells):
    d = open(root+'/games/tbs/src/system/resource/directory.s').read(); f = next(p for p in __import__('glob').glob(root+'/games/tbs/src/map/map_editor_*/map.txt') if re.search(r'^\s*(?:\.global\s+)?'+m.label+r'\b', open(p.replace('map.txt', 'map.s')).read(), re.M))
    L = open(f).read().split('\n'); g = [i for i, r in enumerate(L) if r.startswith('grid:')][0]
    for x, z in cells:
        r = L[g+1+z].split(' '); sep = ' '
        if len(r) < 2: r = L[g+1+z].split('\t'); sep = '\t'
        t = r[x].split(':'); assert int(t[1], 16) == 255 and int(t[0], 16) & 0xfff == m.cell(x, z)['metatile'], (r[x], m.cell(x, z)); r[x] = t[0]+':0:0'; L[g+1+z] = sep.join(r)
    open(f, 'w').write('\n'.join(L)); return f
if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('scenes', nargs='+'); ap.add_argument('--root', default=ROOT); ap.add_argument('--rows', type=int, nargs='*'); ap.add_argument('--write', action='store_true'); a = ap.parse_args()
    for s in a.scenes:
        i, m, pts, seen, cells = plan(a.root, s, a.rows); print(s, len(cells), cells)
        if a.write and cells:
            f = write(a.root, m, cells); n = core.Map(a.root, viewer.Project(a.root).rows[i][0]); now = edgescan.reach(n, pts); extra = now-seen-set(cells); edge = [c for c in now-seen if c[0] in (n.gx0, n.gx1-1) or c[1] in (n.gz0, n.gz1-1)]; print('   wrote', os.path.relpath(f, a.root), 'reach', len(seen), '->', len(now), 'also reached', sorted(extra), 'at map edge', edge)
