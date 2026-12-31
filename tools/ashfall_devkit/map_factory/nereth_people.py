"""The people of Nereth: new townspeople, so nobody below has a face from Weyard.

Each is a head from one Golden Sun or Lost Age townsperson on another's body. All townspeople share the
same 33 frames (front, side and back; standing, talking, nodding, walking), so a head fits a body in every
one. The body's cloth is dyed for a cold land without a sun; skin, hair, leather and outlines keep their
colours, and every pixel stays in the game's one actor palette.

Rule: no head may belong to somebody with a name (anyone with a portrait in either game).
`python3 nereth_people.py` writes the sprites; `sheet PATH` draws them in eight poses each."""
import sys, colorsys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import label
ROOT = Path(__file__).resolve().parents[3]
FIRST, FRAMES, SECOND = 531, 33, 564
def s(n): return 'tbs', n
def a(n): return 'tla', n
# A dye: hue, saturation x, value x.
SLATE, PLUM, WINE, MOSS, BLUE = (225, .8, .85), (275, .85, .85), (350, .95, .75), (160, .85, .7), (212, 1, .85)
# The row each sprite's body starts at in its first frame; 17 for most.
CHIN = {s(102): 19, s(103): 18, s(107): 19, s(168): 19, s(169): 19, a(106): 19, a(126): 19, a(127): 19, a(124): 19,
        a(112): 18, s(111): 18, a(125): 18, a(114): 16, a(118): 16, a(122): 16, a(128): 16}
# name, head, body, dye of warm cloth, dye of cool cloth, voice
PEOPLE = [
    ('PORTER', a(118), s(109), WINE, SLATE, 'MAN_1'), ('TRAVELER', a(114), s(134), SLATE, MOSS, 'YOUNG_MAN_1'),
    ('MILLER', s(119), a(118), PLUM, SLATE, 'MAN_1'), ('CLERK', s(117), s(156), MOSS, PLUM, 'MAN_1'),
    ('COOK', s(114), s(162), SLATE, PLUM, 'MAN_1'), ('GRANDFATHER', a(124), s(103), SLATE, PLUM, 'OLD_MAN_1'),
    ('LADY', a(120), s(120), PLUM, PLUM, 'WOMAN_1'), ('BAKER', a(122), s(106), WINE, WINE, 'WOMAN_1'),
    ('RED_HAIRED_WOMAN', s(162), a(120), SLATE, MOSS, 'WOMAN_1'), ('BRAIDED_WOMAN', a(128), s(115), MOSS, WINE, 'WOMAN_1'),
    ('GRANDMOTHER', a(125), s(128), PLUM, SLATE, 'WOMAN_1'), ('SEAMSTRESS', a(116), s(148), WINE, BLUE, 'WOMAN_1'),
    ('BOY', a(126), s(168), WINE, SLATE, 'BOY_1'), ('GIRL', a(127), s(169), PLUM, PLUM, 'GIRL_1'),
    ('FARM_BOY', a(106), s(107), SLATE, MOSS, 'BOY_1'), ('WEAVER', a(217), s(118), PLUM, PLUM, 'WOMAN_1'),
    ('BARD', a(210), s(108), None, PLUM, 'YOUNG_MAN_1'), ('WIDOW', a(117), s(125), WINE, WINE, 'WOMAN_1'),
    ('SAILOR', a(115), s(144), SLATE, SLATE, 'MAN_1'), ('RIGGER', s(133), s(124), MOSS, MOSS, 'MAN_1'),
    ('PILGRIM', a(113), s(166), PLUM, PLUM, 'OLD_MAN_1'), ('KEEPER', a(112), s(111), SLATE, SLATE, 'OLD_MAN_1'),
    ('REGISTRAR', s(164), s(113), PLUM, PLUM, 'OLD_MAN_1'), ('MAIDEN', a(138), s(120), MOSS, MOSS, 'WOMAN_1'),
    ('YOUNG_MAN', s(156), s(108), SLATE, SLATE, 'YOUNG_MAN_1'), ('GUARD', s(152), s(152), None, PLUM, 'MAN_1'),
    ('CAPTAIN', s(150), s(150), None, WINE, 'MAN_1')]
