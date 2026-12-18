"""Host-compile the actual field palette function and compare authoring arithmetic.
Not a native performance, palette ownership, or renderer registration test.
"""
import argparse
import ctypes
import hashlib
import json
from pathlib import Path
import random
import re
import subprocess
import tempfile

from atmosphere import profile
import atmosphereforge as author

HEADER='games/tbs/include/ashfall_day_night.h'
SOURCE='games/tbs/src/game/ashfall_lighting.c'


def audit(root=profile.ROOT):
    root=Path(root)
    source=(root/SOURCE).read_text()
    start=source.index('static unsigned AshfallTown_PaletteEntry(')
    end=source.index('\nstatic void AshfallTown_BuildAmbient(',start)
    # Lower Weyard introduced a second palette policy and its own helper.
    # Compile both actual functions; do not mock the below-world branch.
    below_start=source.index('enum { BELOW_OPEN = 8, BELOW_ROOM, BELOW_STONE };')
    below_end=source.index('\n/* Experimental exterior policy:',below_start)
    # Compile the actual palette-entry function without rewriting its body.
    code='''#include "ashfall_day_night.h"
#include "ashfall_atmosphere_palette_fast.h"
typedef unsigned char u8;
typedef signed int s32;
struct PaletteFade { unsigned short palette[224]; };
'''+source[below_start:below_end]+'\n'+source[start:end]+'''
unsigned grade(unsigned phase) {return AshfallBattle_Grade(ASHFALL_CLOCK_TAG|phase);}
unsigned color(unsigned c,unsigned g,unsigned policy,unsigned index) {
  struct PaletteFade work; work.palette[index]=(unsigned short)c;
  return AshfallTown_PaletteEntry(&work,index,g,policy,AfPaletteWeight(g));
}
'''
    with tempfile.TemporaryDirectory() as td:
        c=Path(td)/'lighting.c'; so=Path(td)/'lighting.so'; c.write_text(code)
        compiled = subprocess.run(['cc','-std=c89','-Wall','-Werror','-shared','-fPIC','-O2','-I',str(root/'games/tbs/include'),str(c),'-o',str(so)],capture_output=True,text=True)
        if compiled.returncode:
            raise ValueError(f'Native palette source could not be host-compiled:\n{compiled.stderr}')
        lib=ctypes.CDLL(str(so)); grade=lib.grade; grade.argtypes=[ctypes.c_uint];grade.restype=ctypes.c_uint
        color=lib.color;color.argtypes=[ctypes.c_uint]*4;color.restype=ctypes.c_uint
        counts={'clock':0,'palette_endpoints':0,'palette_intermediate':0}; mismatches=[]; failures=0; old_dawn_differences=0
        def check(kind,expected,actual,case):
            nonlocal failures
            counts[kind]+=1
            if expected!=actual:
                failures+=1
                if len(mismatches)<20:mismatches.append(dict(kind=kind,case=case,preview=expected,engine=actual))
        for phase in range(108000):
            actual=grade(phase)
            if phase<10800 and (10800-phase)*256//10800!=actual:old_dawn_differences+=1
            check('clock',profile.phase_grade(phase),actual,[phase])
        # Blackmere's only emissive entry is slot 95; slot 94 is its control.
        cases=((1,95,False,False),(2,95,True,False),(2,94,False,False),(3,95,False,True))
        def palette_check(c,g,case,kind):
            policy,index,emissive,outdoor=case
            check(kind,author.grade_color(c,g,emissive,outdoor=outdoor),color(c,g,policy,index),[c,g,policy,index])
        for c in range(32768):
            for g in (0,128,256):
                for case in cases:palette_check(c,g,case,'palette_endpoints')
        rng=random.Random(420)
        for _ in range(4096):
            c=rng.randrange(32768); g=rng.randrange(1,256)
            for case in cases:palette_check(c,g,case,'palette_intermediate')
    inputs={p:hashlib.sha256((root/p).read_bytes()).hexdigest() for p in (HEADER,SOURCE,"games/tbs/include/ashfall_atmosphere_palette_fast.h")}
    default=re.findall(r'^#define ASHFALL_DAY_NIGHT ([01])$',(root/HEADER).read_text(),re.M)
    if len(default)!=1: raise ValueError('unknown source default')
    return dict(status='failed' if failures else 'static_pass',checks=counts,mismatch_count=failures,mismatch_examples=mismatches,legacy_dawn_mismatches=old_dawn_differences,clock_enabled_source=default[0]=='1',inputs=inputs,native_status='unverified',visual_acceptance='not_evaluated',scope='Host arithmetic parity only: does not enable clock or register effects; no timing, renderer ownership or visual acceptance.')


def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path);a=p.parse_args(argv)
    try:r=audit()
    except (ValueError,OSError,subprocess.SubprocessError) as e:r=dict(status='failed',errors=[str(e)])
    data=json.dumps(r,indent=2)+'\n'
    if a.out:a.out.write_text(data)
    print(data,end='');return int(r['status']!='static_pass')
