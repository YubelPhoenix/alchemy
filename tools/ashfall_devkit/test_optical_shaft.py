"""Installed ground projection: native donor metadata, mask and resource invariants."""
from atmosphereforge import m
from atmosphere.depth import level, grade, BANKS, author
import pytest


@pytest.mark.skip(reason="The hall was rebuilt in R664 (observatory_hall.py); tools/qa/test_observatory_hall.py holds these promises for the new map.")
def test_source_bound_shaft():
    s=m.Source.get('fab_observatory_desert_hall')
    mt=s.d['mt']; art=s.d['art']; palette=s.d['palette']; changed=0
    for z in range(5,8):
        for x in range(39,42):
            a=s.cell(0,x,z); b=s.d['cells'][3*128+96+(z-5)*3+x-39]
            assert a[1:]==b[1:]==(0,0) and a[0]&0xf000==b[0]&0xf000
            assert all(s.cell(l,x,z)[0]==0 for l in (1,2))
            for k,(w,v) in enumerate(zip(mt[a[0]&4095],mt[b[0]&4095])):
                before=m.viewer.tile_pixels(art,512+(w&1023),w); after=m.viewer.tile_pixels(art,512+(v&1023),v)
                for i,(p,q) in enumerate(zip(before,after)):
                    old=palette[16*(w>>12)+p]; new=palette[16*(v>>12)+q]
                    if old!=new:
                        gx=x*16+k%2*8+i%8; gz=z*16+k//2*8+i//8
                        assert level(gx,gz)>0 and v>>12 in BANKS
                        assert new in [grade(old,l) for l in (1,2,3)]
                        changed+=1
    assert changed==1334


@pytest.mark.skip(reason="The hall was rebuilt in R664 (observatory_hall.py); tools/qa/test_observatory_hall.py holds these promises for the new map.")
def test_no_reallocation_of_installed_banks(tmp_path):
    with pytest.raises(ValueError,match='palette bank already referenced'):
        author(tmp_path/'retry')
    assert not (tmp_path/'retry').exists()
