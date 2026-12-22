"""Rebuild Nereth's lands from the approved design map with the pipeline that drew Varethia: native Angara art, quilted, repaired.
Varethia is never touched, nor any registered point. Usage: nereth_lands.py --out new.npy [--only Zealandia,...] [--install]"""
import argparse, sys, time
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_closing, binary_dilation, binary_erosion, binary_opening, distance_transform_edt, label
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/worldforge'), str(ROOT/'tools/ashfall_devkit/runner')]
import canon, nereth_design as D, beaches as B
from native import Angara, CLASSES, OCEAN, SHALLOWS, RIVER, LAKE, BEACH, SAND, GRASS, PATH, FOREST, MOUNTAIN, BRIDGE, SNOW
from coast import NativeModel
from reference import stock_reference
import geography as G
BOX = {'Hollow Lands': (2, 34, 58, 117), 'Drowned Reach': (100, 6, 218, 70), 'Zealandia': (138, 72, 206, 168), 'Namaris': (203, 40, 270, 197), 'Obsidian Expanse': (96, 172, 206, 219)}
FIXED = [(6132, 2976), (6132, 3004), (6192, 3000), (6216, 3000), (6216, 3020)]                   # passage, its return, the vessel's berth

def design(name, old=None):
    """native classes and the 4 px land mask of one land, with every land ringed by sand where the design has none to land on"""
    x0, z0, x1, z1 = BOX[name]; px, _ = D.classes(); k = D.cells(px)[z0:z1, x0:x1]; p = px[z0*4:z1*4, x0*4:x1*4].copy()
    if name == 'Obsidian Expanse': k[k == D.WALL] = D.GROUND; p[p == D.WALL] = D.GROUND
    pit = k == D.PIT; core = binary_erosion(pit, np.ones((3, 3)), iterations=2); core = binary_dilation(core, np.ones((3, 3))) | binary_opening(pit & ~binary_dilation(core, np.ones((3, 3)), iterations=3), np.ones((2, 2))); lp, _n = label(core); core &= np.bincount(lp.ravel())[lp] >= 7; k[pit & ~core] = D.GROUND                      # a few real pits, no hairline cracks
    lut = {D.DEEP: OCEAN, D.SHELF: SHALLOWS, D.DROWNED: SHALLOWS, D.GROUND: GRASS, D.WOOD: FOREST, D.ROCK: MOUNTAIN, D.SAND: BEACH, D.PIT: GRASS, D.STREAM: RIVER, D.CRYSTAL: GRASS, D.WALL: MOUNTAIN, D.ABYSS: OCEAN}
    c = np.vectorize(lut.get)(k); land = ~np.isin(k, (D.DEEP, D.SHELF, D.DROWNED, D.ABYSS))
    if name == 'Drowned Reach':                                                                   # a flooded land, not a sandbank: join its fragments into islands
        k = np.where(k == D.SAND, D.GROUND, k); c = np.vectorize(lut.get)(k); join = binary_closing(land & (k != D.WALL), np.ones((4, 4)), iterations=1) & ~binary_dilation(k == D.WALL, iterations=3); c[join & ~land] = GRASS; k[join & ~land] = D.GROUND; land |= join
        drop = land & ~binary_opening(land, np.ones((3, 3))) & (k != D.WALL); land &= ~drop; c[drop] = SHALLOWS; k[drop] = D.DROWNED
    lab, n = label(land); s = np.bincount(lab.ravel()); s[0] = 0
    small = land & (s[lab] < 5)
    if old is not None:                                                                          # lettering is not land: keep only what the world has
        have = binary_dilation(B.cats_cell(old[:, z0:z1, x0:x1]) == 1, iterations=3); share = np.bincount(lab[have].ravel(), minlength=n+1)/np.maximum(np.bincount(lab.ravel(), minlength=n+1), 1); small |= land & (share[lab] < .45)
        c[~land & ~have & ~binary_dilation(land & ~small, iterations=9) & (c == SHALLOWS)] = OCEAN
    c[small] = OCEAN; land &= ~small
    sea = ~land; coastd = distance_transform_edt(land)
    rng = G.noise(c.shape, 9, 11)                                                                # long beaches, broken by cliffs
    c[land & (coastd <= 1.5) & ~np.isin(c, (RIVER, MOUNTAIN)) & (rng > {'Drowned Reach': .22, 'Namaris': .05, 'Zealandia': .1, 'Hollow Lands': 0., 'Obsidian Expanse': .05}[name])] = BEACH
    c[land & (coastd > 1.5) & (coastd <= 2.3) & (c == GRASS) & (rng > .38)] = SAND
    c[(c == BEACH) & (coastd > 1.5)] = SAND
    if name == 'Namaris': c[(k == D.CRYSTAL) & land & (coastd > 2)] = SNOW                         # crystal fields, coloured by the land's light
    edge = np.zeros_like(land); edge[2:-2, 2:-2] = True
    PITS[name] = (k == D.PIT) & land; c = country(name, c, land, coastd)
    c, plan = room(name, c, land & (k != D.WALL) & edge, distance_transform_edt(land & (k != D.WALL)))
    near = distance_transform_edt(sea) <= 3; c[sea & (c == OCEAN) & near & (k != D.ABYSS)] = SHALLOWS
    m = zoom_mask(land); land4 = m; PLAN[name] = plan; return c, land, land4, k

