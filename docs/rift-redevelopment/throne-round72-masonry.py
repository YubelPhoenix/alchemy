"""Round 72: native architectural repair, preserving physical layer offsets.
Run from repository root on Round 71. Source is the existing local throne art.
No art sheet, palette, resource, exit, actor, script or collision change.
"""
from pathlib import Path
import sys
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
s=m.Source.get('map_180'); p=Path('games/tbs/src/map/map_180'); t=m.Tables(s,full=True)
assert s.offs==[(0,0),(0,45),(50,0)]
rows=(p/'map.txt').read_text().splitlines(); header=rows[0]; grid=[row.split() for row in rows[1:]]
changes=set()
def art(li,x,y,value):
    a=s.cell(li,x,y); ox,oy=s.offs[li]; assert grid[y+oy][x+ox]==m.hexcell(a)
    b=((a[0]&0xf000)|(value&4095),a[1],a[2]); grid[y+oy][x+ox]=m.hexcell(b)
    if a!=b:changes.add((li,x,y))
def copy(x,y,sx,sy):
    for li in range(3):art(li,x,y,s.cell(li,sx,sy)[0])
# Replace opaque, badly quantized monuments with two coherent pairs of carved
# native piers at the dais and lantern-bearing stone piers in the side courts.
for ox,oy in ((16,6),(23,6),(13,18),(29,27)):
    for dy in range(3):
        for dx in range(2):
            x,y=ox+dx,oy+dy
            assert s.cell(0,x,y)[0]&4095==259+dy*2+dx and s.cell(0,x,y)[1:]==(255,0)
            if oy==6:
                # Left pier's column faces the seat; right pier mirrors it.
                sx=(16 if ox==16 else 23)+dx; sy=(2,3,4)[dy]
            else:
                # Complete native violet lamp, with its matching stone base.
                sx,sy=(10+dx,14+dy) if dy<2 else (27+dx,35)
            copy(x,y,sx,sy)
# Broaden the ceremonial inlay without introducing a collision or changing
# the silhouette choreography. Border uses the existing gray palette instead
# of gold and a muted violet palette mapping of the same native floor texture.
old=tuple(t.mt[0xf2]); muted=tuple((e&0xfff)|0x1000 for e in old)
assert muted in t.mt
# Original center strip remains violet; create paired violet shoulders.
# Extend the existing native purple inlay so the aisle is three cells wide.
shoulder=tuple(t.mt[0xf1])
if shoulder not in t.mt:t.mt.append(shoulder)
for y in range(11,33):
    for x in (19,21):
        a=s.cell(0,x,y); assert a[0]==0x410d and a[1:]==(0,0)
        art(0,x,y,t.mt.index(shoulder))
# Recolor the two small gold endcaps below the dais and three gold arrival
# cells to the existing muted gray variant so the gold remains on the throne.
for x,y in [(16,9),(24,9),(19,38),(20,38),(21,38)]:
    a=s.cell(0,x,y); assert a[0]==0x40f2 and a[1:]==(0,0)
    art(0,x,y,t.mt.index(muted))
(p/'map.txt').write_text(header+'\n'+'\n'.join(' '.join(row) for row in grid)+'\n')
(p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
print('Changed layer cells:',len(changes),'locations:',len({(x,y) for _,x,y in changes}),'metatiles:',len(t.mt))
