"""A map narrower than the screen (15 x 10 squares) shows whatever is stored beside it in the grid: glow and prop pieces floating in the void.
Usage: screenfill.py     lists maps whose own area is smaller than the screen and which have anything drawn in the part the screen would show"""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/qa/map_graphics')]
def narrow(P):
    out = []
    for r, row in enumerate(P.rows):
        try: d = P.load(r)
        except Exception: continue
        w, h = d['header'][2]//2, d['header'][3]//2; x0, z0 = d['header'][0]//2, d['header'][1]//2
        if w >= 15 and h >= 10: continue
        mt = d['mt']; n = 0
        for lx, lz, *_ in d['layers']:
            for z in range(max(h, 10)):
                for x in range(max(w, 15)):
                    if x < w and z < h: continue
                    X, Z = x0+x+lx//2, z0+z+lz//2; u = d['cells'][Z*128+X][0] & 4095 if X < 128 and Z < 128 else 0; n += bool(u and any(mt[u]))
        if n: out.append((r, row[0], w, h, n))
    return out
def stale(P, guard=True):
    """rooms narrower than the screen: squares left on screen by the arrival draw which are not the map's own. The arrival draw fills 16 columns of a
    16-column ring from its own view; without the guard that view starts left of the map and the next frame only moves the scroll."""
    out = []
    for r, row in enumerate(P.rows):
        try: d = P.load(r)
        except Exception: continue
        w, h = d['header'][2]//2, d['header'][3]//2; x0, z0 = d['header'][0]//2, d['header'][1]//2
        if w >= 15 or h < 10: continue
        first = x0 if guard else x0+w-15; bad = []
        for l, (lx, lz, *_) in enumerate(d['layers']):
            for z in range(z0, z0+10):
                ring = {(c+lx//2) % 16: (c+lx//2) & 127 for c in range(first, first+16)}
                for v in range(15):
                    want = (x0+v+lx//2) & 127; got = ring[want % 16]; u = d['cells'][(z+lz//2)*128+got][0] & 4095
                    if got != want and any(d['mt'][u]) and u: bad.append((l, v, z-z0))
        if bad: out.append((row[0], bad))
    return out
if __name__ == '__main__':
    import viewer
    for v in narrow(viewer.Project(str(ROOT))): print('row %d %s: %d x %d squares, %d stray pieces on screen' % v)
    print('arrival draw, before the guard:', [(n, len(b)) for n, b in stale(viewer.Project(str(ROOT)), False)]); print('arrival draw, now:', stale(viewer.Project(str(ROOT))))
