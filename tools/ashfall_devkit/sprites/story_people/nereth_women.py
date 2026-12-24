"""Maelis and Archon Vaelen on the map, made from The Lost Age's own walking figures (the author, 23 December) to match their battle art.
Vaelen: the long fair hair of 190 over the full dress of 209, in white and gold, with her crown of rays.
Maelis: the short hair of 129, in silver, over the coat and long cape of 153, in wine and dark blue."""
from hm import *
WHITE = ramp([(88, 88, 112), (152, 152, 152), (200, 200, 200), (224, 224, 224), (248, 248, 248)])
WINE = ramp([(56, 0, 0), (112, 0, 56), (112, 56, 56), (176, 56, 56), (176, 112, 112)])
NAVY = ramp([(24, 24, 24), (40, 40, 40), (56, 56, 112), (56, 56, 112)])
SILVER = ramp([(80, 80, 80), (112, 112, 176), (152, 152, 152), (176, 176, 224), (224, 224, 248)])
FAIR = ramp([(176, 112, 56), (224, 176, 56), (248, 224, 112), (248, 248, 176)])
GOLDS = [near(c) for c in ((176, 112, 56), (248, 176, 56), (248, 248, 176))]
DARK, PALE, SHADE = near((24, 24, 24)), near((248, 224, 176)), near((224, 176, 112))
SKIN = near((248, 224, 176)); EYES = {190: 7, 129: 8}
def lum(i): return float((pal[i]*[.35, .45, .2]).sum()/255)
def face(f, x, dy):
    """where a head shows skin: the front of it, or the leading edge of a side; dy counts from the top of the head"""
    return f % 3 == 0 and 12 <= x <= 20 and 7 <= dy <= 14 or f % 3 == 1 and x >= 19 and 8 <= dy <= 14
def head_of(n, hair):
    """a head and its hanging hair in new colours, with the palette numbers that are hair"""
    H = frames(a(n)); out = np.zeros_like(H); used = set()
    for f in range(FRAMES):
        t = top(H[f])
        for y, x in np.argwhere(H[f] > 0):
            i = H[f][y, x]; h, s_, v = hsv(i); warm = 18 < h < 70 and s_ > .55
            if face(f, x, y-t) and (not warm or v > .8 and s_ < .62): out[f, y, x] = DARK if s_ >= .15 and v < .48 and f % 3 == 0 and x in (15, 19) else WHITE(.9) if 160 < h < 260 and s_ > .3 and y-t > 11 else SHADE if .3 <= v < .8 and s_ >= .15 and (24 < h < 300 or v < .5) else i
            elif y-t <= 14 or warm and lum(i) > .5 and out[f, y-1, x] in used: c = hair(min(.99, max(0, lum(i)*1.12))); out[f, y, x] = c; used.add(c)
        if f % 3 == 0:                                                                                   # her eyes, where the original has them: an upright line with white beside it, and the far one
            e = t+EYES[n]; row = [lum(H[f][e+1, x]) if H[f][e+1, x] else 1 for x in range(13, 19)]; p = 13+int(np.argmin(row[:5])); shut = f == 3; p = 15 if min(row[:5]) > .3 else p              # 3 is the blink
            for y in range(e, e+5):
                for x in range(p-2, p+5):
                    if H[f][y, x] and (y < e+4 or x < p+4): out[f, y, x] = SKIN if x < p+3 else SHADE
            for y in range(e, e+3):
                if not shut: out[f, y, p] = out[f, y, p+3] = DARK; out[f, y, p-1] = near((248, 248, 248))
            ours = used | {SKIN, SHADE, near((248, 248, 248))}
            for y in range(e-1, min(32, e+7)):                                                           # the old face's leftovers round the new one
                for x in range(9, 24):
                    if out[f, y, x] and int(out[f, y, x]) not in ours and not (e <= y < e+3 and x in (p, p+3)): out[f, y, x] = SHADE if p-3 <= x <= p+4 else hair(.05)
            if shut: out[f, e+2, p-1] = out[f, e+2, p] = out[f, e+2, p+3] = DARK
    return out, sorted(used)
def crowned(o):
    """a gold band across her brow and rays standing up out of it"""
    t = top(o); xs = np.nonzero(o[t+3])[0]; l, r = xs[0]+1, xs[-1]-1; m = (l+r)//2
    for x in range(l, r+1): o[t+3, x] = GOLDS[1 if x % 3 else 0]
    for x in range(l, r+1):
        k = abs(x-m)
        for y in range(t+{0: -2, 3: -1, 5: 1}.get(k, 9), t+3):
            if y >= 0: o[y, x] = GOLDS[2]
