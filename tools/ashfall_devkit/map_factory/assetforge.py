#!/usr/bin/env python3
"""Assetforge: furnish built rooms with native props (pillars, crates, statues, rock falls) taken from the
game's own maps of the same tileset, placed so they never cut a route.

    python3 assetforge.py harvest MAP [MAP...] [--sheet PNG]      list the props found in native maps
    python3 assetforge.py demo STYLE --png OUT [--seed N] [--count N]
                                                                  a Dunforge floor in a hall-brush style, furnished

A prop is found, not hand-listed: an island of blocked cells inside a native room, that is, cells the party
cannot walk (by the game's movement model, hallbrush.cell_class) that do not join the room's wall band (no cell
touches the outside), with walkable floor round them. Golden Sun draws a tall object's top over the floor north
of it on an upper layer; those cells come with the prop as overhead cells and stay walkable.

Placement (furnish) keeps every rule the hall brush keeps, and one more: a prop stands on open floor with a ring
of floor round it (never against a wall, never in a one-cell corridor), and the floor left over must still be
one connected region, so every route the plan makes still exists. Reserved cells (doors, exits, set-pieces,
triggers) are never covered.

Curation: what the island rule finds is a CANDIDATE list, as harvest.py's buildings are. In Altin and Mercury it
also finds blocked rail pieces, wall stubs and water ornaments. Look at --sheet, then copy the real props into
the style's library (prefabs/<style>.tsv) as `prefab` lines tagged `prop`; furnish places only those
(library_props) unless a caller passes candidates on purpose.

Slice 1 (Dec 8): islands only. Wall-mounted props (torches, banners, shelves against a north wall), walk-over
decorations (floor cracks, rubble decals) and chests are the next steps; see docs/forges-handoff.md.
"""
import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mapfab  # noqa: E402
import hallbrush as hb  # noqa: E402

MAX_W, MAX_H = 4, 4        # a prop no wider or taller than this (bigger islands are architecture: pits, daises)
MIN_CELLS = 1
OVERHEAD = 2               # rows above a prop checked for its top drawn over the floor


