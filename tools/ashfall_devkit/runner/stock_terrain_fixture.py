"""Explicit, checksum-pinned stock inputs for historical naval prototype tests.
Never imported by runtime or live-map verification code. The current extended
map must continue to be tested via ExtendedTerrain, not this fixture.
"""
from functools import lru_cache
from pathlib import Path
import hashlib
import os
import subprocess
import tempfile
from naval_terrain import ROOT

STOCK_COMMIT = '16d8766e5e03391f3477e2dd9a3cbda26c115735'
STOCK_TABLE = Path('games/tbs/src/map/world/blocks.tsv')
STOCK_SHA256 = '61ad41d0264b39342a70a809401c5b3ed5a06a949b3a75aa9a9e6e5eb7fd0697'
_STOCK_INPUTS = {
    'games/tbs/src/map/default/metatiles.tsv': '3c3715686650e67f78c9a48231e705c06bdd93a39ae8d1abe66ae3c1ab28a262',
    'games/tbs/src/map/default/collision.txt': 'f2c7656a6349395c7a5ffdc1d81aed1c96736fdb5d3ab747e25071132b85bd5c',
    'games/tbs/src/map/default/tileset_anims.tsv': '49c4ffba98ce1c1380bd1c35a38ba1c702ebb557576696eb0f7293b2df108b1b',
    'games/tbs/src/graphics/world_map/palette_a.png': '8415ccb72df001f7820d34055ff875364201c9cea0afe869fc5e8ae18f9d4d57',
    'games/tbs/src/graphics/world_map/tiles_a.png': '097ccbca47d1202285d84b1776b0d5974d9d8265e730f4724ced1470e814e6e1',
    'games/tbs/src/graphics/world_map/tiles_b.png': '49803e57ee4c4e25ef829eaddef0eafaf588d2ab10db58da31e6cbf5eae94ae8',
    'games/tla/src/map/default/cells.tsv': '4bc1a9476e354be14e640cdeea1d0e46d57428b3eda74bde101e97b6a597c370',
    'games/tla/src/map/default/attributes.tsv': 'a6ad4b77009711146898b1f937c56150d7dd05f6822f51f03ab023096f4189a9',
    'games/tla/src/map/world/blocks.tsv': 'db89358d51e6f7d8252176e63b06d2d0e102e8600cc7a355f19f2e21f5c0fc95',
    'games/tla/src/graphics/world_map/palette_a.png': 'fa38b3ee75fd47f622920d1c6d1612d0310df73a017d341d732e13f8de21496a',
    'games/tla/src/graphics/world_map/tiles_a1.png': 'c5519153a8b94a25b16f5e78790cf6bfa4620adeed1f62f299fddb65b9b94d39',
    'games/tla/src/graphics/world_map/tiles_a2.png': 'e2ec68ca90ee95f52bc848d63dcaf5763c4dc1bee01507fbfcb3dbf7d8aef2e6',
}

def _checked(path, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'not the pinned historical terrain input: {path}')
    return data

@lru_cache(maxsize=1)
def stock_root():
    """Return a test-only source tree with the original 320-row table.
    No checkout, mutation of the project, fallback in Terrain or skipped tests.
    """
    override = os.environ.get('ASHFALL_NAVAL_PRISTINE_ROOT')
    if override:
        root = Path(override).resolve()
        _checked(root / STOCK_TABLE, STOCK_SHA256)
        for path, digest in _STOCK_INPUTS.items():
            _checked(root / path, digest)
        return root
    # Keep the temporary directory alive for the process. Use a sparse read-only
    # view of the pinned source inputs, independent of current terrain assets.
    global _temp
    _temp = tempfile.TemporaryDirectory(prefix='ashfall-stock-nav-')
    root = Path(_temp.name)
    stock = subprocess.check_output(['git', 'show', f'{STOCK_COMMIT}:{STOCK_TABLE.as_posix()}'], cwd=ROOT)
    if hashlib.sha256(stock).hexdigest() != STOCK_SHA256 or len(stock.splitlines()) != 320:
        raise ValueError('pinned stock table checksum or dimensions changed')
    for path, digest in _STOCK_INPUTS.items():
        data = subprocess.check_output(['git', 'show', f'{STOCK_COMMIT}:{path}'], cwd=ROOT)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f'pinned historical input changed: {path}')
        dest = root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        dest.chmod(0o444)
    # The existing prototype manifest is checked against the regenerated output.
    manifest = Path('tools/ashfall_devkit/runner/data/pass415_continents.json')
    dest = root / manifest
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.symlink_to(ROOT / manifest)
    target = root / STOCK_TABLE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(stock)
    target.chmod(0o444)
    return root
