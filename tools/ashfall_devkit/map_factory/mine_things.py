"""What stands about in the mines of the Obsidian Expanse: rails and shoring from the Altmiller mine (map 80 of The Broken Seal), and from the Lost Age the fire that pours out of a wall (213), boulders and
a ladder (251), and an iron bowl with a fire in it."""
import numpy as np
from scipy.ndimage import binary_opening, distance_transform_edt, label
import deepberth as D
from cinderpost import art, basalt, recolour, over
from town_forge import view

SOUTH, EAST, WEST, NORTH = 'S', 'E', 'W', 'N'


def _rail(x0, y0, x1, y1):
    a = view(80)[y0:y1, x0:x1].copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); steel = (g > r + 24) & (g > b + 10) & (g > 110); from scipy.ndimage import binary_dilation; dark = (np.maximum(np.maximum(r, g), b) < 72); tie = (r > g + 26) & (r > b + 10); near = binary_dilation(steel | tie, iterations=2); on = steel | tie | dark & near
    o = np.zeros_like(a); o[on] = a[on]; o[steel, :3] = np.stack([g[steel] * .62 + 20, g[steel] * .60 + 18, g[steel] * .72 + 28], -1).clip(0, 248).astype(np.uint8) & 248; o[tie & ~steel] = recolour(a, lambda h, l, s: (.05, l * .70, .28))[tie & ~steel]; o[dark & near & ~steel & ~tie, :3] = (32, 24, 40); return o


def rails(low, *run):
    """run: ('v', x, z0, z1), ('h', z, x0, x1), and corners two squares wide ('SE' comes from the south and goes east, and so on) by their left top square"""
    up, across = _rail(112, 160, 128, 176), _rail(176, 112, 192, 128)
    se = _rail(112, 112, 144, 144); ws = _rail(224, 112, 256, 144); ne = _rail(240, 160, 272, 192); turn = {'SE': se, 'SW': ws, 'NE': ne, 'NW': ne[:, ::-1]}
    for k, *v in run:
        if k == 'v': [over(low, up, v[0] * 16, z * 16) for z in range(v[1], v[2] + 1)]
        elif k == 'h': [over(low, across, x * 16, v[0] * 16) for x in range(v[1], v[2] + 1)]
        else: over(low, turn[k], v[0] * 16, v[1] * 16)


def shoring(low, x, foot, wide):
    """planks against a wall, `wide` squares, their foot on dot row `foot`"""
    a = view(80)[64:96, 192:272].copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); a[~(((r > g + 12) & (r > b)) | (np.maximum(np.maximum(r, g), b) < 60))] = 0; a = recolour(a, lambda h, l, s: (.05, min(.6, l * .82), .30) if l > .1 else (.72, .07, .2)); mid = a[:, 16:48]; q = np.concatenate([mid] * (wide // 2 + 1), 1)[:, :wide * 16]; q = q.copy(); q[:, :2] = q[:, -2:] = np.where(q[:, :2] > 0, q[:, :2], 0); k = q[..., 3] == 0; k[:5] = False; q[k] = (24, 16, 32, 255); over(low, q, int(x * 16), foot - 32)


def boulder(k=1.0):
    """two squares wide"""
    a = art(251, (30, 26, 32, 28), (0, 1, 2)).copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); a[(r > 205) & (g > 165)] = 0; a[(r > 190) & (g > 160) & (b > 110)] = 0; n, _ = label(a[..., 3] > 0); on = __import__('scipy.ndimage').ndimage.binary_fill_holes(__import__('scipy.ndimage').ndimage.binary_closing(np.pad(n == np.bincount(n[n > 0]).argmax(), 3), iterations=2))[3:-3, 3:-3]; a = art(251, (30, 26, 32, 28), (0, 1, 2)).copy(); a[~on] = 0; a = recolour(a, lambda h, l, s: (.72, min(.7, l * .80 * k + .02), .18)); y = np.nonzero(a[..., 3].any(1))[0]; return a[y[0]:y[-1] + 1]


def ladder(k=1.0):
    a = art(251, (8, 22, 9, 25), (0, 1, 2)).copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); a[~((r > 90) & (b < 60) & (r > g + 20)) & ~(np.maximum(np.maximum(r, g), b) < 60)] = 0; y = np.nonzero(a[..., 3].any(1))[0]; a = a[y[0]:y[-1] + 1]; return recolour(a, lambda h, l, s: (.06, l * .78 * k, .36))


def spout(low, x, foot, glass):
    """fire pouring out of the wall, two squares wide, onto what burns below dot row `foot`"""
    a = art(213, (26, 1, 29, 3), (0, 1, 2))[:, 8:40].copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); hot = (r > 180) & (b < 60) & (g < 220) & (r > g + 40) & (np.abs(np.arange(32)[None] - 15.5) < 9); rock = ~hot & (np.maximum(np.maximum(r, g), b) > 24); c = recolour(a, glass); c[hot] = a[hot]; hole = ~hot & ~rock; c[hole] = (8, 0, 16, 255); keep = np.abs(np.arange(32) - 15.5) < 10; c[:, ~keep] = 0; ys = np.nonzero(hole.any(1) | hot.any(1))[0]; c[:max(0, ys[0] - 2)] = 0; over(low, c, int(x * 16), foot - 32)


def bowl():
    from stone_halls import LAMP, palace, trim; import old_hall as O
    q = np.zeros((44, 32, 4), np.uint8); foot = recolour(O.post(lambda a, l, s: (a, l, s)), lambda h, l, s: (.70, l * .62, .14))[-22:]; lamp = trim(palace(*LAMP)); w = foot.shape[1]
    for a, x, y in ((foot, (32 - w) // 2, 22), (lamp, 0, 4)): k = a[..., 3] > 0; q[y:y + a.shape[0], x:x + a.shape[1]][k] = a[k]
    return q


def pile():
    """three crates, one on two"""
    one = recolour(__import__('last_quays').item(D.CRATE), lambda h, l, s: (h, l * .78, s * .8)); y = np.nonzero(one[..., 3].any(1))[0]; one = one[y[0]:y[-1] + 1]; h, w = one.shape[:2]; q = np.zeros((h * 2 - 5, w * 2, 4), np.uint8)
    for x, z in ((w // 2, 0), (0, h - 5), (w, h - 5)): k = one[..., 3] > 0; q[z:z + h, x:x + w][k] = one[k]
    return q
