#!/usr/bin/env python3
"""Replace Blackmere's custom stone paving and masonry with TLA stone art.
Keep the gate openings, iron railings, lamp indices and all event/shape data.
The depot and houses are deliberately not modified by this material pass.
"""
from PIL import Image
from gaol_native_masonry import paint, donor_cell, write_metatiles, DONOR
from tla_moonlight import load
import mapfab

FLOOR_ID=906
WALL_IDS=(805,806,807,811,812,813)
ROW=9

def install():
    s=mapfab.Source.get('map_editor_blackmere');p=mapfab.ROOT/'games/tbs/src/map'/s.dir
    d=s.d;mt=[list(r) for r in d['mt']];assert len(mt)==907
    used={v[0]&4095 for v in d['cells']}
    assert ROW not in {e>>12 for i in used for e in mt[i]}
    busy={base*512+(e&1023) for i in used for e in mt[i] for base in (0,2)}
    busy.update(512+i for i in d['animationInventory']['destinationTiles'])
    donor=load(DONOR)
    palette=Image.open(p/'palette.png').convert('RGB')
    sheets=[Image.open(p/f'tiles_{c}.png').copy() for c in 'abc']
    # Native floor texture remains visibly separate from the gray-brown wall.
    def shade(im,wall):
        out=Image.new('RGBA',im.size);pixels=[]
        for r,g,b,a in im.convert('RGBA').getdata():
            v=(2*r+4*g+b)//7
            if wall:rgb=(v*.68+8,v*.65+8,v*.60+8)
            else:rgb=(v*.46+12,v*.48+16,v*.47+16)
            pixels.append(tuple(max(8,min(248,int(q/8+.5)*8)) for q in rgb)+(a,))
        out.putdata(pixels);return out
    floors=[shade(donor_cell(donor,*xy),False) for xy in ((12,20),(13,20),(14,20),(12,21),(13,21),(14,21))]
    walls=[]
    for i,mid in enumerate(WALL_IDS):
        old=paint(d,1,mt[mid]);a=old.getchannel('A')
        stone=shade(donor_cell(donor,9+i%3,17),True)
        # Preserve the old silhouettes, top edge and ironwork. Replace only
        # the brick face, with the original edge shadows for continuity.
        for y in range(16):
            for x in range(16):
                r,g,b,alpha=old.getpixel((x,y));
                if not alpha:stone.putpixel((x,y),(0,0,0,0));continue
                if y<4 or r<36 or (mid in (812,813) and x<4):
                    lum=(2*r+4*g+b)//7;v=int(lum/8+.5)*8
                    stone.putpixel((x,y),(v,v,v,255))
        assert stone.getchannel('A').tobytes()==a.tobytes()
        walls.append(stone)
    all_images=floors+walls
    colors=sorted({rgb[:3] for im in all_images for rgb in im.getdata() if rgb[3]})
    if len(colors)>15:
        strip=Image.new('RGB',(16*len(all_images),16));
        for i,im in enumerate(all_images):strip.paste(im.convert('RGB'),(16*i,0))
        # Use a common 15-color palette, retaining native hardware precision.
        q=strip.quantize(colors=15,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
        raw=q.getpalette()[:45];colors=sorted(set(tuple(min(248,int(v/8+.5)*8) for v in raw[i:i+3]) for i in range(0,len(raw),3)))
    assert len(colors)<=15
    for k,c in enumerate(colors,1):palette.putpixel((k,ROW),c)
    def index(rgb):
        return 0 if not rgb[3] else 1+min(range(len(colors)),key=lambda i:sum((rgb[k]-colors[i][k])**2 for k in range(3)))
    stored={};slots={base:iter(a for a in range(base,base+512) if a not in busy) for base in (512,1024)}
    def pack(im,base):
        words=[]
        for k in range(4):
            x,y=k%2*8,k//2*8;px=tuple(index(v) for v in im.crop((x,y,x+8,y+8)).getdata());key=(base,px)
            if key not in stored:
                a=next(slots[base]);stored[key]=a;sh,n=divmod(a,512);tile=Image.new('P',(8,8));tile.putdata(px);sheets[sh-1].paste(tile,((n%32)*8,(n//32)*8))
            a=stored[key];word=a if base==512 else a-1024;words.append(ROW<<12|word)
        return words
    fw=[pack(im,512) for im in floors];mt[FLOOR_ID]=fw[0];mt.extend(fw[1:]);
    for mid,im in zip(WALL_IDS,walls):mt[mid]=pack(im,1024)
    lines=(p/'map.txt').read_text().splitlines();grid=[r.split() for r in lines[1:]]
    for y,r in enumerate(grid):
        for x,v in enumerate(r):
            f=v.split(':')
            if int(f[0],16)&4095==FLOOR_ID and int(f[1],16)==0:
                n=(13*x+7*y+x*y%5)%len(floors)
                f[0]=f'{(int(f[0],16)&0xf000)|(FLOOR_ID+n):x}';r[x]=':'.join(f)
    (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n');write_metatiles(p,mt)
    pal=Image.new('P',palette.size);flat=[v for c in palette.getdata() for v in c];pal.putpalette(flat+[0]*(768-len(flat)));pal.putdata(list(range(224)));pal.save(p/'palette.png')
    for c,sh in zip('ab',sheets):sh.save(p/f'tiles_{c}.png')
    print(len(stored),'new tiles; palette',ROW,len(colors),'colors')

if __name__=='__main__':install()
