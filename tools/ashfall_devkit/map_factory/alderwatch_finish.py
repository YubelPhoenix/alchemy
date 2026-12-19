"""Finish Alderwatch's exterior and let the player walk on its open ground.

Author playtest, 18 December 2026: unfinished areas, and collision where nothing
stands. The broken cliff pieces in the north become one continuous terrace,
orphaned shadows and cut-off scraps are cleared, and every cell whose picture is
bare ground is opened. Doors, services, people and the Aja trigger line stay,
and no way round that line may appear.
"""
import argparse, json
from collections import Counter, deque
from pathlib import Path
import mapfab as mf

P = Path('games/tbs/src/map/alderwatch/exterior')
WALL, AJA = 0xff, 0x14
PLANKS = (0x3d0, 0x3d1)


class Village:
    def __init__(self):
        s = self.s = mf.Source.get('alderwatch/exterior'); self.W, self.H = s.W, s.H
        self.g = [[[list(s.cell(li, x, y)) for x in range(self.W)] for y in range(self.H)] for li in range(3)]
        self.looks = {}

    def clear(self, li, p): return (p & 4095) < len(self.s.d['mt']) and self.s.transparent(li, p & 4095)

    def colours(self, p):
        p &= 4095
        if p not in self.looks:
            s = self.s; out = []
            for w in s.d['mt'][p]:
                for i in mf.viewer.tile_pixels(s.d['art'], s.d['header'][7] * 512 + (w & 1023), w):
                    out.append(tuple(s.d['palette'][(w >> 12) * 16 + i]))
            self.looks[p] = out
        return self.looks[p]

    def bare(self, x, y, share=.985):
        if any((self.g[li][y][x][0] & 4095) >= len(self.s.d['mt']) for li in range(3)): return False
        """Grass or sand, with no more than a leaf of something else over it."""
        s = self.s; px = list(self.colours(self.g[0][y][x][0]))
        for li in (1, 2):
            k = 0
            for w in s.d['mt'][self.g[li][y][x][0] & 4095]:
                for i in mf.viewer.tile_pixels(s.d['art'], s.d['header'][7 + li] * 512 + (w & 1023), w):
                    if i: px[k] = tuple(s.d['palette'][(w >> 12) * 16 + i])
                    k += 1
        ok = sum(1 for r, g, b in px if (g > 170 and g >= r - 10 and b < 120) or (r > 200 and g > 180 and b > 90 and b < 190))
        return ok / len(px) > share

    def reach(self, start, stop=()):
        seen, todo = {start}, deque([start])
        while todo:
            x, y = todo.popleft()
            for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= a < self.W and 0 <= b < self.H and (a, b) not in seen:
                    v = self.g[0][b][a][1]
                    if v == WALL or v in stop: continue
                    seen.add((a, b)); todo.append((a, b))
        return seen


