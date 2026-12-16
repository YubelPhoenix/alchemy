"""The stock world map Worldforge learns from.

Worldforge's model and its tests read Angara from the pinned, unextended stock block table (sha256 below). A
development checkout may carry an extended table (Pass 457 does), so the reference is, in order:
  1. ASHFALL_WORLDFORGE_REFERENCE, a checkout whose table is the stock one;
  2. this checkout, when its own table is still stock;
  3. the same pinned stock commit used by CI, exported read-only into a cache folder; legacy stock refs
     are fallbacks when the pinned commit is not available locally.
Each is checked against the pinned hash; nothing is ever written to the working tree.
"""
import hashlib
import os
import subprocess
import tarfile
import io
from pathlib import Path

from naval_terrain import ROOT

STOCK_TABLE_SHA = '61ad41d0264b39342a70a809401c5b3ed5a06a949b3a75aa9a9e6e5eb7fd0697'
TABLE = 'games/tbs/src/map/world/blocks.tsv'
SOURCES = ('games/tbs/src/map', 'games/tla/src/map')
STOCK_COMMIT = '5508cb3c1c23a34a50cf2d2029034721611e309d'
REFS = (STOCK_COMMIT, 'origin/main', 'main')


def is_stock(root):
    p = Path(root) / TABLE
    return p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == STOCK_TABLE_SHA


def _export(ref, dest):
    data = subprocess.run(['git', '-C', str(ROOT), 'archive', '--format=tar', ref, *SOURCES],
                          check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest, filter='data')


def stock_reference():
    env = os.environ.get('ASHFALL_WORLDFORGE_REFERENCE')
    if env:
        if not is_stock(env):
            raise ValueError(f'ASHFALL_WORLDFORGE_REFERENCE={env} does not carry the stock table')
        return Path(env)
    if is_stock(ROOT):
        return ROOT
    errors = []
    for ref in REFS:
        try:
            commit = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--verify', ref + '^{commit}'],
                                    check=True, capture_output=True, text=True).stdout.strip()
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            errors.append(f'{ref}: {e}')
            continue
        dest = Path(os.environ.get('XDG_CACHE_HOME', Path.home() / '.cache')) / 'ashfall-worldforge' / commit
        if not is_stock(dest):
            _export(commit, dest)
        if is_stock(dest):
            return dest
        errors.append(f'{ref} ({commit[:10]}): table is not the pinned stock table')
    raise RuntimeError('Worldforge needs the stock world table: set ASHFALL_WORLDFORGE_REFERENCE or restore the pinned stock commit '
                       '(' + '; '.join(errors) + ')')
