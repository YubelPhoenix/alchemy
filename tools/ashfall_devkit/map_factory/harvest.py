#!/usr/bin/env python3
"""Harvest buildings from native maps into Map Factory library lines.

    python3 harvest.py MAP [MAP...] [--tsv FILE] [--sheet PNG] [--prefix NAME]     exterior buildings
    python3 harvest.py rooms MAP [--tsv FILE] [--sheet PNG] [--prefix NAME]          furnished interior rooms

A building is found from its doorway: a trigger cell (behavior 1..239) with wall directly north of it. Its
footprint is the wall cells connected to that doorway (bounded to a 13 x 12 window round the door, so a cliff
behind a house does not swallow the street), plus the doorway row. Golden Sun draws raised ground height/16
cells north of its collision, so the screen rectangle is the footprint shifted north by the doorway's ground
height / 2 rows (that height is the prefab's base), then grown north while the row above still draws roof or
chimney on an upper layer. Every line is a candidate: look at --sheet before adding lines to a library.
"""
import argparse, json, sys  # noqa: E401
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab  # noqa: E402

MB_WALL = mapfab.MB_WALL


def ground_height(s, x, y):
    _, b, z = s.cell(0, x, y); row = s.d['shapes'][z]
    return row[1] if (row[0] & 15) in (0, 14, 15) and row[1] < 128 else None


