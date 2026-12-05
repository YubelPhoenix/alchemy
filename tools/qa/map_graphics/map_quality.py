#!/usr/bin/env python3
"""Map quality report: what static analysis can find, and what it cannot.

    python3 map_quality.py ROOT [--maps alderwatch/exterior ...] [--out DIR] [--strict]

Built on viewer.Project (the same loader the map viewer and graphics guard
use); reads source only, never writes it. For each map it reports:

ERRORS (definite defects, exit 1 with --strict)
  animation-blank-source    a tileset animation copies only blank tiles, so
                            the animated area goes empty (wrong resource)
  animation-sheet-missing   the map's animation sheet label does not resolve
  invalid-cell-reference    a grid cell names a metatile or shape past its table
CANDIDATES (ranked heuristics for a person to review; never errors)
  static-animated-tile      a tile that other maps animate (water, falls,
                            torches) is drawn here with no animation over it
  broken-object             a metatile that, across every map using the same
                            art, is followed by one particular neighbour at
                            least 95% of the time (a canopy over its trunk, a
                            roof over its wall) is missing that neighbour here:
                            split trees, cut buildings, missing borders
For every map with candidates it writes a review sheet PNG of each candidate
in context and a checklist of what only a person can judge (architecture,
environmental and hydraulic logic, atmosphere, the player's objective).
Collision, reachability, doors and NPC routes are the collision toolkit's
(tools/qa/collision: audit, reach, doorways, npc_inventory); mechanism
states are mechanism_states.py.
"""
import argparse, hashlib, json, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import viewer  # noqa: E402

BLANK = hashlib.sha1(bytes(64)).hexdigest()[:12]
MIN_SEEN, MIN_SHARE = 10, 0.95
MANUAL = [
    'Architecture: buildings complete (roof, walls, base, door frame), walls closed, believable layout and scale',
    'Vegetation: every tree has canopy and trunk; edges and borders finish cleanly',
    'Water: every water surface, fall and outlet animates and has a source and a receiving basin that make physical sense',
    'Settlement life: spaces have purpose (homes, work, gathering); no barren filler',
    'Doors: residential doors either lead somewhere or are visibly and intentionally sealed',
    'Collision: barriers follow visible obstacles; no arbitrary invisible walls',
    "Objective: on arrival the player can tell why they are here and where to go next",
    'Mechanisms: every state (see mechanism_states.py) looks finished, not only the default',
]


def tile_hash(art, absolute, entry):
    return hashlib.sha1(bytes(viewer.tile_pixels(art, absolute, entry & ~0xc00))).hexdigest()[:12]


