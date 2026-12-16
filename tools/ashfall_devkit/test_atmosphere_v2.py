import copy,ctypes,json,random,subprocess
from pathlib import Path
import pytest
from atmosphere import profile as p

PLAN=p.ROOT/'tools/ashfall_devkit/map_factory/specs/caer_vareth_atmosphere_v2.json'
@pytest.fixture
def plan():return json.loads(PLAN.read_text())

def test_policies_and_phase_boundaries(plan):
    assert p.validate(plan)
    assert [p.phase_grade(i) for i in (0,5400,10800,64800,70200,75600,107999)]==[256,128,0,0,128,256,256]
    assert p.clock_grade('permanent_night',30000)==256
    assert p.clock_grade('interior',90000)==0
    for a,b in ((0,255),(255,0),(40,120)):
        assert p.blend_level(a,b,0,120)==a and p.blend_level(a,b,120,120)==b
    bad=copy.deepcopy(plan);bad['map']='fab_nythera_access'
    with pytest.raises(ValueError,match='permanently'):p.validate(bad)
    bad=copy.deepcopy(plan);bad.update(policy='special_battle',clock='fixed')
    with pytest.raises(ValueError,match='immutable'):p.validate(bad)

@pytest.mark.parametrize('field,value,reason',[('layer','foreground','unsafe layer'),('blocks_player',True,'block gameplay'),('flag','FLAG_MISSING','unknown persistent'),('at',[2048,0],'placement')])
def test_fail_closed(plan,field,value,reason):
    plan['effects'][0][field]=value
    with pytest.raises(ValueError,match=reason):p.validate(plan)

def test_governor_priority_camera_quest_and_ownership(plan):
    p.validate(plan)
    r=p.govern(plan,90000,flags=['FLAG_VARETHIA_HEARING_ADMITTED'],triggers=['walk','water'])
    assert all(r['used'][k]<=r['budget'][k] for k in p.RES)
    assert 'market-worldstate-preview' in [e['id'] for e in r['active']]
    assert 'market-worldstate-preview' not in [e['id'] for e in p.govern(plan,90000)['active']]
    assert not p.govern(plan,90000,owner='script')['active']
    assert not p.govern(plan,90000,load='critical')['active']
    assert not p.govern(plan,90000,camera=[0,0,1,1])['active']
    assert sum(p.govern(plan,90000,load='strained')['used'].values())<=sum(r['used'].values())

def test_native_gate_refuses_historical_failure():
    r=json.loads((p.ROOT/'docs/round348-evidence/Dusk-recheck.json').read_text())
    out=p.native_gate([r],r['rom_sha256'],r['elf_sha256'])
    assert out['status']=='blocked' and out['errors'] and 'dusk' in out['missing']
    with pytest.raises(ValueError,match='hashes'):p.native_gate([],None,None)

class Demand(ctypes.Structure):
    _fields_=[('count',ctypes.c_ubyte),('priority',ctypes.c_ubyte),('eligible',ctypes.c_ubyte),('cost',ctypes.c_ushort*6)]
class Allocation(ctypes.Structure):
    _fields_=[('granted',ctypes.c_ubyte*64),('remaining',ctypes.c_ushort*6)]

def test_c_governor_parity(tmp_path,plan):
    c=tmp_path/'gov.c';so=tmp_path/'gov.so'
    c.write_text('#include "governor.h"\nint allocate(const struct AfDemand *e,unsigned n,const unsigned short *b,unsigned l,unsigned o,struct AfAllocation *r){return AfAllocate(e,n,b,l,o,r);}\nunsigned transition(unsigned a,unsigned b,unsigned t,unsigned d){return AfTransition(a,b,t,d);}\n')
    subprocess.run(['cc','-std=c89','-Wall','-Werror','-shared','-fPIC','-O2','-I',str(Path(p.__file__).parent),str(c),'-o',str(so)],check=True)
    lib=ctypes.CDLL(str(so));f=lib.allocate;f.argtypes=[ctypes.POINTER(Demand),ctypes.c_uint,ctypes.POINTER(ctypes.c_ushort),ctypes.c_uint,ctypes.c_uint,ctypes.POINTER(Allocation)]
    rng=random.Random(383)
    for _ in range(50):
        effects=[]
        for i in range(12):
            e=copy.deepcopy(plan['effects'][i]);e['priority']=rng.randrange(101);e['count']=rng.randrange(1,8);e['phases']=['night'];e['trigger']='ambient';e.pop('flag',None);effects.append(e)
        q={**plan,'effects':effects};effects=sorted(effects,key=lambda x:x['id']);d=(Demand*len(effects))(*[Demand(e['count'],e['priority'],1,(ctypes.c_ushort*6)(*[e['cost'][k] for k in p.RES])) for e in effects]);b=(ctypes.c_ushort*6)(*[q['budget'][k] for k in p.RES])
        for l,load in enumerate(('normal','strained','critical')):
            for owner in ('ambient','script'):
                a=Allocation();assert f(d,len(effects),b,l,int(owner=='ambient'),ctypes.byref(a))==1
                expected=p.govern(q,90000,load=load,owner=owner);grants={e['id']:e['count'] for e in expected['active']}
                assert list(a.granted)[:len(effects)]==[grants.get(e['id'],0) for e in effects]
                assert list(a.remaining)==[expected['remaining'][k] for k in p.RES]
    for t in range(121):assert lib.transition(40,200,t,120)==p.blend_level(40,200,t,120)

def test_detached_editor_real_map(tmp_path,plan):
    out=tmp_path/'p';r=p.preview(plan,out)
    assert r['runtime_status']=='not_registered' and r['native_status']=='unverified'
    assert r['map_row']==280 and (out/'Editor.html').exists() and (out/'Night-Placement.png').exists()
    assert all(not x['active'] for x in r['owners'])

def test_event_cue_and_compile(plan,tmp_path):
    ep=p.ROOT/'tools/ashfall_devkit/scene/plans/round221-caer-vareth-square.json'
    result=p.event_bind(plan,[ep]);assert result['status']=='detached_static_pass' and len(result['bindings'])==1
    assert p.event_bind(plan,[])['status']=='failed'
    assert 'square-candle-cue' not in [e['id'] for e in p.govern(plan,30000)['active']]
    assert 'square-candle-cue' in [e['id'] for e in p.govern(plan,30000,events=['Northroad_CaerVarethSquareExchange'])['active']]
    out=tmp_path/'compiled';r=p.compile_profile(plan,out);assert r['runtime_status']=='not_registered'
    c=out/'verify.c';c.write_text('#include "Profile.h"\nint main(void){struct AfDemand d[AF_PROFILE_COUNT];struct AfAllocation a;unsigned i;for(i=0;i<AF_PROFILE_COUNT;i++){d[i]=afDemands[i];d[i].eligible=1;}return AfAllocate(d,AF_PROFILE_COUNT,afBudget,0,1,&a)&&AfTransition(0,255,1,1)==255&&afPlacements[0].radius>0?0:1;}\n')
    subprocess.run(['cc','-std=c89','-Wall','-Werror','-I',str(out),str(c),'-o',str(out/'verify')],check=True);subprocess.run([str(out/'verify')],check=True)
