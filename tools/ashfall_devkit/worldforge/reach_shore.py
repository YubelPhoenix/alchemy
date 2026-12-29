"""The Drowned Reach's square-cut shores and woods drawn again with bends in them, the way zealandia_shore.py did it. The lines are given here, in cells of the
whole map; the cells along them are chosen from the game's own stacks so that each joins the next. Roads, rivers, bridges and the ground under each place's
picture stay as they are. Usage: reach_shore.py OUT.npy [--install]"""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, gaussian_filter
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'runner')]
import beaches as B, geography as G, nereth_lands as N, nereth_pits as P, zealandia_shore as Z
NAME = 'Drowned Reach'
# where the sea begins; the water lies on the right hand on the way along the line, as seen on the screen
SHORE = [
 ('the bay by the drain', [(142.6, 33.9), (143.6, 34.5), (144.5, 35.3), (145, 36.2), (145.8, 36.8)]),
 ('south of the drain', [(149.6, 40.4), (150.4, 41), (150.7, 42), (151.4, 42.8), (151.6, 43.8), (152.4, 44.5)]),
 ('the Infirmary\'s bay, east', [(172.4, 29.2), (171.8, 30.3), (170.9, 31.4), (171.2, 32.6), (170.5, 33.8), (171.1, 35), (170.6, 36.1)]),
 ('the Infirmary\'s bay, south', [(167.8, 41.4), (167, 42.6), (166.5, 43.8), (165.3, 44.5), (164.2, 45.3), (162.9, 44.8), (161.9, 45.2), (161.2, 44)]),
 ('the notch south of the bay', [(145.2, 45.3), (144.1, 45.9), (143.6, 47), (143, 48), (143, 49.1), (142, 49.7), (141, 49.2), (140.3, 48.1), (140.2, 46.9), (139.4, 45.8)]),
 ('the west coast', [(141.4, 22.2), (141.8, 23.4), (141.1, 24.6), (140.9, 25.9), (140, 27), (139.7, 28.3), (138.5, 29.2), (137.9, 30.4), (136.7, 31.3), (135.8, 32.5), (134.7, 33.3), (134, 34.5)]),
 ('the north-west head', [(141.4, 15.6), (140.1, 16.1), (139.2, 17.1), (138.5, 18), (138.3, 19.2), (137.8, 20.2)]),
 ('the great wood\'s west side', [(175.6, 15.2), (174.4, 15.9), (174.3, 17.1), (173.5, 18.2), (173.9, 19.5), (173.2, 20.7), (173.8, 22), (173.1, 23.3), (173.7, 24.5), (173.3, 25.6)]),
 ('the lake in the wood', [(180.2, 28.7), (181.6, 28.8), (182.6, 29.9), (182.8, 31.3), (181.8, 32.4), (180.4, 32.5), (179, 32), (178.4, 30.8), (178.7, 29.5)]),
 ('the south-east corner', [(203.9, 40.6), (204.7, 39.9), (205.6, 40.3), (206.6, 40.4), (207.6, 39.8), (208.8, 40.1), (209.8, 39.2), (210.1, 38.1)])]
