import copy
import json
from pathlib import Path
import pytest
from PIL import Image
import native_scenario as ns
import forge_review as review
from runner.visual_pixels import pixel_hash


@pytest.fixture
def contract(tmp_path,monkeypatch):
    root=tmp_path/'root'; root.mkdir(); source={'commit':'a'*40,'tree':'b'*40,'games_tree':'c'*40}
    monkeypatch.setattr(ns.receipt,'identity',lambda root:dict(source))
    files={}
    for key in ns.boot.KEYS:
        f=tmp_path/key; f.write_text(key); files[key]={'path':str(f),'sha256':ns.receipt.digest(f)}
    monkeypatch.setattr(ns.receipt,'verify',lambda **kw:{'status':'paired','source':source,'sha256':{k:ns.receipt.digest(kw[k]) for k in ns.boot.KEYS-{'host'}}})
    h=pixel_hash(Image.new('RGB',(240,160),'red'))
    data=dict(schema=1,mode='title',games_tree=source['games_tree'],files=files,steps=[dict(wait=1200,sha256=h),dict(key='START',hold=8,wait=90,sha256=h),dict(key='B',hold=8,wait=90,sha256=h)])
    p=tmp_path/'plan.json'; p.write_text(json.dumps(data)); return p,data,root,tmp_path/'out'


class FakeSession:
    def __init__(self,rom,work,host): self.frames=0; self.timeline=[]
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def run(self,n): self.frames+=n; return self.frames
    def hold(self,keys,n): self.timeline.append([self.frames,ns.KEYMASK[keys[0]]]); self.frames+=n; self.timeline.append([self.frames,0])
    def frame(self,path): Image.new('RGB',(240,160),'red').save(path)


def test_title_live_twice(contract):
    p,d,r,o=contract; result=ns.run(p,o,r,FakeSession)
    assert result['status']=='static_pass' and result['timeline']==[[1200,8],[1208,0],[1298,2],[1306,0]]
    assert len(result['frames'])==6 and result['scenario_status']==result['save_status']=='not_evaluated'
    assert review.state({'report':result,'exit_code':0},'native_scenario')=='static_pass'
    assert not list(o.rglob('*.sav'))


def test_wrong_visual(contract):
    p,d,r,o=contract; d['steps'][1]['sha256']='0'*64; p.write_text(json.dumps(d)); result=ns.run(p,o,r,FakeSession)
    assert result['status']=='failed' and sum(x['match'] for x in result['frames'])==4


@pytest.mark.parametrize('bad',['unsafe-key','time','no-input','bad-pin','mutation'])
def test_refuses_bad_title_contract(contract,bad):
    p,d,r,o=contract; factory=FakeSession
    if bad=='unsafe-key': d['steps'][1]['key']='A'
    elif bad=='time': d['steps'][0]['wait']=3600
    elif bad=='no-input': d['steps']=[d['steps'][0]]*2
    elif bad=='bad-pin': Path(d['files']['host']['path']).write_text('changed')
    else:
        class Mutator(FakeSession):
            def frame(self,path): super().frame(path); Path(d['files']['host']['path']).write_text('changed')
        factory=Mutator
    p.write_text(json.dumps(d))
    with pytest.raises(ValueError): ns.run(p,o,r,factory)


def sc():
    return dict(name='Optional diagnostic',start=dict(mode='existing-save',scene='SceneId_Alderwatch',boot_inputs=['START','A']),steps=[{'press':'UP'},{'shot':'field'},{'native_save':{}},{'reload':{'scene':'SceneId_Alderwatch'}},{'expect':{'scene':'SceneId_Alderwatch','coins':10}}])


def test_existing_scope():
    s=sc(); s['steps'][0].update(wait=0.5,hold=0.2); assert ns.validate_scenario(s)=={'SceneId_Alderwatch'}


@pytest.mark.parametrize('bad',['natural','mandatory','patch','no-save','reload-no-condition','shot-path','duplicate-shot','ambiguous','no-final'])
def test_reject_out_of_scope(bad):
    s=sc()
    if bad=='natural': s['start']['mode']='natural'
    elif bad=='mandatory': s['start']['scene']='SceneId_Vale'
    elif bad=='patch': s['start']['coins']=100
    elif bad=='no-save': del s['steps'][2]
    elif bad=='reload-no-condition': s['steps'][3]['reload']=True
    elif bad=='shot-path': s['steps'][1]['shot']='../../escape'
    elif bad=='duplicate-shot': s['steps'].insert(2,{'shot':'field'})
    elif bad=='ambiguous': s['steps'][0]['shot']='field'
    else: del s['steps'][-1]
    with pytest.raises(ValueError): ns.validate_scenario(s)


def test_missing_save_is_not_pass(contract):
    p,d,r,o=contract; d.pop('steps'); d['mode']='existing-save'; s=p.parent/'scenario.json'; s.write_text(json.dumps(sc())); d['scenario']=dict(path=str(s),sha256=ns.receipt.digest(s)); d['save']=dict(path=str(p.parent/'absent.sav'),sha256='0'*64); p.write_text(json.dumps(d))
    with pytest.raises(FileNotFoundError): ns.run(p,o,r,FakeSession)
    assert not o.exists()


def test_incomplete_receipt():
    assert review.state({'exit_code':0,'report':{'status':'static_pass','scenario_status':'passed'}},'native_scenario')=='unverified'


