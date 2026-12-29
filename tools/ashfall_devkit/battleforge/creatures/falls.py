"""The Cascade Grotto's creatures, with every pose of their own, repainted: the falls heron (the Lost Age's stork) and the grotto maw (its big-mouthed sea beast).
Run with `write` to save the sheets; the picture goes to /tmp/play/y.png."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); from palettes import *
from drains import M, frames
VV.R.update(plume=[(24, 20, 56), (80, 72, 128), (152, 144, 192), (232, 228, 248)], wing=[(40, 16, 72), (96, 48, 144), (160, 104, 208), (224, 184, 248)], leg=[(40, 24, 24), (112, 72, 56), (184, 136, 96), (240, 208, 160)],
            hide=[(16, 20, 44), (44, 56, 96), (92, 108, 152), (176, 188, 216)], spike=[(56, 8, 48), (136, 32, 104), (216, 88, 160), (248, 176, 216)], tongue=[(72, 16, 32), (152, 56, 72), (216, 120, 128), (248, 200, 200)])


def heron(x, y, h, s, v, l):
    if (h < 35 or h > 235) and s > 90: return 'leg', l
    if 130 <= h < 190 and s > 60: return 'wing', l * 1.05
    return 'plume', l


def maw(x, y, h, s, v, l):
    if (h < 22 or h > 240) and s > 110: return 'spike', l * 1.1
    if h >= 195 and s > 60: return 'tongue', l
    if 22 <= h < 60 and s > 70: return 'leg', l * 1.1
    return 'hide', l * 1.05


FALLS = (('stork', heron, 'falls_heron'), ('sea_beast', maw, 'grotto_maw'))
if __name__ == '__main__':
    o = Image.new('RGB', (12 * 130, 2 * 130), (40, 36, 64))
    for r, (n, f, out) in enumerate(FALLS):
        w, F = frames(n); G = [recol(a, f) for a in F]
        for k, a in enumerate(G):
            q = np.array([VV.pal[i] if i < 224 else (0, 0, 0) for i in range(256)], np.uint8)[a]; o.paste(Image.fromarray(q).resize((128, 128), 0), (k * 130, r * 130), Image.fromarray(((a > 0) * 255).astype('uint8')).resize((128, 128), 0))
        if sys.argv[1:] == ['write']:
            im = Image.fromarray(np.vstack(G), 'P'); im.putpalette(Image.open(M + n + '.png').getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
    o.save('/tmp/play/y.png')
