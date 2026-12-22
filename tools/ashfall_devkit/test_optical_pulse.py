"""Installed optical donor invariant and closed-cycle verification."""
import pytest
from atmosphereforge import m
import statepack
from PIL import Image


@pytest.mark.skip(reason="The hall was rebuilt in R664 (observatory_hall.py); tools/qa/test_observatory_hall.py holds these promises for the new map.")
def test_native_donors_preserve_flags_behavior_and_art():
    s=m.Source.get('fab_observatory_desert_hall'); assert (s.W,s.H)==(48,32)
    art=s.d['art']; mt=s.d['mt']
    for i in range(16):
        normal=s.d['cells'][128+96+i]; lit=s.d['cells'][256+96+i]; visible=s.cell(0,23+i,17)
        assert normal[1:]==lit[1:]==visible[1:]==(0,0)
        assert normal[0]&0xf000==lit[0]&0xf000==visible[0]&0xf000
        delta=[]
        for k,(a,b) in enumerate(zip(mt[normal[0]&4095],mt[lit[0]&4095])):
            assert a>>12==b>>12==6
            before=m.viewer.tile_pixels(art,512+(a&1023),a); after=m.viewer.tile_pixels(art,512+(b&1023),b)
            delta += [(k%2*8+n%8,k//2*8+n//8,x,y) for n,(x,y) in enumerate(zip(before,after)) if x!=y]
        assert 12<=len(delta)<=20
        assert all(3<=x<13 and y in (6,10) and a==14 and b==15 for x,y,a,b in delta)


def test_optical_cycle_statepack():
    s=m.Source.get('fab_observatory_desert_hall'); w,h=s.W,s.H
    base=[[s.cell(l,x,y) for y in range(h) for x in range(w)] for l in range(3)]
    for i in range(16):base[0][17*w+23+i]=tuple(s.d['cells'][128+96+i])
    states=[base]
    for i in list(range(15,-1,-1))+[15]:
        v=[x[:] for x in base]; v[0][17*w+23+i]=tuple(s.d['cells'][256+96+i]); states.append(v)
    spare,strips=statepack.pack(states,w,h);assert not statepack.verify(states,spare,strips,w,h)
    assert states[1]==states[-1]


@pytest.mark.skip(reason="The hall was rebuilt in R664 (observatory_hall.py); tools/qa/test_observatory_hall.py holds these promises for the new map.")
def test_relay_cue_source_binding(tmp_path):
    from atmosphere.machinery import author_relay_cue
    receipt=author_relay_cue(tmp_path/'cue')
    assert receipt['relay_cell']==(29,19) and receipt['focus_cell']==[29,17]
    assert receipt['focus_index']==6 and receipt['donors']==16 and not receipt['assets_modified']
    installed=m.ROOT/'games/tbs/src/scene/observatory_relay_cue.inc'
    assert installed.read_bytes()==(tmp_path/'cue/observatory_relay_cue.inc').read_bytes()
