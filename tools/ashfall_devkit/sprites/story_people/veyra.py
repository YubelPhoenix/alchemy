"""Veyra on the map: Karst's sprite from The Lost Age in the colours of her battle art. Every pixel stays where it was."""
from hm import *
KARST = frames(a(23))
GOLD = [near(c) for c in ((112, 72, 24), (176, 112, 56), (224, 176, 56), (248, 224, 112), (248, 248, 176))]
BLACK = [near(c) for c in ((14, 14, 18), (30, 30, 38), (52, 52, 62), (88, 88, 100))]
def veyra():
    out = np.zeros_like(KARST)
    for f in range(FRAMES):
        K = KARST[f]; o = out[f]; t = top(K); nb = t+14; lo = np.nonzero(K.any(1))[0][-1]
        for y, x in np.argwhere(K > 0):
            h, s_, v = hsv(K[y, x]); lum = float((pal[K[y, x]]*[.35, .45, .2]).sum()/255); red = (h >= 318 or h <= 14) and s_ > .3
            eye = f % 3 == 0 and nb-6 <= y <= nb-2 and 13 <= x <= 19
            if red and eye and v < .8 and s_ > .9: o[y, x] = BLACK[0]
            elif red and eye: o[y, x] = near((248, 224, 208)) if v > .85 else near((224, 176, 144))
            elif red and (y < nb or f % 3 and y < nb+6): o[y, x] = GOLD[min(4, int(lum*7.2))]
            elif 200 <= h <= 318 and s_ > .25 and y < nb-1: o[y, x] = GOLD[0 if v < .6 else 1]                 # her hair's shadows
            elif 200 <= h <= 318 and s_ > .25: o[y, x] = BLACK[min(2, int(v*2.6))]                       # the cape
            elif 40 <= h <= 62 and s_ > .5 and nb <= y < lo-2: o[y, x] = BLACK[3]                         # its trim
            elif (red or 14 < h < 40 and s_ > .55) and y >= nb: o[y, x] = BLACK[min(3, int(v*3))]
            elif s_ < .25 and y >= lo-4: o[y, x] = BLACK[min(3, int(v*3))]                                # boots
            else: o[y, x] = K[y, x]
    return out