PLAN = {}
def country(name, c, land, coastd):
    """No empty plains: where open grass runs more than three cells from anything, grow a wood or raise low hills (as Varethia has)"""
    wood = {'Hollow Lands': .32, 'Drowned Reach': .32, 'Zealandia': .3, 'Namaris': .32, 'Obsidian Expanse': .2}[name]; hill = {'Drowned Reach': .22, 'Obsidian Expanse': .27}.get(name, .24)
    c = c.copy(); a, b = G.noise(c.shape, 7, 41), G.noise(c.shape, 9, 77); inner = land & (coastd > 1.6)
    for kind, share, field in ((MOUNTAIN, hill, b), (FOREST, wood, a)):
        for _ in range(5):
            lack = int(share*land.sum()-(c[land] == kind).sum())
            if lack <= 0: break
            feature = land & np.isin(c, (MOUNTAIN, FOREST, RIVER, SNOW)); away = distance_transform_edt(~feature); free = inner & (c == GRASS); score = np.where(free, field+.22*np.minimum(away, 6), -9)
            thr = np.sort(score[free])[::-1][min(lack, free.sum()-1)] if free.any() else 9; grow = binary_opening(score >= thr, np.ones((2, 2))); c[grow & free] = kind
    return c
# Every town and dungeon of docs/nereth-master-architecture.md: (name, kind, where the design map wants it in its own pixels, cells from the sea).
# Varethia's six places set the pattern: a port on the shore, towns 2 to 4 cells inland, seven cells or more apart, open ground around.
SITES = {
 'Hollow Lands': (('Bleakwatch', 'town', 116, 388, 2.5), ('The Silent Threshold', 'dungeon', 84, 468, 2.5), ('Mirehaven', 'town', 150, 222, 4), ('Salt-Vein Catacombs', 'dungeon', 66, 340, 6)),
 'Drowned Reach': (('The Last Quays', 'town', 596, 180, 2.5), ('Undertow Cisterns', 'dungeon', 480, 212, 2.5), ('High-Roost', 'town', 800, 160, 3), ('Cascade Grotto', 'dungeon', 712, 262, 2)),
 'Zealandia': (('Deep Berth Harbour', 'town', 722, 520, 2), ('The Sunken Lockworks', 'dungeon', 655, 470, 2), ('Shoal-Market', 'town', 622, 392, 2), ('Rift-Scar Trench', 'dungeon', 756, 640, 2)),
 'Namaris': (('Duskwatch', 'town', 900, 400, 4), ('Cathedral of the Unsetting Flame', 'dungeon', 1000, 560, 5), ('Solace-Terrace', 'town', 962, 300, 5), ('The Mirror-Foundry', 'dungeon', 868, 745, 4)),
 'Obsidian Expanse': (('Cinderpost', 'town', 604, 806, 5), ('The Broken Pillar', 'dungeon', 728, 850, 5), ('Ash-Harbor', 'town', 772, 800, 2.5), ('The Warning Galleries', 'dungeon', 456, 842, 4))}
