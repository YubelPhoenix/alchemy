#!/usr/bin/env python3
"""Composite tilesets: one map-local tileset built from the pictures of several native maps.

A native map row borrows one tileset (palette plus sheets A-D), so a Map Factory library could only mix maps
that share it: Tolbi's stucco houses could never stand beside the Tolbi Docks pier or Vale's trees. A composite
gives the generated map its own palette and sheets, as Alderwatch's folders already have, holding exactly
the 8x8 tiles and 16-colour palette rows its cells use, from any native maps.

Rules (GBA limits the build cannot exceed; each is a hard error with the numbers):
  - tiles: 1024 unique 8x8 tiles (sheets A and B; every layer uses character base 1). Tile 0 stays blank.
  - palette: 14 rows of 16 colours (the 16x14 palette image every map uses). Rows are deduplicated by colour.
  - animated tiles: a cell whose picture is a tileset animation's destination keeps the frame the source
    sheet holds; the animation itself does not run (reported as `animated_tiles_frozen`).
Append-only: an existing composite on disk is loaded first and only grows, so selective rebuilds keep every
other cell's tile and palette numbers.
"""
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
TILE_LIMIT = 1024
PALETTE_ROWS = 14
SHEET_W, SHEET_H = 256, 128          # 32 x 16 tiles = 512 per sheet
BLANK = (0,) * 64


