"""What lives in Namaris, with every pose of the Lost Age's own, repainted: the snow jackal and the rime vulture (its open ground), the thicket imp (the violet forest),
the choir knight (the cathedral), the slag scorpion and the stoker (the Mirror-Foundry). Run with `write` to save the sheets; the picture goes to /tmp/play/y.png."""
import sys; sys.path.insert(0, __import__('os').path.dirname(__file__)); from palettes import *
from drains import M, frames, room
VV.R.update(snow=[(56, 64, 104), (128, 144, 184), (200, 216, 240), (248, 248, 248)], slate=[(16, 24, 48), (48, 64, 104), (88, 112, 152), (152, 176, 208)], rime=[(24, 64, 104), (64, 136, 184), (144, 208, 232), (232, 248, 248)],
            plum=[(24, 8, 40), (72, 32, 96), (128, 72, 160), (200, 144, 224)], moss=[(16, 32, 32), (40, 80, 72), (88, 144, 112), (168, 208, 160)], gilt=[(72, 40, 16), (152, 96, 24), (224, 168, 56), (248, 232, 152)],
            iron=[(16, 16, 24), (56, 56, 72), (104, 104, 120), (176, 176, 184)], ember=[(96, 16, 8), (208, 64, 8), (248, 144, 24), (248, 232, 120)], soot=[(24, 16, 24), (72, 56, 64), (128, 104, 104), (192, 168, 160)], leather=[(32, 16, 16), (88, 48, 32), (144, 88, 56), (208, 152, 104)], tongue=[(72, 8, 24), (160, 32, 48), (224, 88, 88), (248, 184, 168)])
def jackal(x, y, h, s, v, l):
    if 110 <= h < 200 and s > 110 and v > 120: return 'rime', l * 1.2            # its eye
    if (h < 6 or h > 235) and s > 170 and v > 150: return 'tongue', l
    return ('slate', l * 1.1) if l < 92 else ('snow', l * 1.02)
def vulture(x, y, h, s, v, l):
    if (h < 14 or h > 215) and s > 60: return 'tongue', l
    if 140 <= h < 215 and s > 50: return 'slate', l * 1.1
    if v > 215 and s > 120: return 'rime', l * 1.05                              # ruff and wing edges
    return ('slate', l * 1.08) if l < 120 else ('rime', l * .9)
def imp(x, y, h, s, v, l):
    if (h < 12 or h > 225) and s > 110: return 'plum', l * 1.15                  # shield, shoulders
    if 55 <= h < 130 and s > 40: return 'leather', l
    if 18 <= h < 55 and s > 50: return 'moss', l * 1.05                          # its hide
    return None
def knight(x, y, h, s, v, l):
    if 14 <= h < 50 and s > 90: return 'gilt', l
    if s > 90 and (h > 200 or h < 14): return 'plum', l * 1.15                   # plume and lining
    return ('slate', l * .95) if l < 205 else ('snow', l * .9)
def scorpion(x, y, h, s, v, l):
    if 110 <= h < 215 and s > 60: return 'ember', l * 1.35                       # its eyes, and between the plates
    if (12 <= h < 48) and v > 150 and s > 90: return 'ember', l * 1.12           # the tail and its glow
    if v > 225 and s < 60: return 'soot', l
    return 'iron', l * 1.12
def stoker(x, y, h, s, v, l):
    if 140 <= h < 215 and s > 40: return 'iron', l * 1.05                        # what is left of its wings
    if 28 <= h < 60 and s > 60: return 'gilt', l
    if h < 28 and s > 90 and v < 190: return 'leather', l * 1.1                  # its legs
    if v > 225 and s < 70: return 'ember', l * 1.02
    return 'soot', l * 1.02
BEASTS = (('jackal', jackal, 'snow_jackal'), ('vulture', vulture, 'rime_vulture'), ('jester_imp', imp, 'thicket_imp'), ('white_knight', knight, 'choir_knight'), ('scorpion', scorpion, 'slag_scorpion'), ('pink_brute', stoker, 'stoker'))
ORDER = {'white_knight': (6, 7, 8, 9, 10, 11, 0, 1, 2, 3, 4, 5)}                 # waiting first, then the blow, as the others have it


def clear(a):
    """No picture runs into its frame's edge: one row or column less, where there is the most of it."""
    if (a[0] > 0).sum() >= 4: a = room(a, 40)
    if (a[:, 0] > 0).sum() >= 4: a = room(a.T, 14).T
    if (a[:, -1] > 0).sum() >= 4: a = room(a[:, ::-1].T, 14).T[:, ::-1]
    return a


if __name__ == '__main__':
    o = Image.new('RGB', (12 * 130, 6 * 130), (92, 92, 128))
    for r, (n, f, out) in enumerate(BEASTS):
        w, F = frames(n); G = [clear(recol(F[k], f)) for k in ORDER.get(n, range(len(F)))]
        for k, a in enumerate(G[:12]):
            q = np.array([VV.pal[i] if i < 224 else (0, 0, 0) for i in range(256)], np.uint8)[a]; o.paste(Image.fromarray(q).resize((128, 128), 0), (k * 130, r * 130), Image.fromarray(((a > 0) * 255).astype('uint8')).resize((128, 128), 0))
        if sys.argv[1:] == ['write']:
            im = Image.fromarray(np.vstack(G), 'P'); im.putpalette(Image.open(M + n + '.png').getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
    o.save('/tmp/play/y.png')
