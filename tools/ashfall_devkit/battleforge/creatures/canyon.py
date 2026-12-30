"""Ropewalk Canyon's creatures, with every pose of their own, repainted: the cliff ape (the Lost Age's ape, gone white) and the frost trunk (its walking tree, from the violet forest).
Run with `write` to save the sheets; the picture goes to /tmp/play/y.png."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); from palettes import *
from drains import M, frames
VV.R.update(pelt=[(48, 48, 80), (120, 124, 160), (192, 200, 224), (248, 248, 248)], hide=[(24, 16, 48), (64, 48, 104), (112, 88, 152), (176, 152, 208)], bark=[(24, 20, 40), (72, 60, 96), (128, 112, 148), (200, 192, 216)],
            leaf=[(48, 16, 72), (104, 40, 136), (168, 88, 200), (232, 176, 248)], maw=[(72, 8, 24), (160, 32, 48), (224, 88, 88), (248, 184, 168)])


def ape(x, y, h, s, v, l):
    if 225 <= h < 250 and s > 170 and v > 215: return 'maw', l                   # its tongue
    if 110 <= h < 215: return 'hide', l * 1.02                                   # face, chest, hands and feet
    return 'pelt', l * 1.22 - 6


def trunk(x, y, h, s, v, l):
    if 60 <= h < 140 and s > 50: return 'leaf', l * 1.05
    if 28 <= h < 60 and v > 200 and s > 100: return None                         # and its
    return 'bark', l * 1.1


CANYON = (('ape', ape, 'cliff_ape'), ('treant', trunk, 'frost_trunk'))
if __name__ == '__main__':
    o = Image.new('RGB', (12 * 130, 2 * 130), (40, 36, 64))
    for r, (n, f, out) in enumerate(CANYON):
        w, F = frames(n); G = [recol(a, f) for a in F]
        for k, a in enumerate(G):
            q = np.array([VV.pal[i] if i < 224 else (0, 0, 0) for i in range(256)], np.uint8)[a]; o.paste(Image.fromarray(q).resize((128, 128), 0), (k * 130, r * 130), Image.fromarray(((a > 0) * 255).astype('uint8')).resize((128, 128), 0))
        if sys.argv[1:] == ['write']:
            im = Image.fromarray(np.vstack(G), 'P'); im.putpalette(Image.open(M + n + '.png').getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
    o.save('/tmp/play/y.png')
