"""Installed summit heat warp and original native parallax invariants."""
from atmosphereforge import m
from atmosphere.summit_heat import ROW,W,H,Z,BAND_H,PHASES,DONOR,author
import statepack
import pytest
from PIL import Image


def test_summit_heat_donors():
 p=m.project();d=p.load(ROW); assert d['layers'][2]==[0,48,12,12,0,0,255,255]
 assert len(d['mt'])==549 and max(v&1023 for r in d['mt'] for v in r)==965
 base=[[tuple(d['cells'][(oy+y)*128+ox+x]) for y in range(H) for x in range(W)] for ox,oy in ((0,0),(32,0),(0,24))]
 states=[];donors=[];pixel_counts=[];imgs=[]
 for i in range(PHASES):
  st=[r[:] for r in base];spare={};strips=[];im=Image.new('P',(W*16,BAND_H*16))
  for j in range(BAND_H):
   sy=DONOR+i*BAND_H+j;strips.append((0,sy,W,0,Z+j))
   for x in range(W):
    a=base[2][(Z-24+j)*W+x];b=tuple(d['cells'][sy*128+x]);assert a[1:]==b[1:]==(0,0) and a[0]&0xf000==b[0]&0xf000
    st[2][(Z-24+j)*W+x]=b;spare[x,sy]=b
    for k,v in enumerate(d['mt'][b[0]&4095]):
     assert v>>12==4;pix=m.viewer.tile_pixels(d['art'],512+(v&1023),v);assert all(pix)
     tile=Image.new('P',(8,8));tile.putdata(pix);im.paste(tile,(16*x+k%2*8,16*j+k//2*8))
  states.append(st);donors.append((spare,strips));imgs.append(im)
 assert states[0]==base and len({tuple(s[2]) for s in states})==PHASES
 for im in imgs:
  count=0
  for y in range(im.height):
   for x in range(im.width):
    a,b=imgs[0].getpixel((x,y)),im.getpixel((x,y));assert b in [imgs[0].getpixel((q,y)) for q in range(max(0,x-2),min(im.width,x+3))];count+=a!=b
  pixel_counts.append(count)
 assert pixel_counts==[0,6696,7123,6019]
 for i,st in enumerate(states):
  spare,strips=donors[i]
  for prev in states:assert not statepack.verify([prev,st],spare,[strips],W,H)


def test_author_refuses_reallocation(tmp_path):
 with pytest.raises(ValueError,match='original art capacity changed'):author(tmp_path/'retry')
