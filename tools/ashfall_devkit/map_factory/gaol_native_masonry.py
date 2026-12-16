#!/usr/bin/env python3
"""Selective TLA stonework transplant into the three existing Gaol maps.
Preserves all grid behavior/shape words, existing overlay IDs and strips.
Run once on the pre-masonry maps. No new scene or tile animation channels.
"""
from PIL import Image
from tla_moonlight import load,metatile,PIN
import mapfab,viewer

ROOMS=('intake','ward')
DONOR=183
FLOORS=((12,20),(13,20),(14,20),(12,21),(13,21),(14,21))
WALLS=((9,17),(10,17),(11,17))

def paint(d,li,words):
    im=Image.new('RGBA',(16,16));base=d['header'][7+li]
    for k,e in enumerate(words):
        a=base*512+(e&1023);p=e>>12
        if not 512<=a<2048 or p>=14:continue
        tile=Image.new('RGBA',(8,8));tile.putdata([(*d['palette'][p*16+c],255) if c else (0,0,0,0) for c in viewer.tile_pixels(d['art'],a,e)])
        im.paste(tile,(k%2*8,k//2*8))
    return im

def donor_cell(d,x,y):
    im=Image.new('RGBA',(16,16))
    for l in sorted(range(3),key=lambda j:(d['header'][4+j],-j),reverse=True):
        im.alpha_composite(paint(d,l,metatile(d,l,x,y)))
    assert im.getchannel('A').getextrema()==(255,255)
    return im.convert('RGB')

def tint(im,wall):
    # Retain native stone shading and pixel patterns; adjust material to the
    # Gaol's cool gray/earth palette (native 5-bit channel precision).
    out=im.copy(); colors=[]
    for r,g,b in im.getdata():
        lum=(2*r+4*g+b)//7
        if wall: c=(lum*.63+8,lum*.59+8,lum*.56+12)
        else: c=(lum*.53,lum*.56,lum*.60+4)
        colors.append(tuple(max(8,min(248,int(v/8+.5)*8)) for v in c))
    out.putdata(colors);return out

def install(room,d):
    s=mapfab.Source.get('map_editor_gaol'+room); p=mapfab.ROOT/'games/tbs/src/map'/s.dir
    mt=[list(r) for r in s.d['mt']]; assert len(mt)==434,'Run only on original layout'
    old=s.d;used={v[0]&4095 for v in old['cells']}
    # Protect every existing metatile reference, including offscreen state strips.
    # Conservative union across both bases protects cells even outside their layers.
    busy={base*512+(word&1023) for i in used for word in mt[i] for base in (0,2)}
    busy.update(512+i for i in old['animationInventory']['destinationTiles'])
    # Map-local palette rows 8, 9 and 10 were unused by all live and strip art.
    assert not {8,9,10}&{w>>12 for i in used for w in mt[i]}
    palette=Image.open(p/'palette.png').convert('RGB'); sheets=[Image.open(p/f'tiles_{c}.png').copy() for c in 'abc']
    slots={base:iter(a for a in range(base,base+512) if a not in busy) for base in (512,1024)}
    stored={}
    def pack(images,row,base):
        colors=sorted(set(c for im in images for c in im.getdata()))
        assert len(colors)<=15,(room,row,len(colors))
        for k,c in enumerate(colors,1): palette.putpixel((k,row),c)
        table={c:i+1 for i,c in enumerate(colors)}; result=[]
        for im in images:
            words=[]
            for k in range(4):
                x,y=k%2*8,k//2*8;px=tuple(table[c] for c in im.crop((x,y,x+8,y+8)).getdata());key=(base,px)
                if key not in stored:
                    a=next(slots[base]); stored[key]=a; sh,i=divmod(a,512); sheet=sheets[sh-1];sx,sy=(i%32)*8,(i//32)*8
                    tile=Image.new('P',(8,8));tile.putdata(px);sheet.paste(tile,(sx,sy))
                a=stored[key]; word=a if base==512 else a-1024
                assert 0<=word<1024;words.append(row<<12|word)
            result.append(words)
        return result
    floors=[tint(donor_cell(d,*xy),False) for xy in FLOORS]
    walls=[tint(donor_cell(d,*xy),True) for xy in WALLS]
    # Keep the original torch flame, mount and colors, replacing only masonry.
    torch=walls[0].copy(); orig=paint(old,2,mt[426]);
    for y in range(16):
        for x in range(16):
            r,g,b,a=orig.getpixel((x,y))
            if a and r>g and g>b:torch.putpixel((x,y),(r,g,b))
    fw=pack(floors,8,512);ww=pack(walls,9,1024);tw=pack([torch],10,1024)[0]
    mt[101]=fw[0];mt.extend(fw[1:]);mt[416:419]=ww;mt[426]=tw
    # Update only the first field of existing floor cells. All flags, collision,
    # hidden state strips and the grate/lever/bed overlays remain unchanged.
    update_grid(p)
    write_metatiles(p,mt)
    pal=Image.new('P',palette.size); flat=[v for c in palette.getdata() for v in c];pal.putpalette(flat+[0]*(768-len(flat)));pal.putdata(list(range(224)));pal.save(p/'palette.png')
    for c,sh in zip('abc',sheets):
        if c!='c':sh.save(p/f'tiles_{c}.png')
    print(room,len(stored),'new tile slots',len(mt),'metatiles')

def update_grid(p):
    lines=(p/'map.txt').read_text().splitlines(); grid=[r.split() for r in lines[1:]]
    for y,r in enumerate(grid):
        for x,v in enumerate(r):
            fields=v.split(':')
            if int(fields[0],16)==101 and int(fields[1],16)==0:
                variant=(x*13+y*7+(x*y)%5)%len(FLOORS)
                fields[0]=f'{101 if not variant else 433+variant:x}';r[x]=':'.join(fields)
    (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n')

def write_metatiles(p,mt):
    (p/'metatiles.tsv').write_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16\n'+'\n'.join('\t'.join(hex(v) for v in r) for r in mt)+'\n')

def install_archive():
    # The archive's map row borrows the ward's palette and all four sheets.
    # Keep its own metatile table and share exactly the new masonry entries.
    base=mapfab.ROOT/'games/tbs/src/map'
    p=base/'map_editor_gaolarchive'; ward=base/'map_editor_gaolward'
    a=mapfab.Source.get('map_editor_gaolarchive')
    w=mapfab.Source.get('map_editor_gaolward')
    assert a.labels[1:6]==w.labels[1:6]
    mt=[list(row) for row in a.d['mt']]; assert len(mt)==434
    rows=viewer.table((ward/'metatiles.tsv').read_text(),['u16']*4)
    for i in [101,416,417,418,426]:mt[i]=list(rows[i])
    mt.extend(rows[434:439]);write_metatiles(p,mt);update_grid(p)

if __name__=='__main__':
    donor=load(DONOR)
    for room in ROOMS:install(room,donor)
    install_archive()