def test_scope_legacy_scenario_options():
    path=Path(__file__).parent/'runner/scenarios/alderwatch-road-save-reload.json'
    s=json.loads(path.read_text()); s['start']=dict(mode='existing-save',scene='SceneId_AlderwatchHall',boot_inputs=['START','A']); s['steps'].append({'expect':{'scene':'SceneId_AlderwatchHall'}})
    assert ns.validate_scenario(s)=={'SceneId_AlderwatchHall'}


def fake_receipt(tmp_path,monkeypatch):
    s=sc(); paths={}
    for key in ('rom','elf','save'):
        f=tmp_path/key; f.write_text(key); paths[key]=f
    p=tmp_path/'native-save-2.sav'; p.write_text('synthetic result'); saved=ns.receipt.digest(p)
    monkeypatch.setattr(ns.saveforge,'inspect',lambda data:{'errors':[],'files':{0:{'sectors':[2,5],'counters':[2,2]}}})
    state={k:0 for k in ns.Run.REPLAY_KEYS}; state['scene']=250; state['flags']={}
    expected=ns.hashlib.sha256(json.dumps(s,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    route=dict(version=1,scenario_sha256=expected,start=s['start'],sessions=[dict(frames=100,timeline=[[0,64],[5,0]],save_sha256=ns.receipt.digest(paths['save'])),dict(frames=100,timeline=[],save_sha256=saved)],boundaries=[dict(index=i,session=int(i>=3),frame=20+i,state=state.copy()) for i in range(5)])
    image=tmp_path/'field.png'; Image.new('RGB',(240,160)).save(image); route['boundaries'][1]['visual_sha256']=pixel_hash(Image.open(image))
    report=dict(ok=True,status='passed',scenario_sha256=expected,start=s['start'],source_save_sha256=ns.receipt.digest(paths['save']),steps=[dict(i=i,step=step) for i,step in enumerate(s['steps'])])
    for k in ('rom','elf'): report[k+'_sha256']=route[k+'_sha256']=ns.receipt.digest(paths[k])
    report['steps'][2]['native_write']=dict(slot=0,records=[dict(record=0,before=[0,1],after=[2,2]),dict(record=3,before=[3,1],after=[5,2])],before_sha256='1'*64,file=p.name,after_sha256=saved)
    report['steps'][3]['input_save_sha256']=saved
    return s,report,route,tmp_path,paths,{250}


def test_scoped_live_receipt(tmp_path,monkeypatch):
    a=fake_receipt(tmp_path,monkeypatch); visual,saves=ns.scenario_receipt(*a)
    assert len(visual)==len(saves)==1


@pytest.mark.parametrize('bad',['wrong_save','wrong_reload','wrong_image','missing_step','out_of_scope','wrong_rom','wrong_counter','wrong_step'])
def test_reject_bad_live_receipt(tmp_path,monkeypatch,bad):
    a=fake_receipt(tmp_path,monkeypatch); s,rep,route,work,paths,ids=a
    if bad=='wrong_save': rep['steps'][2]['native_write']['after_sha256']='bad'
    elif bad=='wrong_reload': rep['steps'][3]['input_save_sha256']='bad'
    elif bad=='wrong_image': route['boundaries'][1]['visual_sha256']='0'*64
    elif bad=='missing_step': rep['steps'].pop()
    elif bad=='out_of_scope': route['boundaries'][0]['state']['scene']=1
    elif bad=='wrong_counter': rep['steps'][2]['native_write']['records'][0]['after'][1]=3
    elif bad=='wrong_step': rep['steps'][0]['step']={'press':'DOWN'}
    else: route['rom_sha256']='bad'
    with pytest.raises(ValueError): ns.scenario_receipt(*a)


@pytest.mark.parametrize('case',['positive','wrong-reward','wrong-predecessor','missing-step'])
def test_native_receipt_reward_contract_synthetic(tmp_path,monkeypatch,case):
    from test_saveforge import reward_buffer, flash
    from runner import save_patch as sp
    actual_inspect=ns.saveforge.inspect
    a=fake_receipt(tmp_path,monkeypatch); s,rep,route,work,paths,ids=a
    monkeypatch.setattr(ns.saveforge,'inspect',actual_inspect)
    before=reward_buffer(72,0); after=reward_buffer(112,3,[0xbac])
    paths['save'].write_bytes(flash(before)); p=work/'native-save-2.sav'
    p.write_bytes(flash(before,[(2,0,2,after[:sp.PAY]),(5,3,2,after[sp.PAY:])]))
    prior,saved=map(ns.receipt.digest,(paths['save'],p))
    rep['source_save_sha256']=route['sessions'][0]['save_sha256']=prior
    row=rep['steps'][2]['native_write']; row['before_sha256']=prior; row['after_sha256']=saved
    row['records'][1]['before']=[1,1]
    rep['steps'][3]['input_save_sha256']=route['sessions'][1]['save_sha256']=saved
    contracts={'2':{'before_flags':{'FLAG_SEPULCHER_PROOF':False},'require_flags':{'FLAG_SEPULCHER_PROOF':True},'coin_delta':40,'item_deltas':{'ITEM_SMOKE_BOMB':3}}}
    if case=='positive':
        _,saves=ns.scenario_receipt(*a,contracts)
        assert saves[0]['persistence']['status']=='static_pass'
    else:
        if case=='wrong-reward': contracts['2']['item_deltas']['ITEM_SMOKE_BOMB']=6
        elif case=='wrong-predecessor': row['before_sha256']='0'*64
        else: contracts={'3':contracts['2']}
        with pytest.raises(ValueError): ns.scenario_receipt(*a,contracts)
