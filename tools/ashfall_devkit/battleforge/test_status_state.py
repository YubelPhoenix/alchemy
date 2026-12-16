import ctypes as C
import random,subprocess
import pytest
import status_state as s


def contract(**kw):
    return dict(schema=1,mode='ordinary_round_end_counters',luck=0,counters={k:dict(turns=0,stage=0) if k in s.STATS else 0 for k in s.FIELDS},rolls=[])|kw


def test_boundaries_and_rng_contract():
    c=contract();c['counters'].update(attack=dict(turns=7,stage=-4),defense=dict(turns=2,stage=3),agility=dict(turns=1,stage=8),sleep=2,psySeal=17,regenerate=1,reflect=2);c['rolls']=[0]
    r=s.review(c);assert r['after']['attack']==dict(turns=6,stage=-4);assert r['after']['defense']==dict(turns=1,stage=3);assert r['after']['agility']==dict(turns=0,stage=0);assert r['after']['psySeal']==8;assert r['after']['sleep']==0;assert r['ended']==['agility','sleep','regenerate'];assert r['rng_calls']==1
    with pytest.raises(ValueError):s.review(c|{'rolls':[]})
    with pytest.raises(ValueError):s.review(c|{'rolls':[0,0]})
    with pytest.raises(ValueError):s.review(c|{'luck':100})
    c=contract();c['counters']['defense']=dict(turns=6,stage=-1);c['rolls']=[0];assert s.review(c)['after']['defense']==dict(turns=5,stage=-1) # negative threshold
    c=contract();c['counters']['sleep']=2;c['rolls']=[45*655];assert s.review(c)['after']['sleep']==0
    c['rolls']=[45*655+1];assert s.review(c)['after']['sleep']==1


def test_original_c_counter_replay(tmp_path):
    # Compile the actual native counter functions and macros, with only the unit
    # pointer and RNG supplied. Use native RNG call count as the input stream.
    raw=s.END.read_text();body=raw[raw.index('s32 BattleUnit_RollCounterEarlyEnd'):raw.index('/// Brings the party')]
    types=[('luck','u8')]+[(k+'Turns','u8') for k in s.STATS]+[(k+'Stage','s8') for k in s.STATS]+[(k,'s8' if k in ('confusion','reflect') else 'u8') for k in s.FIELDS[4:]]
    pre='#include <stdint.h>\ntypedef int32_t s32;typedef uint8_t u8;typedef int8_t s8;\nstruct Unit {'+''.join(f'{t} {k};' for k,t in types)+'};\nstatic struct Unit state;static s32 rolls[12],used;static struct Unit *Unit_GetFar(s32 id){return &state;}\nstatic s32 Battle_RandomFar(void){return rolls[used++];}\n'
    wrapper='\nint replay(struct Unit *u,s32 *input,s32 *ended){state=*u;used=0;for(int i=0;i<12;i++)rolls[i]=input[i];'+''.join(f'ended[{i}]={fn}(0);' for i,fn in enumerate(s.FUNCS))+'*u=state;return used;}\n'
    p=tmp_path/'counter.c';p.write_text(pre+body+wrapper);so=tmp_path/'counter.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(p),'-o',str(so)],check=True)
    class Unit(C.Structure):_fields_=[(k,C.c_uint8 if t=='u8' else C.c_int8) for k,t in types]
    lib=C.CDLL(str(so));lib.replay.argtypes=[C.POINTER(Unit),C.POINTER(C.c_int32),C.POINTER(C.c_int32)];lib.replay.restype=C.c_int32
    rng=random.Random(444)
    for i in range(1024):
        c=contract(luck=rng.randrange(100));v=c['counters'];u=Unit();u.luck=c['luck']
        for k in s.STATS:
            v[k]=dict(turns=rng.randrange(8),stage=rng.randint(-4,8 if k=='agility' else 4));setattr(u,k+'Turns',v[k]['turns']);setattr(u,k+'Stage',v[k]['stage'])
        for k in s.FIELDS[4:]:v[k]=i%256 if k=='psySeal' else rng.randrange(8);setattr(u,k,v[k])
        rolls=[rng.randrange(65536) for _ in range(12)];ends=(C.c_int32*12)();used=lib.replay(C.byref(u),(C.c_int32*12)(*rolls),ends);c['rolls']=rolls[:used];r=s.review(c)
        assert r['rng_calls']==used and r['ended']==[k for k,end in zip(s.FIELDS,ends) if end]
        native={k:dict(turns=getattr(u,k+'Turns'),stage=getattr(u,k+'Stage')) if k in s.STATS else getattr(u,k) for k in s.FIELDS};assert r['after']==native
