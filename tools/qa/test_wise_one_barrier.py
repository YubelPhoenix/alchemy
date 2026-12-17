"""R579 source-level contracts, separate from native replay."""
import re, subprocess, sys
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
TBS=ROOT/'games/tbs/src'


def test_shell_palette_and_geometry():
    subprocess.run([sys.executable,str(ROOT/'tools/dark_story/build_wise_one_barrier.py'),'--check'],check=True)
    with Image.open(TBS/'graphics/sprite/spr_514.png') as im, Image.open(TBS/'graphics/sprite/spr_252.png') as native:
        assert im.size==(64,64*19)
        assert im.getpalette()[:672]==native.getpalette()[:672]
        assert max(im.tobytes())<=223
        for i in (*range(12), *range(13,19)):
            assert im.crop((0,i*64,64,(i+1)*64)).getbbox()
        assert not im.crop((0,12*64,64,13*64)).getbbox()


def test_shell_animation_and_registration():
    art=TBS/'graphics/sprite'
    rows=(art/'spr_514.tsv').read_text().splitlines()
    assert len(rows)==16
    assert 'frame 12' in rows[7] and 'frame 12' in rows[11]
    assert 'play 1' in rows[9] and 'play 1' in rows[10]
    assert 'frame 13' in rows[3] and 'frame 16' in rows[0]
    assert all('play 3' in rows[i] for i in (12,13))
    assert all('play 0' in rows[i] for i in (14,15))
    for edition in ('sprites','spriteja','spriteit'):
        assert (art/(edition+'.tsv')).read_text().splitlines()[515].startswith('SPR_514\t64\t64')
    assert (art/'layout.tsv').read_text().count('SPR_514')==1


def test_scope_and_meteor_only():
    src=(TBS/'battle/another_vale_battle.c').read_text()
    assert 'if (!AnotherVale_IsBattle() || unitId != FIRST_ENEMY_UNIT)' in src
    assert re.search(r'plan->command == COMMAND_SUMMON &&\s*plan->abilityId == ABILITY_METEOR && AnotherVale_Round\(\) >= ROUND_OFFER',src)
    assert 'AnotherVale_BarrierImpact(targetId, WISE_BARRIER_METEOR)' in src
    assert 'return 1;' in src.split('s32 AnotherVale_AbsorbTarget',1)[1].split('s32 AnotherVale_Finished',1)[0]
    assert 'Unit_GetFar(unitId)->id == ENEMY_ID_FIRST + ENEMY_ROW_WISE_ONE' in (TBS/'battle/battle/motion.c').read_text()
    assert 'Unit_GetFar(unitId)->id == ENEMY_ID_FIRST + ENEMY_ROW_WISE_ONE' in (TBS/'battle_anim/parts/dispatch.c').read_text()


def test_persistent_shell_preserves_body_and_formation_scope():
    src=(TBS/'battle/another_vale_battle.c').read_text()
    assert 'BARRIER_BENDING_REACTION_OFFSET 3' in src
    assert 'BARRIER_CRITICAL_REACTION_OFFSET 5' in src
    assert 'reaction == WISE_BARRIER_PHYSICAL || reaction == WISE_BARRIER_PSYNERGY' in src
    art=TBS/'graphics/sprite'
    with Image.open(art/'spr_514.png') as im:
        intact, bending, critical = (im.crop((0,i*64,64,(i+1)*64)) for i in (0,13,16))
        assert len({c.tobytes() for c in (intact,bending,critical)})==3
    assert 'frame 5' in (art/'spr_512.tsv').read_text().splitlines()[0]
