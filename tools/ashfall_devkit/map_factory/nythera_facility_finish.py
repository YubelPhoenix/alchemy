#!/usr/bin/env python3
"""Regenerate the authored Nythera facility without overwriting installed maps.

Dunforge validates chambers and independent links. Map Factory composes the
native map, preserving the installed gate/socket/basin cells. The final inlay
pass adds only indexed metatile art, never changes terrain behavior or height.
The original spillway animation is carried through explicitly.
"""
import argparse
import json
import random
import shutil
import subprocess
import sys
from math import hypot
from pathlib import Path
from PIL import Image, ImageDraw
from dunforge import ArchitecturalFloor
from dungeon_architecture import cells, adjacent

ROOT = Path(__file__).resolve().parents[3]
S = ROOT / 'games/tbs/src/map'
SPECS = Path(__file__).resolve().parent / 'specs/nythera_facility'
NAMES = ('access', 'reflection', 'spillway', 'receiver')
BASE_MT = (14, 15, 18, 14)


def regenerate(P):
    plans = json.loads((SPECS/'architecture.json').read_text())['floors']
    assert [p['name'] for p in plans] == list(NAMES)
    P.mkdir(parents=True, exist_ok=True)
    for k, name in enumerate(NAMES):
        spec = json.loads((SPECS/f'{name}.json').read_text())
        W,H = spec['size']
        floor = ArchitecturalFloor({'architecture':[q['plan'] for q in plans]}, k,
                                   random.Random(spec['seed']), W,H)
        approaches = [tuple(r) for r in plans[k]['approaches']]
        floor.approaches(W,H)  # validate the original Dunforge approaches
        for rect, owner in zip(approaches, [0]+([floor.down] if floor.down is not None else [])):
            mask = cells([rect], W,H,edge=True)
            assert {i for i,m in enumerate(floor.room_masks) if adjacent(mask,m)} == {owner}
            assert not any(mask&m or adjacent(mask,m) for m in floor.link_masks)
        carve = spec['sections'][0]['ops'][1]
        assert carve['op']=='slice' and carve['rects']==[list(r) for r in floor.room_geometry+floor.corridors()+approaches]
        out = P/f'fab_nythera_{name}'
        out.mkdir()  # never overwrite a previous stage
        for src in (S/out.name).iterdir():
            if src.suffix in ('.tsv','.png','.txt','.s'):
                shutil.copy2(src,out/src.name)
        # Strip this generator's prior art while retaining original gate and
        # water atlas rows and all locked native grid cells.
        mt=out/'metatiles.tsv'
        mt.write_text('\n'.join(mt.read_text().splitlines()[:BASE_MT[k]+1])+'\n')
        grid=out/'map.txt'
        lines=grid.read_text().splitlines()
        head=next(i for i,line in enumerate(lines) if line.startswith('grid:'))
        for i in range(head+1,len(lines)):
            values=lines[i].split()
            for j,value in enumerate(values):
                m,b,h=(int(v,16) for v in value.split(':'))
                if m>=BASE_MT[k]:
                    values[j]=f'{9 if b in (0,1,2) else 0:x}:{b:x}:{h:x}'
            lines[i]=' '.join(values)
        grid.write_text('\n'.join(lines)+'\n')
        tile=Image.open(out/'tiles_a.png')
        ImageDraw.Draw(tile).rectangle((0,32,255,127),fill=0)
        tile.save(out/'tiles_a.png')
        pal=Image.open(out/'palette.png')
        pl=pal.getpalette()
        pl[48*3:64*3]=[0]*48
        pal.putpalette(pl);pal.save(out/'palette.png')
        report=subprocess.run([sys.executable,str(Path(__file__).with_name('mapfab.py')),
                               'build',str(SPECS/f'{name}.json'),'--out',str(out),
                               '--discard-edits'],capture_output=True,text=True)
        if report.returncode:
            raise RuntimeError(report.stdout+report.stderr)
        (P/f'{name}-build.json').write_text(report.stdout)
    dress(P)


