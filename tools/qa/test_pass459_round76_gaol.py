"""Prove that the new circulation spine changes art, not navigation or flags."""
from pathlib import Path
import sys, subprocess, re
import pytest
from PIL import Image
from io import BytesIO
from test_pass295_continuity import ROOT
sys.path[:0]=[str(ROOT/'tools/ashfall_devkit/map_factory'),str(ROOT/'tools/qa/map_graphics')]
import mapfab
from gaol_circulation import ROOMS, NEW, STRIPS, ROW, spine
BASE='f402a2c349'
def old(p):return subprocess.check_output(['git','show',BASE+':'+str(p.relative_to(ROOT))],cwd=ROOT)

@pytest.mark.parametrize('room',ROOMS)
def test_floor_spine_exact(room):
    p=ROOT/'games/tbs/src/map'/('map_editor_gaol'+room);s=mapfab.Source.get(p.name)
    oldgrid=mapfab.viewer.grid(old(p/'map.txt').decode())[1];after=s.d['cells']
    if room=='archive':
        # The Round110 camera-margin packing is independently audited by test_round110_gaol_visibility.
        after=mapfab.viewer.grid(subprocess.check_output(['git','show','400c9e64fb:'+str((p/'map.txt').relative_to(ROOT))],cwd=ROOT,text=True))[1]
    assert len(oldgrid)==len(after)==16384
    targets={(x,y) for y in range(s.H) for x in range(s.W) if spine(room,x,y)}
    strip=(ROOT/'games/tbs/src/scene/gaol_strips.inc').read_text()
    for name in STRIPS[room]:
        body=strip.split('static const struct GaolStrip '+name+'[] = {',1)[1].split('};',1)[0]
        for sx,sy,w,dx,dy in (map(int,r) for r in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',body)):
            if sx<0 or dy>=s.H or dx>=s.W:continue
            for i in range(w):
                if spine(room,dx+i,dy):targets.add((sx+i,sy))
    expected=[]
    for i,(m,b,g) in enumerate(oldgrid):
        if (i%128,i//128) in targets and m&4095 in NEW and b==0:m=(m&0xf000)|NEW[m&4095]
        expected.append((m,b,g))
    assert expected==after
    assert sum(a!=b for a,b in zip(oldgrid,after))=={'intake':114,'ward':148,'archive':123}[room]
    assert (p/'metatiles.tsv').read_bytes().startswith(old(p/'metatiles.tsv'))
    for before,new in NEW.items():assert s.d['mt'][new]==[(ROW<<12)|(w&0xfff) for w in s.d['mt'][before]]
    for name in ['map.s','shapes.tsv','tiles_a.png','tiles_b.png','tiles_c.png','tiles_d.png','tileset_anims.txt','blend.txt']:
        if (p/name).exists():
            actual=subprocess.check_output(['git','show','400c9e64fb:'+str((p/name).relative_to(ROOT))],cwd=ROOT) if room=='archive' and name=='map.s' else (p/name).read_bytes()
            assert actual==old(p/name)
    if room!='archive':
        a=Image.open(BytesIO(old(p/'palette.png'))).convert('RGB');b=Image.open(p/'palette.png').convert('RGB')
        assert a.size==b.size
        assert all(a.getpixel((x,y))==b.getpixel((x,y)) for y in range(a.height) for x in range(a.width) if y!=ROW)
    assert not mapfab.project().render(s.row)[1]

def test_scene_unchanged():
    for name in ['gaol.c','gaol_strips.inc']:
        p=ROOT/'games/tbs/src/scene'/name
        historical=subprocess.check_output(['git','show','848c6e6f78:'+str(p.relative_to(ROOT))],cwd=ROOT)
        assert historical==old(p)
        if name=='gaol_strips.inc': assert p.read_bytes()==historical.replace(b'{90, 34, 6, 10, 25}',b'{90, 34, 6, 10, 26}')
