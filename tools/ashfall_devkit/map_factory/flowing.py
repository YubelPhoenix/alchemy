#!/usr/bin/env python3
"""Falling water that moves, for our towns made of Lost Age pieces, beside a sea that moves already.

The game shows a map's tiles 0x200 to 0x7ff; sheet `tiles_d` holds the pictures it swaps in. The sea (Port Veylan's) uses some of that sheet and the first
channel of the script. A waterfall takes a second channel and the gaps the sea leaves: three squares wide, its pattern two squares high, sliding down four
pixels at a time, the Lost Age's own falling water (map 202)."""
import numpy as np
from PIL import Image
import deepberth as D

STEPS, WIDE, HIGH = 8, 6, 4                                         # pictures; tiles across; tiles down before it repeats


class Fall:
    n, colours = 'fall', []


SHADES = ((88, 64, 160), (120, 96, 184), (160, 144, 216), (208, 200, 240))


def strip():
    """the great falls of the Lost Age (map 202), in the violet of this world's water"""
    a = D.art(202, (2, 20, 5, 22))[..., :3].astype(float) @ (.3, .59, .11); cut = np.percentile(a, (28, 62, 86)); Fall.colours = [[[0, 0, 0]] + [list(c) for c in SHADES] + [[0, 0, 0]] * 11]
    return (np.digitize(a, cut) + 1).astype(np.uint8)


def pictures():
    """The fall's tiles, each once, as the pictures it goes through; and which of them stands at each place of the pattern."""
    a = strip(); at = lambda k, z, x: np.ascontiguousarray(np.roll(a, k * 4, 0)[z * 8:z * 8 + 8, x * 8:x * 8 + 8]).tobytes(); kinds, place = {}, []
    for z in range(HIGH):
        for x in range(WIDE): key = tuple(at(k, z, x) for k in range(STEPS)); place.append(kinds.setdefault(key, len(kinds)))
    kinds = list(kinds); assert len({k[0] for k in kinds}) == len(kinds), 'two moving tiles begin alike'; return kinds, place


def lay(canvas, x0, z0, z1):
    """Falling water from tile row z0 to z1 (8 pixel tiles), its left edge at tile column x0. Returns the tiles that must come first in the sheet."""
    kinds, place = pictures()
    for z in range(z0, z1):
        for x in range(WIDE): canvas.tiles[0][z, x0 + x] = (kinds[place[(z % HIGH) * WIDE + x]][0], ('fall', 0))
    return [(k[0], ('fall', 0)) for k in kinds]


def slant(maps, sea='fab_port_veylan'):
    """A stream that runs down and to the left: the sea's own water, sliding two pixels each way at a time. Sixteen pictures of eight tiles; it comes round."""
    a = np.array(Image.open(maps / sea / 'tiles_d.png')); at = lambda s: a[s // 32 * 8:s // 32 * 8 + 8, s % 32 * 8:s % 32 * 8 + 8]; p = np.block([[at(0x18 + z * 2 + x) for x in range(2)] for z in range(4)])
    return [[np.ascontiguousarray(q[z * 8:z * 8 + 8, x * 8:x * 8 + 8]) for z in range(4) for x in range(2)] for q in (np.roll(p, (k * 2, -k * 2), (0, 1)) for k in range(16))]


def install(folder, maps, sea='fab_port_veylan', stream=False):
    """after pack(): the pictures into tiles_d where the sea leaves room, and a script of two channels, or three with a slanting stream"""
    f = maps / folder / 'tiles_d.png'; im = Image.open(f); a = np.array(im); script = (maps / sea / 'tileset_anims.tsv').read_text().split('\n'); used = set()
    for r in script:
        if r.startswith('frame'): s, n = (int(v, 0) for v in r.split('\t')[1:3]); used |= set(range(s, s + n))
    kinds, _ = pictures(); n = len(kinds); rows = ['channel\t0x1']; at = 0x600; free = lambda s: s % 32 + n <= 32 and not used & set(range(s, s + n))
    for k in range(STEPS):
        tiles = [q[k] for q in kinds]
        while not free(at): at += 1; assert at < 0x800, 'no room for the fall'
        for i, t in enumerate(tiles): j = at - 0x600 + i; a[j // 32 * 8:j // 32 * 8 + 8, j % 32 * 8:j % 32 * 8 + 8] = np.frombuffer(t, np.uint8).reshape(8, 8)
        rows.append(f'frame\t0x{at:x}\t{n}\t0x1\t4'); at += n
    if stream:
        rows += ['jump\t0', 'channel\t0x2']; used |= {int(r.split('\t')[1], 0) + i for r in rows if r.startswith('frame') for i in range(n)}; at = 0x600; free = lambda s: s % 32 + 8 <= 32 and not used & set(range(s, s + 8))
        for q in slant(maps, sea):
            while not free(at): at += 1; assert at < 0x800, 'no room for the stream'
            for i, t in enumerate(q): j = at - 0x600 + i; a[j // 32 * 8:j // 32 * 8 + 8, j % 32 * 8:j % 32 * 8 + 8] = t
            rows.append(f'frame\t0x{at:x}\t8\t0x5d8\t4'); at += 8
    out = Image.fromarray(a, 'P'); out.putpalette(im.getpalette()); out.save(f); end = script.index('end'); (maps / folder / 'tileset_anims.tsv').write_text('\n'.join(script[:end] + rows + ['jump\t0', 'end']) + '\n')
