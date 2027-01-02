#!/usr/bin/env python3
"""Host-only contract tests for the native PP recovery probe (not gameplay proof)."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"tools/ashfall_devkit/watch"),
                str(ROOT/"tools/ashfall_devkit/runner")]
import pp_recovery_probe as probe
import save_patch as sp

def reading(x=0, counter=0, pp=0, z=0):
    return probe.Reading(x*probe.Q, z*probe.Q, counter*probe.Q,
                         (pp,)*3, (12,)*3)

def expect_failure(action, text):
    try:
        action()
    except RuntimeError as e:
        assert text in str(e), str(e)
    else:
        raise AssertionError("diagnostic accepted invalid evidence")

def test_cadence_exact():
    trace = probe.Cadence(reading())
    for distance in range(2,385,2):
        count = distance//96
        # Oscillating real position, counter is cumulative physical distance.
        x = distance%64 if distance%64<=32 else 64-distance%64
        trace.observe(reading(x,distance%96,count))
    assert trace.finish() == [(96.,(1,1,1),0.), (192.,(2,2,2),0.),
                              (288.,(3,3,3),0.), (384.,(4,4,4),0.)]

def test_early_and_missing_recovery_rejected():
    trace = probe.Cadence(reading())
    expect_failure(lambda:trace.observe(reading(2,2,1)), "PP change disagrees")
    trace = probe.Cadence(reading())
    for distance in range(2,96,2):
        trace.observe(reading(distance,distance,0))
    expect_failure(lambda:trace.observe(reading(96,0,0)), "PP change disagrees")

def test_false_counter_without_motion_rejected():
    trace = probe.Cadence(reading())
    for distance in range(2,96,2):
        trace.observe(reading(0,distance,0))
    expect_failure(lambda:trace.observe(reading(0,0,1)), "not near")
    expect_failure(lambda:probe.Cadence(reading()).finish(), "fewer than")

def test_idle_gain_rejected():
    trace = probe.Cadence(reading())
    expect_failure(lambda:trace.observe(reading(pp=1)), "PP change disagrees")

def test_seed_only_pp_and_gauge():
    buf = bytearray([0x31]*(2*sp.PAY))
    before = bytes(buf)
    probe.seed(buf,sp)
    changed = {i for i,(a,b) in enumerate(zip(before,buf)) if a!=b}
    expected = set()
    for unit in probe.PARTY:
        base = sp.bidx(sp.SAVEBLOCK_OFF+probe.UNIT_OFFSET+unit*probe.UNIT_STRIDE)
        for off in (probe.PP_GAUGE,probe.PP):
            expected.update((base+off,base+off+1))
        assert struct.unpack_from("<h",buf,base+probe.PP_MAX)[0] == 0x3131
    assert changed == expected

def test_selected_source_lanes():
    names = {
        "NorthroadMoonlightVillage":"fab_moonlightvillage",
        "NorthroadNytheraAccess":"fab_nythera_access",
        "NorthroadNytheraReflection":"fab_nythera_reflection",
        "NorthroadNytheraSpillway":"fab_nythera_spillway",
        "NorthroadNytheraReceiver":"fab_nythera_receiver",
    }
    assert names.keys() == probe.LANES.keys()
    for scene,(x,z) in probe.LANES.items():
        path = ROOT/"games/tbs/src/map"/names[scene]/"map.txt"
        lines = path.read_text().splitlines()
        assert lines[0].startswith("grid:128x128\tat:0,0")
        rows = [[tuple(int(v,16) for v in c.split(":"))
                 for c in row.split()] for row in lines[1:]]
        for p in range(x-4,x+37):
            for dz in (-3,0,3):
                assert rows[(z+dz)//16][p//16][1:] == (0,0), (scene,p,z+dz)

if __name__ == "__main__":
    for name,fn in sorted(globals().copy().items()):
        if name.startswith("test_"):
            fn()
            print("PASS",name)
