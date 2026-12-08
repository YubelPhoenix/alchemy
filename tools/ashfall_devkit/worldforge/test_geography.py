"""Tests for the Angara reference model and continental geography (native.py, geography.py)."""
import os
import sys
from pathlib import Path
import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'runner'))
from native import Angara, CLASSES, MOUNTAIN, RIVER, LAKE, BEACH, SAND, FOREST, OCEAN, SHALLOWS, BRIDGE, PLACEHOLDER  # noqa: E402
from reference import stock_reference  # noqa: E402
from geography import synthesize, Quilter, class_shares, noise  # noqa: E402


@pytest.fixture(scope='module')
def angara():
    from naval_terrain import Terrain, ROOT
    from coast import NativeModel
    t = Terrain(stock_reference())
    return Angara(t, NativeModel(t))


def disk(n=60, r=24):
    zz, xx = np.ogrid[:n, :n]
    return (zz - n / 2) ** 2 + (xx - n / 2) ** 2 <= r * r


def test_angara_vocabulary_is_complete_and_excludes_placeholders(angara):
    assert angara.stats['stacks_used'] > 5000                 # single-use native stacks are kept
    fills = np.isin(angara.lo, PLACEHOLDER) & (angara.up == 0xc80)
    # Isolated native uses of these words are legitimate; the large unfinished fills are not authentic.
    assert angara.count[:, fills].sum() < 0.03 * angara.count.sum()
    q = Quilter(angara)
    share = np.isin(q.win_ix, np.where(fills)[0]).mean((1, 2))
    assert share.max() < 0.6     # no copyable patch is mostly fill (native interior grass uses 0x1b at ~55%)
    assert 0.45 < angara.stats['upper_layer_share_of_land'] < 0.65


def test_angara_classes_are_geographic(angara):
    s = angara.stats['class_share_of_land']
    # 0.355 with the engine's distinct upper collision bank (GPT, Pass 457); 0.33 with the old shared bank.
    assert 0.2 < s['mountain'] < 0.4 and 0.4 < s['grass'] < 0.65 and s['river_and_lake_per_land'] > 0.1
    assert (angara.cls == LAKE).sum() > 50                     # the central Angara lake


def test_synthesis_is_reproducible_and_coherent():
    land = disk()
    a, b = synthesize(land, seed=3), synthesize(land, seed=3)
    assert (a == b).all()
    assert not (a == synthesize(land, seed=4)).all()
    sh = class_shares(a)
    assert 0.12 < sh['mountain'] < 0.32 and sh['forest'] > 0.08 and sh['river_and_lake_per_land'] > 0.02
    # land stays land and sea stays sea
    assert not np.isin(a[~land], (MOUNTAIN, FOREST, BEACH, SAND)).any()


def test_mountains_form_ranges_not_one_mass():
    from scipy.ndimage import label, binary_erosion
    g = synthesize(disk(80, 34), seed=1)
    mt = g == MOUNTAIN
    comps, n = label(mt, structure=np.ones((3, 3)))
    assert n >= 2                                               # several chains, broken by passes
    # elongated: most mountain cells are within one cell of a non-mountain cell (no solid block)
    core = binary_erosion(mt, iterations=2)
    assert core.sum() < 0.35 * mt.sum()


def test_rivers_reach_the_sea_and_avoid_mountains():
    from scipy.ndimage import label, binary_dilation
    g = synthesize(disk(80, 34), seed=2)
    riv = np.isin(g, (RIVER, LAKE, BRIDGE))
    assert not (riv & (g == MOUNTAIN)).any()
    comps, n = label(riv)
    sea = np.isin(g, (OCEAN, SHALLOWS))
    reach = {c for c in np.unique(comps[binary_dilation(sea) & riv]) if c}
    assert n and len(reach) / n >= 0.6                          # most river systems drain to the sea


def test_beaches_have_depth():
    from scipy.ndimage import distance_transform_edt
    land = disk(80, 34)
    g = synthesize(land, seed=5)
    sandy = np.isin(g, (BEACH, SAND))
    depth = distance_transform_edt(land)[sandy]
    assert sandy.sum() > 40 and depth.max() >= 3                # sand runs back from the waterline


def test_quilting_copies_native_patches(angara):
    q = Quilter(angara)
    g = synthesize(disk(48, 18), seed=0)
    lo, up, cur = q.tile(g, seed=0)
    n, share = q.nonnative(cur)
    assert share < 0.25
    land = ~np.isin(g, (OCEAN, SHALLOWS))
    assert ((up != 0xc80) & land).sum() / land.sum() > 0.3      # the upper layer is used


def test_repair_and_passes_make_one_walkable_continent(angara):
    from geography import repair, link_passes, neutral_encounters, traversal, REGION_BITS, stack_kind, needed_kind
    q = Quilter(angara)
    g = synthesize(disk(64, 26), seed=1)
    lo, up, cur = q.tile(g, seed=1)
    seams0 = q.seams(cur)[1]
    land4 = np.repeat(np.repeat(~np.isin(g, (OCEAN, SHALLOWS)), 8, 0), 8, 1)
    from geography import coast, shelf
    _, _, cur, frozen, cinfo = coast(angara, g, cur.copy(), land4)
    assert cinfo['shoreline_match'] > 0.9                       # the drawn shore follows the 4 px design
    _, _, cur, fz, _ = shelf(angara, g, cur, land4, frozen=frozen, seed=1)
    lo, up, cur, info = repair(angara, g, cur, frozen=frozen | fz)
    assert q.seams(cur)[1] < seams0                             # visible seams fall
    from geography import detail
    s1 = q.seams(cur)[1]
    lo, up, cur, rep = detail(angara, g, cur, frozen=frozen | fz, seed=1)
    assert rep['grass']['after'] >= rep['grass']['before']      # more upper-layer art on open ground
    assert q.seams(cur)[1] <= s1 + 0.01                         # without new seams
    # The engine's collision kind matches the geography: rivers are water, ranges block, bridges walk.
    kind, need = stack_kind(angara)[cur], needed_kind(g)
    land = ~np.isin(g, (OCEAN, SHALLOWS))
    assert (kind == need)[land].mean() > 0.97
    lo, up, g2, cur, passes = link_passes(angara, g, cur)
    tr = traversal(angara, g2, lo, up)
    assert tr['cut_off_regions'] == 0 and tr['main_region_share'] > 0.97
    assert tr['bridges_walkable'] > 0.6 and tr['mountains_blocking'] > 0.8
    assert tr['landings_on_main'] > 0.9 * tr['landings']
    lo = neutral_encounters(lo)
    assert not (lo.astype(np.int64) & REGION_BITS).any()       # no encounter region inherited from Angara



def test_varethia_candidate_keeps_coast_and_registered_points(tmp_path):
    from naval_terrain import ROOT
    import varethia
    rep = varethia.run(stock_reference(), ROOT, tmp_path / 'v', seed=0)
    assert all(p['ok'] and p['collision_unchanged'] for p in rep['registered_points'].values())
    assert rep['gaia_gate'][0]['passes_boundary_gate'] and rep['gaia_gate'][0]['passes_buffer_gate']
    assert rep['varethia_cut_off_regions'] == 0
    assert rep['traversal_after']['landings'] == rep['traversal_before']['landings']   # every beach landing kept
    assert rep['encounter_regions_after'] == [0]
    assert (tmp_path / 'v' / 'blocks.candidate').read_bytes() != (ROOT / varethia.TABLE).read_bytes()
