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
import copy
import hashlib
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


def _islands(src, against_wall=True):
    """Blocked objects inside rooms: components of blocked cells with floor south, east and west of them, and
    floor or (against_wall) the wall band north of them. With against_wall the component is grown only through
    cells that do not belong to the wall band itself: the object's own blocked cells, which look like a set-piece
    (hallbrush.looks 'feature': crates, barrels, red stones) or sit with floor on both sides."""
    cls = {(x, y): hb.cell_class(src, x, y) for y in range(src.H) for x in range(src.W)}
    look = hb.looks(src)
    skip = {(x, y) for fx, fy, fw, fh in hb.SKIP.get(src.ref, ()) for x in range(fx, fx + fw) for y in range(fy, fy + fh)}
    floor = lambda c: cls.get(c) == hb.FLOOR  # noqa: E731

    def objectish(c):
        x, y = c
        if cls.get(c) != hb.WALL:
            return False
        if look[c] == 'feature':
            return True
        return floor((x - 1, y)) or floor((x + 1, y)) or floor((x, y + 1))
    seen, out = set(), []
    for c0, k in cls.items():
        if c0 in seen or not objectish(c0):
            continue
        comp, todo = {c0}, [c0]
        while todo:
            x, y = todo.pop()
            for n in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if n not in comp and objectish(n):
                    comp.add(n); todo.append(n)
        seen |= comp
        xs = [x for x, _ in comp]; ys = [y for _, y in comp]
        w, h = max(xs) - min(xs) + 1, max(ys) - min(ys) + 1
        if w > MAX_W or h > MAX_H or len(comp) < MIN_CELLS:
            continue
        top = min(y for _, y in comp)
        ring = {(x + dx, y + dy) for x, y in comp for dx in (-1, 0, 1) for dy in (-1, 0, 1)} - comp
        bad = [n for n in ring if cls.get(n, hb.VOID) != hb.FLOOR and not (against_wall and n[1] < top and cls.get(n) == hb.WALL)]
        if bad:
            continue                          # touches the outside, water or a side wall: architecture
        if comp & skip:
            continue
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
            over = _overhead(src, comp) if min(y for _, y in comp) > 0 and all(
                hb.cell_class(src, x, min(y for _, y in comp) - 1) == hb.FLOOR for x in {x for x, _ in comp}) else set()
            x0 = min(x for x, _ in comp | over); y0 = min(y for _, y in comp | over)
            # Metatile indices are map-local, even for the same tileset. Compare resolved entries, not indices.
            sig = (src.key, tuple(sorted((x - x0, y - y0,
                tuple((src.cell(li,x,y)[0] & ~4095, tuple(src.d['mt'][src.cell(li,x,y)[0] & 4095])) for li in range(3)),
                (x,y) in comp) for x,y in comp | over)))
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


