#!/usr/bin/env python3
"""Where would a person vanish? Every walkable cell of every map, with the game's own layer priorities.

    hidden.py [--map LABEL ...] [--ashfall] [--step] [--json OUT] [--sheet OUT.png]

A person is drawn at the priority of the cell underfoot (bits 14-15); a background of lower number covers them. That is right
under a tree or behind a roof, where the art stands on something solid further down the screen. It is wrong in two cases:
  step   the art over the feet stands on nothing: a tread, a deck, a rug (Nythera's stairs, December 15 2026)
  wall   the head is covered by the wall BEHIND the person, whose feet are clear (the same map's house fronts)
    hidden.py --fix-layers LABEL ...    both upper layers one step back (header 3,x,y -> 3,2,2): the picture cannot change, and nothing covers a
                                        person any more. For rooms where nothing is meant to (walls, drains, rugs). Refused if the picture moves.
    hidden.py --fix-cells LABEL ...     only the "wall" cells take priority 1; a neighbour that says "keep" (0) says 2 instead. For maps whose
                                        tables, shelves and roofs must go on covering people.
STATIC: sprites, scripts that change priority and animated tiles are not seen. A finding is a place to look, not a verdict.
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / 'tools/qa/map_graphics'), str(ROOT / 'tools/qa/collision')]
import viewer  # noqa: E402


class Art:
    """Opaque pixels of each layer, one 16-bit row mask per metatile row."""
    def __init__(self, d): self.d, self.memo = d, {}

    def rows(self, li, gx, gy):
        d = self.d
        if not (0 <= gx < 128 and 0 <= gy < 128): return (0,) * 16
        n = d['cells'][gy * 128 + gx][0] & 4095; base = d['header'][7 + li] * 512
        if (base, n) not in self.memo:
            out = [0] * 16
            for q, e in enumerate(d['mt'][n] if n < len(d['mt']) else ()):
                a = base + (e & 1023)
                if not 512 <= a < 2048: continue
                try: px = viewer.tile_pixels(d['art'], a, e)
                except (IndexError, KeyError, ValueError): continue
                for i, v in enumerate(px):
                    if v: out[q // 2 * 8 + i // 8] |= 1 << (q % 2 * 8 + i % 8)
            self.memo[(base, n)] = tuple(out)
        return self.memo[(base, n)]


BODY = sum(1 << x for x in range(3, 13))          # the ten columns a standing person really fills


def scan(d):
    """[(kind, cell x, ground row, drawn row, share hidden)] for one loaded map."""
    hd = d['header']; x0, y0, x1, y1 = (v // 2 for v in hd[:4]); art = Art(d); shapes = d['shapes']; out = []; pr = hd[4:7]
    off = [(d['layers'][li][0] // 2, d['layers'][li][1] // 2) for li in range(3)]
    cell = lambda x, y: d['cells'][y * 128 + x] if 0 <= x < 128 and 0 <= y < 128 else (0, 255, 0)
    def height(c): s = shapes[c[2]] if c[2] < len(shapes) else (0, 0, 0, 0); h = s[1]; return (h - 256 if h > 127 else h)
    drawn_solid = set()                              # screen cells under which something solid stands
    for y in range(y0, min(y1 + 12, 128)):
        for x in range(x0, x1):
            c = cell(x, y)
            if c[1] == 255: drawn_solid.add((x, y - height(c) // 2)); drawn_solid.add((x, y))
    def cover(x, sy, p):
        r = [0] * 16
        for li in range(3):
            if pr[li] and pr[li] < p:
                for i, v in enumerate(art.rows(li, x + off[li][0], sy + off[li][1])): r[i] |= v & BODY
        return r
    for y in range(y0, min(y1 + 12, 128)):
        for x in range(x0, x1):
            c = cell(x, y)
            if c[1] == 255: continue
            p = c[0] >> 14 or 2; sy = y - height(c) // 2
            if not y0 <= sy < y1: continue
            here, above = cover(x, sy, p), cover(x, sy - 1, p); share = lambda rows: sum(bin(v).count('1') for v in rows) / (10 * len(rows))
            feet, head = share(here[2:11]), share(above[4:])
            if feet >= .5:
                k = sy
                while k < y1 and any(cover(x, k, p)) and (x, k) not in drawn_solid: k += 1
                if not any((x + a, k) in drawn_solid for a in (-1, 0, 1)): out.append(('step', x, y, sy, round(feet, 2)))
            elif head >= .6 and feet <= .1 and (x, sy - 1) in drawn_solid: out.append(('wall', x, y, sy, round(head, 2)))
    return out


def folder(name):
    for p in sorted((ROOT / 'games/tbs/src/map').glob('*/map.s')):
        s = p.read_text()
        if re.search(rf'^{name}:', s, re.M): return p.parent, s
    raise SystemExit(f'{name}: no map folder')


def fix_layers(P, name, row):
    d = P.load(row); e = dict(d, header=list(d['header'])); e['header'][4:7] = [d['header'][4], 2, 2]
    if d['header'][4] != 3 or P.render_detailed(row, scene_data=d)[0].tobytes() != P.render_detailed(row, scene_data=e)[0].tobytes(): raise SystemExit(f'{name}: the picture would change')
    where, s = folder(name); old = r'(map_header \d+, \d+, \d+, \d+, 3, )%d, %d,' % tuple(d['header'][5:7])
    if len(re.findall(old, s)) != 1: raise SystemExit(f'{name}: no single header line')
    (where / 'map.s').write_text(re.sub(old, r'\g<1>2, 2,', s)); return f'{name}: layers {d["header"][4:7]} -> [3, 2, 2]'


def fix_cells(P, name, row):
    d = P.load(row); bad = {(x, y) for k, x, y, *_ in scan(d) if k == 'wall'}; where, _ = folder(name); p = where / 'map.txt'; lines = p.read_text().split('\n'); first = 1; n = 0
    if 'at:0,0' not in lines[0]: raise SystemExit(f'{name}: the grid does not start at 0,0')
    for y in range(128):
        if first + y >= len(lines) or ':' not in lines[first + y]: continue
        c = lines[first + y].split()
        for x in range(len(c)):
            w = c[x].split(':'); v = int(w[0], 16); want = 1 if (x, y) in bad else 2 if v >> 14 == 0 and any((x + a, y + b) in bad for a in (-1, 0, 1) for b in (-1, 0, 1)) else None
            if want and v >> 14 != want: w[0] = '%x' % (v & 0x3fff | want << 14); c[x] = ':'.join(w); n += 1
        lines[first + y] = ' '.join(c)
    p.write_text('\n'.join(lines)); return f'{name}: {len(bad)} covered cells, {n} words changed'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--map', nargs='*'); ap.add_argument('--ashfall', action='store_true', help="only maps the original game does not have"); ap.add_argument('--json', type=Path); ap.add_argument('--step', action='store_true', help='also list art over the feet (noisy: the original game has thousands, mostly unreachable)'); ap.add_argument('--sheet', type=Path); ap.add_argument('--fix-layers', nargs='+'); ap.add_argument('--fix-cells', nargs='+')
    a = ap.parse_args(argv); P = viewer.Project(ROOT); rep, errors = {}, {}; seen = set()
    for names, f in ((a.fix_layers, fix_layers), (a.fix_cells, fix_cells)):
        for n in names or (): print(f(P, n, next(i for i, r in enumerate(P.rows) if r[0] == n)))
    if a.fix_layers or a.fix_cells: return 0
    for i, r in enumerate(P.rows):
        name = r[0]
        if name in seen or (a.map and name not in a.map) or (a.ashfall and name.startswith('Field_Map') and name[9:].isdigit()): continue
        seen.add(name)
        try: d = P.load(i); rep[name] = dict(row=i, findings=[q for q in scan(d) if a.step or q[0] == 'wall'])
        except Exception as e: errors[name] = f'{type(e).__name__}: {e}'[:120]
    for n, v in sorted(rep.items(), key=lambda t: -len(t[1]['findings'])):
        f = v['findings']
        if f: print(f"{n:44} step {sum(q[0] == 'step' for q in f):3} wall {sum(q[0] == 'wall' for q in f):3}  " + ' '.join(f'{k[0]}({x},{s})' for k, x, y, s, _ in f[:7]))
    print(f'{len(rep)} maps read, {sum(bool(v["findings"]) for v in rep.values())} with findings, {len(errors)} unreadable'); [print('  unreadable', k, e) for k, e in errors.items()]
    if a.json: a.json.write_text(json.dumps(dict(maps=rep, unreadable=errors), indent=1))
    if a.sheet:
        from PIL import Image, ImageDraw
        pick = [(n, v['row'], f) for n, v in rep.items() for kind in ('step', 'wall') for f in [q for q in v['findings'] if q[0] == kind][:2]][:80]
        o = Image.new('RGB', (10 * 150, (len(pick) + 9) // 10 * 164 or 1), (24, 24, 30)); g = ImageDraw.Draw(o); cache = {}
        for k, (n, row, (kind, x, y, sy, s)) in enumerate(pick):
            if n not in cache: cache[n] = P.render(row)[0].convert('RGB'); cache[n + '/o'] = P.load(row)['header'][:2]
            ox, oy = cache[n + '/o']; X, Y = k % 10 * 150, k // 10 * 164; cx, cy = x * 16 - ox * 8, sy * 16 - oy * 8
            o.paste(cache[n].crop((cx - 28, cy - 36, cx + 44, cy + 36)).resize((144, 144), 0), (X, Y + 16)); g.rectangle((X + 56, Y + 88, X + 88, Y + 120), outline=(255, 70, 70)); g.text((X, Y + 2), f"{n.replace('Field_', '')[:17]} {kind}", fill=(255, 255, 0))
        o.save(a.sheet)
    return 0


if __name__ == '__main__': raise SystemExit(main())
