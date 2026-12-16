"""Worldforge canonical geography: what the 12,288 px extended TBS world may use.

Works on 32 px world cells (384 x 384). TBS (0,0) is TLA (4096,4096), the
registration naval_extended_world already uses. Classes:

  EXTERIOR  beyond Gaia Falls: reached from the TLA map edge without crossing
            land or forbidden blocks. Never usable.
  RIM       Gaia Falls: interior land that touches the exterior.
  LAND      protected canonical land (TBS where TBS is authored, else TLA).
  RESERVED  existing design decisions (Varethia, ...) passed in by the caller.
  SEA       legitimate interior ocean: strict water in TLA (and TBS where authored).
  UNKNOWN   interior cells that are neither strict water nor land (unknown blocks,
            mixed cells). Never treated as free territory.
"""
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import label, binary_dilation, distance_transform_edt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'runner'))
from naval_terrain import Terrain, ROOT  # noqa: E402
from naval_landmass import raster  # noqa: E402
from tla_geography_audit import tla_decode  # noqa: E402

EXTENT = 12288
CELL = 32
N = EXTENT // CELL
TLA_OFFSET = 4096 // CELL
WATER = (1, 2, 3, 4)
WALK = (5, 7, 8)
LANDV = (5, 7, 8, 9, 10, 11, 12, 14, 15)
RIM_CELLS = 24  # the drawn Gaia Falls band is 10-20 cells wide
EXTERIOR, RIM, LAND, RESERVED, SEA, UNKNOWN = range(6)
CLASS_NAMES = ('exterior', 'gaia_falls_rim', 'land', 'reserved', 'sea', 'unknown')
# Measured from the TLA collision render (town grid at the anchor; 2026-12-06).
APOJII_ANCHOR = (10150, 4560)
APOJII_BOX = [9800, 4050, 10700, 4850]
# Existing geographical decisions Worldforge must never overwrite (GPT, 2026-12-06).
DEFAULT_RESERVED = [{'name': 'Varethia', 'rect': [7648, 3296, 9696, 5344]}]


def tla_cells(root=ROOT):
    v, k, g, *_ = tla_decode(root)
    blocks = g.reshape(64, 16, 32, 16).transpose(0, 2, 1, 3).reshape(2, 1024, 16, 16)[0]

    def arrange(q):
        return q.reshape(32, 32, 16, 16).transpose(0, 2, 1, 3).reshape(512, 512)
    omit = arrange(blocks < 0)
    forb = arrange((blocks >= 0) & (((blocks >> 16) & 255) == 255))
    c = v.reshape(512, 8, 512, 8)
    return dict(water=np.isin(c, WATER).all((1, 3)) & ~omit & ~forb,
                zero=(c == 0).all((1, 3)),
                land=np.isin(c, LANDV).any((1, 3)), omit=omit, forb=forb)


def classify(root=ROOT, reserved=DEFAULT_RESERVED, tla=None):
    """Return (classes[384,384], info). info names Apojii and the rim extent."""
    t = tla or tla_cells(root)
    # Forbidden blocks are barriers: the west rim's forbidden squares otherwise leak.
    passable = ~(t['land'] | t['forb'])
    lab, _ = label(passable)
    edge = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    exterior = np.isin(lab, sorted(edge))
    o = TLA_OFFSET
    cls = np.full((N, N), UNKNOWN, np.uint8)
    sea = t['water'][o:, o:].copy()
    land = t['land'][o:, o:].copy()
    # TBS is authoritative inside its own 8192 px grid.
    tb = raster(Terrain(root)).reshape(256, 8, 256, 8)
    sea[:256, :256] &= np.isin(tb, WATER + (6,)).all((1, 3))
    land[:256, :256] |= np.isin(tb, LANDV).any((1, 3))
    cls[sea] = SEA
    cls[land] = LAND
    ext = exterior[o:, o:]
    cls[ext & ~land] = EXTERIOR
    # Gaia Falls rim: interior land within RIM_CELLS of the exterior.
    near = distance_transform_edt(~exterior) <= RIM_CELLS
    rim_full = t['land'] & ~exterior & near
    cls[rim_full[o:, o:]] = RIM
    for r in reserved or []:
        x0, z0, x1, z1 = r['rect']
        cls[z0 // CELL:-(-z1 // CELL), x0 // CELL:-(-x1 // CELL)] = RESERVED
    # Apojii: TLA's easternmost Eastern Sea island group. In collision data its
    # reefs touch the eastern rim cliffs, so it is anchored by measurement and
    # its east edge taken from the land in its box clear of the rim cliffs.
    x0, z0, x1, z1 = APOJII_BOX
    box = np.zeros_like(exterior)
    box[o + z0 // CELL:o + z1 // CELL, o + x0 // CELL:o + x1 // CELL] = True
    ax, az = APOJII_ANCHOR
    assert t['land'][o + az // CELL, o + ax // CELL], 'Apojii anchor is not land'
    zz, xx = np.nonzero(box & t['land'] & (distance_transform_edt(~exterior) > RIM_CELLS + 4))
    info = dict(apojii=dict(cells=int(len(zz)),
                            bbox_px=[int((xx.min() - o) * CELL), int((zz.min() - o) * CELL),
                                     int((xx.max() - o + 1) * CELL), int((zz.max() - o + 1) * CELL)]),
                counts={n: int((cls == i).sum()) for i, n in enumerate(CLASS_NAMES)})
    return cls, info


def load(root=ROOT, cache=None, reserved=DEFAULT_RESERVED):
    """classify() with an optional local npz cache (never commit the cache)."""
    if cache and Path(cache).exists():
        z = np.load(cache, allow_pickle=True)
        return z['cls'], z['info'].item()
    cls, info = classify(root, reserved)
    if cache:
        np.savez_compressed(cache, cls=cls, info=np.array(info, dtype=object))
    return cls, info