LID, VIOLET, BLUE, MID = near((136, 72, 48)), near((112, 56, 176)), near((56, 112, 216)), near((240, 192, 136))
# Her face, by hand, the same in every frame: only the eyes move. S skin, m and s its shades, D the pupil, L a closed lid, E the colour of the eye, W white; . leaves the hair.
OPEN = ('sSSSSSSs', 'SWDSSDSs', 'SWESSESs', 'mSSSSSSs', '.mSSSSs.')
SHUT = ('sSSSSSSs', 'SSSSSSSs', 'SLLSSLSs', 'mSSSSSSs', '.mSSSSs.')
LEFT_ = ('sSSSSSSs', 'SDWSSDSs', 'SEWSSESs', 'mSSSSSSs', '.mSSSSs.')
# From the side as the originals have it (the author, 24 December: a wide flat face stuck out past the hair looked wrong): a narrow face
# tucked in under the fringe, two shades of skin, the eye at its very front edge and nothing before it.
SIDE = ('.mSm', 'mSSD', 'mSSE', 'mSSm', '.mSs', '..ms')
def standing(k):
    """a body that keeps still while she blinks, nods or turns her eyes"""
    B = frames(k).copy()
    for f in (3, 6, 9, 12): B[f] = B[0]
    return B
def heads(H, hs, hair, eye, x, y, side_y, side_x):
    """one head to each way she can face, and that one in all her frames: front with the eyes open, shut or turned, side, and back"""
    key = {'S': SKIN, 'm': MID, 's': SHADE, 'D': DARK, 'E': eye, 'L': LID, 'W': near((248, 248, 248))}
    def clean(h, face, fx, fy):
        h = h.copy(); t = top(h)
        for r, c in np.argwhere(h > 0):                                                                  # what is left of the face it had
            if int(h[r, c]) not in hs and r-t < fy+len(face): h[r, c] = hair(.05) if r-t > 7 else hair(.3)
        for j, row in enumerate(face):
            for i, k in enumerate(row):
                if k != '.': h[t+fy+j, fx+i] = key[k]
        return h
    front = {k: clean(H[0], f, x, y) for k, f in (('open', OPEN), ('shut', SHUT), ('left', LEFT_))}
    side = clean(H[1], SIDE, side_x-3, side_y); t = top(side)
    for j, row in enumerate(SIDE): side[t+side_y+j, side_x+1:] = 0
    side[t+side_y+len(SIDE):, side_x:] = 0; low = side[t+side_y+len(SIDE):]; low[~np.isin(low, list(hs))] = 0
    back = H[2].copy()
    for r, c in np.argwhere(back > 0):
        if int(back[r, c]) not in hs: back[r, c] = hair(.05)
    out = np.zeros_like(H)
    for f in range(FRAMES): out[f] = side if f % 3 == 1 else back if f % 3 == 2 else front['shut' if f in (3, 6) else 'left' if f == 9 else 'open']
    return out
