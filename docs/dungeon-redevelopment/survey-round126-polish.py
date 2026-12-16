#!/usr/bin/env python3
"""Bounded survey finish: existing layout + native TBS/TLA material blocks.
Uses the Map Factory source viewer, Dunforge's Hallbrush paving and Cavern
classification. No generated floor plan or runtime event changes. New metatiles
are append-only; reserve every original table reference and animation tile.
Run from repo root on cab5116a1a's Survey maps. Static candidate only.
"""
from pathlib import Path
import sys, json, subprocess
from PIL import Image
sys.path.insert(0, 'tools/ashfall_devkit/map_factory')
import mapfab, hallbrush, cavern, tla_moonlight as tla
from gaol_native_masonry import donor_cell

PREFIX='map_editor_kalaysurvey'
ROOT=Path('games/tbs/src/map')
BASE='cab5116a1a536a2a9ec4e20c186500826dfee0d0'
REPORT=[]

def rgb5(c):return tuple(max(0,min(248,round(v/8)*8)) for v in c)
def tint(im,kind):
    out=im.convert('RGB'); colors=[]
    for r,g,b in out.getdata():
        v=(r*3+g*5+b*2)/10
        if kind=='camp': c=(v*.85+38,v*.69+26,v*.49+18)
        elif kind=='wet': c=(v*.69+23,v*.73+27,v*.70+28)
        elif kind=='ruin': c=(v*.72+30,v*.76+28,v*.76+30)
        elif kind=='ruin_border': c=(v*.64+21,v*.68+21,v*.68+23)
        elif kind=='wall': c=(v*.73+25,v*.78+24,v*.68+24)
        elif kind=='blended': c=(r,g,b)
        else: raise ValueError(kind)
        colors.append(rgb5(c))
    out.putdata(colors);return out

def flat(s,x,y,ids=None):
    if not (0<=x<s.W and 0<=y<s.H):return False
    a=s.cell(0,x,y)
    return a[1:]==(0,0) and (ids is None or a[0]&4095 in ids) and all(s.transparent(l,s.cell(l,x,y)[0]&4095) for l in (1,2))

