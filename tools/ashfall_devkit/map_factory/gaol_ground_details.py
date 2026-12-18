#!/usr/bin/env python3
"""Round228: bake original Gaol floor details into the ground plane, using native pixels.
Map-local palette and sheet A, append-only directory entries; no shared assets edited.
Run once on the Round227 source. Preserve all behavior, shape and packed gate data.
"""
from pathlib import Path
from PIL import Image
import re, json, subprocess
import mapfab as m
import integrate
from gaol_native_masonry import paint
REF='fab_gaol_service_lower'
CELLS={(7,9):12,(13,9):12,(8,19):12,(22,23):12,(21,24):12,(22,25):12,(5,26):12,(11,27):19}

def build():
 s=m.Source.get(REF);d=s.d;root=m.ROOT;p=root/m.MAPDIR/REF;ward=root/m.MAPDIR/'map_editor_gaolward'
 assert s.labels[1:3]==['Tileset_EditorGaolWardPalette','Tileset_EditorGaolWardTilesA']
 used={c[0]&4095 for c in d['cells']};words=[w for i in used for w in d['mt'][i]]
 assert 11 not in {w>>12 for w in words}
 busy={w&1023 for w in words}|{512+i for i in d['animationInventory']['destinationTiles']}
 slots=iter(i for i in range(512,1024) if i not in busy)
 ims={}
 for (x,y),fg in CELLS.items():
  base=s.cell(0,x,y);assert base[1]==0 and s.cell(2,x,y)[0]==0
  im=paint(d,0,d['mt'][base[0]&4095]);im.alpha_composite(paint(d,2,d['mt'][fg]));assert im.getchannel('A').getextrema()==(255,255);ims[x,y]=im.convert('RGB')
 colors=sorted({c for im in ims.values() for c in im.getdata()});assert len(colors)<=15,colors
 palette=Image.open(ward/'palette.png').copy(); pal=palette.getpalette();assert pal is not None
 for i,c in enumerate(colors,1):pal[(11*16+i)*3:(11*16+i)*3+3]=c
 palette.putpalette(pal);palette.save(p/'palette.png')
 sheet=Image.open(ward/'tiles_a.png').copy();lookup={c:i+1 for i,c in enumerate(colors)};cache={};tables=m.Tables(s,existing=(d['mt'],d['shapes']))
 lines=(p/'map.txt').read_text().splitlines();rows=[r.split() for r in lines[1:]]
 for (x,y),im in ims.items():
  w=[]
  for k in range(4):
   a,b=k%2*8,k//2*8;px=tuple(lookup[c] for c in im.crop((a,b,a+8,b+8)).getdata())
   if px not in cache:
    slot=next(slots);cache[px]=slot;idx=slot-512;tile=Image.new('P',(8,8));tile.putdata(px);sheet.paste(tile,((idx%(sheet.width//8))*8,(idx//(sheet.width//8))*8))
   w.append((11<<12)|cache[px])
  met=tuple(w);idx=tables.mt_index.get(met)
  if idx is None:idx=len(tables.mt);tables.mt.append(met);tables.mt_index[met]=idx
  prior=s.cell(0,x,y);rows[y][x]=m.hexcell(((prior[0]&0xf000)|idx,prior[1],prior[2]))
 sheet.save(p/'tiles_a.png');(p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
 (p/'metatiles.tsv').write_text(m.table_text((p/'metatiles.tsv').read_text().splitlines()[0],tables.mt,True))
 prefix='Tileset_FabGaolServiceLower';names=[prefix+'Palette',prefix+'TilesA'];files=['palette.gbapal.lz','tiles_a.4bpp.mtf'];a=p/'map.s'
 with a.open('a') as f:
  for name,file in zip(names,files):f.write(f'\n\t.global {name}\n{name}:\n\t.incbin "{m.MAPDIR}/{REF}/{file}"\n\t.balign 4, 0\n')
 st=integrate.Stage();ds=st.read(integrate.DIRECTORY);entries=m.viewer.directory(ds);first=entries.index('Field_Map001');assert not set(names)&set(entries);offsets=[len(entries)-first+i for i in range(2)]
 st.write(integrate.DIRECTORY,ds.replace('@ Build timestamp',''.join(f'\tresource {n}, {n}\n' for n in names)+'@ Build timestamp',1))
 txt=st.read(integrate.MAPS_C);old=integrate.numeric_rows(txt)[s.row];new=old[:];new[1:3]=offsets;pattern=r'\{\{'+r'\s*,\s*'.join(map(str,old))+r'\}\}';assert len(re.findall(pattern,txt))==1;st.write(integrate.MAPS_C,re.sub(pattern,'{{'+', '.join(map(str,new))+'}}',txt,count=1))
 for rel,data in st.changed().items():(root/rel).write_text(data)
 print(json.dumps({'cells':len(CELLS),'ground_tiles':len(cache),'palette_colors':len(colors),'resource_offsets':offsets,'row':s.row}))
if __name__=='__main__':build()
