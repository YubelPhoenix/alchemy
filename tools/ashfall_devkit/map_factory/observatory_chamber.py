#!/usr/bin/env python3
"""Append-only western observation chamber; preserve existing lens stashes."""
from PIL import Image, ImageDraw
import mapfab as m
import assetforge as af

REF='fab_observatory_desert_hall'
def build():
    s=m.Source.get(REF)
    assert (s.W,s.H,s.offs)==(36,32,[(0,0),(36,0),(0,32)])
    p=m.ROOT/m.MAPDIR/REF
    lines=(p/'map.txt').read_text().splitlines(); rows=[line.split() for line in lines[1:]]
    old=[r[:] for r in rows]
    def copy(x,y,sx,sy):
        assert int(old[y][x].split(':')[1],16)==255
        rows[y][x]=m.hexcell(s.cell(0,sx,sy))
    for y in (2,3):
        for x in range(6,11):copy(x,y,x,y+4)
    for y in range(4,8):
        for x in (5,11):copy(x,y,x,10+(y%2))
    for y in range(4,7):
        for x in range(6,11):copy(x,y,6+x%2,16+y%2)
    for x in (8,9):copy(x,7,6+x%2,16)
    # Engraved bronze star chart lies flush with the floor.
    im,_=m.project().render(s.row)
    src=im.crop((6*16,16*16,7*16,17*16)).convert('RGB')
    d=ImageDraw.Draw(src);d.rectangle((1,1,14,14),fill=(104,72,48),outline=(200,160,104))
    d.ellipse((3,3,12,12),outline=(208,184,128));d.line((8,3,8,12),fill=(184,144,88));d.line((3,8,12,8),fill=(184,144,88));d.point((8,8),fill=(248,224,160))
    pal=Image.open(p/'palette.png'); palette=pal.getpalette(); sheet=Image.open(p/'tiles_a.png').copy()
    mt=[tuple(t) for t in s.d['mt']]; start=1+max(v&1023 for r in mt for v in r)
    assert start+4<=512
    pi=3; colors=[tuple(palette[(pi*16+j)*3:(pi*16+j+1)*3]) for j in range(16)]
    q=Image.new('P',(16,16));q.putdata([min(range(1,16),key=lambda j:sum((a-b)**2 for a,b in zip(c,colors[j]))) for c in src.getdata()])
    words=[]
    for k in range(4):
        x,y=k%2*8,k//2*8;idx=start+k
        sheet.paste(q.crop((x,y,x+8,y+8)),(idx%32*8,idx//32*8));words.append(pi<<12|idx)
    rows[4][8]=m.hexcell((0x8000|len(mt),50,0));mt.append(tuple(words))
    changed={(x,y) for y,r in enumerate(rows) for x,v in enumerate(r) if v!=old[y][x]}
    assert all(5<=x<=11 and 2<=y<=7 for x,y in changed)
    def walk(grid):return {(x,y) for y in range(32) for x in range(36) if int(grid[y][x].split(':')[1],16)!=255}
    assert walk(old)<=walk(rows) and af._connected(walk(rows))
    (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
    (p/'metatiles.tsv').write_text(m.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',mt,True))
    sheet.save(p/'tiles_a.png')
    print('changed cells',len(changed),'connected floor',len(walk(old)),'->',len(walk(rows)))
if __name__=='__main__':build()