SIDE = {(-1, 0): 1, (0, 1): 2, (1, 0): 4, (0, -1): 8}                                              # north, east, south, west
PITS = {}
def link(store, path):
    for u, v in zip(path, path[1:]):
        d = (v[0]-u[0], v[1]-u[1]); store[u] = store.get(u, 0) | SIDE[d]; store[v] = store.get(v, 0) | SIDE[-d[0], -d[1]]
def room(name, c, land, coastd):
    """Leave room to walk, build and explore: ranges no larger than Varethia's share, open sites for towns and dungeons, and roads
    with clear ground beside them from every site to a beach, bridging rivers."""
    import heapq
    c = c.copy(); mt = land & (c == MOUNTAIN); cap = int(.29*land.sum())
    if mt.sum() > cap:                                                                          # keep the heart of each range
        score = distance_transform_edt(mt) + .8*G.noise(c.shape, 6, 5); thr = np.sort(score[mt])[::-1][cap]; c[mt & (score < thr)] = GRASS
    lab, n = label(land); size = np.bincount(lab.ravel()); size[0] = 0; big = [i for i in size.argsort()[::-1] if size[i] >= 45]; sites = []
    zz, xx = np.indices(c.shape); inner = land & (coastd >= 3.2); fixed = [((X-5120)//32-BOX[name][0], Z//32-BOX[name][1]) for X, Z in FIXED[:1]] if name == 'Hollow Lands' else []
    taken = [(cz, cx) for cx, cz in fixed]; names = []
    for label_, kind, px, py, shore in SITES[name]:
        gx, gz = px/4-BOX[name][0], (py-46)/4-BOX[name][1]; d = np.hypot(zz-gz, xx-gx)*.55 + 2.2*np.abs(coastd-shore)
        d += 3.*(c == RIVER) + 2*(c == MOUNTAIN); d[~land | (coastd < 1.8) | ~np.isin(lab, big)] = 1e9
        for z, x in taken: d += np.where(np.hypot(zz-z, xx-x) < 7.2, 400, 0)
        z, x = np.unravel_index(d.argmin(), d.shape); sites.append((int(z), int(x))); names.append((label_, kind)); taken.append((z, x))
        near = np.hypot(zz-z, xx-x) <= 3.3; c[near & land & np.isin(c, (MOUNTAIN, FOREST, RIVER, SNOW))] = GRASS
    # rivers: out of the ranges, down to the sea, clear of every plot
    RL = {}; rng = np.random.default_rng(len(name)*7+3); clear = np.min([np.hypot(zz-z, xx-x) for z, x in sites]+[np.full(c.shape, 99.)], 0) > 4.2; pitn = binary_dilation(PITS.get(name, np.zeros_like(land)), np.ones((3, 3))); hills = land & (c == MOUNTAIN) & (coastd >= 4) & clear & ~pitn; made = []
    field = 1+2.6*(G.noise(c.shape, 3, 19)+1)
    for _ in range(max(2, int(land.sum()/260))):
        free = hills.copy()
        for q in made: free &= np.hypot(zz-q[0], xx-q[1]) > 9
        spots = np.argwhere(free)
        if not len(spots): break
        top = max((tuple(int(v) for v in q) for q in spots[rng.permutation(len(spots))[:12]]), key=lambda q: coastd[q]); made.append(top)
        dist = np.full(c.shape, np.inf); prev = {}; heap = [(0., top)]; dist[top] = 0; end = None
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]: continue
            if coastd[u] <= 1 or (u in RL and u != top): end = u; break
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (u[0]+a, u[1]+b)
                if 0 <= q[0] < c.shape[0] and 0 <= q[1] < c.shape[1] and land[q] and clear[q] and not pitn[q] and d+field[q] < dist[q]: dist[q] = d+field[q]; prev[q] = u; heapq.heappush(heap, (dist[q], q))
        if end is None: continue
        path = [end]
        while path[-1] in prev: path.append(prev[path[-1]])
        link(RL, path)
        for q in path: c[q] = RIVER
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):                                            # and out into the sea
            q = (end[0]+a, end[1]+b)
            if 0 <= q[0] < c.shape[0] and 0 <= q[1] < c.shape[1] and coastd[end] <= 1 and not land[q]: RL[end] = RL.get(end, 0) | SIDE[a, b]; break
    WL = {}
    beach = land & (c == BEACH); roads = np.zeros_like(land); cost = np.select([c == MOUNTAIN, c == RIVER, c == FOREST, c == SNOW], [9., 7., 2.5, 3.], 1.) + 1.2*(coastd < 1.6); cost[~land] = 1e9
    def route(src, goal):
        dist = np.full(c.shape, np.inf); prev = {}; h = [(0., src)]; dist[src] = 0
        while h:
            d, (z, x) = heapq.heappop(h)
            if d > dist[z, x]: continue
            if goal[z, x] and (z, x) != src:
                p = [(z, x)]
                while p[-1] in prev: p.append(prev[p[-1]])
                return p
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (z+a, x+b)
                if 0 <= q[0] < c.shape[0] and 0 <= q[1] < c.shape[1] and land[q]:
                    e = d + cost[q]*(.35 if roads[q] else 1)
                    if e < dist[q]: dist[q] = e; prev[q] = (z, x); heapq.heappush(h, (e, q))
        return []
    for j, st in enumerate(sites):                                                              # each site to the nearest beach, then to its neighbours by land
        legs = [route(st, beach & (lab == lab[st]))]
        for o in sites[:j]:
            if lab[o] == lab[st]: g = np.zeros_like(land); g[o] = True; legs.append(route(st, g)); break
        for x, z in fixed:
            g = np.zeros_like(land); g[z, x] = True
            if j == 0 and land[z, x] and lab[z, x] == lab[st]: legs.append(route(st, g))
        for p in legs:
            link(WL, p)
            for q in p: roads[q] = True
    verge = binary_dilation(roads, np.ones((3, 3))) & land; c[verge & np.isin(c, (MOUNTAIN, FOREST, SNOW))] = GRASS
    wet = roads & (c == RIVER); c[roads & ~wet & np.isin(c, (GRASS, SAND, FOREST, MOUNTAIN, SNOW))] = PATH; c[wet] = BRIDGE
    return c, dict(sites=sites, names=names, roadlinks=WL, riverlinks=RL, roads=int(roads.sum()))

