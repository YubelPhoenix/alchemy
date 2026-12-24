"""Rivers, roads and bridges for Nereth's lands, laid as one network, and something growing where there was nothing.

A land first drawn by nereth_lands/nereth_compose had river and road art wherever a stack happened to fit, so rivers began and ended in open
grass and bridges stood where no road came. Here every river runs from the hills to the sea, every road joins two places, and a bridge stands
only where a road crosses a river. The ground under them is solved again from native stacks; the water and the road lie on the upper layer,
drawn on an 8 pixel lattice (nereth_way_tiles.json), so they bend and always join.

The lines are curved and uneven (nereth_curves.py): Varethia's first roads were called too square and too neat. nereth_ways_draw.py draws a land, install() writes it."""
import argparse, heapq, json, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, binary_opening, distance_transform_edt, gaussian_filter, label
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/worldforge'), str(ROOT/'tools/ashfall_devkit/runner')]
import beaches as B, nereth_lands as N, geography as G
from native import classify, OCEAN, SHALLOWS, RIVER, LAKE, BEACH, SAND, GRASS, PATH, DIRT, FOREST, MOUNTAIN, BRIDGE, SNOW
from coast import EMPTY_UP
OPEN = (GRASS, SAND, PATH, DIRT, BEACH, BRIDGE, SNOW)
# Per land: roads between places (cells of its box; names are its sites), and where each river rises and which way it goes to the sea.
WAYS = {'Hollow Lands': dict(
    roads=(('way up', 'Bleakwatch'), ('way up', 'The Silent Threshold'), ('Bleakwatch', 'Salt-Vein Catacombs'), ('Salt-Vein Catacombs', 'Mirehaven'), ('Mirehaven', (18, 46)), ('Bleakwatch', (53, 36))),
    rivers=(((12, 9), (9, 26), None), ((28, 10), (30, 36), (31, 20, 'EW')), ((44, 9), (45, 36), (46, 22, 'EW')), ((50, 6), (64, 33), (63, 28, 'EW'))), more=dict(way_up=(59, 29))),
 # Zealandia: the southern island's three places on one road, and a road over the empty island in the north (cells of its box; where the pictures really stand).
 'Zealandia': dict(wild=True, woods=((25, 17.2, 2), (25.2, 23.4, 1.5), (26.6, 32.6, 1.7), (23.6, 28.4, 1.5), (41, 48.6, 2.2), (38.6, 51.6, 1.8), (53, 64.8, 2.2), (50.2, 67.2, 1.8), (47.6, 64, 1.5)), stay=((40, 48, 55, 61),),
    places={'Shoal-Market': (47, 45), 'Lockworks': (60, 43), 'Deep Berth': (74, 48), 'over the bridge': (53, 42), 'the stop': (55, 50),
            'south beach': (40, 33), 'fire': (31, 22), 'north beach': (13, 13)},
    roads=(('Shoal-Market', 'Lockworks'), ('Lockworks', 'Deep Berth'), ('Shoal-Market', 'over the bridge'), ('south beach', 'fire'), ('fire', 'north beach')),
    rivers=(((19, 21), (26, 16), None),))}

def lattice_route(start, goals, cost, wander, bend=(0, .15, .9, 6, 9), river=False):
    """cheapest way over an 8 pixel lattice (two points to a cell), eight neighbours, turning as little as it must"""
    H, W = cost.shape; best = {}; heap = [(0., start, None)]; back = {}
    steps = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
    while heap:
        d, p, way = heapq.heappop(heap)
        if (p, way) in best: continue
        best[p, way] = d
        if goals[p] and p != start:
            out = [(p, way)]
            while out[-1] in back: out.append(back[out[-1]])
            return [q for q, _ in out][::-1]
        for s in steps:
            q = (p[0]+s[0], p[1]+s[1])
            if not (0 <= q[0] < H and 0 <= q[1] < W) or cost[q] >= 900: continue
            turn = 0 if way is None else bend[min(4, abs(s[0]-way[0])+abs(s[1]-way[1]))]
            k = (q, s)
            if k in best: continue
            line = 1.5 if river and (s[0] == 0 and q[0] % 2 == 0 or s[1] == 0 and q[1] % 2 == 0) else 1      # straight water keeps to the middle of a cell, where a bridge can stand
            e = d+line*(1.414 if s[0] and s[1] else 1)*cost[q]*(1+wander[q])+turn
            if e < getattr(lattice_route, 'seen', {}).get((id(goals), k), 1e9): heapq.heappush(heap, (e, q, s)); (back.setdefault(k, (p, way)) if k not in back else None)
    return []

