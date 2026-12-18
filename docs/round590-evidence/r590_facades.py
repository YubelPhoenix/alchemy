"""Seal two nonfunctional upper facade doors with local native masonry only."""
from pathlib import Path
import sys,json,hashlib
from PIL import Image,ImageChops
sys.path[:0]=['tools/ashfall_devkit/map_factory','tools/qa/collision']
import mapfab as mf
import core,sim
root=Path.cwd(); p=root/'games/tbs/src/map/fab_caer_vareth/map.txt'; out=Path('/mnt/data/r590-art')
s=mf.Source.get('fab_caer_vareth');w,h=s.W,s.H
old=p.read_text();layers=mf.parse_grid(old,w,h)
t=mf.Tables(s,existing=(s.d['mt'],s.d['shapes']))
b=mf.Builder.__new__(mf.Builder);b.primary=s;b.tables=t;b.composite=False;b.comp=None;b.elev=0;b.seed=590
b.spec=dict(label='CaerVarethR590',entrances=[dict(id=i,x=x//16,y=z//16) for i,(x,z) in enumerate([(88,584),(104,360),(248,360),(472,360),(584,360),(744,328),(104,552),(248,536),(472,552),(744,520)],1)],settlement_review=dict(entry_id=1,edge_exits=[]))
b.m=mf.Model(w,h,t,[a[0] for a in layers]);b.m.layers=[a.copy() for a in layers];b.m.solid=[c[1]==255 for c in layers[0]]
before=mf.render(b);before.save(out/'before.png')
for tx,ty in [(6,27),(15,26)]:
 for li in range(3):
  for dy in (0,1):
   dest=layers[li][(ty+dy)*w+tx]
   # Inn landing is at ground height; keep original foreground trim and
   # put the native stone pixels on the same actor-behind layer as the door.
   if tx==6 and li!=1:
    continue
   donor_layer=2 if tx==6 else li
   donor=layers[donor_layer][(26+dy)*w+16]
   b.m.put(li,tx,ty+dy,(donor[0],*dest[1:]),('r590-false-facade',1,'native_masonry'))
changes=[(li,x,y,layers[li][y*w+x],b.m.layers[li][y*w+x]) for li in range(3) for y in range(h) for x in range(w) if layers[li][y*w+x]!=b.m.layers[li][y*w+x]]
assert changes and all((x,y) in {(6,27),(6,28),(15,26),(15,27)} and a[1:]==z[1:] for _,x,y,a,z in changes)
assert t.mt==[tuple(r) for r in s.d['mt']] and t.shapes==[tuple(r) for r in s.d['shapes']]
assert mf.reachability(b)['status']=='passed'
after=mf.render(b);after.save(out/'after.png');delta=ImageChops.difference(before,after);points=delta.load();assert all(not any(points[x,y]) or (x//16,y//16) in {(6,27),(6,28),(15,26),(15,27)} for y in range(after.height) for x in range(after.width))
raw=old.splitlines();rows=[r.split() for r in raw[1:]]
for li,x,y,a,z in changes:rows[y+(h if li==2 else 0)][x+(w if li==1 else 0)]=mf.hexcell(z)
new=raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n'
# Verify packed grid, including all animation stash cells and collision bits.
oldgrid,_,_=mf.viewer.grid(old);newgrid,_,_=mf.viewer.grid(new)
assert len(oldgrid)==len(newgrid)==16384 and all(a[1:]==z[1:] for a,z in zip(oldgrid,newgrid))
assert sum(a!=z for a,z in zip(oldgrid,newgrid))==len(changes)
p.write_text(new)
receipt=dict(changes=changes,source='Caer Vareth existing masonry x16 y26–27',unchanged_all_behaviors_shapes=True,unchanged_tile_palette_tables=True,old_sha256=hashlib.sha256(old.encode()).hexdigest(),new_sha256=hashlib.sha256(new.encode()).hexdigest(),pixels_changed=sum(bool(any(v)) for v in delta.getdata()))
(out/'receipt.json').write_text(json.dumps(receipt,indent=2));print(receipt)
