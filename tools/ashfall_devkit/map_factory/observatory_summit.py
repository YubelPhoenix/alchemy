#!/usr/bin/env python3
"""Install the approved Ankohl/Suhalla vista as a native three-plane TBS summit.

The TLA collision byte is not a TBS movement behavior. Only explicitly mapped
stone landings are walkable. Two TBS climb pairs connect the upper doorway to
an observation deck; decorative lower tiers and scenery remain inaccessible.
Existing scene/resource IDs, guardian and reward flags stay unchanged.
"""
import argparse
import json
from pathlib import Path
from types import SimpleNamespace
import mapfab
from observatory_vista import build as build_vista

W,H=32,24 # preserve installed map bounds and scene ID
BLANK=(0,)*4
SHAPES=[(0,0,0,0),(0,4,0,0),(0,8,0,0)]
ENTRY=(15,12); EXIT=(15,11); RECORD=(12,14); CHEST=(18,14); BATTLE_RETURN=(18,15)
CLIMBS=(((15,12),(15,13)),((16,13),(16,14)))

def build(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    report=build_vista(out)
    donor=json.loads((out/'tower.json').read_text())
    art=[[[tuple(c) for c in r]+[BLANK]*2 for r in p] for p in donor['layers']]
    art.append([[tuple(c) for c in r]+[tuple(r[-1])]*2 for r in report['background_metatiles']])
    # The donor has 32px rung art, but a 32px native climb projects 48px
    # between cell centres. Preserve caps and repeat the central rung band.
    for (top,bottom) in CLIMBS:
        x,y=top; h=64 if x==15 else 32
        sy=y*16+8-h
        orig=sy//16+1
        a,b=art[1][orig][x],art[1][orig+1][x]
        strips=(a[:2],a[2:],b[:2],a[2:],b[:2],b[2:])
        for i,strip in enumerate(strips):
            yy,half=divmod(sy+i*8,16)
            row=list(art[1][yy][x]); offset=half//8*2
            # Only replace the ladder strip itself. Its foreground remains
            # BG priority 2 so the native actor is visible over the rungs.
            row[offset:offset+2]=strip
            art[1][yy][x]=tuple(row)
    terrain={}
    for x in range(13,18): terrain[x,12]=(0,2)
    terrain[EXIT]=(1,2)
    for x in range(14,18): terrain[x,13]=(0,1)
    for y in (14,15):
        for x in range(11,20): terrain[x,y]=(0,0)
    for top,bottom in CLIMBS:
        terrain[top]=(253,terrain[top][1]);terrain[bottom]=(253,terrain[bottom][1])
    terrain[RECORD]=(51,0);terrain[CHEST]=(101,0)
    mt=[BLANK]; indices={BLANK:0}; layers=[[],[],[]]
    for li in range(3):
        for y in range(H):
            for x in range(W):
                cell=art[li][y][x]
                if cell not in indices:indices[cell]=len(mt);mt.append(cell)
                beh,shape=terrain.get((x,y),(255,0)) if li==0 else (0,0)
                layers[li].append((0x8000|indices[cell] if cell!=BLANK else 0,beh,shape))
    spec=dict(id='observatory_desert_summit',label='ObservatoryDesertSummit',size=[W,H],composite=True,chests=[{'at':CHEST,'id':101}])
    primary=SimpleNamespace(dir='TLA Ankohl map031 ladder tower + independent Suhalla vista',d={'header':[0,0,W*2,H*2,2,2,3,1,1,1,0,0],'layers':[[0,0,16,16,0,0,255,255],[0,0,16,16,0,0,255,255],[0,0,12,12,0,0,255,255]]})
    (out/'map.txt').write_text(mapfab.grid_text(SimpleNamespace(W=W,H=H,layers=layers),(0,255,0)))
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',mt,True))
    (out/'shapes.tsv').write_text(mapfab.table_text('shape:u8\theight0:u8\theight1:u8\theight2:u8',SHAPES,False))
    (out/'map.s').write_text(mapfab.map_asm(spec,primary,{}))
    data=dict(dimensions=[W,H],entry=ENTRY,exit=EXIT,record=RECORD,chest=CHEST,battle_return=BATTLE_RETURN,climbs=CLIMBS,walkable=len(terrain),metatiles=len(mt),tiles=report['combined'],native_verified=False)
    (out/'summit-route.json').write_text(json.dumps(data,indent=2)+'\n')
    return data

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();print(json.dumps(build(a.out),indent=2))
