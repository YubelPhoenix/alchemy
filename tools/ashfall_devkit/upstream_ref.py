#!/usr/bin/env python3
"""Pinned, read-only checkout of upstream Alchemy (PascalPixel/alchemy) for reference.

    python3 tools/ashfall_devkit/upstream_ref.py [--dir DIR]      create or verify the checkout
    python3 tools/ashfall_devkit/upstream_ref.py --path           print the checkout path (for other tools)

Upstream re-rooted its history, so it shares no commit with this repository and is never merged here. The
checkout lives outside this repository (default: a sibling folder `alchemy-upstream-ref`), detached at PINNED,
and is only read: by people studying The Lost Age's C sources, and later by tools that read its maps. This
script refuses to use a checkout at any other commit or with local changes. See docs/upstream-reference.md.
"""
import argparse
import subprocess
import sys
from pathlib import Path

URL = 'https://github.com/PascalPixel/alchemy.git'
PINNED = 'd2b512611d2aeab7a6ab097ba8372799513cb9f7'   # upstream main, 2026-12-05: TBS and TLA fully matching C
ROOT = Path(__file__).resolve().parents[2]
DEFAULT = ROOT.parent / 'alchemy-upstream-ref'


def git(d, *args, check=True):
    return subprocess.run(['git', '-C', str(d), *args], check=check, capture_output=True, text=True).stdout.strip()


def ensure(d):
    if not (d / '.git').exists():
        subprocess.run(['git', 'clone', '--no-checkout', '--filter=blob:none', URL, str(d)], check=True)
    if git(d, 'rev-parse', 'HEAD', check=False) != PINNED:
        if not git(d, 'cat-file', '-t', PINNED, check=False):
            git(d, 'fetch', '--quiet', 'origin', PINNED)
        git(d, 'checkout', '--quiet', '--detach', PINNED)
    return verify(d)


def verify(d):
    head = git(d, 'rev-parse', 'HEAD')
    if head != PINNED:
        sys.exit(f'{d}: at {head[:10]}, not the pinned {PINNED[:10]}')
    if git(d, 'status', '--porcelain'):
        sys.exit(f'{d}: has local changes; the reference must stay exactly as upstream published it')
    return d


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--dir', type=Path, default=DEFAULT)
    p.add_argument('--path', action='store_true', help='verify and print the path only')
    a = p.parse_args()
    d = verify(a.dir) if a.path else ensure(a.dir)
    print(d if a.path else f'upstream reference: {d} at {PINNED[:10]} (clean)')


if __name__ == '__main__':
    main()
