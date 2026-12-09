#!/usr/bin/env python3
"""Original village exterior prefab built from selected Garoh art. Not registered."""
import argparse,json,random
from pathlib import Path
from types import SimpleNamespace
from collections import deque
from PIL import Image
from tla_moonlight import load,night_palette,metatile,first_frames,Composite, PIN
import mapfab

W,H=32,28
# Crops: source x,y,w,h, destination x,y. All positions are village-local.
BUILDINGS=[('keeper_home',(12,18,5,5),(5,5)),('inn',(19,20,7,5),(21,5)),
           ('western_home',(8,19,5,5),(5,16)),('eastern_home',(7,7,5,5),(23,16)),
           ('meeting_house',(12,18,5,5),(14,3))]
DOORS={'keeper_home':(7,10),'inn':(23,10),'western_home':(7,21),'eastern_home':(24,21),'meeting_house':(16,8)}
POND=(13,13,5,5)
NPCS=[(10,12),(21,12),(12,21),(20,22),(16,10),(5,23)]
ENTRY=(16,27)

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
    blocked={(x,y) for y in range(H) for x in range(W) if x in (0,W-1) or y==0 or (y==H-1 and x!=ENTRY[0])}
    def stamp(src,sx,sy,x,y,is_pond=False):
        layers=[tuple(comp.translate(src,l,metatile(src.d,l,sx,sy))) for l in range(3)]
        if is_pond:
            for l in range(3):cells[l][y][x]=layers[l]
        else:
            # In Garoh village BG1 is a duplicate subset of BG2 for overheads.
            # Keep only the full static object plane on BG1 in this prototype.
            # Thus BG2 is exclusively reserved for the moon.
            cells[0][y][x]=layers[0]; cells[1][y][x]=blank
            cells[2][y][x]=layers[1]
    v,p=srcs
    grass=[(18,26),(23,19),(17,18)]
    path=[(14,17),(18,19)]
    for y in range(H):
        for x in range(W):
            on_path=(14<=x<=17 and y>=8) or (10<=y<=12 and 5<=x<=26) or (21<=y<=22 and 5<=x<=26)
            sx,sy=rng.choice(path if on_path else grass);stamp(v,sx,sy,x,y)
    for name,(sx,sy,w,h),(dx,dy) in BUILDINGS:
        for yy in range(h):
            for xx in range(w):
                x,y=dx+xx,dy+yy
                # Preserve the authored ground around the building, not stray
                # cliff/well fragments from its original neighborhood.
                old=cells[0][y][x]
                stamp(v,sx+xx,sy+yy,x,y)
                if not any(cells[2][y][x]): cells[0][y][x]=old
                blocked.add((x,y))
    px,py,pw,ph=POND
    for yy in range(ph):
        for xx in range(pw):stamp(p,9+xx,7+yy,px+xx,py+yy,True);blocked.add((px+xx,py+yy))
    # Native cliff and boulder crops, intentionally separated rather than
    # random individual cliff-edge metatiles (which would create seams).
    for sx,sy,w,h,dx,dy in [(20,7,5,4,2,1),(19,3,6,3,25,11)]:
        for yy in range(h):
            for xx in range(w):stamp(v,sx+xx,sy+yy,dx+xx,dy+yy);blocked.add((dx+xx,dy+yy))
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
    tree_sites=[(8,0),(11,0),(20,0),(27,0),(0,6),(0,17),(8,23),
                (11,23),(20,23),(29,17),(28,7),(9,14),(19,14),(0,22)]
    targets=set(DOORS.values())|set(NPCS)|{(16,18),(12,15),(18,15),ENTRY}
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
        if not grouped or set(grouped)&targets or any((x,y) in blocked and 0<x<W-1 and 0<y<H-1 for x,y in grouped):continue
        for (x,y),row in grouped.items():cells[2][y][x]=row;blocked.add((x,y))
    # Check every reserved approach, NPC stand and pond viewing edge.
    targets=set(DOORS.values())|set(NPCS)|{(16,18),(12,15),(18,15)}
    assert not (blocked & targets), blocked & targets
    walk={(x,y) for x in range(W) for y in range(H)}-blocked-set(NPCS)
    seen={ENTRY}; queue=deque(seen)
    while queue:
        x,y=queue.popleft()
        for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if q in walk and q not in seen:seen.add(q);queue.append(q)
    assert set(DOORS.values())|{(16,18),(12,15),(18,15)} <= seen
    assert all(any((x+dx,y+dy) in seen for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))) for x,y in NPCS)
    comp.finalize(); out.mkdir(parents=True,exist_ok=True);comp.write(out)
    data=dict(size=[W,H],source_commit=PIN,source_maps=['tla/map_054','tla/map_055','tbs/map_031'],layers=['BG3','BG2','BG1'],priority=[2,3,1],
        metatile_words=[[[[comp.final_word(e) for e in cell] for cell in row] for row in layer] for layer in cells],
        blocked=sorted(blocked),entry=ENTRY,door_approaches=DOORS,npc_stands=NPCS,reachable_cells=len(seen),report=comp.report(),registered=False)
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
    sprite=Image.open(mapfab.ROOT/'games/tbs/src/graphics/sprite/spr_498.png').crop((0,0,32,32))
    rgb=sprite.convert('RGBA'); rgb.putalpha(Image.frombytes('L',sprite.size,bytes(255 if i else 0 for i in sprite.getdata())))
    for x,y in NPCS: im.alpha_composite(rgb,(x*16-8,y*16-16))
    im.convert('RGB').resize((W*32,H*32),Image.Resampling.NEAREST).save(out/'village-preview.png')
    return data

def write_native_tables(data,out):
    # Flat, conservative walkability. Native doors/trigger numbers remain
    # unallocated until the owning scene is registered. Reserve all approaches.
    blocked=set(map(tuple,data['blocked']))
    table=[(0,0,0,0)]; lookup={table[0]:0}; layers=[]
    for li,plane in enumerate(data['metatile_words']):
        layer=[]
        for y,row in enumerate(plane):
            for x,words in enumerate(row):
                k=tuple(words)
                if k not in lookup:lookup[k]=len(table);table.append(k)
                # The ground word's high bit denotes walkable base geometry;
                # the field collision uses behavior 0xff for impassable cells.
                layer.append((lookup[k] | (0x8000 if li==0 else 0), 255 if li==0 and (x,y) in blocked else 0,0))
        layers.append(layer)
    model=SimpleNamespace(W=W,H=H,layers=layers)
    (out/'map.txt').write_text(mapfab.grid_text(model,(0,255,0)))
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',table,True))
    (out/'shapes.tsv').write_text('shape:u8\theight0:u8\theight1:u8\theight2:u8\n0\t0\t0\t0\n')
    (out/'blend.tsv').write_text('end\n')
    spec=dict(id='moonlightvillage',label='MoonlightVillage',size=[W,H],composite=True)
    primary=SimpleNamespace(dir='Garoh art composite',d={'header':[0,0,2*W,2*H,2,3,1,1,1,1,0,0],
        'layers':[[0,0,16,16,0,0,255,255]]*3})
    (out/'map.s').write_text(mapfab.map_asm(spec,primary,{'ANIMATION':'tileset_anims.tsv','BLEND':'blend.tsv'}))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True);a=parser.parse_args();d=build(a.out);print(d['report'],d['reachable_cells'])
