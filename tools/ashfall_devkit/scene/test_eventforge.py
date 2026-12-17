import json
import sys
import pytest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eventforge as ef  # noqa: E402

HERE = Path(__file__).resolve().parent
DEMO = json.loads((HERE / 'examples' / 'eventforge_gallery_demo.json').read_text())


def test_vocabulary_comes_from_the_game():
    v = ef.vocabulary()
    assert 'NORTH' in v['facing'] and 'QUESTION' in v['emote'] and 'NOD' in v['anim']


def test_demo_is_sound_and_wrapped():
    assert ef.check(DEMO, walkable=lambda x, z: True) == []
    c = ef.to_c(DEMO)
    assert c.index('Event_Start();') < c.index('Event_End();')
    assert c.count('Event_Start();') == 1 and c.count('Event_End();') == 1


def test_rejects_undeclared_actor_unknown_names_and_missing_message():
    bad = dict(DEMO, beats=[{'face': 'ACTOR_STRANGER', 'dir': 'NORTH'}, {'emote': 'ACTOR_PARTY_LEADER', 'kind': 'GRIN'},
                            {'say': 'ACTOR_PARTY_LEADER', 'msg': 'MsgDoesNotExist'}, {'dance': 1}])
    problems = ef.check(bad, walkable=lambda x, z: True)
    assert any('ACTOR_STRANGER' in p for p in problems)
    assert any('GRIN' in p for p in problems)
    assert any('MsgDoesNotExist' in p for p in problems)
    assert any('unknown beat' in p for p in problems)


def test_walk_onto_a_wall_is_refused():
    ev = dict(DEMO, beats=[{'walk': 'ACTOR_PARTY_LEADER', 'to': [8, 8]}])
    assert any('blocked' in p for p in ef.check(ev, walkable=lambda x, z: x > 100))


def test_flag_guard_and_timing():
    ev = dict(DEMO, flag='FLAG_AQUEDUCT_INSPECTED',
              beats=[{'walk': 'ACTOR_PARTY_LEADER', 'to': [0, 0]}, {'walk': 'ACTOR_PARTY_LEADER', 'to': [120, 0], 'speed': 2}])
    assert ef.check(ev, walkable=lambda x, z: True) == []
    c = ef.to_c(ev)
    assert c.index('GameFlag_Get(FLAG_AQUEDUCT_INSPECTED)') < c.index('Event_Start();')
    _, frames = ef.beat_sheet(ev)
    assert frames == 60


def test_yes_no_branches():
    ev = dict(DEMO, beats=[{'ask': 'ACTOR_PARTY_LEADER', 'msg': 'MsgWeyardAqueductGauge',
                            'yes': [{'emote': 'ACTOR_PARTY_LEADER', 'kind': 'QUESTION'}, {'wait': 30}],
                            'no': [{'wait': 10}]}])
    assert ef.check(ev, walkable=lambda x, z: True) == []
    c = ef.to_c(ev)
    assert 'Event_AskYesNoWithActorAnimation(ACTOR_PARTY_LEADER, 0) == 0) {' in c
    assert c.index('EMOTE_QUESTION') < c.index('} else {') < c.index('Event_WaitFrames(10);')
    assert c.count('{') == c.count('}')
    _, frames = ef.beat_sheet(ev)
    assert frames == ef.SAY_FRAMES + 30                  # the longer branch


def test_bad_branch_beats_are_found():
    ev = dict(DEMO, beats=[{'ask': 'ACTOR_PARTY_LEADER', 'msg': 'MsgWeyardAqueductGauge',
                            'yes': [{'face': 'ACTOR_NOBODY', 'dir': 'NORTH'}], 'no': 'oops'}])
    problems = ef.check(ev, walkable=lambda x, z: True)
    assert any('0.yes.0' in p and 'ACTOR_NOBODY' in p for p in problems)
    assert any('"no" must be a list' in p for p in problems)


def test_together_walks_in_parallel():
    ev = dict(DEMO, actors=['ACTOR_PARTY_LEADER', 'ACTOR_GARET'],
              beats=[{'walk': 'ACTOR_PARTY_LEADER', 'to': [0, 0]}, {'walk': 'ACTOR_GARET', 'to': [0, 16]},
                     {'together': [{'walk': 'ACTOR_PARTY_LEADER', 'to': [60, 0]},
                                   {'walk': 'ACTOR_GARET', 'to': [120, 16]}]}])
    assert ef.check(ev, walkable=lambda x, z: True) == []
    c = ef.to_c(ev)
    first_wait = c.index('Actor_WaitForMoveById')
    assert c.index('Actor_WalkTo(ACTOR_PARTY_LEADER, 60, 0);') < first_wait
    assert c.index('Actor_WalkTo(ACTOR_GARET, 120, 16);') < first_wait
    _, frames = ef.beat_sheet(ev)
    assert frames == 120                                  # the longer of the two walks
    twice = dict(ev, beats=[{'together': [{'walk': 'ACTOR_GARET', 'to': [1, 1]}, {'walk': 'ACTOR_GARET', 'to': [2, 2]}]}])
    assert any('walks twice' in p for p in ef.check(twice, walkable=lambda x, z: True))



