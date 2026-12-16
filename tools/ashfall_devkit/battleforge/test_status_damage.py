import ctypes as C
import random,subprocess
import pytest
import status_damage as s


def test_original_turn_end_damage(tmp_path):
    # Use the actual turn-end C tail, native HP clamp/AddHp, and only stub
    # playback and gauge recalculation. The C replay is not a native battle.
    raw=s.END.read_text();start=raw.index('  if (battleContinues != 0)',raw.index("// Damage at the turn's end"));body=raw[start:raw.index('  Unit_CalculateFar(unitId);\n}',start)]
    units=s.UNITS.read_text();clamp=units[units.index('static inline s32 Unit_ClampGaugeValue'):units.index('/// Sets the unit\'s HP')];add=units[units.index('s32 Unit_AddHp('):units.index('/// Adds delta to the PP')]
    pre='''#include <stdint.h>
typedef int32_t s32;typedef int8_t s8;
struct Unit {s32 hp,hpMax;s8 poison,grimReaper;};struct BattleTurn {s32 hauntDamage;};
struct BattleWork {struct {int pendingSong;} playback;};static struct BattleWork work;static struct BattleWork *gBattleWork=&work;
static struct Unit state;static struct Unit *Unit_Get(s32 id){return &state;}static void Unit_RecalculateGauges(s32 id){}
#define BattlePlayback_Reset(...) ((void)0)
#define BattlePlayback_Push(...) ((void)0)
#define BattlePlayback_RunAll(...) ((void)0)
#define PUSH_MESSAGE(...) ((void)0)
#define ALLY_MAX 7
#define MsgGoesDown 1
#define MsgStrengthExhausted 2
#define SE_HEAVY_IMPACT 3
#define SE_IMPACT 4
'''
    src=tmp_path/'damage.c';src.write_text(pre+clamp+add+'\n#define Unit_AddHpFar Unit_AddHp\nvoid replay(struct Unit *u,s32 battleContinues,s32 haunt){state=*u;struct Unit *unit=&state;struct BattleTurn turn={haunt};struct BattleTurn *plan=&turn;int unitId=0;\n'+body+'\n*u=state;\n}\n');lib=tmp_path/'damage.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(src),'-o',str(lib)],check=True)
    class Unit(C.Structure):_fields_=[('hp',C.c_int32),('hpMax',C.c_int32),('poison',C.c_int8),('grimReaper',C.c_int8)]
    f=C.CDLL(str(lib)).replay;f.argtypes=[C.POINTER(Unit),C.c_int32,C.c_int32];f.restype=None
    rng=random.Random(454)
    for i in range(1024):
        maxhp=rng.randrange(1,32768);c=dict(schema=1,mode='post_action_status_damage',battle_continues=bool(i%2),hp=rng.randrange(maxhp+1),hp_max=maxhp,haunt_damage=0 if i%5==0 else rng.randrange(32768),poison=i%3,grim_reaper=i%8)
        u=Unit(c['hp'],maxhp,c['poison'],c['grim_reaper']);f(C.byref(u),int(c['battle_continues']),c['haunt_damage']);r=s.review(c);assert (r['hp_after'],r['grim_reaper_after'])==(u.hp,u.grimReaper)


def test_venom_and_reaper_boundaries():
    c=dict(schema=1,mode='post_action_status_damage',battle_continues=True,hp=54,hp_max=96,haunt_damage=0,poison=2,grim_reaper=0)
    r=s.review(c);assert r['hp_after']==35 and r['events'][0]['nominal_damage']==19
    assert s.review(c|{'grim_reaper':1})['hp_after']==0
    assert s.review(c|{'battle_continues':False})['hp_after']==54
    with pytest.raises(ValueError):s.review(c|{'hp':97})
