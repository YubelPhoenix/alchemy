#!/usr/bin/env python3
"""Harmel central memorial court: native TLA masonry, without changing collision.
Use exactly the four unused live floor tile slots in the local tileset. Preserve
all overlays, boundary fragments, stairs and portal triggers. Run once on R73.
"""
from pathlib import Path
from PIL import Image
import mapfab
from gaol_native_masonry import donor_cell, write_metatiles
from tla_moonlight import load

COURT={(x,y) for y in range(5,9) for x in range(18,21)} | {(18,4),(19,4),(18,3),(19,3)} | {(x,8) for x in range(16,23)}

def install():
    s=mapfab.Source.get('map_editor_exporttrial');p=mapfab.ROOT/'games/tbs/src/map'/s.dir
    mt=[list(r) for r in s.d['mt']];assert len(mt)==1051
    busy={base*512+(w&1023) for y in range(s.H) for x in range(s.W) for l,base in enumerate(s.d['header'][7:10]) for w in mt[s.cell(l,x,y)[0]&4095]}
    slots=sorted(set(range(512,1536))-busy);assert slots==[1532,1533,1534,1535]
    # The donor is a complete floor cell; remap its colors to Harmel's existing
    # weathered masonry row rather than changing the palette shared by old art.
    im=donor_cell(load(183),12,21);pal=s.d['palette'][96:112]
    pixels=[]
    for r,g,b in im.getdata():
        lum=(2*r+4*g+b)//7
        c=(lum*.86+12,lum*.84+10,lum*.78+10)
        pixels.append(min(range(1,16),key=lambda j:sum((v-w)**2 for v,w in zip(c,pal[j]))))
    tile=Image.new('P',(16,16));tile.putdata(pixels)
    sheet=Image.open(p/'tiles_b.png').copy()
    for k,a in enumerate(slots):
        i=a-1024;sheet.paste(tile.crop((k%2*8,k//2*8,k%2*8+8,k//2*8+8)),(i%32*8,i//32*8))
    mt.append([0x6000|(a-512) for a in slots]);
    table=p/'metatiles.tsv';table.write_text(table.read_text().rstrip('\n')+'\n'+'\t'.join(hex(v) for v in mt[-1])+'\n');sheet.save(p/'tiles_b.png')
    lines=(p/'map.txt').read_text().splitlines();grid=[r.split() for r in lines[1:]]
    for x,y in sorted(COURT):
        old=s.cell(0,x,y);assert old[1:]==(0,0), (x,y,old)
        assert s.cell(1,x,y)[0]&4095==40 and s.cell(2,x,y)[0]&4095==40
        grid[y][x]=f'{(old[0]&0xf000)|1051:x}:0:0'
    (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in grid)+'\n')
    print(len(COURT),'court positions, four unused tile slots, TLA map183 (12,21)')

if __name__=='__main__':install()
