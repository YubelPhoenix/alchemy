"""core - Ashfall collision toolkit core (host side, read-only on game data).
Reuses tools/qa/map_graphics (viewer.Project artwork renderer + terrain.py native terrain model).
Cell = 16x16 px actor-space cell; behavior 0xff = impassable (native), 1..239 scene events, 240+ special.
All outputs state their evidence level: STATIC (host model), never gameplay acceptance."""
import sys, os, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

def _find_root(start=None):
    p = Path(start or os.environ.get('ASHFALL_ROOT') or Path.cwd()).resolve()
    for q in [p, *p.parents]:
        if (q / 'tools/qa/map_graphics/viewer.py').is_file(): return q
    raise SystemExit('ASHFALL_ROOT: run inside an Ashfall checkout or set ASHFALL_ROOT')

class Map:
    def __init__(self, root, label):
        self.root = _find_root(root)
        sys.path.insert(0, str(self.root / 'tools/qa/map_graphics'))
        import viewer, terrain
        self.viewer, self.terrain = viewer, terrain
        self.P = viewer.Project(str(self.root))
        names = [r[0] for r in self.P.rows]
        norm = lambda n: n.lower().replace('/', '_').replace('-', '_')
        # a number is a row: several rows of the original share one label
        want = '' if isinstance(label, int) else norm(label)
        cand = [label] if isinstance(label, int) else [i for i, n in enumerate(names) if norm(n) == want] or \
               [i for i, n in enumerate(names) if norm(n) == 'field_' + want] or \
               [i for i, n in enumerate(names) if norm(n).endswith('_' + want)]
        if len(cand) != 1: raise SystemExit(f'map label {label!r} matched {len(cand)} rows; candidates: {[names[i] for i in cand] or "none"}; known: {names[:5]}...')
        self.row = cand[0]; self.label = names[self.row]
        self.d = self.P.load(self.row)
        self.grid_path = self._grid_path()
        self.cells = self.d['cells']
        self.x0, self.z0, self.x1, self.z1 = terrain.bounds(self.d)
        self.gx0, self.gz0, self.gx1, self.gz1 = self.x0 // 16, self.z0 // 16, (self.x1 + 15) // 16, (self.z1 + 15) // 16
        self.lookup = self.P.terrain_tables() if hasattr(self.P, 'terrain_tables') else None
        self._art = None

    def _grid_path(self):
        import re
        label = self.P.rows[self.row][0]; _, txt = self.P.headers[label]
        mm = re.search(r'^\.L' + re.escape(label) + r'_GRID:\s*\n\s*\.incbin\s+"([^"]+)"', txt, re.M)
        if not mm: raise SystemExit('cannot locate map.txt for ' + label)
        return self.P.path(self.P.source(mm[1], 'GRID'))
    # ---- cell model -------------------------------------------------
    def cell(self, gx, gz):
        if not (0 <= gx < 128 and 0 <= gz < 128): return None
        p, b, s = self.cells[gz * 128 + gx]
        return dict(gx=gx, gz=gz, metatile=p & 0xfff, flags=p >> 12, behavior=b, shape=s,
                    shape_def=tuple(self.d['shapes'][s]))
    def actor_cell(self, x, z, layer=0):
        """actor pixel -> (gx,gz) using the engine's linear index (terrain.cell_index)"""
        i = self.terrain.cell_index(self.d, layer, x, z)
        return None if i is None else (i % 128, i // 128)
    def in_bounds(self, gx, gz): return self.gx0 <= gx < self.gx1 and self.gz0 <= gz < self.gz1
    def kind(self, c):
        """native classification of a cell for display: blocked / event / special / elevation / flat / unknown"""
        if c is None: return 'unknown'
        b = c['behavior']
        if b == 255: return 'blocked'
        sk = c['shape_def'][0] & 15
        if 1 <= b <= 239: return 'event'
        if b >= 240: return 'special'
        if sk not in (0, 14, 15): return 'elevation'
        return 'walkable'

    def artwork(self):
        if self._art is None:
            im, _ = self.P.render(self.row); self._art = im.convert('RGB')
        return self._art

COLORS = {'walkable': (58, 200, 90), 'blocked': (220, 50, 60), 'event': (170, 80, 220),
          'special': (240, 200, 40), 'elevation': (60, 120, 230), 'unknown': (130, 130, 130)}

def overlay(m, opacity=0.45, scale=2, grid=True, mark=None, flagged=None, show=('walkable', 'blocked', 'event', 'special', 'elevation')):
    """Collision over the real rendered artwork. mark: [(gx,gz,label)], flagged: {(gx,gz): colour}"""
    art = m.artwork().resize((m.artwork().width * scale, m.artwork().height * scale), Image.NEAREST).convert('RGBA')
    lay = Image.new('RGBA', art.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    cs = 16 * scale
    for gz in range(m.gz0, m.gz1):
        for gx in range(m.gx0, m.gx1):
            k = m.kind(m.cell(gx, gz))
            if k not in show: continue
            x, y = (gx * 16 - m.x0) * scale, (gz * 16 - m.z0) * scale
            dr.rectangle([x, y, x + cs - 1, y + cs - 1], fill=COLORS[k] + (int(255 * opacity),))
    art = Image.alpha_composite(art, lay); dr = ImageDraw.Draw(art)
    f = ImageFont.load_default()
    if grid:
        for gx in range(m.gx0, m.gx1 + 1):
            x = (gx * 16 - m.x0) * scale; dr.line([x, 0, x, art.height], fill=(0, 0, 0, 70) if gx % 4 else (0, 0, 0, 160))
            if gx % 4 == 0: dr.text((x + 2, 1), str(gx), fill=(255, 255, 255, 255), font=f)
        for gz in range(m.gz0, m.gz1 + 1):
            y = (gz * 16 - m.z0) * scale; dr.line([0, y, art.width, y], fill=(0, 0, 0, 70) if gz % 4 else (0, 0, 0, 160))
            if gz % 4 == 0: dr.text((2, y + 2), str(gz), fill=(255, 255, 255, 255), font=f)
    for (gx, gz), col in (flagged or {}).items():
        x, y = (gx * 16 - m.x0) * scale, (gz * 16 - m.z0) * scale
        dr.rectangle([x, y, x + cs - 1, y + cs - 1], outline=col + (255,), width=3)
    for gx, gz, lab in (mark or []):
        x, y = (gx * 16 - m.x0) * scale + cs // 2, (gz * 16 - m.z0) * scale + cs // 2
        dr.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255)); dr.text((x + 7, y - 5), lab, fill=(255, 255, 0, 255), font=f)
    return art.convert('RGB')

