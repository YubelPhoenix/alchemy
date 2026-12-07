#!/usr/bin/env python3
"""Worldforge production bridge for the established Varethia diagnostic terrain.

Unlike the candidate landmass generator this preserves every collision sample,
all upper words and all words outside the existing continent. It may exchange
unflagged lower art metatiles for stock, collision-identical alternatives using
Claude's native neighbor model. Namaris is not a production landmass.
"""
import argparse
import hashlib
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.ndimage import label
import canon
from coast import NativeModel
from check import terrain
from naval_extended_world import ExtendedTerrain, ROOT, TABLE, address, payload
from naval_extended_overview import extended_raster
from naval_gaia_boundary import REGIONS, OFFSET, ANCHOR, interior_basin, check_regions
from naval_landmass import raster
from naval_continents import graphics
from tla_geography_audit import tla_decode

STOCK_TABLE_SHA = '61ad41d0264b39342a70a809401c5b3ed5a06a949b3a75aa9a9e6e5eb7fd0697'
REGION = REGIONS['Varethia']
# Native adjacency is more valuable than an arbitrary art seam. A small change
# cost preserves existing art where the measured join is equally good.
NONNATIVE = 25.0
ART_WEIGHT = 5.0
CHANGE_COST = 0.75


def digest(b):
    return hashlib.sha256(b).hexdigest()


def model_for(reference):
    if digest((reference / TABLE).read_bytes()) != STOCK_TABLE_SHA:
        raise ValueError('Worldforge needs the pinned, unextended stock table')
    t = canon.Terrain(reference)
    m = NativeModel(t, min_uses=1)
    if not np.array_equal(m._vanilla_collision(t, *m.vanilla), raster(t)):
        raise ValueError('Worldforge collision bank disagrees with engine raster')
    return m


def words(t, rect=REGION):
    x, z, X, Z = rect
    return tuple(np.array([[t.cell(a, b, layer) for a in range(x, X, 32)]
                           for b in range(z, Z, 32)], np.int64) for layer in (0, 1))


def native_pair_cost(m, a, b, horizontal):
    left, right, observed = ('r', 'l', m.h) if horizontal else ('b', 't', m.v)
    # Used only for actual native stacks; unknown neighbors are frozen.
    return (NONNATIVE * (~observed[a, b]) + ART_WEIGHT *
            np.sqrt(np.mean((m.edge[left][a] - m.edge[right][b]) ** 2, axis=-1)))


def optimize(m, lo, up, editable):
    ids = np.array([[m.index.get((int(a), int(b)), -1) for a, b in zip(ar, br)]
                    for ar, br in zip(lo, up)])
    start = ids.copy()
    groups = defaultdict(list)
    for i in np.flatnonzero((m.lo < 65536) & (m.up == 0xc80)):
        # Only unflagged stock lower words, exact effective collision, fixed upper.
        if np.isin(m.collision[i], (5, 7, 8, 9, 10, 11, 12, 14, 15)).any():
            groups[m.collision[i].tobytes()].append(i)
    possible = {}
    for z in range(1, lo.shape[0] - 1):
        for x in range(1, lo.shape[1] - 1):
            i = ids[z, x]
            if not editable[z,x] or i < 0 or lo[z, x] >= 65536 or up[z, x] != 0xc80:
                continue
            if min(ids[z-1,x], ids[z+1,x], ids[z,x-1], ids[z,x+1]) < 0:
                continue
            c = groups.get(m.collision[i].tobytes(), [])
            if len(c) > 1 and i in c:
                possible[z, x] = np.asarray(c, dtype=int)
    for sweep in range(12):
        old = ids.copy()
        for z, x in (possible if sweep % 2 == 0 else reversed(list(possible))):
            c = possible[z, x]
            scores = CHANGE_COST * (c != start[z, x])
            scores = scores + native_pair_cost(m, ids[z,x-1], c, True)
            scores += native_pair_cost(m, c, ids[z,x+1], True)
            scores += native_pair_cost(m, ids[z-1,x], c, False)
            scores += native_pair_cost(m, c, ids[z+1,x], False)
            current = np.flatnonzero(c == ids[z,x])[0]
            best = scores.argmin()
            if scores[best] + 1e-8 < scores[current]:
                ids[z,x] = c[best]
        if np.array_equal(old, ids):
            break
    changed = (ids != start)
    out = lo.copy()
    out[changed] = m.lo[ids[changed]]
    return out, dict(eligible_cells=len(possible), changed_cells=int(changed.sum()), sweeps=sweep+1)


