#!/usr/bin/env python3
"""Makes still water move (the author, 25 December 2026: "blackmere water at the lake isnt moving"). A finished map's water is a small pattern laid again and again; this slides the
pattern along in place, as the game's own water does: the pictures go into sheet d, which only animations use, and a channel of the map's script swaps them in.
    ripple.py [FOLDER ...]       every still water of ours when none is named; running it again changes nothing"""
import re
import sys
from pathlib import Path
import numpy as np
from PIL import Image
MAPS = Path(__file__).resolve().parents[3] / 'games/tbs/src/map'
# folder: (layer, the pattern as rows of metatiles, pixels it slides each step, steps before it comes round, sixtieths of a second to a step)
WATER = {'map_editor_kalaysurveycavern': [(1, ((0x27,),), (-2, 0), 8, 12)], 'fab_moonlightvillage': [(0, ((0x36, 0x149), (0x89, 0x8a)), (0, 2), 16, 6)],
         'map_editor_blackmere': [(0, ((0x397, 0x396), (0x39c, 0x39b)), (-2, 0), 16, 9)],
         'fab_lockworks': [(0, ((0xc,),), (-2, 0), 8, 14)],
         'fab_endless_stair': [(1, ((0x314,),), (-2, 0), 8, 12), (1, ((0x31b,),), (-2, 0), 8, 12), (1, ((0x321,),), (-2, 0), 8, 12)]}


