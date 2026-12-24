#!/usr/bin/env python3
"""The Weigher's Axe in Garet's hand (sprite 598) and Isaac's (599): `weigher.py MODEL.dae TEXTURE.png`, the author's axe model made into a hooked blade against a brass weight (own.py)."""
from own import *
def steady(ps):
    """one grip while he only breathes"""
    ps = [list(p) for p in ps]
    for g in ((0, 2, 4), (1, 3, 5)):
        m = np.median([ps[i] for i in g], 0)
        for i in g: d = np.array(ps[i][:2])-m[:2]; ps[i] = list(m); ps[i][0] += np.clip(d[0], -1, 1); ps[i][1] += np.clip(d[1], -1.5, 1.5)
    return ps
if __name__ == '__main__':
    P, T, A = weigher(sys.argv[1], sys.argv[2])
    for n, w, b, k, sc in ((598, 328, 301, 'axe', 5.5), (599, 326, 300, 'axe2', 4.7)):
        W, pal = frames(w); B = frames(b)[0][pairs(w, b)]; a = np.array([held(P, T, A, p, x, y, pal, k) for p, x, y in zip(outward(steady(poses(w, b, k, sc)), B), W, B)]); im = Image.fromarray(a.astype('uint8').reshape(-1, 64), 'P'); im.putpalette(pal); im.save(S/f'spr_{n}.png')