# Bleakwatch: Corvus, Maud and Wen, and the salt town's own (dressed in grey, bone and old rust).
SALT, RUST, BONE = (258, .35, 1.02), (14, .62, .72), (232, .22, 1.12)
SALT_FOLK = [
    ('CORVUS', s(117), s(113), SLATE, SLATE, 'MAN_1'), ('MAUD', a(116), a(120), RUST, SALT, 'WOMAN_1'), ('WEN', a(127), s(107), RUST, SALT, 'GIRL_1'),
    ('RAKER', s(114), s(124), SALT, SALT, 'MAN_1'), ('RAKER_WOMAN', a(122), s(148), BONE, RUST, 'WOMAN_1'), ('SALT_WARDEN', s(150), s(152), SALT, SALT, 'MAN_1'),
    ('SALT_SELLER', s(119), s(156), BONE, SLATE, 'MAN_1'), ('INNKEEPER', a(117), s(162), RUST, BONE, 'WOMAN_1'), ('OLD_RAKER', a(113), s(103), SALT, RUST, 'OLD_MAN_1')]
# The nine in the Weighhouse. Pell is Port Veylan's smith; the rest are the salt town's.
WEIGHED = [
    ('PELL', a(118), s(124), RUST, SLATE, 'MAN_1'), ('LOW_HOUSE_WOMAN', a(128), a(120), SALT, RUST, 'WOMAN_1'), ('WEIGHED_MAN', s(156), s(113), BONE, SALT, 'YOUNG_MAN_1'),
    ('WEIGHED_OLD_WOMAN', a(125), s(125), SALT, SALT, 'WOMAN_1'), ('WEIGHED_BOY', a(126), s(107), BONE, SLATE, 'BOY_1'), ('WEIGHED_RAKER', a(115), s(103), RUST, SLATE, 'MAN_1'),
    ('WEIGHED_MOTHER', s(162), s(148), SALT, BONE, 'WOMAN_1'), ('WEIGHED_OLD_MAN', a(124), s(156), SALT, RUST, 'OLD_MAN_1'), ('WEIGHED_GIRL', a(138), s(118), BONE, BONE, 'WOMAN_1')]
# Mirehaven: Tilly and Hobb, and Nan, whom Hobb pulled out of the mud.
MIRE_FOLK = [('TILLY', a(117), s(128), MOSS, RUST, 'WOMAN_1'), ('HOBB', a(112), s(166), MOSS, SALT, 'OLD_MAN_1'), ('NAN', a(122), s(118), RUST, MOSS, 'WOMAN_1'),
             ('HARROW_MOTHER', s(111), a(123), RUST, SALT, 'WOMAN_1')]          # and Harrow's mother, from Bleakwatch
# Deep Berth: the harbour mistress, the woman with half a path, and the harbour's own (tarred canvas, rope and faded sea-green).
TIDE, TAR, ROPE, THIRD = (182, .55, .78), (20, .5, .5), (44, .3, 1.05), 608
BERTH_FOLK = [
    ('TALIA', a(120), s(148), (356, .8, .72), TAR, 'WOMAN_1'), ('BERIT', a(128), s(118), TIDE, ROPE, 'WOMAN_1'), ('BERTH_INNKEEPER', s(114), s(156), TIDE, TAR, 'MAN_1'),
    ('BERTH_SELLER', a(125), s(162), ROPE, TIDE, 'WOMAN_1'), ('BERTH_SMITH', a(118), s(119), TAR, TAR, 'MAN_1'), ('BOATMAN', a(115), s(166), ROPE, TIDE, 'MAN_1'),
    ('LAMP_GIRL', a(127), s(168), ROPE, TIDE, 'GIRL_1'), ('LAMP_MOTHER', s(162), a(123), TIDE, TIDE, 'WOMAN_1'), ('LOCK_WORKER', s(119), s(124), TAR, TIDE, 'MAN_1'),
    ('LOCK_WORKER_OLD', a(113), s(124), ROPE, TAR, 'OLD_MAN_1'), ('LOCK_WORKER_YOUNG', s(156), s(103), TIDE, TAR, 'YOUNG_MAN_1'), ('PUMP_MAN', s(133), s(113), TAR, ROPE, 'MAN_1')]
# The Shoal-Market: the put-out, in what the hole gave back (bleached sailcloth, driftwood, one good colour each).
DRIFT, SAIL, FOURTH = (30, .4, .95), (205, .3, 1.1), 620
SHOAL_FOLK = [('SHOAL_SELLER', a(116), s(118), (12, .8, .85), DRIFT, 'WOMAN_1'), ('SHOAL_CART_MAN', s(133), s(156), SAIL, SLATE, 'MAN_1'), ('SHOAL_WOMAN', a(128), a(123), DRIFT, MOSS, 'WOMAN_1'),
              ('SHOAL_BOY', a(106), s(168), SAIL, RUST, 'BOY_1'), ('SHOAL_OLD_MAN', a(124), s(166), DRIFT, SAIL, 'OLD_MAN_1')]