def dress(P):
    names=['access','reflection','spillway','receiver']
    sizes=[(32,28),(36,32),(36,32),(36,30)]
    # Paths are visual inlays only; route topology remains in the reviewed Dunforge geometry.
    paths=[
     [(15,27),(15,14),(22,14),(22,5),(15,5),(15,0)],
     [(17,31),(17,26),(14,26),(14,20),(17,20),(17,0)],
     [(16,31),(16,23),(10,23),(10,8),(16,8),(16,0)],
     [(16,29),(16,9)]
    ]
    # Original subdued mineral/old brass palette on a separate unused GBA row.
    colors=[(0,0,0),(32,32,48),(48,48,64),(64,64,80),(80,72,96),(96,88,112),(112,104,128),(128,120,136),(40,64,72),(48,88,88),(64,112,104),(96,152,136),(144,184,160),(96,72,48),(144,112,72),(192,160,104)]
    mask_data={}
    for n,(W,H),route in zip(names,sizes,paths):
     out=P/f'fab_nythera_{n}'
     # Preserve original water animation source and header; Map Factory lock import is
     # static and omitted this animation on its regenerated header.
     if n=='spillway':
      for f in ['tiles_d.png','tileset_anims.tsv','map.s']:shutil.copy2(S/out.name/f,out/f)
     p=out/'map.txt'; lines=p.read_text().splitlines();hi=next(i for i,l in enumerate(lines) if l.startswith('grid:')); rows=[l.split() for l in lines[hi+1:]]
     t=out/'metatiles.tsv'; mt=t.read_text().splitlines(); original_count=len(mt)-1
     pal=Image.open(out/'palette.png'); pl=pal.getpalette()
     for i,c in enumerate(colors):pl[(48+i)*3:(49+i)*3]=list(c)
     pal.putpalette(pl);pal.save(out/'palette.png')
     sheet=Image.open(out/'tiles_a.png'); cache={}; metacache={}; cursor=128
     # Native sheet A is 32 tiles across. 0..127 kept intact incl. all water frames.
     def addtile(tile):
      nonlocal cursor
      key=tile.tobytes()
      if key not in cache:
       if cursor>=512:raise RuntimeError('tile budget exceeded')
       sheet.paste(tile,(cursor%32*8,cursor//32*8));cache[key]=cursor;cursor+=1
      return cache[key]
     def addmeta(im):
      key=im.tobytes()
      if key not in metacache:
       words=[0x3000|addtile(im.crop((x,y,x+8,y+8))) for y in (0,8) for x in (0,8)]
       metacache[key]=len(mt)-1;mt.append('\t'.join(hex(c) for c in words))
      return metacache[key]
     def cell(x,y):return tuple(int(s,16) for s in rows[y][x].split(':'))
     def set_art(x,y,im):
      _,b,h=cell(x,y);rows[y][x]=f'{addmeta(im):x}:{b:x}:{h:x}'
     def tile(x,y):
      im=Image.new('P',(16,16),5);d=ImageDraw.Draw(im)
      # Original corner-chamfered flagstone pattern; all design created in this pass.
      for yy in (0,8):
       for xx in (0,8):
        d.rectangle((xx,yy,xx+7,yy+7),fill=4)
        d.line((xx+1,yy+1,xx+6,yy+1),fill=6)
        d.line((xx+1,yy+2,xx+1,yy+6),fill=5)
        d.rectangle((xx+2,yy+2,xx+6,yy+6),fill=5)
        d.line((xx,yy+7,xx+7,yy+7),fill=3)
        d.line((xx+7,yy,xx+7,yy+7),fill=3)
      return im
     pts=set()
     for (a,b),(c,d) in zip(route,route[1:]):
      assert a==c or b==d
      for y in range(min(b,d),max(b,d)+1):
       for x in range(min(a,c),max(a,c)+1):pts.add((x,y))
     # all inlays use only floor/exit cells; socket and authored gate art preserved.
     safe={(x,y) for y in range(H) for x in range(W) if cell(x,y)[1]==0}
     exits={(x,y) for y in range(H) for x in range(W) if cell(x,y)[1] in (1,2)}
     # old socket: preserve original conspicuous floor plate.
     center={'access':(16,14,3),'reflection':(16,20,2),'receiver':(16,15,4)}.get(n)
     for x,y in sorted(safe|exits):
      if n=='reflection' and (x,y)==(16,20):continue
      im=tile(x,y);d=ImageDraw.Draw(im)
      if center:
       cx,cy,r=center
       # etched concentric celestial ring and rays, not collision obstacles.
       # Quantize global pixels so repeated tiles deduplicate.
       for py in range(16):
        for px in range(16):
         dx=x*16+px-(cx*16+8);dy=y*16+py-(cy*16+8);rr=hypot(dx,dy)
         if abs(rr-r*16)<1.25 or abs(rr-(r*16-6))<0.9:
          im.putpixel((px,py),9 if (px+py)%4 else 10)
         elif rr<r*16 and (abs(dx)<1 or abs(dy)<1):im.putpixel((px,py),8)
      if (x,y) in pts:
       # twin recessed tracks and short lamp segments.
       for dx,dy,ends in [(0,-1,(7,0,7,7)),(0,1,(7,8,7,15)),(-1,0,(0,7,7,7)),(1,0,(8,7,15,7))]:
        if (x+dx,y+dy) in pts:
         d.line(ends,fill=8,width=4);d.line(ends,fill=10,width=1)
       d.rectangle((6,6,9,9),fill=9);d.point((7,7),fill=12)
      # Diamond-shaped gold wayfinding studs at turns, mouths and main puzzle approaches.
      if (x,y) in route:
       d.polygon([(8,3),(12,8),(8,12),(3,8)],outline=14,fill=8)
       d.point((8,8),fill=15)
      set_art(x,y,im)
     if n=='spillway':
      # Frame the preserved animated basin with clearly solid stone and bronze pipework.
      # Existing walkable surfaces may never receive wall art.
      for y in range(13,19):
       for x in range(13,23):
        if 14<=x<=21 and 14<=y<=17:continue
        if cell(x,y)[1]!=255:continue
        im=Image.new('P',(16,16),2);d=ImageDraw.Draw(im)
        d.rectangle((1,1,14,14),fill=4,outline=6)
        d.line((2,13,13,13),fill=1,width=2)
        d.rectangle((4,4,11,11),fill=8,outline=14)
        d.rectangle((6,6,9,9),fill=10);d.point((7,7),fill=12)
        set_art(x,y,im)
        # no collision changes and no water overlay touched
     sheet.save(out/'tiles_a.png')
     t.write_text('\n'.join(mt)+'\n')
     p.write_text('\n'.join(lines[:hi+1]+[' '.join(r) for r in rows])+'\n')
     mask_data[n]={'width':W,'height':H,'walkable':sorted([list(x) for x in safe]),'tiles':cursor,'metatiles':len(mt)-1,'original_metatiles':original_count}
     print(n, 'tiles-used-through', cursor-1, 'metatiles', len(mt)-1, 'walkable', len(safe))
    (P/'walkable.json').write_text(json.dumps(mask_data,indent=2)+'\n')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    regenerate(args.out.resolve())
