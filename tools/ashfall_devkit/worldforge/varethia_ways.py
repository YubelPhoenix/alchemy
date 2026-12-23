"""Varethia's roads drawn again as paths people wore down; its towns, bridges and rivers stay where they are.
Reads the map as it stood before (commit ead64a18). Usage: varethia_ways.py [--install] [--png F]"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, label
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'runner')]
import beaches as B, geography as G, nereth_curves as C, nereth_lands as N, nereth_ways as Y
from native import classify, cell_collision, GRASS, PATH, RIVER, LAKE, OCEAN, SHALLOWS, MOUNTAIN, FOREST
NAME = 'Varethia'; BOX = (79, 100, 143, 166); N.BOX[NAME] = BOX; Y.WAYS[NAME] = dict(pits=[])
PLACE = {'Port Veylan': (87.3, 122.6), 'Eldermere': (90, 129.5), 'Caer Vareth': (116.2, 124.1), 'Dunrath': (106.2, 127.1), 'Hollow Crown': (130, 143), 'Sepulcher': (104, 144.3)}      # world cells, as in lower_world_light.inc
BRIDGE = {'west': (92, 122, 'EW'), 'north': (108, 117, 'EW'), 'north-east': (118, 123, 'EW'), 'east': (122, 130, 'NS'), 'south-west': (102, 145, 'EW'), 'south-east': (125, 154, 'EW')}
ROADS = [['Port Veylan', 'west', (98, 123.3), (104.4, 123.2), 'Dunrath'], ['Dunrath', (106, 121.5), 'north', (110.6, 115.4), (113.6, 112.4), (118, 113.2), (123.4, 115.6)], [(118, 113.2), (120.8, 118.6), 'north-east', 'Caer Vareth'],
         ['Caer Vareth', (114.6, 128.4)], ['Dunrath', (110.4, 127.9), (114.6, 128.4), (119.5, 128), 'east', (123.6, 134.5), (124.4, 139.6), 'Hollow Crown'], ['Hollow Crown', (128.8, 148), 'south-east', (117.5, 155.4), (111, 157), (102.6, 157.7)],
         ['Dunrath', (106.4, 133), (105.6, 139), 'Sepulcher'], ['Sepulcher', 'south-west', (95.4, 145.3), (92, 141), (93.4, 136.4), (91, 133), 'Eldermere'], ['Port Veylan', 'Eldermere'], [(95.4, 145.3), (95.9, 149.2)]]
OLD = [[(87.5, 122.5), (94, 122.5), (94.5, 123.5), (104.5, 123.5), (106, 125.5)], [(106, 117), (110.5, 117), (110.5, 112.3), (118, 112.3), (118.5, 116), (120.5, 116.6), (120.5, 123.3), (116.8, 123.3), (115.3, 124.5), (115.3, 128.4)], [(106.5, 117), (105.4, 121), (105.4, 125), (106.5, 126.5), (106.5, 134.5), (105.3, 135.5), (105.3, 143), (104, 145.5), (92.7, 145.5), (91.3, 144), (91.3, 139.5), (93.4, 139), (93.4, 136.3), (90.5, 135), (90.5, 127.4), (89, 127)],
       [(106.5, 127.4), (113, 127.4), (115, 128.4), (122.4, 128.4), (122.4, 132), (123.4, 133), (123.4, 140), (124.5, 140.4), (129.5, 140.4), (129.5, 153.4), (115.4, 154.4), (115.4, 157.4), (103.5, 157.5)], [(95.4, 145.5), (95.4, 147.6)]]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--install', action='store_true'); ap.add_argument('--out', default='/tmp/nereth_ways/varethia.npy'); ap.add_argument('--fast', action='store_true'); ap.add_argument('--wander', type=float, default=13); a = ap.parse_args()
    x0, z0, x1, z1 = BOX; h, wd = z1-z0, x1-x0; S = (h*2, wd*2); w = B.load(); t = B.TERRAIN = B.ExtendedTerrain(B.ROOT, block_rows=656); cut = np.s_[z0:z1, x0:x1]; cls = classify(t, w[0], w[1])[cut]
    col = cell_collision(t, w[0][cut], w[1][cut]); water = np.isin(col, (1, 2, 3, 4, 6)); land = ~np.isin(cls, (OCEAN, SHALLOWS)); up = w[1][cut] & 0xffff
    at = lambda p: (int(round((p[1]-z0)*2)), int(round((p[0]-x0)*2)))                            # world cells -> lattice point
    mid = {k: (int((z-z0)*2+1), int((x-x0)*2+1), d) for k, (x, z, d) in BRIDGE.items()}; br = np.zeros((h, wd), bool)
    for r, c, _ in mid.values(): br[r//2, c//2] = True
    river = water.any((2, 3)) & (distance_transform_edt(land) > 0) & ~br & land; river |= np.isin(cls, (RIVER, LAKE))
    big = lambda m: np.repeat(np.repeat(m, 2, 0), 2, 1); tall = cls == MOUNTAIN; wood = cls == FOREST
    cost = np.where(tall, 60., np.where(wood, 9., 1.)); cost[binary_dilation(tall)] += 1.5; cost[~land] = 40; c0 = big(cost).astype(float); wet = big(river); c0[binary_dilation(wet, np.ones((4, 4)))] = 500
    for r, c, d in mid.values():                                                                  # straight on to every bridge
        c0[r-3:r+4, c-3:c+4] = 700; line = [(r, c+i) if d == 'EW' else (r+i, c) for i in range(-4, 5)]
        for q in line: c0[q] = .5
    noise = 1.2*(G.noise(S, 4, 57)+1); lines = []; have = np.zeros(S, bool)
    where = lambda p: at(PLACE[p]) if p in PLACE else mid[p][:2] if isinstance(p, str) else at(p)
    for road in ROADS:
        path = []
        for p, q in zip(road, road[1:]):
            c = c0.copy(); c[have] = np.minimum(c[have], .45); goal = np.zeros(S, bool); goal[where(q)] = True; r = Y.lattice_route(where(p), goal, c, noise); assert r, ('no way', p, q); path += r if not path else r[1:]
        lines.append(path)
        for q in path: have[q] = True
    pins = [(*where(p), 2) for p in PLACE]+[(r, c, 5) for r, c, _ in mid.values()]
    vo = json.loads((HERE/'nereth_ways.json').read_text())['road']; best = None
    for seed in range(40):
        amount = a.wander*(1-.012*seed); RO = []
        for p, q in zip(lines, C.wander([[(y*8, x*8) for y, x in l] for l in lines], pins, amount, 9, 77+seed, S)):
            still = [i for i, v in enumerate(p) if any(abs(v[0]-r)+abs(v[1]-c) <= 3 and v[0 if d == 'EW' else 1] == (r if d == 'EW' else c) for r, c, d in mid.values())]
            d = C.smooth(q, still, 2.6); f = G.noise(S, 5, 6)[np.clip((d[:, 0]//8).astype(int), 0, S[0]-1), np.clip((d[:, 1]//8).astype(int), 0, S[1]-1)]; r = 3.8+2.2*np.clip(.5+f*1.1, 0, 1)
            for y, x, _ in mid.values(): r = np.where(np.hypot(d[:, 0]-y*8, d[:, 1]-x*8) < 22, 4.6, r)
            RO.append((d, r))
        want = C.distance(S, RO); cells = lambda L: {(int(r)//2, int(c)//2) for r, c in np.argwhere(~np.isin(C.code(L), C.BLANK))}
        L, bad = C.fit(want, vo, seed=seed); on = cells(L); hit = sum(bool(river[q]) and not binary_dilation(br)[q] for q in on); hill = sum(bool(tall[q]) for q in on); inside = C.STEP[L] > 0; pieces = label(inside)[1]
        score = 4*bad+30*hit+3*hill+20*abs(pieces-1)
        if best is None or score < best[0]: best = (score, seed, RO, L, dict(misfits=bad, on_river=hit, on_hills=hill, pieces=pieces))
        if score == 0: break
    print('drawn', best[0], 'seed', best[1], best[4]); RO, L = best[2:4]; cc = C.code(L); q = {}; drawn = {}
    for r, c in np.argwhere(~np.isin(cc, C.BLANK)):
        cell = (int(r)//2, int(c)//2)
        if br[cell] or water[cell].reshape(8, 8)[(r % 2)*4:(r % 2)*4+4, (c % 2)*4:(c % 2)*4+4].mean() > .3: continue
        q.setdefault(cell, {})[int(r) % 2, int(c) % 2] = ('road', int(cc[r, c]))
    need = np.zeros((h, wd), bool); need[tuple(zip(*q))] = True
    st = B.Stacks(t, w); key = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(st.lo, st.up))}; sandy = Y.W_sand(st); share = np.array([[sandy[key[int(a), int(b)]] for a, b in zip(r, s)] for r, s in zip(w[0][cut], w[1][cut])])
    zz, xx = np.indices((h, wd)); near = np.full((h, wd), 99.)
    for l in OLD:
        for (ax, az), (bx, bz) in zip(l, l[1:]):
            for k in np.linspace(0, 1, 40): near = np.minimum(near, np.hypot(xx+.5-(ax+(bx-ax)*k-x0), zz+.5-(az+(bz-az)*k-z0)))
    sea = distance_transform_edt(land); body, _ = label(share > .5); wide = distance_transform_edt(share > .5) > 1.5; old = (near < 1.5) & (share > .02) & ~br & ~river & ~(binary_dilation(wide, np.ones((3, 3))))
    print('old road cells', int(old.sum()), 'new', int(need.sum())); fake = np.where(old, PATH, cls); goal = np.where(old | np.isin(cls, (RIVER, LAKE)), GRASS, cls); goal = np.where(need & np.isin(goal, (FOREST, MOUNTAIN, PATH)), GRASS, goal); fake = np.where(np.isin(cls, (RIVER, LAKE)) | br, GRASS, fake); goal[br] = GRASS
    frozen = river | br | ~binary_dilation(old | need, np.ones((3, 3)), iterations=2)
    out = Path(a.out); out.parent.mkdir(exist_ok=True)
    if a.fast: w = np.load(out)
    else: w = Y.ground(NAME, w.copy(), st, Y.joins(st), fake, goal, need, frozen); np.save(out, w)
    kinds = {k for v in q.values() for k in v.values()}; d = dict(q=q, br={}, A={k: Y.draw(*k) for k in kinds}, inside={k: C.inside(k[1]) for k in kinds}); print('tiles', len(kinds))
    if a.install:
        Y.install(NAME, w, d); f = HERE/'nereth_ways.json'; j = json.loads(f.read_text()); pts = lambda s: [[int(5120+x0*32+x*2), int(z0*32+y*2)] for y, x in list(s[0][::12])+[s[0][-1]]]
        j['drawn'][NAME] = dict(roads=[pts(s) for s in RO], rivers=[], bridges=[[5120+x*32+16, z*32+16] for x, z, _ in BRIDGE.values()]); f.write_text(json.dumps(j))
if __name__ == '__main__': main()