def author(out, report=True):
    v = Village(); s = v.s; g = v.g; start = (19, 38)
    before = v.reach(start); north_before = v.reach(start, (AJA,))
    grass = Counter(g[0][y][x][0] & 4095 for y in range(v.H) for x in range(v.W) if v.bare(x, y) and v.colours(g[0][y][x][0])[0][2] < 90).most_common(4)
    lawn = [p for p, _ in grass][:2]
    empty = [Counter(g[li][y][x][0] for y in range(v.H) for x in range(v.W) if v.clear(li, g[li][y][x][0])).most_common(1)[0][0] for li in (1, 2)]

    def plain(x, y, over=True):
        g[0][y][x][0] = (g[0][y][x][0] & 0xf000) | lawn[(x + y) % len(lawn)]
        if over:
            for li in (1, 2): g[li][y][x][0] = empty[li - 1]

    def copy(sx, sy, x, y):
        for li in range(3):
            if li and not v.clear(li, g[li][y][x][0]): continue     # a roof or a crown already there
            g[li][y][x][0] = s.cell(li, sx, sy)[0]

    # The north: one terrace from palisade to palisade.
    for y in range(3, 6):
        for x in range(1, 35): plain(x, y)
    for x in range(30, 35):
        for y in (6, 7): plain(x, y)                            # the foot of the blue tree that straddled the broken cliff
    for x in (4, 14, 15, 28): plain(x, 6)
    for x in range(1, 35):
        for y in (4, 5): copy(19 + x % 3, y + 1, x, y); g[0][y][x][1] = WALL
    for x in range(1, 35):                                      # row 6: cliff feet go, the chimney stays
        if x not in (17, 18): plain(x, 6)
    for x in (17, 18): g[0][6][x][0] = (g[0][6][x][0] & 0xf000) | lawn[x % len(lawn)]
    # The two crowns the old cliff cut across: the same trees, whole, from the south of the village.
    for (sx, sy, w, h), (dx, dy) in (((15, 29, 3, 4), (11, 6)), ((1, 29, 5, 3), (20, 8))):
        for x in range(dx, dx + w):
            for y in range(6, dy + h): plain(x, y)
        for j in range(h):
            for i in range(w):
                for li in range(3): g[li][dy + j][dx + i][0] = s.cell(li, sx + i, sy + j)[0]

    # The hall's chimney shares a picture with a chip of the old cliff: keep its left half.
    row = list(s.d['mt'][g[1][6][18][0] & 4095]); none = s.d['mt'][empty[0] & 4095]
    v.added = [(row[0], none[1], row[2], none[3])]
    g[1][6][18][0] = (g[1][6][18][0] & 0xf000) | len(s.d['mt'])

    # Planks lie under the feet, not over the head.
    for y in range(7, 41):
        for x in range(1, 35):
            if g[2][y][x][0] & 4095 in PLANKS and g[0][y][x][1] != WALL:
                g[1][y][x][0] = g[2][y][x][0]; g[2][y][x][0] = empty[1]

    # Scraps: cut-off cliffs and rocks, shadows of things that are not there.
    for x0, y0, x1, y1 in ((2, 16, 3, 18), (1, 19, 3, 21), (33, 19, 34, 21), (32, 21, 34, 25), (1, 28, 4, 28), (9, 28, 9, 33), (24, 13, 24, 13), (32, 31, 32, 31), (10, 35, 10, 36)):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if all(v.clear(li, g[li][y][x][0]) for li in (2,)): plain(x, y)
    for x, y in ((1, 8), (1, 9), (1, 22), (1, 23), (34, 10), (34, 11), (34, 26), (34, 27)): plain(x, y)

    # Bushes close the two gaps beside Aja's line, in plain sight.
    hedge = [(x, 17) for x in range(1, 8)] + [(x, 21) for x in range(31, 35)]
    for x, y in hedge: copy(13 - x % 2, 17, x, y); g[0][y][x][1] = WALL

    # Open ground is open.
    opened = []
    for y in range(6, 38):
        for x in range(1, 35):
            if g[0][y][x][1] == WALL and (x, y) not in hedge and v.bare(x, y, .88): g[0][y][x][1] = 0; opened.append((x, y))
    out_info = dict(opened=len(opened), lawn=grass, reach_before=len(before), reach_after=len(v.reach(start)))
    south = v.reach(start, (AJA,)); leak = sorted(q for q in south - north_before if q[1] <= 15)
    out_info['round_the_aja_line'] = leak[:12]
    out_info['lost'] = sorted(before - v.reach(start))[:10]
    if report: print(json.dumps(out_info))
    out.mkdir(parents=True, exist_ok=True)
    raw = (P / 'map.txt').read_text().splitlines(); rows = [r.split() for r in raw[1:]]
    for li in range(3):
        ox, oy = s.offs[li]
        for y in range(v.H):
            for x in range(v.W): rows[oy + y][ox + x] = mf.hexcell(tuple(g[li][y][x]))
    (out / 'map.txt').write_text(raw[0] + '\n' + '\n'.join(' '.join(r) for r in rows) + '\n')
    head = (P / 'metatiles.tsv').read_text().splitlines()[0]
    (out / 'metatiles.tsv').write_text(mf.table_text(head, [tuple(r) for r in s.d['mt']] + v.added, True))
    return v, leak


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--out', type=Path, required=True); author(p.parse_args().out)
