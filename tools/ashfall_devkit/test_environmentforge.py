import pytest
import environmentforge as ef
import forge_review as fr


def test_animation_loop():
    row = ef.animation_flow('channel\t0\nframe\t0x600\t1\t1\t3\njump\t0\nend')[0]
    assert row['cycle_wait_frames'] == 3 and row['destinations'] == [1]


def test_animation_stop():
    assert ef.animation_flow('channel\t0\nframe\t0x600\t1\t1\t0\nstop\nend')[0]['termination'] == 'stop'


@pytest.mark.parametrize('script,problem', [
    ('channel\t0\nframe\t0x600\t1\t1\t1000\njump\t2\nend','zero-wait'),
    ('channel\t0x80\njump\t0\nend','zero-wait'),
    ('channel\t0\nframe\t0x600\t1\t1\t1000\njump\t1\nend','command boundaries'),
    ('channel\t0\nframe\t0x600\t1\t1\t1000\nchannel\t1\nstop\nend','another channel'),
    ('channel\t0\nstop\nchannel\t0x80\nstop\nend','duplicate'),
    ('channel\t0\nstop\nend\nchannel\t1\nstop\nend','premature'),
    ('channel\t0\nframe\t0x600\t1\t1\t65535\nstop\nend','premature')])
def test_animation_bad_flow(script,problem):
    with pytest.raises(ValueError,match=problem): ef.animation_flow(script)


def test_blend_late_loop():
    with pytest.raises(ValueError,match='zero-wait'):
        ef.blend_flow('level\t1\t1000\njump\t1\nend')


def test_blend_good_loop():
    assert ef.blend_flow('level\t1\t3\njump\t0\nend')['cycle_wait_frames']==3


def test_blend_static():
    assert ef.blend_flow('end')['termination']=='absent'


def test_actual_policy():
    groups, declared, default = ef.policy((ef.ROOT/ef.HEADER).read_text(),(ef.ROOT/ef.SCENES).read_text())
    assert 'Alderwatch' in groups['town'] and 'ObservatoryExterior' in groups['dungeon'] and 'ObservatorySummit' not in groups['dungeon']
    assert 'NorthroadMoonlightVillage' in declared and 'NorthroadMoonlightVillage' not in groups['town']+groups['dungeon']
    assert default == 1      # the clock has been on in ordinary builds since Round 420


def test_wrong_policy():
    r=ef.review(dict(schema=1,name='negative',scene_policies={'AlderwatchInn':'town'},maps=[]))
    assert r['status']=='failed' and r['scene_policies'][0]['actual']=='excluded'


def test_adapter_fail_closed():
    assert fr.state(dict(exit_code=0,report={'status':'static_pass'}),'environment')=='unverified'
    assert fr.state(dict(exit_code=1,report={'status':'failed'}),'environment')=='failed'
    assert fr.state(dict(exit_code=0,report={'status':'static_pass','maps':[{}],'inputs':{'p':'h'},'native_status':'unverified','visual_acceptance':'not_evaluated'}),'environment')=='static_pass'


def test_unsupported_policy_expression_rejected():
    header=(ef.ROOT/ef.HEADER).read_text().replace('(scene) == (s16)(s32)&SceneId_Vale ||','(scene) != (s16)(s32)&SceneId_Vale ||')
    with pytest.raises(ValueError,match='unsupported policy condition'):
        ef.policy(header,(ef.ROOT/ef.SCENES).read_text())


def test_orphan_animation_commands_rejected():
    with pytest.raises(ValueError,match='before first'):
        ef.animation_flow('frame\t0x600\t1\t1\t5\nend')
