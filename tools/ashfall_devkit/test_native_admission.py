"""Boundary cases run against the exact generated C admission predicate."""
import ctypes,json,subprocess
from pathlib import Path
import pytest
from atmosphere.admission import canonical,compile_policy
from atmosphereforge import m

@pytest.fixture(scope='module')
def policy(tmp_path_factory):
    body, sources=compile_policy(canonical())
    assert (m.ROOT/'games/tbs/src/scene/caer_vareth_admission.inc').read_text()==body
    assert [s['blocks'] for s in sources]==[1,4,8,16]
    d=tmp_path_factory.mktemp('admission-c');p=d/'admission.c';so=d/'admission.so'
    p.write_text(body+'\nint allow(unsigned e,unsigned a,unsigned s,unsigned n,unsigned c,unsigned b,unsigned r){return CaerAdmissionAllows(e,a,s,n,c,b,r);}\n')
    subprocess.run(['cc','-std=c89','-Wall','-Werror','-shared','-fPIC','-O2',str(p),'-o',str(so)],check=True)
    lib=ctypes.CDLL(str(so));f=lib.allow;f.argtypes=[ctypes.c_uint]*7;f.restype=ctypes.c_int
    return f

@pytest.mark.parametrize('effect,cost,reserve',[(0,1,152),(1,4,152),(2,8,152),(3,16,136)])
def test_exact_resource_boundary(policy,effect,cost,reserve):
    limits=[11,11,11,9,reserve+cost,cost+8]
    assert policy(effect,*limits)==1
    for i in range(len(limits)):
        scarce=limits.copy();scarce[i]-=1
        assert policy(effect,*scarce)==0
    assert policy(effect,64,64,64,96,512,512)==1
    assert policy(effect,0,0,0,0,0,0)==0

def test_priority_and_fragmentation(policy):
    # Cosmetic reserve and actual contiguous run must both be respected.
    assert policy(3,30,30,30,50,152,24)==1
    assert all(not policy(e,30,30,30,50,152,24) for e in range(3))
    assert not policy(0,30,30,30,50,500,8)
    assert not policy(4,64,64,64,96,512,512)

def test_reject_unsafe_plan():
    plan=json.loads((m.ROOT/'tools/ashfall_devkit/map_factory/specs/caer_vareth_admission.json').read_text())
    assert plan==canonical()
    for key,value in [('scene','NorthroadMoonlightVillage'),('vram_reserve',0),('cache_reserve',0)]:
        with pytest.raises(ValueError):compile_policy({**plan,key:value})


@pytest.mark.parametrize('effect,cost',[(0,4),(1,1)])
def test_observatory_exact_resource_boundary(tmp_path,effect,cost):
    plan=json.loads((m.ROOT/'tools/ashfall_devkit/map_factory/specs/observatory_admission.json').read_text())
    body,sources=compile_policy(plan)
    assert plan==canonical('ObservatoryExteriorHall')
    assert [s['blocks'] for s in sources]==[4,1]
    assert (m.ROOT/'games/tbs/src/scene/observatory_admission.inc').read_text()==body
    p=tmp_path/'obs.c'; so=tmp_path/'obs.so'
    p.write_text(body+'\nint allow(unsigned e,unsigned a,unsigned s,unsigned n,unsigned c,unsigned b,unsigned r){return ObservatoryAdmissionAllows(e,a,s,n,c,b,r);}\n')
    subprocess.run(['cc','-std=c89','-Wall','-Werror','-shared','-fPIC','-O2',str(p),'-o',str(so)],check=True)
    f=ctypes.CDLL(str(so)).allow; f.argtypes=[ctypes.c_uint]*7; f.restype=ctypes.c_int
    limits=[11,11,11,9,152+cost,cost+8]
    assert f(effect,*limits)==1
    for i in range(len(limits)):
        scarce=limits.copy();scarce[i]-=1
        assert f(effect,*scarce)==0
    assert not f(2,64,64,64,96,512,512)
    with pytest.raises(ValueError):compile_policy({**plan,'vram_reserve':0})
