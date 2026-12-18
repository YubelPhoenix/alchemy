#!/usr/bin/env python3
"""Verify Round126 map-only candidate against the recovered integration parent."""
import io,json,subprocess,sys
from pathlib import Path
from PIL import Image
sys.path.insert(0,'tools/ashfall_devkit/map_factory')
import mapfab
j=json.load(open('docs/dungeon-redevelopment/survey-round126-polish.json'));base=j['base'];total=slots=anim=0
for r in j['maps']:
 p=Path('games/tbs/src/map')/r['map'];s=mapfab.Source.get(r['map']);old=lambda f:subprocess.check_output(['git','show',f'{base}:{p/f}']);before=mapfab.viewer.grid(old('map.txt').decode())[1];after=s.d['cells'];mt=mapfab.viewer.table(old('metatiles.tsv').decode(),['u16']*4)
 assert s.d['mt'][:len(mt)]==mt
 assert all(a[1:]==b[1:] and a[0]&0xf000==b[0]&0xf000 for a,b in zip(before,after))
 expected=list(before)
 for l,x,y,src,dst in r['changes']:
  ox,oy=s.offs[l];k=(y+oy)*128+x+ox;assert expected[k][0]&4095==src;a=expected[k];expected[k]=(a[0]&0xf000|dst,a[1],a[2])
 assert expected==list(after)
 assert sum(a!=b for a,b in zip(before,after))==r['grid_art_records'];total+=r['grid_art_records']
 for f in ('map.s','shapes.tsv','tileset_anims.tsv','blend.tsv','tiles_d.png','tiles_b.png','tiles_c.png'):
  if (p/f).exists():assert (p/f).read_bytes()==old(f),str(p/f)
 busy={b*512+(w&1023) for m in mt for w in m for b in set(s.d['header'][7:10])};inv=s.d['animationInventory'];ds=set(inv['destinationTiles']);busy|=ds|{512+i for i in ds}|set(inv['sourceTiles'])
 a=Image.open(io.BytesIO(old('tiles_a.png')));b=Image.open(p/'tiles_a.png');changed=[]
 for off in range(512):
  x=off%32*8;y=off//32*8;rect=(x,y,x+8,y+8)
  if a.crop(rect).tobytes()!=b.crop(rect).tobytes():changed.append(512+off)
 assert not set(changed)&busy;assert len(changed)<=r['new_tile_slots'];slots+=len(changed);anim+=inv['frameCommands']
 im,_=mapfab.project().render(s.row);assert im.size==(16*s.W,16*s.H)
 print(r['map'],r['grid_art_records'],'visual records;',inv['frameCommands'],'animation commands preserved')
print('PASS',total,'art records;',5*16384,'behavior/shape records unchanged;',anim,'animation commands;',slots,'previously unused art slots changed')