class Map:
    def __init__(s, folder):
        s.d = MAPS / folder; s.name = folder; s.sheets = []
        for q in 'abcd':
            im = Image.open(s.d / f'tiles_{q}.png'); a = np.array(im); s.sheets.append((im.getpalette(), im.info, a.reshape(a.shape[0] // 8, 8, a.shape[1] // 8, 8).swapaxes(1, 2).reshape(-1, 8, 8)))
        s.T = np.concatenate([t for _, _, t in s.sheets]); assert len(s.T) == 2048; text = (s.d / 'metatiles.tsv').read_text().split('\n'); s.head = text[0]; s.mt = [[int(v, 16) for v in l.split('\t')] for l in text[1:] if l]
        s.rows = (s.d / 'map.txt').read_text().split('\n'); s.first = next(i for i, r in enumerate(s.rows) if re.match(r'^[0-9a-f]+:', r)); m = (s.d / 'map.s').read_text(); H = [int(v) for v in re.search(r'map_header (.*)', m)[1].split(',')]; s.base = H[7:10]
        s.at = [tuple(int(v) // 2 for v in q.split(',')[:2]) for q in re.findall(r'map_layer (.*)', m)]; s.size = H[2] // 2, H[3] // 2

    def sheet(s, layer, e): return s.base[layer] * 512 + (e & 1023) - 512
    def cells(s): return [r.split() for r in s.rows[s.first:] if re.match(r'^[0-9a-f]+:', r)]

    def used(s, but=()):
        """tiles that anything on the map shows"""
        ids = {int(c.split(':')[0], 16) & 0xfff for r in s.cells() for c in r} - set(but); return {s.sheet(l, e) for i in ids if i < len(s.mt) for e in s.mt[i] for l in range(3)}

    def drawn(s, layer, e):
        t = s.T[s.sheet(layer, e)]; t = t[:, ::-1] if e & 1024 else t; return t[::-1] if e & 2048 else t

    def save(s):
        for i, q in enumerate('abcd'):
            pal, info, _ = s.sheets[i]; t = s.T[i * 512:i * 512 + 512]; n = 32; im = Image.fromarray(t.reshape(-1, n, 8, 8).swapaxes(1, 2).reshape(-1, n * 8).astype(np.uint8), 'P'); im.putpalette(pal)
            old = np.array(Image.open(s.d / f'tiles_{q}.png'))
            if not np.array_equal(old, np.array(im)): im.save(s.d / f'tiles_{q}.png', **({'transparency': info['transparency']} if 'transparency' in info else {}))
        (s.d / 'metatiles.tsv').write_text(s.head + '\n' + '\n'.join('\t'.join(f'0x{v:x}' for v in m) for m in s.mt) + '\n')


def script(d):
    q = re.search(r'src/map/(\w+)/tileset_anims', (d / 'map.s').read_text()); f = MAPS / (q[1] if q else d.name) / 'tileset_anims.tsv'; return [r for r in f.read_text().split('\n') if r] if f.exists() else ['end']


def flow(folder):
    m = Map(folder); lines = script(m.d)
    if any(r.startswith('#') for r in lines): lines = lines[:next(i for i, r in enumerate(lines) if r.startswith('#'))] + ['end']
    used = m.used([i for w in WATER[folder] for r in w[1] for i in r]); spare = [n for n in range(1536) if n not in used and n > 0]; taken = set(); out = []
    for r in lines:
        if r.startswith('frame'): a, n, b = (int(v, 0) for v in r.split('\t')[1:4]); taken |= set(range(a, a + n)); spare = [q for q in spare if q not in range(b, b + n)]
    room = [n for n in range(1536, 2048) if n not in taken]; channels = sum(r.startswith('channel') for r in lines); body = lines[:lines.index('end')]
    for layer, pattern, (dx, dz), steps, wait in WATER[folder]:
        lo = m.base[layer] * 512 - 512; every, spare = spare, [n for n in spare if lo <= n < lo + 1024]; h, w = len(pattern), len(pattern[0]); whole = np.block([[np.block([[m.drawn(layer, m.mt[i][0]), m.drawn(layer, m.mt[i][1])], [m.drawn(layer, m.mt[i][2]), m.drawn(layer, m.mt[i][3])]]) for i in row] for row in pattern])
        row = {m.mt[i][k] >> 12 for r in pattern for i in r for k in range(4) if m.mt[i][k]}; assert len(row) == 1, ('water in more than one palette', row); row = row.pop()
        films = [np.roll(whole, (k * dz, k * dx), (0, 1)) for k in range(steps)]; assert np.array_equal(np.roll(whole, (steps * dz, steps * dx), (0, 1)), whole), 'it does not come round'
        cut = lambda a, z, x: a[z * 8:z * 8 + 8, x * 8:x * 8 + 8]; kinds = {}; place = {}
        for z in range(h * 2):
            for x in range(w * 2): place[z, x] = kinds.setdefault(tuple(cut(f, z, x).tobytes() for f in films), len(kinds))
        moving = [k for k in kinds if len(set(k)) > 1]; still = [k for k in kinds if len(set(k)) == 1]
        varies = lambda z, x: len({cut(f, z, x).tobytes() for f in films}) > 1
        own = [m.sheet(layer, m.mt[i][k]) for z, r in enumerate(pattern) for x, i in enumerate(r) for k in range(4) if varies(z * 2 + k // 2, x * 2 + k % 2)]
        if len(set(own)) == len(own):       # every part of the pattern has a tile to itself: it moves where it lies, and so do the shores that share it
            films_of = {}
            for z, r in enumerate(pattern):
                for x, i in enumerate(r):
                    for k in range(4):
                        if not varies(z * 2 + k // 2, x * 2 + k % 2): continue
                        e = m.mt[i][k]; t = [cut(f, z * 2 + k // 2, x * 2 + k % 2) for f in films]; t = [q[:, ::-1] if e & 1024 else q for q in t]; t = [q[::-1] if e & 2048 else q for q in t]; films_of[m.sheet(layer, e)] = tuple(np.ascontiguousarray(q).tobytes() for q in t)
            order_ = sorted(films_of); runs = []
            for n in order_:
                if runs and runs[-1][0] + len(runs[-1][1]) == n: runs[-1][1].append(films_of[n])
                else: runs.append((n, [films_of[n]]))
        else:
            assert len(spare) >= len(kinds), ('no room for the pattern', len(spare), len(kinds)); home, left, runs = {}, list(moving), []
            while left:                                                  # the longest stretches of free tiles first: each is one line of the script
                best = max(((i, sum(1 for _ in __import__('itertools').takewhile(lambda j: i + j < len(spare) and spare[i + j] == spare[i] + j, range(len(left))))) for i in range(len(spare))), key=lambda q: q[1])
                here = left[:best[1]]; runs.append((spare[best[0]], here)); home.update({k: spare[best[0]] + j for j, k in enumerate(here)}); left = left[best[1]:]; spare = [q for q in spare if q not in home.values()]
            for k in still: home[k] = spare.pop(0)
            for k, n in home.items(): m.T[n] = np.frombuffer(k[0], np.uint8).reshape(8, 8)
            spare = [n for n in every if n not in home.values()]; order = list(kinds); word = lambda z, x: row << 12 | home[order[place[z, x]]] + 512 - m.base[layer] * 512
            for z, r in enumerate(pattern):
                for x, i in enumerate(r): m.mt[i] = [word(z * 2 + a, x * 2 + b) for a in (0, 1) for b in (0, 1)]
        need = sum(len(h) for _, h in runs) * steps; assert len(room) >= need, ('no room for the pictures', len(room), need); out += [f'channel\t{channels:#x}']; channels += 1
        for f in range(steps):
            for i, (first, here) in enumerate(runs):
                at = next(j for j in range(len(room)) if room[j:j + len(here)] == list(range(room[j], room[j] + len(here)))); src = room[at:at + len(here)]; del room[at:at + len(here)]
                for q, k in zip(src, here): m.T[q] = np.frombuffer(k[f], np.uint8).reshape(8, 8)
                out.append(f'frame\t0x{src[0]:x}\t{len(here)}\t0x{first:x}\t{wait if i == len(runs) - 1 else 0}')
        out.append('jump\t0'); print(folder, 'layer', layer, len(moving), 'tiles move in', steps, 'steps;', len(room), 'left in sheet d')
    m.save(); (m.d / 'tileset_anims.tsv').write_text('\n'.join(body + out + ['end']) + '\n')
    s = (m.d / 'map.s').read_text(); label = re.search(r'\.global (Field_\w+)\n', s)[1]
    if '_ANIMATION' not in s:                                        # the map had no script: the fourth offset, and the script after the grid
        q = re.findall(r'^\tmap_offset .*$', s, re.M); n = q.index(next(r for r in q if '_GRID' in r)); lines_ = s.split('\n'); i = lines_.index(q[n]) + 1; assert lines_[i].strip() == f'map_offset {label}', lines_[i]
        lines_[i] = f'\tmap_offset {label}, .L{label}_ANIMATION'; j = next(k for k, r in enumerate(lines_) if r.startswith(f'.L{label}_GRID:')) + 3
        lines_[j:j] = [f'.L{label}_ANIMATION:', f'\t.incbin "games/tbs/src/map/{folder}/tileset_anims.script.lz"', '\t.balign 4, 0']; s = '\n'.join(lines_)
    s = re.sub(r'games/tbs/src/map/\w+/tileset_anims\.script\.lz', f'games/tbs/src/map/{folder}/tileset_anims.script.lz', s); (m.d / 'map.s').write_text(s)


if __name__ == '__main__':
    for f in sys.argv[1:] or WATER: flow(f)
