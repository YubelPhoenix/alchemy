"""Draft 2 section 5: static regressions, not native acceptance."""
import json
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
SOURCE = (ROOT / 'games/tbs/src/scene/lalivero.c').read_text()
PO = (ROOT / 'games/tbs/text/en.po').read_text()
BODY = SOURCE.split('static void Lalivero_AjaDownfall(void) {', 1)[1].split('\n}', 1)[0]
FAREWELL = SOURCE.split('static void Lalivero_IodemGivesBlackOrb(void) {', 1)[1].split('\n}', 1)[0]
PLAN = json.loads((ROOT / 'tools/ashfall_devkit/scene/plans/r562_aja_downfall.json').read_text())


def test_before_original_farewell():
    assert FAREWELL.index('Lalivero_AjaDownfall();') < FAREWELL.index('GameFlag_Set(FLAG_IODEM_FAREWELL_SEEN)') < FAREWELL.index('PartyInventory_GiveItem(ITEM_BLACK_ORB, 0)')
    assert 'FLAG_WEYARD_AJA_EXECUTION_WITNESSED' in BODY.split('Event_Start();')[0]
    assert 'FLAG_WEYARD_LALIVERO_ORDER_REVOKED' in BODY.split('Event_Start();')[0]
    assert 'FLAG_IODEM_FAREWELL_SEEN' in BODY.split('Event_Start();')[0]


def test_approved_dialogue_order():
    actual = re.findall(r'Event_SetMessageId\((MsgWeyardDownfall\w+)\);\s*Event_ShowMessageAndWait\((ACTOR_\w+)', BODY)
    assert actual == [(b['msg'], b['say']) for b in PLAN['beats'] if 'say' in b]
    assert len(actual) == 12
    for name, actor in actual:
        assert f'msgctxt "{name}"' in PO


def test_actor_cleanup_before_completion():
    completion = BODY.index('GameFlag_Set(FLAG_WEYARD_LALIVERO_ORDER_REVOKED)')
    for actor in ('ACTOR_AJA_DOWNFALL', 'ACTOR_DOWNFALL_GUARD_WEST', 'ACTOR_DOWNFALL_GUARD_EAST', 'ACTOR_IODEM'):
        assert BODY.index(f'Actor_SetPosition({actor}, PIXELS(-64), PIXELS(-64))') < completion
    for actor in ('ACTOR_GARET','ACTOR_IVAN','ACTOR_MIA'):
        assert BODY.index(f'Actor_SetPosition({actor}, 0, 0)') < completion
    assert 'Actor_SetPosition(ACTOR_EAST_SOLDIER, PIXELS(280), PIXELS(312))' in BODY
    assert completion < BODY.index('Event_End();')
    assert 'FLAG_WEYARD_LALIVERO_ORDER_COPY' not in BODY


def test_new_actor_ids_only_in_post_venus_roster():
    post = SOURCE.split('struct ActorTemplate gLaliveroActorTemplatesAfterLighthouse[] = {',1)[1].split('{ SCENE_TABLE_END }',1)[0]
    assert post.count('SPRITE_ALDERWATCH_AJA') == 1
    assert post.rstrip().endswith('FACING_EAST, TALK_FACING_KEEP, 0 },')
    assert 'ACTOR_AJA_DOWNFALL = ACTOR_FIRST_PLACED + 22' in SOURCE
