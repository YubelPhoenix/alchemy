#!/usr/bin/env python3
"""Round196: append map-local native-palette optical architecture and inlays.
No palette edits, collision changes, hidden statepack edits or actor relocation.
Use Map Factory's installed map, and Assetforge's connectivity guard; author
wall-mounted equipment because Assetforge only harvests freestanding props.
"""
from PIL import Image, ImageDraw
import mapfab as m
import assetforge as af

REF='fab_observatory_desert_hall'

def build():
    s=m.Source.get(REF); assert (s.W,s.H,s.offs)==(48,32,[(0,0),(48,0),(0,32)])
    p=m.ROOT/m.MAPDIR/REF
    text=(p/'map.txt').read_text().splitlines(); rows=[r.split() for r in text[1:]]
    orig=[r[:] for r in rows]
    image,_=m.project().render(s.row); image=image.convert('RGB')
    pal=Image.open(p/'palette.png').getpalette(); pi=6
    colors=[tuple(pal[(pi*16+j)*3:(pi*16+j+1)*3]) for j in range(16)]
    sheet=Image.open(p/'tiles_a.png').copy(); mt=[tuple(t) for t in s.d['mt']]
    start=1+max(v&1023 for r in mt for v in r); next_tile=start; cache={}; changed=set()
    protected={(x,y) for x0,y0 in ((7,13),(39,8),(39,25)) for x in range(x0,x0+3) for y in range(y0,y0+3)} | {(x,3) for x in range(16,20)} | {(8,4)}
    def surface(x,y,w,h,wall):
        cells={(a,b) for a in range(x,x+w) for b in range(y,y+h)}
        assert not cells&(protected|changed)
        assert all((s.cell(0,a,b)[1]==255) == wall for a,b in cells),cells
        assert all(s.cell(1,a,b)[0]==s.cell(2,a,b)[0]==0 for a,b in cells)
        im=image.crop((x*16,y*16,(x+w)*16,(y+h)*16))
        q=Image.new('P',im.size);q.putdata([min(range(1,16),key=lambda j:sum((a-b)**2 for a,b in zip(c,colors[j]))) for c in im.getdata()]);return q
    def install(q,x,y):
        nonlocal next_tile
        for j in range(q.height//16):
            for i in range(q.width//16):
                words=[]
                for k in range(4):
                    a,b=i*16+k%2*8,j*16+k//2*8
                    tile=q.crop((a,b,a+8,b+8)); key=tile.tobytes()
                    if key not in cache:
                        assert next_tile<512
                        cache[key]=next_tile;sheet.paste(tile,(next_tile%32*8,next_tile//32*8));next_tile+=1
                    words.append(pi<<12|cache[key])
                words=tuple(words)
                if words not in mt:mt.append(words)
                a,b=x+i,y+j; old=s.cell(0,a,b)
                rows[b][a]=m.hexcell(((old[0]&0xf000)|mt.index(words),old[1],old[2]));changed.add((a,b))
    # Bronze-framed counterweight shafts: on the existing blocked west wall.
    q=surface(3,12,1,3,True);d=ImageDraw.Draw(q)
    d.rectangle((3,1,14,46),fill=13,outline=8);d.rectangle((5,3,12,44),fill=12,outline=10)
    d.line((6,4,6,43),fill=2);d.line((11,4,11,43),fill=9)
    d.ellipse((4,4,13,13),fill=10,outline=1);d.ellipse((7,7,10,10),fill=13)
    d.line((8,12,8,29),fill=1);d.rectangle((5,27,12,38),fill=7,outline=12);d.line((6,28,11,28),fill=2);d.line((7,32,10,32),fill=9)
    d.rectangle((4,42,13,46),fill=10,outline=12);install(q,3,12)
    # Force: north-wall brass collimator, twin guide bearings, cold glass.
    q=surface(39,3,3,2,True);d=ImageDraw.Draw(q)
    d.rectangle((1,5,46,29),fill=13,outline=8);d.line((2,6,45,6),fill=2)
    d.rectangle((4,9,43,24),fill=10,outline=12);d.line((5,10,42,10),fill=2)
    for cx in (9,38):
        d.rectangle((cx-4,12,cx+4,23),fill=7,outline=13);d.line((cx-3,13,cx+3,13),fill=1);d.line((cx,14,cx,22),fill=9)
    d.line((14,17,33,17),fill=2,width=3);d.ellipse((15,8,32,25),fill=12,outline=1,width=2)
    d.ellipse((19,12,28,21),fill=11,outline=2);d.line((21,14,25,14),fill=1);d.point((22,15),fill=1)
    d.rectangle((20,25,27,29),fill=9,outline=13);install(q,39,3)
    # Reveal: separate sidereal instrument, a star chart within a brass armillary.
    q=surface(37,21,3,2,True);d=ImageDraw.Draw(q)
    d.rectangle((2,3,45,29),fill=13,outline=8);d.rectangle((4,5,43,26),fill=11,outline=2)
    for px,py in [(8,9),(12,20),(35,8),(39,19),(31,23),(17,7)]:d.point((px,py),fill=1)
    d.ellipse((13,5,35,27),outline=2,width=2);d.ellipse((18,5,30,27),outline=7);d.line((14,20,34,11),fill=1);d.line((14,12,34,20),fill=2)
    d.ellipse((21,13,27,19),fill=14,outline=15);d.point((23,15),fill=1)
    d.rectangle((20,27,28,29),fill=10,outline=12);install(q,37,21)
    # Main nave: flush circular meridian inlay, walkable and not a fourth lens.
    q=surface(16,12,4,4,False);d=ImageDraw.Draw(q)
    d.ellipse((4,4,59,59),outline=12,width=2);d.ellipse((6,6,57,57),outline=2);d.ellipse((12,12,51,51),outline=10)
    d.line((31,0,31,63),fill=12,width=2);d.line((32,0,32,63),fill=2)
    d.line((0,31,63,31),fill=12,width=2);d.line((0,32,63,32),fill=2)
    for a,b in [(32,10),(32,53),(10,32),(53,32),(17,17),(46,17),(17,46),(46,46)]:d.polygon([(a,b-3),(a+2,b),(a,b+3),(a-2,b)],fill=2,outline=12)
    d.ellipse((23,23,40,40),fill=10,outline=12);d.polygon([(31,25),(37,31),(31,37),(25,31)],fill=2,outline=13);d.point((31,31),fill=1);install(q,16,12)
    # Fine parallel brass tracks through the east service gallery, indicating
    # the optical connection without implying an additional cast target.
    for x in range(23,39):
        q=surface(x,17,1,1,False);d=ImageDraw.Draw(q)
        for yy in (6,10):d.line((0,yy,15,yy),fill=12);d.line((0,yy+1,15,yy+1),fill=2)
        if x%4==0:d.rectangle((6,4,9,12),fill=10,outline=12);d.line((7,5,8,5),fill=1)
        install(q,x,17)
    for y in (13,14,15,20,21,22):
        q=surface(40,y,1,1,False);d=ImageDraw.Draw(q)
        for xx in (5,10):d.line((xx,0,xx,15),fill=12);d.line((xx+1,0,xx+1,15),fill=2)
        install(q,40,y)
    assert all(r.split(':')[1:]==o.split(':')[1:] for rr,oo in zip(rows,orig) for r,o in zip(rr,oo))
    assert {(x,y) for y,(rr,oo) in enumerate(zip(rows,orig)) for x,(r,o) in enumerate(zip(rr,oo)) if r!=o}==changed
    floor={(x,y) for y in range(s.H) for x in range(s.W) if s.cell(0,x,y)[1]!=255};assert af._connected(floor)
    (p/'map.txt').write_text(text[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],mt,True))
    sheet.save(p/'tiles_a.png')
    print('authored cells',len(changed),'new tiles',next_tile-start,'new metatiles',len(mt)-len(s.d['mt']),'collision preserved',len(floor))
if __name__=='__main__':build()