def buildings(src):
    s = mapfab.Source.get(src); out = []; used = set()
    bg = []
    from collections import Counter
    for li in (1, 2):
        bg.append(Counter(s.cell(li, x, y)[0] & 4095 for y in range(s.H) for x in range(s.W)).most_common(1)[0][0])
    for y in range(1, s.H):
        for x in range(s.W):
            b = s.cell(0, x, y)[1]
            h = ground_height(s, x, y)
            if not (1 <= b <= 239) or h is None or (x, y) in used:
                continue

            def blocked(cx, cy):
                # A building is a raised block: wall cells, or ground standing higher than its doorway.
                if s.cell(0, cx, cy)[1] == MB_WALL:
                    return True
                g = ground_height(s, cx, cy)
                return g is None or g > h
            if not blocked(x, y - 1):
                continue
            win = (x - 6, y - 11, x + 6, y)                    # inclusive window round the doorway
            seen = {(x, y - 1)}; q = [(x, y - 1)]
            while q:
                cx, cy = q.pop()
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if win[0] <= nx <= win[2] and win[1] <= ny <= win[3] - 1 and 0 <= nx < s.W and 0 <= ny < s.H \
                            and (nx, ny) not in seen and s.cell(0, nx, ny)[1] == MB_WALL:
                        seen.add((nx, ny)); q.append((nx, ny))
            xs = [c[0] for c in seen]; ys = [c[1] for c in seen]
            gx0, gx1, gy0 = min(xs), max(xs), min(ys)
            # Walls outline a house only in part; its raised block (ground above the doorway's) fills the rest.
            # Widen by whole columns that are mostly raised, at most three each side.
            def col_raised(cx):
                return 0 <= cx < s.W and sum(blocked(cx, cy) for cy in range(gy0, y)) * 2 >= (y - gy0)
            for _ in range(3):
                if col_raised(gx0 - 1):
                    gx0 -= 1
            for _ in range(3):
                if col_raised(gx1 + 1):
                    gx1 += 1
            door_cells = [(xx, y) for xx in range(gx0, gx1 + 1) if 1 <= s.cell(0, xx, y)[1] <= 239]
            used |= set(door_cells)
            if h % 2:
                continue
            sy0, sy1 = gy0 - h // 2, y - h // 2
            if sy0 < 0:
                continue
            grown = 0
            while sy0 > 0 and grown < 2 and sy1 - sy0 < 13 and any((s.cell(li, xx, sy0 - 1)[0] & 4095) != bg[li - 1] and
                                                     not s.transparent(li, s.cell(li, xx, sy0 - 1)[0] & 4095)
                                                     for li in (1, 2) for xx in range(gx0, gx1 + 1)):
                sy0 -= 1; grown += 1
            w, hh = gx1 - gx0 + 1, sy1 - sy0 + 1
            if w < 2 or hh < 2 or w > 13:
                continue
            out.append(dict(source=src, rect=[gx0, sy0, w, hh], base=h, door=[x - gx0, y - h // 2 - sy0], trigger=b,
                            walls=len(seen)))
    return out


def size_tag(w, h):
    a = w * h
    return 'small' if a <= 24 else 'medium' if a <= 48 else 'large'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('maps', nargs='+'); ap.add_argument('--tsv'); ap.add_argument('--sheet'); ap.add_argument('--prefix', default='')
    a = ap.parse_args(argv)
    lines, found = [], []
    for src in a.maps:
        for i, f in enumerate(buildings(src)):
            name = f'{a.prefix or src.replace("map_", "m")}_bldg_{i:02d}'; x, y, w, h = f['rect']
            tags = ','.join(['building', 'house', size_tag(w, h), f'door={f["door"][0]}:{f["door"][1]}'])
            lines.append('\t'.join(['prefab', name, src, str(x), str(y), str(w), str(h), tags, '', str(f['base']),
                                    f'harvested: doorway trigger {f["trigger"]}, {f["walls"]} wall cells']))
            found.append(dict(name=name, **f))
    if a.tsv:
        s = mapfab.Source.get(a.maps[0]); from collections import Counter
        flat = Counter((s.cell(0, x, y)[0] & 4095) for y in range(s.H) for x in range(s.W)
                       if s.cell(0, x, y)[1] == 0 and ground_height(s, x, y) == 0).most_common(1)
        gx, gy = next((x, y) for y in range(s.H) for x in range(s.W) if flat and (s.cell(0, x, y)[0] & 4095) == flat[0][0])
        lines.insert(0, '\t'.join(['terrain', 'ground', a.maps[0], str(gx), str(gy), '1', '1', '', '', '', 'commonest flat floor']))
        Path(a.tsv).write_text('# Harvested building candidates (harvest.py). Review the sheet before use.\n'
                               '# kind\tname\tsource\tx\ty\tw\th\ttags\tmask\tbase\tnote\n' + '\n'.join(lines) + '\n')
        if a.sheet:
            lib = mapfab.Library(a.tsv, mixed=True)
            mapfab.prefab_sheet(lib, a.sheet, [f['name'] for f in found])
    print(json.dumps(dict(found=len(found), buildings=found), indent=1))




def rooms(src, min_cells=30):
    """Furnished rooms of an interior map: connected areas of anything but the map's void picture."""
    from collections import Counter
    s = mapfab.Source.get(src)
    void = Counter(s.cell(0, x, y)[0] & 4095 for y in range(s.H) for x in range(s.W)).most_common(1)[0][0]
    def solid(x, y):
        return (s.cell(0, x, y)[0] & 4095) != void or any(not s.transparent(li, s.cell(li, x, y)[0] & 4095) for li in (1, 2))
    seen = set(); out = []
    for y in range(s.H):
        for x in range(s.W):
            if (x, y) in seen or not solid(x, y):
                continue
            q = [(x, y)]; seen.add((x, y)); comp = []
            while q:
                cx, cy = q.pop(); comp.append((cx, cy))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (cx + dx, cy + dy)
                    if 0 <= n[0] < s.W and 0 <= n[1] < s.H and n not in seen and solid(*n):
                        seen.add(n); q.append(n)
            if len(comp) < min_cells:
                continue
            xs = [c[0] for c in comp]; ys = [c[1] for c in comp]
            r = [min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1]
            trig = sorted({(s.cell(0, cx, cy)[1], cx - r[0], cy - r[1]) for cx, cy in comp if 1 <= s.cell(0, cx, cy)[1] <= 239},
                          key=lambda t: -t[2])
            out.append(dict(source=src, rect=r, cells=len(comp), doors=[list(t) for t in trig],
                            void=[next((vx, vy) for vy in range(s.H) for vx in range(s.W) if (s.cell(0, vx, vy)[0] & 4095) == void)]))
    return out


def rooms_main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('map'); ap.add_argument('--tsv'); ap.add_argument('--sheet'); ap.add_argument('--prefix', default='')
    a = ap.parse_args(argv); found = rooms(a.map); lines = []
    if found:
        vx, vy = found[0]['void'][0]
        lines.append('\t'.join(['terrain', 'void', a.map, str(vx), str(vy), '1', '1', 'wall', '', '', 'void outside the rooms (impassable)']))
    names = []
    for i, f in enumerate(found):
        name = f'{a.prefix or a.map.replace("map_", "m")}_room_{i:02d}'; names.append(name); x, y, w, h = f['rect']
        lines.append('\t'.join(['prefab', name, a.map, str(x), str(y), str(w), str(h), 'room,interior', 'void', '0',
                                f'harvested room; doorway triggers {[d[0] for d in f["doors"]]}']))
    if a.tsv:
        Path(a.tsv).write_text('# Harvested room candidates (harvest.py rooms). Review the sheet before use.\n' + '\n'.join(lines) + '\n')
        if a.sheet and names:
            mapfab.prefab_sheet(mapfab.Library(a.tsv), a.sheet, names)
    print(json.dumps(dict(found=len(found), rooms=found), indent=1))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'rooms':
        rooms_main(sys.argv[2:])
    else:
        main()


def textures(src, w=4, h=2, n=8, kind='ground'):
    """Quiet patches of open ground (flat, walkable, nothing drawn above) to sample as a texture: the lowest colour
    variance first, never overlapping, so a texture mixes many hand-painted patches instead of repeating one."""
    s = mapfab.Source.get(src); im, _, _ = mapfab.project().render_detailed(s.row); im = im.convert('RGB')

    def ok(x, y):
        p, b, z = s.cell(0, x, y); r = s.d['shapes'][z]
        return b == 0 and (r[0] & 15) in (0, 14, 15) and r[1] < 128 and all(s.transparent(li, s.cell(li, x, y)[0] & 4095) for li in (1, 2))
    cands = []
    for y in range(s.H - h + 1):
        for x in range(s.W - w + 1):
            if all(ok(x + i, y + j) for i in range(w) for j in range(h)):
                px = [im.getpixel((x * 16 + i, y * 16 + j)) for i in range(0, w * 16, 3) for j in range(0, h * 16, 3)]
                mean = [sum(p[k] for p in px) / len(px) for k in range(3)]
                var = sum(sum((p[k] - mean[k]) ** 2 for k in range(3)) for p in px) / len(px)
                cands.append((var, x, y, mean))
    if kind == 'ground':                       # vegetation-coloured ground, not paving, sand or water
        cands = [c for c in cands if c[3][1] >= c[3][0] - 5 and c[3][1] > c[3][2] + 40]
    cands.sort(); out = []
    ref = cands[0][3] if cands else None
    for var, x, y, mean in cands:
        if sum(abs(mean[k] - ref[k]) for k in range(3)) > 90:        # another kind of ground (paving, water)
            continue
        if all(x + w <= a or a + w <= x or y + h <= b or b + h <= y for _, a, b in out):
            out.append((var, x, y))
        if len(out) >= n:
            break
    return [dict(source=src, rect=[x, y, w, h], variance=round(v)) for v, x, y in out]
