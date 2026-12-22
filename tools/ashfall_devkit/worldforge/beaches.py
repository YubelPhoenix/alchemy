"""Turn a stretch of Nereth's coast into a real sand beach, from native cell stacks only.
Each beach is a window of cells with a waterline: grass, then `depth` px of sand, then sea. Cells outside the beach band keep their
words; inside it, stacks are chosen by how well their collision matches and by whether each join is one the game's own maps use.
Usage: beaches.py --plan plan.json [--install]     plan: [{name, side, x0, z0, x1, z1, line: [[x, z], ...], depth}] in cells"""
import argparse, json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/worldforge'), str(ROOT/'tools/ashfall_devkit/runner')]
from naval_extended_world import ExtendedTerrain
from coast import NativeModel, EMPTY_UP
TABLE = ROOT/'games/tbs/src/map/lower_world/blocks.tsv'

def load_text(path):
    global TABLE; keep = TABLE; TABLE = Path(path); w = load(); TABLE = keep; return w
W, S, G, F, M = range(5)
#        got: W   S   G   F   M          wanted
COST = np.array([[0, 5, 9, 12, 9], [5, 0, 3, 12, 14], [9, 3, 0, 2, 12], [12, 12, 2, 0, 6], [9, 14, 12, 6, 0]], np.float32)

def load():
    rows = [r.split() for r in TABLE.read_text().splitlines()]; w = np.empty((2, 224, 288), np.int64)
    for b in range(2):
        for y in range(14):
            for x in range(18):
                r, c = divmod(b*252+y*18+x, 32); w[b, y*16:y*16+16, x*16:x*16+16] = [[int(v, 16) for v in q[c*16:c*16+16]] for q in rows[r*16:r*16+16]]
    return w

