"""Round103: construct the east reliquary approach from native Venus architecture.
Existing Karis arena coordinates and original maze exit are unchanged. Only the
old Sanctum exit and its two-cell east wall are repurposed. New area is blocked
until the same earned Wraith victory opens the gate; no new persistent bits.
Run against b42c09f062; Map Factory source, append-only tables and grid writer.
"""
from pathlib import Path
from types import SimpleNamespace
from collections import deque
import json,sys
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab as m
s=m.Source.get('map_192'); v=m.Source.get('map_163')
assert (s.W,s.H)==(16,13) and s.d['header'][7:10]==v.d['header'][7:10]
p=Path('games/tbs/src/map/map_192'); W,H=34,16
assert s.cell(0,14,9)[1]==2 and s.cell(0,15,9)[1]==255
T=m.Tables(s,full=True)
# Existing visible layers copied exactly; added void is physically solid.
void=[(0,255,0),s.cell(1,0,0),(0,0,0)]
L=[[s.cell(li,x,y) if x<s.W and y<s.H else void[li] for y in range(H) for x in range(W)] for li in range(3)]

def put(src,x,y,sx,sy,behavior):
    for li in range(3):
        c=src.cell(li,sx,sy)
        for e in src.d['mt'][c[0]&4095]:
            a=src.d['header'][7+li]*512+(e&1023)
            assert m.viewer.tile_pixels(src.d['art'],a,e)==m.viewer.tile_pixels(s.d['art'],a,e),(x,y,sx,sy,li,a)
        # Do not import native donor triggers or physical shapes. The new
        # chamber is at the same elevation as the arena.
        word=T.adopt(src,(c[0],0,0),li)[0]
        L[li][y*W+x]=(word,behavior if li==0 else 0,0)

# Preserve a complete native Venus chamber (arched entry, relief, void
# recess, ring circulation and seal); use the Rift's palette. Every source
# event, exit and out-of-room zero is deliberately sanitized.
for sy in range(3,16):
    for sx in range(16,27):
        x,y=sx+5,sy-2
        b=v.cell(0,sx,sy)[1]
        walk=(17<=sx<=25 and 6<=sy<=13 and b==0)
        put(v,x,y,sx,sy,0 if walk else 255)
# Real exit under the donor's full north arch; close the original southern
# doorway by stamping a complete matching bottom-wall pair.
put(v,26,3,21,5,2)
# The native seal is an inspectable copy of the established ritual order.
# No new clue flag or item: the same inscription remains in the Sanctum.
assert L[0][10*W+26][1]==0
word,_,shape=L[0][10*W+26];L[0][10*W+26]=(word,50,shape)
for x in range(22,31): put(s,x,12,5,11,255)
for x in range(21,32):
    for li in range(3): L[li][13*W+x]=void[li]
# Cut away adjacent native rooms rather than importing their stray walls.
for y in range(4,12): put(s,31,y,15,min(y,10),255)
# Bridge corridor between old Mercury room and Venus reliquary. Use actual
# floor and wall art, with a matching top/bottom border and a two-tile gate.
for x in range(16,22):
    for y in (8,9):put(s,x,y,13,y,0)
    put(s,x,7,5,11,255);put(s,x,10,5,11,255)
for y in (8,9):put(s,22,y,13,y,0)
# Keep old entrance coordinate navigable for existing saves. Remove only
# its previous exit behavior; gate remains shut in base layer data.
old=L[0][9*W+14];L[0][9*W+14]=(old[0],0,old[2])
# Open-gate strips, one per raw layer window. Copy via MapGrid at victory
# and on later entry, preserving the old wall until the earned flag is set.
strips=[]
for li in range(3):
    strips.append([s.cell(li,13,y) for y in (8,9)])
    assert all(c[1]==0 for c in strips[-1])
# Independently prove floor connectivity and gate isolation. Restrict flood
# to actual room floor; old perimeter void is not new traversable content.
oldroom={(x,y) for y in range(3,11) for x in range(2,15) if L[0][y*W+x][1]!=255}
newroom={(x,y) for y in range(H) for x in range(16,W) if L[0][y*W+x][1] in (0,2,50)}
base=oldroom|newroom

def flood(points,start):
    got={start};todo=deque([start])
    while todo:
        x,y=todo.popleft()
        for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if q in points and q not in got:got.add(q);todo.append(q)
    return got
assert not flood(base,(8,4))&newroom
opened=flood(base|{(15,8),(15,9)},(8,4))
assert newroom<=opened and {(26,3),(26,4),(22,9),(30,9),(26,10)}<=opened,sorted(newroom-opened)
assert all(L[li][y*W+x]==s.cell(li,x,y) for li in range(3) for y in range(s.H) for x in range(s.W) if (li,x,y)!=(0,14,9))
fill=(0,255,0)
raw=m.grid_text(SimpleNamespace(W=W,H=H,layers=L),fill).splitlines()
rows=[r.split() for r in raw[1:]]
for r in rows:r.extend([m.hexcell(fill)]*(128-len(r)))
while len(rows)<102:rows.append([m.hexcell(fill)]*128)
for li in range(3):
    for j,c in enumerate(strips[li]):rows[100+j][96+li]=m.hexcell(c)
(p/'map.txt').write_text(raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
(p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],T.mt,True))
assert T.shapes==[tuple(r) for r in s.d['shapes']]
a=p/'map.s';t=a.read_text().replace('map_header 0, 0, 32, 26,','map_header 0, 0, 68, 32,').replace('map_layer 32, 0,','map_layer 68, 0,').replace('map_layer 0, 26,','map_layer 0, 32,');a.write_text(t)
print(json.dumps({'size':[W,H],'donor':'TBS map_163 Venus Lighthouse','new_walk_cells':len(newroom),'open_gate_cells':2,'new_connected':len(opened),'exit':[26,3],'return':[26,4],'inscription':[26,10],'all_old_visible_cells_preserved_except_exit_behavior':True,'metatiles':len(T.mt)},indent=2))
