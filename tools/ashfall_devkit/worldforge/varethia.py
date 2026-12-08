#!/usr/bin/env python3
"""Worldforge continental terrain for the established Varethia: a candidate, never applied by default.

Varethia is already in play (Port Veylan, its east dock, beach landings anywhere on its coast, registered
voyage fixtures), so this keeps every word of the coast and everything near a registered point exactly as it
is, and redraws only the interior with the Namaris pipeline: ranges, winding rivers, woodland with clearings,
paths, native quilting, seam repair, 4 px passes and upper-layer detail.

Collision-exact: every cell within `--coast` cells of a cell holding any sea or non-Varethia sample
(coastline, beaches, approaches, moorings; beach landings probe 24 px inland) keeps its exact 4 px collision
and may only swap to a native stack with identical collision. Word for word: every cell within `--radius`
cells of a registered coordinate, and neighbouring islands. Checks: those words, and all protected collision,
unchanged; nothing outside the Varethia rectangle changed; registered points
walkable and joined to the main region; the independent Gaia Falls interior-basin gate (GPT's) passes.
Writes before/after pictures, a report and blocks.candidate. --apply is GPT's and Raven's step, not here.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import label, binary_dilation

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'runner')]
import canon  # noqa: E402
from native import Angara, stack_pixels, EMPTY_UP, CLASSES  # noqa: E402
from coast import NativeModel, render_words  # noqa: E402
from geography import (synthesize, Quilter, repair, link_passes, detail, traversal, collision_4px, stack_class,  # noqa: E402
                       neutral_encounters, WALK_CODES, _join_cost)
from naval_extended_world import ExtendedTerrain, ROOT, TABLE, address, payload  # noqa: E402
from naval_extended_overview import extended_raster  # noqa: E402
from naval_gaia_boundary import REGIONS, OFFSET, ANCHOR, interior_basin, check_regions  # noqa: E402
from naval_continents import graphics  # noqa: E402
from tla_geography_audit import tla_decode  # noqa: E402
from reference import stock_reference  # noqa: E402

REGION = REGIONS['Varethia']
# Registered coordinates (world px): Port Veylan entrance 105, its east dock, GPT's refitted-beach fixtures.
REGISTERED = {'port_veylan_entrance': (7912, 3928), 'east_dock_water': (7888, 3928),   # the berth is water
              'beach_east': (9490, 4650), 'beach_south': (8410, 5147), 'beach_north': (9079, 3473)}


def digest(b):
    return hashlib.sha256(b).hexdigest()


def extend_vocab(A, lo, up):
    """Add Varethia's words that Angara never uses as stacks that are known (art, collision, joins) but never
    chosen: protected cells keep them and their neighbours can still be matched to them."""
    new = sorted({(int(a), int(b)) for a, b in zip(lo.ravel(), up.ravel())} - set(A.index))
    if not new:
        return 0
    nl = np.array([a for a, _ in new], A.lo.dtype)
    nu = np.array([b for _, b in new], A.up.dtype)
    px = stack_pixels(A._terrain, nl, nu)
    k0, n = A.k, len(new)
    A.lo, A.up = np.concatenate([A.lo, nl]), np.concatenate([A.up, nu])
    A.desc = np.concatenate([A.desc, px.reshape(n, 4, 4, 4, 4, 3).mean((2, 4)).reshape(n, -1)])
    for key, part in (('l', px[:, :, :2]), ('r', px[:, :, -2:]), ('t', px[:, :2, :]), ('b', px[:, -2:, :])):
        A.edge[key] = np.concatenate([A.edge[key], part.reshape(n, -1)])
    A.count = np.concatenate([A.count, np.zeros((A.count.shape[0], n))], 1)
    A.used = np.concatenate([A.used, np.zeros(n, bool)])
    A.h = np.pad(A.h, ((0, n), (0, n)))
    A.v = np.pad(A.v, ((0, n), (0, n)))
    A.k = k0 + n
    for i, kv in enumerate(new):
        A.index[kv] = k0 + i
    for cache in ('_kind', '_sides', '_water8', '_light8'):
        setattr(A, cache, None)
    return n


def refit_ring(A, cur, ring, rounds=3, upper_bonus=0.02):
    """Coastal cells keep their exact 4 px collision (so beach landings, approaches and moorings behave
    identically) but may take any native stack with that same collision whose art joins its neighbours better,
    preferring upper-layer detail: GPT's collision-exact refit rule, applied to the ring Worldforge protects."""
    from native import cell_collision
    col = cell_collision(A._terrain, A.lo[None], A.up[None])[0].reshape(A.k, -1)
    keys = {}
    for i in np.where(A.used)[0]:
        keys.setdefault(col[i].tobytes(), []).append(i)
    has_up = A.up != EMPTY_UP
    changed = 0
    h, w = cur.shape
    for _ in range(rounds):
        moved = 0
        for parity in (0, 1):
            zs, xs = np.where(ring & (((np.arange(h)[:, None] + np.arange(w)[None]) % 2) == parity))
            for z, x in zip(zs, xs):
                cand = np.array(sorted(set(keys.get(col[cur[z, x]].tobytes(), [])) | {int(cur[z, x])}))
                if len(cand) < 2:
                    continue
                cost = _join_cost(A, cur, z, x, cand) - upper_bonus * has_up[cand]
                best = cand[int(np.argmin(cost))]
                if best != cur[z, x]:
                    cur[z, x] = best
                    moved += 1
        changed += moved
        if not moved:
            break
    return cur, dict(cells=int(ring.sum()), changed=int(changed))


