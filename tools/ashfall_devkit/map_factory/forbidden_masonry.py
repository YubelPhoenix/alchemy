#!/usr/bin/env python3
"""Rebuild the four-circle annex with TLA masonry, retaining every walk/trigger cell.
Eight 3x3 offscreen state strips are encoded in unused grid rows, not visible space.
Run on the original pre-masonry map; source-rendered art, not native evidence.
"""
from pathlib import Path
import sys, random, json
from PIL import Image, ImageDraw
import mapfab
from tla_moonlight import load, PIN
from gaol_native_masonry import donor_cell
from observatory_desert import export
CENTERS=((10,28),(38,28),(10,17),(38,17))

def tint(im,scale=1):
    out=im.copy(); out.putdata([tuple(max(8,min(248,round((v*n+b)/8)*8)) for n,b in ((.58,8),(.65,12),(.75,16))) for r,g,b in im.getdata() for v in [(r*2+g*5+b)/8*scale]])
    return out

def main(out):
    src=mapfab.Source.get('fab_forbidden_sanctum'); assert (src.W,src.H)==(48,42)
    d=load(183); rng=random.Random(459)
    floors=[tint(donor_cell(d,x,y),1.18) for x,y in ((12,20),(13,20),(14,20),(12,21),(13,21),(14,21))]
    walls=[tint(donor_cell(d,x,17),.57) for x in (9,10,11)]
    void=Image.new('RGB',(16,16),(8,8,16)); W,H=48,42
    walk={(x,y) for y in range(H) for x in range(W) if src.cell(0,x,y)[1]!=255}
    events={(x,y):src.cell(0,x,y)[1] for x,y in walk if src.cell(0,x,y)[1]>=50}; exits={(23,41):1,(24,41):1}
    im=[[(void,'void') for x in range(W)] for y in range(H)]
    for x,y in sorted(walk):
        q=rng.choice(floors).copy(); dr=ImageDraw.Draw(q)
        # Dark joints along the chamber edges, and wide smooth paving in the archive.
        for dx,dy,edge in ((-1,0,(0,0,0,15)),(1,0,(15,0,15,15)),(0,-1,(0,0,15,0)),(0,1,(0,15,15,15))):
            if (x+dx,y+dy) not in walk: dr.line(edge,fill=(32,40,48),width=2)
        im[y][x]=(q,'floor')
    for x,y in sorted(walk):
        for dx,dy in ((-1,0),(1,0),(0,1),(0,-1),(0,-2)):
            a,b=x+dx,y+dy
            if 0<=a<W and 0<=b<H and (a,b) not in walk: im[b][a]=(walls[(a+b)%3],'wall')
    # Archive dais, built as an inlaid stone platform without changing the route.
    for y in range(4,9):
        for x in range(19,29):
            if (x,y) not in walk: continue
            q=im[y][x][0].copy(); dr=ImageDraw.Draw(q)
            if y in (4,8): dr.line((0,8,15,8),fill=(160,144,104),width=2)
            if x in (19,28): dr.line((8,0,8,15),fill=(160,144,104),width=2)
            im[y][x]=(q,'archive')
    # Distinct ritual symbols and concentric inlays on native stone.
    for i,(cx,cy) in enumerate(CENTERS):
        assert all((cx+x,cy+y) in walk for y in (-1,0,1) for x in (-1,0,1))
        base=Image.new('RGB',(48,48))
        for y in range(3):
            for x in range(3):base.paste(im[cy+y-1][cx+x-1][0],(x*16,y*16))
        for on in (0,1):
            art=base.copy(); dr=ImageDraw.Draw(art)
            col=[(144,216,240),(136,232,152),(240,176,112),(216,168,248)][i] if on else (120,136,152)
            dr.ellipse((2,2,45,45),outline=(24,32,40),width=3);dr.ellipse((4,4,43,43),outline=col,width=2);dr.ellipse((10,10,37,37),outline=col,width=1)
            for x,y in ((24,4),(24,43),(4,24),(43,24)):dr.rectangle((x-2,y-2,x+2,y+2),fill=col)
            if i==0: dr.line((24,14,24,34),fill=col,width=2);dr.line((15,18,33,30),fill=col,width=2);dr.line((15,30,33,18),fill=col,width=2)
            if i==1: dr.line((24,34,24,16,16,12),fill=col,width=2);dr.line((24,24,33,16),fill=col,width=2)
            if i==2: dr.polygon([(24,12),(34,22),(24,34),(14,22)],outline=col,width=2)
            if i==3: dr.ellipse((12,18,36,30),outline=col,width=2);dr.ellipse((21,21,27,27),fill=col)
            k=i*2+on; sx=(k%4)*3+(36 if k>=4 else 0)
            for y in range(3):
                for x in range(3):
                    q=art.crop((x*16,y*16,x*16+16,y*16+16)); im[y][sx+x]=(q,'rite'+str(i))
                    if not on: im[cy+y-1][cx+x-1]=(q,'rite'+str(i))
    # Gate template: weathered masonry blocks the northern passage until all circles respond.
    for x in (20,21): im[12][x]=(walls[x%3],'wall')
    report=export('forbidden_sanctum','ForbiddenSanctum',im,walk,{'entry':(23,39),'archive':(23,5),'gate':(23,12)},exits,out,events)
    lines=(out/'map.txt').read_text().splitlines(); rows=[r.split() for r in lines[1:]]
    # Encode the offscreen strips at x=96..119, y=100..102. They retain each
    # destination's trigger and shape (including Reveal's center examine cell).
    fill='0:ff:0'; blank=rows[0][14]
    for y in range(len(rows)):rows[y].extend([fill]*(128-len(rows[y])))
    while len(rows)<103:rows.append([fill]*128)
    for i,(cx,cy) in enumerate(CENTERS):
        for on in (0,1):
            k=i*2+on; sx=(k%4)*3+(36 if k>=4 else 0)
            for y in range(3):
                for x in range(3):
                    tile=rows[y][sx+x].split(':')[0]; b=src.cell(0,cx+x-1,cy+y-1)[1]
                    rows[100+y][96+3*k+x]=f'{tile}:{b:x}:0';rows[y][sx+x]=blank
    (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    p=out/'map.s';p.write_text(p.read_text().replace('Ankohl map031, row c1','TLA map183, ritual annex'))
    report.update(source_map='Field_Map183',source_row='first registered row',sand_donor=None,state_strips=8,source_commit=PIN)
    (out/'layout.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))
if __name__=='__main__': main(Path(sys.argv[1]))
