#!/usr/bin/env python3
"""Registered original village exterior built from selected Garoh art."""
import argparse,json,random
from pathlib import Path
from types import SimpleNamespace
from collections import deque
from PIL import Image
from tla_moonlight import load,night_palette,metatile,first_frames,Composite, PIN
import mapfab

W,H=36,32
# Graphics coordinates (screen cells) are distinct from ground coordinates.
# Map Factory terrace convention: 8 pixels per height unit; a height of six
# raises the artwork by three metatiles, while collision stays at ground z.
HEIGHT=6
EDGE=16
STAIRS=(8,24)  # Kalay 4x3 prefab; the inner two columns are walkable.
BUILDINGS=[('keeper_home',(12,18,5,5),(4,5)),('inn',(19,20,7,5),(25,4)),
           ('western_home',(8,19,5,5),(4,21)),('eastern_home',(7,7,5,5),(27,21)),
           ('meeting_house',(11,10,8,6),(14,2))]
DOORS={'keeper_home':(6,13),'inn':(27,12),'western_home':(6,26),'eastern_home':(28,26),'meeting_house':(17,11)}
DOOR_IDS={name: i for i,name in enumerate(('keeper_home','inn','western_home','eastern_home','meeting_house'),2)}
POND=(15,20,5,5)
NPCS=[(10,12),(23,11),(13,19),(21,25),(17,13),(7,28),(27,19),(22,28)]
ENTRY=(18,31)
VIEWPOINTS={(17,25),(14,22),(20,22),(14,19)}
# Source Fuchin waterfall (map_060), four central water columns plus banks.
# The cascade descends from the terrace to the northern lip of the pond.
WATERFALL=(6,2,6,7,14,13)
# Fit the source lip, falling water, spray and outflow to the original height.
WATERFALL_ROWS=(13,14,15,17,6,7,8)

def ground_y(y):
    return y+HEIGHT//2 if y<EDGE-HEIGHT//2+1 else y


