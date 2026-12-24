"""Nereth's own world-map art, in tile slots and metatile rows nothing on either world map names: rimmed pits (chasm, void or lava,
by the land's light) and the lava fissures of the erupting Elemental Star room (map 0x11), at world-map size.
`install()` writes the art; `place(words, old)` lays it over finished land words."""
import json, re, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_opening, distance_transform_edt, gaussian_filter
import beaches as B, nereth_design as D, nereth_lands as N
from naval_continents import ROOT, ART
MAP = ROOT/'games/tbs/src/map/default'; BLOCKED = 15

def tables():
    met = np.array([[int(v, 16) for v in r.split()] for r in (MAP/'metatiles.tsv').read_text().splitlines()[1:]])
    im = [np.array(Image.open(ROOT/ART/f'tiles_{s}.png')) for s in ('a', 'b', 'lower_c', 'lower_d')]; ts = np.concatenate([i.reshape(8, 8, 16, 8).transpose(0, 2, 1, 3).reshape(-1, 8, 8) for i in im]).copy()
    return met, ts
def free(met, ts):
    """metatile rows no word names, upper tile slots no named row uses and no animation writes, colours no tile uses"""
    words = [set(), set()]; rows = (ROOT/'games/tbs/src/map/world/blocks.tsv').read_text().splitlines(); n = len(rows)//2
    for k, r in enumerate(rows):
        for v in r.split():
            try: words[k >= n].add(int(v, 16) & 0xffff)
            except ValueError: pass
    low = B.load()
    try: low = np.stack([low, np.load('/home/claude/old.npy'), np.load('/home/claude/final.npy')], 1).reshape(2, -1)
    except OSError: low = low.reshape(2, -1)
    for l in (0, 1): words[l] |= {int(v) & 0xffff for v in np.unique(low[l])}
    every = words[0] | words[1]; mfree = [i for i in range(len(met)) if i not in every]; used = set(met[sorted(i for i in every if i < len(met))].ravel().tolist())
    seq = [int(v, 16) for r in (MAP/'tileset_anims.tsv').read_text().splitlines()[1:] for v in r.split()]; i = 0; anim = set()
    while i < len(seq):
        if seq[i] >= 0xfd00: i += 1
        elif i+3 < len(seq): anim |= set(range(seq[i+2], seq[i+2]+seq[i+1])); i += 4
        else: break
    up = {t for w in words[1] if w < len(met) for t in met[w].tolist()}
    slots = [t for t in range(1, 256) if t not in up and t+256 not in anim]; colours = [c for c in range(1, 224) if not (ts == c).any()]
    return mfree, slots, colours

