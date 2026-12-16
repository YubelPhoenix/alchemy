"""Compile an earned aperture transition from the installed R445 light projection.
Two intermediate RGB555 grade states reuse the existing map-local tiles/palettes.
No palette, sprite, collision, visible unpowered map, or shared renderer edits.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path
from atmosphereforge import m, require
from atmosphere.depth import REF, BANKS, grade

HOLD = 12


def author(out):
    s = m.Source.get(REF)
    d = s.d
    src = m.ROOT / m.MAPDIR / REF
    require((s.W,s.H,s.offs)==(48,32,[(0,0),(48,0),(0,32)]),'unexpected hall layout')
    require(d['header'][7:10]==[1,1,1] and not d['issues'] and not d['animationInventory']['destinationTiles'],'unexpected map dependencies')
    mt=copy.deepcopy(d['mt']); palette=d['palette']; art=d['art']
    lines=(src/'map.txt').read_text().splitlines(); rows=[r.split() for r in lines[1:]]
    counts=[0,0,0]; sums=[0,0,0]; stages=[]
    for dim in (2,1):
        cells=[]
        for z in range(5,8):
            for x in range(39,42):
                orig=s.cell(0,x,z); full=d['cells'][3*128+96+(z-5)*3+x-39]
                require(orig[1:]==full[1:]==(0,0) and orig[0]&0xf000==full[0]&0xf000,'floor metadata changed')
                require(all(s.cell(l,x,z)[0]==0 for l in (1,2)),'shaft intersects foreground')
                old=mt[orig[0]&4095]; final=mt[full[0]&4095]; new=[]
                for w,v in zip(old,final):
                    bank=v>>12
                    require(w>>12==2 and (w==v or bank in BANKS),'shaft donor changed')
                    t=w if w==v or bank-dim<7 else ((v&0xfff)|((bank-dim)<<12))
                    # Decode actual indexed art for each state; prove exact per-pixel dimming.
                    a=m.viewer.tile_pixels(art,512+(w&1023),w)
                    b=m.viewer.tile_pixels(art,512+(v&1023),v)
                    c=m.viewer.tile_pixels(art,512+(t&1023),t)
                    for p,q,r in zip(a,b,c):
                        base=palette[32+p]; lev=0 if w==v else bank-7+(q>7)
                        require(palette[(v>>12)*16+q]==grade(base,lev),'full grade mismatch')
                        expected=grade(base,max(0,lev-dim))
                        require(palette[(t>>12)*16+r]==expected,'intermediate grade mismatch')
                        counts[2-dim]+=expected!=base; sums[2-dim]+=max(0,lev-dim)
                        if dim==1: counts[2]+=lev>0; sums[2]+=lev
                    new.append(t)
                if new not in mt:mt.append(new)
                cell=((orig[0]&0xf000)|mt.index(new),*orig[1:]);cells.append(cell)
                dx=96+(z-5)*3+x-39;dy=6-dim
                expected=m.hexcell(cell)
                require(rows[dy][dx] in ('0:ff:0',expected),'transition donor occupied')
                rows[dy][dx]=expected
        stages.append(cells)
    require(0<counts[0]<counts[1]<counts[2] and 0<sums[0]<sums[1]<sums[2],'nonmonotonic light stages')
    require(len(mt)<4096,'metatile capacity exhausted')
    header='/* Atmosphereforge depth: earned east aperture intensity transition. */\n#define OBS_SHAFT_STAGE_FRAMES 12\nstatic void Observatory_LightShaft(void) {\n'+''.join(f'  MapGrid_CopyCells({96+3*i},3,3,1,39,{5+i});\n' for i in range(3))+'}\nstatic void Observatory_AnimateLightShaft(void) {\n'
    for y in (4,5):
        header+=''.join(f'  MapGrid_CopyCells({96+3*i},{y},3,1,39,{5+i});\n' for i in range(3))+'  Event_WaitFrames(OBS_SHAFT_STAGE_FRAMES);\n'
    header+='  Observatory_LightShaft();\n}\n'
    out.mkdir(parents=True,exist_ok=False)
    (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (out/'metatiles.tsv').write_text(m.table_text((src/'metatiles.tsv').read_text().splitlines()[0],mt,True))
    (out/'observatory_shaft.inc').write_text(header)
    receipt=dict(map_row=s.row,stage_frames=HOLD,changed_pixels=counts,grade_sums=sums,new_metatiles=len(mt)-len(d['mt']),stages=stages,header_sha256=hashlib.sha256(header.encode()).hexdigest(),unchanged_art=True,unchanged_palette=True,unchanged_floor=True,unchanged_metadata=True)
    (out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');return receipt


def main(argv):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',required=True,type=Path);a=p.parse_args(argv);print(json.dumps(author(a.out),indent=2));return 0
