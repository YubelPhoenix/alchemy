#!/usr/bin/env python3
"""Correct the swapped ritual plaques and add four seal progress lamps.
Use existing TLA-derived Sanctum plaque metatiles; append-only bright palette
and metatiles. Dunforge statepack allocates independent on/off templates.
Run from the Round160 map, not on the result.
"""
import argparse
from pathlib import Path
from PIL import Image
import mapfab, statepack

REF='fab_forbidden_sanctum'
# Frost and Growth are in the southern chambers, Move and Reveal north.
PLAQUES=((10,23),(38,23),(10,12),(38,12))
MARKERS=((20,11),(21,11),(26,11),(27,11))

def build(out):
    s=mapfab.Source.get(REF); W,H=s.W,s.H
    assert (W,H,s.offs)==(48,42,[(0,0),(48,0),(0,42)])
    src=mapfab.ROOT/mapfab.MAPDIR/REF
    lines=(src/'map.txt').read_text().splitlines();rows=[r.split() for r in lines[1:]]
    mt=[tuple(t) for t in s.d['mt']]; assert len(mt)==180
    assert max(v>>12 for r in mt for v in r)==8
    layers=[[s.cell(li,x,y) for y in range(H) for x in range(W)] for li in range(3)]
    # The existing plaque strips are ordered Frost, Growth, Move, Reveal
    # but were placed NW, NE, SW, SE; exchange their complete art rectangles.
    old=[layers[0][y*W+x-1:y*W+x+2] for x,y in PLAQUES]
    for i,(x,y) in enumerate(PLAQUES):
        dest=layers[0][y*W+x-1:y*W+x+2]; donor=old[(i+2)%4]
        assert all(c[1:]==(255,0) for c in dest+donor)
        layers[0][y*W+x-1:y*W+x+2]=donor
    pal=Image.open(src/'palette.png').copy();p=pal.getpalette()
    # Four hue rows preserve all masonry tones and brighten the engraved symbol.
    colors=[(144,216,240),(136,232,152),(240,176,112),(216,168,248)]
    for i,col in enumerate(colors):
        row=list(p[8*48:9*48]);row[14*3:15*3]=[v*3//4 for v in col];row[15*3:16*3]=list(col)
        p[(9+i)*48:(10+i)*48]=row
    pal.putpalette(p)
    off=[];on=[]
    for i,((x,y),(px,py)) in enumerate(zip(MARKERS,PLAQUES)):
        cell=layers[0][py*W+px];assert cell[1:]==(255,0)
        assert layers[0][y*W+x][1:]==(255,0)
        off.append(cell);layers[0][y*W+x]=cell
        words=mt[cell[0]&4095];assert all(v>>12==8 for v in words)
        mt.append(tuple((v&4095)|((9+i)<<12) for v in words))
        on.append((0x8000|len(mt)-1,255,0))
    # Incrementally light all four, then reset individually so both templates
    # are available. Runtime selects one cell from each pair via the saved bit.
    states=[layers]
    for target in (on,off):
        for (x,y),cell in zip(MARKERS,target):
            l=[list(a) for a in states[-1]];l[0][y*W+x]=cell;states.append(l)
    spare,strips=statepack.pack(states,W,H)
    assert not statepack.verify(states,spare,strips,W,H)
    assert len(spare)==8 and all(len(a)==1 and a[0][2]==1 for a in strips)
    for (x,y),cell in statepack.grid_of(layers,W,H).items():rows[y][x]=mapfab.hexcell(cell)
    for (x,y),cell in spare.items():
        assert rows[y][x]=='0:ff:0';rows[y][x]=mapfab.hexcell(cell)
    out.mkdir(parents=True,exist_ok=True)
    (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',mt,True))
    pal.save(out/'palette.png')
    print({'strips':strips,'tiles':460,'metatiles':len(mt),'palette_rows':13})
    assert [a[0][:2] for a in strips]==[(96+i,0) for i in range(8)]

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);build(p.parse_args().out)
