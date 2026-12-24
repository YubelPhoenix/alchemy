#!/usr/bin/env python3
"""The Moon Sword, a half moon (own.py), in Isaac's hand and Garet's."""
from own import *
if __name__ == '__main__':           # moon.py MODEL.dae TEXTURE.png: Isaac's (sprite 595) and Garet's (601); Mia's is mia.py's
    P, T, tex = moon(sys.argv[1], sys.argv[2]); P = np.where(P[..., 1:2] > 0, P*[.85, .88, 1], P*[.9, 1, 1])
    for n, w, b, sc in ((595, 320, 300, 4.6), (601, 329, 301, 4.9)):
        W, pal = frames(w); B = frames(b)[0][pairs(w, b)]; ps = poses(w, b, 'sword', sc)
        if n == 601: q = list(ps[18]); q[0] = float(np.median(np.nonzero(W[19])[1])); q[2] = -q[2]; ps[19] = tuple(q)          # kneeling, seen from behind: the mirror of the front
        a = np.array([held(P, T, tex, p, x, y, pal, 'sword', 1.04) for p, x, y in zip(inside(P, outward(ps, B)), W, B)]); im = Image.fromarray(a.astype('uint8').reshape(-1, 64), 'P'); im.putpalette(pal); im.save(S/f'spr_{n}.png')
