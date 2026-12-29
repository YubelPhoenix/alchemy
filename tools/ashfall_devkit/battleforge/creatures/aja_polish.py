"""Aja, polished (the author, 29 December 2026: "aja in general looks cheap compared to other characters. She needs polishing not constant redraws").
Her poses and shapes stay dot for dot. Her sheet had 15 colours, with one olive for hair, belt and trim alike; here her hair gets the warm ramp of the original
art, her steel its lavender, her edges one dark line, and dots that belong to nothing go.   aja_polish.py IN.png OUT.png"""
import sys, numpy as np
from PIL import Image
im = Image.open(sys.argv[1]); A = np.asarray(im).copy(); P = np.array(im.getpalette()[:768]).reshape(-1, 3).astype(float)
def near(*c): return 1 + int(np.argmin(((P[1:224] - np.array(c)) ** 2 * (.3, .59, .11)).sum(1)))
HAIR = [near(*c) for c in ((112, 56, 0), (112, 56, 0), (184, 112, 48), (224, 168, 56), (248, 208, 88), (248, 240, 160))]
STEEL = [near(*c) for c in ((16, 16, 24), (40, 40, 56), (72, 72, 96), (112, 112, 144), (152, 152, 184), (200, 200, 224), (248, 248, 248))]
SKIN = [near(136, 72, 64), 88, 131, 138]
LAVENDER = 1 + int(np.argmin(np.abs(P[1:224] - np.array((192, 192, 232))).sum(1)))                      # the light on her steel, as in the original art
TRIM = [near(*c) for c in ((56, 24, 32), (120, 56, 48), (192, 136, 64), (240, 200, 104))]
GOLD = {51, 59, 94, 138}; GREY = {14, 15, 87, 217, 218, 220, 222, 223}; RED = {45, 88, 131}
def shift(m, dy, dx):
    o = np.zeros_like(m); h, w = m.shape; o[max(0, dy):h+min(0, dy), max(0, dx):w+min(0, dx)] = m[max(0, -dy):h+min(0, -dy), max(0, -dx):w+min(0, -dx)]; return o
N8 = [(y, x) for y in (-1, 0, 1) for x in (-1, 0, 1) if y or x]
def count(m): return sum(shift(m.astype(int), *d) for d in N8)
def pieces(m):
    seen = np.zeros_like(m, int); n = 0
    for y, x in zip(*np.nonzero(m)):
        if seen[y, x]: continue
        n += 1; st = [(y, x)]; seen[y, x] = n
        while st:
            a, b = st.pop()
            for dy, dx in N8:
                q = (a+dy, b+dx)
                if 0 <= q[0] < 64 and 0 <= q[1] < 64 and m[q] and not seen[q]: seen[q] = n; st.append(q)
    return seen, n
def polish(f):
    body = f > 0
    if body.sum() < 40: return f
    gold = np.isin(f, list(GOLD)); g, n = pieces(gold); hair = np.zeros_like(body)
    for i in range(1, n+1):                                                    # hair is a large fall of gold; belt and trim are thin
        m = g == i; core = m & (count(m) >= 6)
        if core.sum() >= 5:
            for _ in range(2): core |= m & (count(core) >= 1)
            hair |= core
    lum = P[f] @ np.array((.3, .59, .11)); o = f.copy()
    own = count(hair); mass = count(body)
    for y, x in zip(*np.nonzero(body)):
        v = int(f[y, x]); l = lum[y, x]; edge = any(not (0 <= y+a < 64 and 0 <= x+b < 64) or not body[y+a, x+b] for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)))
        if hair[y, x]:
            k = {51: 1, 94: 2, 59: 3, 138: 5}[v]
            if v == 138 and not (hair[y-1, x] and hair[min(63, y+1), x]): k = 4
            o[y, x] = HAIR[max(0, min(k, 1) if edge and v in (51, 94) else k)]
        elif v == 86: continue                                                # her eyes and the ribbon
        elif v in RED:
            skin = np.isin(f[max(0, y-1):y+2, max(0, x-1):x+2], (131, 138)).sum() >= 3
            o[y, x] = (HAIR[0] if own[y, x] >= 3 else TRIM[0]) if v == 45 else SKIN[1 if v == 88 else 2] if skin else TRIM[1] if v == 88 else SKIN[2]
        elif v in GOLD:
            o[y, x] = {51: TRIM[1], 94: TRIM[2], 59: TRIM[3], 138: SKIN[3]}[v]
        elif v == 223 and y < 36 and mass[y, x] >= 6: o[y, x] = LAVENDER
        else: o[y, x] = {217: STEEL[0], 218: STEEL[1], 220: 219 if edge else 220, 87: 220 if edge else 87, 222: 87 if edge else 222, 14: 14, 223: 223, 15: 15}[v]
    # a dot of the body whose neighbours are all something else takes the commonest of them
    L = P[o] @ np.array((.3, .59, .11))
    for y in range(20, 63):
        for x in range(1, 63):
            if not o[y, x] or hair[y, x] or v == 86: continue
            q = [int(o[y+a, x+b]) for a, b in N8 if o[y+a, x+b]]
            if len(q) == 8 and int(o[y, x]) not in q and f[y, x] != 86: o[y, x] = max(set(q), key=q.count)
    return o
for k in range(A.shape[0] // 64): A[k*64:k*64+64] = polish(A[k*64:k*64+64])
o = Image.fromarray(A, 'P'); o.putpalette(im.getpalette()); o.save(sys.argv[2]); print(P[LAVENDER], len(np.unique(A)) - 1, 'colours', [tuple(int(t) for t in P[i]) for i in HAIR+STEEL+SKIN+TRIM])
