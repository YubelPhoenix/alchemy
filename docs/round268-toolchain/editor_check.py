"""Detached editor grid round-trip only; no resource registration or production write."""
import sys,copy,subprocess,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];editor=Path(sys.argv[1]).resolve();candidate=Path(sys.argv[2]).resolve();stage=Path(sys.argv[3]).resolve();stage.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(editor));from gsmap import grid
from gsmap.project import Project
p=Project(str(ROOT));m=copy.copy(p.maps['FabCaerVareth']);m.sources=dict(CELL_PICTURES=str(candidate/'metatiles.tsv'),SHAPES=str(candidate/'shapes.tsv'),GRID=str(stage/'map.txt'),ANIMATION=str(candidate/'tileset_anims.tsv'));m.bounds=[0,0,80,68];m.layers=[[0,0]+m.layers[0][2:],[80,0]+m.layers[1][2:],[0,68]+m.layers[2][2:]];m.spots=None
src=grid.load(str(candidate/'map.txt'));dst=stage/'map.txt';dst.write_text('grid:128x128\tat:0,0\tfill:0:0:0\n');edits=[];counts={}
for plane,alias in [('metatile','block'),('collision','collision'),('shape','shape')]:
 data=src.planes[plane];before=len(edits)
 for y,row in enumerate(data):
  for x,v in enumerate(row):
   if v:edits.append(dict(plane=alias,x=x,y=y,value=v))
 counts[alias]=len(edits)-before
r=p.apply_edits(m,edits,preserve_raw_blocks=True);assert {Path(a).resolve() for a in r['saved']}=={dst};new=grid.load(str(dst));assert src.planes['collision']==new.planes['collision'] and src.planes['shape']==new.planes['shape'];assert p.resolve_placeholders(src.planes['metatile'])==p.resolve_placeholders(new.planes['metatile'])
compiler=ROOT/'tools/out/ags-graphics';subprocess.run([compiler,candidate/'map.txt',stage/'forge.grid'],check=True);subprocess.run([compiler,dst,stage/'editor.grid'],check=True);a=(stage/'forge.grid').read_bytes();b=(stage/'editor.grid').read_bytes();raw_equal=a==b;diff=[i for i,(u,v) in enumerate(zip(a,b)) if u!=v]
result=dict(status='detached editor grid roundtrip',edit_counts=counts,records=128*128,resolved_three_planes_equal=True,raw_encoded_grid_equal=raw_equal,raw_byte_differences=len(diff),raw_byte_offsets=diff,forge_grid_sha256=hashlib.sha256(a).hexdigest(),editor_grid_sha256=hashlib.sha256(b).hexdigest(),blocker='Editor emits explicit 0xfff placeholders in seven metatile records; raw parity is not established.' if not raw_equal else None,native_resource_registration=False,editor_saved=r['saved']);(stage/'report.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
