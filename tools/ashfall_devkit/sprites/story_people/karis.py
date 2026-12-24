"""The Wraith with her hood off, for the end of her fight (sprite 596): the ponytail of 42 in Karis's green with a rose band, a face of her own
and the Wraith's own cloak and body (559), the hood lying on her shoulders. After her Dark Dawn model, which the author supplied."""
from nereth_women import *
GREEN = ramp([(16, 72, 64), (24, 112, 88), (40, 152, 104), (88, 184, 88), (144, 216, 104), (200, 240, 136)])
ROSE = [near((168, 32, 88)), near((240, 88, 144))]; CL = [near(c) for c in ((8, 8, 12), (24, 24, 30), (42, 42, 50), (66, 66, 76))]; PUR = near((136, 56, 200))
def karis():
    H = frames(('tbs', 42)).copy(); B = frames(('tbs', 559)); out = B.copy(); hairs = set()
    for f in range(3):
        for y, x in np.argwhere(H[f] > 0):
            i = H[f][y, x]; h, s, v = hsv(i); t = y-top(H[f])
            if 190 < h < 235 and s > .35 and t < 12: H[f][y, x] = ROSE[int(v > .7)]
            elif (12 < h < 52 and s > .5) and not face(f, x, t): H[f][y, x] = GREEN(min(.99, max(0, (lum(i)-.12)*1.35))); hairs.add(int(H[f][y, x]))
            elif t < 9 or f == 2 and t < 13: H[f][y, x] = GREEN(.1 if v < .5 else .4); hairs.add(int(H[f][y, x]))
    key = {'S': SKIN, 'm': MID, 's': SHADE, 'D': DARK, 'E': PUR, 'L': LID, 'W': near((248, 248, 248)), 'r': ROSE[0], 'R': ROSE[1], **{str(k): GREEN((k+.5)/6) for k in range(6)}}; heads_ = {}
    hairs |= {key[k] for k in '012345'}
    for k, rows in (('open', FRONT), ('shut', FRONT[:8]+CLOSED+FRONT[10:])):
        h = np.zeros((32, 32), 'uint8')
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c != '.': h[NH-12+j, 9+i] = key[c]
        heads_[k] = h
    def one_piece(h, keep):
        """what hangs together with the top of the head, and is hair, band or face"""
        ok = np.isin(h, list(keep)); m = np.zeros_like(ok); st = [tuple(p) for p in np.argwhere(ok) if p[0] < top(h)+4]
        while st:
            y, x = st.pop()
            if 0 <= y < 32 and 0 <= x < 32 and ok[y, x] and not m[y, x]: m[y, x] = True; st += [(y+a_, x+b_) for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)]
        return np.where(m, h, 0)
    side = one_piece(H[1], hairs | set(ROSE)); t1 = top(side); e = max(np.nonzero(H[1][r])[0][-1] for r in range(t1+6, t1+11))
    for j, r in enumerate(SIDE):
        for i, c in enumerate(r):
            if c != '.': side[t1+SY+j, e-4+i] = key[c]
        side[t1+SY+j, e:] = 0
    side[t1+SY+6:, e-5:] = 0
    H[2] = one_piece(H[2], hairs | set(ROSE))
    def on(body, head, d, neck_h, neck_b):
        """the head to its neck, its hanging hair over the cloak, and the hood fallen behind it"""
        o = body.copy(); o[:neck_b] = 0; T = neck_b-neck_h
        w = {0: (9, 23), 1: (9, 20), 2: (9, 23)}[d]                                                     # the hood, a roll of cloth behind the neck
        for j, (l, r) in enumerate(((2, 2), (1, 1), (0, 0), (0, 0))):
            for x in range(w[0]+l, w[1]-r+1):
                y = neck_b-3+j
                if d != 0 or x < w[0]+4 or x > w[1]-4: o[y, x] = CL[0] if x in (w[0]+l, w[1]-r) or j == 0 else CL[2+(x*3+j*5) % 7 % 2]
        for y, x in np.argwhere(head > 0):
            Y = y+T
            if 0 <= Y < 32 and (y <= neck_h or int(head[y, x]) in hairs | set(ROSE)): o[Y, x] = head[y, x]
        return o
    N = {}
    for d, h in ((0, heads_['open']), (1, side), (2, H[2])):
        for f in range(d, FRAMES, 3): N[f] = on(B[d] if f < 15 else B[f], h, d, NH, NB)
    N[3] = on(B[0], heads_['shut'], 0, NH, NB)
    for f, o in N.items(): out[f] = o
    # 6, 7, 8: the hood on its way down, off her hair and not yet on her shoulders
    for d in range(3):
        o = N[d].copy(); hood = B[d]; t = top(hood)
        for y in range(t, t+12):
            for x in np.nonzero(hood[y])[0]:
                Y = y+5
                if Y < 32 and (d != 0 or not 11 <= x <= 20) and (d != 1 or x < 17): o[Y, x] = hood[y, x] if hood[y, x] in CL else CL[1]
        out[6+d] = o
    return out
SY, NH, NB = 8, 17, 18
FRONT = ('......33......', '.....rR43.....', '....2344432...', '...234455432..', '..23445544321.', '.1234454433210', '.1234433432210', '.12344S4S32210',
         '.123WDSSDSs210', '.123WESSESs210', '.12mSSSSSSs210', '..12mSSSSs210.', '..12.mSSm.210.', '..01......10..')
CLOSED = ('.123SSSSSSs210', '.123LLSSLLs210')
if __name__ == '__main__':
    import rich; K = rich.cloaked(karis()); show([K, frames(('tbs', 559)), frames(('tbs', 42))], '/tmp/play/y.png', (0, 1, 2, 3, 6, 7, 8))
    if sys.argv[1:] == ['write']: im = Image.fromarray(K.reshape(-1, 32).astype('uint8'), 'P'); im.putpalette(picture(('tbs', 559)).getpalette()); im.save(ROOT/'games/tbs/src/graphics/sprite/spr_596.png')
