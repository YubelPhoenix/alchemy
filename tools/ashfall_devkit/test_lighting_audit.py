import pytest
from atmosphere import profile
from atmosphere.lighting_audit import audit
import atmosphereforge as a


def test_dawn_integer_rounding():
    assert profile.phase_grade(1)==256
    assert profile.phase_grade(10799)==1
    assert profile.phase_grade(10800)==0
    assert profile.phase_grade(64801)==0


def test_outdoor_policy_separation():
    assert a.grade_color(0x7fff,256,outdoor=True)!=a.grade_color(0x7fff,256)
    with pytest.raises(ValueError,match='no emissive'):
        a.grade_color(0x7fff,256,True,outdoor=True)


def test_compiled_engine_lighting_parity():
    r=audit()
    assert r['status']=='static_pass' and r['mismatch_count']==0
    assert r['checks']==dict(clock=108000,palette_endpoints=393216,palette_intermediate=16384)
    assert r['legacy_dawn_mismatches']==10784
    assert r['clock_enabled_source'] is True
    assert r['native_status']=='unverified' and r['visual_acceptance']=='not_evaluated'


def test_recovered_fast_signed_delta_equivalence(tmp_path):
    import ctypes
    import subprocess
    header=profile.ROOT/'games/tbs/include'
    c=tmp_path/'fade.c';c.write_text('#include "ashfall_atmosphere_palette_fast.h"\nint step(int d){return AfPaletteStep16(d);}\n')
    so=tmp_path/'fade.so'
    subprocess.run(['cc','-std=c89','-Wall','-Werror','-shared','-fPIC','-O2','-I',str(header),str(c),'-o',str(so)],check=True)
    f=ctypes.CDLL(str(so)).step;f.argtypes=[ctypes.c_int];f.restype=ctypes.c_int
    for d in range(-65535,65536):assert f(d)==int(d/16)