def build(out):
    rng=random.Random(459)
    village,pond=load(54),load(55)
    # The village donor shares its graphics palette with the path. Do not
    # preserve the path's moon shades on ordinary village art.
    vpal=night_palette(village['palette'])
    # Override only the village's lit-window color as the original scene does.
    vpal[30]=(216,200,160)
    # No moon accent colors on the village donor: use the same night formula.
    for i in range(97,106):
        r,g,b=village['palette'][i]; lum=(2*(r//8)+4*(g//8)+b//8)*1024//96
        vpal[i]=tuple(min(31,lum*t//1024)*8 for t in (5,6,12))
    srcs=[]; comp=Composite()
    for tag,d,pal in [('village',village,vpal),('pond',pond,night_palette(pond['palette']))]:
        src=SimpleNamespace(ref='moonlight_'+tag,dir='tla/map_'+('054' if tag=='village' else '055'),d=dict(d,palette=pal)); srcs.append(src)
    comp._frames={s.ref:first_frames(s.d) for s in srcs}
    blank=(0,0,0,0); cells=[[[blank for x in range(W)] for y in range(H)] for l in range(3)]
    blocked={(x,y) for y in range(H) for x in range(W) if x in (0,W-1) or y<HEIGHT//2 or (y==H-1 and x!=ENTRY[0])}
    # All world collision is assigned in ground coordinates. The face is
    # painted only in screen coordinates, matching Townforge's op_terrace.
    shapes={(x,y):(0,HEIGHT if y<=EDGE else 0,0,0) for y in range(H) for x in range(W)}
    def stamp(src,sx,sy,x,y,is_pond=False):
        layers=[tuple(comp.translate(src,l,metatile(src.d,l,sx,sy))) for l in range(3)]
        if is_pond:
            for l in range(3):cells[l][y][x]=layers[l]
        else:
            cells[0][y][x]=layers[0]; cells[1][y][x]=blank
            cells[2][y][x]=layers[1]
    v,p=srcs
    grass=[(18,26),(23,19),(17,18)]
    path=[(14,17),(18,19)]
    # A bent lower approach forks around the pond. Upper footpaths connect
    # the two stairways with homes and the meeting house, not a town-wide grid.
    path_cells=set()
    def lane(x0,y0,x1,y1,w=2):
        assert x0==x1 or y0==y1
        for y in range(min(y0,y1),max(y0,y1)+1):
            for x in range(min(x0,x1),max(x0,x1)+1):
                for dy in range(w if y0==y1 else 1):
                    for dx in range(w if x0==x1 else 1):path_cells.add((x+dx,y+dy))
    for seg in [(18,27,18,31),(6,26,28,26),(12,18,12,26),(23,17,23,26),
                (9,17,12,17),(23,17,25,17),(6,10,28,10),(9,10,9,13),(25,9,25,13),
                (17,8,17,10),(27,9,27,10),(12,19,23,19),(14,25,20,25)]:lane(*seg)
    for y in range(H):
        for x in range(W):
            # Select only clean ground variants, never cliff or object fragments.
            sx,sy=rng.choice(path if (x,y) in path_cells else grass);stamp(v,sx,sy,x,y)
    for name,(sx,sy,w,h),(dx,dy) in BUILDINGS:
        for yy in range(h):
            for xx in range(w):
                x,y=dx+xx,dy+yy
                old=cells[0][y][x]
                stamp(v,sx+xx,sy+yy,x,y)
                if name!='meeting_house' and not any(cells[2][y][x]): cells[0][y][x]=old
                blocked.add((x,ground_y(y)))
    px,py,pw,ph=POND
    for yy in range(ph):
        for xx in range(pw):stamp(p,9+xx,7+yy,px+xx,py+yy,True);blocked.add((px+xx,py+yy))
    # Reuse the exact cliff and staircase crops from Townforge's harbor
    # prefab library. Their static layers stay out of BG2 (moon only).
    harbor=mapfab.Library('harbor',mixed=True)
    kalay=mapfab.Source.get('map_093')
    kpal=[]
    for r,g,b in kalay.d['palette']:
        lum=(2*(r//8)+4*(g//8)+b//8)*1024//96
        kpal.append(tuple(min(31,lum*t//1024)*8 for t in (5,6,12)))
    ks=SimpleNamespace(ref='moonlight_terrace',dir='tbs/map_093',d=dict(kalay.d,palette=kpal))
    def terrace_picture(name,dx,dy):
        sx,sy,w,h=harbor.prefabs[name]['rect']
        for yy in range(h):
            for xx in range(w):
                x,y=dx+xx,dy+yy
                for li in (0,1,2):
                    srcrow=tuple(kalay.d['mt'][kalay.cell(li,sx+xx,sy+yy)[0]&4095])
                    row=tuple(comp.translate(ks,li,srcrow))
                    if li==0: cells[0][y][x]=row
                    else: cells[2][y][x]=tuple(a or b for a,b in zip(row,cells[2][y][x]))
    stair_columns={x for sx in STAIRS for x in range(sx,sx+4)}
    for x in range(0,W,2):
        if x not in stair_columns:terrace_picture('cliff',x,EDGE-HEIGHT//2+1)
    for x in range(W):blocked.add((x,EDGE))
    for sx in STAIRS:
        terrace_picture('stairs',sx,EDGE-HEIGHT//2+1)
        for x in (sx+1,sx+2):
            for k in range(3):
                y=EDGE-2+k
                blocked.discard((x,y));shapes[x,y]=(2,HEIGHT-2*k,HEIGHT-2*(k+1),0)
    # Fuchin's actual animated waterfall: import its cliff and water crop
    # into the village's static ground/foreground, not the reflection plane.
    # The donor's darker RGB555 palette is local; Garoh's moon is untouched.
    falls=mapfab.Source.get('map_060'); fpal=[]
    for r,g,b in falls.d['palette']:
        lum=(2*(r//8)+4*(g//8)+b//8)//7
        # One authored 8-shade waterfall ramp, before palette packing.
        shade=(lum*7+15)//31
        fpal.append((shade*8,shade*16,shade*24))
    fs=SimpleNamespace(ref='moonlight_waterfall',dir='tbs/map_060',d=dict(falls.d,palette=fpal))
    sx,sy,fw,fh,dx,dy=WATERFALL
    waterfall_cells={(dx+xx,dy+yy) for yy in range(fh) for xx in range(fw)}
    for yy in range(fh):
        for xx in range(fw):
            x,y=dx+xx,dy+yy
            source_y=WATERFALL_ROWS[yy]
            source_x=sx+xx+(1 if yy<4 else 0)
            ground=tuple(comp.translate(fs,0,tuple(falls.d['mt'][falls.cell(0,source_x,source_y)[0]&4095])))
            upper=blank
            for li in (2,1):
                row=tuple(comp.translate(fs,li,tuple(falls.d['mt'][falls.cell(li,source_x,source_y)[0]&4095])))
                upper=tuple(a or b for a,b in zip(row,upper))
            cells[0][y][x]=ground;cells[2][y][x]=upper
    # Open a narrow channel in the northern rock lip of the Garoh pond.
    # The reflected moon remains on its independent BG2 layer, untouched.
    for x in range(16,19):
        source_x=x-8
        for li in (0,2):
            donor_li=0 if li==0 else 1
            row=tuple(comp.translate(fs,donor_li,tuple(falls.d['mt'][falls.cell(donor_li,source_x,8)[0]&4095])))
            cells[li][20][x]=row
    # All cascade art is off-limits; the western bank still permits viewing.
    blocked.update((x,y) for x in range(15,20) for y in range(15,20))
    # Reserve the complete physical ground below the face. The two stairs
    # are the only crossings, and the side walls remain solid.
    # Whole boulder crops instead of disconnected donor cliff fragments.
    for sx,sy,w,h,dx,dy in [(20,7,5,4,1,0),(20,7,5,4,30,17)]:
        for yy in range(h):
            for xx in range(w):stamp(v,sx+xx,sy+yy,dx+xx,dy+yy);blocked.add((dx+xx,ground_y(dy+yy)))
    # Harvest complete trees using the existing Map Factory library. Use a
    # static foreground for them, leaving BG2 entirely free for the pond.
    tbs=mapfab.Source.get('map_031'); tpal=[]
    for r,g,b in tbs.d['palette']:
        lum=(2*(r//8)+4*(g//8)+b//8)*1024//96
        tpal.append(tuple(min(31,lum*t//1024)*8 for t in (5,6,12)))
    ts=SimpleNamespace(ref='moonlight_trees',dir='tbs/map_031',d=dict(tbs.d,palette=tpal))
    # The leaf/trunk palette rows identify the complete tree, independent of
    # the donor's neighboring grass and cliffs. Take both static object layers.
    tree_variants=[(2,7,3),(4,7,12),(3,23,7)]
    tree_sites=[(8,0),(11,1),(22,0),(32,0),(0,5),(0,9),(31,8),
                (10,3),(20,5),(2,25),(10,27),(13,28),(21,28),(31,27),
                (1,20),(31,21),(11,21),(21,21),(0,28),(33,12),(31,13),
                (2,11),(12,0),(24,0),(29,0),(32,4),(1,29),(25,28),
                (0,17),(3,17),(0,21),(32,24),(12,9),(20,9),(29,10),(0,1),
                (8,28),(24,27),(3,29),(31,29),(11,5),(21,3),(30,2)]
    targets=set(DOORS.values())|set(NPCS)|VIEWPOINTS|{ENTRY}|{(x,y) for sx in STAIRS for x in (sx+1,sx+2) for y in range(13,19)}
    for n,(dx,dy) in enumerate(tree_sites):
        sx,sy,bank=tree_variants[n%len(tree_variants)]
        if dx+3>W or dy+4>H:continue
        grouped={}
        for yy in range(4):
            for xx in range(3):
                combined=blank
                for li in (1,2):
                    row=tbs.d['mt'][tbs.cell(li,sx+xx,sy+yy)[0]&4095]
                    translated=tuple(t if e>>12==bank else 0 for e,t in zip(row,comp.translate(ts,li,tuple(row))))
                    combined=tuple(a or b for a,b in zip(translated,combined))
                if any(combined):grouped[(dx+xx,dy+yy)]=combined
        # Trees may not cover the retaining face or stairs, even visually.
        if any(EDGE-HEIGHT//2+1<=y<=EDGE for x,y in grouped) or set(grouped)&waterfall_cells:continue
        footprint={(x,ground_y(y)) for x,y in grouped}
        if not grouped or footprint&targets or any((x,y) in blocked and 0<x<W-1 and HEIGHT//2<=y<H-1 for x,y in footprint):continue
        for (x,y),row in grouped.items():cells[2][y][x]=row;blocked.add((x,ground_y(y)))
    # Small native rock and scrub clusters break up empty ground. Keep
    # foliage off routes and the pond, and avoid reusing entire map fragments.
    rocks=[(1,28,2,2),(21,29,2,2),(7,28,3,2)]
    rock_sites=[(3,10),(11,11),(21,12),(30,11),(2,19),(10,20),
                (25,20),(32,26),(14,27),(23,29),(5,30),(30,29),(12,2)]
    for i,(dx,dy) in enumerate(rock_sites):
        sx,sy,w,h=rocks[i%len(rocks)]
        if dx+w>W or dy+h>H:continue
        footprint={(dx+xx,ground_y(dy+yy)) for yy in range(h) for xx in range(w)}
        if footprint & (targets|blocked) or any((dx+xx,dy+yy) in waterfall_cells or (dx+xx,dy+yy) in path_cells or EDGE-HEIGHT//2+1<=dy+yy<=EDGE for yy in range(h) for xx in range(w)):continue
        for yy in range(h):
            for xx in range(w):
                # The rock prefab uses the donor's full ground picture.
                # Never borrow donor collision or its unrelated overlays.
                x,y=dx+xx,dy+yy
                row=tuple(tbs.d['mt'][tbs.cell(0,sx+xx,sy+yy)[0]&4095])
                cells[0][y][x]=tuple(comp.translate(ts,0,row))
                for li in (1,2):
                    row=tuple(tbs.d['mt'][tbs.cell(li,sx+xx,sy+yy)[0]&4095])
                    cells[2][y][x]=tuple(a or b for a,b in zip(comp.translate(ts,li,row),cells[2][y][x]))
        blocked.update(footprint)
    # Check every reserved approach, NPC stand and pond viewing edge.
    targets=set(DOORS.values())|set(NPCS)|VIEWPOINTS
    assert not (blocked & targets), blocked & targets
    walk={(x,y) for x in range(W) for y in range(H)}-blocked-set(NPCS)
    seen={ENTRY}; queue=deque(seen)
    while queue:
        x,y=queue.popleft()
        for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if q in walk and q not in seen:seen.add(q);queue.append(q)
    assert set(DOORS.values())|VIEWPOINTS <= seen
    assert all(any((x+dx,y+dy) in seen for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))) for x,y in NPCS)
    comp.finalize(); out.mkdir(parents=True,exist_ok=True);comp.write(out)
    data=dict(size=[W,H],source_commit=PIN,source_maps=['tla/map_054','tla/map_055','tbs/map_031','tbs/map_093','tbs/map_060'],waterfall=list(WATERFALL),layers=['BG3','BG2','BG1'],priority=[2,3,1],
        metatile_words=[[[[comp.final_word(e) for e in cell] for cell in row] for row in layer] for layer in cells],
        blocked=sorted(blocked),height=HEIGHT,terrace_edge=EDGE,stairs=STAIRS,ground_shapes=[[list(shapes[x,y]) for x in range(W)] for y in range(H)],entry=ENTRY,door_approaches=DOORS,npc_stands=NPCS,reachable_cells=len(seen),report=comp.report(),registered=True)
    write_native_tables(data,out)
    (out/'village.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    pal=[c for row in comp._filled() for c in row]; im=Image.new('RGBA',(W*16,H*16),(0,0,0,255))
    for li in (1,0,2):
        overlay=Image.new('RGBA',im.size)
        for y,row in enumerate(data['metatile_words'][li]):
            for x,cell in enumerate(row):
                for k,e in enumerate(cell):
                    if not e:continue
                    t=comp.tiles[e&1023]; pixels=[]
                    for j in range(8):
                        for i in range(8):
                            c=t[(7-j if e&2048 else j)*8+(7-i if e&1024 else i)];pixels.append((*pal[(e>>12)*16+c],255) if c else (0,0,0,0))
                    tile=Image.new('RGBA',(8,8));tile.putdata(pixels);overlay.paste(tile,(x*16+k%2*8,y*16+k//2*8))
        im.alpha_composite(overlay)
    # Preview the actual imported cloak, not a drawn stand-in. These are
    # planned actor positions; no scene registration or NPC events yet.
    sprite=Image.open(mapfab.ROOT/'games/tbs/src/graphics/sprite/spr_449.png').crop((0,0,32,32))
    rgb=sprite.convert('RGBA'); rgb.putalpha(Image.frombytes('L',sprite.size,bytes(255 if i else 0 for i in sprite.getdata())))
    for x,y in NPCS: im.alpha_composite(rgb,(x*16-8,(y-(HEIGHT//2 if y<=EDGE else 0))*16-16))
    im.convert('RGB').resize((W*32,H*32),Image.Resampling.NEAREST).save(out/'village-preview.png')
    return data

def write_native_tables(data,out):
    # Height and slope shapes are written at ground z. Native door numbers are allocated only to the local scene group.
    blocked=set(map(tuple,data['blocked']))
    table=[(0,0,0,0)]; lookup={table[0]:0}; layers=[]
    shape_table=[(0,0,0,0)]; shape_lookup={shape_table[0]:0}
    for li,plane in enumerate(data['metatile_words']):
        layer=[]
        for y,row in enumerate(plane):
            for x,words in enumerate(row):
                k=tuple(words)
                if k not in lookup:lookup[k]=len(table);table.append(k)
                # The ground word's high bit denotes walkable base geometry;
                # the field collision uses behavior 0xff for impassable cells.
                sh=tuple(data['ground_shapes'][y][x]) if li==0 else (0,0,0,0)
                if sh not in shape_lookup:shape_lookup[sh]=len(shape_table);shape_table.append(sh)
                layer.append((lookup[k] | (0x8000 if li==0 else 0), (255 if (x,y) in blocked else (1 if (x,y)==ENTRY else next((DOOR_IDS[n] for n,cell in DOORS.items() if cell==(x,y)),0))) if li==0 else 0,shape_lookup[sh]))
        layers.append(layer)
    model=SimpleNamespace(W=W,H=H,layers=layers)
    (out/'map.txt').write_text(mapfab.grid_text(model,(0,255,0)))
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',table,True))
    (out/'shapes.tsv').write_text(mapfab.table_text('shape:u8\theight0:u8\theight1:u8\theight2:u8',shape_table,False))
    (out/'blend.tsv').write_text('end\n')
    spec=dict(id='moonlightvillage',label='MoonlightVillage',size=[W,H],composite=True)
    primary=SimpleNamespace(dir='Garoh art composite',d={'header':[0,0,2*W,2*H,2,3,1,1,1,1,0,0],
        'layers':[[0,0,16,16,0,0,255,255]]*3})
    (out/'map.s').write_text(mapfab.map_asm(spec,primary,{'ANIMATION':'tileset_anims.tsv','BLEND':'blend.tsv'}))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True);a=parser.parse_args();d=build(a.out);print(d['report'],d['reachable_cells'])
