"""Rebuild R263 civic art from the historical R221 spec and curated native donors."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
import os
os.chdir(ROOT)
sys.path.insert(0,str(ROOT/'tools/ashfall_devkit/map_factory'))
import mapfab
D=Path(__file__).resolve().parent
old=mapfab.Builder(mapfab.load_spec(ROOT/'docs/maritime-redevelopment/round221/caer-vareth/caer_vareth.json'));old.build()
b=mapfab.Builder(mapfab.load_spec(D/'candidate.json'),existing_tables=(old.tables.mt,old.tables.shapes));b.build()
for li in range(3):
 for k,(a,c) in enumerate(zip(old.m.layers[li],b.m.layers[li])):
  assert a[1:]==c[1:];b.m.layers[li][k]=((a[0]&0xf000)|(c[0]&4095),a[1],a[2])
assert b.m.layers[1:]==old.m.layers[1:] and b.m.placements==old.m.placements
assert b.tables.shapes==old.tables.shapes and b.tables.mt[:len(old.tables.mt)]==old.tables.mt
assert sum(a[0]!=c[0] for a,c in zip(old.m.layers[0],b.m.layers[0]))==1749
fill=b.tables.adopt(b.primary,mapfab.resolve_fill(b.primary)[0],0)
expected=mapfab.grid_text(b.m,fill).encode()
e=json.loads((D/'editor-evidence.json').read_text())
assert hashlib.sha256(expected).hexdigest()==e['staged_sha']['map.txt']
print('R263 recipe: 1749 art changes; all physics, foreground and placements preserved; exact source hash reproduced')
