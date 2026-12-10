#!/usr/bin/env python3
"""Ashfall Map Factory: specification-driven native map generation.

    mapfab.py sources   [--group]                         maps and their tileset groups (JSON)
    mapfab.py suggest   SOURCE                             candidate prefab rectangles from a native map
    mapfab.py view      SOURCE [--rect x,y,w,h] --png P     render a source region with a labelled cell grid
    mapfab.py prefabs   LIBRARY [--tag T] [--sheet PNG]    list a library's prefabs/terrains, contact sheet
    mapfab.py build     SPEC [--out DIR] [--only SECTION] [--preview PNG] [--overlay PNG]
    mapfab.py check     SPEC [--out DIR] [--json FILE]     rebuild in memory and compare: damage, reachability, composition, budget
    mapfab.py repair    SPEC [--out DIR] [--apply]          restore damaged prefab cells (provenance-proven only)
    mapfab.py integrate SPEC --plan|--apply|--rollback JOURNAL   (see integrate.py)

Every command prints one JSON object on stdout (machine-readable for GPT); --human adds a summary on stderr.

Model. A generated map borrows one native tileset: the palette and tile sheets of a PRIMARY source map row,
its per-layer priorities and character bases, and its animation/blend scripts. Prefabs are rectangles of
native maps that share that tileset (same palette, sheets, priorities and character bases); they are
referenced, never copied into the library, so the library cannot drift from the art it names. Metatiles
and shapes a prefab needs are merged into the generated map's own tables (primary table first, unchanged,
then appended rows; append-only across rebuilds, so selective regeneration never renumbers cells).

Determinism. Every op draws from random.Random(f"{seed}:{section}:{op index}"); a section's ops are
clipped to its rectangle and read occupancy only inside it, so changing one section never changes
another. --only SECTION rewrites only that section's rectangle in an existing output.

Evidence level of every check here is STATIC. Gameplay acceptance needs the emulator runner.
"""
import argparse, copy, hashlib, json, os, random, re, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(os.environ.get('ASHFALL_ROOT') or HERE.parents[2]).resolve()
sys.path.insert(0, str(ROOT / 'tools/qa/map_graphics'))
sys.path.insert(0, str(ROOT / 'tools/qa/collision'))
import viewer, terrain  # noqa: E402

MAPDIR = 'games/tbs/src/map'
MB_WALL = 255
MB_CLIMB = 253   # a ladder cell: the party climbs between heights instead of being stopped by the drop
GRID = 128


class FabError(Exception):
    pass


def need(ok, msg):
    if not ok:
        raise FabError(msg)


# --------------------------------------------------------------------------- sources

_PROJECT = None


def project():
    global _PROJECT
    if _PROJECT is None:
        _PROJECT = viewer.Project(str(ROOT))
    return _PROJECT


def map_dir_of(label):
    rel, _ = project().headers[label]
    return str(Path(rel).parent.relative_to(MAPDIR))


