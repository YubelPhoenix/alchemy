#!/usr/bin/env python3
"""Nythera's exterior (map row 265), the cliffside village the author approved on December 15.

    nythera_blockout.py --out DIR      preview, levels, plan.json and the native map files, outside games/
    nythera_blockout.py --install      the same native files into games/, with the walkable-ground bitmap

It replaces moonlight_village.py's December 9 exterior. Four standing levels, 32 pixels apart:

    D  forecourt     the world-map exit; one clear screen of ground for the first meeting with the burgundy visitor
    C  water level   the village square (well, Moon Pool), river, the facility's cave beside the falls, eastern home
    B  terraces      western home (west), inn (east)
    A  high shelf    meeting house (west), keeper's home (east)

The first visit decides the southern half: the visitor attacks on arrival, recovers, and retreats up the wide stair
into the square. The stair is the only way up, so nothing walks round the scene, and STAGE keeps its ground and the
view of it clear of rocks, trunks and crowns. The scene is staged: there is no battle.

One river explains all the water: it drops over the north wall, crosses A, falls 64 pixels to C beside the facility,
and leaves over the village's southern edge. Two bridges and five stairs make every level part of a loop.

Coordinates. Screen cells are what the render shows; ground at height h (8-pixel units) is drawn h/2 rows up, so the
ground row of a screen cell is y + h/2. The art is authentic: Garoh 054/055 (TLA), Vale 002, Kalay 093, Bilibin 031.
Evidence level: STATIC. Nothing here is a native run: art, motion and the scene still need mGBA.
"""
import argparse, json, random, sys
from collections import deque
from pathlib import Path
from types import SimpleNamespace
from PIL import Image, ImageDraw
from composite import PLACEHOLDER
from tla_moonlight import load, night_palette, metatile, first_frames, Composite
from moonlight_village import nocturnal_terrain
import mapfab, viewer, terrain

W, H = 42, 54
A, B, C, D = 12, 8, 4, 0
WEST, EAST = 2, 39                    # the hollow's side walls; the village stands between them
NORTH = 4                             # rows of north wall
RIVER = 25                            # the river crop is Vale's, mirrored: source column sx is drawn at RIVER + 10 - sx


def _lips():
    """Last screen row of every level, column by column. Neighbours differ by at most one row, so a cliff bends."""
    a = {3: 12, 4: 13, 5: 13, 6: 13, 7: 13, 8: 13, 9: 12, 10: 12, 11: 12, 12: 11, 28: 10, 29: 10, 30: 11, 31: 12, 32: 12, 33: 12, 34: 11, 35: 11, 36: 11, 37: 11, 38: 11}
    b = {3: 22, 4: 23, 5: 24, 6: 24, 7: 24, 8: 24, 9: 24, 10: 23, 11: 23, 12: 22, 28: 21, 29: 22, 30: 23, 31: 24, 32: 24, 33: 24, 34: 23, 35: 23, 36: 22, 37: 21, 38: 21}
    c = {3: 40, 4: 40, 5: 41, 6: 42, 7: 42, 8: 41, 9: 41, 10: 41, 11: 41, 12: 41, 13: 41, 14: 42, 15: 43, 16: 43, 17: 42, 27: 42, 28: 43, 29: 43, 30: 42, 31: 41, 32: 41, 33: 42, 34: 43, 35: 43, 36: 42, 37: 41, 38: 40}
    out = {}
    for x in range(W):
        n = min(max(x, WEST + 1), EAST - 1); out[x] = [(A, a.get(n, 10))] + ([(B, b[n])] if n in b else []) + [(C, c.get(n, 42))]
    return out


LIPS = _lips()
STAIRS = [(10, 12, A, B), (10, 23, B, C), (28, 10, A, B), (34, 23, B, C), (37, 21, B, C), (28, 43, C, D), (9, 41, C, D), (11, 41, C, D)]
BRIDGES = {'upper': 5, 'lower': 30}   # screen row of the far posts' top; the deck is two rows further down
# name: (source rect in Garoh 054, screen place, door column). The crops hold every pixel of the hut, chimney included.
BUILDINGS = {'meeting_house': ((11, 10, 8, 6), (3, 4), 3), 'keeper_home': ((13, 18, 5, 5), (31, 5), 1),
             'western_home': ((8, 20, 5, 4), (4, 18), 2), 'inn': ((20, 19, 7, 6), (29, 15), 1),
             'eastern_home': ((7, 7, 5, 5), (29, 27), 1)}
POND, POND_SRC = (4, 28, 7, 6), (8, 7)
CAVE = (26, 13)                       # the facility: a cave mouth at the foot of the great fall
WELL = (13, 34)
ENTRY = (10, H - 1)
EXIT = (ENTRY, (11, H - 1))
# Screen cells the first meeting needs clear: the forecourt, the stair and the visitor's way out through the square.
STAGE = ({(x, y) for x in range(4, 17) for y in range(46, H - 2)} | {(x, y) for x in range(8, 14) for y in range(37, 46)}
         | {(x, y) for x in range(11, 18) for y in range(29, 38)}) - {(x, y) for x in (13, 14) for y in (34, 35)}


def level(x, y):
    """(height, 'ground'|'lip'|'face') of the thing drawn at screen cell (x, y)."""
    top = NORTH
    if y < top:
        return A, 'wall'
    for (h, lip), low in zip(LIPS[x], [h for h, _ in LIPS[x][1:]] + [D]):
        if y <= lip:
            return h, 'lip' if y == lip else 'ground'
        if y <= lip + (h - low) // 2:
            return h, 'face'
    return D, 'ground'


def ground_row(x, y):
    h, kind = level(x, y)
    return y + h // 2


