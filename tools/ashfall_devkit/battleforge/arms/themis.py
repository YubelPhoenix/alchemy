#!/usr/bin/env python3
"""Themis' Axe in Garet's hand (sprite 598) and Isaac's (599): `themis.py MODEL.dae TEXTURE.png`, the author's Dark Dawn model, its purple turned to a salt-white
edge on blue iron and its haft to brass, for the beam of a scale."""
from hold import *
def salt(h, s, v): return (.12, .08, min(1, .5+v*.6)) if v > .5 else (.61, .5, .13+v*.9)
def brass(h, s, v): return (.115, .72-.4*max(0, v-.5), min(1, .22+v*.95))
def steady(ps):
    """one grip while he only breathes"""
    ps = [list(p) for p in ps]
    for g in ((0, 2, 4), (1, 3, 5)):
        m = np.median([ps[i] for i in g], 0)
        for i in g: d = np.array(ps[i][:2])-m[:2]; ps[i] = list(m); ps[i][0] += np.clip(d[0], -1, 1); ps[i][1] += np.clip(d[1], -1.5, 1.5)
    return ps
if __name__ == '__main__':
    P, T = load(sys.argv[1]); P = turn(P, -90, 0, 0); tex = Image.open(sys.argv[2]); A = Image.new('RGBA', (128, 64)); A.paste(recolour(tex, salt), (0, 0)); A.paste(recolour(tex, brass), (64, 0))
    haft = abs(P[..., 0]).max(1) < .62; T[..., 0] = np.mod(T[..., 0], 1.000001)*.998/2; T[haft, :, 0] += .5; P[..., 0] = np.where(P[..., 0] < -.6, P[..., 0]*1.14, P[..., 0])
    for n, w, b, k, sc in ((598, 328, 301, 'axe', 5.5), (599, 326, 300, 'axe2', 4.7)):
        W, pal = frames(w); B = frames(b)[0][pairs(w, b)]; a = np.array([held(P, T, A, p, x, y, pal, k) for p, x, y in zip(steady(poses(w, b, k, sc)), W, B)]); im = Image.fromarray(a.astype('uint8').reshape(-1, 64), 'P'); im.putpalette(pal); im.save(S/f'spr_{n}.png')
