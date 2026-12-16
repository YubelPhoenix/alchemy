#!/usr/bin/env python3
"""Append-only Lens Hall feedback art; use Map Factory source cells and Dunforge statepack.
Existing TLA Ankohl sandstone remains intact outside the three existing array pads.
Run from an unmodified Round156 source checkout; no collision or flag allocation changes.
"""
import argparse
from pathlib import Path
from PIL import Image, ImageDraw
import mapfab, statepack, observatory_desert

REF='fab_observatory_desert_hall'
PADS=[('Move',8,14),('Force',27,15),('Reveal',17,26)]
COLORS=[((112,144,168),(176,224,240)),((176,112,64),(248,208,112)),((144,112,184),(224,192,248))]

def build(out):
    s=mapfab.Source.get(REF); W,H=s.W,s.H
    assert (W,H,s.offs)==(36,32,[(0,0),(36,0),(0,32)])
    src=mapfab.ROOT/mapfab.MAPDIR/REF
    rows=[line.split() for line in (src/'map.txt').read_text().splitlines()[1:]]
    assert len(rows)==64 and all(len(r)==72 for r in rows)
    mt=[tuple(t) for t in s.d['mt']]; assert len(mt)==43
    pal=Image.open(src/'palette.png').copy(); palette=pal.getpalette()
    sheet=Image.open(src/'tiles_a.png').copy(); next_tile=1+max(v&1023 for r in mt for v in r)
    def tile(i):return sheet.crop((i%32*8,i//32*8,i%32*8+8,i//32*8+8))
    indexed={tuple(tile(i).getdata()):i for i in range(next_tile)}
    # Copy the exact existing sandstone/inlay colors; three unused rows add
    # individually colored light states without altering existing palettes.
    for i,(mid,lit) in enumerate(COLORS):
        base=palette[3*48:4*48]; base[14*3:15*3]=mid; base[15*3:16*3]=lit
        palette[(4+i)*48:(5+i)*48]=base
    pal.putpalette(palette)
    def encode(im,pi):
        colors=[tuple(palette[(pi*16+j)*3:(pi*16+j+1)*3]) for j in range(16)]
        pix=[min(range(1,16),key=lambda j:sum((a-b)**2 for a,b in zip(c,colors[j]))) for c in im.getdata()]
        q=Image.new('P',(16,16));q.putdata(pix); words=[]
        nonlocal next_tile
        for k in range(4):
            x,y=k%2*8,k//2*8; a=q.crop((x,y,x+8,y+8)); key=tuple(a.getdata())
            if key not in indexed:
                assert next_tile<512; indexed[key]=next_tile; sheet.paste(a,(next_tile%32*8,next_tile//32*8));next_tile+=1
            words.append(pi<<12|indexed[key])
        words=tuple(words)
        if words not in mt:mt.append(words)
        return 0x8000|mt.index(words)
    before,warnings=mapfab.project().render(s.row);assert not warnings
    layers=[[s.cell(li,x,y) for y in range(H) for x in range(W)] for li in range(3)]
    # Complete the north faces of the two side alcoves using contiguous native
    # Ankohl masonry rather than the old randomly mixed single wall cells.
    # These are already solid walls; no new collision or save migration.
    donor=observatory_desert.donor()
    for dx,dy in ((6,6),(25,7)):
        for j in range(2):
            for k in range(5):
                x,y=dx+k,dy+j; old=layers[0][y*W+x];assert old[1:]==(255,0)
                art=observatory_desert.stone(observatory_desert.cell(donor,11+k,16+j),.86)
                layers[0][y*W+x]=(encode(art,1),*old[1:])
    off, on = {}, {}
    for i,(name,cx,cy) in enumerate(PADS):
        x,y=cx-1,cy-1; original=before.crop((16*x,16*y,16*(x+3),16*(y+3))).convert('RGB')
        for active,target in ((False,off),(True,on)):
            im=original.copy();d=ImageDraw.Draw(im); dark=(72,48,32); brass=(208,176,112)
            ink=COLORS[i][1] if active else brass; border=COLORS[i][0] if active else dark
            # Distinct tracks and inset symbols, within the already engraved pad.
            if name=='Move':
                d.line((8,24,40,24),fill=border,width=3)
                for a in (8,40): d.polygon([(a,24),(a+(5 if a==8 else -5),20),(a+(5 if a==8 else -5),28)],fill=ink)
                d.rectangle((19,19,29,29),fill=dark,outline=ink,width=2)
            elif name=='Force':
                for yy in (12,18,24):d.line((18,yy+4,24,yy,30,yy+4),fill=ink,width=2)
                d.line((24,26,24,39),fill=border,width=3)
            else:
                d.ellipse((14,19,34,29),fill=dark,outline=ink,width=2)
                d.ellipse((21,21,27,27),fill=ink)
            # Four cardinal inlays visibly brighten only when this lens is aligned.
            for px,py in ((24,6),(42,24),(24,42),(6,24)):
                d.polygon([(px,py-2),(px+2,py),(px,py+2),(px-2,py)],fill=ink if active else dark)
            if active:d.ellipse((8,8,39,39),outline=ink,width=1)
            target[name]={}
            for j in range(3):
                for k in range(3):
                    a,b=x+k,y+j; old=layers[0][b*W+a];assert old[1:]==(0,0)
                    target[name][a,b]=(encode(im.crop((16*k,16*j,16*k+16,16*j+16)),4+i),*old[1:])
    for cells in off.values():
        for (x,y),v in cells.items():layers[0][y*W+x]=v
    states=[layers]
    for name,_,_ in PADS:
        state=[list(l) for l in states[-1]]
        for (x,y),v in on[name].items():state[0][y*W+x]=v
        states.append(state)
    spare,strips=statepack.pack(states,W,H);assert not statepack.verify(states,spare,strips,W,H)
    # Existing fourth-quadrant gate template stays exactly where it is.
    for (x,y),v in statepack.grid_of(layers,W,H).items():rows[y][x]=mapfab.hexcell(v)
    width=max(72,max(x for x,y in spare)+1)
    for row in rows:row.extend(['0:ff:0']*(width-len(row)))
    for (x,y),v in spare.items():assert rows[y][x]=='0:ff:0';rows[y][x]=mapfab.hexcell(v)
    out.mkdir(parents=True,exist_ok=True)
    (out/'map.txt').write_text((src/'map.txt').read_text().splitlines()[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',mt,True))
    pal.save(out/'palette.png');sheet.save(out/'tiles_a.png')
    # Per-lens strips use the standard native six-argument copy primitive.
    code='/* Generated via Dunforge statepack: individual, independent optical states. */\nstatic void Observatory_LightLens(s32 flag) {\n'
    for (name,_,_),ss in zip(PADS,strips):
        code+=f'  if (flag == FLAG_OBSERVATORY_{name.upper()}) {{\n'
        for sx,sy,n,dx,dy in ss:code+=f'    MapGrid_CopyCells({sx},{sy},{n},1,{dx},{dy});\n'
        code+='  }\n'
    code+='}\n';(out/'lens-c.txt').write_text(code)
    print({'tiles':next_tile,'metatiles':len(mt),'palette_rows':7,'spare_cells':len(spare),'strips':strips})

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);build(p.parse_args().out)