def test_ambiguous_beats_and_zero_speed_rejected():
    ev=dict(DEMO,beats=[{'walk':'ACTOR_PARTY_LEADER','to':[32,32],'speed':0}, {'wait':10,'camera':'leader'}])
    errors=ef.check(ev)
    assert any('speed' in e for e in errors) and any('one beat operation' in e for e in errors)


def test_staging_crosses_wall_despite_clear_endpoints():
    ev=dict(DEMO,staging={'positions':{'ACTOR_PARTY_LEADER':[8,8]}},beats=[{'walk':'ACTOR_PARTY_LEADER','to':[40,8]}])
    assert any('route crosses blocked' in e for e in ef.check(ev,walkable=lambda x,z: x!=24))


def test_staging_tracks_both_branch_positions_and_speaker_safe_area():
    actor='ACTOR_PARTY_LEADER'; msg='MsgWeyardAqueductGauge'
    ev=dict(DEMO,staging={'positions':{actor:[8,8]},'speaker_safe_rects':{'0':[0,0,20,20],'1':[0,0,20,20]}},
            beats=[{'ask':actor,'msg':msg,'yes':[{'walk':actor,'to':[40,8]}],'no':[]},{'say':actor,'msg':msg}])
    r=ef.review_staging(ev,lambda x,z:True)
    assert r['paths']==2 and any('outside declared safe rectangle' in e for e in r['problems'])


def test_parallel_swept_routes_cannot_silently_cross():
    a,b='ACTOR_PARTY_LEADER','ACTOR_GARET'
    ev=dict(DEMO,actors=[a,b],staging={'positions':{a:[8,8],b:[40,8]}},beats=[{'together':[{'walk':a,'to':[40,8]},{'walk':b,'to':[8,8]}]}])
    assert any('parallel routes' in e for e in ef.check(ev,walkable=lambda x,z:True))


def test_staging_requires_known_start_and_speaker_review():
    ev=dict(DEMO,staging={'positions':{}},beats=[{'say':'ACTOR_PARTY_LEADER','msg':'MsgWeyardAqueductGauge'}])
    assert any('staging unverified' in e for e in ef.check(ev,walkable=lambda x,z:True))


def test_real_scene_map_binding_rejects_wrong_tolbi_map():
    assert ef.scene_map_problem('Field_Map119', 'SceneId_Tolbi') is None
    assert 'uses Field_Map119, not Field_Map122' in ef.scene_map_problem('Field_Map122', 'SceneId_Tolbi')
    assert 'unknown' in ef.scene_map_problem('Field_Map119', 'SceneId_Nonexistent')
    ev=dict(DEMO,scene='SceneId_Tolbi',map='Field_Map122')
    assert any('uses Field_Map119' in p for p in ef.check(ev,walkable=lambda x,z: True))


def test_production_scene_binding_cli(tmp_path):
    import json
    from eventforge import main
    p=tmp_path/'event.json';p.write_text(json.dumps({'name':'test','actors':[],'beats':[],'map':'Field_Map077'}))
    assert main(['check',str(p),'--require-scene-binding'])==1
    assert main(['check',str(p),'--scene','SceneId_Altin','--require-scene-binding'])==1


def test_native_stage_intervals_are_validated_without_changing_generated_scene():
    actors=['ACTOR_PARTY_LEADER','ACTOR_GARET']
    ev=dict(DEMO,actors=actors,beats=[{'wait':10}])
    stage=dict(id='approach',first=10,last=22,actors=actors,max_gap=4)
    contract=dict(ev,native_stage_intervals=[stage])
    assert not ef.check(contract)
    assert ef.to_c(contract)==ef.to_c(ev)
    assert any('native stage' in p for p in ef.check(dict(ev,native_stage_intervals=[dict(stage,max_gap=5)])))
    assert any('native_stage_intervals' in p for p in ef.check(dict(ev,native_stage_intervals=None)))


