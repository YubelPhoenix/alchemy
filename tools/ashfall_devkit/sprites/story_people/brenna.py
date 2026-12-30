"""Brenna the smith on the map, from the author's own mugshot of her (30 December 2026): 129's figure, every pixel where it was, her hair pale blond with the long
lock at the side, her clothes magenta and pink with a gold collar, magenta eyes, and a leather apron over it, since she works at a fire. `brenna.py write` makes sprite 779."""
from rich import *
import rich
BLOND = [(88, 56, 40), (152, 104, 72), (208, 160, 112), (240, 208, 144), (248, 232, 184), (255, 248, 224)]
ROSE = [(56, 8, 40), (112, 16, 72), (160, 48, 104), (216, 88, 144), (248, 136, 184), (255, 200, 224)]
HIDE = [(40, 24, 16), (80, 48, 32), (120, 80, 48), (160, 112, 72), (192, 144, 96)]
DEEP = [(48, 8, 32), (88, 16, 56), (136, 32, 88), (176, 56, 112), (216, 96, 152)]
LOCK = [near((112, 56, 56)), near((224, 176, 112))]
def brenna():
    src = frames(a(129)); hands = [88, 95, 131, 137, 138, 144, 10]
    def plan(q, f):
        d = f % 3; y = lambda n: under(q, f, n); yellow = hue(q, 25, 70, .5); no = np.zeros((32, 32), bool)
        face = (y(7) & ~y(13) & (cols > 11) & (cols < 20) & ~yellow) if d == 0 else no
        hair = yellow & ~y(20) | ~y(8) | (~y(13) & ~face); skin = np.isin(q, hands) & y(13) & ((cols < 12) | (cols > 18) | (d == 1))
        boots = y(24) & (cols > 10) & (cols < 21)
        apron = y(15) & ~y(24) & ((cols > 12) & (cols < 19) if d == 0 else (cols > 18) & y(17) if d == 1 else no)
        return [(face, None), (hair, BLOND, .05, 1.), (skin, None), (boots, HIDE, .1, .7), (apron, HIDE, .1, .95), (y(13) & ~y(18), ROSE, .08, 1.0), (y(13), DEEP, .08, 1.0)]
    o = painted(src, plan); gold = [index(np.array(c)) for c in GOLD]; ink, eye = index(np.array((48, 16, 24.))), index(np.array((192, 40, 120.)))
    for f in range(FRAMES):
        t = top(o[f]); d = f % 3
        if d == 0:
            shut = f in (3, 6) or (o[f] == o[0]).all() is False and L[src[f, t+8, 15]] > 130
            for x in (15, 18):
                if not shut: o[f, t+8, x], o[f, t+9, x] = ink, eye
            for x, c in ((14, 3), (15, 4), (16, 5), (17, 4), (18, 3)): o[f, t+13, x] = gold[c]
            for x in range(13, 19): o[f, t+17, x] = gold[3 if x % 2 else 2]                          # the apron's string
        else:
            for x in range(32):
                if o[f, t+17, x] and int(src[f, t+17, x]) not in hands and L[o[f, t+17, x]] > 40: o[f, t+17, x] = gold[3 if x % 2 else 2]
        for y, x in np.argwhere(o[f] > 0):                                                                # greens and blues of the old dress and the hair's old edge
            h, s_, v = hsv(o[f, y, x])
            if 58 <= h <= 275 and s_ > .25: o[f, y, x] = LOCK[int(L[o[f, y, x]] > 110)] if y-t < 13 else index(np.array(DEEP[1 if L[o[f, y, x]] < 60 else 3]))
    return o
if __name__ == '__main__':
    o = brenna()
    if sys.argv[1:] == ['write']:
        from nereth_people import MOVES
        d, im = ROOT/'games/tbs/src/graphics/sprite', picture(a(120)); p = Image.fromarray(o.reshape(-1, 32).astype('uint8'), 'P'); p.putpalette(im.getpalette()); p.save(d/'spr_779.png')
        (d/'spr_779.tsv').write_text(''.join(f'anim\t{m}\n' for m in [*MOVES, *[MOVES[0]]*6]))
        import look; look.look(779)
    else: show([frames(a(129)), o, frames(a(129))], sys.argv[1])
