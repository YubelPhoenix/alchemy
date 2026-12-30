"""Nereth's chasms were laid cell by cell and stood on the map as boxes and stairs (the author, 30 December 2026: "please examine world placement for new areas and make sure new places we introuduced are polished").
Each keeps its middle and its size, gets an uneven outline, and its corners are round: four corner pieces drawn with the pits' own colours (nereth_tiles.py).   nereth_chasms.py [--install]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, label, binary_opening
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1]/'runner')]
import beaches as B, nereth_tiles as T
from naval_continents import ROOT, ART
INFO = Path(__file__).with_name('nereth_tiles.json'); AROUND = ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1))
def corner(C, down, right):
    """a pit's corner rounded off; down: the pit lies below it (the far wall shows), right: to its right"""
    rng = np.random.default_rng(4); body, rim = C[:5], C[5:9]; f = gaussian_filter(rng.standard_normal((48, 48)), 1.6, mode='wrap'); f = np.argsort(np.argsort(f.ravel())).reshape(48, 48)/2304
    t = np.array(body)[np.digitize(f, [.18, .45, .74, .92])][:16, :16].copy(); Y, X = np.indices((16, 16)); u = Y if down else 15-Y; s = X if right else 15-X
    wob = np.array((0, 1, 0, -1, 0, 0, 1, 0))[(X-Y) % 8]; e = np.floor(14.4-np.hypot(15.5-u, 15.5-s)-.6*np.where(np.minimum(u, s) < 3, 0, wob)).astype(int); t[e < 0] = 0; t[e == 0] = rim[3 if down else 2]
    if down:
        for k, c in ((1, rim[2]), (2, rim[1]), (3, rim[1]), (4, rim[0])): t[(e == k) & ((X+k) % 4 != 0)] = c; t[(e == k) & ((X+k) % 4 == 0)] = rim[max(0, 2-k//2)]
    else: t[e == 1] = rim[0]; t[e == 2] = body[0]
    return t.astype(np.uint8)
def install(info):
    met, ts = T.tables(); w = B.load(); C = info['colours']; words = [set(), set()]; rows = (ROOT/'games/tbs/src/map/world/blocks.tsv').read_text().splitlines(); n = len(rows)//2
    for k, r in enumerate(rows): words[k >= n] |= {int(v, 16) & 0xffff for v in r.split() if all(c in '0123456789abcdefx' for c in v.lower())}
    for l in (0, 1): words[l] |= {int(v) & 0xffff for v in np.unique(w[l])}
    words[1] |= set(info['pits'].values()) | {x for g in info['cracks'] for r in g for x in r if x}; seq = [int(v, 16) for r in (T.MAP/'tileset_anims.tsv').read_text().splitlines()[1:] for v in r.split()]; i = 0; anim = set()
    while i < len(seq):
        if seq[i] >= 0xfd00: i += 1
        elif i+3 < len(seq): anim |= set(range(seq[i+2], seq[i+2]+seq[i+1])); i += 4
        else: break
    up = {t for q in words[1] if q < len(met) for t in met[q].tolist()}; slots = [t for t in range(1, 256) if t not in up and t+256 not in anim]; old = info['pits']; slots += sorted({met[old[k]][q] for k, q in (('28', 0), ('112', 1), ('7', 2), ('193', 3))}-set(slots)); print('free upper slots', len(slots))            # the square corners' own four are not needed any more
    it = iter(slots); used = {}
    text = (T.MAP/'collision.txt').read_text().splitlines(); col = [r.split() for r in text if r.split()]; blank = next(t for t in range(256) if not ts[t+256].any() and t in met[0xc80].tolist())
    def tile(t):
        if not t.any(): return blank
        k = t.tobytes()
        if k not in used:
            used[k] = n = next(it); ts[n+256] = t; g = n+256
            for r in range(4): col[g//16*4+r][g % 16] = ''.join('f' if (t[r*2:r*2+2, c*2:c*2+2] > 0).mean() >= .5 else '0' for c in range(4))
        return used[k]
    made = {}
    for name, d, r in (('NW', 1, 1), ('NE', 1, 0), ('SW', 0, 1), ('SE', 0, 0)): a = corner(C, d, r); made[name] = len(met); q = [tile(a[y:y+8, x:x+8]) if (y//8 == d, x//8 == r) != (True, True) else int(met[info['pits']['255']][y//4+x//8]) for y, x in ((0, 0), (0, 8), (8, 0), (8, 8))]; met = np.concatenate([met, [q]])         # the inner quarter is any pit's own
    for k, s in enumerate(('a', 'b', 'lower_c', 'lower_d')):
        f = ROOT/ART/f'tiles_{s}.png'; im = Image.open(f); a = ts[k*128:k*128+128].reshape(8, 16, 8, 8).transpose(0, 2, 1, 3).reshape(64, 128); o = Image.fromarray(a.astype(np.uint8), 'P'); o.putpalette(im.getpalette())
        if not np.array_equal(np.array(im), a): o.save(f)
    j = 0; out = []
    for r in text:
        if r.split(): out.append(' '.join(col[j])); j += 1
        else: out.append(r)
    (T.MAP/'collision.txt').write_text('\n'.join(out)+'\n'); (T.MAP/'metatiles.tsv').write_text('top_left:u8\ttop_right:u8\tbottom_left:u8\tbottom_right:u8\n'+''.join('\t'.join('0x%02x' % v for v in r)+'\n' for r in met)); info['corners'] = made; INFO.write_text(json.dumps(info)+'\n'); return info
def shapes(w, info):
    """every chasm's new outline, only over its own ground and the bare ground beside it"""
    ids = set(info['pits'].values()) | set(info.get('corners', {}).values()); up = w[1] & 0xffff; pit = np.isin(up, list(ids)); ground = np.zeros_like(pit); of = np.zeros(pit.shape, np.int64); lab, n = label(pit, np.ones((3, 3))); out = np.zeros_like(pit); rng = np.random.default_rng(11)
    for q in range(1, n+1):
        m = lab == q; g = int(np.bincount(w[0][m]).argmax()); bare = ((w[0] & 0xffff) == (g & 0xffff)) & (w[1] == B.EMPTY_UP); z, x = np.nonzero(m); z0, z1, x0, x1 = z.min()-3, z.max()+4, x.min()-3, x.max()+4; s = np.s_[z0:z1, x0:x1]; size = m.sum()
        soft = gaussian_filter(m[s].astype(float), 1.0)+gaussian_filter(rng.standard_normal(m[s].shape), .9)*.42; ok = (m | bare)[s]; soft[~ok] = -9; other = (pit & ~m)[s]; soft[gaussian_filter(other.astype(float), .6) > .02] = -9
        want = soft >= np.sort(soft.ravel())[-size]; want = binary_opening(want, np.ones((2, 2))); l, k = label(want)
        if k > 1: want = l == np.bincount(l.ravel())[1:].argmax()+1
        out[s] |= want; of[s][want] = g; ground |= m; of[m] = g
    return out, ground, of
def place(w, info):
    want, was, of = shapes(w, info); c = info['corners']; w = w.copy(); w[0][was | want] = of[was | want]; w[1][was] = B.EMPTY_UP; P = np.pad(want, 1)
    for z, x in zip(*np.nonzero(want)):
        b = [int(P[z+1+a, x+1+d]) for a, d in AROUND]; N, E, S, W = b[0], b[2], b[4], b[6]; name = {(0, 1, 1, 0): 'NW', (0, 0, 1, 1): 'NE', (1, 1, 0, 0): 'SW', (1, 0, 0, 1): 'SE'}.get((N, E, S, W)); w[1, z, x] = c[name] if name else info['pits'][str(sum(v << i for i, v in enumerate(b)))]
    return w
if __name__ == '__main__':
    info = json.loads(INFO.read_text())
    if 'corners' not in info: info = install(info)
    w = B.load(); old = w.copy(); w = place(w, info); print('cells changed', int((w != old).any(0).sum()))
    if '--install' in sys.argv: B.save(w, old)
    np.save('/tmp/chasms.npy', w)