# The Sunken Lockworks: the shift behind the bars, the girl who cooks for them, and the overseer.
WET, IRON, FIFTH = (200, .45, .7), (215, .15, .75), 625
LOCK_FOLK = [('ELIN', a(138), s(125), (32, .55, 1.0), WET, 'WOMAN_1'), ('DRESK', s(150), s(156), (352, .9, .6), IRON, 'MAN_1'), ('LOCK_MAN', a(118), s(103), WET, TAR, 'MAN_1'),
             ('LOCK_WOMAN', a(122), s(119), IRON, WET, 'WOMAN_1'), ('LOCK_BROTHER', s(133), s(119), TAR, IRON, 'MAN_1'), ('LOCK_GREYBEARD', a(112), s(124), WET, IRON, 'OLD_MAN_1'), ('LOCK_LAD', s(156), a(118), IRON, TAR, 'YOUNG_MAN_1'),
             ('LOCK_HAULER', a(115), s(119), WET, IRON, 'MAN_1'), ('LOCK_MASON', s(114), s(103), IRON, WET, 'MAN_1'), ('LOCK_COUSIN', a(128), s(124), TAR, WET, 'WOMAN_1'), ('LOCK_MATE', s(117), a(118), TAR, IRON, 'MAN_1')]
MOVES = ['frame 0 4, hold', 'frame 0 120, frame 3 5, frame 0 6, frame 3 5, frame 0 80, frame 12 120, frame 0 80, loop',
         'frame 30 7, frame 15 7, frame 18 7, frame 21 7, frame 24 7, frame 27 7, loop', 'frame 6 16, play 1',
         'frame 9 7, frame 0 6, frame 12 7, frame 0 6, frame 9 7, frame 0 6, frame 12 7, frame 0 10, play 1']

def picture(k): return Image.open(ROOT/f'games/{k[0]}/src/graphics/sprite/spr_{k[1]:03}.png')
# The Trench: Osk, whose wife was in the town.
SIXTH = 646
TRENCH_FOLK = [('OSK', s(114), s(103), (28, .55, .72), TIDE, 'MAN_1')]
# Lethe of Vaelen's guard, as she comes to the Shoal-Market: Tess, wet, in somebody else's dress. Her hair is as fair as it is in battle.
HIDDEN, SEVENTH = [('TESS', a(120), s(120), SALT, SALT, 'GIRL_1')], 652

# The Last Quays: those who stayed up the hill, in tarred canvas and what sailcloth they had left.
PITCH, KELP, EIGHTH = (212, .3, .62), (150, .45, .7), 654
QUAY_FOLK = [('CASSIAN', s(164), s(166), (262, .5, .62), PITCH, 'OLD_MAN_1'), ('QUAY_MAN', a(118), s(144), KELP, PITCH, 'MAN_1'), ('QUAY_FISHER', a(113), s(119), ROPE, KELP, 'OLD_MAN_1'),
             ('QUAY_BOY', a(126), a(106), RUST, PITCH, 'BOY_1'), ('QUAY_INNKEEPER', a(122), s(162), (8, .7, .8), PITCH, 'WOMAN_1'), ('QUAY_SELLER', s(119), s(108), KELP, ROPE, 'MAN_1'),
             ('QUAY_BROTHER', s(133), s(103), PITCH, TIDE, 'MAN_1'), ('QUAY_GRANDMOTHER', a(125), s(120), TAR, KELP, 'WOMAN_1'), ('QUAY_GIRL', a(127), a(120), KELP, TIDE, 'GIRL_1'),
             # the Lower Quays: Cassian's daughter, Mrs. Hale and the boy who can touch the ceiling
             ('TAMSIN', a(217), s(115), (262, .5, .8), TAR, 'WOMAN_1'), ('MRS_HALE', a(125), s(148), (12, .6, .8), KELP, 'WOMAN_1'), ('LOWER_BOY', a(106), s(107), KELP, ROPE, 'BOY_1')]