def test_scoped_environment_cue_and_field_message():
    ev=json.loads((HERE/'plans/round447-observatory-record.json').read_text())
    assert ef.check(ev)==[]
    c=ef.to_c(ev)
    assert c.index('Event_Start();')<c.index('Observatory_SetHeatCue(1);')<c.index('FieldMessage_Show(MsgObservatoryRecord, 1);')<c.index('Observatory_SetHeatCue(0);')<c.index('Event_End();')
    assert c.count('Observatory_SetHeatCue(')==2
    assert any('environment cue' in e for e in ef.check(dict(ev,environment_cue='arbitrary_c')))
    wrong=dict(ev);wrong.pop('scene')
    assert any('environment cue' in e for e in ef.check(wrong))
    assert any('field_message' in e for e in ef.check(dict(ev,beats=[{'field_message':'MsgDoesNotExist'}])))
    assert any('field_message' in e for e in ef.check(dict(ev,beats=[{'field_message':'MsgObservatoryRecord','flags':99}])))


def test_cue_scope_covers_both_branches():
    ev=json.loads((HERE/'plans/round447-observatory-record.json').read_text())
    ev['beats']=[{'ask':'ACTOR_PARTY_LEADER','msg':'MsgObservatoryRecord','yes':[{'field_message':'MsgObservatoryRecord'}],'no':[{'wait':1}]}]
    assert ef.check(ev)==[]
    c=ef.to_c(ev)
    assert c.count('Observatory_SetHeatCue(1);')==c.count('Observatory_SetHeatCue(0);')==1
    assert c.index('Observatory_SetHeatCue(1);')<c.index('if (Event_AskYesNo')<c.index('} else {')<c.index('Observatory_SetHeatCue(0);')


def test_relay_cue_all_original_branches():
    plans=[json.loads(p.read_text()) for p in sorted((HERE/'plans').glob('round455-relay-*.json'))]
    assert len(plans)==3
    for ev in plans:
        assert not ef.check(ev)
        c=ef.to_c(ev)
        if ev['name']=='Observatory_RelayDark':
            assert 'Observatory_SetRelayCue' not in c
        else:
            assert c.index('Event_Start();')<c.index('Observatory_SetRelayCue(1);')<c.index('FieldMessage_Show(')<c.index('Observatory_SetRelayCue(0);')<c.index('Event_End();')
            bad=dict(ev,scene='SceneId_ObservatorySummit',map='Field_FabObservatoryDesertSummit')
            assert any('environment cue' in e for e in ef.check(bad))
            with pytest.raises(ef.EventError):ef.to_c(bad)
    installed=ef.TBS/'src/scene/observatory_relay_event.inc'
    assert installed.read_text()==''.join(ef.to_c(ev)+'\n' for ev in plans)


def test_registered_side_stage_generation_and_validation():
    p=HERE/'plans'/'round221-caer-vareth-square.json'
    ev=json.loads(p.read_text())
    assert not ef.check(ev,walkable=lambda x,z: True)
    code=ef.to_c(ev)
    assert code.index('Event_Start();') < code.index('Actor_WalkToAndWait(ACTOR_CAER_CANDLEKEEPER, Actor_GetById(ACTOR_PARTY_LEADER)->x.part.pixel >= 136 ? 112 : 160, 120);') < code.index('Event_ShowMessageAndWait')
    assert code.rindex('Event_ShowMessageAndWait') < code.index('Actor_WalkToAndWait(ACTOR_CAER_CANDLEKEEPER, 136, 120);') < code.index('Event_End();')
    assert code+'\n'==(ef.TBS/'src/scene/caer_vareth_square_event.inc').read_text()
    _,duration=ef.beat_sheet(ev)
    assert duration==2*ef.SAY_FRAMES+48
    assert any('corridor' in x for x in ef.check(ev,walkable=lambda x,z:x!=120))
    bad=dict(ev,side_stage=dict(ev['side_stage'],anchor=[137,120]))
    assert ef.side_stage_problem(bad) and 'registered' in ef.side_stage_problem(bad)
    assert ef.side_stage_problem(dict(ev,side_stage=dict(ev['side_stage'],actor='ACTOR_PARTY_LEADER')))
    assert ef.side_stage_problem(dict(ev,scene='SceneId_Xian'))
    assert ef.side_stage_problem(dict(ev,shots={}))
    with pytest.raises(ef.EventError):ef.to_c(bad)


@pytest.mark.parametrize('beat, reason', [
    ({'walk': 'ACTOR_PARTY_LEADER', 'to': [10, 10], 'sped': 3}, "no option 'sped'"),
    ({'say': 'ACTOR_PARTY_LEADER', 'msg': 'MsgX', 'wait_frames': 3}, "no option 'wait_frames'"),
    ({'song': 'SONG_NOPE'}, 'not in songs.h'), ({'jump': 'ACTOR_PARTY_LEADER', 'height': 'high'}, 'jump height'), ({'wait': True}, 'wait must be')])
def test_spelling_mistakes_are_not_ignored(beat, reason):
    assert any(reason in p for p in ef.check(dict(DEMO, beats=[beat]), walkable=lambda x, z: True))