def _islands(src):
    cls = {(x, y): hb.cell_class(src, x, y) for y in range(src.H) for x in range(src.W)}
    look = hb.looks(src)
    skip = {(x, y) for fx, fy, fw, fh in hb.SKIP.get(src.ref, ()) for x in range(fx, fx + fw) for y in range(fy, fy + fh)}
    seen, out = set(), []
    for c0, k in cls.items():
        if k != hb.WALL or c0 in seen:
            continue
        comp, todo = {c0}, [c0]
        while todo:
            x, y = todo.pop()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n not in comp and cls.get(n) == hb.WALL:
                    comp.add(n); todo.append(n)
        seen |= comp
        xs = [x for x, _ in comp]; ys = [y for _, y in comp]
        w, h = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
        if w > MAX_W or h > MAX_H or len(comp) < MIN_CELLS:
            continue
        ring = {(x + dx, y + dy) for x, y in comp for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - comp
        if any(cls.get(n, hb.VOID) != hb.FLOOR for n in ring):
            continue                          # touches the wall band, the outside or water: architecture
        if comp & skip or any(look[c] == 'feature' for c in comp):
            continue                          # set-pieces (switches, puzzle stones) are never props
        out.append(comp)
    return out


def _overhead(src, comp):
    """Floor cells north of the prop whose upper layers draw something (the prop's top)."""
    cols = {x for x, _ in comp}
    top = min(y for _, y in comp)
    over = set()
    for y in range(top - 1, top - 1 - OVERHEAD, -1):
        row = {(x, y) for x in cols if 0 <= y and any(not src.transparent(li, src.cell(li, x, y)[0] & 4095) for li in (1, 2))}
        if not row:
            break
        over |= row
    return over


def harvest(refs):
    """Props found in native maps: [{'source', 'cells': [(dx, dy)], 'overhead': [(dx, dy)], 'w', 'h', 'origin'}],
    one per distinct look (same pictures on every layer), most common first."""
    found = Counter()
    first = {}
    for ref in refs:
        src = mapfab.Source.get(ref)
        for comp in _islands(src):
            over = _overhead(src, comp)
            x0 = min(x for x, _ in comp | over); y0 = min(y for _, y in comp | over)
            sig = tuple(sorted((x - x0, y - y0, tuple(src.cell(li, x, y)[0] & 4095 for li in range(3)), (x, y) in comp)
                               for x, y in comp | over))
            found[sig] += 1
            if sig not in first:
                first[sig] = dict(source=ref, origin=(x0, y0),
                                  cells=sorted((x - x0, y - y0) for x, y in comp),
                                  overhead=sorted((x - x0, y - y0) for x, y in over),
                                  w=max(x for x, _ in comp | over) - x0 + 1, h=max(y for _, y in comp | over) - y0 + 1)
    return [dict(first[s], uses=n) for s, n in found.most_common()]


def tsv_lines(props, prefix='prop'):
    """Candidate library lines (kind prefab, tag prop) for a person to review against the contact sheet."""
    out = []
    for i, pr in enumerate(props):
        x, y = pr['origin']
        out.append('\t'.join(['prefab', f'{prefix}_{i:02d}', pr['source'], str(x), str(y), str(pr['w']), str(pr['h']),
                               'prop', '', '0', f'candidate, {pr["uses"]} native uses']))
    return out


def library_props(name):
    """Props from a library's prefab lines tagged `prop`: the rectangle's cells the party cannot walk are the
    prop, the walkable ones that draw on an upper layer are its overhead top."""
    lib = mapfab.Library(name)
    out = []
    for nm in lib.with_tag(['prop']):
        e = lib.prefabs[nm]
        src = mapfab.Source.get(e['source'])
        x0, y0, w, h = e['rect']
        blocked, over = [], []
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if not hb.walkable(src, x, y):
                    blocked.append((x - x0, y - y0))
                elif any(not src.transparent(li, src.cell(li, x, y)[0] & 4095) for li in (1, 2)):
                    over.append((x - x0, y - y0))
        out.append(dict(name=nm, source=e['source'], origin=(x0, y0), cells=blocked, overhead=over, w=w, h=h, uses=1))
    return out


def _connected(cells):
    cells = set(cells)
    if not cells:
        return True
    start = next(iter(cells)); seen = {start}; todo = [start]
    while todo:
        x, y = todo.pop()
        for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if n in cells and n not in seen:
                seen.add(n); todo.append(n)
    return len(seen) == len(cells)


def sites(prop, mask, reserved=(), taken=()):
    """Top-left cells where a prop fits: its blocked cells and their ring on open floor, its overhead cells on
    floor, none of them reserved or already furnished."""
    mask = set(mask); bad = set(reserved) | set(taken)
    blocked = prop['cells']; over = prop['overhead']
    ring = {(x + dx, y + dy) for x, y in blocked for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    xs = [x for x, _ in mask]; ys = [y for _, y in mask]
    out = []
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            need = {(x + a, y + b) for a, b in ring} | {(x + a, y + b) for a, b in over}
            if need <= mask and not (need & bad):
                out.append((x, y))
    return out


def furnish(b, props, mask, origin=(0, 0), count=6, seed=0, reserved=(), owner=None):
    """Place up to `count` props on a built hall. `mask` is the hall's floor (section coordinates); returns
    (placements, new floor mask). The new mask is the old one less the props' blocked cells; it is still one
    connected region (checked before each placement)."""
    rng = random.Random(seed)
    floor = set(mask)
    taken, placed = set(), []
    pool = [p for p in props if p['cells']]
    if not pool:
        return placed, floor
    weights = [p.get('uses', 1) for p in pool]
    for _ in range(count * 20):
        if len(placed) >= count:
            break
        prop = rng.choices(pool, weights)[0]
        opts = sites(prop, floor, reserved, taken)
        rng.shuffle(opts)
        for (x, y) in opts[:40]:
            blocked = {(x + a, y + c) for a, c in prop['cells']}
            if not _connected(floor - blocked):
                continue
            _stamp(b, prop, origin, x, y, owner)
            floor -= blocked
            taken |= {(x + a + dx, y + c + dy) for a, c in prop['cells'] for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2)}
            taken |= {(x + a, y + c) for a, c in prop['overhead']}
            placed.append(dict(source=prop['source'], origin=prop['origin'], at=(x, y), w=prop['w'], h=prop['h']))
            break
    return placed, floor


def _stamp(b, prop, origin, x, y, owner):
    src = mapfab.Source.get(prop['source'])
    ox, oy = prop['origin']
    X0, Y0 = origin
    for a, c in prop['cells']:
        X, Y = X0 + x + a, Y0 + y + c
        k = Y * b.m.W + X
        for li in range(3):
            sc = src.cell(li, ox + a, oy + c)
            b.m.layers[li][k] = b.fill[li] if li and src.transparent(li, sc[0] & 4095) else b.tables.adopt(src, sc, li)
        w0 = b.m.layers[0][k][0]
        b.m.layers[0][k] = (w0, mapfab.MB_WALL, b.m.layers[0][k][2])
        b.m.solid[k] = True
        if owner:
            b.m.owner[k] = owner
    for a, c in prop['overhead']:
        X, Y = X0 + x + a, Y0 + y + c
        k = Y * b.m.W + X
        for li in (1, 2):
            sc = src.cell(li, ox + a, oy + c)
            if not src.transparent(li, sc[0] & 4095):
                b.m.layers[li][k] = b.tables.adopt(src, sc, li)


# --------------------------------------------------------------------------- checks and demo

def furnished_hall(style, seed=0, size=(48, 40), rooms=5, count=6, props=None):
    """A Dunforge floor in a hall-brush style, then furnished: returns (builder, placements, report). The report
    holds the hall brush's own checks after furnishing: no leak off the floor, every floor cell reached."""
    st = hb.STYLES[style]
    spec = dict(id=f'asset_{style}_{seed}', label='AssetDemo', library=st['library'], tileset=st['tileset'],
                size=list(size), seed=seed, sections=[dict(name='floor', ops=[dict(
                    op='hall', maps=st['maps'], plan=dict(rooms=rooms, loops=1, seed=seed))])])
    b = mapfab.Builder(spec); b.build()
    mask = {tuple(c) for c in b.hall['floor']['mask']}
    if props is None:
        props = library_props(st['library']) or harvest(st['maps'])
    placed, floor = furnish(b, props, mask, count=count, seed=seed, owner=('floor', 0, 'assetforge'))
    b.hall['floor']['mask'] = sorted(floor)
    off, unreached = hb.contained(b, 'floor')
    rep = dict(style=style, seed=seed, props_known=len(props), placed=len(placed), off_floor=len(off),
               unreached=len(unreached), ok=not off and not unreached)
    return b, placed, rep


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('harvest'); a.add_argument('maps', nargs='+'); a.add_argument('--sheet'); a.add_argument('--tsv')
    a = sub.add_parser('demo'); a.add_argument('style', choices=list(hb.STYLES)); a.add_argument('--png', required=True)
    a.add_argument('--seed', type=int, default=0); a.add_argument('--count', type=int, default=6)
    args = p.parse_args(argv)
    if args.cmd == 'harvest':
        props = harvest(args.maps)
        print(json.dumps([{k: v for k, v in pr.items() if k not in ('cells', 'overhead')} for pr in props], indent=1))
        if args.sheet:
            _sheet(props, args.sheet)
        if args.tsv:
            Path(args.tsv).write_text('\n'.join(tsv_lines(props)) + '\n')
    elif args.cmd == 'demo':
        b, placed, rep = furnished_hall(args.style, args.seed, count=args.count)
        mapfab.render(b, path=args.png, scale=1)
        print(json.dumps(dict(rep, placements=placed), indent=1))


def _sheet(props, out):
    from PIL import Image
    tiles = []
    for pr in props:
        src = mapfab.Source.get(pr['source'])
        im, _ = mapfab.project().render(src.row)
        x, y = pr['origin']
        tiles.append(im.crop(((x - 1) * 16, (y - 1) * 16, (x + pr['w'] + 1) * 16, (y + pr['h'] + 1) * 16)))
    if not tiles:
        return
    W = sum(t.width + 8 for t in tiles); H = max(t.height for t in tiles)
    sheet = Image.new('RGB', (W, H), (40, 40, 40)); x = 0
    for t in tiles:
        sheet.paste(t, (x, 0)); x += t.width + 8
    sheet.save(out)


if __name__ == '__main__':
    sys.exit(main())
