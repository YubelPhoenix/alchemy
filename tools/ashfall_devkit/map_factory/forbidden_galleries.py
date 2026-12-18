#!/usr/bin/env python3
"""Carve two alternate north/south routes, reusing native Sanctum masonry.
No old floor, ritual state strip, layer, actor or seal cell is overwritten.
"""
import mapfab as m
import assetforge as af
from PIL import Image, ImageDraw

REF='fab_forbidden_sanctum'

def build():
    s=m.Source.get(REF); assert (s.W,s.H,s.offs)==(48,42,[(0,0),(48,0),(0,42)])
    p=m.ROOT/m.MAPDIR/REF
    lines=(p/'map.txt').read_text().splitlines(); rows=[r.split() for r in lines[1:]]; old=[r[:] for r in rows]
    def put(x,y,cell):
        assert int(old[y][x].split(':')[1],16)==255
        rows[y][x]=m.hexcell(cell)
    for first in (17,26):
        for y in range(18,27):
            for x in range(first,first+5):
                assert s.cell(1,x,y)==s.cell(2,x,y)==(0,0,0)
                put(x,y,s.cell(0,6+(x+y)%3,19+y%2))
        # Fill the missing masonry on the two outer wall columns.
        for x in (first-1,first+5):
            for y in (22,23):
                if s.cell(0,x,y)[0]&4095==13:put(x,y,s.cell(0,x,20))
    # Two distinct floor-flush metal inscriptions. Keep the existing plaque
    # ends, append only the center tiles with a separate engraved motif.
    mt=[tuple(t) for t in s.d['mt']]; start=1+max(v&1023 for r in mt for v in r)
    assert start+8<=512
    pal=Image.open(p/'palette.png').getpalette(); sheet=Image.open(p/'tiles_a.png').copy()
    im,_=m.project().render(s.row)
    for i,cx in enumerate((19,28)):
        for dx in (-1,1):put(cx+dx,22,s.cell(0,23+dx,34))
        q=im.crop((23*16,34*16,24*16,35*16)).convert('RGB');d=ImageDraw.Draw(q)
        d.rectangle((1,4,14,11),fill=(32,40,48),outline=(160,144,104))
        if i==0:
            d.line((2,6,6,6,9,9,13,9),fill=(208,184,128));d.line((2,9,6,9,9,6,13,6),fill=(208,184,128))
        else:
            d.line((2,6,6,6,6,9,13,9),fill=(208,184,128));d.line((8,5,8,10),fill=(208,184,128))
        pi=8;colors=[tuple(pal[(pi*16+j)*3:(pi*16+j+1)*3]) for j in range(16)]
        indexed=Image.new('P',(16,16));indexed.putdata([min(range(1,16),key=lambda j:sum((a-b)**2 for a,b in zip(c,colors[j]))) for c in q.getdata()]);words=[]
        for k in range(4):
            x,y=k%2*8,k//2*8;idx=start+i*4+k
            sheet.paste(indexed.crop((x,y,x+8,y+8)),(idx%32*8,idx//32*8));words.append(pi<<12|idx)
        put(cx,22,(0x8000|len(mt),53+i,0));mt.append(tuple(words))
    def walk(grid):return {(x,y) for y in range(42) for x in range(48) if int(grid[y][x].split(':')[1],16)!=255}
    a,b=walk(old),walk(rows);assert a<=b and len(b-a)==90 and af._connected(b)
    assert all(int(rows[y][x].split(':')[1],16)==0 for y in range(18,27) for x in (17,21,26,30))
    (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (p/'metatiles.tsv').write_text(m.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',mt,True));sheet.save(p/'tiles_a.png')
    print('connected floor',len(a),'->',len(b))
if __name__=='__main__':build()