def donor_review(prop):
    """Read-only native rectangle evidence, including art that may cross its edge.

    Adjacent nontransparent metatiles are *candidates*, not proof of one object:
    a tree may touch a different tree or a roof. A human must approve the exact
    coverage and every ambiguous edge contact before strict furnishing.
    """
    src=mapfab.Source.get(prop['source']); ox,oy=prop['origin']; w,h=prop['w'],prop['h']
    mapfab.need(type(w) is int and type(h) is int and w>0 and h>0 and 0<=ox and 0<=oy
                and ox+w<=src.W and oy+h<=src.H, 'assetforge: donor rectangle outside map')
    visible=set(); blocked=set(); contacts=set(); records=[]
    for y in range(h):
        for x in range(w):
            X,Y=ox+x,oy+y
            if not hb.walkable(src,X,Y): blocked.add((x,y))
            for li in range(3):
                c=src.cell(li,X,Y); idx=c[0]&4095
                entries=src.d['mt'][idx]; pixels=[]
                for e in entries:
                    a=src.d['header'][7+li]*512+(e&1023)
                    pixels.append(list(mapfab.viewer.tile_pixels(src.d['art'],a,e)) if 1<=a//512<=3 else None)
                records.append((li,x,y,tuple(c),tuple(src.d['shapes'][c[2]]),tuple(entries),pixels))
                if li and not src.transparent(li,idx):
                    visible.add((li,x,y))
                    for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                        nx,ny=x+dx,y+dy
                        if 0<=nx<w and 0<=ny<h: continue
                        if 0<=ox+nx<src.W and 0<=oy+ny<src.H and not src.transparent(li,src.cell(li,ox+nx,oy+ny)[0]&4095):
                            contacts.add((li,nx,ny))
    over={(x,y) for li,x,y in visible}-blocked
    digest=hashlib.sha256(json.dumps([prop['source'],[ox,oy,w,h],src.d['palette'],src.d['header'],records,sorted(contacts)],
                                       sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return dict(source=prop['source'],rect=[ox,oy,w,h],sha256=digest,art=sorted(visible),blocked=sorted(blocked),
                overhead=sorted(over),edge_contacts=sorted(contacts),
                missing_art_cells=sorted(over-set(map(tuple,prop['overhead']))),
                footprint_matches=blocked==set(map(tuple,prop['cells'])) and over==set(map(tuple,prop['overhead'])),
                status='review-required',note='Native cell evidence only; edge contacts need artwork review, not automatic expansion.')


def verify_donor(prop):
    """Require an independently recorded exact source and edge-contact review."""
    approved=prop.get('reviewed_donor'); mapfab.need(isinstance(approved,dict), 'assetforge: strict furnishing needs reviewed donor')
    report=donor_review(prop)
    mapfab.need(report['footprint_matches'], 'assetforge: reviewed donor footprint changed or incomplete')
    mapfab.need(approved.get('sha256')==report['sha256'], 'assetforge: reviewed donor source/art changed')
    mapfab.need(set(map(tuple,approved.get('edge_contacts',[])))==set(map(tuple,report['edge_contacts'])),
                'assetforge: unresolved donor edge contacts')
    return report


def footprint(prop):
    """Validate complete declared collision and visible footprints before placement.

    An optional reviewed_art list contains (layer, dx, dy) for every visible
    upper-layer cell of an artist-reviewed native rectangle. It is an exact
    coverage contract, not automatic object recognition.
    """
    w,h=prop['w'],prop['h']
    mapfab.need(type(w) is int and type(h) is int and w>0 and h>0, 'assetforge: invalid prop dimensions')
    cells=[tuple(c) for c in prop['cells']]; over=[tuple(c) for c in prop['overhead']]
    mapfab.need(len(set(cells+over))==len(cells+over) and all(len(c)==2 and all(type(n) is int for n in c)
                and 0<=c[0]<w and 0<=c[1]<h for c in cells+over), 'assetforge: overlapping or out-of-rectangle footprint')
    if 'reviewed_art' in prop:
        src=mapfab.Source.get(prop['source']); ox,oy=prop['origin']
        mapfab.need(0<=ox and 0<=oy and ox+w<=src.W and oy+h<=src.H, 'assetforge: reviewed donor outside map')
        expected={tuple(c) for c in prop['reviewed_art']}
        actual={(li,x,y) for li in (1,2) for x in range(w) for y in range(h)
                if not src.transparent(li,src.cell(li,ox+x,oy+y)[0]&4095)}
        mapfab.need(expected==actual, 'assetforge: reviewed donor artwork changed, clipped, or contaminated')
        blocked={(x,y) for x in range(w) for y in range(h) if not hb.walkable(src,ox+x,oy+y)}
        visible={(x,y) for li,x,y in actual}
        mapfab.need(blocked==set(cells) and visible-blocked==set(over), 'assetforge: artwork or collision differs from reviewed footprint')
    return set(cells),set(over)


def sites(prop, mask, reserved=(), taken=()):
    """Top-left cells where a prop fits: its blocked cells and their ring on open floor, its overhead cells on
    floor, none of them reserved or already furnished."""
    mask = set(mask); bad = set(reserved) | set(taken)
    blocked, over = footprint(prop)
    if not mask or not blocked:
        return []
    ring = {(x + dx, y + dy) for x, y in blocked for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
    xs = [x for x, _ in mask]; ys = [y for _, y in mask]
    out = []
    for y in range(min(ys), max(ys) + 1):
        for x in range(min(xs), max(xs) + 1):
            need = {(x + a, y + b) for a, b in ring} | {(x + a, y + b) for a, b in over}
            if need <= mask and not (need & bad):
                out.append((x, y))
    return out


def furnish(b, props, mask, origin=(0, 0), count=6, seed=0, reserved=(), owner=None,
            require_review=False, protect_existing=False):
    """Place up to `count` props on a built hall. `mask` is the hall's floor (section coordinates); returns
    (placements, new floor mask). The new mask is the old one less the props' blocked cells; it is still one
    connected region (checked before each placement)."""
    rng = random.Random(seed)
    floor = set(mask)
    taken, placed = set(), []
    pool = [p for p in props if p['cells']]
    for prop in pool:
        footprint(prop)  # fail before making any partial placement
        if require_review: verify_donor(prop)
    if not pool:
        return placed, floor
    # The caller's mask may include existing artwork or reservations. Strict
    # placement excludes those cells before searching, without changing the
    # walkability mask (a decorative overlay is not a wall).
    if protect_existing or require_review:
        X0,Y0=origin
        mapfab.need(all(b.m.inside(X0+x,Y0+y) for x,y in floor), 'assetforge: target mask outside map')
        reserved=set(reserved)|{(x,y) for x,y in floor if b.m.reserved[(Y0+y)*b.m.W+X0+x]
            or b.m.solid[(Y0+y)*b.m.W+X0+x]
            or any(b.m.layers[li][(Y0+y)*b.m.W+X0+x][0] != b.fill[li][0] for li in (1,2))}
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


def discover_overlay(source, seed, max_span=12, max_cells=96):
    """Propose a whole upper-art component from a native screen-cell seed.

    Eight-connected visible-pixel boundary growth catches sideways canopies, not
    just the old two-row overhead scan. Adjacent unrelated objects can merge:
    this is a bounded *candidate*, never a semantic recognition/approval.
    """
    src = mapfab.Source.get(source)
    mapfab.need(type(max_span) is int and 1 <= max_span <= 32 and type(max_cells) is int
                and 1 <= max_cells <= 1024, 'assetforge: invalid discovery limits')
    from functools import lru_cache
    @lru_cache(maxsize=None)
    def pixels(x,y):
        if not (0<=x<src.W and 0<=y<src.H): return frozenset()
        out=set()
        for li in (1,2):
            c=src.cell(li,x,y); entries=src.d['mt'][c[0]&4095]
            for corner,e in enumerate(entries):
                a=src.d['header'][7+li]*512+(e&1023)
                mapfab.need(1<=a//512<=3,'assetforge: unresolved character memory in donor discovery')
                pix=mapfab.viewer.tile_pixels(src.d['art'],a,e)
                out.update((corner%2*8+i%8,corner//2*8+i//8) for i,v in enumerate(pix) if v)
        return frozenset(out)
    start = tuple(seed)
    mapfab.need(len(start)==2 and all(type(n) is int for n in start) and pixels(*start),
                'assetforge: discovery seed must contain upper artwork')
    seen={start}; todo=[start]
    while todo:
        x,y=todo.pop()
        # Join cells only where actual visible indexed pixels meet across a
        # metatile edge/corner. This avoids merging merely adjacent boxes.
        for px,py in pixels(x,y):
            if 0<px<15 and 0<py<15: continue
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    ax,ay=px+dx,py+dy; n=(x+ax//16,y+ay//16)
                    if n not in seen and (ax%16,ay%16) in pixels(*n):
                        seen.add(n); todo.append(n)
                        mapfab.need(len(seen)<=max_cells, 'assetforge: ambiguous large connected artwork; curate manually')
    x0=min(x for x,y in seen); y0=min(y for x,y in seen)
    w=max(x for x,y in seen)-x0+1; h=max(y for x,y in seen)-y0+1
    mapfab.need(max(w,h)<=max_span, 'assetforge: ambiguous large connected artwork; curate manually')
    return dict(source=source,rect=[x0,y0,w,h],cells=sorted(seen),
                touches_map_edge=any(x in (0,src.W-1) or y in (0,src.H-1) for x,y in seen),
                status='review-required',note='Pixel-connected metatiles may join separate objects or miss disconnected fragments; inspect complete artwork and ground footprint.')


def cinematic_donor(source, seed):
    """Export transparent, native upper-layer pixels for an upright film prop.

    Use the connected-overlay inventory and actual indexed transparency, not
    the map viewer's opaque composite. No map changes or polygon-model claim.
    The connected component still needs semantic/visual curation (e.g. water).
    """
    from PIL import Image
    component = discover_overlay(source, seed)
    src = mapfab.Source.get(source)
    ox, oy, w, h = component['rect']
    result = Image.new('RGBA', (16 * w, 16 * h))
    for li in sorted((1, 2), key=lambda j: (src.d['header'][4+j], -j), reverse=True):
        if src.d['header'][4+li] == 0:
            continue
        for x, y in component['cells']:
            cell = src.cell(li, x, y)
            for corner, e in enumerate(src.d['mt'][cell[0] & 4095]):
                address = src.d['header'][7+li] * 512 + (e & 1023)
                idx = mapfab.viewer.tile_pixels(src.d['art'], address, e)
                if not any(idx):
                    continue
                bank = e >> 12
                mapfab.need(bank < 14, 'cinematic donor: unresolved palette')
                tile = Image.new('RGBA', (8, 8))
                tile.putdata([(*src.d['palette'][bank*16+c], 255) if c else (0,0,0,0) for c in idx])
                result.alpha_composite(tile, ((x-ox)*16+corner%2*8, (y-oy)*16+corner//2*8))
    mapfab.need(result.getbbox() is not None, 'cinematic donor: empty artwork')
    return result, dict(component, rgba_sha256=hashlib.sha256(result.tobytes()).hexdigest(),
                        status='review-required', note='Native upper artwork, transparent index zero. Film projection and visual review required.')


def projected_footprint(source, rect, elevation=None):
    """Read signed native tier evidence in screen coordinates, without approving a crop.

    Inspect the adjacent screen ring too: a trunk just outside a canopy's crop
    must not be silently lost. Only uniform flat shapes are attributed to a
    tier; slopes, triggers and mixed heights remain ambiguous. No wrapped grid
    reads, inferred collision edits or changes to the legacy base estimator.
    """
    src=mapfab.Source.get(source)
    mapfab.need(isinstance(rect,(list,tuple)) and len(rect)==4 and all(type(v) is int for v in rect),
                'assetforge: invalid projection rectangle')
    x,y,w,h=rect
    mapfab.need(0<w<=32 and 0<h<=32 and 0<=x<x+w<=src.W and 0<=y<y+h<=src.H,
                'assetforge: projection rectangle outside source')
    def signed(v): return v if v<128 else v-256
    def flat(sh): return (sh[0]&15) in (0,14,15)
    tiers=sorted({signed(sh[1]) for sh in src.d['shapes'] if flat(sh) and signed(sh[1])%2==0})
    if elevation is not None:
        mapfab.need(type(elevation) is int and elevation in tiers,'assetforge: invalid source tier')
        tiers=[elevation]
    results=[]
    for tier in tiers:
        shift=tier//2; matches=[]; solid=[]; fringe=[]; ambiguous=[]; records=[]
        for dy in range(-1,h+1):
            for dx in range(-1,w+1):
                gx,gy=x+dx,y+dy+shift
                inside=0<=dx<w and 0<=dy<h
                if not (0<=gx<src.W and 0<=gy<src.H):
                    if inside: ambiguous.append([dx,dy,'outside'])
                    continue
                c=src.cell(0,gx,gy); sh=src.d['shapes'][c[2]]
                records.append([dx,dy,gx,gy,list(c),list(sh)])
                if not flat(sh) or signed(sh[1])!=tier:
                    if inside: ambiguous.append([dx,dy,'different-shape-or-tier'])
                    continue
                if inside: matches.append([dx,dy])
                if c[1]==mapfab.MB_WALL:
                    (solid if inside else fringe).append([dx,dy])
                elif inside and c[1]!=0: ambiguous.append([dx,dy,'special-behavior'])
        results.append(dict(elevation=tier,shift=shift,matched=len(matches),solid=solid,fringe_solid=fringe,
                            ambiguous=ambiguous,records=records))
    results.sort(key=lambda r:(-r['matched'],abs(r['elevation']),r['elevation']))
    digest=hashlib.sha256(json.dumps([source,list(rect),results],sort_keys=True,separators=(',',':')).encode()).hexdigest()
    return dict(source=source,rect=list(rect),tiers=results,sha256=digest,status='review-required',
                note='Projected source evidence only; fringe collision and neighboring objects require independent review.')


def outdoor_review(prop):
    """Review complete upper art independently of native ground collision.

    Source collision is evidence, not automatically a recipient footprint:
    native canopy cells can be nonwalkable for reasons unrelated to the trunk.
    A designer explicitly selects solid cells within the visible art. The
    fingerprint binds the selection to the exact donor and its boundary.
    """
    solid,over=footprint(prop)
    mapfab.need(prop['w']<=32 and prop['h']<=32, 'assetforge: outdoor donor exceeds review limits')
    src=mapfab.Source.get(prop['source']); ox,oy=prop['origin']; w,h=prop['w'],prop['h']
    # The existing review fingerprints all three native layers and reports
    # neighboring artwork. Do not copy any of those ground records.
    r=donor_review(prop)
    art={tuple(a) for a in r['art']}; visible={(x,y) for li,x,y in art}
    for li,x,y in art:
        c=src.cell(li,ox+x,oy+y)
        for e in src.d['mt'][c[0]&4095]:
            a=src.d['header'][7+li]*512+(e&1023)
            mapfab.need(1<=a//512<=len(src.d['art']), 'assetforge: unresolved character memory in outdoor donor')
            if any(mapfab.viewer.tile_pixels(src.d['art'],a,e)):
                mapfab.need(e>>12<14, 'assetforge: unresolved palette in outdoor donor')
    mapfab.need(solid and solid|over==visible and solid<=visible,
                'assetforge: outdoor footprint must cover all upper art with explicit solid base')
    mapfab.need(all(0<ox+x<src.W-1 and 0<oy+y<src.H-1 for x,y in visible),
                'assetforge: outdoor artwork touches donor map edge; cannot certify complete crop')
    # Include the adjacent pixels, not just the coordinates of edge contacts.
    context=[]
    for li,x,y in r['edge_contacts']:
        c=src.cell(li,ox+x,oy+y); entries=src.d['mt'][c[0]&4095]
        pixels=[]
        for e in entries:
            a=src.d['header'][7+li]*512+(e&1023)
            pixels.append(list(mapfab.viewer.tile_pixels(src.d['art'],a,e)) if 1<=a//512<=3 else None)
        context.append((li,x,y,tuple(c),tuple(entries),pixels))
    digest=hashlib.sha256(json.dumps([r['sha256'],sorted(solid),sorted(over),context],separators=(',',':')).encode()).hexdigest()
    return dict(source=prop['source'],rect=r['rect'],sha256=digest,art=sorted(art),solid=sorted(solid),
                overhead=sorted(over),native_blocked=r['blocked'],edge_contacts=r['edge_contacts'],
                native_collision_differs=set(map(tuple,r['blocked']))!=solid,status='review-required')


def source_context_review(prop, seed, elevation):
    """Strict opt-in whole-component and projected collision review.

    This cannot establish that ground-layer pixels are disposable. It rejects
    ambiguous fringe collision and mixed tiers instead of silently assigning a
    single trunk to a multi-object canopy. The visual donor still needs review.
    """
    r=outdoor_review(prop)
    mapfab.need(isinstance(seed,(list,tuple)) and len(seed)==2 and
                all(type(n) is int for n in seed), 'assetforge: invalid source-context seed')
    x,y,w,h=r['rect']
    mapfab.need(x<=seed[0]<x+w and y<=seed[1]<y+h, 'assetforge: source-context seed outside crop')
    component=discover_overlay(prop['source'],seed,max_span=32,max_cells=1024)
    projection=projected_footprint(prop['source'],r['rect'],elevation)
    tier=projection['tiers'][0]
    actual={(x+dx,y+dy) for _,dx,dy in r['art']}
    reasons=[]
    if set(component['cells'])!=actual or component['rect']!=r['rect'] or component['touches_map_edge']:
        reasons.append('crop is not one complete connected upper-art component')
    if tier['ambiguous'] or tier['matched']!=w*h:
        reasons.append('source tier contains ambiguous ground')
    if tier['fringe_solid']:
        reasons.append('projected solid collision extends beyond crop')
    if set(map(tuple,tier['solid']))!=set(map(tuple,r['solid'])):
        reasons.append('declared solid footprint differs from projected source')
    data=dict(outdoor_sha256=r['sha256'],seed=list(seed),elevation=elevation,
              component=component,projection=projection,reasons=reasons)
    return dict(**data,sha256=hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                status='refused' if reasons else 'static_pass',
                note='Connected artwork and projected collision only; ground-layer visual context remains a separate review.')


def ground_patch_review(source, rect):
    """An exact, non-repeating, walkable native ground-only rectangle."""
    from PIL import Image
    mapfab.need(isinstance(rect,list) and len(rect)==4 and all(type(n) is int for n in rect),
                'assetforge: invalid ground patch rectangle')
    x,y,w,h=rect; src=mapfab.Source.get(source)
    mapfab.need(2<=w<=16 and 2<=h<=16 and w*h<=64 and 0<=x<x+w<=src.W and 0<=y<y+h<=src.H,
                'assetforge: ground patch outside bounds or budget')
    pic=Image.new('RGB',(16*w,16*h)); d=src.d
    need_anim=d.get('animationInventory')
    mapfab.need(not d.get('animText') or isinstance(need_anim,dict), 'assetforge: ground patch animation inventory unavailable')
    animated=set((need_anim or {}).get('destinationTiles',[]))
    for dy in range(h):
        for dx in range(w):
            c=src.cell(0,x+dx,y+dy)
            mapfab.need(c[1]==0 and tuple(d['shapes'][c[2]])==(0,0,0,0), 'assetforge: ground patch source is not flat walkable ground')
            mapfab.need(all(src.transparent(li,src.cell(li,x+dx,y+dy)[0]&4095) for li in (1,2)),
                        'assetforge: ground patch source contains upper artwork')
            for k,e in enumerate(d['mt'][c[0]&4095]):
                a=d['header'][7]*512+(e&1023); pr=e>>12
                mapfab.need(1<=a//512<=min(3,len(d['art'])) and pr<14, 'assetforge: ground patch has unresolved resources')
                mapfab.need(a-512 not in animated, 'assetforge: animated ground patch needs a separate animation contract')
                pixels=mapfab.viewer.tile_pixels(d['art'],a,e)
                mapfab.need(all(pixels), 'assetforge: ground patch contains transparent pixels')
                tile=Image.new('RGB',(8,8)); tile.putdata([tuple(d['palette'][pr*16+v]) for v in pixels])
                pic.paste(tile,(dx*16+k%2*8,dy*16+k//2*8))
    r=donor_review(dict(source=source,origin=[x,y],w=w,h=h,cells=[],overhead=[]))
    return dict(source=source,rect=rect,sha256=r['sha256'],rgb_sha256=hashlib.sha256(pic.tobytes()).hexdigest(),
                status='review-required',note='Native ground-only artwork; inspect recipient joins separately.')


def multilayer_review(source, rect, seed, elevation):
    """Pinned complete upper component, projected solid base and all ground RGB.

    This is a conservative static feature candidate, not semantic recognition.
    Ground includes surrounding source artwork; recipient seams are reviewed
    independently. The source rectangle is in screen coordinates.
    """
    mapfab.need(isinstance(rect,list) and len(rect)==4 and all(type(n) is int for n in rect),
                'assetforge: invalid feature rectangle')
    x,y,w,h=rect; src=mapfab.Source.get(source); d=src.d
    mapfab.need(2<=w<=16 and 2<=h<=16 and w*h<=64 and 0<x<x+w<src.W and 0<y<y+h<src.H,
                'assetforge: feature outside interior or budget')
    projection=projected_footprint(source,rect,elevation)['tiers'][0]
    solid=projection['solid']
    p=dict(source=source,origin=[x,y],w=w,h=h,cells=solid,overhead=[])
    art=donor_review(p)['art']; visible={(a,b) for _,a,b in art}
    p['overhead']=sorted(visible-set(map(tuple,solid)))
    ctx=source_context_review(p,seed,elevation)
    mapfab.need(ctx['status']=='static_pass','assetforge: incomplete feature: '+'; '.join(ctx['reasons']))
    mapfab.need(not d.get('blendExpected') or (d.get('blendInventory') or {}).get('effect')=='none',
                'assetforge: blended feature requires a separate contract')
    hashes=feature_layer_hashes(d,src.cell,rect)
    data=dict(source=source,rect=rect,seed=list(seed),elevation=elevation,solid=solid,
              art=art,priorities=d['header'][4:7],layer_sha256=hashes,context_sha256=ctx['sha256'])
    return dict(**data,sha256=hashlib.sha256(json.dumps(data,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
                status='review-required',note='Pinned static multilayer donor; recipient joins and native priorities still need review.')


def feature_layer_hashes(d, cell, rect):
    """Decode the actual indexed tile words, preserving index-zero transparency."""
    from PIL import Image
    x,y,w,h=rect
    need_anim=d.get('animationInventory')
    mapfab.need(not d.get('animText') or isinstance(need_anim,dict),'assetforge: feature animation inventory unavailable')
    animated=set((need_anim or {}).get('destinationTiles',[]))
    hashes=[]
    for li in range(3):
        pic=Image.new('RGBA',(16*w,16*h))
        for dy in range(h):
            for dx in range(w):
                c=cell(li,x+dx,y+dy)
                for k,e in enumerate(d['mt'][c[0]&4095]):
                    a=d['header'][7+li]*512+(e&1023); pr=e>>12
                    mapfab.need(1<=a//512<=min(3,len(d['art'])) and pr<14,
                                'assetforge: feature has unresolved resources')
                    mapfab.need(a-512 not in animated,'assetforge: animated feature requires a separate contract')
                    pix=mapfab.viewer.tile_pixels(d['art'],a,e)
                    mapfab.need(li!=0 or all(pix),'assetforge: feature ground must be opaque')
                    tile=Image.new('RGBA',(8,8)); tile.putdata([tuple(d['palette'][pr*16+v])+(255,) if v else (0,0,0,0) for v in pix])
                    pic.paste(tile,(16*dx+8*(k%2),16*dy+8*(k//2)))
        hashes.append(hashlib.sha256(pic.tobytes()).hexdigest())
    return hashes


def verify_outdoor(prop):
    r=outdoor_review(prop); approved=prop.get('reviewed_outdoor')
    mapfab.need(isinstance(approved,dict) and approved.get('sha256')==r['sha256'],
                'assetforge: outdoor artwork/footprint requires matching reviewed donor')
    mapfab.need(set(map(tuple,approved.get('edge_contacts',[])))==set(map(tuple,r['edge_contacts'])),
                'assetforge: unresolved outdoor donor edge contacts')
    if 'source_context' in prop:
        c=prop['source_context']
        mapfab.need(isinstance(c,dict) and set(c)=={'seed','elevation','sha256'}, 'assetforge: invalid source-context contract')
        report=source_context_review(prop,c['seed'],c['elevation'])
        mapfab.need(report['status']=='static_pass', 'assetforge: source-context refusal: '+ '; '.join(report['reasons']))
        mapfab.need(c['sha256']==report['sha256'], 'assetforge: stale source-context review')
    return r


def anchor_halo(anchors):
    """Shared 3x3 clearance contract for entrances, actors and interaction anchors."""
    return {(x+dx,y+dy) for x,y in anchors for dx in (-1,0,1) for dy in (-1,0,1)}


def upper_art_identity(prop, review=None):
    """Fingerprint visible RGBA donor pixels, independent of coordinates/palette indices.

    This is exact pixel diversity, not semantic recognition or artistic approval.
    """
    r=review or verify_outdoor(prop)
    src=mapfab.Source.get(prop['source']); ox,oy=prop['origin']; d=src.d
    pixels=[]
    for li,x,y in r['art']:
        c=src.cell(li,ox+x,oy+y)
        corners=[]
        for e in d['mt'][c[0]&4095]:
            a=d['header'][7+li]*512+(e&1023)
            corners.append([list(d['palette'][(e>>12)*16+v])+[255] if v else [0,0,0,0]
                            for v in mapfab.viewer.tile_pixels(d['art'],a,e)])
        pixels.append([li,x,y,corners])
    return hashlib.sha256(json.dumps([prop['w'],prop['h'],pixels],separators=(',',':')).encode()).hexdigest()


def exact_palette_trial(comp, prop, review, max_rows=14):
    """Use the real composite collector/packer on a private pre-finalization trial.

    Return a cumulative collector only if this donor can be packed exactly.
    This is a conservative result for the current greedy packer, not an optimal
    packing proof. Final Map Factory resource validation remains mandatory.
    Fixed/incrementally finalized rows are deliberately unsupported.
    """
    mapfab.need(comp is not None and not comp.fixed and not comp.vrow_home,
                'assetforge: exact palette planning requires fresh composite')
    trial=copy.deepcopy(comp)
    src=mapfab.Source.get(prop['source']); ox,oy=prop['origin']
    for li,x,y in review['art']:
        sc=src.cell(li,ox+x,oy+y)
        trial.translate(src,li,tuple(src.d['mt'][sc[0]&4095]))
    packed=trial._pack(0)
    if packed is None or len(packed[0])>max_rows or trial.unresolved or getattr(trial,'short_rows',0):
        return None
    return trial


def furnish_outdoor(b, props, rect, elevation, count, seed=0, owner=None, reserved=(),
                    focus=None, radius=None, surfaces=None, min_distinct=1, exact_palette=False, diversity_by_art=False):
    """Furnish a reviewed outdoor zone before Map Factory table finalization.

    All placement and collision coordinates are ground cells; upper artwork is
    shifted north by elevation/2. Keep the recipient ground metatile and shape
    exactly, including its palette and elevation, and never import scene IDs.
    Require a flat walkable ring on the same tier and empty projected layers.
    Final native-model reachability and visual review are still separate gates.
    """
    m=b.m; X,Y,W,H=rect
    mapfab.need(type(elevation) is int and elevation%2==0 and 0<=elevation<=32,
                'assetforge: outdoor elevation must be even, 0..32')
    mapfab.need(all(type(n) is int for n in rect) and W>0 and H>0 and m.inside(X,Y)
                and m.inside(X+W-1,Y+H-1), 'assetforge: outdoor zone outside map')
    mapfab.need(type(count) is int and 1<=count<=64 and props, 'assetforge: invalid outdoor count/pool')
    mapfab.need((focus is None and radius is None) or (isinstance(focus,(list,tuple)) and len(focus)==2
                and all(type(v) is int for v in focus) and X<=focus[0]<X+W and Y<=focus[1]<Y+H
                and type(radius) is int and 0<=radius<=64), 'assetforge: invalid outdoor focus/radius')
    mapfab.need(surfaces is None or (isinstance(surfaces,list) and surfaces and all(
                isinstance(v,str) and (v in b.lib.terrains or v in b.lib.textures) for v in surfaces)), 'assetforge: unknown outdoor surface')
    mapfab.need(type(exact_palette) is bool,'assetforge: exact_palette must be boolean')
    budget=b.spec.get('resource_budget',{})
    if exact_palette:
        mapfab.need(b.comp is not None and budget.get('max_channel_error')==0,
                    'assetforge: exact palette planning requires a zero-error composite budget')
    trial=b.comp; rejected=set(); accepted=set()
    reviews=[verify_outdoor(p) for p in props]
    mapfab.need(type(diversity_by_art) is bool,'assetforge: diversity_by_art must be boolean')
    identities=[upper_art_identity(p,r) if diversity_by_art else r['sha256'] for p,r in zip(props,reviews)]
    mapfab.need(type(min_distinct) is int and 1<=min_distinct<=count and
                min_distinct<=len(set(identities)), 'assetforge: invalid outdoor donor diversity requirement')
    for p in props:
        mapfab.need(b.composite or mapfab.Source.get(p['source']).key==b.primary.key,
                    'assetforge: mixed donor requires composite map')
    rng=random.Random(seed); protected=set(map(tuple,reserved)); taken=set(); screen_taken=set(); planned=[]; out=[]; shift=elevation//2
    protected.update(anchor_halo((n['x'],n['y']) for n in
        b.spec.get('entrances',[])+b.spec.get('npcs',[])+b.spec.get('targets',[])))
    protected.update(map(tuple,b.spec.get('settlement_review',{}).get('required_walk_cells',[])))
    protected.update(tuple(c['at']) for c in b.spec.get('chests',[]))
    def k(c): return c[1]*m.W+c[0]
    # Protect the screen projection of ground reservations on both tiers.
    screen_protected=set()
    for c in protected|{(x,y) for y in range(m.H) for x in range(m.W) if m.reserved[y*m.W+x]}:
        if m.inside(*c):
            _,_,z=m.layers[0][k(c)]; sh=b.tables.shapes[z]
            if (sh[0]&15) in (0,14,15) and sh[1]<128 and sh[1]%2==0:
                screen_protected.add((c[0],c[1]-sh[1]//2))
            else:
                screen_protected.add(c)
    def ground(c):
        if not m.inside(*c) or c in protected or m.reserved[k(c)] or m.solid[k(c)]: return False
        _,beh,z=m.layers[0][k(c)]; sh=b.tables.shapes[z]
        return beh==0 and (sh[0]&15) in (0,14,15) and sh[1]==elevation
    def blank(c):
        return m.inside(*c) and all(m.layers[li][k(c)][0]==b.fill[li][0] for li in (1,2))
    used=set()
    for _ in range(count):
        choices=list(range(len(props))); rng.shuffle(choices); placed=False
        if min_distinct>1 and len(used)<min_distinct:
            choices.sort(key=lambda i:identities[i] in used)
        for i in choices:
            p=props[i]; r=reviews[i]; solid=set(map(tuple,r['solid']))
            # Protect even transparent cells in the donor rectangle from
            # partial overlap; ring keeps a one-cell approach around the art.
            box={(x,y) for x in range(p['w']) for y in range(p['h'])}
            # Keep all artwork and its surrounding approach space on one tier.
            ring={(x+dx,y+dy) for x,y in box for dx in (-1,0,1) for dy in (-1,0,1)}
            anchors=[(x,y) for x in range(X+1,X+W-p['w']) for y in range(Y+1,Y+H-p['h'])]; rng.shuffle(anchors)
            if focus is not None:
                def distance(a):
                    return abs(a[0]+p['w']//2-focus[0])+abs(a[1]+p['h']-1-focus[1])
                anchors=sorted((a for a in anchors if distance(a)<=radius),key=distance)
            for x,y in anchors:
                if surfaces is not None and not all(m.owner[k((x+a,y+c))] is not None and
                         m.owner[k((x+a,y+c))][2] in surfaces for a,c in box): continue
                g={(x+a,y+c) for a,c in ring}; screen={(x+a,y+c-shift) for a,c in box}
                if g&taken or not all(ground(c) for c in g) or not all(blank(c) for c in screen): continue
                if screen&(screen_taken|screen_protected): continue
                if exact_palette and r['sha256'] not in accepted:
                    candidate=exact_palette_trial(trial,p,r,budget.get('max_palette_rows',14))
                    if candidate is None:
                        rejected.add(r['sha256']); break
                    trial=candidate; accepted.add(r['sha256'])
                planned.append((p,r,x,y,{(x+a,y+c) for a,c in solid}))
                taken|=g; screen_taken|=screen
                out.append(dict(source=p['source'],origin=list(p['origin']),at=[x,y],screen_at=[x,y-shift],
                                elevation=elevation,solid=sorted(solid),art=r['art'],review_sha256=r['sha256']))
                used.add(identities[i]); placed=True; break
            if placed: break
        if not placed: break
    if exact_palette:
        if not hasattr(b,'outdoor_palette_reviews'): b.outdoor_palette_reviews=[]
        b.outdoor_palette_reviews.append(dict(owner=owner,rejected=sorted(rejected),accepted=sorted(accepted),
            requested=count,placed=len(out)))
    mapfab.need(len(out)==count, f'assetforge: outdoor zone fits {len(out)}/{count}; reduce count or redesign zone' +
                (f'; {len(rejected)} exact palette donor refusals' if exact_palette else ''))
    mapfab.need(len(used)>=min_distinct, f'assetforge: outdoor donor diversity {len(used)}/{min_distinct}')
    # Pre-adopt all art before changing any recipient grid cells. A failed
    # resource adoption invalidates this builder; no partial map is emitted.
    stamps=[]
    for p,r,x,y,solid in planned:
        src=mapfab.Source.get(p['source']); ox,oy=p['origin']; art=[]
        for li,a,c in r['art']:
            sc=src.cell(li,ox+a,oy+c); pos=(x+a,y+c-shift)
            word=b.tables.adopt(src,(sc[0],0,(0,0,0,0)),li)[0]
            art.append((li,pos,word))
        stamps.append((art,solid))
    for art,solid in stamps:
        for li,pos,word in art:
            _,beh,z=m.layers[li][k(pos)]; m.layers[li][k(pos)]=(word,beh,z)
        for pos in solid:
            j=k(pos); word,_,z=m.layers[0][j]; m.layers[0][j]=(word,mapfab.MB_WALL,z); m.solid[j]=True
            if owner: m.owner[j]=owner
    return out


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


# --------------------------------------------------------------------------- chests

ROOT = HERE.parents[2]
CLAUDE_FLAGS = (0xd00, 0xebf)      # agreed flag range (docs/ashfall-tool-assignments.md); GPT's is 0xb13-0xcff


def chest_sites(mask, count, start=None, reserved=(), taken=()):
    """Floor cells for `count` chests, the way the game sets them: against a north wall (wall or void north,
    floor south, east and west), never on a reserved cell or next to another chest. The chest's sprite blocks
    its cell, so the floor without it must stay one region. Farthest from `start` first (rewards at the end of
    a way), else northernmost."""
    floor = set(mask); bad = set(reserved) | set(taken); out = []
    cands = [(x, y) for (x, y) in floor if (x, y - 1) not in floor and all(c in floor for c in ((x - 1, y), (x + 1, y), (x, y + 1)))]
    key = (lambda c: -(abs(c[0] - start[0]) + abs(c[1] - start[1]))) if start else (lambda c: c[1])
    for c in sorted(cands, key=key):
        if len(out) >= count:
            break
        if c in bad or any(abs(c[0] - o[0]) + abs(c[1] - o[1]) < 4 for o in out):
            continue
        if not _connected(floor - {c} - set(out)):
            continue
        out.append(c)
    return out


def free_flags(n, lo_hi=CLAUDE_FLAGS):
    """The first n flag numbers in the range that flags.h does not define."""
    import re
    used = {int(v, 16) for v in re.findall(r'^#define FLAG_\w+\s+(0x[0-9a-fA-F]+)', (ROOT / 'games/tbs/include/flags.h').read_text(), re.M)}
    out = [f for f in range(lo_hi[0], lo_hi[1] + 1) if f not in used][:n]
    mapfab.need(len(out) == n, f'only {len(out)} free flags in {hex(lo_hi[0])}..{hex(lo_hi[1])}')
    return out


def chest_c(prefix, chests, items):
    """The flags.h defines and the scene trigger-table rows for chests, as text to review and place by hand.
    `items` names each chest's item (ITEM_...): what a chest holds is a design choice, never generated."""
    mapfab.need(len(items) == len(chests), 'one item per chest: what a chest holds is the designer\'s choice')
    flags = free_flags(len(chests))
    defines = [f'#define FLAG_{prefix.upper()}_CHEST_{i + 1} {hex(f)}' for i, f in enumerate(flags)]
    rows = [f'    {{ EXAMINE_TRIGGER(EXAMINE_CHEST), {c["id"]}, FLAG_{prefix.upper()}_CHEST_{i + 1}, FIND_ITEM({it}) }},'
            for i, (c, it) in enumerate(zip(chests, items))]
    return defines, rows


# --------------------------------------------------------------------------- checks and demo

def furnished_hall(style, seed=0, size=(48, 40), rooms=5, count=6, props=None, chests=0):
    """A Dunforge floor in a hall-brush style, then furnished: returns (builder, placements, report). The report
    holds the hall brush's own checks after furnishing: no leak off the floor, every floor cell reached."""
    st = hb.STYLES[style]
    spec = dict(id=f'asset_{style}_{seed}', label='AssetDemo', library=st['library'], tileset=st['tileset'],
                size=list(size), seed=seed, sections=[dict(name='floor', ops=[dict(
                    op='hall', maps=st['maps'], plan=dict(rooms=rooms, loops=1, seed=seed))])])
    if chests:
        import dunforge
        plan = dunforge.walk_mask({'rooms': rooms, 'loops': 1}, size[0], size[1], seed)
        start = max(plan, key=lambda c: c[1])                   # the way in, at the south edge
        spec['chests'] = [dict(at=list(c), id=100 + i) for i, c in enumerate(chest_sites(plan, chests, start))]
    b = mapfab.Builder(spec); b.build()
    mask = {tuple(c) for c in b.hall['floor']['mask']}
    if props is None:
        props = library_props(st['library']) or harvest(st['maps'])
    chest_cells = {tuple(c['at']) for c in spec.get('chests', [])}
    placed, floor = furnish(b, props, mask, count=count, seed=seed, owner=('floor', 0, 'assetforge'),
                            reserved={(x + dx, y + dy) for x, y in chest_cells for dx in (-1, 0, 1) for dy in (-1, 0, 1)})
    b.hall['floor']['mask'] = sorted(floor)
    off, unreached = hb.contained(b, 'floor')
    # the chest sprites block their cells: every other floor cell must still be reached without them
    import sim
    fm = mapfab.FabMap(b)
    rest = set(floor) - chest_cells
    seen, _ = sim.reach(fm, [min(rest)], dynamic_blocked=list(chest_cells)) if chest_cells else (set(rest), None)
    cut = sorted(rest - set(seen))
    rep = dict(style=style, seed=seed, props_known=len(props), placed=len(placed), chests=spec.get('chests', []),
               off_floor=len(off), unreached=len(unreached), cut_by_chests=len(cut),
               ok=not off and not unreached and not cut)
    return b, placed, rep


def cinematic_sprite_frames(sheet_path, width, height, count, size):
    """Project a native indexed sprite sheet into a small 4bpp OBJ atlas.

    Index zero stays transparent; use one shared palette across all frames.
    No generated pixels can become opaque outside the native source silhouette.
    """
    from PIL import Image
    from collections import Counter
    sheet = Image.open(sheet_path)
    if sheet.mode != 'P' or sheet.size != (width, height * count) or size not in (8, 16, 32):
        raise ValueError('unsupported native sprite layout')
    source = sheet.getpalette()
    frames = []
    for i in range(count):
        native = sheet.crop((0, i * height, width, (i + 1) * height))
        frames.append(native.resize((size, size), Image.Resampling.NEAREST))
    used = Counter(v for frame in frames for v in frame.get_flattened_data() if v)
    rgb = {v: tuple(source[3*v:3*v+3]) for v in used}
    # Collapse duplicate RGB555 colors, then retain the most frequent native colors.
    colors = Counter()
    for v,n in used.items():
        colors[tuple(c >> 3 for c in rgb[v])] += n
    pal = [c for c,_ in colors.most_common(15)]
    lut = {v: 1 + min(range(len(pal)), key=lambda k: sum((pal[k][j] - (rgb[v][j] >> 3))**2 for j in range(3))) for v in used}
    lut[0] = 0
    atlas = bytearray()
    for frame in frames:
        for ty in range(0,size,8):
            for tx in range(0,size,8):
                for y in range(8):
                    for x in range(0,8,2):
                        atlas.append(lut[frame.getpixel((tx+x,ty+y))] | lut[frame.getpixel((tx+x+1,ty+y))] << 4)
    palette = [0] + [r | g << 5 | b << 10 for r,g,b in pal]
    palette += [0]*(16-len(palette))
    return bytes(atlas), palette


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest='cmd', required=True)
    a = sub.add_parser('harvest'); a.add_argument('maps', nargs='+'); a.add_argument('--sheet'); a.add_argument('--tsv')
    a = sub.add_parser('review-donor'); a.add_argument('prop', help='JSON prop with source/origin/w/h/cells/overhead')
    a = sub.add_parser('discover-overlay'); a.add_argument('map'); a.add_argument('x',type=int); a.add_argument('y',type=int)
    a = sub.add_parser('cinematic-donor'); a.add_argument('map'); a.add_argument('x',type=int); a.add_argument('y',type=int); a.add_argument('--png',required=True)
    a = sub.add_parser('review-outdoor'); a.add_argument('prop')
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
    elif args.cmd == 'review-donor':
        print(json.dumps(donor_review(json.loads(Path(args.prop).read_text())),indent=2))
    elif args.cmd == 'discover-overlay':
        print(json.dumps(discover_overlay(args.map,(args.x,args.y)),indent=2))
    elif args.cmd == 'cinematic-donor':
        picture, report = cinematic_donor(args.map, (args.x,args.y))
        picture.save(args.png)
        print(json.dumps(report,indent=2))
    elif args.cmd == 'review-outdoor':
        print(json.dumps(outdoor_review(json.loads(Path(args.prop).read_text())),indent=2))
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
    from PIL import ImageDraw
    cols = 12; cw = max(t.width for t in tiles) + 8; ch = max(t.height for t in tiles) + 14
    sheet = Image.new('RGB', (cols * cw, ((len(tiles) + cols - 1) // cols) * ch), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for i, t in enumerate(tiles):
        x, y = (i % cols) * cw, (i // cols) * ch
        sheet.paste(t, (x, y + 12)); d.text((x + 2, y), str(i), fill=(255, 255, 0))
    sheet.save(out)


if __name__ == '__main__':
    sys.exit(main())
