from pathlib import Path
import sys,json,hashlib
from PIL import Image,ImageChops
sys.path[:0]=['tools/ashfall_devkit/map_factory','tools/qa/collision']
import mapfab as mf
root=Path.cwd();out=Path('/mnt/data/r596-art');receipts=[]
for n in ('fab_hollow_crown_f1','fab_sepulcher_f1'):
 p=root/'games/tbs/src/map'/n/'map.txt';old=p.read_text();s=mf.Source.get(n);w,h=s.W,s.H;layers=mf.parse_grid(old,w,h)
 t=mf.Tables(s,existing=(s.d['mt'],s.d['shapes']))
 b=mf.Builder.__new__(mf.Builder);b.primary=s;b.tables=t;b.composite=False;b.comp=None;b.elev=0;b.seed=596;b.spec=dict(label=n,entrances=[dict(id=1,x=37,y=37)])
 b.m=mf.Model(w,h,t,[a[0] for a in layers]);b.m.layers=[a.copy() for a in layers];b.m.solid=[c[1]==255 for c in layers[0]]
 before=mf.render(b);before.crop((544,528,672,640)).save(out/(n+'-before.png'))
 for x in (37,38):
  for li in (0,1):
   dest=layers[li][39*w+x];donor=layers[li][38*w+x]
   b.m.put(li,x,39,(donor[0],*dest[1:]),('r596-lower-world-visible-exit',1,'native_passage'))
 changes=[(li,x,y,layers[li][y*w+x],b.m.layers[li][y*w+x]) for li in range(3) for y in range(h) for x in range(w) if layers[li][y*w+x]!=b.m.layers[li][y*w+x]]
 assert changes and all(x in (37,38) and y==39 and a[1:]==z[1:] for _,x,y,a,z in changes)
 assert t.mt==[tuple(r) for r in s.d['mt']] and t.shapes==[tuple(r) for r in s.d['shapes']]
 after=mf.render(b);after.crop((544,528,672,640)).save(out/(n+'-after.png'))
 raw=old.splitlines();rows=[r.split() for r in raw[1:]]
 for li,x,y,a,z in changes:rows[y+(h if li==2 else 0)][x+(w if li==1 else 0)]=mf.hexcell(z)
 new=raw[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n'
 oldgrid,_,_=mf.viewer.grid(old);newgrid,_,_=mf.viewer.grid(new)
 assert len(oldgrid)==len(newgrid)==16384 and all(a[1:]==z[1:] for a,z in zip(oldgrid,newgrid))
 assert sum(a!=z for a,z in zip(oldgrid,newgrid))==len(changes)
 p.write_text(new)
 receipts.append(dict(map=n,changes=changes,source='same map x37–38 row38 local floor and empty overlay',unchanged_all_behaviors_shapes=True,unchanged_tile_palette_tables=True,old_sha256=hashlib.sha256(old.encode()).hexdigest(),new_sha256=hashlib.sha256(new.encode()).hexdigest()))
(out/'receipt.json').write_text(json.dumps(receipts,indent=2));print(receipts)
