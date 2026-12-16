#!/usr/bin/env python3
"""Append-only Sanctum masonry/inlay polish. Input is the pre-Round149 native map.
No visible behavior/shape word or ritual art strip changes. Two seal templates
move to unused grid space, so neither door state is visible in the wrong room.
"""
from pathlib import Path
import argparse
import shutil
from PIL import Image, ImageDraw
import mapfab

COLORS=[(8,8,16),(24,32,40),(32,40,48),(40,48,56),(48,56,72),
        (56,64,80),(64,72,88),(72,88,104),(80,96,112),(96,112,136),
        (112,128,152),(120,136,160),(120,104,72),(160,144,104),(208,184,128)]
DARK,SHADOW,EDGE,STONE,BRASS,GLINT=COLORS[1],COLORS[3],COLORS[7],COLORS[10],COLORS[13],COLORS[14]


def polish(src,out):
    out.mkdir(parents=True,exist_ok=True)
    for p in src.iterdir():
        if p.is_file():shutil.copy2(p,out/p.name)
    mt,shapes=mapfab.read_tables(src)
    mt=[tuple(r) for r in mt]
    assert len(mt)==141 and max(w&1023 for r in mt for w in r)==332
    lines=(src/'map.txt').read_text().splitlines();rows=[r.split() for r in lines[1:]]
    assert 103<=len(rows)<=128 and all(len(r)==128 for r in rows)
    palette=Image.open(src/'palette.png').copy(); pal=palette.getpalette()
    assert all(w>>12<8 for r in mt for w in r)
    for j,c in enumerate([(0,0,0)]+COLORS):pal[8*48+j*3:8*48+j*3+3]=c
    palette.putpalette(pal);palette.save(out/'palette.png')
    sheets=[Image.open(src/f'tiles_{c}.png').copy() for c in 'ab']
    def tile(i):
        j,k=divmod(i,512);return sheets[j].crop((k%32*8,k//32*8,k%32*8+8,k//32*8+8))
    def ground(x,y):
        m=mt[int(rows[y][x].split(':')[0],16)&4095]; im=Image.new('RGB',(16,16))
        for k,w in enumerate(m):
            pix=list(tile(w&1023).getdata());q=Image.new('RGB',(8,8));p=w>>12
            q.putdata([tuple(pal[(p*16+v)*3:(p*16+v)*3+3]) for v in pix]);im.paste(q,(k%2*8,k//2*8))
        return im
    def canvas(x,y,w,h):
        im=Image.new('RGB',(w*16,h*16))
        for j in range(h):
            for i in range(w):im.paste(ground(x+i,y+j),(i*16,j*16))
        return im
    next_tile=333; indexed={tuple(tile(i).getdata()):i for i in range(next_tile)}
    def encode(im):
        nonlocal next_tile
        pix=[1+min(range(15),key=lambda j:sum((v-c)**2 for v,c in zip(p,COLORS[j]))) for p in im.getdata()];q=Image.new('P',(16,16));q.putdata(pix)
        words=[]
        for k in range(4):
            x,y=k%2*8,k//2*8; a=q.crop((x,y,x+8,y+8));key=tuple(a.getdata())
            if key not in indexed:
                assert next_tile<1024
                j,i=divmod(next_tile,512);sheets[j].paste(a,(i%32*8,i//32*8));indexed[key]=next_tile;next_tile+=1
            words.append(8<<12|indexed[key])
        words=tuple(words)
        if words not in mt:mt.append(words)
        return 0x8000|mt.index(words)
    def stamp(im,x,y,behavior=None):
        for j in range(im.height//16):
            for i in range(im.width//16):
                f=rows[y+j][x+i].split(':'); f[0]=f'{encode(im.crop((i*16,j*16,i*16+16,j*16+16))):x}'
                if behavior is not None:f[1]=f'{behavior:x}'
                rows[y+j][x+i]=':'.join(f)
    # The archive's relief depicts two incomplete interlocking rings, cut into
    # the existing north wall. It is an architectural hint, not a lore reveal.
    mural=canvas(19,1,10,2);d=ImageDraw.Draw(mural)
    d.rectangle((1,1,158,30),fill=SHADOW,outline=DARK);d.rectangle((4,3,155,27),outline=EDGE,width=2)
    for x in (8,146):
        d.rectangle((x,4,x+5,26),fill=EDGE,outline=DARK);d.line((x+1,5,x+1,25),fill=STONE)
    for cx in (72,88):
        d.ellipse((cx-13,3,cx+13,27),outline=DARK,width=3);d.ellipse((cx-12,4,cx+12,26),outline=BRASS,width=2)
    d.line((79,1,82,8,77,13,83,19,79,31),fill=DARK,width=2)
    for x in (27,39,51,108,120,132):
        d.polygon([(x,9),(x+3,15),(x,21),(x-3,15)],outline=EDGE);d.point((x,15),fill=BRASS)
    stamp(mural,19,1)
    # Floor-flush plaques: readable surfaces, not new obstacles. The examination
    # cells stay at their exact original coordinates; the victory spawn remains clear.
    for cx,cy in ((23,5),(23,34)):
        q=canvas(cx-1,cy,3,1);d=ImageDraw.Draw(q)
        d.rectangle((6,2,41,13),fill=DARK,outline=EDGE);d.rectangle((8,3,39,11),fill=SHADOW,outline=BRASS)
        for yy in (5,8):
            for xx in (12,19,27,34):d.line((xx,yy,xx+3,yy),fill=GLINT if xx in (19,27) else EDGE)
        stamp(q,cx-1,cy)
    # Carved wall niches above the four chambers. All are in already solid cells.
    for i,(cx,cy) in enumerate(((10,12),(38,12),(10,23),(38,23))):
        q=canvas(cx-1,cy,3,1);d=ImageDraw.Draw(q)
        d.rectangle((4,0,43,15),fill=SHADOW,outline=DARK);d.rectangle((7,2,40,13),outline=EDGE)
        d.rectangle((16,2,31,14),fill=DARK,outline=BRASS)
        if i==0:
            d.line((24,4,24,12),fill=GLINT);d.line((19,6,29,10),fill=GLINT);d.line((19,10,29,6),fill=GLINT)
        elif i==1:d.line((24,12,24,5,20,3),fill=GLINT);d.line((24,8,29,5),fill=GLINT)
        elif i==2:d.polygon([(24,3),(30,8),(24,13),(18,8)],outline=GLINT)
        else:d.ellipse((18,5,30,11),outline=GLINT);d.point((24,8),fill=GLINT)
        stamp(q,cx-1,cy)
    # Door templates live beyond every layer and every 3x3 rite strip.
    assert all(rows[100][x]=='0:ff:0' for x in range(120,124))
    closed=canvas(23,12,2,1);d=ImageDraw.Draw(closed)
    d.rectangle((0,0,31,15),fill=DARK);d.rectangle((1,0,14,14),fill=SHADOW,outline=EDGE);d.rectangle((17,0,30,14),fill=SHADOW,outline=EDGE)
    for x in (8,24):d.polygon([(x,3),(x+5,7),(x,12),(x-5,7)],outline=BRASS);d.point((x,7),fill=GLINT)
    d.line((15,0,15,15),fill=DARK,width=2);d.line((1,14,30,14),fill=DARK)
    opened=canvas(23,12,2,1);d=ImageDraw.Draw(opened)
    d.rectangle((0,3,31,12),fill=SHADOW);d.line((0,3,31,3),fill=BRASS);d.line((0,7,31,7),fill=EDGE);d.line((0,12,31,12),fill=DARK)
    stamp(closed,120,100,255);stamp(opened,122,100,0);stamp(opened,23,12)
    # Frame the door with two solid pilasters; no changes to adjacent floor.
    for x in (22,25):
        q=canvas(x,11,1,2);d=ImageDraw.Draw(q)
        d.rectangle((1,0,14,31),fill=SHADOW,outline=DARK);d.rectangle((3,4,12,27),fill=EDGE,outline=DARK)
        d.line((4,5,4,26),fill=STONE);d.rectangle((1,0,14,4),fill=EDGE,outline=DARK);d.rectangle((1,27,14,31),fill=EDGE,outline=DARK)
        stamp(q,x,11)
    for c,sh in zip('ab',sheets):sh.save(out/f'tiles_{c}.png')
    (out/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',mt,True))
    return {'tiles':next_tile,'metatiles':len(mt),'palette_rows':9}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(polish(a.source,a.out))
