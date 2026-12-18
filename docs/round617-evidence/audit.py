"""Read-only R617 audit of lower-world terrain, using Worldforge's two-bank decoder.
4-pixel, cardinal connectivity is conservative; not a native route replay.
Run from repo root. Outputs are diagnostic, not new site allocations.
"""
import gzip
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import label, find_objects, minimum_filter
from PIL import Image, ImageDraw, ImageFont

ROOT = Path.cwd()
OUT = ROOT / 'docs/round617-evidence'
sys.path[:0] = [str(ROOT/'tools/ashfall_devkit/worldforge'), str(ROOT/'tools/ashfall_devkit/runner')]
from native import cell_collision
from naval_extended_world import ExtendedTerrain

X0, STEP = 5120, 4
NAMES = ['Sunless Sea','Varethia','Namaris','Drowned Reach','Hollow Lands','Obsidian Expanse','Zealandia']
TERRAIN = ROOT/'games/tbs/src/map/lower_world/blocks.tsv'
LIGHT = ROOT/'games/tbs/src/scene/lower_world_light.inc'
ABYSS = ROOT/'games/tbs/src/field/lower_world_abyss.inc'
NAVAL = ROOT/'games/tbs/include/ashfall_naval_pilot.h'
PLACES = [('Passage',6132,2976,6132,3004),('Port Veylan',7896,3948,7912,3928),('Eldermere',8000,4144,7972,4148),('Caer Vareth',8840,3972,8812,3976),('Dunrath Citadel',8520,4068,8492,4072),('Hollow Crown',9280,4576,9252,4580),('Sepulcher of Kings',8448,4616,8476,4620)]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def at(x,z):
    return z//STEP, (x-X0)//STEP

def xy(y,x):
    return [int(X0+x*STEP),int(y*STEP)]

def shift(a,dy,dx):
    """Result at y,x is input at y+dy,x+dx, with no wrap."""
    result=np.zeros_like(a)
    h,w=a.shape
    y0,y1=max(0,-dy),min(h,h-dy)
    x0,x1=max(0,-dx),min(w,w-dx)
    result[y0:y1,x0:x1]=a[y0+dy:y1+dy,x0+dx:x1+dx]
    return result

def clear(a, radius):
    return minimum_filter(a, size=2*radius+1, mode='constant', cval=0)

rows=[r.split() for r in TERRAIN.read_text().splitlines()]
w=np.empty((2,224,288),np.int64)
for bank in range(2):
    for y in range(14):
        for x in range(18):
            r,c=divmod(bank*252+y*18+x,32)
            w[bank,y*16:(y+1)*16,x*16:(x+1)*16]=[[int(v,16) for v in rr[c*16:c*16+16]] for rr in rows[r*16:r*16+16]]
v=cell_collision(ExtendedTerrain(ROOT,block_rows=656),w[0],w[1]).transpose(0,2,1,3).reshape(1792,2304)
raw=LIGHT.read_text().split('static const u8 sLightAt[LIGHT_ROWS][LIGHT_COLUMNS] = {',1)[1].split('};',1)[0]
grid=np.array([[int(v) for v in row.split(',') if v.strip()] for row in re.findall(r'\{([\d,\s]+)\}',raw)])
assert grid.shape==(28,36)
light=grid.repeat(64,0).repeat(64,1)
abyss=np.array([int(n) for n in re.search(r'sAbyss\[\] = \{([^}]+)\}',ABYSS.read_text())[1].split(',') if n.strip()])
assert len(abyss)==288
valid=np.arange(v.shape[0])[:,None]*4 < abyss.repeat(8)[None,:]*32-24
land=valid & np.isin(v,[5,7,8,9,10,11,12,14,15])
water=valid & np.isin(v,[1,2,3,4,6])
walk=valid & (v>=5) & (v<=12)
hull=clear(water,2)
foot=clear(walk,1)
wl,nw=label(walk)
hl,nh=label(hull)
west=int(hl[at(6216,3000)]); port=int(hl[at(7888,3928)])
assert west and port
sea=hl==west
# Match the current beach lane predicate, then compare its serialization window.
# 6 is both walkable and sail-capable in the engine; it is NOT dry land.
nav=NAVAL.read_text()
def macro(name): return int(re.search(r'#define '+name+r' (\d+)',nav)[1])
bx,bz,bs=[macro('NAVAL_BEACH_'+k) for k in ('X0','Z0','SIZE')]
y,x=np.ogrid[:v.shape[0],:v.shape[1]]
xx=X0+x*4; zz=y*4
window=(xx>=bx+40)&(xx<bx+bs-40)&(zz>=bz+40)&(zz<bz+bs-40)
window &= ~((xx>=7792)&(xx<=8016)&(zz>=3816)&(zz<=4040))
lanes=[]; current=[]
landings=np.zeros_like(walk,dtype=bool); active_landings=np.zeros_like(walk,dtype=bool)
for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
    ok=sea & shift(foot,dy*6,dx*6) & shift(foot,dy*8,dx*8)
    for side in (-1,0,1):
        sand_seen=np.zeros_like(walk,dtype=bool)
        for i in range(7):
            offy=dy*i+side*dx; offx=dx*i-side*dy
            sand=shift(valid & (v==5),offy,offx)
            wet=shift(water,offy,offx)
            ok &= sand | (~sand_seen & wet)
            sand_seen |= sand
        ok &= sand
    lanes.append(ok);current.append(ok&window)
    landings |= shift(ok,-dy*6,-dx*6)
    active_landings |= shift(ok&window,-dy*6,-dx*6)