class Source:
    """One native map row seen through its three layer windows, in cells."""
    _cache = {}

    @classmethod
    def get(cls, ref):
        if ref not in cls._cache:
            cls._cache[ref] = cls(ref)
        return cls._cache[ref]

    def __init__(self, ref):
        P = project(); self.ref = ref
        name, _, row = ref.partition('@')
        rows = [i for i, r in enumerate(P.rows) if i != 1 and r[0] in P.headers and map_dir_of(r[0]) == name]
        need(rows, f'source {name!r}: no gMaps row uses games/tbs/src/map/{name}/map.s')
        if row:
            need(int(row) in rows, f'source {ref!r}: row {row} does not use that map'); self.row = int(row)
        else:
            self.row = rows[0]
        self.dir = name; self.d = d = P.load(self.row); hd = d['header']
        need(hd[0] == 0 and hd[1] == 0, f'{ref}: map bounds must start at 0,0')
        need(all(l[0] % 2 == 0 and l[1] % 2 == 0 for l in d['layers']), f'{ref}: odd layer offsets unsupported')
        need(all(l[2:6] == [16, 16, 0, 0] for l in d['layers']), f'{ref}: parallax/drifting layers unsupported')
        self.W, self.H = (hd[2] + 1) // 2, (hd[3] + 1) // 2
        self.offs = [(l[0] // 2, l[1] // 2) for l in d['layers']]
        self.labels = P.rows[self.row]
        # Prefabs mix only within one tileset: palette, sheets A-C (+ animation sheet D), priorities, char bases.
        self.key = tuple(self.labels[1:6]) + tuple(hd[4:10])
        self._transparent = {}

    def cell(self, li, x, y):
        ox, oy = self.offs[li]
        return self.d['cells'][((oy + y) % GRID) * GRID + (ox + x) % GRID]

    def grounded(self, li, x, y, base):
        """Cell at screen (x, y) with the collision of the ground it shows, rebased from `base` to 0:
        (metatile word, behavior, shape row as a tuple)."""
        p = self.cell(li, x, y)[0]
        _, b, z = self.cell(li, x, y + base // 2)
        row = list(self.d['shapes'][z])
        if base:
            k = row[0] & 15
            for i in (1, 2, 3):
                v = row[i] if k == 11 or row[i] < 128 else row[i] - 256
                row[i] = (v - base) & 255 if k != 11 else max(0, v - base)
        return (p, b, tuple(row))

    def auto_base(self, rect):
        """The ground height an object in `rect` stands on: the even height h for which the rows h/2 below
        the picture are most often flat ground at exactly h (self-consistent displacement)."""
        x, y, w, h = rect; best = (0, -1)
        heights = sorted({r[1] for r in self.d['shapes'] if (r[0] & 15) in (0, 14, 15) and r[1] < 128 and r[1] % 2 == 0})
        for hb in heights:
            n = 0
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    _, b, z = self.cell(0, xx, yy + hb // 2); r = self.d['shapes'][z]
                    n += (r[0] & 15) in (0, 14, 15) and r[1] == hb and b != MB_WALL
            if n > best[1]:
                best = (hb, n)
        return best[0]

    def transparent(self, li, idx):
        """True when metatile idx draws nothing on layer li (every pixel index 0)."""
        k = (li, idx)
        if k not in self._transparent:
            base = self.d['header'][7 + li]; ok = True
            for e in self.d['mt'][idx]:
                a = base * 512 + (e & 1023)
                if not 1 <= a // 512 <= 3:
                    ok = False; break
                if any(viewer.tile_pixels(self.d['art'], a, e)):
                    ok = False; break
            self._transparent[k] = ok
        return self._transparent[k]

    def asset(self, kind):
        """Source TSV of the primary's ANIMATION/BLEND script, or None."""
        _, s = project().headers[self.labels[0]]
        m = re.search(r'^\.L' + re.escape(self.labels[0]) + '_' + kind + r':\s*\n\s*\.incbin\s+"([^"]+)"', s, re.M)
        return viewer.Project.source(m[1], kind) if m else None


# --------------------------------------------------------------------------- library

def library_path(name):
    p = Path(name)
    return p if p.suffix == '.tsv' and p.exists() else HERE / 'prefabs' / f'{name}.tsv'


class Library:
    """prefabs/<name>.tsv: kind  name  source  x  y  w  h  tags  mask  base  note.
    The rectangle is in SCREEN cells (what the render shows). Golden Sun's grid is pseudo-3D: a cell's
    picture is drawn where it appears, but its behavior and shape describe the ground, which on raised
    terrain lies height/16 cells further south. `base` is the ground height (in the shape table's 8-pixel
    units, even, or `auto`) the object stands on: its collision is read from the rows `base/2` below the
    picture and its heights are rebased to 0, the generated map's ground.
    kind terrain: the layer-0 cells of the rectangle are a weighted palette of ground variants.
    kind prefab:  all three layers of the rectangle; mask names a terrain whose pictures are left out
                  of layer 0 when placing (so a house sits on whatever ground is there), or `ground`,
                  which leaves out every flat walkable layer-0 cell (trees: keep trunk and canopy only);
                  transparent overhead cells are always left out."""

    def __init__(self, name, mixed=False):
        self.name = name; self.path = library_path(name); need(self.path.is_file(), f'library {name}: {self.path} not found')
        self.terrains, self.prefabs, self.autotiles, self.textures = {}, {}, {}, {}
        for n, line in enumerate(self.path.read_text().splitlines(), 1):
            if not line.strip() or line.startswith('#'):
                continue
            f = line.split('\t'); f += [''] * (11 - len(f))
            kind, name_, src, x, y, w, h, tags, mask, base, note = f[:11]
            need(kind in ('terrain', 'prefab', 'autotile', 'texture'), f'{self.path.name}:{n}: kind must be terrain, prefab, autotile or texture')
            need(re.fullmatch(r'[a-z][a-z0-9_]*', name_), f'{self.path.name}:{n}: bad name {name_!r}')
            rect = tuple(int(v) for v in (x, y, w, h))
            if kind == 'terrain' and name_ in self.terrains:     # a terrain may sample several rectangles
                self.terrains[name_]['extra'].append(dict(source=src, rect=rect, base=base or '0', line=n)); continue
            if kind == 'texture':
                # A seamless block of painted ground, laid by position (cobbles keep their bond); several blocks
                # under one name are mixed block by block (hand-painted grass and sand that never repeats).
                need(base in ('', '0'), f'{self.path.name}:{n}: a texture is flat ground at height 0')
                e = self.textures.setdefault(name_, dict(kind='texture', name=name_, source=src, rect=rect, tags=[], base='0', line=n, blocks=[]))
                e['tags'] = sorted(set(e['tags']) | {v for v in tags.split(',') if v})
                e['blocks'].append(dict(source=src, rect=rect, line=n)); continue
            need(name_ not in self.terrains and name_ not in self.prefabs, f'{self.path.name}:{n}: duplicate {name_}')
            need(base in ('', 'auto') or re.fullmatch(r'\d+', base) and int(base) % 2 == 0,
                 f'{self.path.name}:{n}: base must be empty, auto or an even height')
            entry = dict(kind=kind, name=name_, source=src, rect=rect, tags=[t for t in tags.split(',') if t],
                         mask=mask or None, base=base or '0', note=note, line=n, extra=[])
            if kind == 'autotile':
                # 3x3 (one-cell border) or a larger finished room with `border=N` (its walls N cells thick):
                # corners, edges and floor are cut from it like a nine-slice.
                bt = next((int(v[7:]) for v in entry['tags'] if v.startswith('border=')), 1)
                need(rect[2] >= 2 * bt + 1 and rect[3] >= 2 * bt + 1 and (bt > 1 or rect[2:] == (3, 3)),
                     f'{self.path.name}:{n}: an autotile samples 3x3 cells, or at least (2N+1) square with border=N')
                entry['border'] = bt
            {'terrain': self.terrains, 'prefab': self.prefabs, 'autotile': self.autotiles}[kind][name_] = entry
        keys = {}
        for e in list(self.terrains.values()) + [x for t in self.terrains.values() for x in t['extra']] + list(self.prefabs.values()) + \
                list(self.autotiles.values()) + [b for t in self.textures.values() for b in t['blocks']]:
            s = Source.get(e['source']); x, y, w, h = e['rect']
            need(w > 0 and h > 0 and x >= 0 and y >= 0 and x + w <= s.W and y + h <= s.H,
                 f'{self.path.name}:{e["line"]}: rect outside {e["source"]} ({s.W}x{s.H})')
            keys.setdefault(s.key, []).append(e.get('name', f'line {e["line"]}'))
        for nm in self.textures:
            need(nm not in self.terrains and nm not in self.prefabs, f'{self.path.name}: {nm} is both a texture and a terrain or prefab')
        # A composite map (composite.py) builds its own tileset, so its library may draw on several.
        self.tilesets = len(keys)
        need(mixed or len(keys) <= 1, f'library {name} mixes tilesets: {list(keys.values())} (a spec with "composite": true may)')
        for p in self.prefabs.values():
            need(p['mask'] in (None, 'ground') or p['mask'] in self.terrains, f'{p["name"]}: mask must be a terrain or "ground"')

    def base_of(self, e):
        s = Source.get(e['source'])
        return s.auto_base(e['rect']) if e['base'] == 'auto' else int(e['base'])

    def terrain_cells(self, name):
        """[(cell, count)] of a terrain's ground variants; cells are (p, b, shape row) rebased to height 0."""
        t = self.terrains.get(name); need(t, f'unknown terrain {name!r}')
        counts = {}
        for part in [t] + t['extra']:
            s = Source.get(part['source']); x, y, w, h = part['rect']; base = self.base_of(part)
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    # a terrain is plain flat ground at 0, or a wall when tagged so (the void around rooms)
                    c = (s.cell(0, xx, yy)[0], MB_WALL if 'wall' in t['tags'] else 0, (0, 0, 0, 0))
                    counts[(part['source'], c)] = counts.get((part['source'], c), 0) + 1
        # all parts share one tileset (checked above), so the first source stands for the pictures
        src = Source.get(t['source'])
        merged = {}
        for (sref, c), n in counts.items():
            ss = Source.get(sref); key = (tuple(ss.d['mt'][c[0] & 4095]), c[1], c[2])
            if key not in merged:
                merged[key] = [ss, c, 0]
            merged[key][2] += n
        if all(v[0] is src for v in merged.values()):
            return src, sorted(((v[1], v[2]) for v in merged.values()), key=lambda kv: (-kv[1], kv[0]))
        need(False, f'terrain {name}: sampling several source maps is not supported yet')

    def pictures(self, name):
        """Metatile pictures (rows) of a terrain, for masking by what a cell shows, not its number."""
        s, cells = self.terrain_cells(name)
        return {tuple(s.d['mt'][c[0] & 4095]) for c, _ in cells}

    def prefab_cells(self, name):
        """[(dx, dy, layer, cell)] of a prefab, rebased, mask and transparency applied, plus its source."""
        p = self.prefabs.get(name); need(p, f'unknown prefab {name!r}')
        s = Source.get(p['source']); x, y, w, h = p['rect']; base = self.base_of(p)
        masked = self.pictures(p['mask']) if p['mask'] and p['mask'] != 'ground' else set()
        excluded = set()
        for t in p['tags']:
            if t.startswith('exclude='):
                ex, ey, ew, eh = (int(v) for v in t[8:].split(':'))
                excluded |= {(ex + i, ey + j) for i in range(ew) for j in range(eh)}
        out = []
        for dy in range(h):
            for dx in range(w):
                if (dx, dy) in excluded:
                    continue
                for li in range(3):
                    c = s.grounded(li, x + dx, y + dy, base)
                    if li == 0 and tuple(s.d['mt'][c[0] & 4095]) in masked and not 1 <= c[1] <= 239:
                        continue                              # a doorway drawn as void is still the doorway
                    if li == 0 and p['mask'] == 'ground' and c[1] == 0 and (c[2][0] & 15) in (0, 14, 15) and (
                            c[2][1] == 0 or all(s.transparent(k, s.cell(k, x + dx, y + dy)[0] & 4095) for k in (1, 2))):
                        continue                              # flat walkable ground with nothing above: target's ground shows
                    if li > 0 and s.transparent(li, c[0] & 4095) and c[1] == 0:
                        continue
                    out.append((dx, dy, li, c))
        return s, out

    def autotile_piece(self, name, row, col):
        """[(layer, cell)] of piece (row, col) of a 3x3 autotile: 0 = top/left edge, 1 = middle, 2 = bottom/right."""
        a = self.autotiles.get(name); need(a, f'unknown autotile {name!r}')
        s = Source.get(a['source']); x, y = a['rect'][:2]; base = self.base_of(a); out = []
        for li in range(3):
            c = s.grounded(li, x + col, y + row, base)
            if li > 0 and s.transparent(li, c[0] & 4095) and c[1] == 0:
                continue
            out.append((li, (c[0], 0 if 1 <= c[1] <= 239 else c[1], c[2])))
        return s, out

    def slice_piece(self, name, ox, oy):
        """[(layer, cell)] at offset (ox, oy) of a bordered autotile (any size, `border=N`)."""
        a = self.autotiles.get(name); need(a, f'unknown autotile {name!r}')
        s = Source.get(a['source']); x, y = a['rect'][:2]; base = self.base_of(a); out = []
        for li in range(3):
            c = s.grounded(li, x + ox, y + oy, base)
            if li > 0 and s.transparent(li, c[0] & 4095) and c[1] == 0:
                continue
            out.append((li, (c[0], 0 if 1 <= c[1] <= 239 else c[1], c[2])))
        return s, out

    def with_tag(self, tags):
        tags = set(tags)
        return sorted(n for n, p in self.prefabs.items() if tags & set(p['tags']))

    def clean_tags(self, name):
        return [t for t in self.prefabs[name]['tags'] if '=' not in t]


# --------------------------------------------------------------------------- generated map model

class Tables:
    """The generated map's metatile and shape tables: only the pictures and shapes it uses (or the primary's
    whole table first with "full_table"), deduplicated by content, appended in build order and never
    reordered once on disk, so a selective rebuild keeps every other cell's numbers."""

    def __init__(self, primary, existing=None, full=False, comp=None):
        self.comp = comp
        if existing:
            self.mt, self.shapes = [tuple(r) for r in existing[0]], [tuple(r) for r in existing[1]]
        elif full:
            self.mt, self.shapes = [tuple(r) for r in primary.d['mt']], [tuple(r) for r in primary.d['shapes']]
        else:
            self.mt, self.shapes = [], []
        self.mt_index = {}
        for i, r in enumerate(self.mt):
            self.mt_index.setdefault(r, i)
        self.shape_index = {}
        for i, r in enumerate(self.shapes):
            self.shape_index.setdefault(r, i)
        self.primary = primary

    def adopt(self, src, cell, li=0, palette_scale=None):
        """Map a source cell into this map's tables. cell = (word, behavior, shape index or shape row); li is the
        layer it is drawn on (a composite renumbers tiles by the source layer's character base)."""
        p, b, z = cell
        row = tuple(src.d['mt'][p & 4095])
        if self.comp is not None:
            row = self.comp.translate(src, li, row, palette_scale)
        i = self.mt_index.get(row)
        if i is None:
            i = len(self.mt); need(i < 4095, 'metatile table full (4095)'); self.mt.append(row); self.mt_index[row] = i
        sh = tuple(src.d['shapes'][z]) if isinstance(z, int) else tuple(z); j = self.shape_index.get(sh)
        if j is None:
            j = len(self.shapes); need(j < 256, 'shape table full (256)'); self.shapes.append(sh); self.shape_index[sh] = j
        return ((p & 0xf000) | i, b, j)


    def shape(self, row):
        """Index of a shape row (appended if new): collision only, no picture."""
        sh = tuple(row); j = self.shape_index.get(sh)
        if j is None:
            j = len(self.shapes); need(j < 256, 'shape table full (256)'); self.shapes.append(sh); self.shape_index[sh] = j
        return j

    def finalize(self, layers):
        """A composite's rows hold placeholder tile words until its colours are packed (composite.py): replace
        them with final words, fold rows that turn out equal to an earlier one (so a rebuild over a table on
        disk appends nothing it already has), and renumber the cells in `layers` to match."""
        if self.comp is None:
            return
        self.comp.finalize(); fw = self.comp.final_word
        final, remap, index = [], {}, {}
        for i, r in enumerate(self.mt):
            f = tuple(fw(w) for w in r)
            if f in index:
                remap[i] = index[f]
            else:
                index[f] = remap[i] = len(final); final.append(f)
        placeholder = {r: remap[i] for i, r in enumerate(self.mt)}
        self.mt = final; self.mt_index = dict(index); self.mt_index.update(placeholder)
        for layer in layers:
            for k, (p, b, z) in enumerate(layer):
                layer[k] = ((p & 0xf000) | remap.get(p & 4095, p & 4095), b, z)
        self.fill_remap = remap


class Model:
    def __init__(self, W, H, tables, fill):
        need(2 <= W <= 64 and 2 <= H <= 64, 'size: each side 2..64 cells (three layer windows share the 128x128 grid)')
        self.W, self.H, self.tables = W, H, tables
        self.layers = [[fill[li]] * (W * H) for li in range(3)]
        self.owner = [None] * (W * H)          # layer-0 provenance: (section, op, prefab or terrain)
        self.solid = [False] * (W * H)         # occupied by a placed prefab
        self.reserved = [False] * (W * H)      # paths, clear zones, exits
        self.placements = []

    def inside(self, x, y):
        return 0 <= x < self.W and 0 <= y < self.H

    def put(self, li, x, y, cell, owner=None):
        if self.inside(x, y):
            self.layers[li][y * self.W + x] = cell
            if owner is not None:
                self.owner[y * self.W + x] = owner


def resolve_fill(primary):
    """Cell every layer starts from: primary's grid fill on layer 0, a transparent metatile above."""
    m = re.match(r'grid:\S+\tat:\S+\tfill:(\S+)', (ROOT / project().headers[primary.labels[0]][0]).with_name('map.txt').read_text())
    f = viewer.hexcell(m[1], True) if m else (0, 0, 0)
    clear = next((i for i in range(len(primary.d['mt'])) if primary.transparent(1, i) and primary.transparent(2, i)), 0)
    return [f, (clear, 0, 0), (clear, 0, 0)]  # shape 0 of the primary: its flat ground


class Builder:
    OPS = ('fill', 'place', 'tile', 'frame', 'path', 'scatter', 'clear', 'exit', 'event', 'patch', 'slice', 'terrace',
           'waterfall', 'stash', 'cavern', 'overlay', 'bridge', 'hall', 'tla_stamp')

    def __init__(self, spec, existing_tables=None, existing_dir=None):
        self.spec = spec; validate(spec)
        self.composite = bool(spec.get('composite'))
        self.lib = Library(spec['library'], mixed=self.composite)
        first = next(iter(list(self.lib.terrains.values()) + list(self.lib.textures.values()) + list(self.lib.prefabs.values())), None)
        need(first or spec.get('tileset'), f'library {self.lib.name} is empty')
        self.primary = Source.get(spec.get('tileset') or first['source'])
        if spec.get('composite_blend') == 'primary':
            need(self.primary.d.get('blendExpected') and self.primary.d.get('blendInventory') is not None
                 and self.primary.d.get('blendText'), 'composite_blend: primary map has no valid blend script')
            need(self.primary.asset('BLEND') and (ROOT / self.primary.asset('BLEND')).is_file(),
                 'composite_blend: primary blend source missing')
        self.comp = None
        if self.composite:
            import composite
            need(not spec.get('full_table'), 'full_table copies one source table; a composite builds its own')
            self.comp = composite.Composite(existing_dir if existing_tables else None)
        else:
            lk = next(iter(Source.get(e['source']).key for e in list(self.lib.terrains.values()) + list(self.lib.prefabs.values())))
            need(lk == self.primary.key, f'tileset {self.primary.ref} does not match library {self.lib.name}')
        self.tables = Tables(self.primary, existing_tables, spec.get('full_table', False), self.comp)
        W, H = spec['size']; fill = resolve_fill(self.primary)
        fill = [self.tables.adopt(self.primary, f, li) for li, f in enumerate(fill)]
        self.m = Model(W, H, self.tables, fill); self.fill = fill
        self.seed = spec.get('seed', 0); self.warnings = []

    def rng(self, section, i):
        return random.Random(f'{self.seed}:{section.get("seed", "")}:{section["name"]}:{i}')

    def build(self):
        for sec in self.spec['sections']:
            rect = tuple(sec.get('rect') or (0, 0, self.m.W, self.m.H))
            need(rect[0] >= 0 and rect[1] >= 0 and rect[0] + rect[2] <= self.m.W and rect[1] + rect[3] <= self.m.H,
                 f'section {sec["name"]}: rect outside the map')
            elev = sec.get('elevation', 0)
            need(elev % 2 == 0 and 0 <= elev <= 32, f'section {sec["name"]}: elevation is an even ground height 0..32')
            for i, op in enumerate(sec.get('ops', [])):
                # An elevated section's ops work in ground (collision) cells: what they draw lands elevation/2 rows
                # further north on screen, and the ground they set stands `elevation` higher, as the game draws
                # raised ground. A terrace op draws the cliff and stairs in screen cells itself.
                self.elev = elev if op['op'] != 'terrace' else 0
                getattr(self, 'op_' + op['op'])(sec, rect, i, op, self.rng(sec, i))
            self.elev = 0
        for c in self.spec.get('chests', []):
            # A chest (Field_PlaceTreasureSpots): the cell's behaviour is the trigger subject, so examining it
            # finds the scene's EXAMINE_CHEST row; the map's treasure spot list (map_asm) places the chest sprite.
            x, y = c['at']; k = y * self.m.W + x
            need(not self.m.solid[k], f'chest at {x},{y} stands on a blocked cell')
            p, b, z = self.m.layers[0][k]; self.m.put(0, x, y, (p, c['id'], z))
            self.m.reserved[k] = True
        self.tables.finalize(self.m.layers)
        self.fill = [self.tables.adopt(self.primary, f, li) for li, f in enumerate(resolve_fill(self.primary))]
        return self.m

    # -- helpers
    elev = 0

    def raised(self, z, h):
        """Shape index z of this map's table with its heights raised by h (negative heights, pits, stay)."""
        r = list(self.tables.shapes[z])
        for k in ((1,) if (r[0] & 15) in (0, 14, 15) else (1, 2)):
            if r[k] < 128:
                r[k] += h
        return self.tables.shape(r)

    def put(self, li, x, y, cell, owner=None):
        """Model.put, through the current section's elevation: collision (behavior, shape) at ground cell (x, y)
        raised by the elevation, picture elevation/2 rows north; each keeps what the other cell already holds."""
        if not self.elev:
            return self.m.put(li, x, y, cell, owner)
        s = self.elev // 2; m = self.m
        if li == 0 and m.inside(x, y):
            p0, _, _ = m.layers[0][y * m.W + x]
            m.layers[0][y * m.W + x] = (p0, cell[1], self.raised(cell[2], self.elev))
            if owner is not None:
                m.owner[y * m.W + x] = owner
        if m.inside(x, y - s):
            _, b0, z0 = m.layers[li][(y - s) * m.W + x]
            m.layers[li][(y - s) * m.W + x] = (cell[0], b0, z0) if li == 0 else cell

    @staticmethod
    def clip(rect, x, y):
        return rect[0] <= x < rect[0] + rect[2] and rect[1] <= y < rect[1] + rect[3]

    def terrain_at(self, name, x, y, rng):
        """Ground for cell (x, y): a texture by position, else a weighted terrain variant."""
        tx = self.lib.textures.get(name)
        if tx is None:
            return self.terrain_pick(name, rng)
        bw, bh = tx['blocks'][0]['rect'][2:]
        # Rows of blocks are offset by a seeded amount (no visible grid) unless the texture is a bond that must
        # line up (`aligned`, e.g. cobbles); each block position draws its own patch.
        xs = x if 'aligned' in tx['tags'] else x + random.Random(f'{self.seed}:{name}:row{y // bh}').randrange(bw)
        k = random.Random(f'{self.seed}:{name}:{xs // bw}:{y // bh}').randrange(len(tx['blocks'])) if len(tx['blocks']) > 1 else 0
        blk = tx['blocks'][k]; s = Source.get(blk['source']); bx, by, w, h = blk['rect']
        return s, (s.cell(0, bx + xs % w, by + y % h)[0], 0, (0, 0, 0, 0))

    def terrain_pick(self, name, rng):
        s, variants = self.lib.terrain_cells(name)
        total = sum(n for _, n in variants); r = rng.randrange(total)
        for c, n in variants:
            r -= n
            if r < 0:
                return s, c
        return s, variants[0][0]

    def stamp(self, sec, rect, i, name, x0, y0, door=None, solid=True, triggers=None, omit_upper_layers=()):
        """Place a prefab. Its source scene's trigger ids mean nothing here: `door` gives the doorway (the
        southernmost trigger of the prefab) this scene's exit id, `triggers` maps other old ids to new ones,
        and every other trigger cell becomes plain ground. Shared search spots (jar, barrel...) stay."""
        s, cells = self.lib.prefab_cells(name); w, h = self.lib.prefabs[name]['rect'][2:]
        own = (sec['name'], i, name); remap = {int(k): v for k, v in (triggers or {}).items()}
        trig = [(dy, c[1]) for dx, dy, li, c in cells if li == 0 and 1 <= c[1] <= 239]
        if door is not None:
            need(trig, f'{name}: door given but the prefab has no trigger cell')
            remap.setdefault(max(trig)[1], door)
        for dx, dy, li, c in cells:
            if li in omit_upper_layers:
                continue
            x, y = x0 + dx, y0 + dy
            if not self.clip(rect, x, y):
                continue
            if 1 <= c[1] <= 239:
                c = (c[0], remap.get(c[1], 0), c[2])
            self.put(li, x, y, self.tables.adopt(s, c, li), own)
            if solid and li == 0:
                self.m.solid[y * self.m.W + x] = True
        self.m.placements.append(dict(section=sec['name'], op=i, prefab=name, x=x0, y=y0, w=w, h=h, door=door))

    # -- ops
    def op_fill(self, sec, rect, i, op, rng):
        r = tuple(op.get('rect') or rect)
        for y in range(r[1], r[1] + r[3]):
            for x in range(r[0], r[0] + r[2]):
                if self.clip(rect, x, y):
                    s, c = self.terrain_at(op['terrain'], x, y, rng)
                    self.put(0, x, y, self.tables.adopt(s, c), (sec['name'], i, op['terrain']))

    def op_place(self, sec, rect, i, op, rng):
        need(op['prefab'] in self.lib.prefabs, f'{sec["name"]} op {i}: unknown prefab {op["prefab"]}')
        x, y = op['at']
        omit = op.get('omit_upper_layers', [])
        need(isinstance(omit, list) and all(type(li) is int and li in (1, 2) for li in omit),
             'place: omit_upper_layers can contain only layers 1 and 2')
        need(not omit or op.get('replace_upper'), 'place: omitted upper layers require replace_upper')
        # Donor rooms with incompatible native blend scripts need their lighting
        # removed, not painted opaque over the target. Clear only the selected
        # prefab footprint, not its collision layer or any neighbouring room.
        if op.get('replace_upper'):
            need(not self.elev, 'place: replace_upper currently requires ground elevation')
            w, h = self.lib.prefabs[op['prefab']]['rect'][2:]
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    if self.clip(rect, xx, yy):
                        for li in (1, 2):
                            self.m.put(li, xx, yy, self.fill[li])
        self.stamp(sec, rect, i, op['prefab'], x, y, op.get('door'), triggers=op.get('triggers'), omit_upper_layers=omit)

    def op_tile(self, sec, rect, i, op, rng):
        r = tuple(op.get('rect') or rect); name = op['prefab']; w, h = self.lib.prefabs[name]['rect'][2:]
        for y in range(r[1], r[1] + r[3], h):
            for x in range(r[0], r[0] + r[2], w):
                self.stamp(sec, (max(rect[0], r[0]), max(rect[1], r[1]), min(r[2], rect[2]), min(r[3], rect[3])), i, name, x, y)

    def op_frame(self, sec, rect, i, op, rng):
        """Tile a prefab around the rect's edge, leaving `gaps` ([x,y,w,h]) open."""
        name = op['prefab']; w, h = self.lib.prefabs[name]['rect'][2:]; t = op.get('thickness', max(w, h))
        gaps = [tuple(g) for g in op.get('gaps', [])]
        x0, y0, W, H = rect
        bands = [(x0, y0, W, t), (x0, y0 + H - t, W, t), (x0, y0 + t, t, H - 2 * t), (x0 + W - t, y0 + t, t, H - 2 * t)]
        for b in bands:
            for y in range(b[1], b[1] + b[3], h):
                for x in range(b[0], b[0] + b[2], w):
                    sub = (b[0], b[1], b[2], b[3])
                    self.stamp(sec, sub, i, name, x, y)
        for g in gaps:                                     # reopen: restore the section's ground, drop overhead
            for y in range(g[1], g[1] + g[3]):
                for x in range(g[0], g[0] + g[2]):
                    if self.clip(rect, x, y):
                        if op.get('gap_terrain'):
                            s, c = self.terrain_at(op['gap_terrain'], x, y, rng); self.put(0, x, y, self.tables.adopt(s, c), (sec['name'], i, 'gap'))
                        for li in (1, 2):
                            self.put(li, x, y, self.fill[li])
                        self.m.solid[y * self.m.W + x] = False; self.m.reserved[y * self.m.W + x] = True

    def op_path(self, sec, rect, i, op, rng):
        """An L-segmented path through points, `width` cells wide; `wobble` 0..1 roughens the edges."""
        pts = [tuple(p) for p in op['points']]; w = op.get('width', 2); wob = op.get('wobble', 0.0)
        cells = set()
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            horiz_first = rng.random() < 0.5 if op.get('bend') == 'random' else op.get('bend', 'h') == 'h'
            corner = (bx, ay) if horiz_first else (ax, by)
            for (px, py), (qx, qy) in (((ax, ay), corner), (corner, (bx, by))):
                for t in range(max(abs(qx - px), abs(qy - py)) + 1):
                    x = px + (t if qx > px else -t if qx < px else 0); y = py + (t if qy > py else -t if qy < py else 0)
                    lo = -(w // 2) - (1 if wob and rng.random() < wob / 2 else 0)
                    hi = (w - 1) // 2 + (1 if wob and rng.random() < wob / 2 else 0)
                    for k in range(lo, hi + 1):
                        cells.add((x + k, y) if px == qx else (x, y + k))
        for x, y in sorted(cells):
            if self.clip(rect, x, y) and self.m.inside(x, y) and not self.m.solid[y * self.m.W + x]:
                s, c = self.terrain_at(op['terrain'], x, y, rng)
                self.put(0, x, y, self.tables.adopt(s, c), (sec['name'], i, op['terrain']))
                self.m.reserved[y * self.m.W + x] = True

    def op_patch(self, sec, rect, i, op, rng):
        """Fill a shape (union of `rects`) with a 3x3 autotile: each cell takes the piece its four neighbours
        call for (a cell with no neighbour above takes the top edge, none above or left the top-left corner,
        and so on), so the shape gets the native finished border on every side. A strip one cell wide has no
        piece of its own in a 3x3 sample and takes the left (or top) edge."""
        cells = set()
        for x0, y0, w, h in op['rects']:
            cells |= {(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
        for x, y in sorted(cells):
            if not (self.clip(rect, x, y) and self.m.inside(x, y)):
                continue
            row = 0 if (x, y - 1) not in cells else 2 if (x, y + 1) not in cells else 1
            col = 0 if (x - 1, y) not in cells else 2 if (x + 1, y) not in cells else 1
            src, piece = self.lib.autotile_piece(op['autotile'], row, col)
            for li, c in piece:
                self.put(li, x, y, self.tables.adopt(src, c, li), (sec['name'], i, op['autotile']) if li == 0 else None)
            if op.get('reserve', True):
                self.m.reserved[y * self.m.W + x] = True

    def op_slice(self, sec, rect, i, op, rng):
        """Build walled rooms and corridors: `rects` are floors; every cell within the autotile's border of a floor
        and on none becomes wall, cut from the sample by where the nearest floor lies (below: a north wall, above:
        a south wall, beside: a side wall, only diagonally: a corner), so rooms joined by corridors keep their
        walls up to the doorway. Wall cells are solid."""
        a = self.lib.autotiles.get(op['autotile']); need(a, f'unknown autotile {op["autotile"]!r}')
        bt = a.get('border', 1); aw, ah = a['rect'][2:]
        tg = {k: v for k, _, v in (s.partition('=') for s in a['tags'])}
        hcol = int(tg.get('hcol', aw // 2)); vrow = int(tg.get('vrow', ah // 2))
        fx, fy = (int(v) for v in tg.get('floor', f'{aw // 2}:{ah // 2}').split(':'))
        floor = set()
        for x0, y0, w, h in op['rects']:
            floor |= {(x, y) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
        band = {(x + dx, y + dy) for x, y in floor for dx in range(-bt, bt + 1) for dy in range(-bt, bt + 1)} - floor

        def near(x, y, dx, dy):
            for k in range(1, bt + 1):
                if (x + dx * k, y + dy * k) in floor:
                    return k
            return None
        for x, y in sorted(floor | band):
            if not (self.clip(rect, x, y) and self.m.inside(x, y)):
                continue
            if (x, y) in floor:
                ox, oy = fx, fy
            else:
                d, u, r, l = near(x, y, 0, 1), near(x, y, 0, -1), near(x, y, 1, 0), near(x, y, -1, 0)
                if d:
                    ox, oy = hcol, bt - d
                elif u:
                    ox, oy = hcol, ah - bt + u - 1
                elif r:
                    ox, oy = bt - r, vrow
                elif l:
                    ox, oy = aw - bt + l - 1, vrow
                else:                                     # corner: nearest floor lies diagonally
                    best = None
                    for kx in range(1, bt + 1):
                        for ky in range(1, bt + 1):
                            for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                                if (x + sx * kx, y + sy * ky) in floor and (best is None or kx + ky < best[0]):
                                    best = (kx + ky, kx, ky, sx, sy)
                    _, kx, ky, sx, sy = best
                    ox = bt - kx if sx > 0 else aw - bt + kx - 1
                    oy = bt - ky if sy > 0 else ah - bt + ky - 1
            src, piece = self.lib.slice_piece(op['autotile'], ox, oy)
            for li, c in piece:
                # Explicit opt-in for flat sealed rooms: native art can have
                # decorative wall pixels with ground behavior in the source.
                if li == 0 and (x, y) in band and op.get('strict_wall', False):
                    c = (c[0], MB_WALL, c[2])
                self.put(li, x, y, self.tables.adopt(src, c, li), (sec['name'], i, op['autotile']) if li == 0 else None)
            if (x, y) in band:
                self.m.solid[y * self.m.W + x] = True

    def _pictures(self, sec, i, name, px, py, keep_cols=None, keep_rows=None):
        """Stamp a prefab's pictures only (collision is the caller's), at screen cell (px, py)."""
        s, cells = self.lib.prefab_cells(name)
        for dx, dy, li, c in cells:
            x, y = px + dx, py + dy
            if not self.m.inside(x, y) or (keep_cols is not None and x not in keep_cols) \
                    or (keep_rows is not None and y not in keep_rows):
                continue
            cc = self.tables.adopt(s, c, li); _, b0, z0 = self.m.layers[li][y * self.m.W + x]
            self.m.layers[li][y * self.m.W + x] = (cc[0], b0, z0) if li == 0 else cc
            if li == 0:
                self.m.owner[y * self.m.W + x] = (sec['name'], i, name)

    def _collide(self, x, y, behavior=None, shape=None, solid=None, reserved=None):
        if not self.m.inside(x, y):
            return
        k = y * self.m.W + x; p, b, z = self.m.layers[0][k]
        self.m.layers[0][k] = (p, b if behavior is None else behavior, z if shape is None else shape)
        if solid is not None:
            self.m.solid[k] = solid
        if reserved is not None:
            self.m.reserved[k] = reserved

    def op_terrace(self, sec, rect, i, op, rng):
        """An edge of a raised section, on any side, between ground at `height` and lower ground at `base` (default 0;
        several terraces with rising bases make several levels).

        side "south" (default): `edge_y` is the raised section's last ground row; the cliff prefab is tiled across
        x0..x1 on the screen rows that show the drop, the edge row becomes a retaining wall, and at each `stairs`
        column the stairs prefab is drawn and the ground ramps down southward over `ramp_rows` rows (as Kalay's
        stairs do). `caps` {"west": prefab, "east": prefab} closes the face's ends.
        side "north": `edge_y` is the raised section's first row; the face is hidden behind the ground in Golden
        Sun's view, so only collision changes (wall row, stairs ramp rising southward from the lower ground north).
        side "east" / "west": `edge_x` is the raised section's last / first column over rows y0..y1; a wall column,
        stairs ramping along x (SLOPE_X), and the cliff prefab, when given, drawn on the column outside the edge for
        the screen rows the side shows.
        `ladders` (columns for south/north, rows for east/west) place climb cells across the edge, the upper cell
        at `height` and the lower at `base`, as map_020's ladders do, and draw `ladder_prefab` (default "ladder")."""
        H = op['height']; base = op.get('base', 0); side = op.get('side', 'south')
        need(side in ('south', 'north', 'east', 'west'), f'{sec["name"]} op {i}: terrace side must be south, north, east or west')
        need(H > base >= 0, f'{sec["name"]} op {i}: terrace height must stand above its base')
        cliff = op.get('cliff'); st = op.get('stairs_prefab', 'stairs'); lad = op.get('ladder_prefab', 'ladder')
        n = op.get('ramp_rows', 2)
        if side in ('south', 'north'):
            ey = op['edge_y']; x0, x1 = op.get('x0', 0), op.get('x1', self.m.W)
            sw = self.lib.prefabs[st]['rect'][2] if op.get('stairs') else 0
            stair_cols = {c for sx in op.get('stairs', []) for c in range(sx, sx + sw)}
            ladder_cols = set(op.get('ladders', []))
            # The face shows on the screen rows between the raised row's picture (ey - H/2) and the lower ground's
            # (ey + 1 - base/2): rows ey - H/2 + 1 .. ey - base/2. With base 0 that is the prefab's own rows ending
            # on edge_y, as before; a taller drop repeats the prefab upward.
            face_top, face_bottom = ey - H // 2 + 1, ey - base // 2
            if side == 'south' and cliff:
                cw, ch = self.lib.prefabs[cliff]['rect'][2:]
                rows = set(range(min(face_top, face_bottom - ch + 1), face_bottom + 1))
                for y in range(face_bottom - ch + 1, min(rows) - ch, -ch):
                    for x in range(x0, x1, cw):
                        self._pictures(sec, i, cliff, x, y, keep_rows=rows,
                                       keep_cols={c for c in range(x, x + cw) if c not in stair_cols and x0 <= c < x1})
                for end, cx in (('west', x0), ('east', x1)):
                    cap = (op.get('caps') or {}).get(end)
                    if cap:
                        capw, caph = self.lib.prefabs[cap]['rect'][2:]
                        self._pictures(sec, i, cap, cx - capw if end == 'west' else cx, face_bottom - caph + 1)
            for x in range(x0, x1):
                if x not in stair_cols and x not in ladder_cols:
                    self._collide(x, ey, behavior=MB_WALL, solid=True)
            treads = op.get('treads') or list(range(sw))
            for sx in op.get('stairs', []):
                if side == 'south':
                    sh = self.lib.prefabs[st]['rect'][3]
                    self._pictures(sec, i, st, sx, face_bottom - sh + 1)
                for x in range(sx, sx + sw):
                    if x - sx not in treads:
                        self._collide(x, ey, behavior=MB_WALL, solid=True)
                for k in range(n):
                    if side == 'south':       # rows ey-n+1 .. ey fall H .. base southward
                        y = ey - n + 1 + k
                        hi, lo = base + (H - base) * (n - k) // n, base + (H - base) * (n - k - 1) // n
                    else:                     # rows ey .. ey+n-1 rise from base (north) to H southward
                        y = ey + k
                        hi, lo = base + (H - base) * k // n, base + (H - base) * (k + 1) // n
                    z = self.tables.shape((2, hi, lo, 0))
                    for x in [sx + c for c in treads]:
                        self._collide(x, y, behavior=0, shape=z, solid=False, reserved=True)
            outside = ey + 1 if side == 'south' else ey - 1
            for x in ladder_cols:
                self._collide(x, ey, behavior=MB_CLIMB, shape=self.tables.shape((0, H, 0, 0)), solid=False, reserved=True)
                self._collide(x, outside, behavior=MB_CLIMB, shape=self.tables.shape((0, base, 0, 0)), solid=False, reserved=True)
                if side == 'south' and lad in self.lib.prefabs:
                    self._pictures(sec, i, lad, x, face_top)       # from the top of the face onto the lower ground
        else:
            ex = op['edge_x']; y0, y1 = op.get('y0', 0), op.get('y1', self.m.H)
            out = ex + 1 if side == 'east' else ex - 1
            stair_rows = {r for sy in op.get('stairs', []) for r in range(sy, sy + op.get('stairs_width', 2))}
            ladder_rows = set(op.get('ladders', []))
            for y in range(y0, y1):
                if y not in stair_rows and y not in ladder_rows:
                    self._collide(ex, y, behavior=MB_WALL, solid=True)
            if cliff:
                # The side shows from the raised top row's picture (y0 - H/2) down to where the lower ground's
                # picture of the last row begins (y1 - base/2).
                cw, ch = self.lib.prefabs[cliff]['rect'][2:]
                cx = out if side == 'east' else out - cw + 1
                rows = set(range(y0 - H // 2, y1 - base // 2))
                for y in range(y0 - H // 2, y1 - base // 2, ch):
                    self._pictures(sec, i, cliff, cx, y, keep_rows=rows)
            for sy in op.get('stairs', []):
                for y in range(sy, sy + op.get('stairs_width', 2)):
                    for k in range(n):     # columns from the edge outward fall H .. base
                        x = ex + k if side == 'east' else ex - k
                        hi, lo = base + (H - base) * (n - k) // n, base + (H - base) * (n - k - 1) // n
                        a, b = (hi, lo) if side == 'east' else (lo, hi)    # SLOPE_X lerps west -> east
                        self._collide(x, y, behavior=0, shape=self.tables.shape((1, a, b, 0)), solid=False, reserved=True)
            for y in ladder_rows:
                self._collide(ex, y, behavior=MB_CLIMB, shape=self.tables.shape((0, H, 0, 0)), solid=False, reserved=True)
                self._collide(out, y, behavior=MB_CLIMB, shape=self.tables.shape((0, base, 0, 0)), solid=False, reserved=True)

    def op_stash(self, sec, rect, i, op, rng):
        """Collision kept out of reach for a Psynergy event to copy (quest_gen growth_vine / frost_pillar
        `attrs_from`, as Alpine Crossing keeps its vine cells at (14, 6)): `at` [x, y], `cells` rows of
        [behavior, height] or "climb"/"wall"/"floor". Only collision changes; put it where nobody walks."""
        x0, y0 = op['at']
        self.stashes = getattr(self, 'stashes', []) + [[x0, y0, max(map(len, op['cells'])), len(op['cells'])]]
        named = {'climb': (MB_CLIMB, None), 'wall': (MB_WALL, None), 'floor': (0, None)}
        for dy, row in enumerate(op['cells']):
            for dx, c in enumerate(row):
                beh, h = named[c] if isinstance(c, str) else (c[0], c[1])
                shape = None if h is None else self.tables.shape((0, h, 0, 0))
                self._collide(x0 + dx, y0 + dy, behavior=beh, shape=shape, solid=beh == MB_WALL, reserved=True)

    def op_waterfall(self, sec, rect, i, op, rng):
        """Falling water down a face: `falls` (default "falls") tiled at column x over screen rows top..bottom-1,
        `pool` (default "falls_pool") centred under it at row bottom, and optional `river` rows below. All of it is
        impassable at ground level (the party walks beside the falls and crosses the river only where a bridge or
        stepping stones are placed). `channel` [x, y, w, h] walls the water above the drop on the raised ground."""
        fall = op.get('falls', 'falls'); pool = op.get('pool', 'falls_pool'); river = op.get('river', 'pool')
        x, top, bottom = op['x'], op['top'], op['bottom']
        fw, fh = self.lib.prefabs[fall]['rect'][2:]
        need(bottom > top, f'{sec["name"]} op {i}: waterfall bottom must be below its top')
        for y in range(top, bottom, fh):
            self._pictures(sec, i, fall, x, y, keep_rows=set(range(top, bottom)))
        pw, ph = self.lib.prefabs[pool]['rect'][2:]
        px = x - (pw - fw) // 2
        self._pictures(sec, i, pool, px, bottom)
        rw, rh = self.lib.prefabs[river]['rect'][2:]
        for k in range(op.get('river_rows', 0) // rh):
            self._pictures(sec, i, river, px, bottom + ph + k * rh)
        cells = [(cx, cy) for cy in range(top, bottom) for cx in range(x, x + fw)]
        cells += [(cx, cy) for cy in range(bottom, bottom + ph + op.get('river_rows', 0)) for cx in range(px, px + pw)]
        if op.get('channel'):
            cx0, cy0, cw, ch = op['channel']
            cells += [(cx, cy) for cy in range(cy0, cy0 + ch) for cx in range(cx0, cx0 + cw)]
        crossings = {tuple(c) for c in op.get('crossings', [])}
        for cx, cy in cells:
            if (cx, cy) not in crossings:
                self._collide(cx, cy, behavior=MB_WALL, solid=True, reserved=True)

    def op_bridge(self, sec, rect, i, op, rng):
        """A bridge of any length across water or a gap: the `west` end prefab at `at`, the `span` prefab repeated
        `length` times after it, then the `east` end (north/south/span for a bridge running north-south). Each piece
        brings its own pictures and collision (the deck walkable, the rails and water beside it as the source has
        them), so the deck can be walked whatever lies under it."""
        x, y = op['at']; n = op.get('length', 1)
        a, mid, b = (op['west'], op['span'], op['east']) if 'west' in op else (op['north'], op['span'], op['south'])
        for nm in (a, mid, b):
            need(nm in self.lib.prefabs, f'{sec["name"]} op {i}: unknown prefab {nm}')
        horizontal = 'west' in op
        for nm in [a] + [mid] * n + [b]:
            w, h = self.lib.prefabs[nm]['rect'][2:]
            self.stamp(sec, rect, i, nm, x, y)
            if horizontal:
                x += w
            else:
                y += h

    def op_overlay(self, sec, rect, i, op, rng):
        """Only some layers of a prefab (default the top one, 2) laid over what is there: props such as vines that
        the source draws on an upper layer by themselves. Collision is left alone unless solid_base is explicitly
        requested for flat furniture; empty source cells keep what the map already has."""
        need(op['prefab'] in self.lib.prefabs, f'{sec["name"]} op {i}: unknown prefab {op["prefab"]}')
        src, cells = self.lib.prefab_cells(op['prefab']); x0, y0 = op['at']; layers = set(op.get('layers', [2]))
        # Freestanding furniture uses its native transparent object art, never
        # the donor's wall/floor or search trigger. Only the base is impassable.
        solid_base = op.get('solid_base', False)
        palette_scale = op.get('palette_scale')
        if palette_scale is not None:
            need(self.composite and solid_base and isinstance(palette_scale, list) and len(palette_scale) == 3
                 and all(type(n) is int and 1 <= n <= 100 for n in palette_scale),
                 'overlay palette_scale: composite furniture requires three channel percentages 1..100')
            palette_scale = tuple(palette_scale)
        w, h = self.lib.prefabs[op['prefab']]['rect'][2:]
        if solid_base:
            need(layers == {2} and not self.elev, 'overlay solid_base: flat top-layer furniture only')
            for yy in range(y0, y0 + h):
                for xx in range(x0, x0 + w):
                    need(self.clip(rect, xx, yy), 'overlay solid_base: footprint outside section')
                    k = yy * self.m.W + xx
                    _, behavior, shape = self.m.layers[0][k]
                    need(behavior == 0 and self.tables.shapes[shape] == (0, 0, 0, 0) and not self.m.solid[k],
                         f'overlay solid_base: furniture overlaps occupied or non-flat ground at {xx},{yy}')
                    need(self.m.layers[2][k][0] == self.fill[2][0],
                         f'overlay solid_base: furniture overlaps upper art at {xx},{yy}')
            need(all(any(dx == xx and dy == h - 1 and li == 2 and not src.transparent(li, c[0] & 4095)
                         for dx, dy, li, c in cells) for xx in range(w)), 'overlay solid_base: empty base art')
        for dx, dy, li, c in cells:
            x, y = x0 + dx, y0 + dy
            if li not in layers or not self.m.inside(x, y) or src.transparent(li, c[0] & 4095):
                continue
            if li == 1 and op.get('floor_only', True) and self.m.solid[y * self.m.W + x]:
                continue        # a floor prop never covers a wall piece
            if solid_base:
                c = (c[0], 0, (0, 0, 0, 0))
            cc = self.tables.adopt(src, c, li, palette_scale); k = y * self.m.W + x
            if li == 0:
                _, b0, z0 = self.m.layers[0][k]; cc = (cc[0], b0, z0)
            self.m.layers[li][k] = cc
        if solid_base:
            for xx in range(x0, x0 + w):
                self._collide(xx, y0 + h - 1, behavior=MB_WALL, solid=True)
            self.m.placements.append(dict(section=sec['name'], op=i, prefab=op['prefab'], x=x0, y=y0, w=w, h=h, door=None))

    def op_cavern(self, sec, rect, i, op, rng):
        """A natural cave learned from native cave maps (cavern.py has the parameters)."""
        import cavern
        cavern.op_cavern(self, sec, rect, i, op, rng)

    def op_hall(self, sec, rect, i, op, rng):
        """A built dungeon floor drawn from native dungeon maps (hallbrush.py has the parameters)."""
        import hallbrush
        hallbrush.op_hall(self, sec, rect, i, op, rng)

    def op_clear(self, sec, rect, i, op, rng):
        x0, y0, w, h = op['rect']
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if self.clip(rect, x, y) and self.m.inside(x, y):
                    self.m.reserved[y * self.m.W + x] = True

    def op_tla_stamp(self, sec, rect, i, op, rng):
        """Import a curated TLA art rectangle into a composite. Collision is
        explicitly authored locally; no TLA triggers, shape IDs or exits cross
        engines. Use only native flat, non-drifting layers and closed crops."""
        from types import SimpleNamespace
        from tla_moonlight import load, first_frames
        need(self.comp is not None and not self.elev, 'tla_stamp needs a flat composite map')
        need(type(op.get('map')) is int and op.get('collision') in ('wall', 'floor'),
             'tla_stamp needs a donor map number and explicit wall/floor collision')
        sx, sy, w, h = op['rect']; dx, dy = op['at']
        source = getattr(self, '_tla_sources', {})
        self._tla_sources = source
        n = op['map']
        if n not in source:
            d = load(n)
            need(d['header'][:2] == [0, 0] and all(l[0] % 2 == 0 and l[1] % 2 == 0 and
                 l[2:6] == [16, 16, 0, 0] for l in d['layers']), 'tla_stamp: donor layers must be flat and aligned')
            tag = f'tla_map_{n:03d}'
            source[n] = SimpleNamespace(ref=tag, dir='tla/map_'+f'{n:03d}', d=d)
            if not hasattr(self.comp, '_frames'): self.comp._frames = {}
            self.comp._frames[tag] = first_frames(d)
        src = source[n]; d = src.d
        need(w > 0 and h > 0 and sx >= 0 and sy >= 0 and sx+w <= d['header'][2]//2 and
             sy+h <= d['header'][3]//2, 'tla_stamp: source rect out of bounds')
        need(all(self.m.inside(x,y) and self.clip(rect,x,y) for y in range(dy,dy+h)
                 for x in range(dx,dx+w)), 'tla_stamp: destination out of bounds')
        scale = op.get('palette_scale')
        if scale is not None:
            need(len(scale)==3 and all(type(v) is int and 1<=v<=100 for v in scale), 'tla_stamp: invalid palette_scale')
            scale=tuple(scale)
        for yy in range(h):
            for xx in range(w):
                x,y=dx+xx,dy+yy; k=y*self.m.W+x
                need(not self.m.reserved[k], 'tla_stamp: cannot overwrite exit or reserved cell')
                for li in range(3):
                    ox,oy=d['layers'][li][:2]
                    ix=d['cells'][((oy//2+sy+yy)%128)*128+(ox//2+sx+xx)%128]&4095
                    # The target has its own wall/floor attributes, never donor data.
                    c=self.tables.adopt(src,(ix, MB_WALL if li==0 and op['collision']=='wall' else 0,(0,0,0,0)),li,scale)
                    self.put(li,x,y,c,(sec['name'],i,src.dir) if li==0 else None)
                self.m.solid[k]=op['collision']=='wall'

    def op_exit(self, sec, rect, i, op, rng):
        need(1 <= op['id'] <= 239, 'exit id must be 1..239 (a scene trigger id)')
        x0, y0, w, h = op['rect']
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if self.clip(rect, x, y):
                    p, b, z = self.m.layers[0][y * self.m.W + x]; self.m.put(0, x, y, (p, op['id'], z))
                    self.m.reserved[y * self.m.W + x] = True

    def op_event(self, sec, rect, i, op, rng):
        need(1 <= op['behavior'] <= 247, 'event behavior must be a trigger id 1..239 or a shared search spot 242..247')
        x, y = op['at']; p, b, z = self.m.layers[0][y * self.m.W + x]; self.m.put(0, x, y, (p, op['behavior'], z))

    def op_scatter(self, sec, rect, i, op, rng):
        """Place `count` prefabs chosen from `prefabs`/`tags` with natural clustering.
        cluster 0 spreads them evenly at random; towards 1 they gather round a few centres (groves, rock
        falls); `spacing` keeps a gap of cells between footprints; reserved cells (paths, exits, clear zones)
        and placed prefabs are never covered."""
        names = op.get('prefabs') or self.lib.with_tag(op.get('tags', [])); need(names, f'{sec["name"]} op {i}: nothing to scatter')
        r = tuple(op.get('rect') or rect); sp = op.get('spacing', 1); cl = op.get('cluster', 0.5); count = op['count']
        centres = [(rng.uniform(r[0], r[0] + r[2]), rng.uniform(r[1], r[1] + r[3])) for _ in range(max(1, round(count * cl / 3)))]
        placed = 0
        for _ in range(count * 60):
            if placed >= count:
                break
            name = rng.choice(names); w, h = self.lib.prefabs[name]['rect'][2:]
            if rng.random() < cl:
                cx, cy = rng.choice(centres); x = int(rng.gauss(cx, 1.5 + 2 * (1 - cl)) - w / 2); y = int(rng.gauss(cy, 1.5 + 2 * (1 - cl)) - h / 2)
            else:
                x = rng.randrange(r[0], max(r[0] + 1, r[0] + r[2] - w + 1)); y = rng.randrange(r[1], max(r[1] + 1, r[1] + r[3] - h + 1))
            if not (r[0] <= x and r[1] <= y and x + w <= r[0] + r[2] and y + h <= r[1] + r[3]):
                continue
            if not (self.clip(rect, x, y) and self.clip(rect, x + w - 1, y + h - 1)):
                continue
            ok = True
            for yy in range(y - sp, y + h + sp):
                for xx in range(x - sp, x + w + sp):
                    if self.m.inside(xx, yy) and self.clip(rect, xx, yy):
                        k = yy * self.m.W + xx
                        inner = x <= xx < x + w and y <= yy < y + h
                        if self.m.solid[k] or (inner and self.m.reserved[k]):
                            ok = False; break
                if not ok:
                    break
            if ok:
                self.stamp(sec, rect, i, name, x, y); placed += 1
        if placed < count:
            self.warnings.append(f'{sec["name"]} op {i}: placed {placed} of {count} (no room)')


# --------------------------------------------------------------------------- spec

SPEC_KEYS = {'id', 'label', 'library', 'tileset', 'size', 'seed', 'sections', 'entrances', 'npcs', 'targets',
             'intended_unreachable', 'note', 'scene', 'full_table', 'composite', 'generator', 'locked', 'composite_blend',
             'chests'}


def validate(spec):
    need(isinstance(spec, dict), 'spec must be a JSON object')
    unknown = set(spec) - SPEC_KEYS; need(not unknown, f'unknown spec keys {sorted(unknown)}')
    for k in ('id', 'label', 'library', 'size', 'sections'):
        need(k in spec, f'spec missing "{k}"')
    need(re.fullmatch(r'[a-z][a-z0-9_]{2,40}', spec['id']), 'id: lowercase letters, digits, underscore')
    need(re.fullmatch(r'[A-Z][A-Za-z0-9]{2,40}', spec['label']), 'label: PascalCase, used as Field_Fab<label>')
    need(isinstance(spec['size'], list) and len(spec['size']) == 2, 'size: [width, height] in cells')
    if 'composite_blend' in spec:
        need(spec.get('composite') and spec['composite_blend'] == 'primary',
             'composite_blend must be "primary" on a composite map')
    names = [s.get('name') for s in spec['sections']]
    need(len(set(names)) == len(names) and all(names), 'sections need unique names')
    rects = []
    for s in spec['sections']:
        for op in s.get('ops', []):
            need(op.get('op') in Builder.OPS, f'section {s["name"]}: unknown op {op.get("op")!r} (one of {Builder.OPS})')
        if s.get('rect'):
            rects.append((s['name'], s['rect']))
    for a, (an, ar) in enumerate(rects):           # sections with rects own disjoint areas (independent rebuilds)
        for bn, br in rects[a + 1:]:
            need(ar[0] + ar[2] <= br[0] or br[0] + br[2] <= ar[0] or ar[1] + ar[3] <= br[1] or br[1] + br[3] <= ar[1],
                 f'sections {an} and {bn} overlap')
    for e in spec.get('entrances', []):
        need({'id', 'x', 'y'} <= set(e), 'entrance needs id, x, y (cells)')
    ids = [c.get('id') for c in spec.get('chests', [])]
    need(all(isinstance(i, int) and 100 <= i <= 239 for i in ids) and len(set(ids)) == len(ids),
         'chests: each needs a unique id 100..239 (the trigger subject its scene row names)')
    for c in spec.get('chests', []):
        need(isinstance(c.get('at'), list) and len(c['at']) == 2, 'chest needs "at": [x, y] (cells)')


def load_spec(path):
    return json.loads(Path(path).read_text())


# --------------------------------------------------------------------------- output

def dirname(spec):
    return 'fab_' + spec['id']


def hexcell(c):
    return f'{c[0]:x}:{c[1]:x}:{c[2]:x}'


def grid_text(m, fill):
    rows = []
    for y in range(2 * m.H):
        row = []
        for x in range(2 * m.W):
            if y < m.H and x < m.W:
                c = m.layers[0][y * m.W + x]
            elif y < m.H:
                c = m.layers[1][y * m.W + x - m.W]
            elif x < m.W:
                c = m.layers[2][(y - m.H) * m.W + x]
            else:
                c = fill
            row.append(hexcell(c))
        rows.append(' '.join(row))
    return f'grid:128x128\tat:0,0\tfill:{hexcell(fill)}\n' + '\n'.join(rows) + '\n'


def parse_grid(text, W, H):
    _, cells, _ = viewer.grid(text)
    layers = [[None] * (W * H) for _ in range(3)]
    for y in range(H):
        for x in range(W):
            layers[0][y * W + x] = cells[y * GRID + x]
            layers[1][y * W + x] = cells[y * GRID + x + W]
            layers[2][y * W + x] = cells[(y + H) * GRID + x]
    return layers


def table_text(header, rows, hexa):
    f = (lambda v: f'0x{v:x}') if hexa else str
    return header + '\n' + '\n'.join('\t'.join(f(v) for v in r) for r in rows) + '\n'


def read_tables(out):
    mt = viewer.table((out / 'metatiles.tsv').read_text(), ['u16'] * 4)
    sh = viewer.table((out / 'shapes.tsv').read_text(), ['u8'] * 4)
    return mt, sh


COMPOSITE_SHEETS = [('Palette', 'palette.gbapal.lz'), ('TilesA', 'tiles_a.4bpp.mtf'), ('TilesB', 'tiles_b.4bpp.mtf'),
                    ('TilesC', 'tiles_c.4bpp.mtf'), ('TilesD', 'tiles_d.4bpp.mtf')]


def map_asm(spec, primary, extra):
    L = 'Field_Fab' + spec['label']; d = f'{MAPDIR}/{dirname(spec)}'; hd = list(primary.d['header']); W, H = spec['size']
    if spec.get('composite'):
        hd[7:10] = [1, 1, 1]                       # every layer reads sheets A and B (composite.py)
    lay = [l[2:8] for l in primary.d['layers']]
    def layer(x, y, l): return f'\tmap_layer {x}, {y}, ' + ', '.join(str(v) for v in l)
    parts = [('METATILES', 'metatiles.delta1.lz'), ('SHAPES', 'shapes.table.lz'), ('GRID', 'map.grid.lz')]
    opt = [('ANIMATION', 'tileset_anims.script.lz'), ('BLEND', 'blend.script.lz')]
    lines = ['\t.include "games/tbs/src/map/map.inc"', '\t.section .rodata', '\t.balign 4',
             f'@ Generated by tools/ashfall_devkit/map_factory from {spec["id"]}.json; tileset of {primary.dir}.',
             f'\t.global {L}', f'{L}:',
             f'\tmap_header 0, 0, {2 * W}, {2 * H}, ' + ', '.join(str(v) for v in hd[4:12]),
             layer(0, 0, lay[0]), layer(2 * W, 0, lay[1]), layer(0, 2 * H, lay[2])]
    for k, _ in parts:
        lines.append(f'\tmap_offset {L}, .L{L}_{k}')
    for k, _ in opt:
        lines.append(f'\tmap_offset {L}, .L{L}_{k}' if k in extra else f'\tmap_offset {L}')
    lines.append(f'\tmap_offset {L}, .L{L}_MARKERS')
    for k, f in parts + [o for o in opt if o[0] in extra]:
        lines += [f'.L{L}_{k}:', f'\t.incbin "{d}/{f}"', '\t.balign 4, 0']
    lines += [f'.L{L}_MARKERS:'] + [f'\ttreasure_spot {c["at"][0]}, {c["at"][1]}, {c["id"]}' for c in spec.get('chests', [])]
    lines += ['\ttreasure_spots_end', '\t.balign 4, 0']
    if spec.get('composite'):
        for k, f in COMPOSITE_SHEETS:
            lines += [f'\t.global {L}_{k}', f'{L}_{k}:', f'\t.incbin "{d}/{f}"', '\t.balign 4, 0']
    return '\n'.join(lines) + '\n'


PROVENANCE = ROOT / 'out/mapfab/.provenance'


def provenance(spec, root=None):
    """The last generated grid of a spec (before hand-made areas), kept in build output, never in games/.
    `root` (or MAPFAB_PROVENANCE) isolates it, e.g. a temporary workspace for a test checkout."""
    return Path(root or os.environ.get('MAPFAB_PROVENANCE') or PROVENANCE) / (dirname(spec) + '.txt')


def layer_pixels(b, layers=None, size=None, tables=None):
    """Each layer drawn alone (other layers disabled in the header), as RGB arrays: what a locked area looks
    like, metatile art, shapes and palette included. `size` renders a map of another size; `tables` (mt, shapes)
    renders it over other tables, such as the ones on disk."""
    import numpy as np
    from types import SimpleNamespace
    if size or tables:
        W, H = size or (b.m.W, b.m.H)
        t = b.tables if tables is None else SimpleNamespace(mt=tables[0], shapes=tables[1], adopt=b.tables.adopt)
        b = SimpleNamespace(m=SimpleNamespace(W=W, H=H, layers=layers or b.m.layers), primary=b.primary,
                            tables=t, composite=b.composite, comp=getattr(b, 'comp', None), spec=b.spec)
    out = []
    for i in range(3):
        d = scene_data(b, layers)
        hd = d['header']
        for j in range(3):
            if j != i:
                hd[4 + j] = 0
        im, _, _ = project().render_detailed(b.primary.row, scene_data=d, blend_report=None)
        out.append(np.asarray(im.convert('RGB')))
    return out


def saved_pixels(spec, prov_root, W, H):
    """The per-layer renders the last build saved beside its provenance grid, if they match a W x H map."""
    import numpy as np
    from PIL import Image
    prov = provenance(spec, prov_root)
    paths = [prov.with_suffix(f'.layer{li}.png') for li in range(3)]
    if not all(p.is_file() for p in paths):
        return None
    out = [np.asarray(Image.open(p).convert('RGB')) for p in paths]
    return out if all(a.shape[:2] == (H * 16, W * 16) for a in out) else None


def saved_final(spec, prov_root, W, H):
    """The grid the last build wrote (locked areas included), if it was a W x H map."""
    p = provenance(spec, prov_root).with_suffix('.final.txt')
    return parse_grid(p.read_text(), W, H) if p.is_file() else None


def locked_pixel_changes(spec, before, after):
    """[(layer, rect, pixels)] where a locked rect's rendered pixels differ between two layer_pixels results."""
    bad = []
    for x, y, w, h in spec.get('locked', []):
        sl = (slice(y * 16, (y + h) * 16), slice(x * 16, (x + w) * 16))
        for li in range(3):
            n = int((before[li][sl] != after[li][sl]).any(-1).sum())
            if n:
                bad.append((li, [x, y, w, h], n))
    return bad


def built_size(out):
    """[W, H] of the map already on disk, from its map.s header (windows depend on it)."""
    m = re.search(r'map_header\s+0,\s*0,\s*(\d+),\s*(\d+)', (out / 'map.s').read_text())
    need(m, f'{out}/map.s: no map_header')
    return int(m[1]) // 2, int(m[2]) // 2


def authored_cells(spec, out, prov_root=None):
    """Cells on disk that differ from the last generated grid and are not locked: hand edits a rebuild would
    discard. None when there is no provenance to compare with."""
    prov = provenance(spec, prov_root)
    if not prov.is_file() or not (out / 'map.s').is_file():
        return None
    W, H = built_size(out)
    disk = parse_grid((out / 'map.txt').read_text(), W, H)
    gen = parse_grid(prov.read_text(), W, H)
    locked = {(x, y) for x0, y0, w, h in spec.get('locked', []) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
    return sorted({(k % W, k // W) for li in range(3) for k in range(W * H)
                   if disk[li][k] != gen[li][k] and (k % W, k // W) not in locked})


def authored_guard(spec, out, discard_edits, prov_root=None):
    """Refuse a rebuild that would silently drop hand edits made outside `locked`."""
    cells = authored_cells(spec, out, prov_root)
    if cells and not discard_edits:
        xs, ys = [c[0] for c in cells], [c[1] for c in cells]
        raise FabError(f'{len(cells)} hand-edited cells outside `locked` would be lost (bounding rect '
                       f'{[min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1]}, first {cells[:6]}): '
                       f'add them to `locked`, or rebuild with --discard-edits')


def write_output(spec, b, out, only=None, discard_edits=False, prov_root=None, accept_pixel_changes=False):
    """Write the map folder. With only=SECTION, keep every cell outside that section's rect as it is on disk."""
    m = b.m; fill = (resolve_fill(b.primary)[0])
    fill = b.tables.adopt(b.primary, fill, 0)
    if only:
        sec = next((s for s in spec['sections'] if s['name'] == only), None); need(sec, f'--only: no section {only!r}')
        need((out / 'map.txt').is_file(), '--only needs an existing build in --out')
        old = parse_grid((out / 'map.txt').read_text(), m.W, m.H); r = sec.get('rect') or (0, 0, m.W, m.H)
        for li in range(3):
            for y in range(m.H):
                for x in range(m.W):
                    if not Builder.clip(r, x, y):
                        m.layers[li][y * m.W + x] = old[li][y * m.W + x]
    generated = grid_text(m, fill)          # this spec's own cells, before hand-made areas are copied in
    if (out / 'map.txt').is_file() and not only:
        authored_guard(spec, out, discard_edits, prov_root)
    before = None
    if spec.get('locked') and (out / 'map.txt').is_file():
        # Hand-made areas: every rebuild copies these rectangles from disk untouched (their cells keep their
        # metatile numbers because a locked spec always rebuilds over the tables on disk). The disk map is read
        # at its own size, so a spec grown east/south keeps them at the same map cells.
        oW, oH = built_size(out)
        old = parse_grid((out / 'map.txt').read_text(), oW, oH)
        for x0, y0, w, h in spec['locked']:
            need(x0 + w <= oW and y0 + h <= oH, f'locked {[x0, y0, w, h]} lies outside the built {oW}x{oH} map')
            for li in range(3):
                for y in range(y0, y0 + h):
                    for x in range(x0, x0 + w):
                        if m.inside(x, y):
                            m.layers[li][y * m.W + x] = old[li][y * oW + x]
        # What the locked areas look like now (disk cells over the tables on disk, which a locked build extends,
        # never renumbers), against what they will look like: composite art or palette changes show here.
        # Disk cells over the disk's tables (and today's art and palette) catch changed metatiles and shapes.
        # Where the disk still holds exactly what the last build wrote, its saved renders are the truth and
        # also catch a composite art or palette change; hand edits since then are judged on disk cells alone.
        disk_tables = read_tables(out) if (out / 'metatiles.tsv').is_file() else None
        before = layer_pixels(b, old, (oW, oH), disk_tables)
        saved, last = saved_pixels(spec, prov_root, oW, oH), saved_final(spec, prov_root, oW, oH)
        if saved is not None and last is not None:
            for x0, y0, w, h in spec['locked']:
                if all(old[li][y * oW + x] == last[li][y * oW + x] for li in range(3)
                       for y in range(y0, y0 + h) for x in range(x0, x0 + w)):
                    sl = (slice(y0 * 16, (y0 + h) * 16), slice(x0 * 16, (x0 + w) * 16))
                    for li in range(3):
                        before[li] = before[li].copy()
                        before[li][sl] = saved[li][sl]
        changed = locked_pixel_changes(spec, before, layer_pixels(b))
        need(not changed or accept_pixel_changes,
             f'locked areas would look different (layer, rect, pixels): {changed[:6]}; '
             f'rebuild with --accept-pixel-changes if intended')
    out.mkdir(parents=True, exist_ok=True)
    extra = {}
    for kind, name in (('ANIMATION', 'tileset_anims.tsv'), ('BLEND', 'blend.tsv')):
        # Tile animation is remapped separately. Blend targets background layers, not tile IDs.
        inherit = not b.composite or (kind == 'BLEND' and spec.get('composite_blend') == 'primary')
        src = b.primary.asset(kind) if inherit else None
        if src and (ROOT / src).is_file():
            extra[kind] = name; (out / name).write_text((ROOT / src).read_text())
        elif kind == 'BLEND' and b.composite and (out / name).is_file():
            (out / name).unlink()  # do not leave a stale script referenced by budget/check
    if b.composite:                                         # its own animation, rewritten from the sources'
        script = b.comp.anim_script()
        if script:
            extra['ANIMATION'] = 'tileset_anims.tsv'
        elif (out / 'tileset_anims.tsv').is_file():
            (out / 'tileset_anims.tsv').unlink()
    hdr_mt = (ROOT / project().headers[b.primary.labels[0]][0]).with_name('metatiles.tsv').read_text().splitlines()[0]
    hdr_sh = (ROOT / project().headers[b.primary.labels[0]][0]).with_name('shapes.tsv').read_text().splitlines()[0]
    (out / 'metatiles.tsv').write_text(table_text(hdr_mt, b.tables.mt, True))
    (out / 'shapes.tsv').write_text(table_text(hdr_sh, b.tables.shapes, False))
    (out / 'map.txt').write_text(grid_text(m, fill))
    (out / 'map.s').write_text(map_asm(spec, b.primary, extra))
    if not only:
        prov = provenance(spec, prov_root)
        prov.parent.mkdir(parents=True, exist_ok=True)
        prov.write_text(generated)
        prov.with_suffix('.final.txt').write_text(grid_text(m, fill))
        from PIL import Image
        for li, a in enumerate(layer_pixels(b)):
            Image.fromarray(a).save(prov.with_suffix(f'.layer{li}.png'))
    if b.composite:
        b.comp.write(out)
    return extra


def scene_data(b, layers=None):
    """A viewer.Project.load-shaped dict for the generated map, so the native renderer and terrain model apply."""
    m = b.m; layers = layers or m.layers; d = dict(b.primary.d); W, H = m.W, m.H
    fill = b.tables.adopt(b.primary, resolve_fill(b.primary)[0], 0)
    cells = [fill] * (GRID * GRID)
    for y in range(H):
        for x in range(W):
            cells[y * GRID + x] = layers[0][y * W + x]
            cells[y * GRID + x + W] = layers[1][y * W + x]
            cells[(y + H) * GRID + x] = layers[2][y * W + x]
    hd = list(b.primary.d['header']); hd[2], hd[3] = 2 * W, 2 * H
    lays = [[0, 0] + b.primary.d['layers'][0][2:], [2 * W, 0] + b.primary.d['layers'][1][2:], [0, 2 * H] + b.primary.d['layers'][2][2:]]
    d.update(header=hd, layers=lays, cells=cells, original=cells, mt=[list(r) for r in b.tables.mt],
             shapes=[list(r) for r in b.tables.shapes], placeholders=0, markers=[], label='Field_Fab' + b.spec['label'], scenes=[])
    if b.composite:
        hd[7:10] = [1, 1, 1]
        d.update(art=b.comp.art(), palette=b.comp.palette(), animText=None,
                 animationInventory=dict(frameCommands=0, sourceTiles=[], destinationTiles=[]))
        if b.spec.get('composite_blend') != 'primary':
            d.update(blendText=None, blendExpected=False, blendInventory=None)
    return d


def blend_report(d):
    """{} (composite with the map's blend script, as the game shows it) when the map has one, else None."""
    return {} if d.get('blendExpected') and d.get('blendInventory') is not None else None


def render(b, layers=None, path=None, sections=False, scale=1):
    from PIL import ImageDraw
    d = scene_data(b, layers)
    im, _, _ = project().render_detailed(b.primary.row, scene_data=d, blend_report=blend_report(d))
    im = im.convert('RGB')
    if sections:
        dr = ImageDraw.Draw(im)
        for s in b.spec['sections']:
            if s.get('rect'):
                x, y, w, h = s['rect']; dr.rectangle([x * 16, y * 16, (x + w) * 16 - 1, (y + h) * 16 - 1], outline=(255, 255, 255)); dr.text((x * 16 + 3, y * 16 + 2), s['name'], fill=(255, 255, 255))
    if scale != 1:
        im = im.resize((im.width * scale, im.height * scale))
    if path:
        im.save(path)
    return im


# --------------------------------------------------------------------------- collision model adapter

class FabMap:
    """Duck-types tools/qa/collision core.Map over a generated map, for sim.reach and core.overlay."""

    def __init__(self, b, layers=None):
        import core  # noqa: F401
        self.viewer, self.terrain, self.P = viewer, terrain, project()
        self.d = scene_data(b, layers); self.cells = self.d['cells']; self.b = b; self.layers_ = layers
        self.label = self.d['label']; self.row = b.primary.row
        self.x0, self.z0, self.x1, self.z1 = terrain.bounds(self.d)
        self.gx0, self.gz0, self.gx1, self.gz1 = 0, 0, b.m.W, b.m.H
        self.lookup = self.P.terrain_tables(); self._art = None

    def cell(self, gx, gz):
        import core
        return core.Map.cell(self, gx, gz)

    def actor_cell(self, x, z, layer=0):
        i = terrain.cell_index(self.d, layer, x, z)
        return None if i is None else (i % GRID, i // GRID)

    def in_bounds(self, gx, gz):
        return 0 <= gx < self.b.m.W and 0 <= gz < self.b.m.H

    def kind(self, c):
        import core
        return core.Map.kind(self, c)

    def artwork(self):
        if self._art is None:
            self._art = render(self.b, self.layers_)
        return self._art


# --------------------------------------------------------------------------- checks

def reachability(b, layers=None):
    import sim
    fm = FabMap(b, layers); spec = b.spec
    starts = [(e['x'], e['y']) for e in spec.get('entrances', [])]
    if not starts:
        return dict(status='unverified', reason='spec has no entrances')
    seen, _ = sim.reach(fm, starts)
    targets = []
    W = b.m.W; L0 = layers[0] if layers else b.m.layers[0]
    for y in range(b.m.H):                                   # every trigger cell: exits, doors, examine spots
        for x in range(W):
            beh = L0[y * W + x][1]
            if 1 <= beh <= 239 or 242 <= beh <= 247:
                adj = [(x + dx, y + dy) for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]
                targets.append(dict(kind='trigger', behavior=beh, cell=[x, y], reachable=any(a in seen for a in adj)))
    for n in spec.get('npcs', []) + spec.get('targets', []):
        adj = [(n['x'] + dx, n['y'] + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        targets.append(dict(kind=n.get('kind', 'npc'), cell=[n['x'], n['y']], reachable=any(a in seen for a in adj)))
    intended = {tuple(c) for c in spec.get('intended_unreachable', [])}
    bad = [t for t in targets if not t['reachable'] and tuple(t['cell']) not in intended]
    # Exits grouped by behavior: one reachable cell of an exit region is enough.
    by = {}
    for t in targets:
        if t['kind'] == 'trigger' and tuple(t['cell']) not in intended:
            by.setdefault(t['behavior'], []).append(t['reachable'])
    exits_bad = sorted(k for k, v in by.items() if not any(v))
    others_bad = [t for t in bad if t['kind'] != 'trigger']
    return dict(status='failed' if exits_bad or others_bad else 'passed', evidence='STATIC', reachable_cells=len(seen),
                intended_unreachable=sorted(intended),
                unreachable_triggers=exits_bad, unreachable_targets=others_bad, targets=len(targets))


def composition(b, layers=None):
    """Numbers a reviewer can compare between maps; none of them is a verdict."""
    m = b.m; L0 = layers[0] if layers else m.layers[0]; W, H = m.W, m.H
    same = sum(L0[y * W + x][0] == L0[y * W + (W - 1 - x)][0] for y in range(H) for x in range(W // 2))
    sym = same / max(1, H * (W // 2))
    pl = [p for p in m.placements if not p.get('frame')]
    deco = [p for p in pl if 'scatter' in str(p)]
    cx = [(p['x'] + p['w'] / 2, p['y'] + p['h'] / 2) for p in m.placements]
    nn = []
    for i, a in enumerate(cx):
        d = [((a[0] - c[0]) ** 2 + (a[1] - c[1]) ** 2) ** .5 for j, c in enumerate(cx) if j != i]
        if d:
            nn.append(min(d))
    free = [not m.solid[k] for k in range(W * H)]
    best = 0                                                  # largest open square (negative space)
    dp = [[0] * (W + 1) for _ in range(H + 1)]
    for y in range(1, H + 1):
        for x in range(1, W + 1):
            if free[(y - 1) * W + x - 1]:
                dp[y][x] = 1 + min(dp[y - 1][x], dp[y][x - 1], dp[y - 1][x - 1]); best = max(best, dp[y][x])
    rep = {}
    for p in m.placements:
        rep[p['prefab']] = rep.get(p['prefab'], 0) + 1
    adj_same = sum(1 for a in m.placements for c in m.placements if a is not c and a['prefab'] == c['prefab']
                   and abs(a['x'] - c['x']) <= a['w'] and abs(a['y'] - c['y']) <= a['h'] and a['op'] != c['op']) // 2
    return dict(mirror_symmetry=round(sym, 3), occupied_share=round(sum(m.solid) / (W * H), 3),
                largest_open_square=best, placements=len(m.placements), prefab_use=rep,
                mean_nearest_neighbour=round(sum(nn) / len(nn), 2) if nn else None,
                same_prefab_touching_across_ops=adj_same,
                notes=['mirror_symmetry above ~0.6 reads as artificial', 'largest_open_square under 3 reads as cluttered',
                       'composition numbers inform review; they do not approve a map'])


def trigger_cells(b):
    """{behavior: [[x, y], ...]} of every trigger and search-spot cell on the ground layer."""
    out = {}
    for k, c in enumerate(b.m.layers[0]):
        if 1 <= c[1] <= 247:
            out.setdefault(str(c[1]), []).append([k % b.m.W, k // b.m.W])
    return out


def ags_graphics():
    exe = ROOT / 'tools/out/ags-graphics'
    return exe if exe.is_file() else None


def budget(out, extra):
    """Encode every table with the build's own encoder and report its ROM bytes."""
    exe = ags_graphics()
    if not exe:
        return dict(status='unverified', reason='tools/out/ags-graphics not built (make tools)')
    sizes = {}
    with tempfile.TemporaryDirectory() as t:
        composite_files = [(f'{n}.png', f) for n, f in (('palette', 'palette.gbapal.lz'), ('tiles_a', 'tiles_a.4bpp.mtf'), ('tiles_b', 'tiles_b.4bpp.mtf'),
                                                         ('tiles_c', 'tiles_c.4bpp.mtf'), ('tiles_d', 'tiles_d.4bpp.mtf'))] if (out / 'palette.png').is_file() else []
        for src, dst in [('map.txt', 'map.grid.lz'), ('metatiles.tsv', 'metatiles.delta1.lz'), ('shapes.tsv', 'shapes.table.lz')] + \
                [(n, n.replace('.tsv', '.script.lz')) for n in extra.values()] + composite_files:
            r = subprocess.run([str(exe), str(out / src), f'{t}/{dst}'], capture_output=True, text=True)
            if r.returncode:
                return dict(status='failed', file=src, error=r.stderr.strip()[-400:])
            sizes[dst] = os.path.getsize(f'{t}/{dst}')
    if composite_files:
        return dict(status='passed', evidence='encoded with tools/out/ags-graphics', bytes=sizes, total=sum(sizes.values()),
                    new_resources=6, note='composite: its own palette and four tile sheets (resources counted in total)')
    return dict(status='passed', evidence='encoded with tools/out/ags-graphics', bytes=sizes, total=sum(sizes.values()),
                new_resources=1, note='borrows the primary palette and tile sheets: no new graphics resources')


def composite_budget(b):
    """Tile and palette use of a composite against the GBA limits (composite.py), or None."""
    return b.comp.report() if b.composite else None


def diff_layers(a, b, W, H):
    out = []
    for li in range(3):
        for k in range(W * H):
            if a[li][k] != b[li][k]:
                out.append((li, k % W, k // W, a[li][k], b[li][k]))
    return out


def check(spec, out):
    b = None
    disk_tables = read_tables(out) if (out / 'metatiles.tsv').is_file() else None
    b = Builder(spec, disk_tables, out)
    b.build(); W, H = b.m.W, b.m.H
    res = dict(spec=spec['id'], out=str(out), evidence='STATIC')
    if not (out / 'map.txt').is_file():
        res['status'] = 'failed'; res['error'] = 'no build at --out (run build first)'; return res, b
    disk = parse_grid((out / 'map.txt').read_text(), W, H)
    problems = []
    nmt, nsh = len(disk_tables[0]), len(disk_tables[1])
    for li in range(3):
        for k, c in enumerate(disk[li]):
            if (c[0] & 4095) >= nmt or c[2] >= nsh:
                problems.append(dict(kind='invalid-cell-reference', layer=li, cell=[k % W, k // W]))
    damage, edits = [], []
    locked = {(x, y) for x0, y0, w, h in spec.get('locked', []) for x in range(x0, x0 + w) for y in range(y0, y0 + h)}
    for li, x, y, want, got in diff_layers(b.m.layers, disk, W, H):
        if (x, y) in locked:
            continue                                  # hand-made: the generator does not own these cells
        own = b.m.owner[y * W + x]
        rec = dict(layer=li, cell=[x, y], expected=hexcell(want), found=hexcell(got), owner=list(own) if own else None)
        # A cell a prefab placed, changed on disk, is damage only when its picture changed and the found
        # metatile is not the prefab's own: provenance proves what belongs there.
        prefab_owned = own is not None and own[2] in b.lib.prefabs
        (damage if prefab_owned else edits).append(rec)
    reach = reachability(b, disk)
    res.update(status='failed' if problems or damage or reach['status'] == 'failed' else 'passed',
               structural=problems, prefab_damage=damage, manual_edits=edits, reachability=reach,
               composition=composition(b, disk), budget=budget(out, {k: v for k, v in (('ANIMATION', 'tileset_anims.tsv'), ('BLEND', 'blend.tsv')) if (out / v).is_file()}),
               warnings=b.warnings)
    res['summary'] = (f"{res['status']}: {len(damage)} damaged prefab cells, {len(edits)} manual edits (reviewable), "
                      f"reachability {reach['status']}")
    return res, b


def repair(spec, out, apply):
    """Restore prefab-owned cells that differ from what the spec places. Never touches manual edits
    outside prefab footprints, never changes art the spec does not prove. Writes a journal for undo."""
    res, b = check(spec, out)
    W, H = b.m.W, b.m.H
    disk = parse_grid((out / 'map.txt').read_text(), W, H)
    fixes = res.get('prefab_damage', [])
    fixed = copy.deepcopy(disk)
    for f in fixes:
        x, y = f['cell']; fixed[f['layer']][y * W + x] = b.m.layers[f['layer']][y * W + x]
    report = dict(spec=spec['id'], proposals=fixes, applied=False, confidence='high (cell provenance from the spec)',
                  untouched_manual_edits=len(res.get('manual_edits', [])))
    if apply and fixes:
        jdir = ROOT / 'out/mapfab_journal' / spec['id']; jdir.mkdir(parents=True, exist_ok=True)
        stamp = hashlib.sha1((out / 'map.txt').read_bytes()).hexdigest()[:12]
        (jdir / f'map.txt.{stamp}.before').write_bytes((out / 'map.txt').read_bytes())
        fill = b.tables.adopt(b.primary, resolve_fill(b.primary)[0], 0)
        b2 = copy.copy(b); b2.m = copy.copy(b.m); b2.m.layers = fixed
        (out / 'map.txt').write_text(grid_text(b2.m, fill))
        report.update(applied=True, undo=str(jdir / f'map.txt.{stamp}.before'))
    return report


# --------------------------------------------------------------------------- suggest / prefabs / sources

def suggest(source, min_cells=4):
    """Candidate prefab rectangles on a native map. A cell is structure when either upper layer differs
    from that layer's dominant metatile (roofs, canopies, raised terrain) or its behavior is a wall, a
    trigger or a search spot; connected structure becomes one candidate. A hint, never a decision."""
    from collections import Counter
    s = Source.get(source)
    bg = [Counter(s.cell(li, x, y)[0] & 4095 for y in range(s.H) for x in range(s.W)).most_common(1)[0][0] for li in range(3)]
    def structural(x, y):
        b = s.cell(0, x, y)[1]
        return any((s.cell(li, x, y)[0] & 4095) != bg[li] for li in (1, 2)) or b == MB_WALL or 1 <= b <= 239 or 242 <= b <= 247
    seen = set(); out = []
    for y in range(s.H):
        for x in range(s.W):
            if (x, y) in seen or not structural(x, y):
                continue
            q = [(x, y)]; seen.add((x, y)); comp = []
            while q:
                cx, cy = q.pop(); comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (cx + dx, cy + dy)
                    if 0 <= n[0] < s.W and 0 <= n[1] < s.H and n not in seen and structural(*n):
                        seen.add(n); q.append(n)
            if len(comp) < min_cells:
                continue
            xs = [c[0] for c in comp]; ys = [c[1] for c in comp]
            r = [min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1]
            trig = sorted({s.cell(0, cx, cy)[1] for cx, cy in comp if 1 <= s.cell(0, cx, cy)[1] <= 239})
            walls = sum(s.cell(0, cx, cy)[1] == MB_WALL for cx, cy in comp)
            out.append(dict(rect=r, cells=len(comp), fill=round(len(comp) / (r[2] * r[3]), 2), trigger_ids=trig,
                            wall_share=round(walls / len(comp), 2)))
    return dict(source=source, size=[s.W, s.H], dominant_upper_metatiles=bg[1:], candidates=sorted(out, key=lambda c: -c['cells']))


def view(source, rect, path, scale=2):
    """Render part of a native map with a labelled cell grid (for choosing prefab rectangles)."""
    from PIL import ImageDraw
    s = Source.get(source); x, y, w, h = rect or (0, 0, s.W, s.H)
    im, _ = project().render(s.row); im = im.convert('RGB').crop((x * 16, y * 16, (x + w) * 16, (y + h) * 16))
    im = im.resize((im.width * scale, im.height * scale)); dr = ImageDraw.Draw(im); c = 16 * scale
    for i in range(w + 1):
        dr.line([(i * c, 0), (i * c, im.height)], fill=(255, 255, 255) if (x + i) % 5 == 0 else (90, 90, 90))
    for j in range(h + 1):
        dr.line([(0, j * c), (im.width, j * c)], fill=(255, 255, 255) if (y + j) % 5 == 0 else (90, 90, 90))
    for i in range(0, w, 5 - x % 5 if x % 5 else 5):
        pass
    for i in range(w):
        if (x + i) % 5 == 0:
            dr.text((i * c + 2, 1), str(x + i), fill=(255, 255, 0))
    for j in range(h):
        if (y + j) % 5 == 0:
            dr.text((2, j * c + 2), str(y + j), fill=(0, 255, 255))
    im.save(path)
    return dict(source=source, rect=[x, y, w, h], png=path)


def prefab_sheet(lib, path, names=None):
    """Each prefab as it will be stamped: placed on the library's first terrain, mask and rebasing applied,
    with its collision drawn beside it."""
    from PIL import Image, ImageDraw
    import core
    names = names or sorted(lib.prefabs); ground = next(iter(lib.terrains))
    tiles = []
    for n in names:
        w, h = lib.prefabs[n]['rect'][2:]
        spec = dict(id='sheet_preview', label='SheetPreview', library=lib.name, size=[w + 2, h + 2], seed=0,
                    sections=[dict(name='s', ops=[dict(op='fill', terrain=ground), dict(op='place', prefab=n, at=[1, 1])])])
        if lib.tilesets > 1:
            spec['composite'] = True
        b = Builder(spec); b.build()
        art = render(b); col = core.overlay(FabMap(b), scale=1, grid=False).convert('RGB')
        both = Image.new('RGB', (art.width * 2 + 4, art.height), (24, 24, 28)); both.paste(art, (0, 0)); both.paste(col, (art.width + 4, 0))
        tiles.append((f'{n} base {lib.base_of(lib.prefabs[n])}', both))
    cols = 3; cw = max(t.width for _, t in tiles) + 10; ch = max(t.height for _, t in tiles) + 20
    sheet = Image.new('RGB', (cols * cw, ((len(tiles) + cols - 1) // cols) * ch), (24, 24, 28)); dr = ImageDraw.Draw(sheet)
    for i, (n, t) in enumerate(tiles):
        x, y = (i % cols) * cw + 4, (i // cols) * ch + 16
        sheet.paste(t, (x, y)); dr.text((x, y - 13), n, fill=(230, 230, 230))
    sheet.save(path)


def sources(group):
    P = project(); out = []; groups = {}
    for i, r in enumerate(P.rows):
        if i == 1 or r[0] not in P.headers:
            continue
        try:
            s = Source.get(map_dir_of(r[0]) + f'@{i}')
        except FabError as e:
            out.append(dict(row=i, map=map_dir_of(r[0]), error=str(e))); continue
        key = hashlib.sha1(repr(s.key).encode()).hexdigest()[:8]
        out.append(dict(row=i, map=s.dir, scenes=P.scenes.get(i, []), size=[s.W, s.H], tileset=key))
        groups.setdefault(key, []).append(s.dir)
    return dict(groups={k: sorted(set(v)) for k, v in groups.items() if len(set(v)) > 1}) if group else dict(maps=out)


# --------------------------------------------------------------------------- cli

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('sources'); p.add_argument('--group', action='store_true')
    p = sub.add_parser('suggest'); p.add_argument('source'); p.add_argument('--min-cells', type=int, default=4)
    p = sub.add_parser('view'); p.add_argument('source'); p.add_argument('--rect'); p.add_argument('--png', required=True); p.add_argument('--scale', type=int, default=2)
    p = sub.add_parser('prefabs'); p.add_argument('library'); p.add_argument('--tag'); p.add_argument('--sheet')
    for name in ('build', 'check', 'repair'):
        p = sub.add_parser(name); p.add_argument('spec'); p.add_argument('--out')
        if name == 'build':
            p.add_argument('--only'); p.add_argument('--preview'); p.add_argument('--overlay'); p.add_argument('--scale', type=int, default=1)
            p.add_argument('--discard-edits', action='store_true', help='rebuild even over hand edits outside `locked`')
            p.add_argument('--accept-pixel-changes', action='store_true', help='rebuild even if locked areas would render differently')
            p.add_argument('--provenance', help='provenance directory (default out/mapfab/.provenance or $MAPFAB_PROVENANCE)')
        if name == 'check':
            p.add_argument('--json')
        if name == 'repair':
            p.add_argument('--apply', action='store_true')
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'sources':
            r = sources(a.group)
        elif a.cmd == 'suggest':
            r = suggest(a.source, a.min_cells)
        elif a.cmd == 'view':
            r = view(a.source, [int(v) for v in a.rect.split(',')] if a.rect else None, a.png, a.scale)
        elif a.cmd == 'prefabs':
            lib = Library(a.library, mixed=True)   # a listing or sheet only; Builder enforces one tileset
            names = lib.with_tag([a.tag]) if a.tag else sorted(lib.prefabs)
            r = dict(library=lib.name, terrains={n: dict(source=t['source'], rect=t['rect']) for n, t in lib.terrains.items()},
                     prefabs={n: dict(source=lib.prefabs[n]['source'], rect=lib.prefabs[n]['rect'], tags=lib.prefabs[n]['tags'], mask=lib.prefabs[n]['mask']) for n in names})
            if a.sheet:
                prefab_sheet(lib, a.sheet, names); r['sheet'] = a.sheet
        else:
            spec = load_spec(a.spec); out = Path(a.out) if a.out else ROOT / 'out/mapfab' / dirname(spec)
            if a.cmd == 'build':
                existing = read_tables(out) if ((a.only or spec.get('locked')) and (out / 'metatiles.tsv').is_file()) else None
                b = Builder(spec, existing, out); b.build(); extra = write_output(spec, b, out, a.only, a.discard_edits, a.provenance, a.accept_pixel_changes)
                r = dict(spec=spec['id'], out=str(out), size=spec['size'], metatiles=len(b.tables.mt), shapes=len(b.tables.shapes),
                         placements=len(b.m.placements), only=a.only, files=sorted(os.listdir(out)), warnings=b.warnings,
                         triggers=trigger_cells(b))
                import reservations
                r['reservations'] = reservations.with_grid(reservations.from_builder(b), *spec['size'])
                if a.preview or a.overlay:
                    layers = parse_grid((out / 'map.txt').read_text(), b.m.W, b.m.H)
                    if a.preview:
                        render(b, layers, a.preview, sections=False, scale=a.scale); r['preview'] = a.preview
                    if a.overlay:
                        import core
                        core.overlay(FabMap(b, layers), scale=a.scale or 2).save(a.overlay); r['overlay'] = a.overlay
            elif a.cmd == 'check':
                r, _ = check(spec, out)
                if a.json:
                    Path(a.json).write_text(json.dumps(r, indent=1))
            else:
                r = repair(spec, out, a.apply)
    except FabError as e:
        print(json.dumps(dict(error=str(e)))); return 2
    print(json.dumps(r, indent=1, default=list))
    return 1 if isinstance(r, dict) and r.get('status') == 'failed' else 0


if __name__ == '__main__':
    sys.exit(main())
