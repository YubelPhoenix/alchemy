"""The weapons found in Nereth, and the spirits their unleashes call (src/battle_anim/called_spirits.c)."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; G = R/'games/tbs'
def t(p): return (G/p).read_text()
def test_unleash_ids_line_up():
    ids = t('include/ability_ids.h'); assert 'ABILITY_UNDYING_GRUDGE = 0x242' in ids
    staging = t('src/battle/ability_staging.c'); body = re.sub(r'//.*|/\*.*?\*/', '', staging[staging.rindex('[] = {')+6:staging.rindex('};')])
    assert len([x for x in body.split(',') if x.strip()]) == 0x242+1
    assert 'BATTLE_ANIM_UNDYING_GRUDGE, // Undying Grudge\n};' in staging
def test_called_spirits_clear_the_field():
    assert re.search(r'abilityId >= ABILITY_UNDYING_GRUDGE && abilityId <= ABILITY_LAST\)\s+plan->staging = STAGING_SUMMON', t('src/battle/battle/turn.c'))
def test_megaera_is_whole():
    from PIL import Image
    assert Image.open(G/'src/graphics/sprite/spr_593.png').size == (32, 32*11) and '#define MEGAERA_PIECES 11' in t('src/battle_anim/called_spirits.c')
def test_art_is_what_the_tool_draws(tmp_path):
    sys.path.insert(0, str(R/'tools/ashfall_devkit/battleforge/arms')); import art
    assert art.header() == t('src/battle_anim/parts/nereth_arms_art.h')
