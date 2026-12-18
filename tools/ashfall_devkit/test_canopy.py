"""Installed source-bound canopy donor checks."""
from atmosphere.canopy import X,Z,W,H,DX,DZ,shade
from atmosphereforge import m


def test_shade_is_spatial_and_bounded():
    for z in range(Z*16,(Z+H)*16):
        for x in range(X*16,(X+W)*16):
            assert shade(x,z,0)==0
            assert 0<=shade(x,z,1)<=shade(x,z,2)<=2
    assert shade(72,98,2)==2 and shade(48,80,2)==0


def test_installed_donors_preserve_metadata_and_material():
    s=m.Source.get('fab_caer_vareth'); d=s.d
    changed=[0,0,0]
    for phase in range(3):
        for j in range(H):
            for i in range(W):
                x,z=X+i,Z+j; a=s.cell(0,x,z); b=d['cells'][(DZ+j)*128+DX+phase*W+i]
                assert a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000
                if phase==0:assert a==b
                for k,(w,v) in enumerate(zip(d['mt'][a[0]&4095],d['mt'][b[0]&4095])):
                    assert w>>12==v>>12==0
                    old=m.viewer.tile_pixels(d['art'],w&1023,w); new=m.viewer.tile_pixels(d['art'],v&1023,v)
                    for n,(p,q) in enumerate(zip(old,new)):
                        gx=x*16+k%2*8+n%8;gz=z*16+k//2*8+n//8
                        assert q==max(10,p-shade(gx,gz,phase))
                        changed[phase]+=p!=q
    assert changed[0]==0 and 0<changed[1]<changed[2]
