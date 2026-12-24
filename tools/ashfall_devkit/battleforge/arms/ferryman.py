#!/usr/bin/env python3
"""The Ferryman's Mace in Isaac's hand (sprite 640), Garet's (641) and Mia's (642): `ferryman.py MODEL.dae TEXTURE.png`, the author's mace model made into a boatman's lamp on its pole (own.py)."""
from own import *
import hold
from weigher import steady
_plain = hold.plain
def plain(kind):
    r = {'mace': 1.3, 'mace_thin': .85}.get(kind)
    return _plain(kind) if r is None else [((-r, 3.6, -r), (r, 6.3, r), 1), ((-.24, -3, -.24), (.24, 3.6, .24), 0)]
hold.plain = plain
def aim(f, scale):
    """where the old mace pointed: its own long axis on screen, its head the wide end; the new head's tip is put on the old one's. A little lean, so the four prongs show."""
    ys, xs = np.nonzero(f > 0)
    if len(xs) < 8: return (32, 32, 0, 0, 0, scale)
    q = np.stack([xs, ys], 1).astype(float); c = q.mean(0); u = np.linalg.svd(q-c, full_matrices=False)[2][0]; t = (q-c)@u; v = abs((q-c)@[-u[1], u[0]]); lo, hi = np.percentile(t, (0, 100)); m = (hi-lo)*.42
    if v[t < lo+m].max(initial=0) > v[t > hi-m].max(initial=0): u, t = -u, -t
    head = q[t > np.percentile(t, 100)-1.7*2.7*scale*.62]; tail = q[t < t.min()+3]
    if np.hypot(*(head.mean(0)-tail.mean(0))) > 7: u = head.mean(0)-tail.mean(0); u /= np.hypot(*u)                        # from the end of the haft to the middle of the head
    lean = 22; tip = ((q-c)@u).max()+1.2; o = head.mean(0); o = o+u*(tip-(o-c)@u)-u*6.07*scale*np.cos(np.radians(lean)); return (o[0], o[1], np.degrees(np.arctan2(-u[1], u[0]))-90, lean, 18, scale)
WHO = ((640, 327, 300, 'mace', 4.7, 1.0), (641, 321, 301, 'mace', 4.4, 1.0), (642, 333, 303, 'mace_thin', 4.3, .96))
if __name__ == '__main__':
    P, T, A = ferryman(sys.argv[1], sys.argv[2])
    for n, w, b, k, sc, size in WHO:
        W, pal = frames(w); B = frames(b)[0][pairs(w, b)]; a = np.array([held(P, T, A, p, x, y, pal, k, size) for p, x, y in zip(steady([aim(f, sc) for f in W]), W, B)]); im = Image.fromarray(a.astype('uint8').reshape(-1, 64), 'P')
        im.putpalette(pal); im.save(S/f'spr_{n}.png'); (S/f'spr_{n}.tsv').write_text((S/f'spr_{w}.tsv').read_text())
