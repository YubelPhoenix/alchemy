import ctypes as C
import subprocess
import pytest
import ai_selection as a
import tactics as t


def contract(row,picks,**kw):
    return dict(schema=1,mode='ordinary_no_items_no_hooks',row=row,memory=0,retry=True,pp=0,sealed=False,challenged=False,picks=[dict(roll=x,target_eligible=y) for x,y in picks],**{}) | kw


def test_original_weighted_selection_exhaustive(tmp_path):
    # Use the actual nested native function body, stub only the observed RNG.
    raw=t.AI.read_text();start=raw.index('  s32 BattleEnemy_SelectWeightedAction(u8 *weights) {');end=raw.index('\n  unit = Unit_GetFar',start);body=raw[start:end]
    src=tmp_path/'weighted.c';src.write_text('typedef int s32;typedef unsigned char u8;\nstatic int roll;static int Battle_RandomFar(void){return roll;}\n'+body+'\nint check(int x,u8*w){roll=x;return BattleEnemy_SelectWeightedAction(w);}\n');lib=tmp_path/'weighted.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(src),'-o',str(lib)],check=True);fn=C.CDLL(str(lib)).check;fn.argtypes=[C.c_int,C.POINTER(C.c_ubyte)];fn.restype=C.c_int
    for weights in t.native_tables()[2]:
        arr=(C.c_ubyte*8)(*weights)
        for roll in range(256):assert a.weighted(roll,weights)==fn(roll,arr)


def test_native_refusal_paths():
    r=a.review(contract(17,[(0,True),(145,True)],pp=0))
    assert r['attempts'][0]['reason']=='insufficient_pp' and r['result']=='attack'
    r=a.review(contract(17,[(0,True),(145,True)],pp=20,sealed=True));assert r['attempts'][0]['reason']=='sealed' and r['result']=='attack'
    r=a.review(contract(1,[(64,True),(0,True)]));assert r['attempts'][0]['reason']=='guard_at_dispatch' and r['result']=='attack'
    assert a.review(contract(1,[(64,True)],retry=False))['result']=='defend'
    assert a.review(contract(1,[(0,True)],retry=False))['result']=='gather_enemy_ability'
    assert a.review(contract(2,[(96,True)],retry=False))['result']=='gather_flee'
    r=a.review(contract(2,[(96,True),(0,True)],challenged=True));assert r['attempts'][0]['reason']=='challenged' and r['result']=='attack'
    r=a.review(contract(1,[(0,False)]*18));assert r['result']=='fallback_defend' and len(r['attempts'])==18
    assert a.review(contract(1,[(0,False)]))['status']=='incomplete'


def test_scope_and_cycle():
    with pytest.raises(ValueError):a.review(contract(0,[(0,True)]))
    with pytest.raises(ValueError):a.review(contract(14,[(0,True)]))
    with pytest.raises(ValueError):a.review(contract(1,[(0,True),(0,True)]))
    w=t.native_tables()[2];assert a.choose_slot('RANDOM_START',w,0x100,7,False)==(7,0x10f)
    assert a.choose_slot('RANDOM_START',w,0x10f,0,True)==(7,0x101)
    assert a.choose_slot('IN_ORDER',w,0x10e,0,True)==(7,0x100)
