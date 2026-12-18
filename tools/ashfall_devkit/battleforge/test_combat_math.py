import ctypes
from pathlib import Path
import random
import shutil
import subprocess
import pytest
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import combat_math as math
import battleforge as bf


def function(text,name):
    # Extract the actual C body; these pure functions contain no preprocessor branches.
    at=text.index('s32 '+name+'('); start=text.index('{',at); depth=1
    for i in range(start+1,len(text)):
        if text[i]=='{':depth+=1
        elif text[i]=='}':depth-=1
        if depth==0:return text[at:i+1]
    raise ValueError('unclosed native function')


def test_original_c_arithmetic_parity(tmp_path):
    compiler=shutil.which('cc'); assert compiler,'host C compiler required'
    text=math.CALC.read_text(); points=math.curve()
    names=['Battle_GetElementMultiplier','Battle_CalculateAttackDamage','Battle_CalculatePsynergyPower','Battle_CalculateRecovery']
    # Compile original functions with only their native integer aliases and the exact source curve.
    raw='typedef int s32; typedef unsigned int u32; typedef short s16;\nconst s16 gElement_PowerResistCurve[5][2]={'+','.join('{%d,%d}'%p for p in points)+'};\n'+'\n'.join(function(text,n) for n in names)
    c=tmp_path/'native.c';c.write_text(raw); so=tmp_path/'native.so'
    subprocess.run([compiler,'-shared','-fPIC','-O2','-Wall','-Werror',str(c),'-o',str(so)],check=True)
    lib=ctypes.CDLL(str(so)); multiplier,attack,psynergy,recovery=[getattr(lib,n) for n in names]
    for fn,count in zip((multiplier,attack,psynergy,recovery),(2,4,3,3)):
        fn.argtypes=[ctypes.c_int]*count;fn.restype=ctypes.c_int
    for diff in range(-1024,1025):
        for halve in (False,True):assert math.multiplier(diff,halve,points)==multiplier(diff,halve)
    rng=random.Random(404)
    for i in range(12000):
        a,d,p,diff,rate=(rng.randrange(1000),rng.randrange(1000),rng.randrange(1024),rng.randrange(-512,513),rng.randrange(513))
        assert math.attack_base(a,d,p,diff,points)==attack(a,d,p,diff)
        assert math.scaled_base(p,diff,rate,points)==psynergy(p,diff,rate)
        elem=rng.randrange(513);assert math.recovery_base(p,elem,rate,points)==recovery(p,elem,rate)


def test_normal_roll_bounds_and_level_independence():
    assert math.normal_rolls(100,50)==[25,26,27,28]
    assert math.normal_rolls(5,50)==[1,1,2,3]
    assert math.normal_rolls(100,50,guard=2)==[12,13,13,14]
    data=bf.load(); enemy=dict(hp=100,atk=100,level=1,agi=1,turns=1,**{'def':50})
    member=dict(name='Isaac',level=1,hp=100,atk=100,agi=1,**{'def':50})
    before=bf.estimate(None,{'members':[member]},data,enemy)
    member['level']=99;enemy['level']=99
    after=bf.estimate(None,{'members':[member]},data,enemy)
    assert before==after and before['modeled_party_damage_per_round']==26.5


def test_rejects_bad_domain():
    with pytest.raises(ValueError):math.attack_base(-1,10)
    with pytest.raises(ValueError):math.scaled_base(65535,200,65535)
    with pytest.raises(ValueError):math.curve('const s16 gElement_PowerResistCurve[5][2] = {{0, 0}};')
