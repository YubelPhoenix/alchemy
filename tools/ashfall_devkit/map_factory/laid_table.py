#!/usr/bin/env python3
"""The hall with the laid table: where Vaelen and Maelis are first seen (scene/laid_table.inc).

The walls, floor, lamps and carpet are the Lost Age's palace (map 191, the hall over the stairs), in ivory and wine; the stairwell is
floored over and the room made deeper. The table is that palace's gold one, its middle repeated; the plates, cards, candles and chairs are
drawn here. The far chairs belong to the floor's layer and the table to the next, so somebody drawn between the two is sitting down.
"""
import argparse
import colorsys
import numpy as np
from PIL import Image
from tla_import import MAPS
from tla_rooms import Room
from bleakwatch_rooms import picture

N, ART, NAME = 191, 'fab_laid_table', 'Field_FabLaidTable'
# in squares of the finished room: the table's first column, how many squares long, and its back row
LEFT, LONG, TOP = 4, 10, 7
PLACES, PITCH, EDGE = 3, 48, 32                      # each side, how far apart, and the first one's middle: room to walk in between two chairs
OWN, SEATS = 9, 11                                   # palette rows: the table with everything on it; the far chairs and the floor round them
WHITE, PALE, GREY, WINE, DEEP, FLAME, INK = 9, 10, 11, 12, 13, 14, 15


def colour(row, k, c):
    """Ivory walls and a warm floor, all lamplight; the red of the carpet goes to wine."""
    if row == OWN and k >= WHITE:
        return {WHITE: (248, 248, 240), PALE: (216, 208, 208), GREY: (160, 144, 152), WINE: (176, 32, 64), DEEP: (104, 16, 48), FLAME: (248, 240, 144), INK: (64, 32, 40)}[k]
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in c))
    if row in (6, 7, 8) and 9 <= k <= 14:
        h, l, s = (h + (.96 if k < 13 else .985)) % 1 if k < 13 else .985, l * .72, s * .72
    elif row in (9, 10):
        return [88, 40, 32] if row == 10 and k == 15 else [int(v) for v in c]
    elif .72 < h < .97:                              # the floor's violets: rose stone
        h, l, s = .04, l * .94, s * .62
    elif .55 < h <= .72:                             # the blue edges: old gold
        h, l, s = .1, l * .88, s * .62
    else:                                            # the green-grey faces: ivory
        h, l, s = .11, min(1, l * 1.05), s * .5 + .2
    return [min(248, int(round(v * 31)) * 8) for v in colorsys.hls_to_rgb(h, max(0, min(1, l)), max(0, min(1, s)))]


