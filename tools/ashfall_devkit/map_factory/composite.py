#!/usr/bin/env python3
"""Composite tilesets: one map-local tileset built from the pictures of several native maps.

A native map row borrows one tileset (palette plus sheets A-D), so a Map Factory library could only mix maps
that share it: Tolbi's stucco houses could never stand beside the Tolbi Docks pier or Vale's trees. A composite
gives the generated map its own palette and sheets, as Alderwatch's folders already have, holding exactly
the 8x8 tiles and 16-colour palette rows its cells use, from any native maps.

Rules (GBA limits the build cannot exceed; each is a hard error with the numbers):
  - tiles: 1024 unique 8x8 tiles (sheets A and B; every layer uses character base 1). Tile 0 stays blank.
  - palette: 14 rows of 16 colours (the 16x14 palette image every map uses). Rows are deduplicated by colour.
  - animated tiles: each animation destination a cell uses gets its own tile; the source's animation script
    is rewritten for the composite (frames re-indexed into its palette, stored in sheet D), so water moves.
Append-only: an existing composite on disk is loaded first and only grows, so selective rebuilds keep every
other cell's tile and palette numbers.
"""
import sys
import random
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

    def __init__(self, existing=None, tile_exact=False):
        if tile_exact and existing is not None:
            raise LimitError("tile_exact requires fresh palette resources")
        self.tile_exact = tile_exact
        self.tiles = [BLANK]; self.tile_index = {BLANK: 0}
        self.rows = []                                # real rows: [16 RGB colours], slot 0 transparent
        self.fixed = 0                                # rows loaded from disk keep their slots
        self.vrows = {}; self.vrow_rgb = []; self.vrow_used = []; self.vrow_home = {}
        self.vtiles = []; self.vtile_index = {}; self.vtile_final = {}
        self.cache = {}; self.frozen = set(); self.unresolved = 0; self.sources = set()
        self.anim_use = {}; self._anim = {}; self.d_tiles = []; self.d_index = {}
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
        # tiles an existing animation writes: a rebuild gives the same animated cells the same slots
        self.loaded_anim = {}
        if (d / 'tileset_anims.tsv').is_file():
            for line in (d / 'tileset_anims.tsv').read_text().splitlines():
                f = line.split('\t')
                if f[0] == 'frame' and int(f[3], 0) < len(self.tiles):
                    self.loaded_anim.setdefault(self.tiles[int(f[3], 0)], set()).add(int(f[3], 0))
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
        script = self.anim_script()
        if script:
            (out / 'tileset_anims.tsv').write_text(script)
        tiles = self.tiles + [BLANK] * (3 * 512 - len(self.tiles)) + self.d_tiles + [BLANK] * (512 - len(self.d_tiles))
        for k, name in enumerate(('tiles_a.png', 'tiles_b.png', 'tiles_c.png', 'tiles_d.png')):
            sheet = Image.new('P', (SHEET_W, SHEET_H)); sheet.putpalette(flat); px = [0] * (SHEET_W * SHEET_H)
            if k != 2:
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

    def translate(self, src, li, row, palette_scale=None):
        """A source metatile row (four tile words, as drawn on layer li of src) as composite words; until
        finalize() the words are placeholders (PLACEHOLDER | vtile << 2 | flips)."""
        key = (src.ref, li, row, palette_scale)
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
            overrides = None; animated = a - 512 in anim
            if animated:
                # An animation's destination tile shows its first frame in the sheet; it gets its own slot (never
                # shared with a still tile) and the source's animation is rewritten for it (anim_script()).
                self.frozen.add((src.dir, a)); overrides = self._first_frames(src)
            pix = tuple(viewer.tile_pixels(art, a, 0, overrides))
            if pix == BLANK:
                out.append(0); continue
            used = {i for i in pix if i}
            if animated:
                for f in self._anim_info(src)['frames'].get(a - 512, []):
                    used |= {i for i in f if i}
            vk = (src.dir, e >> 12, palette_scale)
            if self.tile_exact:
                # Each 8x8 tile selects its own palette bank in GBA hardware.
                # Split the donor row by actual per-tile colour requirements,
                # retaining the union across every frame of an animated tile.
                vk = (src.ref, e >> 12, palette_scale, tuple(sorted(used)))
            v = self.vrows.get(vk)
            if v is None:
                v = self.vrows[vk] = len(self.vrow_rgb)
                row = [tuple(c) for c in src.d['palette'][(e >> 12) * 16:((e >> 12) + 1) * 16]]
                if len(row) < 16:                      # a row past the map's 14 (the game fills it elsewhere)
                    self.short_rows = getattr(self, 'short_rows', 0) + 1; row += [(0, 0, 0)] * (16 - len(row))
                if palette_scale is not None:
                    # Map-local art variation; keep transparent index zero and
                    # quantize the donor colours to native GBA channel steps.
                    row = [row[0]] + [tuple(min(248, ((c * n + 400) // 800) * 8)
                                           for c, n in zip(rgb, palette_scale)) for rgb in row[1:]]
                self.vrow_rgb.append(row); self.vrow_used.append(set())
            self.vrow_used[v] |= used
            tk = (v, pix) if not animated else (v, ('anim', src.ref, a - 512, pix)); ti = self.vtile_index.get(tk)
            if ti is None:
                ti = self.vtile_index[tk] = len(self.vtiles); self.vtiles.append(tk)
                if animated:
                    self.anim_use[(src.ref, a - 512, v)] = ti
            out.append(PLACEHOLDER | ti << 2 | (e >> 10) & 3)
        self.cache[key] = tuple(out)
        return self.cache[key]

    def merge_words(self, front, back):
        """One still tile word showing `front` over `back`, pixel by pixel; both are words translate() gave.

        Use this to put two source layers on one plane. `front or back` picks whole 8-pixel tiles, so wherever an
        overhang only partly fills a tile the wall behind it vanishes: that cut the eaves off Nythera's huts. An
        animated tile cannot be baked into a still one: the front word is kept. More than 15 colours is an error."""
        if not front or not back:
            return front or back
        pix = []
        for w in (front, back):
            row, art = self.vtiles[(w & (PLACEHOLDER - 1)) >> 2]
            if len(art) == 4:
                return front
            at = [art[(7 - j if w & 2 else j) * 8 + (7 - i if w & 1 else i)] for j in range(8) for i in range(8)]
            pix.append([self.vrow_rgb[row][v] if v else None for v in at])
        rgb = [a if a is not None else b for a, b in zip(*pix)]; colours = sorted({c for c in rgb if c is not None})
        if len(colours) > 15:
            raise LimitError(f'a merged tile needs {len(colours)} colours; a palette row holds 15')
        key = ('merged', tuple(colours))
        if key not in self.vrows:
            self.vrows[key] = len(self.vrow_rgb); self.vrow_rgb.append([(0, 0, 0)] + colours + [(0, 0, 0)] * (15 - len(colours)))
            self.vrow_used.append(set(range(1, len(colours) + 1)))
        tile = (self.vrows[key], tuple(colours.index(c) + 1 if c is not None else 0 for c in rgb))
        if tile not in self.vtile_index:
            self.vtile_index[tile] = len(self.vtiles); self.vtiles.append(tile)
        return PLACEHOLDER | self.vtile_index[tile] << 2

    def _anim_info(self, src):
        """A source's tileset animation as channels of commands, and every frame's pixels per destination tile
        (from the RAM sheet D for sources 1536 and up, else from the sheets), in source indices."""
        if src.ref in self._anim:
            return self._anim[src.ref]
        import viewer
        info = dict(channels=[], frames={}, sources={}, ok=True); self._anim[src.ref] = info
        text = src.d.get('animText')
        if not text:
            return info
        ram = None
        if src.d.get('ramPath'):
            import mapfab
            with Image.open(mapfab.ROOT / src.d['ramPath']) as im:
                ram = _sheet_tiles([v & 15 for v in im.getdata()], im.width)
        cur = None
        for line in text.splitlines():
            op, *f = line.split('\t'); v = [int(x, 0) for x in f]
            if op == 'channel':
                cur = []; info['channels'].append((v[0], cur))
            elif op == 'frame':
                cur.append(('frame',) + tuple(v))
                a, n, b, _ = v
                for k in range(n):
                    if a + k >= 1536:
                        pix = ram[a + k - 1536] if ram else BLANK
                    else:
                        pix = viewer.tile_pixels(src.d['art'], a + k + 512, 0)
                    pix = tuple(pix); info['sources'][a + k] = pix
                    info['frames'].setdefault(b + k, []).append(pix)
            elif op == 'jump':
                cur.append(('jump', v[0]))
                if v[0] not in (0, 255):
                    info['ok'] = False                     # a jump into the middle of a channel: not rewritten
            elif op == 'stop':
                cur.append(('stop',))
        return info

    def anim_script(self):
        """The composite's own tileset animation (tileset_anims.tsv text) or None: every source channel that
        writes a tile this map uses, its copies redirected to the composite's slots, frames re-indexed into the
        composite palette and stored in sheet D (tiles 1536 and up). A copy of n tiles becomes n one-tile copies
        with the original wait on the last, so the timing is the source's."""
        self.finalize()
        if not self.anim_use:
            return None
        lines = []; chan = 0; tol = getattr(self, 'tolerance', 0)
        for sref, info in self._anim.items():
            if not info['ok']:
                continue
            for _, cmds in info['channels']:
                out = []; used = False
                for c in cmds:
                    if c[0] == 'frame':
                        _, a, n, b, w = c; emitted = []
                        for k in range(n):
                            for (sr, vi, v), ti in self.anim_use.items():
                                if sr != sref or vi != b + k:
                                    continue
                                r, dest = self.vtile_final[ti]; row = self.rows[r]; src_rgb = self.vrow_rgb[v]
                                f = info['sources'][a + k]
                                pix = tuple(self._near(row, src_rgb[i], tol) or 0 if i else 0 for i in f)
                                d = self.d_index.get(pix)
                                if d is None:
                                    d = len(self.d_tiles)
                                    if d >= 512:
                                        raise LimitError('composite animation frames need more than 512 tiles of sheet D')
                                    self.d_tiles.append(pix); self.d_index[pix] = d
                                emitted.append(['frame', 1536 + d, 1, dest, 0])
                        if emitted:
                            used = True; emitted[-1][4] = w; out += emitted
                        else:
                            out.append(['frame', 0, 1, 0, w])      # keeps the channel's timing: tile 0 onto itself
                    elif c[0] == 'jump':
                        out.append(['jump', c[1]])
                    else:
                        out.append(['stop'])
                if used:
                    if chan >= 16:
                        raise LimitError('composite animation needs more than 16 channels')
                    lines.append(f'channel\t0x{chan:x}')
                    for o in out:
                        if o[0] == 'frame':
                            lines.append(f'frame\t0x{o[1]:x}\t{o[2]}\t0x{o[3]:x}\t{o[4]}')
                        elif o[0] == 'jump':
                            lines.append(f'jump\t{o[1]}')
                        else:
                            lines.append('stop')
                    chan += 1
        if not lines:
            return None
        return '\n'.join(lines + ['end']) + '\n'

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
        if self.tile_exact:
            if tol != 0:
                return None
            if not self.rows and not self.vrow_home:
                return self._pack_tile_exact()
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

    def _pack_tile_exact(self):
        """Bounded deterministic search over exact per-tile colour sets.

        Only maximal requirements need packing: a subset can use any bank
        containing it. The search is heuristic, not a proof of infeasibility.
        Every tile (including all animation frames) retains its own exact set.
        """
        sets = [frozenset(self.vrow_rgb[v][i] for i in used)
                for v, used in enumerate(self.vrow_used)]
        unique = sorted(set(sets), key=lambda r: (-len(r), sorted(r)))
        maximal = []
        for r in unique:
            if not any(r <= q for q in maximal):
                maximal.append(r)
        best = None
        for seed in range(32):
            rng = random.Random(seed)
            order = list(maximal)
            rng.shuffle(order)
            if seed % 3 == 0:
                order.sort(key=lambda r: -len(r))
            elif seed % 3 == 1:
                order.sort(key=lambda r: -(len(r) + rng.random()*4))
            banks = []
            for r in order:
                choices = [(len(r-q), -len(q), i) for i, q in enumerate(banks)
                           if len(r | q) <= 15]
                if choices:
                    banks[min(choices)[2]] |= r
                else:
                    banks.append(r)
            if len(banks) <= PALETTE_ROWS and (best is None or
                    (len(banks), sum(map(len,banks))) < (len(best), sum(map(len,best)))):
                best = banks
        if best is None:
            return None
        home = {v: next(i for i, q in enumerate(best) if r <= q)
                for v, r in enumerate(sets)}
        rows = [[(0,0,0)] + sorted(q) + [None]*(15-len(q)) for q in best]
        return rows, home

    def finalize(self):
        """Pack every source row's used colours into composite rows, then place each tile (pixels re-indexed
        to its row's slots). Exact colours first; if the rows overflow, near colours (within one, two, three or
        four GBA steps a channel) share a slot, and report() says how far that went. Incremental: rows and
        tiles placed by an earlier call keep their numbers."""
        if any(v not in self.vrow_home for v in range(len(self.vrow_rgb))):
            for tol in ((0,) if self.tile_exact else self.TOLERANCES):
                packed = self._pack(tol)
                if packed:
                    self.rows, self.vrow_home = packed; self.tolerance = max(getattr(self, 'tolerance', 0), tol); break
            else:
                if self.tile_exact:
                    raise LimitError('tile_exact: bounded exact palette search did not fit 14 banks')
                raise LimitError(f'composite palette full: the colours the map uses need more than {PALETTE_ROWS} rows '
                                 f'of 15 even merging colours {self.TOLERANCES[-1] // 8} GBA steps apart (sources '
                                 f'{sorted(self.sources)}); use fewer prefabs from one of them')
        for ti, (v, pix) in enumerate(self.vtiles):
            if ti in self.vtile_final:
                continue
            animated = len(pix) == 4 and pix[0] == 'anim'
            if animated:
                pix = pix[3]
            r = self.vrow_home[v]; row = self.rows[r]; src = self.vrow_rgb[v]; tol = getattr(self, 'tolerance', 0)
            slot = {i: self._near(row, src[i], tol) for i in set(pix) if i}
            mapped = tuple(slot[i] if i else 0 for i in pix)
            reuse = getattr(self, 'loaded_anim', {}).get(mapped)
            if animated and reuse:
                self.vtile_final[ti] = (r, reuse.pop()); continue
            if animated:                                   # its own tile: the animation overwrites it in VRAM
                t = len(self.tiles)
                if t >= TILE_LIMIT:
                    raise LimitError(f'composite tiles full: more than {TILE_LIMIT} unique 8x8 tiles')
                self.tiles.append(mapped); self.vtile_final[ti] = (r, t)
            else:
                self.vtile_final[ti] = (r, self._tile(mapped))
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

    def palette_capacity(self):
        """Measure allocated colors, not the tolerance selected by the packer.

        Fixed disk rows have no writable slots: padded black entries cannot be
        distinguished from intentionally used black without an allocation receipt.
        This conservative count is not a guarantee that a new donor can fit.
        """
        self.finalize()
        tol = getattr(self, 'tolerance', 0)
        assigned = [set() for _ in self.rows]
        # Also inspect already encoded tiles, since a later incremental
        # allocation may add a closer color without rewriting old tile indices.
        encoded = {}
        for ti,(v,pix) in enumerate(self.vtiles):
            if len(pix)==4 and pix[0]=='anim': pix=pix[3]
            r,t=self.vtile_final[ti]
            for i,j in zip(pix,self.tiles[t]):
                if i: encoded.setdefault((v,i),set()).add(j)
        worst = changed = total = 0
        for v, indices in enumerate(self.vrow_used):
            r = self.vrow_home[v]
            for i in sorted(indices):
                c = self.vrow_rgb[v][i]
                slot = self._near(self.rows[r], c, tol)
                if slot is None:
                    raise LimitError('composite source color has no mapped slot')
                slots=encoded.get((v,i),set()) | {slot}
                if 0 in slots or any(self.rows[r][j] is None for j in slots):
                    raise LimitError('composite source color mapped to transparent or unassigned slot')
                assigned[r].update(slots)
                delta = max(abs(a-b) for j in slots for a,b in zip(c,self.rows[r][j]))
                worst = max(worst,delta); changed += bool(delta); total += 1
        rows = [dict(row=i,allocated_slots=sum(c is not None for c in r[1:]),
                     writable_slots=0 if i < self.fixed else r[1:].count(None),
                     source_referenced_slots=len(assigned[i]),fixed=i < self.fixed)
                for i,r in enumerate(self.rows)]
        return dict(free_rows=PALETTE_ROWS-len(rows),
                    writable_slots_in_allocated_rows=sum(r['writable_slots'] for r in rows),
                    source_color_references=total, changed_color_references=changed,
                    max_channel_error=worst, rows=rows,
                    note='Color references counted per source palette row; writable slots do not guarantee donor fit. Explicit authored palette scaling precedes this comparison.')

    def report(self):
        self.finalize()
        return dict(tiles=len(self.tiles), tile_limit=TILE_LIMIT, palette_rows=len(self.rows), palette_limit=PALETTE_ROWS,
                    source_rows=len(self.vrow_rgb), colour_merge_steps=getattr(self, 'tolerance', 0) // 8, sources=sorted(self.sources), animated_tiles=len(self.anim_use), animation_frames_in_sheet_d=len(self.d_tiles),
                    unresolved_tile_words=self.unresolved, rows_beyond_map_palette=getattr(self, 'short_rows', 0),
                    palette_capacity=self.palette_capacity())


if __name__ == '__main__':
    sys.exit('composite.py is a library; mapfab.py uses it when a spec says "composite": true')