# High-Roost: those who bought a dry place, and one who sold his.
NINTH = 692
ROOST_FOLK = [('ROOST_MAN', s(114), s(124), KELP, PITCH, 'MAN_1'), ('ROOST_GIRL', a(127), s(107), (28, .5, .8), KELP, 'GIRL_1'), ('ROOST_BUYER', a(128), s(162), (262, .5, .8), ROPE, 'WOMAN_1'), ('ROOST_BIRD_MAN', a(112), s(156), ROPE, SAIL, 'OLD_MAN_1'), ('ROOST_RING_WOMAN', a(116), s(148), PITCH, (8, .6, .8), 'WOMAN_1'), ('ROOST_WATCHER', s(156), s(144), TAR, TIDE, 'YOUNG_MAN_1'), ('ROOST_BOY', a(126), s(168), SAIL, KELP, 'BOY_1')]

# Reedhaven: those who would not put their names in the bowl, in what they carried down the hill; the boatbuilder is tarred to the elbows.
TENTH = 710
HAVEN_FOLK = [('BRAM', a(115), s(113), TAR, (28, .5, .7), 'MAN_1'), ('HAVEN_MAN', a(118), s(156), (356, .7, .7), KELP, 'MAN_1'), ('HAVEN_CHILD', a(126), s(107), ROPE, TIDE, 'BOY_1'),
              ('HAVEN_COOK', s(162), s(118), KELP, DRIFT, 'WOMAN_1'), ('HAVEN_HELPER', s(156), s(119), DRIFT, PITCH, 'YOUNG_MAN_1'), ('HAVEN_OLD_WOMAN', a(125), a(123), (262, .5, .8), TAR, 'WOMAN_1')]
# The bridge in the Cascade Grotto: a family on its way to Namaris, in everything they own.
ELEVENTH = 717
BRIDGE_FOLK = [('BRIDGE_MOTHER', a(117), s(162), (28, .5, .8), (262, .5, .8), 'WOMAN_1'), ('BRIDGE_GIRL', a(127), s(168), TIDE, ROPE, 'GIRL_1'), ('BRIDGE_MAN', s(133), s(119), (28, .55, .72), TIDE, 'YOUNG_MAN_1')]

# The hunts: Odda, who pays for them, in her husband's coat; and the carter of the Eldermere road.
TWELFTH = 725
HUNT_FOLK = [('ODDA', a(120), s(156), MOSS, TAR, 'WOMAN_1'), ('CARTER', a(118), s(133), RUST, DRIFT, 'MAN_1')]

# Duskwatch: marble people, in ivory, wine and gold that has been mended.
THIRTEENTH, IVORY, GOLD, WINE_D = 727, (40, .35, 1.12), (42, .75, .95), (345, .75, .78)
DUSK_FOLK = [('DUSK_WOMAN', a(116), s(125), WINE_D, IVORY, 'WOMAN_1'), ('DUSK_MAN', s(133), s(156), GOLD, WINE_D, 'MAN_1'), ('DUSK_GUARD', s(152), s(113), IVORY, WINE_D, 'YOUNG_MAN_1'), ('DUSK_INNKEEPER', a(122), s(148), IVORY, GOLD, 'WOMAN_1')]

# Cinderpost: miners, in work shirts and leather, soot over all of it.
FOURTEENTH, ASH, HIDE = 796, (240, .2, .7), (24, .6, .75)
CINDER_FOLK = [('CINDER_MINER', s(114), s(119), ASH, HIDE, 'MAN_1'), ('CINDER_WOMAN_MINER', a(122), s(124), HIDE, ASH, 'WOMAN_1'), ('CINDER_LAD', s(156), s(103), HIDE, ASH, 'YOUNG_MAN_1'), ('CINDER_OLD_MINER', a(124), a(118), ASH, PITCH, 'OLD_MAN_1')]

def frames(k): return np.asarray(picture(k))[:32*FRAMES].reshape(FRAMES, 32, 32)
def top(f): return np.nonzero(f.any(1))[0][0]

def dye(px, pal, warm, cool):
    lut = np.arange(256)
    for i in np.unique(px):
        if i == 0: continue
        h, sat, v = colorsys.rgb_to_hsv(*(pal[i]/255)); h *= 360
        if sat < .28 or v < .22 or 8 <= h <= 47: continue          # outline, white, grey; skin, hair, leather
        to = cool if 75 <= h <= 300 else warm
        if to is None: continue
        want = np.array(colorsys.hsv_to_rgb(to[0]/360, min(1, sat*to[1]), v*to[2]))*255
        lut[i] = 1+int((((pal[1:224]-want)*[.55, .75, .45])**2).sum(1).argmin())
    return lut[px].astype('uint8')

