import ctypes
from pathlib import Path
import random
import shutil
import subprocess
import pytest
import progressionforge as pf
import reward_math as rm
from tools.ashfall_devkit.progression_route import route


def test_original_c_reward_bounds(tmp_path):
    compiler=shutil.which('cc'); assert compiler,'host C compiler required'
    text=(pf.GAME/'src/battle/battle/spoils.c').read_text()
    start=text.index('static __inline__ s32 BattleEnemy_CalculateCoinReward')
    end=text.index('\n/// Counts a fallen enemy',start)
    code='typedef int s32; typedef unsigned short u16; typedef unsigned char u8;\nstruct Unit { u8 level; }; static u16 roll; static u16 Random16(void){return roll;}\n'+text[start:end]+'''\nint coin(int level,int base,int rnd){struct Unit u={(u8)level};u16 reward=base;roll=rnd;return BattleEnemy_CalculateCoinReward(&u,&reward);}
int xp(int level,int base,int rnd){struct Unit u={(u8)level};u16 reward=base;roll=rnd;return BattleEnemy_CalculateExperienceReward(&u,&reward);}
'''
    src=tmp_path/'reward.c';src.write_text(code);so=tmp_path/'reward.so';subprocess.run([compiler,'-shared','-fPIC','-O2','-Wall','-Werror',str(src),'-o',str(so)],check=True)
    lib=ctypes.CDLL(str(so)); rng=random.Random(404)
    data=pf.load(); cases=[(e['level'],e['coins'],e['xp']) for e in data['enemies']]+[(rng.randrange(256),rng.randrange(65536),rng.randrange(65536)) for _ in range(4000)]
    for level,coins,xp in cases:
        for func,base,sides in [(lib.coin,coins,6),(lib.xp,xp,4)]:
            # Native caller skips zero-valued rewards, not the inline helper.
            expected=[func(level,base,0),func(level,base,65535)] if base else [0,0]
            assert rm.bonus_bounds(base,level,sides)==expected


def test_actual_profiles_and_sarah_override():
    d=pf.load(); assert len(d['reward_profiles'])==len(d['enemies'])>=183
    assert d['reward_profiles'][178]['normal']['xp_each']==4200
    assert d['reward_profiles'][178]['djinn_bonus']['coins']==[2925,2925]
    assert [(s['coins'],s['xp_each']) for s in d['sarah_stages']]==[(150,240),(500,780),(900,1560),(1500,2700)]
    b=dict(name='Sarah',coins=0,party={'Isaac':0},steps=[dict(enemy=135,count=1,sarah_stage=1)])
    assert pf.budget(d,b)['party_xp']=={'Isaac':780} and pf.budget(d,b)['coins']==500
    p=dict(name='Sarah route diagnostic',roster=['Isaac','Mia'],coins=0,initial={c:dict(xp=0,bag=[]) for c in ('Isaac','Mia')},stages=[dict(id='fight',requires=[],steps=[dict(enemy=135,count=1,sarah_stage=0,survivors=['Mia'])],checkpoints=[])])
    r=route(d,p);assert r['final']['xp']=={'Isaac':0,'Mia':240} and r['final']['coins']==150
    with pytest.raises(ValueError,match='override'):pf.budget(d,{**b,'steps':[dict(enemy=135,count=1)]})
    with pytest.raises(ValueError,match='ordinary enemy'):pf.budget(d,{**b,'steps':[dict(enemy=178,count=1,sarah_stage=0)]})


def test_drop_thresholds_and_zero_reward():
    assert rm.drop_roll(1,8)==dict(numerator=512,denominator=65536)
    assert rm.drop_roll(1,8,True)==dict(numerator=2048,denominator=65536)
    assert rm.drop_roll(1,1,True)==dict(numerator=65536,denominator=65536)
    assert rm.drop_roll(0,8,True)['numerator']==0
    assert rm.drop_roll(1,0,True)['numerator']==0
    assert rm.bonus_bounds(0,35,6)==[0,0]
    with pytest.raises(ValueError):rm.pin_rules('altered source')
