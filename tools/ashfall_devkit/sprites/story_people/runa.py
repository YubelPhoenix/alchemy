"""Runa on the map (sprite 792): the old hunter beside the notice board of Caer Vareth. 76's figure with her stick, every pixel where it was, in a leather coat, a grey wool shirt and a dark skirt. `runa.py write`."""
from rich import *
HIDE = [(40, 24, 16), (80, 48, 32), (120, 80, 48), (160, 112, 72), (200, 152, 104)]; WOOL = [(40, 40, 56), (80, 80, 96), (120, 120, 136), (168, 168, 176), (208, 208, 216)]; MOSS = [(16, 24, 24), (32, 48, 40), (48, 72, 56), (80, 104, 80)]
def runa():
    def plan(q, f):
        y = lambda n: under(q, f, n); stick = hue(q, 40, 62, .5) & ((cols > 19) if f % 3 == 0 else (cols < 12) if f % 3 == 2 else np.zeros((32, 32), bool))
        return [(~y(9), None), (stick, None), (hue(q, 300, 20, .2, .5) & y(9) & ~y(21) & ~hue(q, 5, 45, .1, .85), WOOL, .1), (hue(q, 45, 130, .4) & y(9), HIDE, .1, 1.05), (y(18) & hue(q, 0, 45, .4), MOSS, .1)]
    o = painted(frames(a(76)), plan); wood = [index(np.array(c, float)) for c in ((56, 32, 16), (120, 72, 32), (168, 112, 56))]
    for f in range(FRAMES):                                                       # she sits: three rows lower, her skirt over the edge of a box
        g = o[f].copy(); foot = np.nonzero(g.any(1))[0][-1]; s = np.zeros_like(g); s[3:foot+1] = g[:foot-2]; xs = np.nonzero(s[foot-3, 8:24])[0]+8; l, r = xs[0]-2, min(xs[-1]+2, l0+13 if (l0 := xs[0]-2) else 31)
        for y in range(foot-6, foot+1):
            for x in range(l, r+1):
                if s[y, x] == 0: s[y, x] = wood[0] if x in (l, r) or y == foot else wood[2] if y == foot-6 else wood[1]
        o[f] = s
    return o
if __name__ == '__main__':
    o = runa()
    if sys.argv[1:] == ['write']:
        from nereth_people import MOVES
        d, im = ROOT/'games/tbs/src/graphics/sprite', picture(a(120)); p = Image.fromarray(o.reshape(-1, 32).astype('uint8'), 'P'); p.putpalette(im.getpalette()); p.save(d/'spr_792.png')
        (d/'spr_792.tsv').write_text(''.join(f'anim\t{m}\n' for m in [*MOVES, *[MOVES[0]]*6]))
        import look; look.look(792)
    else: show([frames(a(76)), o], sys.argv[1])
