#!/usr/bin/env python3
"""The two rooms the survey crew dug through to, in the oldest masonry of the Lost Age (map 183): a round floor with still water about it, and the guardian's room with the faces of its makers in the wall.
Doors, the warning, the counterweight, the guardian and the chest stand where the scripts want them. `survey_ancients.py 1|2 [--png OUT.png] [--draft] [--write]`"""
import sys
import numpy as np
import old_hall as O
import stone_halls as S
from cinderpost import art, recolour, over


def jade(h, l, s):
    if l < .05: return (0, 0, 0)
    return (.10, min(.86, l * .98), .10) if s < .06 else (.44, min(.80, l * .84), .16)


def sandstone(h, l, s): return (.115, l * .72, .20)
def gold(h, l, s): return (.12, min(.86, l * 1.0 + .04), .42)
def grey(h, l, s): return (.30, min(.84, l * 1.05), .08)
def deep(h, l, s): return (.52, l * .74, .52)


def door(h, x, z):
    """the doorway with the stair in it; its foot is row z, its middle square x"""
    a = recolour(art(183, (18, 1, 21, 4), S.ALL), jade); h.put(x - 1, z - 2, a[:, :]); h.ev[z, x] = 2; h.f[z, x] = True


def face():
    half = art(183, (13, 4, 15, 8), S.ALL)[:, 8:]; q = np.concatenate([half[:, ::-1], half], 1); c = recolour(q, lambda h, l, s: (.11, min(.86, l * .92), .14)); s_ = q[..., :3].astype(int); c[(s_.max(-1) - s_.min(-1)) > 14] = 0; return c


def steps(h, x, z, w): h.put(x, z, O.steps(lambda a, l, s: (.115, l * .74, .20), w))


def common(h, posts, urns, lamps, fallen=()):
    for x, z, b in posts: h.stand(x, z, O.column(lambda a, l, s: (.13, min(.84, l * .90), .16), b), 1)
    u = recolour(S.palace(*S.URN), grey)
    for x, z in urns: h.stand(x, z, u)
    for x, z in lamps: h.flat(x, z, S.palace(*S.LAMP))
    from hollow_halls import ROCK
    for k, x, z in fallen:
        q = art(213, (*ROCK[k], ROCK[k][0] + 1, ROCK[k][1] + 1), (0, 1)); r, g, b = (q[..., i].astype(int) for i in range(3)); q = q.copy(); q[~(r > b + 24)] = 0; h.stand(x, z, recolour(q, lambda a, l, s: (.115, min(.8, l * .92), .16)))


def chamber(open_):
    W, H = 30, 29; S.D.W, S.D.H = W, H; p = S.Plan(W, H); p(8, 22, 8, 19); p(10, 24, 7, 17); p(3, 7, 15, 19); p(12, 17, 20, 22); p(13, 16, 23, 24); p(14, 15, 25, 26); p(11, 19, 9, 17, 'w'); p(13, 17, 11, 15); p(14, 16, 9, 17); p(11, 19, 12, 14)
    h = S.Hall('temple', p.rows(), jade, ground=sandstone).lay(); S.water(h, 'w', deep, side=.7); h.flat(13, 11.5, O.sun(gold)); door(h, 20, 6)
    mark = np.zeros((16, 16, 4), np.uint8); q, r = np.mgrid[:16, :16]; d = np.maximum(abs(q - 7.5), abs(r - 7.5)); mark[d < 8] = (56, 88, 80, 255); mark[d < 6] = (176, 160, 96, 255); mark[d < 4] = (56, 88, 80, 255); h.flat(23, 12, mark)
    common(h, ((10, 17, 0), (20, 17, 30), (9, 11, 0)), ((3, 15), (7, 16), (8, 19), (22, 19), (24, 7), (12, 22), (17, 22)), ((4.5, 12.4), (12, 4.4), (16, 4.4), (22.4, 4.4)), (('one', 9, 14), ('two', 21, 18), ('one', 17, 19), ('stack', 7, 19), ('one', 12, 19)))
    h.ev[26, 14:16] = 1; h.ev[27:] = 255; return h


def sanctuary(open_):
    W, H = 30, 26; S.D.W, S.D.H = W, H; p = S.Plan(W, H); p(6, 23, 9, 17); p(8, 21, 8, 18); p(12, 17, 5, 8); p(15, 18, 19, 21); p(17, 17, 22, 22); p(7, 10, 10, 12, 'p'); p(19, 22, 10, 12, 'p'); p(7, 10, 14, 16, 'p'); p(19, 22, 14, 16, 'p')
    h = S.Hall('temple', p.rows(), jade, ground=sandstone).lay(); S.pit(h, 'p')
    for x in (8, 19): h.put(x, 4, face())
    h.flat(13, 11, O.sun(gold)); h.solid(16, 5, 1, 1, 100); h.shape.pop((5, 16)); h.ev[5, 16] = 100
    common(h, ((11, 10, 0), (18, 10, 0), (11, 17, 26), (18, 17, 0)), ((12, 5), (17, 7), (12, 8), (6, 9), (23, 9), (6, 17), (23, 17)), ((12.2, 2.4), (16, 2.4), (6, 5.4), (22.2, 5.4)), (('two', 21, 18), ('one', 8, 18)))
    h.ev[22, 17] = 1; h.ev[23:] = 255; return h


if __name__ == '__main__':
    n = sys.argv.pop(1)
    if n == '1': S.main(chamber, 'fab_survey_chamber', 'Field_FabSurveyChamber', __doc__, 1430, None, None, (14, 25))
    else: S.main(sanctuary, 'fab_survey_sanctuary', 'Field_FabSurveySanctuary', __doc__, 1430, None, None, (17, 21))