# Connected physical land includes mountain walls; list all fragments, no cutoff.
def components(mask, kind, extra=None):
    labels,n=label(mask);counts=np.bincount(labels.ravel()); result=[]
    for i,sl in enumerate(find_objects(labels),1):
        sy,sx=sl; m=labels[sl]==i; regs=np.bincount(light[sl][m],minlength=7)
        rec={'id':i,'samples':int(counts[i]),'bounds_half_open':xy(sy.start,sx.start)+xy(sy.stop,sx.stop),'lighting_zone':NAMES[int(regs.argmax())],'region_samples':dict(zip(NAMES,map(int,regs)))}
        if extra: rec.update(extra(sl,m))
        result.append(rec)
    return labels,sorted(result,key=lambda r:-r['samples'])
walk_landing_ids=set(np.unique(wl[landings]))-{0}; active_ids=set(np.unique(wl[active_landings]))-{0}
walk_sizes=np.bincount(wl.ravel()); walk_sizes[0]=0

def land_extra(sl,m):
    ids=set(np.unique(wl[sl][m]))-{0}
    return {'dry_walk_samples':int(np.sum(m & walk[sl] & (v[sl]!=6))), 'walk_components':sorted(map(int,ids)), 'potential_beach_access':bool(ids&walk_landing_ids),'current_beach_access':bool(ids&active_ids)}
ll,lands=components(land,'land',land_extra)
_,waters=components(water,'water',lambda sl,m:{'west_hull_connected_samples':int(np.sum(m&sea[sl])),'hull_clear_samples':int(np.sum(m&hull[sl]))})
_,ridges=components(valid&np.isin(v,[14,15]),'blocked terrain')
_,walks=components(walk,'walk',lambda sl,m:{'potential_landing_samples':int(np.sum(m&landings[sl])),'active_landing_samples':int(np.sum(m&active_landings[sl]))})
# Complete registered return positions. Note icon positions may be blocked but nearby contact is possible.
places=[]
for name,ix,iz,rx,rz in PLACES:
    ar=at(rx,rz); ai=at(ix,iz); ident=int(wl[ar]);
    places.append({'name':name,'icon':[ix,iz],'return':[rx,rz],'return_collision':int(v[ar]),'return_valid':bool(valid[ar]),'return_walk_component':ident,'return_clear_4px':bool(foot[ar]),'icon_collision':int(v[ai]),'return_in_west_shore_walk_component':ident==wl[at(6192,3000)],'return_in_veylan_walk_component':ident==wl[at(7912,3928)]})