def run(reference, target, out, seed=0, coast=1, radius=3):
    t_ref = canon.Terrain(reference)
    A = Angara(t_ref, NativeModel(t_ref))
    t = ExtendedTerrain(target, block_rows=656)
    original = payload(t.blocks)
    if original != (target / TABLE).read_bytes():
        raise ValueError('noncanonical table serialization')
    source = extended_raster(t)
    x0, z0, X, Z = REGION
    h, w = (Z - z0) // 32, (X - x0) // 32
    lo0 = np.array([[t.cell(x, z, 0) for x in range(x0, X, 32)] for z in range(z0, Z, 32)], np.int64)
    up0 = np.array([[t.cell(x, z, 1) for x in range(x0, X, 32)] for z in range(z0, Z, 32)], np.int64)
    local = source[z0 // 4:Z // 4, x0 // 4:X // 4]
    land = np.isin(local, (5, 7, 8, 9, 10, 11, 12, 14, 15))
    lab, n = label(land)
    sizes = np.bincount(lab.ravel())
    sizes[0] = 0
    main = lab == sizes.argmax()
    cell_any = lambda g: g.reshape(h, 8, w, 8).any((1, 3))
    cell_all = lambda g: g.reshape(h, 8, w, 8).all((1, 3))
    # Protected: the coastal ring (any non-main sample), registered points, other islands.
    protected = binary_dilation(cell_any(~main), iterations=coast) | ~cell_all(main)
    registered = np.zeros_like(protected)
    for x, z in REGISTERED.values():
        cz, cx = (z - z0) // 32, (x - x0) // 32
        registered[max(cz - radius, 0):cz + radius + 1, max(cx - radius, 0):cx + radius + 1] = True
    island = cell_any(binary_dilation(land & ~main, iterations=16))     # neighbouring islands and their water
    protected |= registered
    added = extend_vocab(A, lo0, up0)
    orig = np.array([[A.index[(int(a), int(b))] for a, b in zip(ra, rb)] for ra, rb in zip(lo0, up0)])
    # Geography on the whole island (so ranges and rivers make sense), drawn only inside.
    L = cell_all(main) | (cell_any(main) & ~protected)
    cls = synthesize(L, cell_any(np.isin(local, (14, 15)) & main), cell_any((local == 9) & main), seed=seed)
    sc = stack_class(A)
    cls = np.where(protected, sc[orig], cls).astype(cls.dtype)     # the coast keeps its own classes
    q = Quilter(A)
    _, _, cur = q.tile(cls, seed=seed)
    cur = np.where(protected, orig, cur)
    before_tr = traversal(A, sc[orig], lo0, up0)
    lo1, up1, cur, rinfo = repair(A, cls, cur, frozen=protected)
    other = binary_dilation(land & ~main, iterations=2)                 # neighbouring islands stay apart
    lo1, up1, cls, cur, linfo = link_passes(A, cls, cur, frozen=protected, ignore=other, rounds=16)
    lo1, up1, cur, dinfo = detail(A, cls, cur, frozen=protected, seed=seed)
    ring = protected & ~registered & ~island & cell_any(main)
    cur, ringinfo = refit_ring(A, cur, ring)
    lo1, up1 = A.lo[cur], A.up[cur]
    # Redrawn cells take the provisional neutral encounter region (0), as Varethia's cells already have.
    lo1 = np.where(protected & ~ring, lo1, neutral_encounters(lo1))
    after_tr = traversal(A, cls, lo1, up1)
    # Gates.
    fixed = protected & ~ring
    if not (np.array_equal(lo1[fixed], lo0[fixed]) and np.array_equal(up1[fixed], up0[fixed])):
        raise ValueError('a protected word changed')
    col0, col1 = collision_4px(A, lo0, up0), collision_4px(A, lo1, up1)
    p4 = np.repeat(np.repeat(protected, 8, 0), 8, 1)
    if not np.array_equal(col0[p4], col1[p4]):
        raise ValueError('protected collision changed')
    walk = np.isin(col1, WALK_CODES)
    wl, _ = label(walk)
    mainw = np.bincount(wl.ravel())
    mainw[0] = 0
    mainw = mainw.argmax()
    points = {}
    for name, (x, z) in REGISTERED.items():
        sz, sx = (z - z0) // 4, (x - x0) // 4
        expect_water = name == 'east_dock_water'
        ok = (not walk[sz, sx]) if expect_water else (walk[sz, sx] and wl[sz, sx] == mainw)
        points[name] = dict(expected='water' if expect_water else 'walkable, main region', ok=bool(ok),
                            collision_unchanged=bool(col0[sz, sx] == col1[sz, sx]))
    if not all(p['ok'] and p['collision_unchanged'] for p in points.values()):
        raise ValueError(f'registered point check failed: {points}')
    # Cut-off land on Varethia itself (the neighbouring island is separate by design).
    mine = walk & ~other
    sizes = np.bincount(wl[mine], minlength=wl.max() + 1)
    sizes[0] = 0
    varethia_cut = [int(v) for i, v in enumerate(sizes) if i and i != mainw and v >= 64]
    edits = []
    for j, i in zip(*np.where((lo1 != lo0) | (up1 != up0))):
        x, z = x0 + int(i) * 32, z0 + int(j) * 32
        for layer, a, b in ((0, lo0, lo1), (1, up0, up1)):
            if a[j, i] != b[j, i]:
                row, col = address(x, z, layer)
                if int(t.blocks[row][col], 16) != int(a[j, i]):
                    raise ValueError(f'table disagrees at {x},{z} layer {layer}')
                t.blocks[row][col] = f'{int(b[j, i]):x}'
                edits.append([x, z, layer, int(a[j, i]), int(b[j, i])])
    result = extended_raster(t)
    outside = np.ones(result.shape, bool)
    outside[z0 // 4:Z // 4, x0 // 4:X // 4] = False
    if not np.array_equal(source[outside], result[outside]):
        raise ValueError('collision changed outside Varethia')
    v, k, *_ = tla_decode(reference)
    known = np.repeat(np.repeat(k, 8, 0), 8, 1)
    basin = interior_basin(v, known, tuple(p + OFFSET for p in ANCHOR))[OFFSET // 4:, OFFSET // 4:]
    gate = check_regions(result, basin, {'Varethia': REGION})
    candidate = payload(t.blocks)
    out.mkdir(parents=True, exist_ok=False)
    render_words(t_ref, lo0, up0, scale=2).save(out / 'varethia-before.png')
    render_words(t_ref, lo1, up1, scale=2).save(out / 'varethia-after.png')
    (out / 'blocks.original').write_bytes(original)
    (out / 'blocks.candidate').write_bytes(candidate)
    landc = L & ~protected
    report = dict(
        tool='Worldforge Varethia continental candidate', seed=seed, region=list(REGION),
        source_sha256=digest(original), candidate_sha256=digest(candidate),
        reference_table_sha256=digest((reference / 'games/tbs/src/map/world/blocks.tsv').read_bytes()),
        protected_cells=int(protected.sum()), redrawn_cells=int(landc.sum()), edited_words=len(edits),
        foreign_words_kept=added, registered_points=points, gaia_gate=gate,
        varethia_cut_off_regions=len(varethia_cut), varethia_cut_off_samples=int(sum(varethia_cut)),
        protected_collision_unchanged=True, outside_region_unchanged=True,
        repair=rinfo, passes=linfo, detail=dinfo, coastal_ring_refit=ringinfo,
        words_unchanged_near_registered_points=True, traversal_before=before_tr, traversal_after=after_tr,
        interior_class_share={CLASSES[c]: round(float((cls[landc] == c).mean()), 3) for c in np.unique(cls[landc])},
        upper_layer_share_interior=dict(before=round(float((up0[landc] != EMPTY_UP).mean()), 3),
                                        after=round(float((up1[landc] != EMPTY_UP).mean()), 3)),
        encounter_regions_after=sorted({int(r) for r in np.unique((lo1 >> 24) & 0x7f)}),
        scope='Candidate only: interior of the established Varethia redrawn; coast, landings, moorings, Port '
              'Veylan and registered fixtures word-for-word unchanged. Not applied; native mGBA checks are GPT\'s.')
    (out / 'report.json').write_text(json.dumps(report, indent=1) + '\n')
    (out / 'edits.json').write_text(json.dumps(edits) + '\n')
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--reference', type=Path, default=None, help='stock-table checkout (default: main from Git)')
    p.add_argument('--target', type=Path, default=ROOT, help='extended naval checkout (this one)')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--coast', type=int, default=1, help='collision-exact cells inland from the coast (beach probes reach 24 px)')
    p.add_argument('--radius', type=int, default=3, help='protected cells around each registered point')
    a = p.parse_args()
    rep = run(a.reference or stock_reference(), a.target, a.out, a.seed, a.coast, a.radius)
    print(json.dumps({k: v for k, v in rep.items() if k not in ('traversal_before',)}, indent=1))


if __name__ == '__main__':
    main()
