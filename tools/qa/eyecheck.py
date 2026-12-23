"""What a player sees and the rule checks missed (the author's playtest of Nythera, R664). Lists places to look at; it does not judge.
Usage: eyecheck.py [covered] [vanish] [rock] [idle] [--all] [--only NAME]     default: every check, on our own maps only
covered  standing here, a person's body is drawn under something that ends above his feet: it stands behind him and still hides him
vanish   a square one can walk to where a building or tree hides the whole person: it should be part of the building
rock     floor whose picture is solid nearly everywhere else in the game, and solid squares whose picture is floor nearly everywhere else
idle     a battle idle which holds one picture for more than a second and a half between breaths"""
import re, sys, collections
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT/'tools/qa/map_graphics')]
import viewer
ORIGINAL = re.compile(r'Field_Map\d+$|Field_(GondowanPassage|VenusEntrance|EditorExportTrial)$')
def cell(d, l, x, z): lx, lz = d['layers'][l][:2]; return d['cells'][((z+lz//2) & 127)*128+((x+lx//2) & 127)]
class Art:
    """opaque pixels and pictures of a map's squares"""
    def __init__(s, d): s.d = d; s.o = {}; s.p = {}
    def pic(s, l, u):
        k = (s.d['header'][7+l], u)
        if k not in s.p:
            t = np.zeros((16, 16), np.uint8)
            for q, e in enumerate(s.d['mt'][u]): t[q//2*8:q//2*8+8, q % 2*8:q % 2*8+8] = np.array(viewer.tile_pixels(s.d['art'], s.d['header'][7+l]*512+(e & 1023), e)).reshape(8, 8)
            s.p[k] = t
        return s.p[k]
    def at(s, l, x, z): return s.pic(l, cell(s.d, l, x, z)[0] & 4095)
def size(d): return d['header'][2]//2, d['header'][3]//2
def maps(P, ours=True):
    seen = set()
    for r, row in enumerate(P.rows):
        if row[0] in seen or bool(ORIGINAL.match(row[0])) == ours: continue
        try: d = P.load(r)
        except Exception: continue
        seen.add(row[0]); yield row[0], d
def light(d, l):
    """a lamp's glow or a sunbeam: the layer is blended over the picture, so it hides nobody"""
    m = re.search(r'^control\s+(0x[0-9a-f]+)', d['blendText'] or '', re.M); return bool(m and int(m[1], 16) >> 6 & 3 == 1 and int(m[1], 16) >> (3-l) & 1)
def reached(d, name):
    """squares a player can walk to from a door or an exit, by the engine's own rules (collision/sim.py)"""
    sys.path[:0] = [str(ROOT/'tools/qa/collision')] if str(ROOT/'tools/qa/collision') not in sys.path else []
    import core, sim
    W, H = size(d); return sim.reach(core.Map(str(ROOT), name), [(x, z) for z in range(H) for x in range(W) if 0 < cell(d, 0, x, z)[1] < 100], strict=False)[0]
def lit(d):
    """a room under a lamp's or window's light: that layer is see-through, also where the scene and not the map sets it so"""
    return tuple(d['header'][4:7]) == (3, 1, 2)
def silhouette(): return np.array(Image.open(ROOT/'games/tbs/src/graphics/sprite/spr_000.png'))[:32] > 0
def covered(d, S, ok, least=70, whole=False):
    """squares where at least `least` of a person's pixels are hidden by drawing which stops above his feet"""
    glow = {l: light(d, l) or lit(d) for l in (1, 2)}
    W, H = size(d); a = Art(d); out = []; body = int(S.sum()); pr = d['header'][4:7]
    for z in range(H):
        for x in range(W):
            w, b, sh = cell(d, 0, x, z)
            if b == 255 or (x, z) not in ok: continue
            h = d['shapes'][sh][1] if sh < len(d['shapes']) else 0; own = w >> 14 or 2; front = [l for l in (1, 2) if pr[l] < own and not glow[l]]
            if not front: continue
            top = z*2-h; m = np.zeros((80, 48), bool)                      # five rows by three columns round him, on the screen
            if top % 2: continue
            top //= 2
            for l in front:
                for j in range(5):
                    for k in range(3):
                        X, Z = x-1+k, top-3+j
                        if 0 <= X < W and 0 <= Z < H: m[j*16:j*16+16, k*16:k*16+16] |= a.at(l, X, Z) > 0
            feet = 48+12; s = np.zeros_like(m); s[feet-30:feet+2, 8:40] = S; hid = s & m
            if hid.sum() < least: continue
            if whole:
                if hid.sum() >= .9*body: out.append((x, z, int(hid.sum())*100//body))
                continue
            stands = m[feet-1:feet+3].any(0)                                # what reaches his feet line stands level with him or nearer
            bad = int((hid & ~stands[None]).sum())
            if bad >= least and bad > hid.sum()*.6: out.append((x, z, bad*100//body))
    return out
def floor_votes(P):
    v = collections.defaultdict(lambda: [0, 0])
    for _, d in maps(P, ours=False):
        W, H = size(d); a = Art(d)
        for z in range(H):
            for x in range(W):
                k = picture(d, a, x, z)
                if k: v[k][cell(d, 0, x, z)[1] == 255] += 1
    return v
def picture(d, a, x, z):
    sh = cell(d, 0, x, z)[2]; h = d['shapes'][sh][1] if sh < len(d['shapes']) else 0; t = z-h//2
    if h % 2 or t < 0: return None
    p = a.at(0, x, t); u = a.at(1, x, t)
    if u.any(): p = np.where(u > 0, u, p)
    return p.tobytes() if len(np.unique(p)) > 3 else None
def rock(P, d, votes, ok):
    W, H = size(d); a = Art(d); stand, shut = [], []; own = collections.defaultdict(lambda: [0, 0]); K = {}
    for z in range(H):
        for x in range(W):
            k = picture(d, a, x, z)
            if k: K[x, z] = k; own[k][cell(d, 0, x, z)[1] == 255] += 1
    for (x, z), k in K.items():
        wall = cell(d, 0, x, z)[1] == 255; f, s = votes[k][0]+own[k][0]-(not wall), votes[k][1]+own[k][1]-wall
        if not wall and (x, z) in ok and s >= 4 and s > 9*f: stand.append((x, z))
        if wall and f >= 6 and f > 9*s and any(0 <= x+i < W and 0 <= z+j < H and cell(d, 0, x+i, z+j)[1] == 0 and cell(d, 0, x+i, z+j)[2] == cell(d, 0, x, z)[2] and (x+i, z+j) in ok for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))): shut.append((x, z))
    return stand, shut
def idles(longest=90):
    out = []
    for f in sorted((ROOT/'games/tbs/src/graphics/sprite').glob('spr_*.tsv'), key=lambda p: p.stem):
        for i, l in enumerate(f.read_text().splitlines()[:2]):
            n = [(int(a), int(b)) for a, b in re.findall(r'frame (\d+) (\d+)', l)]
            if l.endswith('loop') and len({a for a, _ in n}) > 1 and max(b for _, b in n) > longest: out.append((f.stem, i, max(b for _, b in n)))
    return out
def main():
    w = [a for a in sys.argv[1:] if a in ('covered', 'vanish', 'rock', 'idle')] or ['covered', 'vanish', 'rock', 'idle']; only = sys.argv[sys.argv.index('--only')+1] if '--only' in sys.argv else ''
    P = viewer.Project(str(ROOT)); S = silhouette(); votes = floor_votes(P) if 'rock' in w else None
    for name, d in maps(P, ours='--all' not in sys.argv):
        if only not in name: continue
        ok = reached(d, name) if w != ['idle'] else ()
        if 'vanish' in w:
            c = covered(d, S, ok, whole=True)
            if c: print('vanish  %-34s %d: %s' % (name, len(c), ' '.join('%d,%d' % q[:2] for q in c)))
        if 'covered' in w:
            c = covered(d, S, ok)
            if c: print('covered %-34s %d: %s' % (name, len(c), ' '.join('%d,%d(%d%%)' % q for q in c[:14])))
        if 'rock' in w:
            a, b = rock(P, d, votes, ok)
            if a: print('on rock %-34s %d: %s' % (name, len(a), ' '.join('%d,%d' % q for q in a[:16])))
            if b: print('shut    %-34s %d: %s' % (name, len(b), ' '.join('%d,%d' % q for q in b[:16])))
    if 'idle' in w:
        for q in idles(): print('idle    %s animation %d holds %d frames' % q)
if __name__ == '__main__': main()
