"""Host regressions for complete replay coverage, not game evidence."""
import copy
import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ashfall_runner import Run, Fail, validate_replay_route


def fixture():
    sc={'start':{'mode':'natural'},'steps':[{'expect':{'coins':2}}, {'reload':True}, {'expect':{'coins':2}}]}
    identity={'scenario_sha256':'test'}
    state={k:0 for k in Run.REPLAY_KEYS}; state['flags']={}
    route=dict(version=1,**identity,start=sc['start'],sessions=[dict(frames=500,timeline=[[300,1],[310,0]],save_sha256=None),dict(frames=600,timeline=[],save_sha256='save')],boundaries=[dict(index=i,session=int(i>0),frame=400+i,state=state.copy()) for i in range(3)])
    return route,sc,identity


def test_valid_two_session_route():
    validate_replay_route(*fixture())


@pytest.mark.parametrize('defect', ['empty_sessions','missing_boundary','duplicate_step','wrong_session','backward_frame','late_input','bad_mask','missing_state','start_changed','missing_reload_save'])
def test_reject_incomplete_route(defect):
    r,sc,i=fixture(); r=copy.deepcopy(r)
    if defect=='empty_sessions': r['sessions']=[]
    elif defect=='missing_boundary': r['boundaries'].pop()
    elif defect=='duplicate_step': r['boundaries'][1]['index']=0
    elif defect=='wrong_session': r['boundaries'][1]['session']=0
    elif defect=='backward_frame': r['boundaries'][2]['frame']=399
    elif defect=='late_input': r['sessions'][0]['timeline'].append([501,1])
    elif defect=='bad_mask': r['sessions'][0]['timeline'][0][1]=1024
    elif defect=='missing_state': del r['boundaries'][0]['state']['x']
    elif defect=='start_changed': r['start']={'mode':'diagnostic'}
    elif defect=='missing_reload_save': r['sessions'][1]['save_sha256']=None
    with pytest.raises(Fail): validate_replay_route(r,sc,i)


def test_replay_preflight_retains_failure_without_starting_emulator(tmp_path):
    r,sc,i=fixture(); r['boundaries']=[]
    run=object.__new__(Run); run.sc=sc; run.rep=dict(i,steps=[],ok=False,evidence={}); run.out=tmp_path
    run.make_save=lambda: pytest.fail('must refuse before emulator setup')
    assert not run.go_replay(r)
    assert run.rep['failure_kind']=='route' and (tmp_path/'report.json').is_file()


def test_visual_fingerprint_ignores_png_metadata_and_detects_pixels(tmp_path):
    from PIL import Image, PngImagePlugin
    from ashfall_runner import visual_fingerprint
    p=tmp_path/'a.png'; im=Image.new('RGB',(240,160)); im.save(p)
    a=visual_fingerprint(p)
    meta=PngImagePlugin.PngInfo(); meta.add_text('test','different metadata'); im.save(p,pnginfo=meta)
    assert visual_fingerprint(p)==a
    im.putpixel((1,1),(255,0,0)); im.save(p)
    assert visual_fingerprint(p)!=a
    Image.new('RGB',(480,320)).save(p)
    with pytest.raises(Fail): visual_fingerprint(p)