def art(C):
    """17 pit quarters; C: 5 body colours dark to bright, 4 rim colours dark to light"""
    rng = np.random.default_rng(4); body, rim = C[:5], C[5:9]; yy, xx = np.indices((48, 48)); f = gaussian_filter(rng.standard_normal((48, 48)), 1.6, mode='wrap'); f = np.argsort(np.argsort(f.ravel())).reshape(48, 48)/2304
    lava = np.array(body)[np.digitize(f, [.18, .45, .74, .92])]; wob = [int(round(v)) for v in (0, 1, 0, 0, 1, 1, 0, -1)]; T = {}
    def quarter(q, v, h, d):
        """q: 0 TL 1 TR 2 BL 3 BR; v, h, d: is the pit there above/below, beside, diagonally"""
        top, left = q < 2, q % 2 == 0; t = lava[8*(q//2):8*(q//2)+8, 8*(q % 2):8*(q % 2)+8].copy(); Y, X = np.indices((8, 8)); u = Y if top else 7-Y; s = X if left else 7-X
        wv = np.array(wob)[X]; ws = np.array(wob)[Y]; a = np.full((8, 8), 99) if v else u-2-wv; b = np.full((8, 8), 99) if h else s-2-ws; e = np.minimum(a, b)
        if not v and not h: e = np.minimum(e, np.floor(np.hypot(np.maximum(6-u, 0), np.maximum(6-s, 0))*-1+4.4).astype(int))
        if v and h and not d: e = np.floor(np.hypot(u, s)-2.6).astype(int)
        t[e < 0] = 0; t[e == 0] = rim[3 if top else 2]
        if top and not v:                                                                       # the far wall shows: lit lip, then rock going down
            for k, c in ((1, rim[2]), (2, rim[1]), (3, rim[1]), (4, rim[0])): t[(e == k) & ((X+k) % 4 != 0)] = c; t[(e == k) & ((X+k) % 4 == 0)] = rim[max(0, 2-k//2)]
        else: t[e == 1] = rim[0]; t[(e == 2)] = body[0]
        return t
    for q in range(4):
        for i, (v, h, d) in enumerate(((1, 1, 1), (1, 1, 0), (1, 0, 0), (0, 1, 0), (0, 0, 0))): T[q, i] = quarter(q, v, h, d)
    return T
def fissures(C):
    """two cracks of the eruption room, halved, red to lava colours, blue rock to rim colours"""
    import viewer
    P = viewer.Project(str(ROOT)); im, _ = P.render(0x11); im = im.convert('RGB'); out = []
    for box in ((271, 272, 319, 320), (692, 283, 748, 331)):
        a = im.crop(box); a = a.resize((24, 24), Image.LANCZOS); a = np.array(a).astype(int); r, b = a[..., 0], a[..., 2]; t = np.zeros(r.shape, int); hot = r > b+30
        t[hot] = np.array(C[:5])[np.clip((r[hot]-40)//45, 0, 4)]; cold = ~hot & (a.sum(-1) > 78); t[cold] = np.array(C[5:9])[np.clip((a.sum(-1)[cold]-78)//110, 0, 3)]
        p = np.zeros((32, 32), int); p[:min(p.shape[0], t.shape[0]), :min(32, t.shape[1])] = t[:p.shape[0], :32]; out.append(p)
    return out

def install():
    sys.path.insert(0, str(ROOT/'tools/qa/map_graphics')); met, ts = tables(); mfree, slots, colours = free(met, ts); first = len(met); met = np.concatenate([met, np.zeros((96, 4), int)]); mfree = list(range(first, first+96))      # the table is unpacked into 32 KB (8,192 rows)
    print('free: rows', len(mfree), 'upper slots', len(slots), 'colours', len(colours)); C = colours[:9]
    if len(C) < 9: raise SystemExit('not enough unused colours: '+str(colours))
    col = [list(r.split()) for r in (MAP/'collision.txt').read_text().splitlines()]; gap = [i for i, r in enumerate(col) if not r]; col = [r for r in col if r]; rows = {}; it = iter(slots); mt = iter(mfree); used = {}
    def tile(t, solid):
        k = t.tobytes()+bytes([solid])
        if k in used: return used[k]
        n = next(it); used[k] = n; ts[n+256] = t; g = n+256
        for r in range(4): col[g//16*4+r][g % 16] = ''.join('f' if solid and (t[r*2:r*2+2, c*2:c*2+2] > 0).mean() >= .5 else '0' for c in range(4))
        return n
    Q = {k: tile(v.astype(np.uint8), True) for k, v in art(C).items()}; zero = next((t for t in range(256) if not ts[t+256].any() and t in met[0xc80].tolist()), int(met[0xc80][0])); pits = {}
    for m in range(256):                                                                        # neighbours N NE E SE S SW W NW
        b = [m >> i & 1 for i in range(8)]; q = []
        for v, h, d in ((0, 6, 7), (0, 2, 1), (4, 6, 5), (4, 2, 3)): q.append((0 if b[d] else 1) if b[v] and b[h] else 2 if b[v] else 3 if b[h] else 4)
        key = tuple(q)
        if key not in pits: n = next(mt); met[n] = [Q[j, key[j]] for j in range(4)]; pits[key] = n
        rows[m] = pits[key]
    cracks = []
    for p in fissures(C):
        grid = []
        for y in range(0, p.shape[0], 16):
            r = []
            for x in range(0, 32, 16):
                c = p[y:y+16, x:x+16].astype(np.uint8)
                if not c.any(): r.append(None); continue
                n = next(mt); met[n] = [tile(c[a:a+8, d:d+8], False) if c[a:a+8, d:d+8].any() else zero for a, d in ((0, 0), (0, 8), (8, 0), (8, 8))]; r.append(n)
            grid.append(r)
        cracks.append(grid)
    for k, s in enumerate(('a', 'b', 'lower_c', 'lower_d')):
        f = ROOT/ART/f'tiles_{s}.png'; im = Image.open(f); a = ts[k*128:k*128+128].reshape(8, 16, 8, 8).transpose(0, 2, 1, 3).reshape(64, 128); o = Image.fromarray(a.astype(np.uint8), 'P'); o.putpalette(im.getpalette())
        if not np.array_equal(np.array(im), a): o.save(f)
    last = max([v for v in pits.values()]+[x for g in cracks for r in g for x in r if x is not None])+1; met = met[:last]
    text = (MAP/'collision.txt').read_text().splitlines(); out = []; j = 0
    for r in text:
        if r.split(): out.append(' '.join(col[j])); j += 1
        else: out.append(r)
    (MAP/'collision.txt').write_text('\n'.join(out)+'\n'); (MAP/'metatiles.tsv').write_text('top_left:u8\ttop_right:u8\tbottom_left:u8\tbottom_right:u8\n'+''.join('\t'.join('0x%02x' % v for v in r)+'\n' for r in met))
    info = dict(colours=C, pits={str(k): int(v) for k, v in rows.items()}, cracks=cracks); (Path(__file__).with_name('nereth_tiles.json')).write_text(json.dumps(info)+'\n'); print('tiles', len(used), 'rows', len(pits)+sum(x is not None for g in cracks for r in g for x in r), 'colours', C); return info

def place(w, old, info):
    ground = None; t = B.TERRAIN; from native import cell_collision
    v = B.load_text; words, n = np.unique(w[0, 100:150, 90:135][w[1, 100:150, 90:135] == B.EMPTY_UP], return_counts=True)
    for g in words[n.argsort()[::-1]]:
        c = cell_collision(t, np.array([[g]]), np.array([[B.EMPTY_UP]]))
        if np.isin(c, (7, 8, 10, 11)).all(): ground = int(g); break
    for name in ('Hollow Lands', 'Namaris', 'Obsidian Expanse'):
        x0, z0, x1, z1 = N.BOX[name]; cls, land, _, k = N.design(name, old); sites = N.PLAN[name]['sites']; road = np.isin(cls, (N.PATH, N.BRIDGE)); h, wd = k.shape; zz, xx = np.indices(k.shape)
        pit = (k == D.PIT) & land & ~binary_dilation(~land, iterations=1) & ~binary_dilation(road, np.ones((3, 3)))
        pit = binary_opening(pit, np.ones((2, 2)))
        for z, x in sites: pit &= np.hypot(zz-z, xx-x) > 3.6
        for X, Z in N.FIXED: pit &= np.hypot(zz-(Z//32-z0), xx-((X-5120)//32-x0)) > 5
        P = np.pad(pit, 1)
        for z, x in zip(*np.nonzero(pit)):
            m = sum(int(P[z+1+a, x+1+b]) << i for i, (a, b) in enumerate(((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)))); w[0, z0+z, x0+x] = ground; w[1, z0+z, x0+x] = info['pits'][str(m)]
        n = 0
        if name == 'Obsidian Expanse':
            rng = np.random.default_rng(9); busy = binary_dilation(pit) | road | ~land | binary_dilation(~land, iterations=2); upper = w[1, z0:z1, x0:x1] != B.EMPTY_UP
            col = cell_collision(t, w[0, z0:z1, x0:x1], w[1, z0:z1, x0:x1]); open_ = np.isin(col, (7, 8, 10, 11)).all((2, 3)) & ~upper & ~busy
            for z, x in sites: open_ &= np.hypot(zz-z, xx-x) > 2.4
            spots = np.argwhere(open_); rng.shuffle(spots); done = []
            for z, x in spots:
                if n >= 46: break
                g = info['cracks'][n % len(info['cracks'])]; H = len(g)
                if z+H > h or x+2 > wd or not open_[z:z+H, x:x+2].all() or any(abs(z-a)+abs(x-b) < 6 for a, b in done): continue
                for a in range(H):
                    for b in range(2):
                        if g[a][b] is not None: w[1, z0+z+a, x0+x+b] = g[a][b]
                open_[z:z+H, x:x+2] = False; done.append((z, x)); n += 1
        print(name, 'pit cells', int(pit.sum()), 'fissures', n)
    return w
if __name__ == '__main__':
    if sys.argv[1] == 'install': install()
    else:
        from naval_extended_world import ExtendedTerrain
        B.TERRAIN = ExtendedTerrain(B.ROOT, block_rows=656); np.save(sys.argv[3], place(np.load(sys.argv[2]), np.load(sys.argv[4]), json.loads(Path(__file__).with_name('nereth_tiles.json').read_text())))
