#!/usr/bin/env python3
"""Bring a Lost Age map, or a piece of one, into Ashfall as it is.

The two games keep a map the same way: metatiles over three layers, art in four
sheets, heights in a shape table. So a place comes over whole, with its own
buildings, trees, cliffs and heights, and only its colours, doors and people are
changed here. Coordinates are map squares; a square's ground is drawn half its
height further up the screen.
"""
import re
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / 'tools/qa/map_graphics')]
import csv
import viewer
import tla_moonlight as moon

MAPS = ROOT / 'games/tbs/src/map'
TLA = ROOT / 'games/tla/src'


def plane(path):
    return np.array(moon.plane(path)).reshape(128, 128) if path.exists() else np.zeros((128, 128), int)


def sheets(n):
    """The palette and the four sheets of a map, as files."""
    rows = list(csv.reader((TLA / 'field/common/map/layered.tsv').open(), delimiter='\t'))[1:]
    names = viewer.directory((TLA / 'system/resource/directory.s').read_text())
    first = names.index('Field_Map000')
    row = next(v for v in ([names[first + int(x, 0)] for x in r] for r in rows) if v[0] == f'Field_Map{n:03d}')
    where = {}
    for p in (TLA / 'graphics/tileset').rglob('*.s'):
        for k, v in re.findall(r'^(\w+):\s*\n\s*\.incbin\s+"([^"\n]+)"', p.read_text(), re.M):
            where[k] = ROOT / re.sub(r'\.(?:gbapal\.lz|4bpp\.mtf)$', '.png', v)
    return [where[k] for k in row[1:]]


