import json,re,hashlib,sys
from pathlib import Path
import numpy as np
from scipy.ndimage import label
from PIL import Image,ImageDraw,ImageFont
root=Path.cwd(); out=root/'docs/round612-evidence'
sys.path[:0]=[str(root/'tools/ashfall_devkit/worldforge'),str(root/'tools/ashfall_devkit/runner')]
from coast import NativeModel
from naval_extended_world import ExtendedTerrain
from native import cell_collision
p=root/'games/tbs/src/map/lower_world/blocks.tsv'; rows=[r.split() for r in p.read_text().splitlines()]
w=np.empty((2,224,288),np.int64)
for l in range(2):
 for y in range(14):
  for x in range(18):
   r,c=divmod(l*252+y*18+x,32)
   w[l,y*16:(y+1)*16,x*16:(x+1)*16]=[[int(v,16) for v in rr[c*16:c*16+16]] for rr in rows[r*16:r*16+16]]
t=ExtendedTerrain(root,block_rows=656)
v=cell_collision(t,w[0],w[1]).transpose(0,2,1,3).reshape(1792,2304)
land=np.isin(v,[5,7,8,9,10,11,12,14,15]); walk=np.isin(v,[5,7,8,9,10,11,12]); labs,n=label(land)
# The lighting map identifies intended region ownership, not land or route geometry.
light=(root/'games/tbs/src/scene/lower_world_light.inc').read_text(); raw=light.split('static const u8 sLightAt[LIGHT_ROWS][LIGHT_COLUMNS] = {',1)[1].split('};',1)[0]; grid=np.array([[int(v) for v in row.split(',') if v.strip()] for row in re.findall(r'\{([\d,\s]+)\}',raw)]); assert grid.shape==(28,36)
lightmap=grid.repeat(64,0).repeat(64,1)
names=['Sunless Sea','Varethia','Namaris','Drowned Reach','Hollow Lands','Obsidian Expanse','Zealandia']
counts=np.bincount(labs.ravel()); counts[0]=0
components=[]
from scipy.ndimage import find_objects
slices=find_objects(labs)
for i in np.argsort(counts)[::-1]:
 if counts[i]<64:break
 sy,sx=slices[i-1];mask=labs[sy,sx]==i;regcounts=np.bincount(lightmap[sy,sx][mask],minlength=7);dominant=int(np.argmax(regcounts));components.append(dict(id=int(i),land_samples=int(counts[i]),walk_samples=int(np.sum(walk[sy,sx]&mask)),bounds=[5120+sx.start*4,sy.start*4,5120+sx.stop*4,sy.stop*4],touches_grid_edge=bool(sx.start==0 or sy.start==0 or sx.stop==2304 or sy.stop==1792),dominant_light_region=names[dominant],light_region_samples=dict(zip(names,map(int,regcounts)))))
places=[('Passage',6132,2976),('Port Veylan',7896,3948),('Eldermere',8000,4144),('Caer Vareth',8840,3972),('Dunrath Citadel',8520,4068),('Hollow Crown',9280,4576),('Sepulcher of Kings',8448,4616)]
for name,x,z in places: assert 5120<=x<14336 and 0<=z<7168
report=dict(checkpoint='bd6050342247d6a95a6c53dc36250051d75332ba',terrain_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),grid_world_bounds=[5120,0,14336,7168],regions=[dict(name=name,light_code=i,land_samples=int(np.sum(land&(lightmap==i))),walk_samples=int(np.sum(walk&(lightmap==i)))) for i,name in enumerate(names)],registered_places=[dict(name=name,x=x,z=z,light_region=names[int(grid[z//256,(x-5120)//256])]) for name,x,z in places],components_64_or_more_samples=components,notes=['Static two-bank 4-pixel collision samples from Worldforge native.cell_collision. Not a sailing or walking route test.','Connected components include blocked mountain perimeter and may cross light regions; do not treat them as independent named islands. Small fragments under 64 samples omitted.','Light regions are renderer zones, not political borders. No new entrances or sites allocated.'])
(out/'geography-inventory.json').write_text(json.dumps(report,indent=2)+'\n')
# Label the existing terrain-data overview (not an emulator screenshot). Same terrain hash as R609/R610.
im=Image.open(sys.argv[1]).convert('RGB'); assert im.width==1152
canvas=Image.new('RGB',(im.width,im.height+84),'#19252e');canvas.paste(im,(0,46));d=ImageDraw.Draw(canvas)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20);sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14);tiny=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',14)
d.text((16,12),'LOWER WEYARD  /  Current geography and development',font=f,fill='white')
labels=[('VARETHIA', (367,528),'#f8e6ab'),('NAMARIS',(950,422),'#e7e6fb'),('DROWNED REACH',(650,111),'#e7e6fb'),('HOLLOW LANDS',(94,244),'#e7e6fb'),('OBSIDIAN EXPANSE',(611,790),'#e7e6fb'),('ZEALANDIA',(690,461),'#e7e6fb'),('SUNLESS SEA',(302,199),'#a6d9fc')]
for text,(x,y),color in labels:
 y+=46; b=d.textbbox((0,0),text,font=tiny); width=b[2];d.rounded_rectangle((x-width//2-6,y-4,x+width//2+6,y+20),4,fill='#18242d');d.text((x-width//2,y),text,font=tiny,fill=color)
# Passage point and Varethia six existing entrance coordinates, scale 1/8; labels are placed separately.
for name,x,z in places:
 px=(x-5120)//8; py=z//8+46;d.ellipse((px-4,py-4,px+4,py+4),fill='#ffe1a0',outline='#352519',width=1)
d.text((140,420),'Passage',font=sm,fill='white',stroke_width=2,stroke_fill='#172631')
d.text((16,im.height+56),'Gold dots: existing passage + six Varethia sites. Other regions: terrain only, no registered destinations.',font=sm,fill='white')
canvas.save(out/'lower-world-overview.png');print('registered places',len(places),'components >=64 samples',len(components));print([(r['name'],r['land_samples']) for r in report['regions']]);print('terrain',report['terrain_sha256'])