def walkroom(w, box, plan=None, ox=5120):
    """measured on finished words, in the 4 px collision the player walks on"""
    from native import cell_collision
    x0, z0, x1, z1 = box; v = cell_collision(B.TERRAIN, w[0, z0:z1, x0:x1], w[1, z0:z1, x0:x1]).transpose(0, 2, 1, 3).reshape((z1-z0)*8, (x1-x0)*8)
    walk = np.isin(v, (5, 7, 8, 9, 10, 11, 12)); dry = walk | np.isin(v, (14, 15)); lab, _ = label(walk); size = np.bincount(lab.ravel()); size[0] = 0; main = size.argmax()
    clear = distance_transform_edt(walk)/8; r = dict(walkable_share=round(float(walk.sum()/dry.sum()), 2), main_share=round(float(size[main]/walk.sum()), 2), open_town_ground=round(float((clear >= 2).sum()/dry.sum()), 2), widest_clearing_cells=round(float(clear.max()*2), 1), walkable_cells=int(walk.sum()/64))
    if plan:
        sand = v == 5; r['sites'] = []
        for (z, x), (nm, kd) in zip(plan['sites'], plan['names']):
            a = walk[(z-2)*8:(z+3)*8, (x-2)*8:(x+3)*8]; i = lab[z*8+4, x*8+4]; r['sites'].append(dict(name=nm, kind=kd, world=(ox+(x0+x)*32+16, (z0+z)*32+16), open=round(float(a.mean()), 2), beach_on_foot=bool(i and (sand & (lab == i)).sum() > 60), ground=int(size[i]/64) if i else 0))
    return r