def sheet(f):
    a = np.array(Image.open(f)) & 15
    return a.reshape(a.shape[0] // 8, 8, a.shape[1] // 8, 8).swapaxes(1, 2).reshape(512, 8, 8)


def stamp(im, x, y, rows, key):
    for j, r in enumerate(rows):
        for i, c in enumerate(r):
            if c != ' ':
                im[y + j, x + i] = key[c]


KEY = {'W': WHITE, 'p': PALE, 'g': GREY, 'r': WINE, 'd': DEEP, 'f': FLAME, 'k': INK, 'Y': 1, 'y': 2, 'o': 3, 'b': 5, 'n': 7, 'm': 8}
PLATE = ('   WWWWWW   ', ' WWWppppWWW ', 'WWppWWWWppWW', 'WWpWWWWWWpgW', ' gWWppppWWg ', '   gggggg   ')
CARD = (' WWWWWW ', ' WnnnnW ', 'pWWWWWWp', 'nnnnnnnn')
CUP = (' yYy ', ' ooo ', '  b  ', ' nnn ')
CANDLE = ('   f   ', '  fWf  ', '   f   ', '   W   ', '   W   ', '  pWp  ', ' yYYYo ', '  nbn  ')
# A far chair, seen from the front: high back, round crest, two posts, padded in wine.
CHAIR = ('  kk     kkkk     kk  ',
         ' kYok  kkYYyykk  kYok ',
         ' kook kYYyyyyook kook ',
         ' kkkkkYyyoWWoyyokkkkk ',
         'kYyokYyoRrrrrdoyokYyok',
         'kYobkyoRrrrrrrdoykYobk',
         'kYobkyRrrrrrrrrdykYobk',
         'kYobkyRrrrrrrrrdykYobk',
         'kYobkyRrrdrrdrrdykYobk',
         'kYobkyRrrrrrrrrdykYobk',
         'kYobkyRrrrrrrrrdykYobk',
         'kYobkyRrrrrrrrrdykYobk',
         'kYobkyRrdrrrrdrdykYobk',
         'kYobkyRrrrrrrrrdykYobk',
         'kYobkyRrrrrrrrrdykYobk',
         'kYobkyRrrrrrrrrdykYobk',
         'kYobkyRrrdrrdrrdykYobk',
         'kYobkyRrrrrrrrrdykYobk',
         'kYobkyRrrrrrrrrdykYobk',
         'kYobkyrrrrrrrrddykYobk',
         'kYobkyrrdrrrrdddykYobk',
         'kYobkydddddddddoykYobk',
         'kYobkoooooooooookkYobk',
         'YYyookkkkkkkkkkkkYYyoo',
         'yooobkRRrrrrrrddkyooob',
         'kbbbkRrrrrrrrrrddkbbbk',
         ' kobkrrrrrrrrrdddkobk ',
         ' kobkddddddddddddkobk ',
         ' kobkoooooooooobbkobk ',
         ' kobkkkkkkkkkkkkkkobk ',
         ' kobk            kobk ',
         ' kkkk            kkkk ')
# A near chair, from behind: the carved back.
REAR = ('  kk     kkkk     kk  ',
        ' kYok  kkYYyykk  kYok ',
        ' kook kYYyyyyook kook ',
        ' kkkkkYyyooooyyokkkkk ',
        'kYyokYyokkkkkkoyokYyok',
        'kYobkyokrrrrrrkoykYobk',
        'kYobkyokrrddrrkoykYobk',
        'kYobkyokrdYYdrkoykYobk',
        'kYobkyokrdyodrkoykYobk',
        'kYobkyokrrddrrkoykYobk',
        'kYobkyokrrrrrrkoykYobk',
        'kYobkyokrrrrrrkoykYobk',
        'kYobkyokddddddkoykYobk',
        'kYobkyyokkkkkkoyykYobk',
        'kYobkooooooooooookYobk',
        'kYobkbbbbbbbbbbbbkYobk',
        'kYobkkkkkkkkkkkkkkYobk',
        ' kobk            kobk ',
        ' kobk            kobk ',
        ' kobk            kobk ',
        ' kkkk            kkkk ')


def table(p):
    """The palace's gold table drawn out to ten squares and laid, with the near chairs against it: palette numbers, five squares deep."""
    tiles = np.concatenate([sheet(f) for f in p.files[1:4]])
    first = p.header[9] * 512 - 512
    def square(q):
        o = np.zeros((16, 16), int)
        for k, e in enumerate(q):
            o[k // 2 * 8:k // 2 * 8 + 8, k % 2 * 8:k % 2 * 8 + 8] = tiles[first + (e & 1023)]
        return o
    left = np.vstack([square((0x92c8, 0x92c9, 0x92e8, 0x92e9)), square((0x9308, 0x9309, 0x9328, 0x9329))])
    right = np.vstack([square((0x92ce, 0x92cf, 0x92ee, 0x92ef)), square((0x930e, 0x930f, 0x932e, 0x932f))])
    middle = np.hstack([left[:, 8:], right[:, :8]])
    im = np.zeros((64, LONG * 16), int)
    im[:32] = np.hstack([left, *[middle] * (LONG - 2), right])
    for i in range(PLACES):
        x = EDGE + i * PITCH
        stamp(im, x - 6, 2, PLATE, KEY); stamp(im, x - 4, 9, CARD, KEY); stamp(im, x + 8, 3, CUP, KEY)
        stamp(im, x - 6, 16, PLATE, KEY); stamp(im, x + 8, 15, CUP, KEY)
        stamp(im, x - 11, 24, REAR, KEY)
    for i in (1, 2):
        stamp(im, EDGE + i * PITCH - 27, 5, CANDLE, KEY)
    return im


GOLDS = {'k': (56, 24, 32), 'Y': (248, 224, 96), 'y': (240, 176, 32), 'o': (200, 120, 40), 'b': (136, 72, 48), 'R': (216, 72, 88), 'r': (176, 32, 64), 'd': (104, 16, 48), 'W': (248, 248, 240)}


def seats(p, tiles):
    """The far chairs, on the floor's own layer so that whoever sits is before the chair and behind the table: their pixels as colours, over the floor's."""
    base = p.header[7] * 512 - 512
    im = np.zeros((32, LONG * 16, 3), int)
    for j, i in np.ndindex(2, LONG):
        for k, e in enumerate(p.metatiles[int(p.art[0][TOP - 2 + j, LEFT + i])]):
            t = tiles[base + (e & 1023)]
            t = t[::-1] if e & 2048 else t
            t = t[:, ::-1] if e & 1024 else t
            im[j * 16 + k // 2 * 8:j * 16 + k // 2 * 8 + 8, i * 16 + k % 2 * 8:i * 16 + k % 2 * 8 + 8] = p.colours[e >> 12][t]
    for i in range(PLACES):
        for y, r in enumerate(CHAIR):
            for x, c in enumerate(r):
                at = (y, EDGE + i * PITCH - 11 + x)
                if c != ' ':
                    im[at] = GOLDS[c]
                elif y > 3:
                    im[at] = im[at] * 3 // 4 // 8 * 8      # its shade on the floor
    return im


def hall():
    p = Room(N, 45, 35, 18, 15, colour)
    clear = p.art[2][39 - p.z, 50 - p.x]               # what an empty square is on the furniture's layer
    for x in range(48, 60):                          # no stairwell: the floor of the row below, right across
        for z in range(40, 44):
            p.art[0][z - p.z, x - p.x] = p.art[0][44 - p.z, 52 - p.x]
            if z < 43:                               # the lamps' light reaches the row above them
                p.art[1][z - p.z, x - p.x] = p.blank
            if z < 43 or 48 < x < 59:
                p.art[2][z - p.z, x - p.x] = clear
            p.event[z - p.z, x - p.x], p.shape[z - p.z, x - p.x] = 0, p.level(0)
    whole = Room(N, 0, 0, 64, 64)
    for x in (53, 54):                               # the carpet stops behind her chair
        p.art[0][39 - p.z, x - p.x] = whole.art[0][40, x]
    k = 41 - p.z                                     # two rows deeper than the palace's, for the chairs
    deeper = lambda a: np.concatenate([a[:k + 2], a[k:k + 2], a[k + 2:]])
    p.art, p.event, p.shape = [deeper(a) for a in p.art], deeper(p.event), deeper(p.shape)
    p.h += 2
    sheets = [sheet(f).copy() for f in p.files[1:4]]
    tiles = np.concatenate(sheets)
    used = {p.header[7 + l] * 512 - 512 + (e & 1023) for l in range(3) for v in p.art[l].ravel() for e in p.metatiles[int(v)]}
    free = {l: [n for n in range(p.header[7 + l] * 512 - 512, 1536) if n not in used and n < p.header[7 + l] * 512 + 512] for l in (0, 2)}
    seen, spent = {}, set()
    def tile(l, t):
        key = (l, t.tobytes())
        if key not in seen:
            n = next(n for n in free[l] if n not in spent)
            spent.add(n); seen[key] = n; sheets[n // 512][n % 512] = t
        return seen[key] - (p.header[7 + l] * 512 - 512)
    # the far chairs, in a palette row the hall has no use for (the palace's water): theirs, and as many of the floor's shades as fit
    im = seats(p, tiles)
    ours = [tuple(v & 248 for v in c) for c in GOLDS.values()]
    flat = [tuple(int(v) & 248 for v in c) for c in im.reshape(-1, 3)]
    floor = {}
    for c in flat:
        if c not in ours:
            floor[c] = floor.get(c, 0) + 1
    room = 15 - len(ours)
    keep = [max(floor, key=floor.get)]
    far = lambda c, ks: min(sum((a - b) ** 2 for a, b in zip(c, k)) for k in ks)
    while len(keep) < room and len(keep) < len(floor):
        keep.append(max(floor, key=lambda c: floor[c] ** .5 * far(c, keep)))
    row = ours + keep
    p.colours[SEATS, 1:1 + len(row)] = row
    near = {c: 1 + min(range(len(row)), key=lambda i: sum((a - b) ** 2 for a, b in zip(c, row[i]))) for c in set(flat)}
    ix = np.array([near[c] for c in flat]).reshape(32, LONG * 16)
    stands = {(EDGE + n * PITCH + d) // 16 for n in range(PLACES) for d in (-11, 0, 10)}
    for j, i in np.ndindex(2, LONG):
        if i not in stands:
            continue                                 # open floor between the chairs
        q = [tile(0, ix[j * 16 + a:j * 16 + a + 8, i * 16 + b:i * 16 + b + 8]) | SEATS << 12 for a, b in ((0, 0), (0, 8), (8, 0), (8, 8))]
        p.art[0][TOP - 2 + j, LEFT + i] = p.metatile(q)
        p.event[TOP - 2 + j, LEFT + i] = 255
    im = table(p)
    for j, i in np.ndindex(4, LONG):
        q = [tile(2, im[j * 16 + a:j * 16 + a + 8, i * 16 + b:i * 16 + b + 8]) | OWN << 12 for a, b in ((0, 0), (0, 8), (8, 0), (8, 8))]
        if im[j * 16:j * 16 + 16, i * 16:i * 16 + 16].any():
            p.art[2][TOP + j, LEFT + i] = p.metatile(q)
            p.event[TOP + j, LEFT + i] = 255
    p.files = [p.files[0], *sheets, p.files[4]]
    p.own = len(seen)
    p.event[48 - 35 + 2, 53 - 45] = p.event[48 - 35 + 2, 54 - 45] = 1
    p.event[0, 53 - 45] = p.event[0, 54 - 45] = 1      # the carpet's way in, which Maelis uses: the aisle behind the chairs is open from there
    p.solid()
    p.seal()
    return p


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png')
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    p = hall()
    print('own tiles', p.own, 'layers', p.header[4:10])
    if args.png:
        picture(p, args.png, 4)
    if args.write:
        (MAPS / ART).mkdir(exist_ok=True)
        print(p.write(ART, NAME, 'Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/laid_table.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz'))      # nothing in it moves: no water
