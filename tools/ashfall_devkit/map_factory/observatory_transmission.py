"""R347: author a live optical strip on the existing brass gallery.
Run on the unmodified R346 hall. Map Factory reads exact native words;
Statepack proves the new state, relocated to a verified unused spare row.
No palette, visible base grid, geometry, trigger or previous donor change.
"""
from PIL import Image, ImageDraw
import mapfab as m
import statepack

REF='fab_observatory_desert_hall'

def build():
    s=m.Source.get(REF)
    assert (s.W,s.H,s.offs)==(48,32,[(0,0),(48,0),(0,32)])
    p=m.ROOT/m.MAPDIR/REF
    text=(p/'map.txt').read_text().splitlines(); rows=[r.split() for r in text[1:]]
    assert all(rows[1][x]=='0:ff:0' for x in range(96,112))
    mt=[tuple(t) for t in s.d['mt']]; start=1+max(v&1023 for r in mt for v in r)
    sheet=Image.open(p/'tiles_a.png').copy(); cache={}; next_tile=start
    a=[[s.cell(l,x,y) for y in range(s.H) for x in range(s.W)] for l in range(3)]
    b=[r[:] for r in a]
    for x in range(23,39):
        old=s.cell(0,x,17); assert old[1:]==(0,0)
        assert all(s.cell(l,x,17)[0]==0 for l in (1,2))
        words=mt[old[0]&0xfff]; im=Image.new('P',(16,16)); im.putpalette(sheet.getpalette())
        for k,w in enumerate(words):
            assert w>>12==6 and not w&0xc00
            n=w&1023; im.paste(sheet.crop((n%32*8,n//32*8,n%32*8+8,n//32*8+8)),(k%2*8,k//2*8))
        d=ImageDraw.Draw(im)
        # An illuminated conduit follows the actual brass track, not a new walkable obstacle.
        d.line((0,6,15,6),fill=14); d.line((0,7,15,7),fill=15)
        d.line((0,10,15,10),fill=14); d.line((0,11,15,11),fill=15)
        if x%4==0:
            d.rectangle((6,5,9,12),outline=14);d.rectangle((7,7,8,10),fill=15)
        new=[]
        for k in range(4):
            i,j=k%2*8,k//2*8; tile=im.crop((i,j,i+8,j+8)); key=tile.tobytes()
            if key not in cache:
                assert next_tile<512
                cache[key]=next_tile;sheet.paste(tile,(next_tile%32*8,next_tile//32*8));next_tile+=1
            new.append(0x6000|cache[key])
        new=tuple(new)
        if new not in mt:mt.append(new)
        b[0][17*48+x]=((old[0]&0xf000)|mt.index(new),*old[1:])
    spare,strips=statepack.pack([a,b],48,32)
    assert not statepack.verify([a,b],spare,strips,48,32)
    assert strips==[[(96,0,16,23,17)]]
    for (x,y),cell in spare.items(): rows[y+1][x]=m.hexcell(cell)
    (p/'map.txt').write_text(text[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],mt,True))
    sheet.save(p/'tiles_a.png')
    print('statepack verified 16 visible cells; relocated to unused donor row 1;',next_tile-start,'new tiles;',len(mt)-len(s.d['mt']),'new metatiles')
if __name__=='__main__':build()
