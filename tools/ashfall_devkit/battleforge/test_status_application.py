import ctypes as C
import random, subprocess
import pytest
import status_application as s


def test_original_cases(tmp_path):
    constants,cases=s.cases()
    pre='#include <stdint.h>\n'+''.join(f'#define {k} {v}\n' for k,v in constants.items())
    pre+='#define PUSH_MESSAGE(...) ((void)0)\n#define PUSH_SIDE_MESSAGE(...) ((void)0)\n#define BattlePlayback_Push(...) ((void)0)\n#define LEARN_HOLD(...) ((void)0)\n#define ABILITY_DJINNI_ROOT -1\nstatic int abilityId;\n'
    pre+='struct Unit {'+''.join(f'uint8_t {k};' for k in s.FIELDS)+'};\n'
    pre+='void apply(int effect, struct Unit *target){switch(effect){\n'
    pre+=''.join(f'case {i}:\n{cases[k]}\n' for i,k in enumerate(s.EFFECTS))+'}}\n'
    src=tmp_path/'status.c';src.write_text(pre);lib=tmp_path/'status.so';subprocess.run(['cc','-shared','-fPIC','-O2',str(src),'-o',str(lib)],check=True)
    class Unit(C.Structure):_fields_=[(k,C.c_uint8) for k in s.FIELDS]
    f=C.CDLL(str(lib)).apply;f.argtypes=[C.c_int,C.POINTER(Unit)];f.restype=None
    rng=random.Random(454)
    for i,effect in enumerate(s.EFFECTS):
        for n in range(256):
            v={k:rng.randrange(m+1) for k,m in s.FIELDS.items()};v['psySeal']=n;v['poison']=n%3;v['grimReaper']=n%8
            u=Unit(**v);f(i,C.byref(u));r=s.review(dict(schema=1,mode='resolved_successful_status',effect=effect,state=v))
            assert r['after']=={k:getattr(u,k) for k in v}

@pytest.mark.parametrize('bad',[{'effect':'INSTANT_DEATH'},{'mode':'roll_hit'},{'state':{}},{'schema':2}])
def test_refuse_unmodeled(bad):
    with pytest.raises(ValueError):s.review(dict(schema=1,mode='resolved_successful_status',effect='VENOM',state=dict.fromkeys(s.FIELDS,0))|bad)
