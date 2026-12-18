#!/usr/bin/env python3
"""R497: bake the detention lock and floor decals into BG ground art.
Map-local palette and sheet; preserve every physical cell and packed state donor.
Run once on R496. Uses native Map Factory tables and Assetforge donor review.
"""
import json,re
from PIL import Image
import mapfab as m,integrate,assetforge
from gaol_native_masonry import paint
REF='fab_gaol_detention'
CELLS={(19,30):11,(17,35):13,(21,22):13,(7,14):13,(11,13):14,(36,15):13}

def build():
 s=m.Source.get(REF);d=s.d;root=m.ROOT;p=root/m.MAPDIR/REF;ward=root/m.MAPDIR/'map_editor_gaolward'
 assert s.labels[1:3]==['Tileset_EditorGaolWardPalette','Tileset_EditorGaolWardTilesA']
 reviews=[assetforge.donor_review(dict(source=s.ref,origin=[x,y],w=1,h=1,cells=[],overhead=[])) for x,y in CELLS]
 used={w>>12 for row in d['mt'] for w in row}; free=[i for i in range(1,14) if i not in used]
 busy={base*512+(w&1023) for row in d['mt'] for w in row for base in (0,2)}|{512+i for i in d['animationInventory']['destinationTiles']}
 slots=iter(i for i in range(512,1024) if i not in busy); sheet=Image.open(ward/'tiles_a.png').copy();palette=Image.open(ward/'palette.png').copy();pal=palette.getpalette();assert pal is not None
 t=m.Tables(s,existing=(d['mt'],d['shapes']));lines=(p/'map.txt').read_text().splitlines();rows=[r.split() for r in lines[1:]]
 images={};banks=[];parts=[]
 for (x,y),fg in CELLS.items():
  base=s.cell(0,x,y);assert s.cell(2,x,y)==(fg,0,0) and s.cell(1,x,y)==(0,0,0)
  im=paint(d,0,d['mt'][base[0]&4095]);im.alpha_composite(paint(d,2,d['mt'][fg]));assert im.getchannel('A').getextrema()==(255,255)
  images[x,y]=im.convert('RGB')
  for k in range(4):
   ox,oy=k%2*8,k//2*8;pix=tuple(images[x,y].crop((ox,oy,ox+8,oy+8)).getdata());colors=set(pix)
   n=next((i for i,b in enumerate(banks) if len(b|colors)<=15),None)
   if n is None:n=len(banks);banks.append(set())
   banks[n]|=colors;parts.append(((x,y),n,pix))
 assert len(banks)<=len(free)
 tables=[]
 for n,colors in enumerate(banks):
  bank=free[n];lookup={c:i+1 for i,c in enumerate(sorted(colors))};tables.append(lookup)
  for c,i in lookup.items():pal[(bank*16+i)*3:(bank*16+i)*3+3]=c
 palette.putpalette(pal);palette.save(p/'palette.png');cache={};words={c:[] for c in CELLS}
 for c,n,pix in parts:
  px=tuple(tables[n][v] for v in pix);key=px
  if key not in cache:
   slot=next(slots);cache[key]=slot;idx=slot-512;tile=Image.new('P',(8,8));tile.putdata(px);sheet.paste(tile,((idx%(sheet.width//8))*8,(idx//(sheet.width//8))*8))
  words[c].append(free[n]<<12|cache[key])
 for (x,y),w in words.items():
  met=tuple(w);idx=t.mt_index.get(met)
  if idx is None:idx=len(t.mt);t.mt.append(met);t.mt_index[met]=idx
  prior=s.cell(0,x,y);rows[y][x]=m.hexcell(((prior[0]&0xf000)|idx,prior[1],prior[2]));ox,oy=s.offs[2];rows[y+oy][x+ox]=m.hexcell((0,0,0))
 sheet.save(p/'tiles_a.png');(p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n');(p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],t.mt,True))
 prefix='Tileset_FabGaolDetention';names=[prefix+'Palette',prefix+'TilesA'];files=['palette.gbapal.lz','tiles_a.4bpp.mtf'];a=p/'map.s'
 with a.open('a') as f:
  for name,file in zip(names,files):f.write(f'\n\t.global {name}\n{name}:\n\t.incbin "{m.MAPDIR}/{REF}/{file}"\n\t.balign 4, 0\n')
 st=integrate.Stage();ds=st.read(integrate.DIRECTORY);entries=m.viewer.directory(ds);first=entries.index('Field_Map001');assert not set(names)&set(entries);offsets=[len(entries)-first+i for i in range(2)]
 st.write(integrate.DIRECTORY,ds.replace('@ Build timestamp',''.join(f'\tresource {n}, {n}\n' for n in names)+'@ Build timestamp',1))
 txt=st.read(integrate.MAPS_C);old=integrate.numeric_rows(txt)[s.row];new=old[:];new[1:3]=offsets;pattern=r'\{\{'+r'\s*,\s*'.join(map(str,old))+r'\}\}';assert len(re.findall(pattern,txt))==1;st.write(integrate.MAPS_C,re.sub(pattern,'{{'+', '.join(map(str,new))+'}}',txt,count=1))
 for rel,data in st.changed().items():(root/rel).write_text(data)
 print(json.dumps({'cells':list(map(list,CELLS)),'tiles':len(cache),'banks':{free[i]:len(b) for i,b in enumerate(banks)},'resource_offsets':offsets,'row':s.row,'donor_reviews':reviews},indent=2))
if __name__=='__main__':build()