def run(reference, target, out, apply=False):
    # Verify both source banks/assets match the donor. An unreviewed graphics
    # update must not be interpreted by a model built on different art.
    from naval_continents import ART
    names = [Path('games/tbs/src/map/default') / n for n in ('metatiles.tsv', 'collision.txt')]
    names += [ART / n for n in ('tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png','palette_a.png')]
    for name in names:
        if (reference/name).read_bytes() != (target/name).read_bytes():
            raise ValueError(f'Native reference differs: {name}')
    m = model_for(reference)
    t = ExtendedTerrain(target, block_rows=656)
    original = payload(t.blocks)
    if original != (target/TABLE).read_bytes():
        raise ValueError('noncanonical table serialization')
    source = extended_raster(t)
    before_lo, upper = words(t)
    before_quality = terrain(m, before_lo, upper)
    x0,z0,X,Z=REGION
    local=source[z0//4:Z//4,x0//4:X//4]
    land=np.isin(local,(5,7,8,9,10,11,12,14,15))
    lab,n=label(land);counts=np.bincount(lab.ravel());counts[0]=0
    main=lab==counts.argmax()
    # Protect other islands in the bounding rectangle, mixed cells touching them,
    # and the mountain silhouettes/texture pending a dedicated mountain design.
    cell_any=lambda g: g.reshape(before_lo.shape[0],8,before_lo.shape[1],8).any((1,3))
    editable=cell_any(main)&~cell_any(land&~main)&~cell_any(np.isin(local,(14,15)))
    after_lo, opt = optimize(m, before_lo, upper, editable)
    after_quality = terrain(m, after_lo, upper)
    if not opt['changed_cells'] or after_quality['nonnative_joins'] >= before_quality['nonnative_joins']:
        raise ValueError('no measurable native adjacency improvement')
    out.mkdir(parents=True, exist_ok=False)
    graphics(t, REGION).save(out/'before.png')
    x0,z0,_,_ = REGION
    edits = []
    for j,i in zip(*np.where(before_lo != after_lo)):
        x,z = x0+int(i)*32,z0+int(j)*32
        row,col = address(x,z,0)
        old,new=int(before_lo[j,i]),int(after_lo[j,i])
        assert int(t.blocks[row][col],16)==old
        t.blocks[row][col]=f'{new:x}'
        edits.append([x,z,0,old,new])
    result=extended_raster(t)
    if not np.array_equal(source,result):
        raise ValueError('Worldforge must preserve every collision sample')
    if not np.array_equal(words(t)[1],upper):
        raise ValueError('upper layer changed')
    # Retain exact existing geography and independently check the full-resolution
    # connected TLA interior-ocean boundary. No new or relocated landmass.
    v,k,*_=tla_decode(reference)
    known=np.repeat(np.repeat(k,8,0),8,1)
    basin=interior_basin(v,known,tuple(p+OFFSET for p in ANCHOR))[OFFSET//4:,OFFSET//4:]
    gate=check_regions(result,basin,{'Varethia':REGION})
    if not gate[0]['passes_boundary_gate'] or not gate[0]['passes_buffer_gate']:
        raise ValueError('Varethia fails independent Gaia Falls interior boundary')
    cls,info=canon.classify(reference)
    if not (cls[z0//32:REGION[3]//32,x0//32:REGION[2]//32]==canon.RESERVED).all():
        raise ValueError('Worldforge does not reserve the entire established Varethia rectangle')
    candidate=payload(t.blocks)
    graphics(t, REGION).save(out/'after.png')
    report=dict(tool='Worldforge existing-terrain bridge', upstream_commit='1c081571f79090f4245153701067db47993fb9e0',
                source_sha256=digest(original), candidate_sha256=digest(candidate), reference_sha256=STOCK_TABLE_SHA,
                before=before_quality,after=after_quality,optimization=opt,edits=edits,
                identical_collision_samples=int(source.size),changed_collision_samples=0,unchanged_upper=True,protected_neighbor_islands=True,protected_mountain_cells=True,
                gaia_gate=gate,worldforge_canon_sha256=digest(cls.tobytes()),apojii=info['apojii'],
                scope='Existing Varethia only; native adjacency art refit with collision exact. No Namaris, new land, arbitrary landing, or default enablement.')
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    (out/'blocks.original').write_bytes(original)
    (out/'blocks.candidate').write_bytes(candidate)
    if apply:
        if (target/TABLE).read_bytes()!=original:
            raise ValueError('target changed during refit')
        (target/TABLE).write_bytes(candidate)
    print(json.dumps({k:v for k,v in report.items() if k!='edits'},indent=2))
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--reference',type=Path,required=True,help='pinned standard (unextended) checkout')
    p.add_argument('--target',type=Path,default=ROOT,help='independent extended naval checkout')
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--apply',action='store_true')
    a=p.parse_args()
    if a.target.resolve()!=ROOT:
        p.error('run from the independent naval checkout; target must match its source root')
    run(a.reference,a.target,a.out,a.apply)

if __name__=='__main__':
    main()
