import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eventforge as ef

A = 'ACTOR_PARTY_LEADER'
B = 'ACTOR_GARET'
MSG = 'MsgWeyardAqueductGauge'


def shot(*visible, window='none', safe=None, occluders=None):
    return dict(visible=list(visible), window=window, safe_rect=safe or [-80,-60,80,40],
                occluders=occluders or [])


def fixture():
    return dict(name='Test_Shots', actors=[A,B], staging=dict(positions={A:[0,0], B:[32,0]},
                    speaker_safe_rects={'1':[-100,-100,100,100], '2':[-100,-100,100,100]}),
                shots=dict(initial_camera='leader', actor_bounds={A:[-8,-24,8,0], B:[-8,-24,8,0]},
                           beats={'1':shot(A,B,window='bottom'), '2':shot(A,B,window='bottom')}),
                beats=[{'camera':{'follow':B}},
                       {'ask':A, 'msg':MSG, 'window':'bottom', 'portrait':'left',
                        'yes':[{'walk':B,'to':[48,0],'speed':2}], 'no':[{'camera':'leader'}]},
                       {'say':B,'msg':MSG,'window':'bottom','portrait':'right'}])


def review(ev):
    return ef.review_shots(ev)


def test_native_commands_and_legacy_validation():
    ev=fixture(); assert ef.check(ev,walkable=lambda *_: True)==[]
    c=ef.to_c(ev)
    assert f'FieldCamera_FollowActor({B}, 1);' in c
    assert f'Event_OpenMessage({A} | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_LEFT, 0);' in c
    assert f'Event_ShowMessageAndWait({B} | SPEAKER_WINDOW_BOTTOM_BAND | SPEAKER_PORTRAIT_RIGHT, 0);' in c
    assert c.count('Event_End();')==1


def test_branch_camera_and_positions_distinct():
    r=review(fixture()); assert not r['problems'] and not r['unknown']
    assert len(r['paths'])==2
    shots=[s for s in r['reviewed'] if s['beat']=='2']
    assert [list(s['camera']) for s in shots]==[[48,0],[0,0]]
    assert [p['modeled_frames'] for p in r['paths']]==[8,0]


def test_foot_point_passes_but_head_clipped():
    ev=fixture(); ev['shots']['beats']['2']['safe_rect']=[-80,-10,80,40]
    assert any('full bounds' in p for p in review(ev)['problems'])
    assert any('full bounds' in p for p in ef.check(ev,walkable=lambda *_:True))


def test_occlusion_and_overlap():
    ev=fixture(); ev['shots']['beats']['2']['occluders']=[[-9,-25,9,-12]]
    assert any('occluder' in p for p in review(ev)['problems'])
    ev=fixture(); ev['shots']['actor_bounds'][A]=[-8,-24,60,0]
    assert any('overlap' in p for p in review(ev)['problems'])


def test_missing_or_stale_review_fails():
    ev=fixture(); del ev['shots']['beats']['2']; assert review(ev)['unknown']
    ev=fixture(); ev['shots']['beats']['2']['window']='above'; assert any('differs' in p for p in review(ev)['problems'])
    ev=fixture(); ev['shots']['beats']['99']=shot(A); assert any('unused' in p for p in review(ev)['problems'])
    ev=fixture(); del ev['shots']['actor_bounds'][B]; assert review(ev)['unknown']


def test_actor_follow_requires_declared_actor_and_invalid_windows_rejected():
    ev=fixture(); ev['beats'][0]['camera']={'follow':'ACTOR_UNKNOWN'}
    assert any('declared actor' in p for p in ef.check(ev))
    ev=fixture(); ev['beats'][1]['window']=[]; ev['beats'][2]['portrait']='up'
    assert any('invalid dialogue' in p for p in ef.check(ev))
    assert any('invalid portrait' in p for p in ef.check(ev))


def test_speed_persists_and_parallel_uses_max_duration():
    ev=fixture(); ev['beats']=[{'together':[{'walk':A,'to':[0,10],'speed':2},{'walk':B,'to':[32,20],'speed':4}]},
                              {'walk':B,'to':[32,40]}, {'face':A,'dir':'NORTH','frames':7}]
    ev['shots']['beats']={}; r=review(ev)
    assert r['paths'][0]['modeled_frames']==17
    assert not r['paths'][0]['unmodeled']
    del ev['beats'][0]['together'][1]['speed']; assert review(ev)['paths'][0]['unmodeled']


def test_branch_budget_fails_closed():
    ev=fixture(); ev['beats']=[{'ask':A,'msg':MSG,'yes':[],'no':[]} for _ in range(9)]
    ev['shots']['beats']={}; assert any('budget exceeded' in p for p in review(ev)['problems'])


def test_malformed_contract_fails_closed():
    ev=fixture(); ev['shots']['beats']['2']['occluders']=[[10,20,0,0]]
    assert review(ev)['problems']


def swept_fixture():
    ev=fixture()
    ev['beats']=[{'camera':[0,0]}, {'walk':B,'to':[64,0],'speed':2}]
    ev['shots']['require_motion']=True
    ev['shots']['beats']={'1':dict(shot(B),swept=True)}
    return ev


def test_swept_occluder_between_safe_endpoints():
    ev=swept_fixture(); ev['shots']['beats']['1']['occluders']=[[45,-22,50,-2]]
    r=review(ev); assert any('occluder' in e for e in r['problems'])
    ev['shots']['require_motion']=False; del ev['shots']['beats']['1']['swept']
    assert not review(ev)['problems']


def test_swept_bounds_retain_start_and_end():
    ev=swept_fixture(); r=review(ev)
    assert not r['problems'] and not r['unknown']
    assert r['reviewed'][0]['world_envelopes'][B]==[24,-24,72,0]
    ev['shots']['beats']['1']['safe_rect']=[40,-60,80,40]
    assert any('full bounds' in e for e in review(ev)['problems'])


def test_swept_requires_movers_and_motion_receipts():
    ev=swept_fixture(); ev['shots']['beats']['1']['visible']=[A]
    assert any('all moving' in e for e in review(ev)['problems'])
    ev['shots']['beats']={}; assert any('missing swept' in e for e in review(ev)['unknown'])


def test_swept_follow_camera_conservative_relative_envelope():
    ev=swept_fixture(); ev['beats'][0]={'camera':{'follow':B}}
    r=review(ev); assert r['reviewed'][0]['boxes'][B]==[-40,-24,40,0]
    ev['shots']['beats']['1']['safe_rect']=[-20,-60,20,40]
    assert review(ev)['problems']


def test_swept_branch_review_checks_both_start_positions():
    ev=fixture(); ev['beats']=[{'ask':A,'msg':MSG,'yes':[{'walk':B,'to':[64,0],'speed':2}],'no':[]}, {'walk':B,'to':[48,0],'speed':2}]
    ev['shots']['require_motion']=True
    ev['shots']['beats']={'0':shot(A,window='auto'),'0.yes.0':dict(shot(B),swept=True),'1':dict(shot(B),swept=True)}
    r=review(ev); assert not r['problems'] and not r['unknown']
    assert [s['world_envelopes'][B] for s in r['reviewed'] if s['beat']=='1']==[[40,-24,72,0],[24,-24,56,0]]


def test_swept_malformed_and_nonwalk_refused():
    ev=swept_fixture(); ev['shots']['beats']['1']['swept']='yes'; assert review(ev)['problems']
    ev=swept_fixture(); ev['beats'][1]={'wait':1}; assert any('requires a walk' in e for e in review(ev)['problems'])