def layer_cells(d):
    """(layer, x, y, cell index) for every metatile a visible layer draws."""
    hd = d['header']; w = hd[2] - hd[0]; h = hd[3] - hd[1]
    for li in range(3):
        if hd[4 + li] == 0:
            continue
        ox, oy = d['layers'][li][:2]
        sx, sy = (ox + hd[0]) // 2, (oy + hd[1]) // 2
        for y in range((h + 1) // 2 + 1):
            for x in range((w + 1) // 2 + 1):
                yield li, x, y, ((sy + y) % 128) * 128 + (sx + x) % 128


def metatile_key(d, li, n):
    base = d['header'][7 + li]
    out = []
    for e in d['mt'][n]:
        a = base * 512 + (e & 1023)
        out.append((tile_hash(d['art'], a, e) if 1 <= a // 512 <= 3 else f'mem{a}', e & 0xc00))
    return tuple(out)


def analyse(project, rows):
    maps, animated = {}, defaultdict(set)
    for i in rows:
        try:
            d = project.load(i)
        except (ValueError, OSError, KeyError) as e:
            maps[i] = dict(error=str(e)); continue
        dest = set(d['animationInventory']['destinationTiles']) if d['animationInventory'] else set()
        sheets = tuple(project.rows[i][2:5])
        for t in dest:
            if 1 <= (512 + t) // 512 <= 3 and tile_hash(d['art'], 512 + t, 0) != BLANK:
                animated[sheets, 512 + t].add(i)
        maps[i] = dict(d=d, dest=dest, sheets=sheets)
    below, right, above, left = (defaultdict(Counter) for _ in range(4))
    for i, m in maps.items():
        if 'd' not in m:
            continue
        d = m['d']; grid = {}; keys = {}
        for li, x, y, c in layer_cells(d):
            key = (li, d['cells'][c][0] & 4095)
            if key not in keys:
                keys[key] = metatile_key(d, *key)
            grid[li, x, y] = keys[key]
        m['grid'] = grid
        for (li, x, y), k in grid.items():
            if (li, x, y + 1) in grid:
                below[k][grid[li, x, y + 1]] += 1; above[grid[li, x, y + 1]][k] += 1
            if (li, x + 1, y) in grid:
                right[k][grid[li, x + 1, y]] += 1; left[grid[li, x + 1, y]][k] += 1
    return maps, animated, (below, above), (right, left)


def rule(counter):
    total = sum(counter.values())
    if total < MIN_SEEN:
        return None
    k, n = counter.most_common(1)[0]
    return k if n / total >= MIN_SHARE else None


def check(i, m, animated, below, right):
    d = m['d']; errors, cands = [], []
    for issue in d['issues']:
        if 'Animation sheet label unresolved' in issue:
            errors.append(dict(code='animation-sheet-missing', message=issue))
    if not all((p & 4095) < len(d['mt']) and z < len(d['shapes']) for p, b, z in d['cells']):
        errors.append(dict(code='invalid-cell-reference', message='grid cell past the metatile or shape table'))
    inv = d['animationInventory']
    if inv and inv['frameCommands'] and inv['sourceTiles']:
        src = [t for t in inv['sourceTiles'] if t < 1536 and 1 <= (512 + t) // 512 <= 3]
        if src and all(tile_hash(d['art'], 512 + t, 0) == BLANK for t in src) and len(src) == len(inv['sourceTiles']):
            errors.append(dict(code='animation-blank-source', message=f'{len(src)} animation source tiles are all blank'))
    seen = set()
    for li, x, y, c in layer_cells(d):
        base = d['header'][7 + li]
        for e in d['mt'][d['cells'][c][0] & 4095]:
            a = base * 512 + (e & 1023)
            if not 1 <= a // 512 <= 3 or a - 512 in m['dest']:
                continue
            others = animated.get((m['sheets'], a), set()) - {i}
            if others and (x, y) not in seen:
                seen.add((x, y))
                cands.append(dict(code='static-animated-tile', layer=li, cell=[x, y],
                                  message=f'tile animated in {len(others)} other map(s) with the same tileset is static here'))
    # Compute each neighbour rule once per map rather than once per cell.
    directions = []
    for nb, (dx, dy), (table, back) in (('below', (0, 1), below), ('right', (1, 0), right)):
        cached = {}
        for k in set(m['grid'].values()):
            want = rule(table[k]); total = sum(table[k].values())
            if want is not None and rule(back[want]) == k and want != k:
                cached[k] = (want, total)
        directions.append((nb, dx, dy, cached))
    for (li, x, y), k in m['grid'].items():
        for nb, dx, dy, cached in directions:
            if k not in cached:
                continue
            want, total = cached[k]
            got = m['grid'].get((li, x + dx, y + dy))
            if got is not None and got != want:
                cands.append(dict(code='broken-object', layer=li, cell=[x, y],
                                  message=f'expected its usual {nb} neighbour ({total} occurrences elsewhere)'))
    return errors, cands


def review_sheet(project, i, cands, path, limit=48):
    from PIL import Image, ImageDraw
    im, _ = project.render(i)
    crops = []
    for c in cands[:limit]:
        x, y = c['cell'][0] * 16, c['cell'][1] * 16
        box = (max(0, x - 40), max(0, y - 40), min(im.width, x + 56), min(im.height, y + 56))
        crop = im.crop(box).convert('RGB'); dr = ImageDraw.Draw(crop)
        dr.rectangle((x - box[0], y - box[1], x - box[0] + 15, y - box[1] + 15), outline=(255, 0, 40))
        crops.append((crop.resize((crop.width * 2, crop.height * 2)), f"{c['code']} {c['cell']}"))
    if not crops:
        return
    cols = 6; cw, ch = 192, 206
    sheet = Image.new('RGB', (cols * cw, ((len(crops) + cols - 1) // cols) * ch), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    for n, (c, label) in enumerate(crops):
        X, Y = (n % cols) * cw, (n // cols) * ch
        sheet.paste(c, (X, Y + 14)); d.text((X + 2, Y + 1), label, fill=(255, 230, 0))
    sheet.save(path, optimize=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root', type=Path); ap.add_argument('--maps', nargs='*', default=None,
                                                         help='map folders under games/tbs/src/map to report (all learn)')
    ap.add_argument('--out', type=Path); ap.add_argument('--strict', action='store_true')
    ap.add_argument('--no-sheets', action='store_true', help='write full numerical report without expensive review images')
    ap.add_argument('--custom-sheets', action='store_true', help='write review images only for authored map folders')
    a = ap.parse_args()
    project = viewer.Project(a.root)
    rows = [i for i in range(len(project.rows)) if i != 1]
    maps, animated, below, right = analyse(project, rows)
    print(f'Loaded and learned from {len(maps)} map rows', flush=True)
    label_of = {i: project.rows[i][0] for i in rows}
    folder = {i: Path(project.headers[label_of[i]][0]).parent.name if label_of[i] in project.headers else None for i in rows}
    want = None if a.maps is None else {m.split('/')[-1] for m in a.maps}
    report, total_err = [], 0
    for i in rows:
        m = maps[i]
        if want is not None and folder[i] not in want and label_of[i] not in want:
            continue
        if 'error' in m:
            report.append(dict(map=folder[i], label=label_of[i], unloadable=m['error'])); total_err += 1; continue
        errors, cands = check(i, m, animated, below, right)
        if i % 25 == 0: print(f'Checked row {i}/{len(project.rows)-1}', flush=True)
        total_err += len(errors)
        entry = dict(map=folder[i], label=label_of[i], errors=errors, candidates=len(cands),
                     by_kind=dict(Counter(c['code'] for c in cands)), first_candidates=cands[:20],
                     manual_review=MANUAL)
        if a.out and cands and not a.no_sheets and (not a.custom_sheets or (folder[i] or '').startswith(('map_editor_', 'map_alderwatch'))):
            a.out.mkdir(parents=True, exist_ok=True)
            review_sheet(project, i, cands, a.out / f'{folder[i] or label_of[i]}-{i}-review.png')
            entry['review_sheet'] = f'{folder[i] or label_of[i]}-{i}-review.png'
        report.append(entry)
    out = dict(maps=len(report), errors=total_err,
               note='Candidates are ranked heuristics for review; only errors are definite. Visual, architectural, '
                    'environmental and objective quality need a person (manual_review).', report=report)
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
        (a.out / 'map-quality.json').write_text(json.dumps(out, indent=1) + '\n')
    for e in report:
        if e.get('unloadable'):
            print(f"SKIP  {e['label']}: {e['unloadable']}")
        else:
            for x in e['errors']:
                print(f"ERROR {e['map']} ({e['label']}): {x['code']}: {x['message']}")
            if e['candidates']:
                print(f"REVIEW {e['map']} ({e['label']}): {e['by_kind']}")
    print(f"-- {len(report)} maps, {total_err} errors (including unloadable maps); candidates need review, not automatic failure")
    return 1 if a.strict and total_err else 0


if __name__ == '__main__':
    sys.exit(main())
