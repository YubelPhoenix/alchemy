#!/usr/bin/env python3
"""Give the three Gaol rooms a continuous native-stone circulation spine.
Only replace existing ordinary floor art; preserve every geometry/behavior word,
all trigger cells, props and old metatiles. Mirror open gate donor art into the
corresponding packed strip so release does not leave a mismatched threshold.
"""
from pathlib import Path
import re
from PIL import Image
import mapfab

ROOMS = ('intake', 'ward', 'archive')
FLOORS = (101, 434, 435, 436, 437, 438)
NEW = {m:439+i for i,m in enumerate(FLOORS)}
STRIPS = {'intake':('sIntakeOpen',), 'ward':('sWardEast','sWardWest','sWardBoth','sWardRelease'), 'archive':('sArchiveOpen',)}
ROW=7

# Main corridor and lateral circulation, not a random scatter of decorative tiles.
def spine(room,x,y):
    if room=='intake':
        return (12<=x<=15 and 0<=y<=22) or (3<=x<=24 and 12<=y<=13)
    if room=='ward':
        return (12<=x<=15 and 0<=y<=23) or (2<=x<=25 and 12<=y<=14)
    return (11<=x<=14 and 1<=y<=21) or (2<=x<=23 and 10<=y<=12)

def install():
    base=mapfab.ROOT/'games/tbs/src/map'
    strips=(mapfab.ROOT/'games/tbs/src/scene/gaol_strips.inc').read_text()
    for room in ROOMS:
        src=mapfab.Source.get('map_editor_gaol'+room); p=base/src.dir
        mt=src.d['mt']; assert len(mt)==439
        assert all(w>>12!=ROW for r in mt for w in r), 'palette row in use'
        # Reuse the full original TLA-derived floor cells. No new tile slots.
        newmt=[[ROW<<12|(w&0xfff) for w in mt[m]] for m in FLOORS]
        table=p/'metatiles.tsv';table.write_text(table.read_text().rstrip('\n')+'\n'+'\n'.join('\t'.join(hex(w) for w in r) for r in newmt)+'\n')
        if room!='archive':
            pal=Image.open(p/'palette.png').copy();rgb=pal.getpalette();assert rgb is not None
            for i,c in enumerate(src.d['palette'][128:144]):
                # Restrained warm gray passage, distinct from colder cell floors.
                if 1<=i<=6:
                    r,g,b=c;c=(min(248,r+32),min(248,g+16),min(248,b+0))
                j=(ROW*16+i)*3;rgb[j:j+3]=c
            pal.putpalette(rgb);pal.save(p/'palette.png')
        lines=(p/'map.txt').read_text().splitlines();g=[r.split() for r in lines[1:]]
        touched=set()
        def floor(x,y):
            a,b,c=g[y][x].split(':');m=int(a,16)
            if m&4095 in NEW and int(b,16)==0:
                g[y][x]=f'{(m&0xf000)|NEW[m&4095]:x}:{b}:{c}';touched.add((x,y))
        for y in range(src.H):
            for x in range(src.W):
                if spine(room,x,y):floor(x,y)
        for name in STRIPS[room]:
            body=strips.split('static const struct GaolStrip '+name+'[] = {',1)[1].split('};',1)[0]
            for sx,sy,w,dx,dy in (map(int,r) for r in re.findall(r'\{(-?\d+), (\d+), (\d+), (\d+), (\d+)\}',body)):
                if sx<0 or dy>=src.H or dx>=src.W:continue
                for i in range(w):
                    if spine(room,dx+i,dy):floor(sx+i,sy)
        (p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in g)+'\n')
        print(room,len(touched),'floor cells including strip donors')

if __name__=='__main__':install()
