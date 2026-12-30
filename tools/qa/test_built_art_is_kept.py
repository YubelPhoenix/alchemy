"""The official build draws some battle sheets again from their sources. What was changed by hand since must be in those sources, or the players see the old picture
(Heart, struck: right in every practice build and wrong in every official one; the author, 30 December 2026: "you never switched hearts damaged sprite. she is still using her old one")."""
import subprocess, sys
from pathlib import Path
import numpy as np
import pytest
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]; G = ROOT/'games/tbs/src/graphics'
MADE = {'build_heart_art': ('monster/purple_beast', 'ui/icons/icon_66'), 'build_ash_jenna_art': ('monster/slime',), 'build_ash_jenna_overworld': ('sprite/spr_094',), 'build_sarah_art': ('monster/sarah', 'ui/icons/icon_68'), 'build_sarah_overworld': ('sprite/spr_129',)}


@pytest.mark.parametrize('script', sorted(MADE))
def test_the_build_draws_what_is_kept(script):
    files = [G/f'{n}.png' for n in MADE[script]]; kept = [(f, f.read_bytes()) for f in files]; seen = [np.array(Image.open(f).convert('RGB')) for f in files]
    try:
        subprocess.run([sys.executable, f'tools/dark_story/{script}.py'], cwd=ROOT, check=True, capture_output=True)
        for f, a in zip(files, seen): assert (np.array(Image.open(f).convert('RGB')) == a).all(), f.name
    finally:
        for f, b in kept: f.write_bytes(b)
