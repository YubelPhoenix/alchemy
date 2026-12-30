"""Vaelen's guard: Achlys, Lethe, Nemesis (the author, 25 December 2026: "make sure they arent back words and they need movesets")."""
import re, sys
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[2]; SRC = ROOT/'games/tbs/src'
read = lambda p: (ROOT/p).read_text()

def test_each_has_art_a_name_and_a_share():
    party = read('games/tbs/src/game/game/party.c'); po = read('games/tbs/text/en.po'); cache = read('games/tbs/src/system/resource/animdata.s')
    for i, n in enumerate(('Achlys', 'Lethe', 'Nemesis')):
        im = Image.open(SRC/f'graphics/monster/{n.lower()}.png'); assert im.size == (64, 64*18) and all(np.array(im)[k*64:k*64+64].any() for k in range(18))
        assert f'msgctxt "MsgEnemy{n}"\nmsgid "{15567+i}"\nmsgstr "{n}"' in po and f'ResourceId_{n}Sprites, {649+i}\n' in cache and f'}}, // {n}\n' in party
    order = [m for m in re.findall(r'\}, +// (.*)', re.search(r'sNerethShare\[\]\[4\] = \{(.*?)\n\};', party, re.S)[1])]
    assert order[-6:] == ['Achlys', 'Lethe', 'Nemesis', 'Lamp Moth', 'Soot Moth', "the Sepulcher's Royal Sentinel"]    # party.c counts from the end

def test_none_of_them_is_back_to_front():
    """from the front an enemy strikes to the right, from behind to the left: that is where the weapon reaches"""
    a = np.array(Image.open(SRC/'graphics/monster/lethe.png')); blade = lambda k: np.nonzero(np.isin(a[k*64+40:k*64+60], (40, 88, 89, 131)))[1].mean()
    assert blade(8) > 36 and blade(9) < 28                                 # Lethe trails a leg behind her: her red blade tells
    for n in ('achlys', 'nemesis'):
        a = np.array(Image.open(SRC/f'graphics/monster/{n}.png'))
        def reach(k):
            f = a[k*64:k*64+64] > 0; low = f[42:58]; feet = np.nonzero(f[56:].any(0))[0]; x = np.nonzero(low.any(0))[0]; mid = (feet[0]+feet[-1])/2; return x[-1]-mid, mid-x[0]
        r, l = reach(8); assert r > l, (n, 'front', r, l)
        r, l = reach(9); assert l > r, (n, 'back', r, l)

def test_eleven_moves_line_up():
    ids = read('games/tbs/include/ability_ids.h'); names = re.findall(r'ABILITY_((?:ACHLYS|LETHE|NEMESIS)_\w+) = (0x\w+)', ids); assert [int(v, 16) for _, v in names] == list(range(0x24f, 0x25a))
    po = read('games/tbs/text/en.po'); said = re.findall(r'msgctxt "MsgGuard\w+"\nmsgid "(\d+)"\nmsgstr "(.*)"', po)
    assert [int(i) for i, _ in said] == list(range(15570, 15581)) and [t.upper().replace(' ', '_') for _, t in said] == [n.split('_', 1)[1] for n, _ in names]
    stage = [l.split('// ')[1].strip() for l in read('games/tbs/src/battle/ability_staging.c').split('gAbilityAnimations')[1].splitlines() if '// ' in l and 'ANIM' in l]; stage = stage[stage.index('Close Ranks'):][:11]; assert stage == [t for _, t in said]
    assert read('games/tbs/src/window/window/decode.c').count('argument >= ABILITY_ACHLYS_CLOSE_RANKS') == 2

def test_their_groups_can_be_met():
    """a group past FORMATION_COUNT quietly becomes a Vermin"""
    last = re.search(r'#define FORMATION_COUNT \((\w+) \+ 1\)', read('games/tbs/src/battle/battle/formation.c'))[1]; h = read('games/tbs/include/heart_campaign.h'); last = re.search(rf'#define {last} (\w+)', h)[1]; assert int(re.search(rf'#define {last} (\d+)', h)[1]) >= 460

def test_they_stand_as_high_as_menardi_and_keep_their_faces():
    """"they need to repsect the sizes in battle", "vaelin looks very tall", then of the engine's own shrinking "their faces are drooped in qulaity": the art itself is the right height, and the engine draws it as it is"""
    c = read('games/tbs/src/battle/battle/placement.c'); assert not re.search(r'ENEMY_ROW_(ACHLYS|LETHE|NEMESIS|SWORDSWOMAN|MAELIS|VAELEN):', c)
    for n, most in (('achlys', 50), ('lethe', 50), ('nemesis', 50), ('swordswoman', 50), ('maelis', 50), ('vaelen', 54)):
        a = np.array(Image.open(SRC/f'graphics/monster/{n}.png')); y = np.nonzero((a[:64] > 0).any(1))[0]; assert 44 <= y[-1]-y[0]+1 <= most, (n, y[-1]-y[0]+1)
    for n in ('vaelen', 'maelis', 'swordswoman'):
        big = np.array(Image.open(ROOT/f'tools/ashfall_devkit/battleforge/art/full_size/{n}.png'))[:64]; now = np.array(Image.open(SRC/f'graphics/monster/{n}.png'))[:64]
        t, u = np.nonzero(big.any(1))[0][0], np.nonzero(now.any(1))[0][0]; assert (big[t:t+18] == now[u:u+18]).all(), n
