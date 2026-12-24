"""Every enemy breathes while it waits (the author, 23 December 2026): its idle animation has at least two pictures, clearly different, seen from before and behind."""
import re
from pathlib import Path
import numpy as np
from PIL import Image
G = Path(__file__).resolve().parents[2]/'games/tbs/src'; M = G/'graphics/monster'

def test_every_enemy_breathes():
    art = dict(re.findall(r'Monster_(\w+?)Sprites:\n\t\.incbin "games/tbs/src/graphics/monster/(\w+)\.frames', '\n'.join(p.read_text() for p in M.glob('*.s')))); seen = 0
    for name, n in re.findall(r'ResourceId_(\w+?)Sprites, (\d+)', (G/'system/resource/animdata.s').read_text()):
        script = G/f'graphics/sprite/spr_{n}.tsv'
        if name not in art or not script.exists(): continue
        a = np.asarray(Image.open(M/f'{art[name]}.png')); f = a.reshape(-1, a.shape[1], a.shape[1]); idle = script.read_text().split('\n')[1]; ks = sorted({int(v) for v in re.findall(r'frame (\d+)', idle)}); body = (f[ks[0]] > 0).sum()
        assert len(ks) > 1 and idle.rstrip().endswith('loop'), name
        assert max((f[ks[0]] != f[k]).sum() for k in ks[1:]) > .1*body, name
        low = f.shape[1]*5//8                                                 # not only from the belt up (the author): hips, legs and cloth too, before and behind
        if name in ('Corvus', 'SaltWarden', 'Maelis', 'Vaelen', 'Swordswoman'):
            assert all(max((f[ks[0]+b][low:] != f[k+b][low:]).sum() for k in ks[1:]) > .12*(f[ks[0]+b][low:] > 0).sum() for b in (0, 1)), name
        seen += 1
    assert seen > 75

def test_corvus_rises_and_falls_and_his_staff_with_him():
    f = np.asarray(Image.open(M/'corvus.png')).reshape(-1, 64, 64); head = [int(np.nonzero(f[k][:, 26:42].any(1))[0][0]) for k in (0, 2, 4)]
    lamp = [int(np.nonzero(f[k][:, 8:15].any(1))[0][0]) for k in (0, 2, 4)]
    assert head == [head[0], head[0]+1, head[0]+2] and lamp == [lamp[0], lamp[0]+1, lamp[0]+2]
    assert (f[0][23:29, 8:15] > 0).sum() > 30                          # a closed hand round the staff