def zoom_mask(land):
    """a rounded 4 px shoreline from the cell mask; a cell keeps its majority"""
    from scipy.ndimage import gaussian_filter
    big = np.repeat(np.repeat(land.astype(float), 8, 0), 8, 1); wob = G.noise((land.shape[0]*2, land.shape[1]*2), 5, 23); wob = np.repeat(np.repeat(wob, 4, 0), 4, 1)
    return gaussian_filter(big, 4.2) + .10*gaussian_filter(wob, 2) > .5

def build(name, A, old, seed=3):
    x0, z0, x1, z1 = BOX[name]; cls, land, land4, k = design(name, old); t = time.time(); q = G.Quilter(A)
    lo, up, cur = q.tile(cls, seed=seed); lo, up, cur, frozen, ci = G.coast(A, cls, cur.copy(), land4)
    lo, up, cur, rinfo = G.repair(A, cls, cur, frozen=frozen); lo, up, cur, di = G.detail(A, cls, cur, frozen=frozen, seed=seed)
    lo, up, cls, cur, li = G.link_passes(A, cls, cur); lo = G.neutral_encounters(lo)
    touch = binary_dilation(land, iterations=4) | (cls == SHALLOWS) | binary_dilation(np.isin(B.cats_cell(old[:, z0:z1, x0:x1]), (1,)), iterations=5)
    touch &= k != D.ABYSS; touch &= k != D.WALL
    for X, Z in FIXED:
        cx, cz = (X-5120)//32-x0, Z//32-z0
        if 0 <= cx < x1-x0 and 0 <= cz < z1-z0: touch[max(0, cz-4):cz+5, max(0, cx-4):cx+5] = False
    print(name, 'built in %.0fs' % (time.time()-t), {CLASSES[i]: int((cls[land] == i).sum()) for i in np.unique(cls[land])}, flush=True)
    out = old[:, z0:z1, x0:x1].copy(); out[0][touch] = lo[touch]; out[1][touch] = up[touch]; return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--only', default=','.join(BOX)); ap.add_argument('--install', action='store_true'); ap.add_argument('--base'); a = ap.parse_args()
    old = np.load(a.base) if a.base else B.load(); w = old.copy(); t = canon.Terrain(stock_reference()); A = Angara(t, NativeModel(t))
    snow = binary_dilation(A.cls == SNOW, iterations=1); A.authentic = A.authentic & ~snow; A.used = A.used & (G.stack_class(A) != SNOW)
    B.TERRAIN = t
    for n in a.only.split(','):
        x0, z0, x1, z1 = BOX[n]; w[:, z0:z1, x0:x1] = build(n, A, w)
    np.save(a.out, w); import json; print(json.dumps(walkroom(w, BOX[n], PLAN[n])))
    import json; Path(a.out).with_suffix('.json').write_text(json.dumps({n: walkroom(w, BOX[n], PLAN[n]) for n in a.only.split(',')}, default=float))
    if a.install: B.save(w, B.load())
if __name__ == '__main__': main()