def vaelen():
    H, hs = head_of(190, FAIR); H = heads(H, hs, FAIR, BLUE, 12, 6, 5, 20); B = standing(a(209)); C = np.zeros_like(B)
    for f in range(FRAMES):
        for y, x in np.argwhere(B[f] > 0):
            i = B[f][y, x]; h, s_, v = hsv(i); hand = 18 <= h <= 48 and .15 < s_ < .62 and v > .8 and y > 18 and (x < 13 or x > 18 or f % 3 == 1)
            C[f, y, x] = PALE if hand else WHITE(min(.99, .12+lum(i)*(1.5 if s_ > .4 else 1)))
    out = compose(H, C, hs, 17, 18, below=6)
    for f in range(FRAMES):
        o = out[f]
        skirt = [x for x in range(32) if o[25, x] and o[25, x] != PALE]; mid = (skirt[0]+skirt[-1])//2
        if f % 3 == 1:                                                                                   # from the side: her own folds and sleeve, a belt and a shaded back
            for x in range(32):
                if o[21, x] and o[21, x] != PALE and o[21, x] not in hs: o[21, x] = GOLDS[1]
            for y in range(22, 32):
                xs = [x for x in range(32) if o[y, x] and o[y, x] != PALE and o[y, x] not in hs]
                if xs: o[y, xs[0]] = WHITE(.05)
        for y in range(21, 32) if f % 3 != 1 else ():
            for x in range(skirt[0]-1, skirt[-1]+2):
                if not 0 <= x < 32 or not o[y, x] or o[y, x] == PALE or o[y, x] in hs: continue
                if y == 21: o[y, x] = GOLDS[1] if abs(x-mid) < 5 else o[y, x]                             # belt
                elif y > 21: o[y, x] = WHITE((.99, .99, .5, .8, .99, .3)[(x-mid+(f//3 % 2 if f > 14 else 0)+(y-21)*(1 if x > mid else -1)//5) % 6] if skirt[0] < x < skirt[-1] else .3)
        for x in range(32):
            ys = np.nonzero(o[:, x])[0]
            if len(ys) and ys[-1] >= 27: o[ys[-1], x] = GOLDS[1 if x % 3 else 0]                          # the gold hem
        crowned(o)
    return out
def maelis():
    H, hs = head_of(129, SILVER); H = heads(H, hs, SILVER, VIOLET, 13, 8, 7, 21); B = standing(a(153)); C = np.zeros_like(B)
    for f in range(FRAMES):
        lo = np.nonzero(B[f].any(1))[0][-1]
        for y, x in np.argwhere(B[f] > 0):
            i = B[f][y, x]; h, s_, v = hsv(i); l = lum(i); light = l > .62 and s_ < .35; warm = (h < 66 or h > 330) and s_ > .5
            if y >= lo-3 and not light: c = DARK if v < .7 else near((56, 56, 56))                          # boots
            elif f % 3 == 0: c = NAVY(.6) if x in (11, 20) and y > 18 else WINE(min(.99, .22+l*.75))
            elif f % 3 == 2: c = NAVY(.99 if (x % 4 in (1, 2)) and light else .4) if light or warm or x < 19 else WINE(min(.8, .2+l*.6))
            else: c = NAVY(.99 if light and x % 3 else .4) if light and x < 17 else WINE(min(.99, .22+l*.7))
            C[f, y, x] = c
    return compose(H, C, hs, 18, 16, below=2)
def cale():
    """Wen's brother, 592: her dark blue hair cut short, a raker's clothes, and a face and arms the sun has had all spring."""
    HAIR = ramp([(24, 24, 24), (24, 24, 24), (40, 40, 40), (56, 56, 112), (56, 56, 112), (112, 112, 176)])
    H, hs = head_of(129, HAIR); H = heads(H, hs, HAIR, near((80, 48, 24)), 13, 8, 7, 21)
    for f in range(FRAMES):                                                                              # cropped: nothing hangs past the jaw
        t = top(H[f])
        for y in range(t, 32):
            for x in range(32):
                if H[f, y, x] and int(H[f, y, x]) not in (SKIN, SHADE, MID, DARK, near((248, 248, 248)), near((80, 48, 24))) and (y-t > (12 if f % 3 == 2 else 10) or y-t > 7 and (x < 11 or x > 22)): H[f, y, x] = 0
    B = standing(('tbs', 108)); C = np.zeros_like(B); BURNT = {SKIN: near((248, 176, 112)), MID: near((224, 112, 112)), SHADE: near((224, 176, 112))}
    for f in range(FRAMES):
        for y, x in np.argwhere(B[f] > 0):
            i = B[f][y, x]; h, s_, v = hsv(i); l = lum(i); skin = 14 < h < 50 and .12 < s_ < .62 and v > .7
            C[f, y, x] = BURNT[SKIN if l > .72 else SHADE] if skin else near((96, 64, 40)) if y > 27 and v < .75 else SALTY(min(.99, l*1.05)) if h > 170 or s_ < .3 else RUSTY(min(.99, l*1.15))
    out = compose(H, C, hs, 17, 17, below=0)
    old = out.copy()
    for a_, b_ in BURNT.items(): out[old == a_] = b_
    for f in range(FRAMES):                                                                              # raw cheeks, and tufts so that it is no helmet
        t = top(out[f])
        if f % 3 == 0: out[f, t+11, 14] = out[f, t+11, 19] = near((224, 112, 112))
        if f % 3 == 1: out[f, t+10, np.nonzero(out[f, t+10])[0][-1]-1] = near((224, 112, 112))
        for x in (11, 13, 16, 19, 21):
            r = np.nonzero(out[f, :, x])[0]
            if len(r) and 0 < r[0] < t+6: out[f, r[0]-1, x] = HAIR(.1)
    return out
SALTY = ramp([(48, 48, 64), (88, 88, 112), (136, 136, 152), (184, 184, 192), (216, 216, 224)]); RUSTY = ramp([(56, 32, 24), (112, 56, 40), (152, 80, 56), (184, 112, 72)])
# 5: Vaelen writing a card, eyes down, a look up now and then. 6: Maelis at her plate.
WRITES, DOWN = 'frame 3 70, frame 0 24, frame 3 90, frame 0 14, loop', 'frame 0 50, frame 3 120, loop'
def write():
    from nereth_people import MOVES
    import rich                                                             # the figures above were flat beside the originals (the author, 24 December)
    d, im = ROOT/'games/tbs/src/graphics/sprite', picture(a(120))
    for n, sheet in ((590, rich.still(rich.maelis(), (112, 56, 200))), (591, rich.still(rich.vaelen(), (56, 80, 232))), (592, rich.cale())):
        o = Image.fromarray(sheet.reshape(-1, 32).astype('uint8'), 'P'); o.putpalette(im.getpalette()); o.save(d/f'spr_{n}.png')
        (d/f'spr_{n}.tsv').write_text(''.join(f'anim\t{m}\n' for m in [*MOVES, WRITES, DOWN, *[MOVES[0]]*4]))
if __name__ == '__main__': write() if sys.argv[1:] == ['write'] else show([maelis(), vaelen()], sys.argv[1])