def save(w, old):
    text = TABLE.read_text(); rows = [r.split() for r in text.splitlines()]
    for b, z, x in zip(*np.nonzero(w != old)):
        r, c = divmod(b*252+(z//16)*18+x//16, 32); q = rows[r*16+z % 16]; k = c*16+x % 16; q[k] = format(int(w[b, z, x]), '0%dx' % len(q[k])) if q[k].startswith('0') and len(q[k]) > 1 else format(int(w[b, z, x]), 'x')
    sep = '\t' if '\t' in text.splitlines()[0] else ' '
    TABLE.write_text('\n'.join(sep.join(r) for r in rows) + ('\n' if text.endswith('\n') else ''))

def cats(v): return np.select([np.isin(v, (1, 2, 3, 4, 6)), v == 5, v == 9, np.isin(v, (13, 14, 15))], [W, S, F, M], G)

TERRAIN = None
def cats_cell(w):
    """1 where a cell holds dry land, 0 where it is all water"""
    from native import cell_collision
    return (~np.isin(cell_collision(TERRAIN or ExtendedTerrain(ROOT, block_rows=656), w[0], w[1]), (1, 2, 3, 4, 6))).any((-1, -2)).astype(int)

class Stacks(NativeModel):
    """The surface map's stacks and joins, plus those Nereth already uses"""
    def __init__(self, t, w):
        super().__init__(t, 1); key = w[0] << 20 | w[1]; have = {(int(a) << 20 | int(b)): i for i, (a, b) in enumerate(zip(self.lo, self.up))}
        new = [int(k) for k in np.unique(key) if int(k) not in have]; n = len(self.lo)
        self.lo = np.concatenate([self.lo, np.array([k >> 20 for k in new], np.int64)]); self.up = np.concatenate([self.up, np.array([k & 0xfffff for k in new], np.int64)])
        have.update({k: n+i for i, k in enumerate(new)}); K = len(self.lo); h, v = np.zeros((K, K), bool), np.zeros((K, K), bool); h[:n, :n], v[:n, :n] = self.h, self.v
        self.ix = np.vectorize(lambda k: have[int(k)])(key); h[self.ix[:, :-1], self.ix[:, 1:]] = True; v[self.ix[:-1], self.ix[1:]] = True; self.h, self.v = h, v
        lb, ub = self.collision_banks(t); u, l = ub[self.up & 0xffff], lb[self.lo & 0xffff]; self.cat = cats(np.where(u, u, np.where(l, l, 7)))
        rgb = self.art(t); self.edge = {s: rgb[sl].reshape(K, -1).astype(np.float32) for s, sl in (('l', np.s_[:, :, :2]), ('r', np.s_[:, :, -2:]), ('t', np.s_[:, :2, :]), ('b', np.s_[:, -2:, :]))}

def solve(st, p, tries=8):
    x0, z0, x1, z1 = p['x0'], p['z0'], p['x1'], p['z1']; h, w = z1-z0, x1-x0; cur0 = st.ix[z0:z1, x0:x1]
    now = st.cat[cur0].transpose(0, 2, 1, 3).reshape(h*8, w*8); want = now.copy(); band = np.zeros_like(now, bool)
    ln = np.array(p['line'], float); dep = p['depth']/4; along = 0 if p['side'] in 'NS' else 1; sg = 1 if p['side'] in 'SE' else -1
    A = (np.arange((w if along == 0 else h)*8)+.5)/8 + (x0 if along == 0 else z0); pos = np.interp(A, ln[:, along], ln[:, 1-along], left=np.nan, right=np.nan)
    B = (np.arange((h if along == 0 else w)*8)+.5)/8 + (z0 if along == 0 else x0)
    for i, q in enumerate(pos):
        if np.isnan(q): continue
        d = (B-q)*8*sg; t = min(1, min(i-np.nonzero(~np.isnan(pos))[0][0], np.nonzero(~np.isnan(pos))[0][-1]-i)/8 + .35)       # d: 4 px samples past the waterline
        col = np.where(d >= 0, W, np.where(d >= -dep*t, S, -1)); near = (d > -dep*t-3) & (d < 10)
        view = (want[:, i], band[:, i]) if along == 0 else (want[i], band[i])
        keep = col == -1; old = view[0].copy(); land = np.where(old == W, G, np.where(old == M, G, old)); view[0][:] = np.where(near, np.where(keep, land, col), old); view[1][:] |= near
    tgt = want.reshape(h, 8, w, 8).transpose(0, 2, 1, 3).reshape(h*w, 64); onehot = np.eye(5, dtype=np.float32)[st.cat].reshape(len(st.lo), 64, 5)
    U = np.zeros((h*w, len(st.lo)), np.float32)
    for c in range(5): U += (tgt == c).astype(np.float32) @ (onehot @ COST[c]).T
    U = U.reshape(h, w, -1); act = band.reshape(h, 8, w, 8).any((1, 3)); wide = act.copy()                 # one more cell along the shore, where sand meets cliff
    if along == 0: wide[:, 1:] |= act[:, :-1]; wide[:, :-1] |= act[:, 1:]
    else: wide[1:] |= act[:-1]; wide[:-1] |= act[1:]
    tall = (now == M).reshape(h, 8, w, 8).mean((1, 3)) > .6; tree = (now == F).reshape(h, 8, w, 8).mean((1, 3)) > .3
    act = wide & ~tall & ~tree; act[[0, -1]] = False; act[:, [0, -1]] = False
    U[~act] = 1e6; iz, ixx = np.nonzero(~act); U[iz, ixx, cur0[iz, ixx]] = 0
    U[st_dec(st)[None, None] & act[..., None]] += 40
    nh, nv = st.join_costs(90.); m = min(420, U.shape[-1]); cand = np.argpartition(U, m-1, -1)[..., :m]; cu0 = np.take_along_axis(U, cand, -1); best = None
    pad0 = st.ix[z0-1:z1+1, x0-1:x1+1]
    def line(costs, ids, a, b, pair):
        acc = costs[0]+pair[a, ids[0]]; back = []
        for i in range(1, len(ids)): s = acc[:, None]+pair[ids[i-1][:, None], ids[i][None]]; back.append(s.argmin(0)); acc = s.min(0)+costs[i]
        acc = acc+pair[ids[-1], b]; j = int(acc.argmin()); o = [ids[-1][j]]
        for i in range(len(ids)-2, -1, -1): j = back[i][j]; o.append(ids[i][j])
        return np.array(o[::-1])
    for seed in range(tries):
        cu = cu0+np.random.default_rng(seed).random(cu0.shape, np.float32)*(6 if seed else .1); c = np.take_along_axis(cand, cu.argmin(-1)[..., None], -1)[..., 0]
        for it in range(12):
            use = cu if it < 5 else cu0; o = c.copy(); P = pad0.copy(); P[1:-1, 1:-1] = c
            for z in range(h): c[z] = line(use[z]+nv[P[z, 1:-1][:, None], cand[z]]+nv[cand[z], P[z+2, 1:-1][:, None]], cand[z], P[z+1, 0], P[z+1, -1], nh); P[z+1, 1:-1] = c[z]
            for x in range(w): c[:, x] = line(use[:, x]+nh[P[1:-1, x][:, None], cand[:, x]]+nh[cand[:, x], P[1:-1, x+2][:, None]], cand[:, x], P[0, x+1], P[-1, x+1], nv); P[1:-1, x+1] = c[:, x]
            if it > 5 and (o == c).all(): break
        P = pad0.copy(); P[1:-1, 1:-1] = c; J = np.stack([np.pad(nh[P[1:-1, :-1], P[1:-1, 1:]], 0).sum(), nv[P[:-1, 1:-1], P[1:, 1:-1]].sum()]).sum()
        new = int((nh[P[1:-1, :-1], P[1:-1, 1:]] > 0).sum()+(nv[P[:-1, 1:-1], P[1:, 1:-1]] > 0).sum()); e = float(np.take_along_axis(U, c[..., None], -1).sum()+J)
        if best is None or e < best[0]: best = (e, new, c.copy())
    return best

def st_dec(st):
    """stacks with something standing on their upper layer: not wanted on a new beach"""
    return (st.up != EMPTY_UP) & (st.cat != M).all((1, 2)) & (st.cat != S).all((1, 2))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--plan', required=True); ap.add_argument('--install', action='store_true'); ap.add_argument('--out'); a = ap.parse_args()
    w = load(); old = w.copy(); t = ExtendedTerrain(ROOT, block_rows=656); st = Stacks(t, w)
    for p in json.loads(Path(a.plan).read_text()):
        e, new, c = solve(st, p); w[0, p['z0']:p['z1'], p['x0']:p['x1']], w[1, p['z0']:p['z1'], p['x0']:p['x1']] = st.lo[c], st.up[c]; st.ix[p['z0']:p['z1'], p['x0']:p['x1']] = c
        print(f"{p['name']}: energy {e:.0f}, joins never seen in the game's maps {new}")
    if a.out: np.save(a.out, w)
    if a.install: save(w, old)
if __name__ == '__main__': main()
