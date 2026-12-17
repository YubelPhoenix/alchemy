"""Guard recognizable Vale family identities in original settlement placements.
This covers named family sprite constants and the relevant generator plans;
custom Alderwatch donor art still requires visual provenance review.
"""
from pathlib import Path
import re, json
ROOT=Path(__file__).resolve().parents[2]
SCENE=ROOT/'games/tbs/src/scene'
RESERVED={'SPRITE_WOMAN_IN_GREEN_HEADSCARF','SPRITE_WOMAN_WITH_ORANGE_PONYTAIL','SPRITE_BOY_WITH_ORANGE_HAIR','SPRITE_OLD_MAN_WITH_WHITE_HAIR','SPRITE_MAN_IN_TEAL_SHIRT','SPRITE_DORA','SPRITE_KYLE'}

def test_original_settlements_do_not_place_vale_family_sprites():
    paths=[SCENE/'gaol.c',*SCENE.glob('northroad*.inc'),*SCENE.glob('alderwatch*.inc'),SCENE/'northroad.c',SCENE/'alderwatch.c',SCENE/'umbral_rift.c',SCENE/'observatory_desert.inc',SCENE/'forbidden_sanctum.inc']
    for p in paths:
        tokens=set(re.findall(r'\bSPRITE_[A-Z0-9_]+\b',p.read_text()))
        assert not tokens&RESERVED,(p.name,tokens&RESERVED)
    for p in (ROOT/'tools/ashfall_devkit/map_factory/specs').rglob('*.json'):
        tokens=set(re.findall(r'\bSPRITE_[A-Z0-9_]+\b',p.read_text()))
        assert not tokens&RESERVED,(p.name,tokens&RESERVED)

def test_replacement_prisoner_keeps_identity_slot_and_released_dialogue():
    code=(SCENE/'gaol.c').read_text()
    row=code.split('static const struct ActorTemplate wardActors[]=',1)[1].split('};',1)[0]
    assert 'SPRITE_BOY_WITH_FAIR_HAIR,CONDITION_ALWAYS,MOVEMENT_TYPE_STAND,PIXELS(360),0,PIXELS(104)' in row
    assert 'TRIGGER_TALK,ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_GAOL_WARD_RELEASED),EVENT(WardTamAccount)' in code
    assert 'BlackmereSay(ACTOR_FIRST_PLACED,MsgWeyardGaolWardFreed)' in code
    assert 'PSYNERGY_ON_ACTOR(ABILITY_MIND_READ),ACTOR_FIRST_PLACED,IF_FLAG_SET(FLAG_GAOL_WARD_RELEASED),MSGNO(MsgWeyardGaolWardFreedMind)' in code

def test_veylan_generator_and_runtime_use_same_generic_sprites():
    code=(SCENE/'northroad_scene_tables.inc').read_text()
    for file,name,sprite in [('veylan_lodging_plan.json','sNorthroadVeylanLodgingActors','SPRITE_WOMAN_IN_PINK_APRON'),('veylan_residential_plan.json','sNorthroadVeylanQuayHomeActors','SPRITE_WOMAN_WITH_PONYTAIL')]:
        assert sprite in (ROOT/'tools/ashfall_devkit/map_factory/specs'/file).read_text()
        assert sprite in code.split(name+'[]',1)[1].split('};',1)[0]

def test_canonical_family_still_placed_in_vale():
    for file, sprites in [('cottage_rooms_a.c',{'SPRITE_WOMAN_IN_GREEN_HEADSCARF','SPRITE_OLD_MAN_WITH_WHITE_HAIR','SPRITE_MAN_IN_TEAL_SHIRT'}),('vale.c',{'SPRITE_WOMAN_WITH_ORANGE_PONYTAIL','SPRITE_BOY_WITH_ORANGE_HAIR'})]:
        assert sprites<=set(re.findall(r'\bSPRITE_[A-Z0-9_]+\b',(SCENE/file).read_text()))
