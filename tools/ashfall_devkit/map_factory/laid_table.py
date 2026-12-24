#!/usr/bin/env python3
"""The hall with the laid table: where Vaelen and Maelis are first seen (scene/laid_table.inc).

The walls, floor, lamps and carpet are the Lost Age's palace (map 191, the hall over the stairs), in ivory and wine; the stairwell is
floored over. The table is that palace's gold one, its middle repeated; the plates, cards, candles and chairs are drawn here.
"""
import argparse
import colorsys
import numpy as np
from PIL import Image
from tla_import import MAPS, TLA
from tla_rooms import Room
from bleakwatch_rooms import picture

N, ART, NAME = 191, 'fab_laid_table', 'Field_FabLaidTable'
FIRST, PLACES, TOP = 49, 10, 41                      # the table's first square, how many sit along each side, and its back row
OWN = 9                                              # the palette row the table and everything on it uses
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
CARD = ['WWWW', 'WnnW', 'pppp']
PLATE = [' WWWWWW ', 'WWppppWW', 'WpppppgW', ' gWWWWg ']
CANDLE = ['  f  ', '  Y  ', '  W  ', ' pWp ', ' oYo ', ' nbn ']
CHAIR = ('   nnnnnnnnnn   ', '  nyYYYYYYYYon  ', '  nyrrrrrrrdon  ', '  nyrrrrrrrdon  ', '  nyrrrrrrrdon  ', '  nyrrrrrrrdon  ', '  nyrrrrrrrdon  ', '  nyrrrrrrddon  ', '  nydddddddd n  '.replace(' n  ', 'on  '),
         '  nyoooooooobn  ', '  nyrrrrrrrdbn  ', '  nobbbbbbbbbn  ', '  nn        nn  ')
REAR = ('   nnnnnnnnnn   ', '  nyYYYYYYYYon  ', '  nyoooooooobn  ', '  nyobbbbbbobn  ', '  nyobnnnnbobn  ', '  nyobbbbbbobn  ', '  nyobnnnnbobn  ', '  nyobbbbbbobn  ', '  nyoooooooobn  ', '  nobbbbbbbbbn  ',
        '  nn        nn  ', '  nn        nn  ', '  nn        nn  ')


def furniture(p):
    """The table with its places, and a chair behind and before each: the pixels of PLACES by four squares, from the row above the table."""
    tiles = np.concatenate([sheet(f) for f in p.files[1:4]])
    first = [p.header[7 + l] * 512 - 512 for l in range(3)][2]
    def square(q):
        o = np.zeros((16, 16), int)
        for k, e in enumerate(q):
            o[k // 2 * 8:k // 2 * 8 + 8, k % 2 * 8:k % 2 * 8 + 8] = tiles[first + (e & 1023)]
        return o
    left = np.vstack([square((0x92c8, 0x92c9, 0x92e8, 0x92e9)), square((0x9308, 0x9309, 0x9328, 0x9329))])
    right = np.vstack([square((0x92ce, 0x92cf, 0x92ee, 0x92ef)), square((0x930e, 0x930f, 0x932e, 0x932f))])
    middle = np.hstack([left[:, 8:], right[:, :8]])
    im = np.zeros((64, PLACES * 16), int)
    for i in range(PLACES):
        stamp(im, i * 16, 3, CHAIR, KEY)
    table = np.hstack([left, *[middle] * (PLACES - 2), right])
    im[16:48][table > 0] = table[table > 0]
    return im, table


def lay(im, table):
    for i in range(PLACES):
        stamp(im, i * 16 + 4, 19, PLATE, KEY)
        stamp(im, i * 16 + 6, 24, CARD, KEY)
        stamp(im, i * 16 + 4, 31, PLATE, KEY)
    for i in (1, 4, 7):
        stamp(im, i * 16 + 14, 22, CANDLE, KEY)
    for i in range(PLACES):
        stamp(im, i * 16, 40, REAR, KEY)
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
    im = lay(*furniture(p))
    # its own tiles go where none of the hall's are
    first = p.header[9] * 512 - 512
    sheets = [sheet(f).copy() for f in p.files[1:4]]
    used = {l: {(p.header[7 + l] * 512 - 512 + (e & 1023)) for v in p.art[l].ravel() for e in p.metatiles[int(v)]} for l in range(3)}
    taken = set().union(*used.values())
    free = [n for n in range(first, first + 1024) if n < 1536 and n not in taken]
    seen = {}
    under = np.zeros((16, 16), int)
    for j, i in np.ndindex(im.shape[0] // 16, PLACES):
        block = im[j * 16:j * 16 + 16, i * 16:i * 16 + 16]
        if not block.any():
            continue
        q = []
        for a, b in ((0, 0), (0, 8), (8, 0), (8, 8)):
            t = block[a:a + 8, b:b + 8]
            key = t.tobytes()
            if key not in seen:
                n = seen[key] = free.pop(0)
                sheets[n // 512][n % 512] = t
            q.append(seen[key] - first | OWN << 12)
        z, x = TOP - 1 + j - p.z, FIRST + i - p.x
        p.art[2][z, x] = p.metatile(q)
        if j in (1, 2):
            p.event[z, x] = 255
        if j == 3:
            p.event[z, x] = 255
    p.files = [p.files[0], *sheets, p.files[4]]
    p.own = len(seen)
    p.door(1, (53, 48), (54, 48))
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
        print(p.write(ART, NAME, 'Our own room from Lost Age pieces: tools/ashfall_devkit/map_factory/laid_table.py', own_art=True, blend='games/tbs/src/map/fab_veylan_storehouse/blend.script.lz',
                      anims=f'games/tbs/src/map/{ART}/tileset_anims.script.lz'))
        (MAPS / ART / 'tileset_anims.tsv').write_text((TLA / f'map/map_{N}/animation.tsv').read_text())