class Room:
    def __init__(self,name):
        self.s=mapfab.Source.get(PREFIX+name);self.p=ROOT/self.s.dir;self.d=self.s.d
        self.old=list(self.d['cells']);self.cells=list(self.old);self.mt=[tuple(r) for r in self.d['mt']]; self.orig_mt=list(self.mt)
        self.pal=Image.open(self.p/'palette.png').convert('RGB'); self.sheets={i:Image.open(self.p/f'tiles_{c}.png').copy() for i,c in enumerate('abc',1)}
        self.busy={base*512+(w&1023) for m in self.mt for w in m for base in set(self.d['header'][7:10])}
        inv=self.d['animationInventory']; dest=set(inv['destinationTiles']);self.busy|=dest|{512+i for i in dest}|set(inv['sourceTiles']);self.orig_busy=set(self.busy)
        self.rows_used={w>>12 for m in self.mt for w in m};self.new_tiles={};self.changed=[];self.donors=[];self.pal_changes=[]
        for path in self.p.iterdir():
            if path.is_file() and path.suffix in ('.png','.tsv','.s','.txt'):
                assert subprocess.check_output(['git','show',f'{BASE}:{path}'])==path.read_bytes(),path
    def write_cell(self,x,y,mid,l=0):
        ox,oy=self.s.offs[l];i=(y+oy)*128+x+ox;a=self.cells[i];v=((a[0]&0xf000)|mid,a[1],a[2]);
        if a!=v:self.cells[i]=v; self.changed.append([l,x,y,a[0]&4095,mid])
    def import_block(self,ims,kind):
        # Whole source metatile pictures; quantize block jointly into one unused palette row.
        keys=list(ims); imgs=[tint(ims[k],kind) for k in keys]; strip=Image.new('RGB',(16*len(imgs),16))
        for i,im in enumerate(imgs):strip.paste(im,(16*i,0))
        q=strip.quantize(colors=15,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
        used=sorted(set(q.getdata()));cols=[rgb5(q.getpalette()[i*3:i*3+3]) for i in used]
        row=next(i for i in range(14) if i not in self.rows_used);self.rows_used.add(row)
        for k,c in enumerate(cols,1):self.pal.putpixel((k,row),c)
        for k in range(len(cols)+1,16):self.pal.putpixel((k,row),(0,0,0))
        ix={c:i+1 for i,c in enumerate(used)};result={};base=self.d['header'][7]*512
        for i,k in enumerate(keys):
            tile=q.crop((16*i,0,16*i+16,16));pixels=list(tile.getdata()); words=[]
            for j in range(4):
                x,y=j%2*8,j//2*8; vals=tuple(ix[pixels[(y+dy)*16+x+dx]] for dy in range(8) for dx in range(8)); key=(base,vals)
                if key not in self.new_tiles:
                    a=next(a for a in range(max(base,512),min(base+1024,1536)) if a not in self.busy);self.busy.add(a);self.new_tiles[key]=a
                    sh,off=divmod(a,512); t=Image.new('P',(8,8));t.putdata(vals);self.sheets[sh].paste(t,(off%32*8,off//32*8))
                words.append(row<<12|(self.new_tiles[key]-base))
            mid=len(self.mt);self.mt.append(tuple(words));assert mid<4095;result[k]=mid
        self.donors.append({'kind':kind,'palette_row':row,'image_keys':[list(k) for k in keys]});return result
    def cave_palette(self):
        # Same indexed art and animations, subdued mineral stone; water hues unchanged.
        for row in (1,2):
            for x in range(1,16):
                r,g,b=self.pal.getpixel((x,row));c=None
                if r>g+18 and b>g+18:
                    v=(r*3+g*4+b*3)/10;c=rgb5((v*.85+16,v*.78+10,v*.81+12))
                elif row==2 and r>g and g>b+12:
                    c=rgb5((r*.83,g*.83,b*.86+8))
                if c and c!=(r,g,b):self.pal.putpixel((x,row),c);self.pal_changes.append([row,x,[r,g,b],list(c)])
    def save(self):
        s=self.s;p=self.p;lines=(p/'map.txt').read_text().splitlines();rows=[r.split() for r in lines[1:]]
        for i,(a,b) in enumerate(zip(self.old,self.cells)):
            if a!=b:
                y,x=divmod(i,128);assert rows[y][x]==mapfab.hexcell(a);rows[y][x]=mapfab.hexcell(b)
        if self.changed:(p/'map.txt').write_text(lines[0]+'\n'+'\n'.join(' '.join(r) for r in rows)+'\n')
        if self.mt!=self.orig_mt:
            (p/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',self.mt,True))
            for sh in {a//512 for a in self.new_tiles.values()}:self.sheets[sh].save(p/f'tiles_{"abc"[sh-1]}.png')
        if self.donors or self.pal_changes:
            pal=Image.new('P',self.pal.size);colors=[v for c in self.pal.getdata() for v in c];pal.putpalette(colors+[0]*(768-len(colors)));pal.putdata(list(range(224)));pal.save(p/'palette.png')
        assert mapfab.viewer.grid((p/'map.txt').read_text())[1]==self.cells
        assert all(a[1:]==b[1:] for a,b in zip(self.old,self.cells));assert self.mt[:len(self.orig_mt)]==self.orig_mt
        assert not self.orig_busy & set(self.new_tiles.values())
        REPORT.append(dict(map=s.dir,grid_art_records=len(self.changed),new_metatiles=len(self.mt)-len(self.orig_mt),new_tile_slots=len(self.new_tiles),unchanged_behavior_shape_records=16384,palette_changes=len(self.pal_changes),donors=self.donors,changes=self.changed))

# TBS native Goma weathered ground. Hallbrush's paving respects block phase.
goma=mapfab.Source.get('map_021');gim=cavern.source_render(goma)
gcells={(x,y):gim.crop((x*16,y*16,x*16+16,y*16+16)) for y in range(5,7) for x in range(7,9)}
# TLA native stone, pinned by the existing TLA importer. Entire 3x2 floor block.
d=tla.load(183);r0={(x,y):donor_cell(d,x,y) for y in range(20,22) for x in range(12,15)}

for name in ['entrancestudy','floodedoriginal']:
    r=Room(name);s=r.s;r.cave_palette();cls=cavern.classify(s)
    # Generate a small set of blended native-rock textures on the actual sand background.
    background=cavern.source_render(s)
    remap={tuple(a):tuple(b) for _,_,a,b in r.pal_changes}
    placements={}; variants={}
    if name=='entrancestudy':
        # A compact supply pad under the placed cart, notice and crates; keep a clear diagonal approach.
        rects=[(6,9,4,5),(10,9,2,3)]
    else:
        # A worn, stone-reinforced strip on the east bank and a dry supply pad.
        rects=[(18,6,3,5),(20,11,3,7),(18,18,4,6),(23,14,4,4),(20,24,3,3)]
    for rect in rects:
        for (x,y),(_,sx,sy) in hallbrush.pave(('map_021',7,5,2,2),rect).items():
            if flat(s,x,y,{8,9,16}) and cavern.look(s,x,y)!='water':
                placements[x,y]=(sx,sy)
    # Texture follows irregular shore and staging pads, with a one-cell fade on the boundary.
    for (x,y),(sx,sy) in placements.items():
        ground=background.crop((x*16,y*16,x*16+16,y*16+16)).convert('RGB');ground.putdata([remap.get(c,c) for c in ground.getdata()])
        stone=tint(gcells[sx,sy],'camp' if name=='entrancestudy' else 'wet');mask=Image.new('L',(16,16));weights=[]
        for yy in range(16):
            for xx in range(16):
                w=.63 if name=='entrancestudy' else .50
                for dx,dy,z in ((-1,0,xx),(1,0,15-xx),(0,-1,yy),(0,1,15-yy)):
                    if (x+dx,y+dy) not in placements:w*=min(1,(z+1)/10)
                weights.append(round(w*255))
        mask.putdata(weights);im=Image.composite(stone,ground,mask); key=(x,y);variants[key]=im
    tiles=r.import_block(variants,'blended')
    for (x,y),mid in tiles.items():r.write_cell(x,y,mid)
    r.save()

# Excavation already has a packed native mine tileset, and Round95 completed the
# track. Preserve its exact art as well as the winch's hidden copy strips.
r=Room('excavationoriginal');r.save()

# The Ancient and Sanctuary share a material vocabulary: weathered native TLA masonry
# in the side aisles and a darker perimeter. Preserve gold inlays, doors, columns and all actor/treasure cells.
for name in ['ancientchamber','riftgolemsanctuary']:
    r=Room(name);s=r.s;tiles=r.import_block(r0,'ruin');border=r.import_block(r0,'ruin_border')
    mask={(x,y) for y in range(s.H) for x in range(s.W) if flat(s,x,y,{101,103})}
    phase=hallbrush.pave(('TLA:map183',12,20,3,2),(0,0,s.W,s.H))
    for x,y in sorted(mask):
        _,sx,sy=phase[x,y]
        # Perimeter bands visually articulate the old chamber without pretending to raise collision height.
        edge=any((x+dx,y+dy) not in mask and (not (0<=x+dx<s.W and 0<=y+dy<s.H) or s.cell(0,x+dx,y+dy)[1]==255) for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)])
        r.write_cell(x,y,(border if edge else tiles)[sx,sy])
    # Native TLA wall courses, using intact two-row bands from map183,
    # retaining the original pilasters, caps, portal and all blocked attributes.
    wall_src={(x,y):donor_cell(d,x,y) for y in range(17,19) for x in range(9,12)}
    wall=r.import_block(wall_src,'wall')
    rects=[(9,5,10,2),(22,5,2,2),(3,13,6,2)] if name=='ancientchamber' else [(12,3,6,2),(8,6,4,2),(18,6,4,2),(5,10,3,2),(22,9,3,2)]
    for rect in rects:
        for (x,y),(_,sx,sy) in hallbrush.pave(('TLA:map183',9,17,3,2),rect).items():
            a=s.cell(0,x,y)
            if a[1:]==(255,0) and a[0]&4095 in (18,19,37) and s.transparent(1,s.cell(1,x,y)[0]&4095):r.write_cell(x,y,wall[sx,sy])
    r.save()

Path('docs/dungeon-redevelopment/survey-round126-polish.json').write_text(json.dumps({'base':BASE,'native_tested':False,'tla_pin':tla.PIN,'source_provenance':{'TBS_map_021':{'commit':BASE,'rect':[7,5,2,2]},'TLA_map_183':{'recorded_upstream_pin':tla.PIN,'repo_commit':BASE,'floor_rect':[12,20,3,2],'wall_rect':[9,17,3,2]}},'maps':REPORT},indent=2)+'\n')
print(json.dumps([{k:v for k,v in x.items() if k!='changes'} for x in REPORT],indent=2))