# ---------------- artwork-vs-collision heuristics ----------------
NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
def suspects(m):
    """Return findings [{kind,cls,gx,gz,why}] ; cls = 'probable' | 'heuristic'. Never auto-edits.
    H1 blocked-but-same-art-walkable: this metatile (same id+flags) is walkable (behavior 0, flat) elsewhere in the map
    H2 walkable-but-same-art-blocked: the reverse (walkable walls/obstacles)
    H3 blocked cell fully enclosed by walkable neighbours of same metatile family (isolated invisible post)
    H4 straight invisible barrier: >=3 collinear H1 cells
    H5 isolated walkable island (walkable component not connected to the main walkable region)"""
    from collections import defaultdict, Counter
    def art_key(gx, gz):
        cell = m.cell(gx, gz)
        # The rendered tile is above the actor-grid origin on elevated maps.
        # Use the projected artwork for the reuse check, not the cell under
        # the unprojected z coordinate. Retain the actual collision shape.
        _, py = projected_origin(m, gx, gz)
        visual = m.cell(gx, py // 16)
        return (visual['metatile'] if visual else cell['metatile'],
                cell['flags'], cell['shape_def'])
    stat = defaultdict(Counter)
    for gz in range(m.gz0, m.gz1):
        for gx in range(m.gx0, m.gx1):
            c = m.cell(gx, gz); stat[art_key(gx, gz)][m.kind(c)] += 1
    out = []
    h1 = set()
    for gz in range(m.gz0, m.gz1):
        for gx in range(m.gx0, m.gx1):
            c = m.cell(gx, gz); k = m.kind(c); s = stat[art_key(gx, gz)]
            tot = sum(s.values()); w = s['walkable']; b = s['blocked']
            if k == 'blocked' and w >= 2 and w / tot >= 0.5:
                h1.add((gx, gz)); out.append(dict(kind='H1_blocked_but_same_art_walkable', cls='probable', gx=gx, gz=gz, metatile=c['metatile'],
                    why=f"metatile {c['metatile']} is walkable in {w}/{tot} placements but blocked here"))
            elif k == 'walkable' and b >= 2 and b / tot >= 0.8:
                out.append(dict(kind='H2_walkable_but_same_art_blocked', cls='probable', gx=gx, gz=gz, metatile=c['metatile'],
                    why=f"metatile {c['metatile']} is blocked in {b}/{tot} placements but walkable here"))
    # H4 collinear runs
    for (gx, gz) in sorted(h1):
        for dx, dz in ((1, 0), (0, 1)):
            run = 1
            while (gx + dx * run, gz + dz * run) in h1: run += 1
            if run >= 3 and (gx - dx, gz - dz) not in h1:
                out.append(dict(kind='H4_invisible_straight_barrier', cls='probable', gx=gx, gz=gz, run=run, axis='x' if dx else 'z',
                    why=f'{run} collinear blocked cells whose art is walkable elsewhere'))
    # H5 islands
    walk = {(x, z) for z in range(m.gz0, m.gz1) for x in range(m.gx0, m.gx1) if m.kind(m.cell(x, z)) in ('walkable', 'event', 'elevation')}
    seen = set(); comps = []
    for s0 in sorted(walk):
        if s0 in seen: continue
        st = [s0]; seen.add(s0); comp = [s0]
        while st:
            x, z = st.pop()
            for dx, dz in NB4:
                n = (x + dx, z + dz)
                if n in walk and n not in seen: seen.add(n); st.append(n); comp.append(n)
        comps.append(comp)
    comps.sort(key=len, reverse=True)
    for comp in comps[1:]:
        if len(comp) <= 6:
            out.append(dict(kind='H5_isolated_walkable_island', cls='heuristic', gx=comp[0][0], gz=comp[0][1], cells=len(comp),
                why=f'{len(comp)}-cell walkable pocket not connected to the main walkable region (may be intentional / outside play area)'))
    return out

def _hist(tile):
    from collections import Counter
    return Counter(tile.getdata())
def _inter(a, b):
    n = sum(a.values()) or 1
    return sum(min(v, b.get(k, 0)) for k, v in a.items()) / n
def projected_origin(m, gx, gz):
    """Visual origin of an actor-space cell, using native centre height."""
    cell = m.cell(gx, gz)
    height = m.terrain.height(cell['shape_def'], 8, 8, m.lookup) // 65536
    return gx * 16, gz * 16 - height


def _tile(m, gx, gz):
    art = m.artwork()
    x, z = projected_origin(m, gx, gz)
    x -= m.x0; z -= m.z0
    return art.crop((x, z, x + 16, z + 16))

def looks_open(m, min_sim=0.7, min_walk_nbrs=2):
    """H6: a BLOCKED cell whose rendered 16x16 artwork is (histogram-)similar to an orthogonally adjacent WALKABLE cell
    and that has >=min_walk_nbrs walkable orthogonal neighbours: the artwork says open ground, collision says wall.
    Works for hand-painted unique metatiles where metatile-reuse statistics cannot help."""
    walk = lambda x, z: m.in_bounds(x, z) and m.kind(m.cell(x, z)) in ('walkable', 'event', 'elevation')
    out = []
    for gz in range(m.gz0, m.gz1):
        for gx in range(m.gx0, m.gx1):
            if m.kind(m.cell(gx, gz)) != 'blocked': continue
            nb = [(gx + dx, gz + dz) for dx, dz in NB4 if walk(gx + dx, gz + dz)]
            if len(nb) < min_walk_nbrs: continue
            h = _hist(_tile(m, gx, gz)); best = max(_inter(h, _hist(_tile(m, *n))) for n in nb)
            if best >= min_sim:
                out.append(dict(kind='H6_blocked_but_art_matches_open_neighbour', cls='probable' if best >= 0.85 else 'heuristic', gx=gx, gz=gz,
                                metatile=m.cell(gx, gz)['metatile'], similarity=round(best, 3), walkable_neighbours=len(nb),
                                why=f'blocked cell art matches an adjacent walkable cell ({best:.0%}); {len(nb)} walkable neighbours'))
    return out