def test_actor_must_exist_in_the_game():
    ev = dict(DEMO, actors=['ACTOR_NOBODY'], beats=[{'jump': 'ACTOR_NOBODY'}])
    assert 'actor ACTOR_NOBODY is not defined in the game sources' in ef.check(ev, walkable=lambda x, z: True)


def test_nothing_happens_outside_the_map():
    """The capital is 832 x 608; its layout buffer goes on past that with spare cells that look walkable."""
    ok = ef.map_walkable('Field_FabCaerVareth')
    assert ok.size == (832, 608) and not ok(900, 80) and not ok(-1, 80) and not ok(99999, 80)
    for beat, reason in (({'walk': 'ACTOR_PARTY_LEADER', 'to': [900, 80]}, 'blocked cell'), ({'camera': [900, 80]}, 'outside the map')):
        assert any(reason in p for p in ef.check(dict(DEMO, beats=[beat]), walkable=ok))


def test_every_recorded_plan_still_passes_the_vocabulary_checks():
    """The stricter rules refuse mistakes, not the plans already played."""
    refused = []
    for p in sorted((HERE / 'plans').glob('*.json')):
        ev = json.loads(p.read_text())
        if isinstance(ev.get('beats'), list):
            refused += [f'{p.name}: {x}' for x in ef.check({k: v for k, v in ev.items() if k not in ('staging', 'shots')})
                        if 'no option' in x or 'songs.h' in x or 'not defined' in x or 'jump' in x]
    assert refused == []


A, B = 'ACTOR_PARTY_LEADER', 'ACTOR_GARET'


def walks(*points, **more):
    return dict(DEMO, actors=[A, B], beats=[{'walk': A, 'to': list(p), 'speed': 2} for p in points], **more)


def test_a_walk_the_engine_would_teleport_is_refused():
    # The reported scenes: the prisoner's 648 to 456 and the miller's 296 to 104.
    bad = walks((648, 600), (456, 600))
    assert any('192 pixels' in p for p in ef.check(bad, walkable=lambda x, z: True))
    with pytest.raises(ef.EventError):
        ef.to_c(bad)
    assert ef.check(walks((648, 600), (468, 600)), walkable=lambda x, z: True) == []       # 180: the engine's own reach
    assert any('teleports' in p for p in ef.check(walks((104, 504), positions={A: [296, 504]}), walkable=lambda x, z: True))
    assert ef.long_legs(walks((104, 504)))[1] == [('0', A)]                                # an unknown start is said so


def test_long_walks_are_followed_into_both_answers():
    ev = walks((0, 0))
    ev['beats'].append({'ask': A, 'msg': 'MsgWeyardAqueductGauge', 'yes': [{'walk': A, 'to': [100, 0]}], 'no': []})
    ev['beats'].append({'walk': A, 'to': [200, 0]})
    assert [w for w, _, _ in ef.long_legs(ev)[0]] == ['2']


def test_routed_walks_make_one_route_and_stand_once():
    ev = walks((648, 600), (456, 600), (456, 616), movement='routed')
    assert ef.check(ev, walkable=lambda x, z: True) == []
    c = ef.to_c(ev)
    assert c.count('EVENTFORGE_WALK(walks);') == 1 and 'Actor_WalkTo' not in c and 'Actor_SetSpeed' not in c
    assert [ln.strip() for ln in c.splitlines() if A in ln] == [
        f'{{{A}, 2, 1, 0, 648, 600}},', f'{{{A}, 2, 1, 0, 456, 600}},', f'{{{A}, 2, 0, 0, 456, 616}},']
    assert c.count('{') == c.count('}')


def test_routed_together_and_branches():
    ev = dict(DEMO, actors=[A, B], movement='routed', beats=[
        {'together': [{'walk': A, 'to': [0, 0]}, {'walk': B, 'to': [400, 0], 'speed': 2}]},
        {'ask': A, 'msg': 'MsgWeyardAqueductGauge', 'yes': [{'walk': B, 'to': [0, 0]}], 'no': [{'wait': 5}]}])
    assert ef.check(ev, walkable=lambda x, z: True) == []
    c = ef.to_c(ev)
    assert f'{{{A}, 1, 0, 0, 0, 0}},' in c and f'{{{B}, 2, 0, 0, 400, 0}},' in c
    assert c.index('== 0) {') < c.rindex('EVENTFORGE_WALK') < c.index('} else {') < c.index('Event_WaitFrames(5);')
    assert c.count('{') == c.count('}') and 'WaitForMoveById' not in c


def test_unknown_movement_is_refused():
    assert any('movement' in p for p in ef.check(walks((0, 0), movement='fast'), walkable=lambda x, z: True))
