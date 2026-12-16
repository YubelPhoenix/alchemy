import pytest
import atmosphereforge as a
from atmosphere.reactive_vegetation import bend,SHRUBS,DX,DZ,W,H

@pytest.mark.parametrize('amount',range(-2,3))
def test_bend_preserves_pixels_and_root(amount):
    p=[0]*(48*32)
    for y in range(32):p[y*48+24]=4
    q=bend(p,amount)
    assert sum(map(bool,q))==32
    assert q[24+amount]==4
    assert q[-48+24]==4
    if amount==0:assert p==q

def test_invalid_bend():
    with pytest.raises(ValueError):bend([0]*1536,3)

def test_installed_states_metadata_and_neutral():
    s=a.m.Source.get('fab_caer_vareth')
    for x,z in SHRUBS:
        live=[tuple(s.cell(2,x+i,z+j)) for j in range(H) for i in range(W)]
        for phase in range(5):
            donor=[tuple(s.d['cells'][(DZ+j)*128+DX+phase*W+i]) for j in range(H) for i in range(W)]
            assert all(l[1:]==r[1:] and l[0]&0xf000==r[0]&0xf000 for l,r in zip(live,donor))
            assert (live==donor)==(phase==2)

def test_depth_boundary_clamp():
    p=[0]*1536
    p[31]=4;p[29]=3
    q=bend(p,2)
    assert q[:48]==p[:48]
    assert all(not q[y*48+x] for y in range(32) for x in range(32,48))
    p[32]=2
    with pytest.raises(ValueError):bend(p,1)
