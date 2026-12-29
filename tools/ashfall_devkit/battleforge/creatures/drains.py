"""The Undertow Cisterns' creatures, all with every pose of their own, repainted: Undertow (the Lost Age's water hydra), the drain urchin, the sluice crab and the
pipe snail (its larva). Run with `write` to save the sheets; the picture goes to /tmp/play/y.png."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); from palettes import *
M = 'games/tla/src/graphics/monster/'
VV.R.update(deep=[(8, 16, 40), (24, 56, 88), (56, 112, 144), (136, 192, 208)], belly=[(56, 48, 80), (128, 120, 144), (200, 192, 200), (248, 240, 232)], frill=[(56, 8, 72), (128, 32, 136), (200, 88, 200), (248, 176, 240)],
            slime=[(16, 32, 24), (40, 88, 64), (96, 152, 96), (184, 224, 152)], stone=[(24, 24, 40), (72, 72, 96), (136, 136, 152), (216, 216, 216)], spine=[(32, 8, 56), (88, 40, 120), (152, 96, 184), (224, 184, 240)])
def frames(n):
    im = Image.open(M + n + '.png'); w = im.width; a = np.asarray(im); return w, [a[k * w:k * w + w].copy() for k in range(im.height // w)]
def undertow(x, y, h, s, v, l):
    if s > 150 and (h < 12 or h > 235): return 'frill', l * 1.2                 # crests, and its eyes stay hot
    if 28 <= h < 60 and s > 90: return 'belly', l
    if 60 <= h < 120 and s > 80: return 'frill', l
    if 120 <= h < 145 and s > 110: return ('frill', l * .95) if y > 44 else ('deep', l * 1.15)   # its fin is violet, the light on its back is not
    if 145 <= h < 175 and s > 120: return 'frill', l * .7                       # the inside of its mouths
    return 'deep', l * 1.02
def urchin(x, y, h, s, v, l): return None if s < 60 else ('spine', l * .95 + (40 if (x * 7 + y * 3) % 5 == 0 and v > 200 else -25))
def crab(x, y, h, s, v, l):
    if 40 <= h < 100 and s > 90: return 'frill', l * 1.1                        # the eyes on their stalks
    if 120 <= h < 185 and s > 40: return 'stone', l * 1.1
    if (h < 40 or h > 225) and s > 60: return 'slime', l
def snail(x, y, h, s, v, l):
    if 10 <= h < 45 and s > 110: return 'slime', l * 1.05
    if v > 200: return 'stone', 225
    return 'spine', l * .9
def room(a, at):
    """One row less of its neck, so that the feelers end below the picture's edge."""
    b = a.copy(); b[1:at + 1] = a[:at]; b[0] = 0; return b
DRAINS = (('hydra', undertow, 'undertow'), ('urchin', urchin, 'drain_urchin'), ('blue_crab', crab, 'sluice_crab'), ('larva', snail, 'pipe_snail'))
if __name__ == '__main__':
    o = Image.new('RGB', (8 * 200, 4 * 200), (70, 62, 96))
    for r, (n, f, out) in enumerate(DRAINS):
        w, F = frames(n); G = [recol(a, f) for a in F]
        if out == 'pipe_snail': G = [room(a, 11) if k in (0, 4) else a for k, a in enumerate(G)]
        for k in range(8):
            a = G[k % len(G)]; q = np.array([VV.pal[i] if i < 224 else (0, 0, 0) for i in range(256)], np.uint8)[a]; z = 192 // w
            o.paste(Image.fromarray(q).resize((192, 192), 0), (k * 200, r * 200), Image.fromarray(((a > 0) * 255).astype('uint8')).resize((192, 192), 0))
        if sys.argv[1:] == ['write']:
            im = Image.fromarray(np.vstack(G), 'P'); im.putpalette(Image.open(M + n + '.png').getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
    o.save('/tmp/play/y.png')