def person(head, body, warm, cool, pal):
    H, B = frames(head), dye(frames(body), pal, warm, cool)
    if head == body: return B.reshape(-1, 32)
    for f in (3, 4, 5, 12, 13, 14): B[f] = B[f % 3]                  # a blink and a look aside are the head's: the body stands still
    tall, drop = CHIN.get(head, 17)-top(H[0]), CHIN.get(body, 17)-top(B[0]); out = B.copy()
    for f in range(FRAMES):
        neck = top(B[f])+drop; o = out[f]; o[:neck] = 0
        for y in range(tall):
            Y = neck-tall+y
            if 0 <= Y < 32: r = H[f][top(H[f])+y]; o[Y] = np.where(r > 0, r, o[Y])
        n, k = label(o > 0, np.ones((3, 3)))                          # the end of the body's own old plait, left hanging in the air
        if k > 1: o[n != 1+np.bincount(n.ravel())[1:].argmax()] = 0
    return out.reshape(-1, 32)

def made():
    im = picture(a(120)); flat = im.getpalette(); pal = np.array(flat[:672]).reshape(-1, 3)
    for n, (name, head, body, warm, cool, voice) in [*enumerate(PEOPLE, FIRST), *enumerate(SALT_FOLK + WEIGHED + MIRE_FOLK, SECOND), *enumerate(BERTH_FOLK, THIRD), *enumerate(SHOAL_FOLK, FOURTH), *enumerate(LOCK_FOLK, FIFTH), *enumerate(TRENCH_FOLK, SIXTH), *enumerate(HIDDEN, SEVENTH), *enumerate(QUAY_FOLK, EIGHTH), *enumerate(ROOST_FOLK, NINTH), *enumerate(HAVEN_FOLK, TENTH), *enumerate(BRIDGE_FOLK, ELEVENTH), *enumerate(HUNT_FOLK, TWELFTH), *enumerate(DUSK_FOLK, THIRTEENTH), *enumerate(CINDER_FOLK, FOURTEENTH)]:
        px = person(head, body, warm, cool, pal)
        if name == 'ELIN':                                            # fair hair: Cale said so
            for dark, fair in ((219, 11), (36, 11), (59, 94), (51, 59), (58, 66)): px = np.where(px == dark, fair, px).astype(np.uint8)
        if name == 'TESS':
            q = px.reshape(-1, 32, 32); H = frames(head)
            for f in range(FRAMES):
                n0 = top(q[f])
                for dark, fair in ((217, 211), (218, 51), (13, 59), (219, 59), (220, 102), (45, 51), (46, 59), (51, 59), (52, 102)): q[f][n0:n0+15] = np.where(q[f][n0:n0+15] == dark, fair, q[f][n0:n0+15])
        o = Image.fromarray(px, 'P'); o.putpalette(flat); yield n, name, voice, o

if __name__ == '__main__':
    if sys.argv[1:2] == ['sheet']:
        o = Image.new('RGB', (9*100, 16*100), (80, 80, 110))
        for i, (n, name, voice, im) in enumerate(made()):
            for j, f in enumerate((0, 16)):
                c = im.crop((0, f*32, 32, f*32+32)); m = Image.fromarray(np.uint8(np.asarray(c) > 0)*255).resize((96, 96), 0)
                o.paste(c.convert('RGB').resize((96, 96), 0), ((i % 9)*100, (i//9*2+j)*100), m)
        o.save(sys.argv[2])
    else:
        d = ROOT/'games/tbs/src/graphics/sprite'
        # Alderwatch's carpenter and record keeper, who had Iodem's face.
        im = picture(a(120)); pal = np.array(im.getpalette()[:672]).reshape(-1, 3)
        o = Image.fromarray(person(s(109), s(119), MOSS, MOSS, pal), 'P'); o.putpalette(im.getpalette()); o.save(d/'spr_073.png')
        (d/'spr_073.tsv').write_text(''.join(f'anim\t{m}\n' for m in MOVES+[MOVES[0]]*6))
        for n, name, voice, im in made():
            im.save(d/f'spr_{n}.png'); (d/f'spr_{n}.tsv').write_text(''.join(f'anim\t{m}\n' for m in MOVES+[MOVES[0]]*6))
