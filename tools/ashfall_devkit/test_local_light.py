"""Installed local-light candidate controls; separate from historical worktree fixture."""
import ctypes, copy, json, subprocess
from pathlib import Path
import pytest
import atmosphereforge as a
PLAN=Path(__file__).parent/'map_factory/specs/caer_vareth_atmosphere.json'


def test_local_light_preview_engine_parity(tmp_path):
    p=tmp_path/'spill.c'; so=tmp_path/'spill.so'
    p.write_text('#include "ashfall_atmosphere_palette_fast.h"\n'
                 'unsigned spill(unsigned c,unsigned g){return AfLocalLightEntry(c,g,AfPaletteWeight(g));}\n')
    subprocess.run(['cc','-std=c89','-Wall','-Werror','-shared','-fPIC','-O2','-I',str(a.m.ROOT/'games/tbs/include'),str(p),'-o',str(so)],check=True)
    f=ctypes.CDLL(str(so)).spill; f.argtypes=[ctypes.c_uint]*2; f.restype=ctypes.c_uint
    for c in set(map(a.rgb555,a.m.Source.get('fab_caer_vareth').d['palette'])):
        for g in range(257): assert f(c,g)==a.local_light_color(c,g)
    for c in range(32768): assert f(c,0)==c


def test_installed_spill_and_original_emitters_exact():
    """The new material bank must not consume any original window pixels."""
    s=a.m.Source.get('fab_caer_vareth'); p=a.m.project()
    plan=json.loads((PLAN.parent/'caer_vareth_light_spill.json').read_text())
    def mask(slots):
        d=copy.deepcopy(s.d); d['palette']=[(248,248,248) if i in slots else (0,0,0) for i in range(224)]
        im,missing,_=p.render_detailed(s.row,scene_data=d); assert not missing
        return {(x,y) for y in range(im.height) for x in range(im.width) if im.getpixel((x,y))[:3]==(248,248,248)}
    if not any(e>>12==12 for row in s.d['mt'] for e in row):pytest.skip('local-light candidate not installed')
    emit=mask({191}); spill=mask({205,206,207})
    assert len(emit)==222 and len(spill)==sum(r['expected_pixels'] for r in plan['sources'])==202
    assert emit.isdisjoint(spill)
    for r in plan['sources']:
        x,y,w,h=r['rect']; assert sum(x<=px<x+w and y<=py<y+h for px,py in spill)==r['expected_pixels']
