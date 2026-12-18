"""R562 approved Alex/F19 changes; source-only checks, not native acceptance."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCENES = ROOT / 'games/tbs/src/scene'
PO = ROOT / 'games/tbs/text/en.po'
PLANS = ROOT / 'tools/ashfall_devkit/scene/plans'


def body(file, function):
    text = (SCENES / file).read_text()
    start = text.index(f'static void {function}(void) {{')
    return text[start:text.index('\n}', start) + 2]


def plan_pairs(name):
    plan = json.loads((PLANS / f'r562_{name}.json').read_text())
    return [(beat['msg'], beat['say']) for beat in plan['beats']]


def ordered_pairs(text, helper):
    return re.findall(r'Event_SetMessageId\((MsgWeyard\w+)\);\s*' + helper + r'\((ACTOR_\w+), (?:0, )?20\);', text)


def test_live_imil_discloses_alex_before_following_mia():
    source = body('imil.c', 'Imil_MeetMiaAtOldCouplesHouse')
    assert ordered_pairs(source, 'FieldEvent_ShowMessageThenWait') == plan_pairs('imil_alex')
    assert source.index('gImil_MiaRunOutScript') < source.index('MsgWeyardImilAlexHistory') < source.index('gImil_FollowMiaOutScript')
    assert 'MsgImilMiaIsAGoodGirlI' in body('imil.c', 'Imil_ReadOldManInBedMind')


def test_saturos_disclosure_keeps_existing_escape_and_party_split():
    source = body('mercury_lighthouse_aerie.c', 'MercuryLighthouseAerie_SaturosFallsAndMiaRuns')
    assert ordered_pairs(source, 'FieldEvent_ShowMessageThenWait') == plan_pairs('mercury_alex')
    assert source.index('MsgMercuryGot') < source.index('MsgWeyardMercuryAlexIvan') < source.index('MsgDarkAerieSaturosStars')
    assert source.index('MsgWeyardMercuryAlexDoor') < source.index('MercuryLighthouseAerie_BlinkAway') < source.index('Party_RemoveMember(ISAAC)')
    assert 'MERCURY_LIGHTHOUSE_AERIE_TO_WORLD_MAP_MIA_MENARDI' in source


def test_both_reunions_use_approved_speakers_before_completion_flags():
    for file, function, helper in [
        ('world_map.c', 'WorldMap_MiaRejoinsParty', 'WorldMap_MiaSay'),
        ('mercury_lighthouse_aerie.c', 'MercuryLighthouseAerie_MiaRejoinsParty', 'FieldEvent_ShowMessageThenWait'),
    ]:
        source = body(file, function)
        assert ordered_pairs(source, helper) == plan_pairs('mercury_reunion_alex')
        assert source.index('MsgWeyardMercuryReunionVow') < source.index('GameFlag_Set(FLAG_SATUROS_BEATEN_AT_MERCURY)')
        assert 'Event_End();' in source


def test_f19_actor_name_substitution_and_control_retention():
    catalogue = PO.read_text()
    for ids, name, token in [
        ([4269, 4271, 4291, 4294, 5020, 10413], 'Jenna', '{actor_name:6}'),
        ([10038, 10345, 10348, 10358], 'Sheba', '{actor_name:7}'),
        ([4279, 4280, 4297, 10333, 10520, 10521], 'Felix', '{actor_name:5}'),
    ]:
        for i in ids:
            entry = re.search(rf'^msgid "{i:05d}"\nmsgstr.*?(?=\n\n)', catalogue, re.M | re.S).group()
            assert name not in entry and token in entry
            assert '{end_wait}' in entry or '{end_now}' in entry
    for i in (3831, 3847, 5186):
        entry = re.search(rf'^msgid "{i:05d}"\nmsgstr.*?(?=\n\n)', catalogue, re.M | re.S).group()
        assert 'What is it' in entry and "What's it" not in entry


def test_kalay_private_reflection_once_and_keeps_inn_service():
    scene = body('kalay_interiors.c', 'KalayInteriors_AlexReflection')
    assert ordered_pairs(scene, 'FieldEvent_ShowMessageThenWait') == plan_pairs('kalay_alex')
    for guard in ('FLAG_KEEP_PARTY_POSITION', 'FLAG_SATUROS_BEATEN_AT_MERCURY',
                  'FLAG_IN_PARTY(IVAN)', 'FLAG_IN_PARTY(MIA)',
                  'FLAG_WEYARD_KALAY_ALEX_REFLECTION'):
        assert guard in scene.split('Event_Start();')[0]
    assert scene.index('MsgWeyardKalayAlexMia') < scene.index('GameFlag_Set(FLAG_WEYARD_KALAY_ALEX_REFLECTION)')
    assert scene.count('Event_Start();') == 1
    assert 'Inn_CheckIn(KALAY_INN, ACTOR_INNKEEPER);' in body('kalay_interiors.c', 'KalayInteriors_TalkToInnkeeper')


def test_rift_earned_alex_knowledge_has_legacy_branch():
    source = (SCENES / 'umbral_rift.c').read_text()
    branch = 'if (GameFlag_Get(FLAG_WEYARD_ALEX_DISCLOSED))\n    UmbralRift_Say(MsgWeyardRiftAlexFriend, ACTOR_MIA);\n  else\n    UmbralRift_Say(MsgDarkRiftPre047, ACTOR_MIA);'
    assert branch in source
    assert source.index(branch) < source.index('UmbralRift_Say(MsgDarkRiftPre048, ACTOR_RIFT_MYSTERY);')
    for f, fn in [('world_map.c', 'WorldMap_MiaRejoinsParty'),
                  ('mercury_lighthouse_aerie.c', 'MercuryLighthouseAerie_MiaRejoinsParty')]:
        scene = body(f, fn)
        assert scene.index('MsgWeyardMercuryReunionVow') < scene.index('GameFlag_Set(FLAG_WEYARD_ALEX_DISCLOSED)') < scene.index('GameFlag_Set(FLAG_SATUROS_BEATEN_AT_MERCURY)')