regions=[]
for i,name in enumerate(NAMES):
    m=light==i
    regions.append({'name':name,'in_bounds_samples':int(np.sum(valid&m)),'dry_walk_samples':int(np.sum(walk&m&(v!=6))),'hull_reachable_samples':int(np.sum(sea&m)),'potential_directional_beach_lanes':sum(int(np.sum(a&m)) for a in lanes),'currently_encodable_directional_beach_lanes':sum(int(np.sum(a&m)) for a in current),'potential_landing_cells':int(np.sum(landings&m)),'active_landing_cells':int(np.sum(active_landings&m)),'land_components_dominant':sum(c['lighting_zone']==name for c in lands),'major_dry_fragments_ge64':sum(c['lighting_zone']==name and c['samples']>=64 for c in lands)})
report={'base':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'hashes':{str(p.relative_to(ROOT)):sha(p) for p in (TERRAIN,LIGHT,ABYSS,NAVAL)},'grid':[X0,0,14336,7168],'sample_px':4,'west_berth_hull_component':west,'veylan_berth_hull_component':port,'same_sea_component':west==port,'excluded_abyss_samples':int((~valid).sum()),'beach_encoding_window':[bx,bz,bx+bs,bz+bs],'regions':regions,'registered_places':places,'land_fragments':lands,'walk_components':walks,'water_components':waters,'blocked_terrain_components':ridges,'notes':['All components included, even one-cell artifacts. IDs are local to each category, not names or site allocations. 4-neighbor connectivity; region colors are lighting zones, not national borders.','Beach lanes are static cardinal samples of actual NavalPilot_BeachLane predicates, not native boarding tests. Counts are directional alternatives, not distinct ports. Potential lanes omit the current coordinate window and the protected Port Veylan exclusion.','Water component count includes tiny pools and straits; do not infer named rivers or lakes from connectivity alone. Mountain/blocked codes include map borders. No terrain changed.']}
(OUT/'geography-audit.json.gz').write_bytes(gzip.compress((json.dumps(report,indent=2,default=lambda v:v.item())+'\n').encode(),mtime=0))
print(json.dumps({k:v for k,v in report.items() if k not in ['land_fragments','walk_components','water_components','blocked_terrain_components']},indent=2,default=lambda v:v.item()))
print('component counts',len(lands),len(walks),len(waters),len(ridges))
# Collision-data diagnostic overview, not an emulator rendering.
colors=np.full((*v.shape,3),(20,27,41),dtype=np.uint8)
colors[water]=(57,79,103);colors[sea]=(37,106,144)
colors[land]=(92,91,104);colors[walk & (v!=6)]=(114,154,122);colors[valid & (v==6)]=(91,147,153)
colors[landings]=(247,207,105);colors[active_landings]=(252,138,76)
colors[~valid]=(12,15,22)
img=Image.fromarray(colors).resize((1152,896),Image.Resampling.NEAREST)
canvas=Image.new('RGB',(1152,994),'#19252e');canvas.paste(img,(0,48));d=ImageDraw.Draw(canvas)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20);sm=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14);tiny=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',13)
d.text((14,12),'LOWER WEYARD  /  R617 navigation audit',font=font,fill='white')
for name,(px,py) in [('VARETHIA',(367,528)),('NAMARIS',(950,422)),('DROWNED REACH',(650,111)),('HOLLOW LANDS',(94,244)),('OBSIDIAN EXPANSE',(611,790)),('ZEALANDIA',(690,461)),('SUNLESS SEA',(302,199))]:
    d.text((px,py+48),name,font=tiny,fill='white',anchor='mm',stroke_width=3,stroke_fill='#18242d')
for name,ix,iz,rx,rz in PLACES:
    px=(ix-X0)//8;py=iz//8+48;d.ellipse((px-3,py-3,px+3,py+3),fill='#ffffff',outline='#222222')
# Visualize the current beach window (margin included, not claiming new terrain).
d.rectangle(((bx+40-X0)//8,(bz+40)//8+48,(bx+bs-40-X0)//8,(bz+bs-40)//8+48),outline='#f4a45e',width=2)
for start,color,name in [(16,'#256a90','West-connected hull water'),(275,'#729a7a','Dry walkable'),(452,'#5c5b68','Blocked terrain'),(634,'#f7cf69','Potential landing'),(824,'#fc8a4c','Current window landing')]:
    d.rectangle((start,958,start+15,973),fill=color);d.text((start+21,958),name,font=sm,fill='white')
canvas.save(OUT/'navigation-audit.png')
