"""The weapons found in Nereth, and the spirits their unleashes call (src/battle_anim/called_spirits.c)."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parents[2]; G = R/'games/tbs'
def t(p): return (G/p).read_text()
def test_unleash_ids_line_up():
    """each unleash has its number, its record, its animation and its name, in one order"""
    ids = t('include/ability_ids.h'); mine = []                       # some have their number written, the rest are one more than the last
    for k, v in re.findall(r'^  ABILITY_(\w+)(?: = (0x\w+))?,', '  '+ids[ids.index('ABILITY_UNDYING_GRUDGE'):], re.M): mine.append((k, int(v, 16) if v else mine[-1][1]+1))
    n = 0x242+len(mine); assert [v for _, v in mine] == list(range(0x242, n)) and f'ABILITY_LAST = ABILITY_{mine[-1][0]}' in ids
    staging = t('src/battle/ability_staging.c'); body = re.sub(r'//.*|/\*.*?\*/', '', staging[staging.rindex('[] = {')+6:staging.rindex('};')]); assert len([x for x in body.split(',') if x.strip()]) == n
    assert re.findall(r'BATTLE_ANIM_(\w+), // ', staging.split('// Lights Out')[0])[-9:-2] == ['UNDYING_GRUDGE', 'WEIGHT_OF_GUILT', 'WEIGHT_OF_GUILT', 'BONE_CHARGE', 'IMPACT', 'BONE_CHARGE', 'LAST_FARE']      # Thread of Life borrows Zagan's until Coatlicue is drawn; no item has it yet. Saltmaw's moves borrow theirs
    a = t('src/game/abilities.c'); assert len(re.findall(r'\n    \{', a.split('[] = {', 1)[1])) == n
    names = re.findall(r'msgctxt "Msg(?:Unleash|Saltmaw|Dresk|Keeper|Moth)(\w+)"\nmsgid "(\d+)"\nmsgstr "(.*)"', t('text/en.po')); names = [x for x in names if 15099 <= int(x[1]) < 16687 and x[0] != 'Relieved']; assert [int(i) for _, i, _ in names] == [*range(15099, 15105), *range(15340, 15344), *range(15445, 15448)] and [x.upper().replace(' ', '_') for _, _, x in names] == [k.replace('SALTMAW_', '').replace('DRESK_', '').replace('MOTH_', '').replace('KEEPER_BORE', 'BORE_THROUGH') for k, _ in mine[:[k for k, _ in mine].index('UNDERTOW_THREE_JAWS')] if not k.startswith(('MAKARIA', 'KERES', 'MELINOE', 'ALECTO', 'ACHLYS_', 'LETHE_', 'NEMESIS_', 'SOLDIER_'))]      # the guard's: test_vaelens_guard.py
def test_called_spirits_clear_the_field():
    assert re.search(r'abilityId >= ABILITY_UNDYING_GRUDGE && abilityId <= ABILITY_LAST &&\s+\(abilityId < ABILITY_SALTMAW_BRINE_BREATH \|\| abilityId > ABILITY_KEEPER_BORE\) &&\s+\(abilityId < ABILITY_MOTH_LAMP_DIVE \|\| \(abilityId >= ABILITY_LONG_KICK && abilityId < ABILITY_LAVA_SLAM\)\)\)\s+plan->staging = STAGING_SUMMON', t('src/battle/battle/turn.c'))
def test_megaera_is_whole():
    from PIL import Image
    assert Image.open(G/'src/graphics/sprite/spr_593.png').size == (32, 32*11) and '#define MEGAERA_PIECES 11' in t('src/battle_anim/called_spirits.c')
def test_art_is_what_the_tool_draws(tmp_path):
    sys.path.insert(0, str(R/'tools/ashfall_devkit/battleforge/arms')); import art
    assert art.header() == t('src/battle_anim/parts/nereth_arms_art.h')
def test_every_nereth_weapon_is_swung():
    """A weapon the kind list lacks is swung as an empty hand's; one with a picture of its own has twenty frames like the rest."""
    from PIL import Image
    kinds = t('src/battle/battle_vars.s'); items = {k: int(v, 16) for k, v in re.findall(r'ITEM_(\w+) = (0x\w+), ///< Ashfall: found in Nereth', t('include/item_ids.h'))}; assert items
    for k, v in items.items(): assert re.search(rf'0x0[0-9a-f]{{3}}', kinds) and any(int(x, 16) & 0x1ff == v for x in re.findall(r'0x([0-9a-f]{4})\b', kinds[kinds.index('gBattleUnit_WeaponKinds:'):kinds.index('0xffff @')])), k
    own = re.findall(r'\{ITEM_\w+, \w+, (SPRITE_\w+)\}', t('src/battle/battle/sprites.c')); ids = t('include/sprite_ids.h'); assert own
    for n in own: assert Image.open(G/f"src/graphics/sprite/spr_{int(re.search(n+r' = (0x\w+)', ids).group(1), 16)}.png").size == (64, 1280)
def test_mia_stands_ready_with_a_sword():
    p = re.sub(r'\s+', ' ', t('src/battle/battle/placement.c')); i = p.index('sprite = SPRITE_MIA_WITH_SWORD;'); assert 'classId == MIA && (weaponSprite == SPRITE_MIA_SWORD ||' in p[i-300:i] and 'actor->resource = sprite;' in p[i:i+80]
    own = re.findall(r'\{ITEM_(\w+), (\w+),', t('src/battle/battle/sprites.c')); assert {u for k, u in own if k == 'MOON_SWORD'} == {'ISAAC', 'GARET', 'MIA'}
def test_brenna_makes_one_of_each():
    """twelve materials, twelve weapons in the same order, each with an unleash of its own that has a name, a picture of what it calls, and a line for whoever hands it over"""
    ids = t('include/item_ids.h'); item = {k: int(v, 16) for k, v in re.findall(r'ITEM_(\w+) = (0x\w+)', ids)}
    made = re.findall(r'\{ITEM_(\w+), [GVM], [01]\}', t('src/field/story_scenes.c')); assert len(made) == 12
    table = t('src/game/item_table.c'); po = t('text/en.po'); kinds = t('src/battle/battle_vars.s'); used = []
    for n, k in enumerate(made):
        name = re.search(rf'msgid "{386+item[k]:05d}"\nmsgstr "\{{article_class:2\}}(.*)"', po)[1]; row = table[table.index(f'// {name} (Ashfall): Brenna'):][:900]; used.append(re.search(r'unleashAbility = ABILITY_(\w+)', row)[1])
        assert re.search(rf'msgctxt "MsgBrennaThing{n:02d}"', po) and any(int(x, 16) & 0x1ff == item[k] for x in re.findall(r'0x([0-9a-f]{4})\b', kinds[:kinds.index('0xffff @')])), k
        assert (G/f'src/graphics/sprite/spr_{780+n}.png').is_file()
    order = re.findall(r'  ABILITY_(\w+)', t('include/ability_ids.h').split('ABILITY_LONG_KICK = 0x2e1')[1]); assert used == ['LONG_KICK', *order[:11]]
    names = [int(i) for i in re.findall(r'msgctxt "MsgUnleash\w+"\nmsgid "(\d+)"', po) if int(i) >= 16687]; assert names == list(range(16687, 16699))