def plan(name, cls):
    x0, z0, x1, z1 = N.BOX[name]; h, w = cls.shape; W = WAYS[name]; N_ = N.PLAN[name]
    place = dict(W['places']) if 'places' in W else {**{n: tuple(int(v) for v in s) for s, (n, _) in zip(N_['sites'], N_['names'])}, 'way up': W['more']['way_up']}
    big = lambda a: np.repeat(np.repeat(a, 2, 0), 2, 1); sea = np.isin(cls, (OCEAN, SHALLOWS)); land = ~sea; tall = land & (cls == MOUNTAIN); wood = land & (cls == FOREST)
    zz, xx = np.indices((h, w)); near = lambda p, r: np.hypot(zz-p[0], xx-p[1]) <= r
    pits = np.zeros((h, w), bool); up = W['words'][1, z0:z1, x0:x1]; pits |= np.isin(up, W['pits']); pits |= W.get('avoid', False); lake = W.get('lake', np.zeros((h, w), bool))
    coast = distance_transform_edt(land)
    at = lambda p: (p[0]*2+1, p[1]*2+1)
    # rivers
    base = np.where(tall, 60., np.where(wood, 1.7, 1.)); base[binary_dilation(tall)] += 1.2; base[binary_dilation(pits, np.ones((3, 3)))] = 999; base[sea] = 1.
    for p in place.values(): base[near(p, 2.6)] = 999
    base[binary_dilation(lake, np.ones((3, 3)))] = 999
    base[(coast <= 1.5) & land & ~np.isin(cls, (BEACH, SAND, GRASS))] = 30
    rivers = []; taken = np.zeros((h, w), bool)
    for k, (src, mouth, over) in enumerate(W['rivers']):
        c = base.copy(); c[binary_dilation(taken, np.ones((5, 5)))] = 999; goal = big(sea & near(mouth, 5)); c[0] = c[-1] = 999; start, head = at(src), []; wander = 9*np.clip(G.noise((h*2, w*2), 3.2, 31+k)+.35, 0, None); c = big(c).astype(float); bend = (0, .1, .5, 3, 9)
        if over:                                                                                  # it has to pass straight through this cell, where the road will cross
            y, x = at(over[:2]); line = [(y, x+i) if over[2] == 'EW' else (y, x-i) if over[2] == 'WE' else (y+i, x) for i in range(-3, 4)]; stop = np.zeros((h*2, w*2), bool); stop[line[0]] = True; q = c.copy(); q[tuple(zip(*line[1:]))] = 999
            head = lattice_route(start, stop, q, wander, bend, True); assert head, (name, 'river', k, 'cannot reach', over); head += line[1:-1]; start = line[-1]; c[tuple(zip(*head))] = 999
        r = lattice_route(start, goal, c, wander, bend, True); r = head+r if r else r; assert r, (name, 'no way for river', k, src, mouth); rivers.append(r)
        for a, b in r: taken[min(h-1, a//2), min(w-1, b//2)] = True
    wet = np.zeros((h*2, w*2), bool)
    for r in rivers:
        for q in r: wet[q] = True
    line_only = wet.copy(); mouth = np.zeros_like(wet); land2 = big(land); coast2 = distance_transform_edt(land2)
    # roads
    base = np.where(tall, 60., np.where(wood, 2.6, 1.)); base[binary_dilation(tall)] += .8; base[binary_dilation(pits, np.ones((3, 3)))] = 999; base[sea] = 999; base[land & (coast < 1.5)] = 5; base[lake] = 999; c0 = big(base).astype(float)
    fence = binary_dilation(wet, np.ones((5, 5))); roads = []; have = np.zeros_like(wet); fords = {}
    rng = np.random.default_rng(8)
    for k, r in enumerate(rivers):                                                                # a spring, a pool here and there, and a wider mouth
        spots = [(r[0], 2)]+[(r[-1-i], 1) for i in range(3)]; last = 0
        for i in range(8, len(r)-6):
            straight = len({(r[j+1][0]-r[j][0], r[j+1][1]-r[j][1]) for j in range(i-4, i+4) if j+1 < len(r)}) == 1
            if not straight and i-last > 9 and rng.random() < .5: spots.append((r[i], 1)); last = i
        for (y, x), size in spots:
            for a in range(-1, size):
                for b in range(-1, size):
                    if (abs(a)+abs(b) < 3 or size == 1) and 0 < y+a < h*2-1 and 0 < x+b < w*2-1 and cls[(y+a)//2, (x+b)//2] != MOUNTAIN: wet[y+a, x+b] = True
        for y, x in r:
            if coast2[y, x] < 3.5: mouth[max(0, y-2):y+3, max(0, x-2):x+3] = True
    wet = line_only.copy(); fence = binary_dilation(wet, np.ones((5, 5)))
    W['mouth'] = mouth
    for r in rivers:                                                                              # a bridge may stand where the river runs straight through the middle of a cell
        for i in range(2, len(r)-2):
            (a, b) = r[i]; d = {(r[j+1][0]-r[j][0], r[j+1][1]-r[j][1]) for j in range(i-2, i+2)}
            if len(d) == 1 and 0 in (v := next(iter(d))) and a % 2 and b % 2 and wet[a-1:a+2, b-1:b+2].sum() == 3: fords[a, b] = v
    for k, (a, b) in enumerate(W['roads']):
        p, q = at(place.get(a, a)), at(place.get(b, b)); c = c0.copy(); c[fence] = 999; c[have & ~fence] = .3
        for (y, x), v in fords.items():                                                           # straight over, two points of road on either side
            line = [(y+k*(v[0] == 0), x+k*(v[1] == 0)) for k in (-3, -2, -1, 0, 1, 2, 3)]
            if all(0 <= u < h*2 and 0 <= t < w*2 and c0[u, t] < 50 for u, t in line) and not any(wet[u, t] for u, t in line if (u, t) != (y, x)):
                for u, t in line[1:6]: c[u, t] = 3
        goal = np.zeros_like(wet); goal[q] = True; r = lattice_route(p, goal, c, 1.8*(G.noise((h*2, w*2), 4, 57+k)+1)); assert r, (name, 'no road', a, b); roads.append(r)
        for v in r: have[v] = True
    bridges = {q: 'across' if fords[q][1] == 0 else 'down' for q in zip(*(int_ for int_ in map(lambda a: a.tolist(), np.nonzero(have & wet))))}
    return place, rivers, roads, wet, have, pits, bridges

COL = dict(water=6, water2=2, glint=14, stone=191, stone2=182, stone3=196, road=146, road2=149, road3=153, sea=0, sea2=0)      # indices of the world's own art

def draw(nm, cd):
    """one tile of road or river; where it is thin the ground shows through"""
    import nereth_curves as C
    f=C.inside(cd); g=np.random.default_rng(cd*2+(nm=='road')); z=g.random((8,8)); z2=g.random((8,8)); im=np.zeros((8,8),int); K=COL
    if nm=='river':
        bank=(f>-1.5)&(f<=.3); im[bank]=np.where(z<.3,K['stone2'],np.where(z<.8,K['stone'],K['stone3']))[bank]; im[bank&(f<-.6)&(z2<.5)]=0
        im[f>.3]=np.where(z<.3,K['water2'],K['water'])[f>.3]; im[(f>.3)&(f<1.3)]=K['water2']; im[(f>3)&(z2>.96)]=K['glint']
    else:
        on=f+2.6*(z-.5)>.2; im[on]=np.where(z2<.3,K['road2'],np.where(z2<.9,K['road'],K['road3']))[on]; im[on&(f<1)&(z2<.45)]=K['road2']; im[(f>.2)&(f<2.2)&(z<.07)]=0
    return im

# --- the ground -----------------------------------------------------------------------------------------------------------------------------
def fill(name, cls, wet, road, place, pits, seed=3):
    """what should stand where there was nothing: woods and low hills wherever open grass runs more than two cells from anything"""
    h, w = cls.shape; c = cls.copy(); land = ~np.isin(c, (OCEAN, SHALLOWS)); coast = distance_transform_edt(land); zz, xx = np.indices((h, w))
    way = (wet | road).reshape(h, 2, w, 2).any((1, 3)); keep = binary_dilation(way, np.ones((3, 3))) | binary_dilation(pits, np.ones((3, 3)))
    for p in place.values(): keep |= np.hypot(zz-p[0], xx-p[1]) <= 3.2
    c[way & np.isin(c, (FOREST, MOUNTAIN))] = GRASS; c[binary_dilation(way) & (c == MOUNTAIN)] = GRASS
    free = land & np.isin(c, OPEN) & ~keep & (coast > 2.4); lab, k = 0, 0
    for kind, share, size, sd in ((MOUNTAIN, .16, 5, 21), (FOREST, .40, 4, 63)):
        n = G.noise((h, w), size, sd+seed); f = free & (c == GRASS); 
        if not f.any(): continue
        grow = f & (n > np.sort(n[f])[::-1][int(share*f.sum())]); grow = binary_opening(grow, np.ones((3, 3)))
        ids, _ = label(grow); size_ = np.bincount(ids.ravel()); grow &= size_[ids] >= (9 if kind == MOUNTAIN else 14); c[grow] = kind
    return c

def joins(st, strict=False):
    """what each join costs: nothing where the game's own maps have it, little where the drawing runs on, much where it breaks"""
    d = lambda a, b: np.sqrt(np.maximum((a*a).sum(1)[:, None]+(b*b).sum(1)[None]-2*a@b.T, 0)/a.shape[1])
    rgb = st.art(B.TERRAIN); k = len(rgb); e = {q: rgb[sl].reshape(k, -1).astype(np.float32) for q, sl in (('l', np.s_[:, :, :1]), ('r', np.s_[:, :, -1:]), ('t', np.s_[:, :1]), ('b', np.s_[:, -1:]))}
    from coast import NativeModel
    own = NativeModel(B.TERRAIN, 1); n = len(own.lo); wood = {'l': (st.cat[:, :, 0] == B.F), 'r': (st.cat[:, :, -1] == B.F), 't': (st.cat[:, 0] == B.F), 'b': (st.cat[:, -1] == B.F)}; out = []
    low = ~np.isin(st.cat, (B.F, B.M)).any((1, 2))
    for a, b, have, ours in (('r', 'l', own.h, st.h), ('b', 't', own.v, st.v)):                                    # only the original map's own joins are free: ours had bad ones among them
        f = d(e[a], e[b]); c = np.minimum(70, 2+420*np.maximum(f-.10, 0)).astype(np.float32); c[:n, :n][have] = 0; c[ours & low[:, None] & low[None]] = 0 if not strict else c[ours & low[:, None] & low[None]]                  # (the beaches were joined with care: those stay)
        p, q = wood[a].mean(1), wood[b].mean(1); cut = (np.abs(p[:, None]-q[None]) > .6) & (f > .12); c[cut] = np.maximum(c[cut], 45); out.append(c)      # and a wood never ends in a straight cut
    return out

def W_sand(st):
    """how much of each stack's drawing is sand or road"""
    if not hasattr(st, 'sandy'):
        rgb = st.art(B.TERRAIN) if hasattr(st, 'art') else None; r_, g_, b_ = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        st.sandy = ((r_ > .85) & (g_ > .8) & (b_ < .72)).mean((1, 2))
    return st.sandy

def grassy(st):
    """how much of each stack is plain grass, and how much of it bare red or grey earth"""
    rgb = st.art(B.TERRAIN); flat = (rgb.reshape(len(rgb), -1, 3)*255+.5).astype(int); k = flat[..., 0] << 16 | flat[..., 1] << 8 | flat[..., 2]; bare = (st.up & 0xffff) == (EMPTY_UP & 0xffff)
    r_, g_, b_ = flat[..., 0], flat[..., 1], flat[..., 2]; earth = ((r_ > g_+12) & (g_ < 175)).mean(1)
    plain = np.nonzero(bare & (st.cat == B.G).all((1, 2)) & (g_.mean(1) > r_.mean(1)+60))[0]; std = flat[plain].std(1).sum(1); calm = plain[std <= np.percentile(std, 25)]; own = np.unique(k[calm]); return np.isin(k, own).mean(1), earth

def ground(name, w, st, joins, cls, want, way, frozen, seed=1):
    """solve the cells that change, and every cell whose art did not join its neighbour's, again from native stacks"""
    K = len(st.lo); sandy = W_sand(st); x0, z0, x1, z1 = N.BOX[name]; h, wd = want.shape; key = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(st.lo, st.up))}
    cur = np.array([[key[int(a), int(b)] for a, b in zip(r, q)] for r, q in zip(w[0, z0:z1, x0:x1], w[1, z0:z1, x0:x1])]); nh, nv = joins; land = ~np.isin(cls, (OCEAN, SHALLOWS)); inner = distance_transform_edt(land) > 1.5
    bad = np.zeros((h, wd), bool); a = nh[cur[:, :-1], cur[:, 1:]] > 24; bad[:, :-1] |= a; bad[:, 1:] |= a; a = nv[cur[:-1], cur[1:]] > 24; bad[:-1] |= a; bad[1:] |= a
    far = distance_transform_edt(land) > 4; litter = (sandy[cur] > .03) & far & (want == GRASS)                              # scraps of old road
    dry = (st.up[cur] & 0xffff) == (EMPTY_UP & 0xffff); dry &= np.isin(st.cat[cur], (B.G, B.S)).all((2, 3)) & (want == cls)       # ground a road can simply lie on
    leaf, earth = grassy(st); dry &= leaf[cur] > .97
    puddle = (st.cat[cur] == B.W).any((2, 3)) & (distance_transform_edt(land) > 2.5)
    act = (litter | puddle | binary_dilation(want != cls, np.ones((3, 3))) | (bad & inner) | (way & ~dry)) & land & ~frozen; shore = np.zeros_like(act); act &= inner; sand = (st.cat[cur] == B.S).any((2, 3)) & (distance_transform_edt(land) <= 4.5); ids, _ = label(sand, np.ones((3, 3))); frozen = frozen | sand & (np.bincount(ids.ravel())[ids] >= 14) & ~binary_dilation(np.isin(cls, (RIVER, BRIDGE, PATH, LAKE)), np.ones((3, 3))); act &= ~frozen; way = way & inner;      # a beach stays as it was drawn
    act[[0, -1]] = act[:, [0, -1]] = False
    kinds = {GRASS: B.G, SAND: B.S, BEACH: B.S, PATH: B.G, DIRT: B.G, FOREST: B.F, MOUNTAIN: B.M, SNOW: B.G, BRIDGE: B.G, OCEAN: B.W, SHALLOWS: B.W, RIVER: B.G, LAKE: B.G}
    cat = np.vectorize(kinds.get)(want); fine = np.repeat(np.repeat(cat, 8, 0), 8, 1); soft = np.stack([gaussian_filter((fine == k).astype(np.float32), 2.6) for k in range(5)], -1)+.02*np.random.default_rng(seed).random((h*8, wd*8, 5)); fine = soft.argmax(-1); P4 = fine.reshape(h, 8, wd, 8).transpose(0, 2, 1, 3).reshape(h, wd, 64)
    onehot = np.eye(5, dtype=np.float32)[st.cat.reshape(K, 64)]; bare = (st.up & 0xffff) == (EMPTY_UP & 0xffff); inland_ok = ~(st.cat == B.W).any((1, 2))
    zs, xs = np.nonzero(act); U = {}; ripe = binary_dilation(act)
    plainest = np.bincount(cur[(want == GRASS) & bare[cur]], minlength=K)
    def unary(z, x, ease=1.):
        e = np.zeros(K, np.float32)
        for k in range(5):
            m = P4[z, x] == k
            if m.any(): e += onehot[:, m].sum(1) @ B.COST[k]
        e = e/64*7*ease; e[~inland_ok & bool(inner[z, x] and not shore[z, x])] += 400; e += 900*np.isin(st.up & 0xffff, WAYS[name]['pits'])
        if far[z, x]: e += 90*(sandy > .02)
        e += 26*(earth > .06)*(want[z, x] == GRASS)                                             # the same patch of earth again and again looks stamped
        if way[z, x]: e += 120*(1-leaf); e[~bare] += 900; e[(st.cat != B.G).any((1, 2)) & (st.cat != B.S).any((1, 2))] += 300
        return e
    U = {(z, x): unary(z, x) for z, x in zip(zs, xs)}; best = cur.copy()
    def jars(a):
        m = np.zeros((h, wd), bool); q = nh[a[:, :-1], a[:, 1:]] > 24; m[:, :-1] |= q; m[:, 1:] |= q; q = nv[a[:-1], a[1:]] > 24; m[:-1] |= q; m[1:] |= q; return m
    def settle(best, spots, seed, hot, its):
        rng = np.random.default_rng(seed); best = best.copy()
        for it in range(its):
            heat = hot*(1-it/(its*.8))**2 if it < its*.8 else 0
            for z, x in spots:
                if (z+x+it) % 2: continue
                e = U[z, x]+nh[best[z, x-1]]+nh[:, best[z, x+1]]+nv[best[z-1, x]]+nv[:, best[z+1, x]]
                if heat: e = e-heat*rng.gumbel(size=K).astype(np.float32)*.6
                best[z, x] = e.argmin()
        return best
    total = lambda a: sum(U[q][a[q]] for q in U)+nh[a[:, :-1], a[:, 1:]].sum()+nv[a[:-1], a[1:]].sum()
    for q in U: best[q] = U[q].argmin()
    best = min((settle(best, list(U), seed+t, 9, 60) for t in range(2)), key=total)
    for turn in range(7):                                                                        # what still jars is opened wider, with less said about what it must be
        m = binary_dilation(jars(best) & inner, np.ones((3, 3)), iterations=1+turn//3) & land & ~frozen & (inner | shore); m[[0, 1, -1, -2]] = m[:, [0, 1, -1, -2]] = False; spots = [(int(a), int(b)) for a, b in np.argwhere(m)]
        if not spots: break
        for q in spots: U[q] = unary(*q, ease=.45)
        new = settle(best, spots, 50+turn, 11, 70)
        if total(new) < total(best): best = new
    w[0, z0:z1, x0:x1] = st.lo[best]; w[1, z0:z1, x0:x1] = st.up[best]
    left = int((nh[best[:, :-1], best[:, 1:]] > 24)[inner[:, 1:] & inner[:, :-1]].sum()+(nv[best[:-1], best[1:]] > 24)[inner[1:] & inner[:-1]].sum())
    print(name, 'cells solved', len(zs), 'joins that jar', left); return w

def install(name, w, drawn):
    """write a land's rivers, roads, bridges and pools into the game: tiles, metatile rows, collision and words. drawn: q (cell -> quarter ->
    (kind, corner code)), br (bridges), A (tile art), inside (how far inside the water each pixel is). A quarter without a tile keeps the shore's own."""
    import nereth_tiles as T
    from PIL import Image
    met, ts = T.tables(); old = B.load(); x0, z0 = N.BOX[name][:2]; rows, slots, _ = T.free(met, ts); lines = (T.MAP/'collision.txt').read_text().splitlines(); col = [r.split() for r in lines if r.split()]
    zero = next(t for t in met[EMPTY_UP].tolist() if not ts[t+256].any()); have = {(ts[t+256].tobytes(), ''.join(col[(t+256)//16*4+r][(t+256) % 16] for r in range(4))): t for t in range(256)}; n = {}; new = 0
    for k, im in drawn['A'].items():
        f = drawn['inside'][k]; mask = ''.join(''.join('f' if k[0] == 'river' and (f[r*2:r*2+2, c*2:c*2+2] > .3).mean() >= .5 else '0' for c in range(4)) for r in range(4)); key = (im.astype(np.uint8).tobytes(), mask)
        if key not in have:
            assert slots, 'no tile slot left'; t = slots.pop(0); have[key] = t; ts[t+256] = im; new += 1
            for r in range(4): col[(t+256)//16*4+r][(t+256) % 16] = mask[r*4:r*4+4]
        n[k] = have[key]
    look = {tuple(v): i for i, v in list(enumerate(met.tolist()))[::-1]}; met = met.tolist(); added = 0
    for (a, b), tl in drawn['q'].items():
        q = list(met[w[1, z0+a, x0+b] & 0xffff])
        for (i, j), k in tl.items(): q[i*2+j] = n[k]
        if tuple(q) not in look: look[tuple(q)] = len(met); met.append(q); added += 1
        w[1, z0+a, x0+b] = look[tuple(q)]
    for (a, b), d in drawn['br'].items(): w[0, z0+a//2, x0+b//2], w[1, z0+a//2, x0+b//2] = {'across': (0x497, 0xeca), 'down': (0x23d, 0x491)}[d]
    assert len(met) <= 8192
    for k, s in enumerate(('a', 'b', 'lower_c', 'lower_d')):
        f = ROOT/T.ART/f'tiles_{s}.png'; im = Image.open(f); a = ts[k*128:k*128+128].reshape(8, 16, 8, 8).transpose(0, 2, 1, 3).reshape(64, 128); o = Image.fromarray(a.astype(np.uint8), 'P'); o.putpalette(im.getpalette())
        if not np.array_equal(np.array(im), a): o.save(f)
    j = iter(col); (T.MAP/'collision.txt').write_text('\n'.join(' '.join(next(j)) if r.split() else r for r in lines)+'\n')
    (T.MAP/'metatiles.tsv').write_text('top_left:u8\ttop_right:u8\tbottom_left:u8\tbottom_right:u8\n'+''.join('\t'.join('0x%02x' % v for v in r)+'\n' for r in met)); B.save(w, old)
    print(name, 'tiles', new, 'rows', added, 'cells', int((w != old).any(0).sum()))