# where a wood was cut off along a straight line: (from, to, how far it may move either way)
WOOD = [((202.6, 20.5), (202.6, 33), 3), ((190, 20), (201, 19.6), 1.2), ((154.6, 36), (154.6, 40), 1.2)]
SQUARES = [(170, 29, 172, 34), (166, 40, 168, 43), (138, 15, 143, 33), (173, 14, 175, 17), (150, 42, 152, 45), (178, 28, 182, 33)]      # a river's dark water in squares out at sea
PATCH = [(138, 21, 142, 25), (165, 34, 171, 41), (134, 17, 139, 22), (203, 38, 207, 43), (178, 27, 183, 33)]
LAST = [(137, 21), (169, 38), (180, 28)]                                                              # single dark cells, plain shallows now
MOUTH = [(150, 43, 153, 46)]
FREE = [(136, 21, 142, 33), (179, 27, 185, 34), (203, 38, 207, 42), (168, 37, 171, 39), (142, 45, 144, 50)]                                  # and in broken pieces along the shore
STILL = [(164.3, 47.2, 2.2), (149.7, 38.6, 2.0), (170, 39, 1.8)]                                    # the Last Quays, the drain, the Infirmary
def main(out, install):
    old = B.load(); w = old.copy(); t = B.TERRAIN = B.ExtendedTerrain(B.ROOT, block_rows=656); x0, z0, x1, z1 = N.BOX[NAME]; h, wd = z1-z0, x1-x0
    st = B.Stacks(t, w); nh, nv = Z.joins(st); cur = st.ix[z0:z1, x0:x1].copy(); K = len(st.lo); up = st.up[cur] & 0xffff
    mine = (up >= 4488) | np.isin(up, (0xeca, 0x491)); zz, xx = np.indices((h, wd)); still = mine.copy()
    for x, z, r in STILL: still |= np.hypot(xx+.5+x0-x, zz+.5+z0-z) < r
    deep = np.isin(P.art_index(st, t), P.DEEP).reshape(K, -1).mean(1)
    river = (deep[cur] > .08) & ~(st.cat[cur] == B.W).all((2, 3)); still |= river | binary_dilation(river, np.ones((3, 3))) & (st.cat[cur] == B.W).any((2, 3)) & (deep[cur] > .08)      # rivers stay
    for a, b, c, d in FREE: still[b-z0:d-z0, a-x0:c-x0] = mine[b-z0:d-z0, a-x0:c-x0]
    dry = ~(st.cat[cur] == B.W).any((2, 3)); flat = st.cat[cur].transpose(0, 2, 1, 3).reshape(h*8, wd*8).copy(); yy, xy = np.indices(flat.shape); py, px = (yy+.5)/8+z0, (xy+.5)/8+x0; act = np.zeros((h, wd), bool)
    wob = np.repeat(np.repeat(G.noise((h*2, wd*2), 3, 9), 4, 0), 4, 1); wob = (wob-wob.mean())/wob.std(); slow = np.repeat(np.repeat(G.noise((h*2, wd*2), 7, 4), 4, 0), 4, 1); slow = (slow-slow.mean())/slow.std()
    for name, line in SHORE:
        q = np.array(line, float); best = np.full(flat.shape, 1e9); side = np.zeros(flat.shape); inside = np.zeros(flat.shape, bool)
        for i, (a, b) in enumerate(zip(q, q[1:])):
            v = b-a; u = ((px-a[0])*v[0]+(py-a[1])*v[1])/(v@v); s = np.clip(u, 0, 1); d = np.hypot(px-a[0]-s*v[0], py-a[1]-s*v[1]); near = d < best; best[near] = d[near]
            side[near] = ((px-a[0])*v[1]-(py-a[1])*v[0])[near]; ends = ((i > 0) | (u >= 0)) & ((i < len(q)-2) | (u <= 1)); inside[near] = ends[near]
        tip = np.minimum(np.hypot(px-q[0, 0], py-q[0, 1]), np.hypot(px-q[-1, 0], py-q[-1, 1]))-.3      # the beach narrows to nothing at both ends
        d = -np.sign(side)*best+.10*wob; near = inside & (best < 2.); land = d < 0; near &= ~np.repeat(np.repeat(still, 8, 0), 8, 1)
        flat[near & land & (flat == B.W)] = B.G; flat[near & ~land] = B.W; flat[near & land & (d > -.8*np.clip(tip/1.4, 0, 1)) & (flat != B.W)] = B.S
        act |= near.reshape(h, 8, wd, 8).any((1, 3))
    for (ax, az), (bx, bz), r in WOOD:
        up_ = ax == bx; a_, p_ = (py, px-ax) if up_ else (px, py-az); lo, hi = (az, bz) if up_ else (ax, bx); fade = np.clip(np.minimum(a_-lo, hi-a_)/1.5, 0, 1)
        band = (a_ > lo) & (a_ < hi) & (np.abs(p_) < r+.6); left = (p_ < slow*r*.55*fade); F = flat == B.F; west_wood = F[band & (p_ < 0)].mean() > F[band & (p_ >= 0)].mean()
        ok = band & np.isin(flat, (B.F, B.G)); flat[ok] = np.where(left == west_wood, B.F, B.G)[ok]; act |= band.reshape(h, 8, wd, 8).any((1, 3)) & dry
    wet = (st.cat[cur] == B.W).all((2, 3))
    for a, b, c, d in SQUARES: q = (wet & (deep[cur] > .2))[b-z0:d-z0, a-x0:c-x0]; act[b-z0:d-z0, a-x0:c-x0] |= q; still[b-z0:d-z0, a-x0:c-x0] &= ~q
    act &= ~still; act[[0, 1, -1, -2]] = act[:, [0, 1, -1, -2]] = False
    soft = np.stack([gaussian_filter((flat == k).astype(np.float32), 1.) for k in range(5)], -1).argmax(-1); T4 = soft.reshape(h, 8, wd, 8).transpose(0, 2, 1, 3).reshape(h, wd, 64)
    best = Z.lines(st, nh, nv, cur, act, T4, weight=12); light = st.art(t).reshape(K, -1, 3).mean(1)[:, 1]; allwet = (st.cat == B.W).all((1, 2)); shallow = np.median(light[best[(allwet[best]) & act]])
    pool = np.nonzero(allwet & (light > shallow*.93) & (deep < .02) & ((st.up & 0xffff) < 4488))[0]; dark = np.zeros_like(act)
    for a, b, c, d in SQUARES+PATCH: dark[b-z0:d-z0, a-x0:c-x0] |= (allwet[best] & (light[best] < shallow*.85))[b-z0:d-z0, a-x0:c-x0]      # what is still dark there takes shallow water
    print('dark', int(dark.sum()), 'shallows to choose from', len(pool))
    for it in range(6):
        for z, x in np.argwhere(dark): best[z, x] = pool[(nh[best[z, x-1], pool]+nh[pool, best[z, x+1]]+nv[best[z-1, x], pool]+nv[pool, best[z+1, x]]+10*(light[pool] < shallow)).argmin()]
    calm = np.zeros_like(act); any_ = np.nonzero(allwet & (deep < .02) & ((st.up & 0xffff) < 4488))[0]
    for a, b, c, d in MOUTH: calm[b-z0:d-z0, a-x0:c-x0] = allwet[best][b-z0:d-z0, a-x0:c-x0]                 # water between two shades joins both
    for it in range(12):
        for z, x in np.argwhere(calm): best[z, x] = any_[(nh[best[z, x-1], any_]+nh[any_, best[z, x+1]]+nv[best[z-1, x], any_]+nv[any_, best[z+1, x]]+60*np.abs(light[any_]-np.mean([light[best[z, x-1]], light[best[z, x+1]], light[best[z-1, x]], light[best[z+1, x]]]))).argmin()]
    a = act | dark | calm
    w[0, z0:z1, x0:x1][a], w[1, z0:z1, x0:x1][a] = st.lo[best[a]], st.up[best[a]]; print('cells', int(a.sum()), 'changed', int((w != old).any(0).sum()))
    for x, z in LAST: w[:, z, x] = 0xe, 0xc80
    w[:, 20, 137] = 0x1a1, 0xc80; w[:, 38, 170] = 0xa92, 0xc80                                   # two shore cells with a dark half
    np.save(out, w)
    if install: B.save(w, old)
if __name__ == '__main__': main(sys.argv[1], '--install' in sys.argv)
