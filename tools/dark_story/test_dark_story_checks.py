"""Runs every tools/dark_story/check_*.py dialogue check as one pytest case each, so all of them run in CI.

Before this, only check_story_contract, check_weyard_layout and check_heart_canon ran; the other checks were
orphaned and 10 had silently gone stale. Stale checks are listed with reasons in tools/known_failures.tsv
(they still run, as xfail) until they are re-targeted or retired.

Checks that read the built ROM get out/tbs-en/tbs-en.gba and are skipped when it has not been built.
"""
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROM = ROOT / 'out/tbs-en/tbs-en.gba'
NEEDS_ROM = {'check_restored_scene_overlays.py': [str(ROM)], 'check_weyard_text_relocation.py': []}
CHECKS = sorted(p.name for p in HERE.glob('check_*.py'))


@pytest.mark.parametrize('name', CHECKS)
def test_dialogue_check(name):
    if name in NEEDS_ROM and not ROM.exists():
        pytest.skip('needs the built English ROM (out/tbs-en/tbs-en.gba)')
    r = subprocess.run([sys.executable, str(HERE / name), *NEEDS_ROM.get(name, [])], cwd=ROOT,
                       capture_output=True, text=True, timeout=300)
    tail = '\n'.join((r.stdout + r.stderr).strip().splitlines()[-6:])
    assert r.returncode == 0, f'{name} failed:\n{tail}'
