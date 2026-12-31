#!/usr/bin/env python3
"""The Sepulcher of Kings, upper floor: the later kings. Their stone faces stand in a row over the dark, with their epitaphs before them; below the hall a court round still water, where the two memorials
are. When both are read the stair in the north-west opens. People, memorials and the stair stand where they always stood. `kings_hall.py [--png OUT.png] [--draft [--open]] [--write]`"""
import numpy as np
import stone_halls as S
import old_hall as O
from cinderpost import art, recolour, over

W, H = 48, 40


def pale(h, l, s):
    """the ochre of the temple as moon-coloured stone"""
    return (.62, min(.86, l * 1.16 + .03), .13) if l > .05 else (0, 0, 0)


def carved(h, l, s): return (.10, min(.86, l * .98), .10) if s < .06 else pale(h, l, s)


def ground(h, l, s): return (.61, l * .56, .24)
def wine(h, l, s): return (.97, l * .56, .52)
def grey(h, l, s): return (.62, min(.84, l * 1.25 + .04), .12)


def build(open_):
    S.D.W, S.D.H = W, H
    p = S.Plan(W, H); p(36, 38, 31, 39); p(31, 44, 24, 31); p(33, 42, 23, 24); p(8, 27, 24, 31); p(6, 9, 25, 29); p(28, 31, 26, 29); p(14, 25, 26, 28, 'w'); p(37, 38, 21, 23); p(9, 10, 21, 23)
    p(7, 41, 17, 20); p(9, 14, 13, 20); p(28, 31, 21, 25); p(8, 15, 7, 12); p(11, 12, 0, 2); p(16, 39, 10, 16, 'p')
    if 'g' in open_: p(11, 12, 3, 6)
    h = S.Hall('temple', p.rows(), pale, ground=ground).lay(); S.water(h, 'w', lambda a, l, s: (.60, l * .62, .50)); S.pit(h, 'p')
    bay = art(182, (2, 27, 6, 34), S.ALL); wall = art(183, (10, 3, 12, 5), S.ALL); wall = np.concatenate([wall, wall[:, :16]], 1); q = recolour(bay, pale); q[bay[..., :3].max(-1) < 12] = (8, 4, 16, 255); cut = recolour(wall, lambda a, l, s: pale(a, l * .74, s))      # the bay, the plate and the pillar beside it
    q[16:80, :48] = np.concatenate([cut, cut]); half = art(183, (13, 4, 15, 8), S.ALL)[:, 8:]; face = recolour(np.concatenate([half[:, ::-1], half], 1), carved); s_ = np.concatenate([half[:, ::-1], half], 1)[..., :3].astype(int); face[(s_.max(-1) - s_.min(-1)) > 14] = 0
    blank = q.copy(); over(q, face, 0, 14)
    for k in range(6):
        x = 16 + k * 4; h.put(x, 10, q if k < 5 else blank); h.ev[10:17, x:x + 4] = 255
        if k < 5: h.solid(x + 1, 15, 1, 2, (52, 53, 54, 55, 56)[k])
    steps = O.steps(lambda a, l, s: (.62, l * .74, .14), 2)
    for x in (37, 9): h.put(x, 21, steps); h.put(x, 22, steps); h.ev[21:24, x:x + 2] = 0
    h.put(28, 21, O.steps(lambda a, l, s: (.62, l * .74, .14), 4)); h.put(28, 22, O.steps(lambda a, l, s: (.62, l * .74, .14), 4))
    h.rug(17, 18, 36, 19, wine); h.rug(36, 26, 39, 30, wine)
    st = S.cut(191, (15, 31, 16, 33), lambda r, g, b: g > r)
    for x, z in ((13, 25), (26, 25), (13, 29), (26, 29)): h.stand(x, z, recolour(st, grey))
    urn, fl, lamp, vase = (S.palace(*t) for t in (S.URN, S.FLOWERS, S.LAMP, S.VASE)); urn = recolour(urn, grey)
    for x, z in ((8, 30), (43, 31), (33, 31), (41, 20), (14, 12), (9, 12), (32, 26), (44, 25)): h.stand(x, z, urn)
    for x, z in ((11, 26), (11, 29), (28, 29), (43, 27), (40, 28), (10, 24), (15, 25), (24, 25)): h.stand(x, z, fl)
    for x, z in ((34, 23), (41, 23), (8, 7), (14, 7)): h.stand(x, z + 1, vase) if h.ev[z + 1, x] == 0 else None
    for x, z in ((8, 5), (14, 5), (35, 22), (41, 22), (13, 22), (20, 22), (25, 22)): h.flat(x, z - 1, lamp)
    h.ev[39] = 255; h.ev[0, 11:13] = 2
    return h


if __name__ == '__main__': S.main(build, 'fab_sepulcher_f1', 'Field_FabSepulcherF1', __doc__, 1400, {'Sepulcher_OpenDescent': ('g', (10, 2, 4, 6))}, 'sepulcher_descent.inc', (37, 37))
