"""The two of Cinderpost on the map: the woman at the cookhouse (0x3c's figure, her hair dark and going grey, a sooty apron, sleeves of brown wool), and Ebba, Kaelen's little sister,
who digs (0x220's figure; Kaelen's fair hair in two tails under a miner's cap with a lamp on it, a grey work shirt, leather trousers, soot). Each an original figure, every pixel where it was. `cinderpost.py write` makes 793 and 794."""
from rich import *
from PIL import Image
HIDE = [(40, 24, 16), (80, 48, 32), (120, 80, 48), (160, 112, 72), (200, 152, 104)]; ASHEN = [(24, 24, 32), (56, 52, 60), (96, 92, 100), (144, 140, 144), (192, 188, 188)]
RUST = [(40, 16, 16), (88, 40, 32), (136, 68, 48), (176, 100, 72), (216, 144, 112)]; SOOT = [(56, 52, 56), (104, 100, 100), (152, 148, 144), (192, 188, 180), (224, 220, 212)]
SHIRT = [(24, 32, 40), (56, 68, 80), (88, 104, 116), (128, 144, 152), (176, 188, 192)]
OURS = lambda n: np.asarray(Image.open(ROOT/f'games/tbs/src/graphics/sprite/spr_{n:03d}.png'))[:32*FRAMES].reshape(-1, 32, 32)
def woman():
    def plan(q, f):
        y = lambda n: under(q, f, n); hair = hue(q, 318, 358, .2) & ~y(16) & ~((cols > 11) & (cols < 20) & y(6) if f % 3 == 0 else np.zeros((32, 32), bool)) | hue(q, 300, 20, .35) & ~y(9 if f % 3 == 0 else 13) & ~hue(q, 12, 40, .1, .6); apron = (V[q % 224] > .62) & (S_[q % 224] < .25) & y(14)
        skin = hue(q, 8, 48, .18) & (V[q % 224] > .6)
        return [(hair, ASHEN, .08, .85), (apron, SOOT, .1), (skin, None), (hue(q, 180, 265, .25) & y(10), RUST, .1), (hue(q, 0, 45, .4) & y(18), HIDE, .1)]
    o = painted(OURS(0x3c), plan); grey = [index(np.array(c, float)) for c in ASHEN[2:]]
    for f in range(FRAMES):                                                        # the shine in her hair was pink
        m = hue(o[f], 318, 22, .1, .5) & ~under(o[f], f, 12) if False else hue(o[f], 318, 22, .1, .5) & (rows < top(o)+12); m &= ~((cols > 11) & (cols < 20) & (rows > top(o)+4)) if f % 3 == 0 else (cols < 17) if f % 3 == 1 else True
        for y, x in np.argwhere(m): o[f, y, x] = grey[0 if V[o[f, y, x] % 224] < .7 else 1]
    return o
def ebba():
    def plan(q, f):
        y = lambda n: under(q, f, n); hair = (~y(8) | hue(q, 190, 260, .3) & ~y(14) | (V[q % 224] < .35) & ~y(14) & ((cols < 13) | (cols > 19) | (f % 3 > 0))) & ~hue(q, 8, 48, .15, .55); skin = hue(q, 8, 48, .15, .55) & (V[q % 224] > .6) & ~hair
        return [(hair, FAIR, .05), (skin, None), (hue(q, 280, 350, .05) & ~y(18), SHIRT, .1, 1.1), (y(12) & ~y(17), SHIRT, .1), (y(16), HIDE, .1)]
    o = painted(OURS(0x220), plan); cap = [index(np.array(c, float)) for c in ((40, 32, 32), (88, 64, 48), (136, 100, 72), (184, 144, 104))]; lamp = [index(np.array(c, float)) for c in ((168, 96, 24), (248, 224, 120), (255, 252, 216))]
    for f in range(FRAMES):
        t = top(o[f]); d = f % 3
        for y in range(t, t+4):                                                    # the cap sits where the top of her hair is
            xs = np.nonzero(o[f, y])[0]; xs = xs[(xs > (10 if d != 1 else 0)) & (xs < 22)]
            if len(xs):
                for x in range(xs[0], xs[-1]+1): o[f, y, x] = cap[0] if x in (xs[0], xs[-1]) or y == t else cap[3 if x < xs[0]+4 and y < t+3 else 2 if y < t+3 else 1]
        xs = np.nonzero(o[f, t+3])[0]; xs = xs[(xs > (10 if d != 1 else 0)) & (xs < 22)]; x = {0: (xs[0]+xs[-1])//2, 1: xs[0]+1, 2: None}[d]
        if x is not None:
            for dx in (0, 1): o[f, t+1, x+dx] = lamp[1]; o[f, t+2, x+dx] = lamp[2 if dx == 0 else 1]; o[f, t+3, x+dx] = lamp[0]
    return o
if __name__ == '__main__':
    W, E = woman(), ebba()
    if sys.argv[1:] == ['write']:
        from nereth_people import MOVES
        for n, o in ((793, W), (794, E)):
            d, im = ROOT/'games/tbs/src/graphics/sprite', picture(a(120)); p = Image.fromarray(o.reshape(-1, 32).astype('uint8'), 'P'); p.putpalette(im.getpalette()); p.save(d/f'spr_{n}.png')
            (d/f'spr_{n}.tsv').write_text(''.join(f'anim\t{m}\n' for m in [*MOVES, *[MOVES[0]]*6]))
    else: show([OURS(0x3c), W, OURS(0x220), E], sys.argv[1])
