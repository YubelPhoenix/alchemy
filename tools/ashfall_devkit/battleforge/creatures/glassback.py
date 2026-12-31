"""Glassback, of the mine under Cinderpost: a low lizard that lies in the edge of the fire until its hide has turned to black glass, with a row of blades down its back. Persephone breeds them. Sculpted as
lava_creature.py is; nothing of the game's recoloured. `glassback.py LOOK.png`, `glassback.py write`"""
import sys
import numpy as np
from PIL import Image
import lava_creature as L
from lava_creature import ell, cap, smin, rot, small, F, B


class Pose:
    def __init__(s, up=0, jaw=.10, tail=0, step=0, sink=0, lunge=0, curl=0): s.__dict__.update(locals()); s.turn = 0


def body(p, o):
    p = (p - np.array([0, -1.05, 0])) / 1.24 + np.array([0, -1.05, 0]); q = p - np.array([0, -.62 - o.sink, -.10 + o.lunge]); h = rot(q - np.array([0, 0, -.45]), 'x', o.up) + np.array([0, 0, -.45])          # the front end rises about the hips
    d = ell(h, (0, .02, -.30), (.46, .34, .62)); d = smin(d, ell(h, (0, .08, .42), (.42, .32, .50)), .16); d = smin(d, cap(h, (0, .14, .70), (0, .22, 1.02), .27, .22), .12)
    hd = np.array([0, .24, 1.22]); d = smin(d, ell(h, hd, (.27, .19, .36)), .10); d = smin(d, ell(h, hd + [0, -.05, .30], (.17, .11, .24)), .08); d = np.minimum(d, ell(h, hd + [0, -.17 - o.jaw * .5, .16], (.19, .07, .34)))
    prev = np.array([0, .02, -.80])
    for i in range(6): a = (i + 1) / 6; at = np.array([np.sin(a * 2.2 + .4) * (.55 + o.tail) * a + o.curl * a, .02 - .22 * a + o.tail * .5 * a * a, -.80 - .95 * a]); d = smin(d, cap(q, prev, at, .24 * (1 - (i / 6)) + .05, .24 * (1 - a) + .05), .05); prev = at
    for sx in (-1, 1):
        for z, f, k in ((.42, .22, h), (-.52, -.10, q)):
            hip = np.array([sx * .36, -.02, z]); knee = np.array([sx * .72, .16 + (o.step if (sx > 0) == (z > 0) else 0), z + f * .4]); foot = np.array([sx * .86, -.50 + (o.step * 1.4 if (sx > 0) == (z > 0) else 0), z + f]); d = smin(d, cap(k, hip, knee, .22, .16), .08); d = smin(d, cap(k, knee, foot, .16, .12), .05)
            for t in (-1, 0, 1): d = np.minimum(d, cap(k, foot, foot + np.array([t * .11, -.04, .22]), .07, .02))
    for i, (z, r) in enumerate(((.78, .20), (.48, .34), (.14, .44), (-.22, .46), (-.56, .36), (-.86, .24))):                                     # blades of glass
        for sx in (-1, 1): d = np.minimum(d, cap(h if z > 0 else q, (sx * .10, .26, z), (sx * (.16 + r * .45), .30 + r * 1.35, z - .22), .11, .008))
    m = ell(h, hd + [0, -.11, .24], (.16, .02 + o.jaw * .32, .34)); return np.maximum(d, -m) * 1.1, h, hd, m


def draw(o, yaw, glow=.55, flash=0):
    keep = L.body; L.body = body
    try: o.lean = o.side = o.swell = 0; o.jaw_ = o.jaw; c, hit = L.draw(o, yaw, glow, flash)
    finally: L.body = keep
    lum = c @ (.3, .59, .11); fire = np.clip((c[..., 0] - c[..., 2] * 1.35 - 46) / 60, 0, 1)[..., None]; at = [0, 22, 44, 74, 108, 150, 215]; ramp = np.array([[10, 6, 20], [26, 18, 48], [48, 34, 86], [80, 58, 132], [124, 96, 180], [184, 160, 226], [240, 230, 255]], float)
    glass = np.stack([np.interp(lum * .80, at, ramp[:, i]) for i in range(3)], -1); return (glass * (1 - fire) + c * fire) * hit[..., None], hit


P = lambda **k: Pose(**k)
POSES = [P(), P(sink=.03, jaw=.13), P(up=.42, jaw=.34, tail=.2, step=.12), P(lunge=.34, jaw=.42, step=.2, sink=.02), P(sink=.06, jaw=.02, curl=.4)]


def write():
    from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent)); import namaris_four as N_
    pal = Image.open(N_.MON / 'nemesis.png').getpalette(); f = np.stack([small(*draw(POSES[n], yaw, g)) for n, g in ((0, .55), (1, .7), (2, .7), (3, 1.0), (2, .9), (3, 1.2), (4, .4)) for yaw in (F, B)])
    low = max(int(np.nonzero(q[..., 3].any(1))[0].max()) for q in f[:2]); f = np.stack([np.roll(q, 60 - low, 0) for q in f]); rgb = f.reshape(-1, 64, 4).copy(); rgb[..., :3] = rgb[..., :3] // 12 * 12
    o = Image.fromarray(N_.paletted(rgb, pal).astype('uint8'), 'P'); o.putpalette(pal); o.save(N_.MON / 'glassback.png')


if __name__ == '__main__':
    if sys.argv[1:] == ['write']: write(); sys.exit()
    o = Image.new('RGB', (256 * 4, 256 * 2), (52, 48, 76))
    for i, (k, yaw) in enumerate(((0, F), (2, F), (3, F), (4, F), (0, B), (2, B), (3, B), (4, B))): im = Image.fromarray(small(*draw(POSES[k], yaw, .55 if k != 2 else .9))).resize((256, 256), 0); o.paste(im, (i % 4 * 256, i // 4 * 256), im)
    o.save(sys.argv[1])
