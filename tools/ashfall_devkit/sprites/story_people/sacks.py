"""SPR_563: the load the guard stops in Caer Vareth. Two flour sacks and a third on top, tied at the neck."""
import numpy as np
from hm import near
# The shared palette has few browns, so these are picked by hand: near-black, brown, tan, cream, brown cord.
DARK, SHADE, MID, LIGHT, TIE = near((40, 32, 16)), 52, 95, 138, 52

def sacks():
    px = np.zeros((1, 32, 32), 'uint8'); o = px[0]
    c = dict(d=DARK, s=SHADE, m=MID, l=LIGHT, t=TIE)
    for cx, cy in ((9, 23), (22, 23), (16, 14)):
        for y in range(32):
            for x in range(32):
                u, v = (x-cx)/7.2, (y-cy)/6.4
                r = (abs(u)**2.6+abs(v)**2.6)
                if r <= 1:
                    e = u*.55+v*.8
                    o[y, x] = c['d'] if r > .72 else c['l'] if e < -.32 else c['m'] if e < .22 else c['s']
        top = cy-7
        for dy, half, k in ((-2, 2, 'm'), (-1, 1, 't'), (0, 2, 'l')):   # gathered neck and its cord
            for dx in range(-half-1, half+2):
                if 0 <= top+dy < 32: o[top+dy, cx+dx] = c['d'] if abs(dx) > half else c[k]
        for dy, dx in ((2, 0), (3, 1), (4, 1)): o[top+dy+1, cx+dx] = c['s']      # a fold under the cord
    return px