def _sheet_tiles(pix, width=SHEET_W):
    cols = width // 8; out = []
    for t in range(len(pix) // 64):
        sx, sy = t % cols * 8, t // cols * 8
        out.append(tuple(pix[(sy + y) * width + sx + x] for y in range(8) for x in range(8)))
    return out


class LimitError(Exception):
    pass


PLACEHOLDER = 1 << 24          # a tile word before finalize(): PLACEHOLDER | vtile << 2 | flips


class Composite:
    """Tiles are collected as they are used and placed in palette rows only at finalize(): each source palette
    row contributes just the colours its used tiles draw, and rows are packed together (a composite row holds
    up to 15 colours plus transparency), so two maps' tilesets fit when the colours they actually use fit."""

    def __init__(self, existing=None):
        self.tiles = [BLANK]; self.tile_index = {BLANK: 0}
        self.rows = []                                # real rows: [16 RGB colours], slot 0 transparent
        self.fixed = 0                                # rows loaded from disk keep their slots
        self.vrows = {}; self.vrow_rgb = []; self.vrow_used = []; self.vrow_home = {}
        self.vtiles = []; self.vtile_index = {}; self.vtile_final = {}
        self.cache = {}; self.frozen = set(); self.unresolved = 0; self.sources = set()
        if existing and (Path(existing) / 'palette.png').is_file() and (Path(existing) / 'tiles_a.png').is_file():
            self._load(Path(existing))

    # -- persistence
    def _load(self, d):
        with Image.open(d / 'palette.png') as im:
            rgb = list(im.convert('RGB').getdata())
        for r in range(PALETTE_ROWS):
            row = [tuple(c) for c in rgb[r * 16:(r + 1) * 16]]
            if any(c != (0, 0, 0) for c in row[1:]):
                self.rows.append(row)
        self.fixed = len(self.rows)
        tiles = []
        for name in ('tiles_a.png', 'tiles_b.png'):
            with Image.open(d / name) as im:
                tiles += _sheet_tiles([v & 15 for v in im.getdata()], im.width)
        last = max((i for i, t in enumerate(tiles) if t != BLANK), default=0)
        self.tiles = tiles[:last + 1] or [BLANK]
        self.tile_index = {}
        for i, t in enumerate(self.tiles):
            self.tile_index.setdefault(t, i)

    def write(self, out):
        out = Path(out); self.finalize()
        pal = [c for row in self._filled() for c in row] + [(0, 0, 0)] * (16 * PALETTE_ROWS - 16 * len(self.rows))
        im = Image.new('P', (16, PALETTE_ROWS)); im.putpalette([v for c in pal for v in c] + [0] * (768 - 3 * len(pal)))
        im.putdata(list(range(16 * PALETTE_ROWS))); im.save(out / 'palette.png')
        first = list(self._filled()[0]) if self.rows else [(0, 0, 0)] * 16
        flat = [v for c in first for v in c] + [0] * (768 - 48)
        tiles = self.tiles + [BLANK] * (4 * 512 - len(self.tiles))
        for k, name in enumerate(('tiles_a.png', 'tiles_b.png', 'tiles_c.png', 'tiles_d.png')):
            sheet = Image.new('P', (SHEET_W, SHEET_H)); sheet.putpalette(flat); px = [0] * (SHEET_W * SHEET_H)
            if k < 2:
                for t in range(512):
                    tile = tiles[k * 512 + t]; sx, sy = t % 32 * 8, t // 32 * 8
                    for y in range(8):
                        px[(sy + y) * SHEET_W + sx:(sy + y) * SHEET_W + sx + 8] = tile[y * 8:y * 8 + 8]
            sheet.putdata(px); sheet.save(out / name)

    # -- collection
    def _tile(self, pix):
        t = self.tile_index.get(pix)
        if t is None:
            t = len(self.tiles)
            if t >= TILE_LIMIT:
                raise LimitError(f'composite tiles full: more than {TILE_LIMIT} unique 8x8 tiles '
                                 f'(sources {sorted(self.sources)}); use fewer distinct prefabs on this map')
            self.tiles.append(pix); self.tile_index[pix] = t
        return t

    def translate(self, src, li, row):
        """A source metatile row (four tile words, as drawn on layer li of src) as composite words; until
        finalize() the words are placeholders (PLACEHOLDER | vtile << 2 | flips)."""
        key = (src.ref, li, row)
        if key in self.cache:
            return self.cache[key]
        import viewer
        self.sources.add(src.dir)
        base = src.d['header'][7 + li]; art = src.d['art']
        anim = set((src.d.get('animationInventory') or {}).get('destinationTiles') or [])
        out = []
        for e in row:
            a = base * 512 + (e & 1023); block = a // 512
            if not 1 <= block <= len(art):
                self.unresolved += 1; out.append(0); continue
            overrides = None
            if a - 512 in anim:
                # The sheet holds no picture for an animation's destination tile: take the animation's first
                # frame (what the game shows at tick 0); the composite does not run the animation.
                self.frozen.add((src.dir, a)); overrides = self._first_frames(src)
            pix = tuple(viewer.tile_pixels(art, a, 0, overrides))
            if pix == BLANK:
                out.append(0); continue
            vk = (src.dir, e >> 12); v = self.vrows.get(vk)
            if v is None:
                v = self.vrows[vk] = len(self.vrow_rgb)
                row = [tuple(c) for c in src.d['palette'][(e >> 12) * 16:((e >> 12) + 1) * 16]]
                if len(row) < 16:                      # a row past the map's 14 (the game fills it elsewhere)
                    self.short_rows = getattr(self, 'short_rows', 0) + 1; row += [(0, 0, 0)] * (16 - len(row))
                self.vrow_rgb.append(row); self.vrow_used.append(set())
            self.vrow_used[v] |= {i for i in pix if i}
            tk = (v, pix); ti = self.vtile_index.get(tk)
            if ti is None:
                ti = self.vtile_index[tk] = len(self.vtiles); self.vtiles.append(tk)
            out.append(PLACEHOLDER | ti << 2 | (e >> 10) & 3)
        self.cache[key] = tuple(out)
        return self.cache[key]

    def _first_frames(self, src):
        if not hasattr(self, '_frames'):
            self._frames = {}
        if src.ref not in self._frames:
            import mapfab
            try:
                self._frames[src.ref], _ = mapfab.project().animation_state(src.row, 0)
            except Exception:                    # an animation the viewer cannot run: keep the sheet's tile
                self._frames[src.ref] = None
        return self._frames[src.ref]

    # -- packing
    TOLERANCES = (0, 8, 16, 24, 32)      # per-channel colour distance (8 = one GBA colour step)

    def _near(self, row, c, tol):
        best = None
        for i in range(1, 16):
            o = row[i]
            if o is not None:
                d = max(abs(o[0] - c[0]), abs(o[1] - c[1]), abs(o[2] - c[2]))
                if d <= tol and (best is None or d < best[0]):
                    best = (d, i)
        return None if best is None else best[1]

    def _pack(self, tol):
        """Rows after packing every unplaced source row at colour tolerance tol, or None if they overflow."""
        rows = [list(r) for r in self.rows]; home = dict(self.vrow_home); slots = {}
        todo = sorted((v for v in range(len(self.vrow_rgb)) if v not in home), key=lambda v: -len(self.vrow_used[v]))
        for v in todo:
            colors = sorted({self.vrow_rgb[v][i] for i in self.vrow_used[v]}); best = None
            for r, row in enumerate(rows):
                missing = [c for c in colors if self._near(row, c, tol) is None]
                free = sum(1 for c in row[1:] if c is None) if r >= self.fixed else 0
                if len(missing) <= free and (best is None or len(missing) < best[1]):
                    best = (r, len(missing))
            if best is None:
                if len(rows) >= PALETTE_ROWS:
                    return None
                rows.append([self.vrow_rgb[v][0]] + [None] * 15); best = (len(rows) - 1, 0)
            row = rows[best[0]]
            for c in colors:
                if self._near(row, c, tol) is None:
                    row[row.index(None, 1)] = c
            home[v] = best[0]
        return rows, home

    def finalize(self):
        """Pack every source row's used colours into composite rows, then place each tile (pixels re-indexed
        to its row's slots). Exact colours first; if the rows overflow, near colours (within one, two, three or
        four GBA steps a channel) share a slot, and report() says how far that went. Incremental: rows and
        tiles placed by an earlier call keep their numbers."""
        if any(v not in self.vrow_home for v in range(len(self.vrow_rgb))):
            for tol in self.TOLERANCES:
                packed = self._pack(tol)
                if packed:
                    self.rows, self.vrow_home = packed; self.tolerance = max(getattr(self, 'tolerance', 0), tol); break
            else:
                raise LimitError(f'composite palette full: the colours the map uses need more than {PALETTE_ROWS} rows '
                                 f'of 15 even merging colours {self.TOLERANCES[-1] // 8} GBA steps apart (sources '
                                 f'{sorted(self.sources)}); use fewer prefabs from one of them')
        for ti, (v, pix) in enumerate(self.vtiles):
            if ti in self.vtile_final:
                continue
            r = self.vrow_home[v]; row = self.rows[r]; src = self.vrow_rgb[v]; tol = getattr(self, 'tolerance', 0)
            slot = {i: self._near(row, src[i], tol) for i in set(pix) if i}
            self.vtile_final[ti] = (r, self._tile(tuple(slot[i] if i else 0 for i in pix)))
        return self

    def _filled(self):
        return [[c if c is not None else (0, 0, 0) for c in row] for row in self.rows]

    def final_word(self, w):
        if not w & PLACEHOLDER:
            return w
        r, t = self.vtile_final[(w & (PLACEHOLDER - 1)) >> 2]
        return r << 12 | (w & 3) << 10 | t

    # -- what the renderer and reports need
    def art(self):
        self.finalize()
        tiles = self.tiles + [BLANK] * (3 * 512 - len(self.tiles)); sheets = []
        for k in range(3):
            px = [0] * (SHEET_W * SHEET_H)
            for t in range(512):
                tile = tiles[k * 512 + t]; sx, sy = t % 32 * 8, t // 32 * 8
                for y in range(8):
                    px[(sy + y) * SHEET_W + sx:(sy + y) * SHEET_W + sx + 8] = tile[y * 8:y * 8 + 8]
            sheets.append((SHEET_W, px))
        return sheets

    def palette(self):
        self.finalize()
        return [c for row in self._filled() for c in row] + [(0, 0, 0)] * (16 * PALETTE_ROWS - 16 * len(self.rows))

    def report(self):
        self.finalize()
        return dict(tiles=len(self.tiles), tile_limit=TILE_LIMIT, palette_rows=len(self.rows), palette_limit=PALETTE_ROWS,
                    source_rows=len(self.vrow_rgb), colour_merge_steps=getattr(self, 'tolerance', 0) // 8, sources=sorted(self.sources), animated_tiles_frozen=len(self.frozen),
                    unresolved_tile_words=self.unresolved, rows_beyond_map_palette=getattr(self, 'short_rows', 0))


if __name__ == '__main__':
    sys.exit('composite.py is a library; mapfab.py uses it when a spec says "composite": true')
