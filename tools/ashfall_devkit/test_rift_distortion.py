"""Installed Nexus refraction: source provenance, local allocation and all phase pairs."""
from atmosphereforge import m
from atmosphere.rift_distortion import REF,X,Z,W,H,PHASES,DONOR_X,DONOR_Z,author
import statepack
import pytest
from PIL import Image


def test_local_refraction():
    s=m.Source.get(REF);assert s.row==251 and s.labels[2]=='Field_FabRiftNexus_RefractionTilesA'
    shared=Image.open(m.ROOT/m.MAPDIR/'map_191/tiles_a.png');local=Image.open(m.ROOT/m.MAPDIR/REF/'tiles_a.png')
    base=[[tuple(s.cell(l,x,y)) for y in range(s.H) for x in range(s.W)] for l in range(3)]
    old=s.d['mt'][:138]; new=s.d['mt'][138:];assert len(new)==64
    for n in {v&1023 for r in old for v in r if (v&1023)<512}:
        x,y=n%32*8,n//32*8;assert local.crop((x,y,x+8,y+8)).tobytes()==shared.crop((x,y,x+8,y+8)).tobytes()
    states=[];donors=[];art=s.d['art'];mt=s.d['mt'];changed=[]
    for i in range(PHASES):
        st=[r[:] for r in base];spare={};strips=[];count=0
        for j in range(H):
            sx=DONOR_X+i*W;sy=DONOR_Z+j;strips.append((sx,sy,W,X,Z+j))
            for k in range(W):
                x,z=X+k,Z+j;a=s.cell(0,x,z);b=tuple(s.d['cells'][sy*128+sx+k]);assert a[1:]==b[1:]==(0,0) and a[0]&0xf000==b[0]&0xf000
                assert all(s.cell(l,x,z)==(0,0,0) for l in (1,2));st[0][z*s.W+x]=b;spare[sx+k,sy]=b
                for v,w in zip(mt[a[0]&4095],mt[b[0]&4095]):
                    assert v>>12==w>>12 in (7,8)
                    orig=m.viewer.tile_pixels(art,512+(v&1023),v);warped=m.viewer.tile_pixels(art,512+(w&1023),w)
                    for n,(p,q) in enumerate(zip(orig,warped)):
                        j0,u=divmod(n,8);assert q and q in orig[j0*8+max(0,u-2):j0*8+min(8,u+3)];count+=p!=q
        states.append(st);donors.append((spare,strips));changed.append(count)
    assert all(400<c<800 for c in changed) and len({tuple(s[0]) for s in states})==PHASES
    for i,st in enumerate(states):
        spare,strips=donors[i]
        for prev in [base,*states]:assert not statepack.verify([prev,st],spare,[strips],s.W,s.H)


def test_reallocation_refused(tmp_path):
    with pytest.raises(ValueError,match='source art changed'):author(tmp_path/'retry')