class Place:
    """A piece of a Lost Age map: `art` per layer, `event` and `shape` per square."""

    def __init__(self, n, x, z, w, h, below=0):
        self.n, self.w, self.h = n, w, h
        folder = TLA / f'map/map_{n:03d}'
        s = (folder / 'map.s').read_text()
        self.header = [int(v, 0) for v in re.search(r'map_header ([^\n]+)', s)[1].split(',')]
        off = [[int(v, 0) for v in l.split(',')][:2] for l in re.findall(r'map_layer ([^\n]+)', s)]
        self.metatiles = [tuple(m) for m in viewer.table((folder / 'metatiles.tsv').read_text(), ['u16'] * 4)]
        # In these maps 0xfff means "the next new one", in reading order.
        q, k = plane(folder / 'grid_metatile.tsv'), 0
        for i in range(16384):
            if q[i // 128, i % 128] & 4095 == 4095:
                q[i // 128, i % 128] = k
                k += 1
        take = lambda a, ox=0, oz=0, rows=h: a[np.ix_((np.arange(z, z + rows) + oz // 2) % 128, (np.arange(x, x + w) + ox // 2) % 128)].copy()
        self.art = [take(q, ox, oz) & 4095 for ox, oz in off]
        # Tall ground is stood on further down than it is drawn, hence `below`.
        self.event = take(plane(folder / 'grid_collision.tsv'), rows=h + below)
        self.shape = take(plane(folder / 'shape_grid.tsv'), rows=h + below)
        self.shapes = [tuple(int(v, 0) for v in l.split('\t')) for l in self.shape_file(folder, s).read_text().split('\n')[1:] if l]
        self.files = sheets(n)
        self.colours = np.array(Image.open(self.files[0]).convert('RGB').getdata())[:224].reshape(14, 16, 3)

    @staticmethod
    def shape_file(folder, s):
        """Some maps read their shapes from a neighbour's folder."""
        own = folder / 'shapes.tsv'
        return own if own.exists() else TLA / 'map' / re.search(r'map/(map_\d+)/shapes', s)[1] / 'shapes.tsv'

    def seal(self):
        """Close every square that cannot be reached from a door, so that no old save can stand inside a wall."""
        todo = [tuple(v) for v in np.argwhere((self.event > 0) & (self.event < 20))]
        seen = set(todo)
        while todo:
            z, x = todo.pop()
            for a, b in ((z + 1, x), (z - 1, x), (z, x + 1), (z, x - 1)):
                if 0 <= a < self.event.shape[0] and 0 <= b < self.w and (a, b) not in seen and self.event[a, b] == 0:
                    seen.add((a, b))
                    todo.append((a, b))
        for z, x in np.ndindex(self.event.shape):
            if self.event[z, x] == 0 and (z, x) not in seen:
                self.event[z, x] = 255

    def outside(self):
        """What shows beyond the map."""
        return self.metatiles[self.blank] if hasattr(self, 'blank') else (0, 0, 0, 0)

    def metatile(self, quarters):
        quarters = tuple(int(v) for v in quarters)
        if quarters not in self.metatiles:
            self.metatiles.append(quarters)
        return self.metatiles.index(quarters)

    def level(self, height):
        if (0, height, 0, 0) not in self.shapes:
            self.shapes.append((0, height, 0, 0))
        return self.shapes.index((0, height, 0, 0))

    def write(self, folder, label, note, own_art=True, blend=None, anims=None, clip=()):
        out = MAPS / folder
        out.mkdir(exist_ok=True)
        spare = getattr(self, 'spare', {})                     # {(x, z) in the empty last quarter: metatile}, pictures a scene copies into place
        used = sorted({int(v) for a in self.art for v in a.ravel()} | set(spare.values()))
        new = {v: i + 1 for i, v in enumerate(used)}      # square 0 is the empty one in our maps
        kinds = sorted({int(v) for v in self.shape.ravel()} | {0})
        kind = {v: i for i, v in enumerate(kinds)}
        rows = max(self.event.shape[0], self.h * 2)
        cols = self.w * 2
        g = [[[0, 255, 0] for _ in range(cols)] for _ in range(rows)]
        for l, (ox, oz) in enumerate(((0, 0), (self.w, 0), (0, self.h))):
            for z in range(self.h):
                for x in range(self.w):
                    g[z + oz][x + ox][0] = new[int(self.art[l][z, x])]
        for z in range(self.event.shape[0]):
            for x in range(self.w):
                g[z][x][1:] = [int(self.event[z, x]), kind[int(self.shape[z, x])]]
        if getattr(self, 'ground_twice', False):               # a pushed stone reads its ground from the overhead layer (field/pushed_stone.c)
            for z in range(self.h):
                for x in range(self.w):
                    g[z + self.h][x][1:] = g[z][x][1:]
        for (x, z), v in spare.items():
            g[self.h + z][self.w + x][0] = new[v]
            if getattr(self, 'ground_twice', False):           # these are floor, to be walked on once they are there
                g[self.h + z][self.w + x][1:] = [0, kind[self.level(0)]]
            if (x, z) in getattr(self, 'spare_event', {}): g[self.h + z][self.w + x][1:] = [self.spare_event[x, z] % 1000, kind[self.level(self.spare_event[x, z] // 1000)]]
        assert rows <= 128 and cols <= 128, (rows, cols)
        (out / 'map.txt').write_text('grid:128x128\tat:0,0\tfill:0:ff:0\n' + ''.join(' '.join('%x:%x:%x' % tuple(c) for c in r) + '\n' for r in g))
        (out / 'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n' + '\t'.join('0x%x' % v for v in self.outside()) + '\n' + ''.join('\t'.join('0x%x' % v for v in self.metatiles[m]) + '\n' for m in used))
        (out / 'shapes.tsv').write_text('shape:u8\theight0:u8\theight1:u8\theight2:u8\n' + ''.join('\t'.join(map(str, self.shapes[k])) + '\n' for k in kinds))
        self.write_source(out, folder, label, note, own_art, blend, anims)
        if own_art:
            self.save_art(out, self.files[1:4], self.files[4])
        return len(used), len(kinds)

    def write_source(self, out, folder, label, note, own_art, blend, anims):
        head = [0, 0, self.w * 2, self.h * 2] + self.header[4:]
        art = f'games/tbs/src/map/{folder}'
        L = f'.L{label}'
        s = ['\t.include "games/tbs/src/map/map.inc"', '\t.section .rodata', '\t.balign 4', f'@ {note}', f'\t.global {label}', f'{label}:',
             '\tmap_header ' + ', '.join(map(str, head))]
        s += ['\tmap_layer %d, %d, 16, 16, 0, 0, 255, 255' % v for v in ((0, 0), (self.w * 2, 0), (0, self.h * 2))]
        s += [f'\tmap_offset {label}, {L}_{k}' for k in ('METATILES', 'SHAPES', 'GRID')]
        s += [f'\tmap_offset {label}, {L}_ANIMATION' if anims else f'\tmap_offset {label}', f'\tmap_offset {label}, {L}_BLEND' if blend else f'\tmap_offset {label}', f'\tmap_offset {label}, {L}_MARKERS']
        parts = [('METATILES', f'{art}/metatiles.delta1.lz'), ('SHAPES', f'{art}/shapes.table.lz'), ('GRID', f'{art}/map.grid.lz')]
        if anims:
            parts.append(('ANIMATION', anims))
        if blend:
            parts.append(('BLEND', blend))
        for k, f in parts:
            s += [f'{L}_{k}:', f'\t.incbin "{f}"', '\t.balign 4, 0']
        s += [f'{L}_MARKERS:', '\ttreasure_spots_end', '\t.balign 4, 0']
        if own_art:
            name = own_art if isinstance(own_art, str) else label
            for k, f in (('Palette', 'palette.gbapal.lz'), ('TilesA', 'tiles_a.4bpp.mtf'), ('TilesB', 'tiles_b.4bpp.mtf'), ('TilesC', 'tiles_c.4bpp.mtf'), ('TilesD', 'tiles_d.4bpp.mtf')):
                s += [f'\t.global {name}_{k}', f'{name}_{k}:', f'\t.incbin "{art}/{f}"', '\t.balign 4, 0']
        (out / 'map.s').write_text('\n'.join(s) + '\n')

    def save_art(self, out, sheets, moving):
        """The palette, three sheets (files, or tiles as rows of 64) and the sheet the animation draws from."""
        im = Image.fromarray(np.arange(224, dtype=np.uint8).reshape(14, 16), 'P')
        im.putpalette([int(v) for c in self.colours.reshape(-1, 3) for v in c] + [0] * 96)
        im.save(out / 'palette.png')
        for k, f in zip('abcd', [*sheets, moving]):
            a = f.reshape(16, 32, 8, 8).swapaxes(1, 2).reshape(128, 256) if isinstance(f, np.ndarray) else np.array(Image.open(f)) & 15
            im = Image.fromarray(a.astype(np.uint8), 'P')
            im.putpalette([v * 17 for v in range(16) for _ in range(3)] + [0] * 720)
            im.save(out / f'tiles_{k}.png')
