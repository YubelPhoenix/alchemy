import sys,json,collections,pathlib,concurrent.futures
from PIL import Image,ImageDraw
ROOT=pathlib.Path(__file__).resolve().parents[2]; OUT=pathlib.Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT.parent/'round486-replay'; OUT.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(ROOT/'tools/qa/collision'));import core,sim
ROWS=json.loads((ROOT/'docs/round484-evidence/exterior-reach.json').read_text()); LABELS={r['row']:r['label'] for r in json.loads((ROOT/'docs/round484-evidence/exteriors.json').read_text())}
def scan(r):
 m=core.Map(ROOT,LABELS[r['row']]); start=m.actor_cell(*r['start']['pixel']); seen,_=sim.reach(m,[start],strict=True); Q=m.terrain.Q
 heights=collections.Counter(); walk=collections.Counter(); slopes=[]; unreachable=[]; blocked=0; height_cells=collections.defaultdict(list); overlay=Image.new('RGB',m.artwork().size,'#28282d'); draw=ImageDraw.Draw(overlay)
 for z in range(m.gz0,m.gz1):
  for x in range(m.gx0,m.gx1):
   c=m.cell(x,z); shape=c['shape_def']; v=m.terrain.raster(shape,m.lookup); h=m.terrain.height(shape,8,8,m.lookup)/Q; b=c['behavior']; box=(x*16-m.x0,z*16-m.z0,x*16-m.x0+15,z*16-m.z0+15)
   if b==255:blocked+=1;continue
   walk[h]+=1
   if (x,z) not in seen:unreachable.append([x,z]);draw.rectangle(box,fill='#55555b');continue
   if min(v)!=max(v):slopes.append(dict(cell=[x,z],min=min(v)/Q,max=max(v)/Q));draw.rectangle(box,fill='#f8eed2');continue
   heights[h]+=1; height_cells[h].append([x,z]); draw.rectangle(box,fill=['#8c673f','#37a674','#57a3df','#ba87e8','#e6bd52','#df7665','#a5d9d4'][(int(h)//8)%7])
   if 1<=b<=239:draw.rectangle(box,outline='#fff',width=2)
 m.artwork().save(OUT/f"{r['row']}-source.png");overlay.save(OUT/f"{r['row']}-heights.png")
 return dict(town=r['town'],row=r['row'],bounds=[m.gx0,m.gz0,m.gx1,m.gz1],reachable=len(seen),flat_heights=dict(sorted(heights.items())),all_nonblocked_center_heights=dict(sorted(walk.items())),nonflat_reached=len(slopes),slopes=slopes,blocked=blocked,unreachable_nonblocked=len(unreachable),height_cells=dict(height_cells),entrances=[dict(name=e['name'],pixel=e['pixel'],height=e['height'],reached=m.actor_cell(*e['pixel']) in seen) for e in r['entries']],terrain_layer_offset=m.d['layers'][0][:2])
if __name__=='__main__':
 with concurrent.futures.ProcessPoolExecutor(max_workers=5) as pool:
  rows=[]
  for r in pool.map(scan,ROWS):
   rows.append(r);print(r['town'],r['reachable'],r['flat_heights'],r['nonflat_reached'],r['all_nonblocked_center_heights'],r['terrain_layer_offset'],flush=True)
 (OUT/'elevation.json').write_text(json.dumps(rows,indent=2)+'\n')
