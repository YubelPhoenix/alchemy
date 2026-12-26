"""Vaelen's guard on the map, in what they wear in battle (the author, 26 December 2026: "make sure the overworld sprites are fine"; until then two soldiers with spears stood in for Achlys and Nemesis).
Each is a different figure of the games' own, dyed. guards_map.py SHEET.png | write"""
import rich; from rich import *
CREAM = [(136, 72, 48), (192, 136, 88), (224, 176, 112), (240, 208, 152), (248, 224, 176), (255, 248, 224)]
TAN = [(48, 24, 16), (96, 48, 40), (136, 72, 48), (184, 112, 56), (224, 176, 112)]
BLOOD = [(56, 0, 0), (112, 0, 0), (168, 0, 0), (216, 16, 16), (248, 64, 64)]
STEEL = [(24, 24, 32), (64, 64, 72), (112, 112, 120), (168, 168, 176), (216, 216, 224), (252, 252, 255)]
IRON = [(8, 8, 12), (24, 24, 28), (48, 48, 54), (80, 80, 88), (128, 128, 136)]
def nemesis():
    """153, whole: red hair, everything else black, and the red cape"""
    return looks(painted(frames(a(153)), of153(BLOOD, IRON, BLOOD, BLOOD, IRON)), (56, 112, 216))
def achlys():
    """Saturos's own armour and cape from The Broken Seal, in white and tan, under straight pale hair"""
    h = looks(painted(frames(a(153)), of153(CREAM, WHITE, WHITE, CREAM, WHITE)), (112, 112, 0)); b = frames(('tbs', 32))
    b = painted(b, lambda q, f: [(hue(q, 0, 60, .2, .6), None), (hue(q, 0, 70, .2), TAN, .2, 1.1), (under(q, f, 23), STEEL, .1, 1.1), ((cols > 12) & (cols < 19) & under(q, f, 13), TAN, .1, 1.1), (q > 0, WHITE, .1, 1.05)])
    def fall(f):
        d = f % 3; q = h[f]; return np.zeros((32, 32), bool) if d == 0 else (cols < 13) & (rows < top(q)+17) if d == 1 else (rows < top(q)+16)
    return onto(h, b, 15, 15, fall)
def bob():
    """160's figure with short fair hair: hers in both her lives"""
    def plan(q, f):
        green = hue(q, 62, 200, .06) & ~under(q, f, 14); return [(green, FAIR, 0), (hue(q, 0, 60, .1, .3) & ~under(q, f, 13), SKIN, .12, 1.05), (hue(q, 0, 60, .1) & under(q, f, 13), None), (hue(q, 200, 260, .4), IRON, .1, 1.1), (under(q, f, 13), STEEL, .1, 1.1)]
    return painted(frames(a(160)), plan)
def lethe():
    """out of her borrowed dress: 160's tunic and boots in white and steel, with gold at the hem"""
    o = bob()
    for f in range(FRAMES):
        t = top(o[f])
        for x in range(32):
            ys = [y for y in range(t+13, 32) if o[f, y, x] and L[o[f, y, x]] > 200]
            if len(ys) > 3: o[f, ys[-1], x] = index(np.array((232, 176, 56), float))
    return o
def tess():
    """the same head on the grey dress somebody lent her (her hair was specked from the side and behind)"""
    return onto(bob(), frames(('tbs', 652)), 16, 16, lambda f: np.zeros((32, 32), bool))
ALL = {666: achlys, 667: nemesis, 668: lethe, 652: tess}
EYE = {667: (56, 112, 216), 666: (112, 112, 0)}
if __name__ == '__main__':
    if sys.argv[1:] == ['write']:
        from nereth_people import MOVES
        d, im = ROOT/'games/tbs/src/graphics/sprite', picture(a(120))
        for n, f in ALL.items():
            s = f(); s = still(s, EYE[n]) if n in EYE else s; o = Image.fromarray(s.reshape(-1, 32).astype('uint8'), 'P'); o.putpalette(im.getpalette()); o.save(d/f'spr_{n}.png'); (d/f'spr_{n}.tsv').write_text(''.join(f'anim\t{m}\n' for m in [*MOVES, *[MOVES[0]]*6]))
    else: show([f() for f in ALL.values()], sys.argv[1])
