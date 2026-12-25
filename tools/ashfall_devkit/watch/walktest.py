#!/usr/bin/env python3
""""If it looks walkable then it should be" (the author). Every place we made, walked square by square by the engine's own rules from its doors, and held against what is drawn.
    walktest.py [NAME ...] [--tree DIR] [--draw DIR]       exit 1 when walktest_known.json does not list what is found
wall     a square that stops him though the very same picture is open ground elsewhere on the map, and he can stand on two sides of it
gap      one blocked square between two open ones on the same level, drawn seven tenths like ground he can stand on
solid    a square he can stand on though the same picture stops him everywhere else on the map, three times or more"""
import collections, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import waived
import numpy as np
ROOT = Path(__file__).resolve().parents[3]; KNOWN = Path(__file__).with_name('walktest_known.json')
GAP = .3
def scan(name, d, tree):
    """raised ground is drawn higher up: a square's picture is looked for at its own height, a wall's at the height of whoever stands beside it"""
    import eyecheck as E; from seamcheck import ground
    sys.path[:0] = [str(tree/'tools/qa/collision')]; import core, sim
    W, H = E.size(d); W, H = min(W, 128), min(H, 128); m = core.Map(str(tree), name); got = {tuple(c[:2]) for c in E.reached(d, name)}
    if len(got) < 6: return None
    im, _ = ground(P0, d); high = lambda x, z: sim.ground_at(m, x*16+8, z*16+8) >> 16; kind = lambda x, z: E.cell(d, 0, x, z)[1]
    def pic(x, z, h): t = z*16-h; return im[t:t+16, x*16:x*16+16].tobytes() if 0 <= t <= H*16-16 else None
    at = {c: high(*c) for c in got}; walked = collections.Counter(pic(*c, h) for c, h in at.items()); stops = {}; out = []
    for x, z in got:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x+a, z+b)
            if n not in got and 0 <= n[0] < W and 0 <= n[1] < H and kind(*n) == 255: stops.setdefault(n, []).append(at[x, z])
    stop = collections.Counter(pic(*c, h[0]) for c, h in stops.items())
    open_ = np.array([np.frombuffer(p, np.uint8).reshape(16, 16, 3) for p in walked if p]).astype(int)
    def unlike(p): t = np.frombuffer(p, np.uint8).reshape(16, 16, 3).astype(int); return float((np.abs(open_-t).sum(3) > 60).mean((1, 2)).min())       # share of dots that differ from the nearest ground he can stand on
    for c, h in stops.items():
        p = pic(*c, h[0]); x, z = c
        if any(at.get(a) is not None and at.get(a) == at.get(b) for a, b in (((x-1, z), (x+1, z)), ((x, z-1), (x, z+1)))) and p:
            if unlike(p) <= GAP: out.append(('gap', *c, h[0])); continue
        if p and len(h) >= 2 and walked[p] >= 2 and walked[p] >= stop[p]*.25: out.append(('wall', *c, h[0]))
    for c, h in at.items():
        p = pic(*c, h)
        if stop[p] >= 3 and walked[p] == 1 and kind(*c) == 0: out.append(('solid', *c, h))
    return out, im
def main(a):
    global P0
    tree = ROOT; draw = None
    if '--tree' in a: i = a.index('--tree'); tree = Path(a[i+1]); del a[i:i+2]
    if '--draw' in a: i = a.index('--draw'); draw = Path(a[i+1]); draw.mkdir(parents=True, exist_ok=True); del a[i:i+2]
    sys.path[:0] = [str(tree/'tools/qa')]; import eyecheck as E
    P0 = E.viewer.Project(str(tree)); found = {}; closed = []
    for n, d in E.maps(P0):
        if a and a != ['--accept'] and not any(q.lower() in n.lower() for q in a): continue
        try: r = scan(n, d, tree)
        except (Exception, SystemExit) as e: closed.append(f'{n}: {type(e).__name__} {str(e)[:60]}'); continue
        if r is None: closed.append(n+': no door to start from'); continue
        if r[0]: found[n] = [f'{k} {x},{z}' for k, x, z, h in r[0]]
        if draw and r[0]:
            from PIL import Image, ImageDraw
            I = Image.fromarray(r[1]).resize((r[1].shape[1]*2, r[1].shape[0]*2), 0); g = ImageDraw.Draw(I); [g.rectangle([x*32+2, z*32-2*h+2, x*32+29, z*32-2*h+29], outline=(255, 0, 0) if k == 'wall' else (255, 255, 0), width=2) for k, x, z, h in r[0]]; I.save(draw/f'walk_{n}.png')
    if a == ['--accept']: waived.save(KNOWN, found); return 0
    known = json.loads(KNOWN.read_text()) if KNOWN.is_file() and tree == ROOT else {}; bad = 0
    for n, l in sorted(found.items(), key=lambda q: -len(q[1])):
        new = [q for q in l if q not in known.get(n, [])]; bad |= bool(new)
        if new: print(f'{n}: {len(new)}  '+'; '.join(new[:14])+(' ...' if len(new) > 14 else ''))
    print(f'{sum(map(len, found.values()))} in all, {sum(map(len, known.values()))} known'); print('NOT WALKED '+'; '.join(closed) if closed else 'every place was walked'); return bad
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