def dress_cave(cv, x0, y0):
    """December 16: the way into the facility was a black hole beside a wide stair. Dressed stones, a moon on the keystone and a
    faint light from inside. Drawn over the cliff on the middle layer, under people; no cell changes what it does."""
    import math
    L, M, S, K = (160, 176, 216), (112, 128, 184), (64, 72, 136), (24, 24, 56); G = [(136, 208, 208), (80, 152, 168), (48, 104, 136), (32, 64, 96)]
    px = {}
    for y in range(48):
        for x in range(48):
            u, v = x - 23.5, y - 13.5; r = math.hypot(u, v); inner = r < 7 if v < 0 else abs(u) < 7; frame = (r < 12 if v < 0 else abs(u) < 12) and not inner
            if y < 29 and inner and y < 27:                              # light from far inside, strongest low down
                d = math.hypot(u / 5.5, (y - 25) / 13.); k = int(d * 4.2 + ((x + y) % 2) * .45)
                if k < 4: px[(x, y)] = G[k]
            elif y < 30 and frame:
                joint = (int(math.degrees(math.atan2(-v, u)) + 180) % 36 < 4) if v < 0 else (y - 14) % 6 == 5
                edge = (r > 11 if v < 0 else abs(u) > 11); lip = (r < 8 if v < 0 else abs(u) < 8)
                px[(x, y)] = K if joint or edge else S if lip else L if (u < 0) == (v >= 0 or u < 0) and (x + y) % 5 else M
    for x, y in ((22, 3), (23, 2), (24, 2), (21, 4), (21, 5), (22, 6), (23, 7), (24, 7)): px[(x, y)] = (224, 232, 248)
    comp = cv.comp
    for cy in range(3):
        for cx in range(3):
            words = []
            for q in range(4):
                tile = [px.get((cx * 16 + q % 2 * 8 + i % 8, cy * 16 + q // 2 * 8 + i // 8)) for i in range(64)]; cols = sorted({c for c in tile if c})
                if not cols: words.append(0); continue
                key = ('merged', tuple(cols))
                if key not in comp.vrows: comp.vrows[key] = len(comp.vrow_rgb); comp.vrow_rgb.append([(0, 0, 0)] + cols + [(0, 0, 0)] * (15 - len(cols))); comp.vrow_used.append(set(range(1, len(cols) + 1)))
                vt = (comp.vrows[key], tuple(cols.index(c) + 1 if c else 0 for c in tile))
                if vt not in comp.vtile_index: comp.vtile_index[vt] = len(comp.vtiles); comp.vtiles.append(vt)
                words.append(PLACEHOLDER | comp.vtile_index[vt] << 2)
            li = 2 if cy == 0 and any(cv.cells[2][y0][x0 + cx]) else 1                # the arch covers the mouth's own brow, which is in front already
            cv.cells[li][y0 + cy][x0 + cx] = cv.merge(tuple(words), cv.cells[li][y0 + cy][x0 + cx])


def doors():
    """Each doorway's screen cell: the first ground in front of a hut, or the sill inside the meeting house's arch."""
    return {n: (dx + door, dy + src[3] - (n == 'meeting_house')) for n, (src, (dx, dy), door) in BUILDINGS.items()}


def door_thresholds():
    """Actor-grid threshold, one step inside the hut wall; keep the front path clear."""
    return {n: (x, ground_row(x, y) - (n != 'meeting_house'))
            for n, (x, y) in doors().items()}


DOOR_IDS = {'keeper_home': 2, 'inn': 3, 'western_home': 4, 'eastern_home': 5, 'meeting_house': 6}
FACILITY_EXIT = 7
# Residents 8 to 15, each where her own line belongs (screen cells).
RESIDENTS = {8: (14, 40),             # "Mind the steps": the head of the wide stair
             9: (17, 9),              # "the water beneath us": beside the river, above the great fall
             10: (4, 22),             # "the moon below": the western terrace, straight above the Moon Pool
             11: (17, 35),            # "careful near the bank": the square's river bank
             12: (8, 11),             # "the meeting house is open": at its door
             13: (8, 37),             # "you brought the daylight": first to meet a visitor in the square
             14: (25, 19),            # "the water is colder": the far bank, by the facility
             15: (32, 38)}            # "do not touch the flowers": beside the bed
VISITOR_FIRST, VISITOR_RETURN = (11, 46), (28, 37)   # the burgundy visitor, before and after the first meeting
SHRINE, FLOWERS = (29, 34, 3, 3), [(x, y) for y in (37, 38) for x in (29, 30, 31)]


def bodies():
    """Screen cells an important character's body covers; no crown may hide them."""
    stands = list(RESIDENTS.values()) + [VISITOR_FIRST, VISITOR_RETURN] + [(x, y + 1) for x, y in doors().values()] + [(CAVE[0], CAVE[1] + 2)]
    return {(x, y - k) for x, y in stands for k in (0, 1)}


class Canvas:
    def __init__(self):
        self.comp = Composite(); self.frames = {}
        self.cells = [[[(0, 0, 0, 0)] * W for _ in range(H)] for _ in range(3)]
        self.blocked = set(); self.shape = {}; self.canopy = set()

    def put(self, li, x, y, words):
        if 0 <= x < W and 0 <= y < H and any(words):
            self.cells[li][y][x] = tuple(words)

    def over(self, x, y, words):
        if 0 <= x < W and 0 <= y < H:
            self.cells[2][y][x] = self.merge(words, self.cells[2][y][x])

    def behind_actor(self, x, y):
        """Keep the composed pixels but give the actor priority over low art."""
        if 0 <= x < W and 0 <= y < H:
            self.cells[1][y][x] = self.merge(self.cells[2][y][x], self.cells[1][y][x])
            self.cells[2][y][x] = (0, 0, 0, 0)

    def solid(self, x, y):
        self.blocked.add((x, ground_row(x, y)))

    def merge(self, front, back):
        """One metatile showing `front` over `back`, pixel by pixel (composite.py)."""
        return tuple(self.comp.merge_words(f, b) for f, b in zip(front, back))


def recolour(pal, greens=None):
    """The night ramp the village uses. With `greens` (a riverside donor), its water keeps a moonlit blue and its
    grass falls onto Garoh's own moonlit tones, so the banks meet the village ground without a seam."""
    out = []
    for r, g, b in pal:
        lum = (2 * (r // 8) + 4 * (g // 8) + b // 8) * 1024 // 96       # 0 to 2314
        if greens and b > r + 24 and b > g - 8:
            s = lum / 2314
            out.append(tuple(int(v) // 8 * 8 for v in (12 + 130 * s * s, 28 + 170 * s, 64 + 168 * s)))
        elif greens and g > r + 16:
            out.append(greens[min(len(greens) - 1, lum * len(greens) // 2000)])
        else:
            out.append(tuple(min(31, lum * t // 1024) * 8 for t in (5, 6, 12)))
    return out


def build():
    rng = random.Random(540); cv = Canvas(); comp = cv.comp
    village, pond = load(54), load(55)
    grass = {tuple(village['palette'][i]) for i in (8, 9, 10, 11, 79)}
    earth = {tuple(village['palette'][i]) for i in (65, 66, 67, 68, 69, 76)}
    vpal = night_palette(village['palette'])
    for i, rgb in enumerate(village['palette']):
        if tuple(rgb) in grass:
            vpal[i] = nocturnal_terrain([rgb])[0]
        elif tuple(rgb) in earth:
            r, g, b = rgb; lum = (2 * (r // 8) + 4 * (g // 8) + b // 8) * 1024 // 96
            vpal[i] = tuple(min(31, lum * t // 1024) * 8 for t in (6, 6, 9))
    for bank in (2, 9):                                                # the huts' warm thatch, as in the live village
        for k, rgb in enumerate(((112, 104, 104), (96, 88, 96), (80, 72, 88), (72, 56, 72), (56, 48, 64), (48, 40, 56), (32, 32, 48)), 1):
            vpal[bank * 16 + k] = rgb
    vpal[30] = (216, 200, 160)
    tones = sorted({vpal[i] for i, c in enumerate(village['palette']) if tuple(c) in grass})

    def tla(tag, num, d, pal):
        s = SimpleNamespace(ref='blockout_' + tag, dir=f'tla/map_{num}', d=dict(d, palette=pal)); cv.frames[s.ref] = first_frames(s.d); return s
    v, p = tla('village', '054', village, vpal), tla('pond', '055', pond, night_palette(pond['palette']))
    comp._frames = dict(cv.frames)

    def tbs(name, greens=None):
        s = mapfab.Source.get(name)
        return SimpleNamespace(ref='blockout_' + name, dir='tbs/' + name, d=dict(s.d, palette=recolour(s.d['palette'], greens)), src=s)
    vale, kalay, pines = tbs('map_002', tones), tbs('map_093'), tbs('map_031')

    def garoh(sx, sy, x, y, solid=False):
        w = [tuple(comp.translate(v, l, metatile(village, l, sx, sy))) for l in range(3)]
        cv.put(0, x, y, w[0])
        if 0 <= x < W and 0 <= y < H:
            cv.cells[1][y][x], cv.cells[2][y][x] = w[1], w[2]          # Garoh's walls are under a person, its roofs over him
        if solid:
            cv.solid(x, y)

    def native(s, li, sx, sy):
        return tuple(comp.translate(s, li, tuple(s.d['mt'][s.src.cell(li, sx, sy)[0] & 4095])))

    # Ground: Garoh's grass and worn earth, autotiled by coverage.
    paths = set()
    def lane(x0, y0, x1, y1, w=2):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                for k in range(w):
                    paths.add((x, y + k) if y0 == y1 else (x + k, y))
    for seg in [(5, 10, 11, 10, 1), (11, 7, 11, 10, 1), (11, 7, 17, 7, 1), (27, 7, 28, 7, 1), (28, 7, 28, 9), (29, 10, 33, 10, 1), (5, 22, 9, 22, 1),
                (9, 15, 9, 22), (28, 13, 28, 20), (29, 21, 35, 21, 1), (10, 27, 12, 27, 1), (12, 27, 12, 28), (26, 15, 26, 33), (27, 33, 30, 33, 1),
                (30, 32, 34, 32, 2), (34, 26, 34, 31), (27, 26, 33, 26, 1), (9, 41, 9, 41, 2), (11, 41, 11, 41, 2), (9, 44, 9, 47), (11, 44, 11, 47), (10, 47, 10, 53)]:
        lane(*seg)
    # The square: worn earth with uneven edges, from the Moon Pool's bank to the bridge.
    paths.update((x, y) for x in range(6, 18) for y in range(28, 41) if (x > 10 or y > 35) and not (x < 8 and y in (36, 40)) and not (x > 15 and y in (28, 39, 40)) and not (x == 17 and y in (29, 37, 38)))
    mottle = {(cx + dx, cy + dy) for cx, cy in ((rng.randrange(3, W - 3), rng.randrange(5, H - 1)) for _ in range(52))
              for dx in range(-2, 3) for dy in range(-1, 2) if abs(dx) + abs(dy) <= 2 and rng.random() < .7}
    earthy = paths | mottle; rows = []
    for sy in range(2, 30):
        for sx in range(2, 30):
            words = metatile(village, 0, sx, sy)
            if words in [r for _, r in rows] or any(not e or (e >> 12) not in (0, 4) for e in words):
                continue
            cover = []
            for e in words:
                rgb = [tuple(village['palette'][(e >> 12) * 16 + i]) for i in viewer.tile_pixels(village['art'], village['header'][7] * 512 + (e & 1023), e)]
                if any(c not in grass | earth for c in rgb):
                    break
                cover.append(sum(c in earth for c in rgb) / 64)
            if len(cover) == 4:
                rows.append((cover, words))
    for y in range(H):
        for x in range(W):
            want = []
            for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                a, b_, c = (x + dx, y) in earthy, (x, y + dy) in earthy, (x + dx, y + dy) in earthy
                want.append((.12 if (x, y) not in paths else 1.0 if a and b_ else .73 if a or b_ else .35) if (x, y) in earthy
                            else .30 if a and b_ else .09 if a or b_ or c else 0.0)
            score = [sum((s - t) ** 2 for s, t in zip(want, cover)) for cover, _ in rows]
            cv.cells[0][y][x] = tuple(comp.translate(v, 0, rng.choice([r for (_, r), s in zip(rows, score) if s <= min(score) + .015])))

    # Heights, in ground cells: every column is read from the top down, so nothing overlaps.
    for x in range(W):
        g = 0
        for h, lip in LIPS[x]:
            while g <= lip + h // 2 and g < H:
                cv.shape[(x, g)] = (0, h, 0, 0); g += 1
            cv.blocked.add((x, g - 1))                                 # the edge of a level is never walked off
        while g < H:
            cv.shape[(x, g)] = (0, D, 0, 0); g += 1
    cv.blocked |= {(x, g) for x in range(W) for g in range(NORTH + A // 2)}
    cv.blocked |= {(x, g) for x in range(W) for g in range(H) if x <= WEST or x >= EAST or (g == H - 1 and x not in (EXIT[0][0], EXIT[1][0]))}

    # Cliffs: Garoh's lip, body and foot. A column one row lower than its neighbour takes Garoh's slanted piece, and a
    # run that stops takes the rounded end, so ledges bend instead of running as level bands.
    BODY = lambda x, k: (14 + (x + k) % 3, 12)
    def cliff(x, lip, rows_, kind):
        if kind == 'down_right':
            cells = [(11, 6), (11, 7), (11, 8)]
        elif kind == 'down_left':
            cells = [(6, 6), (6, 7), (6, 8)]
        else:
            e = {'left': 12, 'right': 18}.get(kind)
            cells = [(e or 13 + x % 5, 10), (e, 11) if e else (21 + x % 3, 3), (e, 12) if e else (21 + x % 3, 4)]
        garoh(*cells[0], x, lip); garoh(*cells[1], x, lip + 1)
        for k in range(2, rows_):
            garoh(*BODY(x, k), x, lip + k)
        garoh(*cells[2], x, lip + rows_)
    for x in range(W):
        for k in range(NORTH):
            garoh(*((21 + x % 3, 4) if k == NORTH - 1 else BODY(x, k)), x, k)
        if not WEST < x < EAST:
            continue
        lows = [h for h, _ in LIPS[x][1:]] + [D]
        for (h, lip), low in zip(LIPS[x], lows):
            near = [dict(LIPS[n]).get(h) if WEST < n < EAST else lip for n in (x - 1, x + 1)]
            kind = ('left' if near[0] is None else 'right' if near[1] is None else 'down_right' if near[0] < lip <= near[1]
                    else 'down_left' if near[1] < lip <= near[0] else '')
            if any(x in (sx, sx + 1) and lip == l for sx, l, _, _ in STAIRS):
                kind = ''
            cliff(x, lip, (h - low) // 2, kind)
    # The terraces' inner sides, above the water: ground at one height seen against ground 32 pixels lower.
    for y in range(13, dict(LIPS[12])[B]):
        garoh(5, 9 + y % 3, 12, y); garoh(6, 9 + y % 3, 13, y)
    # Side walls of the hollow: Garoh's own west- and east-facing rims, unbroken from the north wall to the foot. They
    # bulge a column inwards where a ledge meets them, as a cliff the ledges grow out of.
    for y in range(NORTH, H):
        garoh(5, 9 + y % 3, WEST, y); garoh(6, 9 + y % 3, WEST + 1, y) if level(WEST + 1, y)[1] == 'ground' else None
        garoh(12, 7 + y % 3, EAST, y)

    # Stairs: Kalay's flight, one tread row longer than the face, as in the live village.
    sx0, sy0, _, _ = mapfab.Library('harbor', mixed=True).prefabs['stairs']['rect']
    for sx, lip, hi, lo in STAIRS:
        lip = lip if lip is not None else next(l for h, l in LIPS[sx] if h == hi)
        for c in (0, 1):
            for k in range(3):
                cv.put(0, sx + c, lip + 1 + k, native(kalay, 0, sx0 + 1 + c, sy0 + k))
                # Kalay's stones belong to its middle layer: under whoever stands on the step, never over them.
                cv.cells[1][lip + 1 + k][sx + c] = native(kalay, 1, sx0 + 1 + c, sy0 + k)
                cv.cells[1][lip + 1 + k][sx + c] = cv.merge(native(kalay, 2, sx0 + 1 + c, sy0 + k), cv.cells[1][lip + 1 + k][sx + c])
                cv.cells[2][lip + 1 + k][sx + c] = (0, 0, 0, 0)
                a, b = ((4, 3), (3, 1), (1, 0))[k]; cell = (sx + c, lip + hi // 2 - 1 + k)
                cv.shape[cell] = (2, lo + a, lo + b, 0); cv.blocked.discard(cell)

    # The river: Vale's own, row for row and mirrored: falls, basin, the wide pool, the bridged reach and the last fall.
    def mirror(words):
        a, b, c, d = words
        return tuple(w ^ 1 if w else 0 for w in (b, a, d, c))
    def river_rows():
        yield from zip(range(0, 4), (61, 62, 64, 65))                   # over the north wall
        yield from zip(range(4, 11), (66, 67, 68, 69, 70, 70, 59))      # across A
        yield from zip(range(11, 15), (60, 62, 64, 65))                 # the great fall, A to C
        yield from zip(range(15, 38), range(66, 89))                    # basin, pool and bridge on C
        yield from zip(range(38, 43), (86, 87, 86, 87, 89))             # the reach beside the square, and its lip
        yield from zip(range(43, H), (90, 92, 66, 67, 68, 69, 70, 70, 70, 70, 70))     # out over the village's edge
    def water_share(words):
        rgb = [vale.src.d['palette'][(e >> 12) * 16 + i] for e in words for i in viewer.tile_pixels(vale.src.d['art'], vale.src.d['header'][7] * 512 + (e & 1023), e) if i]
        return sum(b > r + 24 and b > g - 8 for r, g, b in rgb) / max(1, len(rgb))
    water = set()
    for y, sy in river_rows():
        falling = sy in (60, 61, 62, 64, 65, 90, 92)
        for sx in range(10, 21):
            x = RIVER + 10 - sx; ground = tuple(vale.src.d['mt'][vale.src.cell(0, sx, sy)[0] & 4095])
            share = water_share(ground); up = (0, 0, 0, 0)
            # Only the water's own columns: beyond them stand Vale's houses, its dock and pebbles with blue shading.
            if not {66: 10, 67: 10, 68: 11}.get(sy, 11 if 73 <= sy <= 78 else 12) <= sx <= {66: 16, 67: 16, 68: 15, 69: 15}.get(sy, 20 if 72 <= sy <= 78 else 15 if sy > 78 else 14):
                continue
            if sx == 11 and sy in (73, 74, 75):                        # the dock's boards: the plain bank further down
                ground = tuple(vale.src.d['mt'][vale.src.cell(0, sx, 76)[0] & 4095]); share = water_share(ground)
            if sy in (65, 66, 67):                                     # spray only where the water lands
                up = mirror(cv.merge(native(vale, 2, sx, sy), native(vale, 1, sx, sy)))
            bank = 72 <= sy <= 73 and sx > 14 or sy in (78, 79) and 14 < sx < 18
            if share > (.5 if falling else .03) or (bank and share >= 0 and sx < 20 and cv.cells[0][y][x]):
                cv.put(0, x, y, mirror(tuple(comp.translate(vale, 0, ground)))); cv.cells[1][y][x] = (0, 0, 0, 0); cv.cells[2][y][x] = up
                # A decorative bank tile with no water is dry ground, not a
                # river obstacle. Keep wet edges and the actual falls solid.
                if share > .2 or (bank and share > .05):
                    water.add((x, y)); cv.solid(x, y)
            elif any(up):
                cv.over(x, y, up)
    # The last fall is four cells wide where Vale's basin expects three: carry its outer column down into the foam.
    cv.put(0, RIVER - 5, 45, mirror(tuple(comp.translate(vale, 0, tuple(vale.src.d['mt'][vale.src.cell(0, 13, 66)[0] & 4095])))))
    # Vale's rope bridges, drawn over the water; the deck is the only dry way across.
    decks = []
    for name, y in BRIDGES.items():
        for sx in range(9, 18):
            x = RIVER + 10 - sx
            for k in (1, 2, 3):
                if k in (1, 2) and sx in (9, 17):
                    cv.put(0, x, y + k, mirror(native(vale, 0, sx, 81 + k)))
                # The deck and far rope go under a walker (middle layer), only the near rope over him, as in Vale.
                cv.put(1, x, y + k, mirror(native(vale, 1, sx, 81 + k)))
                cv.over(x, y + k, mirror(native(vale, 2, sx, 81 + k)))
            cell = (x, ground_row(x, y + 2)); decks.append(cell); cv.blocked.discard(cell)

    # The facility cave, buildings, Moon Pool, well.
    cx, cy = CAVE
    garoh(10, 14, cx, cy); garoh(10, 15, cx, cy + 1)
    cave = (cx, cy + 1 + C // 2); cv.blocked.discard(cave); cv.shape[cave] = (0, C, 0, 0)
    dress_cave(cv, cx - 1, cy)
    footprints = {}
    # The crop rectangle contains transparent roof margins and even neighbouring
    # donor decorations. Those are not part of a house's collision footprint.
    def house_cell_solid(name, sx, sy):
        if name == 'meeting_house':
            return True  # this building is carved into the solid cliff
        if name == 'inn' and (sx, sy) in ((20, 20), (21, 20)):
            return False  # isolated neighbour decoration at the western eave
        for li in (1, 2):
            for word in metatile(village, li, sx, sy):
                if word and any(viewer.tile_pixels(
                        village['art'], village['header'][7 + li] * 512 + (word & 1023), word)):
                    return True
        return False
    for name, ((sx, sy, w, h), (dx, dy), door) in BUILDINGS.items():
        footprints[name] = [dx, dy, w, h]
        for yy in range(h):
            for xx in range(w):
                x, y, cell = dx + xx, dy + yy, (sx + xx, sy + yy)
                if cell == (20, 19):                                   # the corner of Garoh's well, not the inn
                    continue
                under = cv.cells[0][y][x]; behind = cv.merge(cv.cells[2][y][x], cv.cells[1][y][x]); garoh(*cell, x, y)
                if name != 'meeting_house' and yy < h - 3:             # above the walls only the hut's own pixels are wanted
                    cv.cells[0][y][x] = under; cv.cells[1][y][x] = cv.merge(cv.cells[1][y][x], behind)
                if cell in ((12, 21), (12, 22)):                       # a neighbour's coffin lids share the western hut's last column
                    cv.cells[1][y][x] = (0, 0, 0, 0)
                if cell == (9, 21) or cell == (10, 21):                # the weapon shop's sign: its roof is whole behind it
                    cv.cells[2][y][x] = (0, 0, 0, 0)
                if level(x, y)[1] == 'ground' and house_cell_solid(name, *cell):
                    cv.solid(x, y)
    # Open only the recessed door threshold, not the adjacent wall cells.
    for threshold in door_thresholds().values():
        cv.blocked.discard(threshold)
    px, py, pw, ph = POND
    for yy in range(ph):
        for xx in range(pw):
            w = [tuple(comp.translate(p, l, metatile(pond, l, POND_SRC[0] + xx, POND_SRC[1] + yy))) for l in range(3)]
            for li, words in zip((0, 1, 2), (w[1], w[0], w[2])):        # reflection behind the water, as fixed on December 9
                cv.cells[li][py + yy][px + xx] = words
            cv.solid(px + xx, py + yy)
    for yy in range(2):
        for xx in range(2):
            garoh(19 + xx, 18 + yy, WELL[0] + xx, WELL[1] + yy, True)

    # The memorial: Kalay's weathered stones behind a bed of Vale's pale flowers. Nobody walks on either.
    for yy in range(SHRINE[3]):
        for xx in range(SHRINE[2]):
            x, y = SHRINE[0] + xx, SHRINE[1] + yy; words = cv.merge(native(kalay, 2, 2 + xx, 23 + yy), native(kalay, 1, 2 + xx, 23 + yy))
            if any(words):
                cv.cells[1][y][x] = cv.merge(words, cv.cells[1][y][x]); cv.solid(x, y)
    bloom = tbs('map_002', tones); bloom.ref = 'blockout_bloom'; bloom.dir = 'tbs/map_002#bloom'      # petals keep their paleness at night
    bloom.d['palette'] = [(176, 184, 240) if min(o) > 168 else (152, 120, 208) if o[0] > o[1] + 24 and o[2] > o[1] else c
                          for o, c in zip(bloom.src.d['palette'], bloom.d['palette'])]
    for k, (x, y) in enumerate(FLOWERS):
        cv.put(0, x, y, native(bloom, 0, (18, 19, 20)[k % 3], 50)); cv.solid(x, y)

    stair_clear = {(x + dx, y) for x, lip, _, _ in STAIRS
                   for dx in (-1, 0, 1, 2) for y in range(lip - 1, lip + 5)}
    paths.update(stair_clear)

    # Furnishing: whole Garoh rock groups, barrels and stone markers; then pines, never across a route.
    rocks = {'pile': (3, 12, 2, 2), 'crag': (10, 4, 2, 2), 'stone': (21, 6, 1, 1), 'slab': (23, 6, 1, 1), 'cobble': (25, 8, 1, 1), 'cask': (10, 12, 1, 1), 'lid': (12, 16, 1, 1)}
    for kind, x, y in [('pile', 0, 6), ('crag', 0, 15), ('pile', 0, 24), ('crag', 0, 33), ('pile', 0, 43), ('crag', 40, 9), ('pile', 40, 18), ('crag', 40, 27), ('pile', 40, 38), ('crag', 40, 48),
                       ('cask', 36, 10), ('lid', 12, 5), ('stone', 37, 15), ('cask', 8, 19), ('lid', 8, 17), ('pile', 15, 15), ('slab', 14, 18), ('crag', 27, 23), ('cobble', 35, 28),
                       ('cask', 34, 31), ('lid', 37, 29), ('pile', 36, 35), ('slab', 3, 36), ('crag', 4, 38), ('cask', 15, 41), ('stone', 28, 40), ('crag', 33, 39),
                       ('stone', 3, 47), ('crag', 17, 47), ('cobble', 3, 50), ('pile', 30, 49), ('slab', 35, 51), ('stone', 24, 18), ('crag', 3, 52), ('pile', 5, 52), ('crag', 7, 52), ('pile', 12, 52), ('crag', 14, 52), ('pile', 16, 52), ('crag', 27, 4), ('cobble', 14, 8)]:
        sx, sy, w, h = rocks[kind]
        for yy in range(h):
            for xx in range(w):
                if level(x + xx, min(H - 1, y + yy))[1] == 'ground' and (x + xx, y + yy) not in paths:
                    garoh(sx + xx, sy + yy, x + xx, y + yy, True)

    start = (ENTRY[0], ground_row(*ENTRY))
    targets = {n: (x, ground_row(x, y)) for n, (x, y) in doors().items()}
    targets.update({f'resident_{i}': (x, ground_row(x, y)) for i, (x, y) in RESIDENTS.items()}); targets['visitor_return'] = (VISITOR_RETURN[0], ground_row(*VISITOR_RETURN))
    targets.update(facility=(cave[0], cave[1] + 1), pool_view=(7, ground_row(7, 35)), square=(12, ground_row(12, 37)), forecourt=(10, 50), upper_bridge=decks[4], lower_bridge=decks[13])
    def flood(blocked):
        seen = {start}; q = deque(seen)
        while q:
            x, y = q.popleft()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n in cv.shape and n not in blocked and n not in seen:
                    s, t = cv.shape[(x, y)], cv.shape[n]
                    if s == t or (n[0] == x and 2 in (s[0], t[0])) or (s[0] == t[0] == 2 and n[1] == y):   # a flight is left at its ends only
                        seen.add(n); q.append(n)
        return seen
    base_reach = flood(cv.blocked)
    missing = {n: c for n, c in targets.items() if c not in base_reach}
    assert not missing, missing
    # Bilibin's pines with two of Vale's broad trees, so no grove repeats one crown: (source, x, y, w, h, palette bank, solid rows).
    broad = tbs('map_002'); broad.ref = 'blockout_vale_trees'; broad.dir = 'tbs/map_002#trees'
    kinds = [(pines, 2, 7, 3, 4, 3, 2), (broad, 8, 53, 4, 5, 3, 1), (pines, 4, 7, 3, 4, 12, 2), (pines, 3, 23, 3, 4, 7, 2), (broad, 5, 56, 3, 4, 7, 1)]
    trees = []
    def plant(n, tx, ty):
        src, sx, sy, w, h, bank, solid = kinds[n % len(kinds)]; art = {}
        for yy in range(h):
            for xx in range(w):
                words = (0, 0, 0, 0)
                for li in (1, 2):
                    row = tuple(src.src.d['mt'][src.src.cell(li, sx + xx, sy + yy)[0] & 4095])
                    words = cv.merge(tuple(t if bank is None or e >> 12 == bank else 0 for e, t in zip(row, comp.translate(src, li, row))), words)
                if any(words):
                    art[(tx + xx, ty + yy)] = words
        art = {(x, y): w_ for (x, y), w_ in art.items() if 0 <= x < W and 0 <= y < H}
        trunk = {c for c in art if c[1] >= ty + h - solid}; rim = all(x < WEST or x > EAST for x, _ in art)
        if set(art) & (STAGE | bodies() | set(FLOWERS)):
            return False
        if not trunk or any(any(cv.cells[1][y][x]) or any(cv.cells[2][y][x]) or (x, y) in water or (y < NORTH if rim else level(x, y)[1] != 'ground') for x, y in art):
            return False
        if trunk & paths or (not rim and (len({level(x, y)[0] for x, y in art}) > 1 or any(not WEST < x < EAST for x, _ in art))):
            return False
        foot = {(x, ground_row(x, y)) for x, y in trunk}; near = {(x + dx, y + dy) for x, y in foot for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
        if near & (set(targets.values()) | set(decks)) or not (flood(cv.blocked) - foot) <= flood(cv.blocked | foot):
            return False
        for (x, y), words in art.items():
            cv.put(1 if (x, y) in trunk else 2, x, y, words)
        cv.blocked.update(foot); trees.append([n % len(kinds), tx, ty]); return True
    n = 0
    sites = [(x, y) for y in range(NORTH, H - 2) for x in (-1, 40)]
    groves = [(x, y) for x0, y0, x1, y1 in ((27, 35, 36, 39), (34, 5, 36, 8), (36, 13, 37, 18), (3, 14, 8, 15), (27, 15, 27, 22), (13, 15, 16, 21), (3, 34, 5, 38), (3, 43, 5, 50), (16, 46, 18, 50),
                                             (25, 46, 37, 52), (36, 24, 37, 30), (27, 27, 29, 30), (12, 4, 16, 8), (15, 38, 17, 39)) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    crowns = []                                                        # a few broad trees first, well apart; pines fill in around them
    for tx, ty in groves:
        if len(crowns) < 5 and all(abs(tx - a) + abs(ty - b) > 9 for a, b in crowns) and plant(1, tx, ty):
            crowns.append((tx, ty))
    for tx, ty in sites + groves:
        for k in range(len(kinds)):
            if plant(n + k, tx, ty):
                n += k + 1; break
    # An actor's head extends into the cell north of the projected feet.
    # Clear the eave over the recessed threshold as well as the front approach.
    for x, gz in door_thresholds().values():
        for z in (gz, gz + 1):
            h = cv.shape[x, z][1]
            y = z - h // 2
            for head_row in (y - 1, y):
                cv.behind_actor(x, head_row)
    # The top landing and lip are part of the same stair flight. The imported
    # cliff edge must not obscure the head of a climber on the first tread.
    for x, lip, _, _ in STAIRS:
        for c in (0, 1):
            for y in (lip - 1, lip):
                cv.behind_actor(x + c, y)
    comp.finalize()
    reach = flood(cv.blocked)
    return cv, dict(size=[W, H], evidence='STATIC', status='blockout for author approval; live map unchanged', report=comp.report(), reachable_cells=len(reach),
                    entry=list(start), targets={k: list(c) for k, c in targets.items()}, doors={k: list(c) for k, c in doors().items()}, cave=list(cave), buildings=footprints,
                    levels={'A': A * 8, 'B': B * 8, 'C': C * 8, 'D': D * 8}, trees=len(trees), bridges=sorted(map(list, decks)), water=len(water))


def render(cv):
    comp = cv.comp; pal = [c for row in comp._filled() for c in row]; im = Image.new('RGBA', (W * 16, H * 16), (0, 0, 0, 255))
    for li in range(3):
        o = Image.new('RGBA', im.size)
        for y in range(H):
            for x in range(W):
                for k, e in enumerate(cv.cells[li][y][x]):
                    if e:
                        o.paste(viewer_tile(comp, pal, comp.final_word(e)), (x * 16 + k % 2 * 8, y * 16 + k // 2 * 8))
        im.alpha_composite(o)
    return im.convert('RGB')


_TILES = {}


def viewer_tile(comp, pal, e):
    if (id(comp), e) not in _TILES:
        t = comp.tiles[e & 1023]; im = Image.new('RGBA', (8, 8))
        im.putdata([(*pal[(e >> 12) * 16 + c], 255) if c else (0, 0, 0, 0) for j in range(8) for i in range(8)
                    for c in (t[(7 - j if e & 2048 else j) * 8 + (7 - i if e & 1024 else i)],)])
        _TILES[(id(comp), e)] = im
    return _TILES[(id(comp), e)]


def as_map(cv, art):
    """The blockout as a collision-toolkit map, so the native movement model and the composition benchmark read it."""
    import core
    m = core.Map.__new__(core.Map); shapes = [(0, 0, 0, 0)]; cells = [(0, 255, 0)] * (128 * 128)
    event = {(x, ground_row(x, y)): 1 for x, y in EXIT}
    event.update({cell: DOOR_IDS[n] for n, cell in door_thresholds().items()})
    event[(CAVE[0], CAVE[1] + 1 + C // 2)] = FACILITY_EXIT
    for (x, g), s in cv.shape.items():
        if s not in shapes:
            shapes.append(s)
        cells[g * 128 + x] = (0, 255 if (x, g) in cv.blocked else event.get((x, g), 0), shapes.index(s))
    m.cells = cells; m.label = 'Nythera blockout'; m.terrain = terrain; m.viewer = viewer; m.lookup = mapfab.project().terrain_tables()
    m.d = dict(cells=cells, shapes=[list(s) for s in shapes], header=[0, 0, 2 * W, 2 * H, 3, 2, 1, 1, 1, 1, 0, 0], layers=[[0, 0, 16, 16, 0, 0, 255, 255]] * 3)
    m.gx0 = m.gz0 = 0; m.gx1, m.gz1 = W, H; m._art = art
    return m


def grid(cv):
    """The three native layers as (word, behaviour, shape) cells with the metatile and shape tables they index."""
    table = [(0, 0, 0, 0)]; index = {table[0]: 0}; m = as_map(cv, None); layers = []
    for li in range(3):
        layer = []
        for y in range(H):
            for x in range(W):
                words = tuple(cv.comp.final_word(e) for e in cv.cells[li][y][x])
                if words not in index:
                    index[words] = len(table); table.append(words)
                _, b, s = m.cells[y * 128 + x] if li == 0 else (0, 0, 0)
                layer.append((index[words] | (0x8000 if li == 0 else 0), b, s))
        layers.append(layer)
    return layers, table, [tuple(s) for s in m.d['shapes']]


def write_native(cv, out):
    """The map folder's files, in the form the December 9 exterior already links."""
    out.mkdir(parents=True, exist_ok=True); cv.comp.write(out); layers, table, shapes = grid(cv)
    (out / 'map.txt').write_text(mapfab.grid_text(SimpleNamespace(W=W, H=H, layers=layers), (0, 255, 0)))
    (out / 'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16', table, True))
    (out / 'shapes.tsv').write_text(mapfab.table_text('shape:u8\theight0:u8\theight1:u8\theight2:u8', shapes, False))
    # For the fog's semi-transparent sprites only: no layer is a first target, the ground (BG3) and the pool (BG2) are second
    # targets, all of the ground's light is kept and the wisps breathe between 4 and 6 sixteenths.
    (out / 'blend.tsv').write_text('control\t0x3c40\n' + ''.join(f'level\t0x10{v:02x}\t40\n' for v in (4, 5, 6, 5)) + 'jump\t0\nend\n')
    spec = dict(id='moonlightvillage', label='MoonlightVillage', size=[W, H], composite=True)
    primary = SimpleNamespace(dir='Garoh art composite', d={'header': [0, 0, 2 * W, 2 * H, 3, 2, 1, 1, 1, 1, 0, 0], 'layers': [[0, 0, 16, 16, 0, 0, 255, 255]] * 3})
    (out / 'map.s').write_text(mapfab.map_asm(spec, primary, {'ANIMATION': 'tileset_anims.tsv', 'BLEND': 'blend.tsv'}).replace('moonlightvillage.json', 'nythera_blockout.py'))


def walkable_inc(cv):
    """Open ground cells, for Northroad_NytheraSettleKeptPosition: an old save may stand where there is now rock or water."""
    rows = []
    for y in range(H):
        bits = [0] * ((W + 7) // 8)
        for x in range(W):
            if (x, y) not in cv.blocked:
                bits[x >> 3] |= 1 << (x & 7)
        rows.append('  { ' + ', '.join(f'0x{b:02x}' for b in bits) + ' },')
    return ('/* Generated by tools/ashfall_devkit/map_factory/nythera_blockout.py; do not edit.\n'
            ' * Nythera exterior (map row 265): walkable ground cells, bit x&7 of byte x>>3, one row per 16 px. */\n'
            f'#define NYTHERA_EXTERIOR_W {W}\n#define NYTHERA_EXTERIOR_H {H}\n'
            f'static const u8 sNytheraExteriorWalkable[{H}][{(W + 7) // 8}] = {{\n' + '\n'.join(rows) + '\n};\n')


def centre(x, y):
    """Actor pixel (x, height, z) of a screen cell's ground."""
    return x * 16 + 8, level(x, y)[0] * 8, ground_row(x, y) * 16 + 8


def scene_rows():
    """(entrance rows, actor rows) of the scene tables, from the same layout the map is drawn from."""
    arrive = {i: (x, y + 1) for n, i in DOOR_IDS.items() for x, y in (doors()[n],)}; arrive[FACILITY_EXIT] = (CAVE[0], CAVE[1] + 2)
    ent = ['{ 1, CONDITION_ALWAYS, 176, 0, 840, FACING_NORTH, 0, -1, -1, -1, -1, 0 },']
    for i in sorted(arrive):
        x, h, z = centre(*arrive[i]); ent.append(f'{{ {i}, CONDITION_ALWAYS, {x}, {h}, {z}, FACING_SOUTH, 0, -1, -1, -1, -1, 0 }},')
    act = []
    for sprite_, cond, place in [('VILLAGER', 'CONDITION_ALWAYS', RESIDENTS[i]) for i in range(8, 16)] + [('BURGUNDY', 'FLAG_MOONLIGHT_ATTACK_SEEN', VISITOR_FIRST),
                                                                                                       ('BURGUNDY', 'IF_FLAG_SET(FLAG_MOONLIGHT_ATTACK_SEEN)', VISITOR_RETURN)]:
        x, _, z = centre(*place); x = 176 if place == VISITOR_FIRST else x
        act.append(f'    {{ SPRITE_MOONLIGHT_{sprite_}, {cond}, MOVEMENT_TYPE_STAND, PIXELS({x}), PIXELS(0), PIXELS({z}), FACING_SOUTH, TALK_FACING_PARTY, 0 }},')
    return ent, act


def levels_sheet(cv, art, plan):
    """The same picture with each level's walkable ground tinted, at the place it is drawn."""
    import composition_bench as bench
    m = as_map(cv, art); play = bench.play_area(m, [tuple(plan['entry'])]); o = Image.new('RGBA', art.size); dr = ImageDraw.Draw(o)
    tint = {A: (250, 210, 90), B: (110, 220, 130), C: (80, 170, 255), D: (220, 130, 250)}
    for x, g in play:
        s = cv.shape[(x, g)]; h = s[1]; c = tint.get(h if s[0] == 0 else None, (255, 255, 255)); y = g * 16 - h * 8
        dr.rectangle([x * 16, y, x * 16 + 15, y + 15], fill=(*c, 105))
    return Image.alpha_composite(art.convert('RGBA'), o).convert('RGB'), play


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', type=Path); ap.add_argument('--install', action='store_true', help="write the game's own map folder")
    a = ap.parse_args(argv)
    if a.out and (mapfab.ROOT / 'games').resolve() in a.out.resolve().parents:
        raise SystemExit('--out is for previews; --install writes the game folder')
    if not a.out and not a.install:
        ap.error('give --out DIR or --install')
    cv, plan = build()
    if a.install:
        write_native(cv, mapfab.ROOT / 'games/tbs/src/map/fab_moonlightvillage')
        (mapfab.ROOT / 'games/tbs/src/scene/nythera_exterior_walkable.inc').write_text(walkable_inc(cv))
        print('\n'.join(scene_rows()[0] + scene_rows()[1]))
    if a.out:
        import composition_bench as bench
        out = a.out; out.mkdir(parents=True, exist_ok=True); write_native(cv, out / 'map'); art = render(cv); art.save(out / 'blockout.png')
        sheet, play = levels_sheet(cv, art, plan); sheet.save(out / 'levels.png')
        plan['native_model_cells'] = len(play); plan['unreached'] = [n for n, c in plan['targets'].items() if tuple(c) not in play]
        plan['benchmark'] = bench.analyse(as_map(cv, art), [tuple(plan['entry'])])[0]
        (out / 'plan.json').write_text(json.dumps(plan, indent=1) + '\n'); print(json.dumps(plan))


if __name__ == '__main__':
    sys.exit(main())
