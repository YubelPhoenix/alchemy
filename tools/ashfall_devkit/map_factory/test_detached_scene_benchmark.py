import json
from pathlib import Path
import pytest
import detached_scene_benchmark as d

def fixture(tmp_path, monkeypatch):
    p=tmp_path/'production'; p.mkdir(); s=tmp_path/'stage'/'shadow';s.mkdir(parents=True)
    files={
        list(d.BASE)[0]:'@ Ashfall: one past the last row.',
        list(d.BASE)[1]:'extern char SceneId_GaolServiceLower;',
        list(d.BASE)[2]:'\n'.join(['const struct SceneEntrance *Scene_GetEntrances(void){','const u32 *Scene_GetExits(void){','const struct Trigger *Scene_GetTriggers(void){']),
        list(d.BASE)[3]:'gSaveBlock.sceneId = (s32)&SceneId_Title;\n    gSaveBlock.entrance = TITLE_AFTER_RUN;',
    }
    files.update({r:'grid' for r in list(d.BASE)[4:]})
    monkeypatch.setattr(d,'BASE',{r:d.sha(v.encode()) for r,v in files.items()})
    for r,v in files.items():
        path=s/r;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(v)
    (s.parent/'report.json').write_text(json.dumps({'scene_registration':False,'gameplay_installed':False,'maps':[{'id':i,'row':297+j} for j,i in enumerate(['df_furnished_review_f1','df_furnished_review_f2','sdk_settlement_benchmark'])]}))
    return p,s

def test_prepare_and_stage(tmp_path,monkeypatch):
    p,s=fixture(tmp_path,monkeypatch); c=d.prepare(s,p)
    assert len(c)==4
    assert 'SCENE_EXIT(2,SdkTestFloor2,1)' in c[list(d.BASE)[2]]
    assert 'SCENE_EXIT(1,SdkTestFloor1,2)' in c[list(d.BASE)[2]]
    assert 'SceneId_SdkTestFloor1' in c[list(d.BASE)[3]]
    assert len(d.stage(s,p))==4
    with pytest.raises(ValueError,match='source mismatch'): d.stage(s,p)
    assert all((s/r).read_text()=='grid' for r in list(d.BASE)[4:])

def test_refuse_production(tmp_path):
    with pytest.raises(ValueError,match='external'):d.prepare(tmp_path,tmp_path)
    with pytest.raises(ValueError,match='external'):d.prepare(tmp_path/'sub',tmp_path)

def test_stale_grid_no_writes(tmp_path,monkeypatch):
    p,s=fixture(tmp_path,monkeypatch); r=list(d.BASE)[-1];(s/r).write_text('drift')
    before=(s/list(d.BASE)[0]).read_bytes()
    with pytest.raises(ValueError,match='source mismatch'):d.stage(s,p)
    assert (s/list(d.BASE)[0]).read_bytes()==before

def test_wrong_registration(tmp_path,monkeypatch):
    p,s=fixture(tmp_path,monkeypatch);r=s.parent/'report.json';j=json.loads(r.read_text());j['gameplay_installed']=True;r.write_text(json.dumps(j))
    with pytest.raises(ValueError,match='wrong detached'):d.prepare(s,p)
