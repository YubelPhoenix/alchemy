#!/usr/bin/env python3
"""Registered original village exterior built from selected Garoh art."""
import argparse,json,random
from pathlib import Path
from types import SimpleNamespace
from collections import deque
from PIL import Image, ImageFilter
from tla_moonlight import load,night_palette,metatile,first_frames,Composite, PIN
import mapfab
import viewer

W,H=36,32
# Graphics coordinates (screen cells) are distinct from ground coordinates.
# Map Factory terrace convention: 8 pixels per height unit; a height of six
# raises the artwork by three metatiles, while collision stays at ground z.
HEIGHT=6
EDGE=16
STAIRS=(8,24)  # Kalay 4x3 prefab; the inner two columns are walkable.
BUILDINGS=[('keeper_home',(12,18,5,6),(11,1)),('inn',(19,19,7,6),(25,3)),
           ('western_home',(7,19,6,6),(3,20)),('eastern_home',(7,7,5,6),(27,20)),
           ('meeting_house',(11,10,8,6),(2,1))]
DOORS={'keeper_home':(13,10),'inn':(27,12),'western_home':(6,26),'eastern_home':(28,26),'meeting_house':(5,10)}
DOOR_IDS={name: i for i,name in enumerate(('keeper_home','inn','western_home','eastern_home','meeting_house'),2)}
POND=(15,20,5,5)
NPCS=[(10,12),(23,11),(13,19),(21,25),(22,13),(7,28),(27,19),(22,28)]
ENTRY=(18,31)
# Lower-bank stone doorway at the western side of the waterfall.
FACILITY_DOORS={(12,16),(13,16)}
FACILITY_RETURN=(13,17)
FACILITY_EXIT=7
VIEWPOINTS={(17,25),(14,22),(20,22),(14,19)}
# Source Goma waterfall, from the Map Factory goma prefab library.
# The cascade descends from the terrace to the northern lip of the pond.
WATERFALL=(5,2,6,7,14,13)
# Fit the source lip, falling water, spray and outflow to the original height.
WATERFALL_ROWS=(12,13,14,15,16,16,16)
# Upper spring is a real water body at terrace height, not a cliff decal.
SPRING=(14,10,6,3)

def ground_y(y):
    return y+HEIGHT//2 if y<EDGE-HEIGHT//2+1 else y


def nocturnal_terrain(palette):
    """Use a limited moonlit ramp; preserve green foliage hue without
    expanding the composite's palette beyond the native bank budget."""
    result=[]
    for r,g,b in palette:
        lum=(2*(r//8)+4*(g//8)+b//8)*1024//96
        # All other colors retain the original donor's established night ramp.
        scales=(5,7,9) if g>r and g>b+40 else (5,6,12)
        result.append(tuple(min(31,lum*t//1024)*8 for t in scales))
    return result


def interior_palette(out):
    """Nythera's fixed indoor palette; keep stock Set52 pixels and indices.

    Stone is cool, timber warm and textiles subdued. Candle cores retain
    contrast; neither other Set52 maps nor the sprite/UI palettes change.
    """
    im = Image.open(mapfab.ROOT/'games/tbs/src/graphics/tileset/set_52/palette.png')
    base = im.getpalette(); result = base[:]
    def q(v): return max(0,min(248,int(round(v/8))*8))
    for i in range(224):
        r,g,b = base[3*i:3*i+3]; bank,index = divmod(i,16)
        if index == 0 or not (r or g or b): continue
        lum = .25*r+.55*g+.20*b
        if bank in (1,8,11) and b>=r and b>=g-16:
            rgb = (.63*r+8,.68*g+8,.76*b+12)
        elif bank in (5,9,10):
            rgb = (.67*r+.11*lum,.58*g+.13*lum,.67*b+.15*lum)
        elif r>g+12 and g>b+8:
            rgb = (.79*r,.72*g,.66*b+12)
        else:
            rgb = (.73*r+.05*lum,.69*g+.04*lum,.75*b+.08*lum)
        if r>=232 and g>=216 and (r>=b or g>=b) and bank not in (5,9,10):
            rgb = (r*.95,g*.87,max(b*.75,104))
        result[3*i:3*i+3] = [q(v) for v in rgb]
    im.putpalette(result)
    im.save(out)


def add_local_mist(comp, cells, out):
    """Use native BG1 alpha blending, not opaque ordered dithering.

    Move the solid village foreground to BG2, and swap the reflection
    and water planes within the pond so the original draw order survives.
    The remaining pond foreground shares the alpha plane; its appearance
    requires native review. No ground shape or trigger is changed.
    """
    donor = load(220)
    li = 2
    period = (donor['layers'][li][6] + 1) * 8
    texture = Image.new('L', (period, period))
    for y in range(period // 16):
        for x in range(period // 16):
            for k, e in enumerate(metatile(donor, li, x, y)):
                pix = viewer.tile_pixels(donor['art'], donor['header'][7+li]*512+(e&1023),e)
                for j in range(8):
                    for i in range(8):
                        p = pix[j*8+i]
                        r,g,b = donor['palette'][(e>>12)*16+p]
                        texture.putpixel((x*16+k%2*8+i,y*16+k//2*8+j),(2*r+4*g+b)//7 if p else 0)
    # Smooth the actual donor luminance rather than generating a dot mask.
    sample = texture.resize((64,64), Image.Resampling.BOX).filter(ImageFilter.GaussianBlur(2.5))
    bank = next((i for i,row in reversed(list(enumerate(comp.rows))) if sum(c is None for c in row[1:])>=3),None)
    if bank is None: raise ValueError('Nythera fog needs three free palette entries')
    slots = [i for i,c in enumerate(comp.rows[bank]) if i and c is None][:3]
    for i,c in zip(slots,[(56,64,80),(88,96,112),(120,128,144)]):comp.rows[bank][i]=c
    lo,hi=sample.getextrema()
    frames=[]
    for shift in (0,4,8,4):
        pixels=[]
        for y in range(64):
            for x in range(64):
                cloud=(sample.getpixel(((x+shift)%64,y))-lo)/max(1,hi-lo)
                pixels.append(slots[min(2,int(cloud*3))])
        frames.append([tuple(pixels[(ty*8+j)*64+tx*8+i] for j in range(8) for i in range(8)) for ty in range(8) for tx in range(8)])
    script=(out/'tileset_anims.tsv').read_text(); channels=[int(l.split('\t')[1],0) for l in script.splitlines() if l.startswith('channel\t')]
    chan=max(channels,default=-1)+1; dest=len(comp.tiles); start=len(comp.d_tiles)
    count=64
    if chan>=16 or dest+count>1024 or start+count*len(frames)>512:raise ValueError('Nythera fog exceeds native animation capacity')
    comp.tiles.extend(frames[0]); comp.d_tiles.extend(t for frame in frames for t in frame)
    comp.sources.add("tla/map_220")
    comp.write(out)
    lines=[f'channel\t0x{chan:x}']+[f'frame\t0x{1536+start+count*f:x}\t{count}\t0x{dest:x}\t12' for f in range(len(frames))]+['jump\t0','end']
    (out/'tileset_anims.tsv').write_text(script.removesuffix('end\n')+'\n'.join(lines)+'\n')
    sites=[]; dense=[]
    px,py,pw,ph=POND
    for y in range(H):
        for x in range(W):
            if px<=x<px+pw and py<=y<py+ph:
                # Reflection below the water, with the original upper art
                # preserved on BG1. Do not overwrite any pond animation.
                cells[0][y][x],cells[1][y][x]=cells[1][y][x],cells[0][y][x]
                continue
            assert not any(cells[1][y][x]), (x,y)
            cells[1][y][x]=cells[2][y][x]
            # Contiguous alpha-blended cloud field, aligned to the world.
            a=dest+(y%4)*16+(x%4)*2
            cells[2][y][x]=tuple((bank<<12)|i for i in (a,a+1,a+8,a+9))
            sites.append((x,y))
            if x<5 or x>=31 or y<4 or y>=29:dense.append((x,y))
    return dict(donor='tla/map_220',sites=sites,dense_sites=dense,frames=len(frames),channel=chan,
                destination_tiles=list(range(dest,dest+count)),ram_tiles=list(range(start,start+count*len(frames))),
                mode='native BG1 alpha blend, contiguous cloud texture; no dithering')



def build(out):
    rng=random.Random(459)
    village,pond=load(54),load(55)
    # The village donor shares its graphics palette with the path. Do not
    # preserve the path's moon shades on ordinary village art.
    vpal=night_palette(village['palette'])
    # Garoh's path-transition bank duplicates the grassy RGB values. Recolor
    # all exact copies together so the donor's organic path edges blend.
    grass_rgb={tuple(village['palette'][i]) for i in (8,9,10,11,79)}
    earth_rgb={tuple(village['palette'][i]) for i in (65,66,67,68,69,76)}
    for i,rgb in enumerate(village['palette']):
        if tuple(rgb) in grass_rgb:
            vpal[i]=nocturnal_terrain([rgb])[0]
        elif tuple(rgb) in earth_rgb:
            r,g,b=rgb; lum=(2*(r//8)+4*(g//8)+b//8)*1024//96
            vpal[i]=tuple(min(31,lum*t//1024)*8 for t in (6,6,9))
    # Preserve the distinction between thatch, timber and stone at night.
    # The donor's two house banks share the same seven roof/wall shades.
    for bank in (2,9):
        for k,rgb in enumerate(((112,104,104),(96,88,96),(80,72,88),(72,56,72),(56,48,64),(48,40,56),(32,32,48)),1):
            vpal[bank*16+k]=rgb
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
                (9,17,12,17),(23,17,25,17),(5,7,5,10),(5,10,14,10),(9,10,9,13),(13,7,13,10),(21,10,28,10),(25,9,25,13),
                (13,7,14,7),(22,8,25,8),(22,8,22,10),(27,9,27,10),(12,19,23,19),(14,25,20,25)]:lane(*seg)
    # Map Factory composite: harvest complete Garoh ground metatiles whose
    # pixels are only the native grass/path colors. Match their quadrant
    # coverage to the local path mask, so paths use native irregular edges
    # instead of an abrupt rectangular grass/dirt boundary.
    ground_candidates=[]; known=set()
    for sy in range(2,30):
        for sx in range(2,30):
            words=metatile(village,0,sx,sy)
            if words in known: continue
            known.add(words)
            if any(not e or (e>>12) not in (0,4) for e in words): continue
            coverage=[]
            for e in words:
                pix=viewer.tile_pixels(village['art'],village['header'][7]*512+(e&1023),e)
                rgb=[tuple(village['palette'][(e>>12)*16+i]) for i in pix]
                if any(c not in grass_rgb|earth_rgb for c in rgb):break
                coverage.append(sum(c in earth_rgb for c in rgb)/64.0)
            if len(coverage)==4:ground_candidates.append((tuple(coverage),words))
    assert len(ground_candidates)>20, len(ground_candidates)
    for y in range(H):
        for x in range(W):
            center=(x,y) in path_cells
            coverage=[]
            for dx,dy in ((-1,-1),(1,-1),(-1,1),(1,1)):
                h=(x+dx,y) in path_cells; v_=(x,y+dy) in path_cells
                diagonal=(x+dx,y+dy) in path_cells
                if center: coverage.append(1.0 if h and v_ else .73 if h or v_ else .35)
                else: coverage.append(.30 if h and v_ else .09 if h or v_ or diagonal else 0.0)
            scores=[sum((a-b)**2 for a,b in zip(coverage,cov)) for cov,_ in ground_candidates]
            best=min(scores); choices=[row for (_,row),score in zip(ground_candidates,scores) if score<=best+.015]
            cells[0][y][x]=tuple(comp.translate(v,0,rng.choice(choices)))
    for name,(sx,sy,w,h),(dx,dy) in BUILDINGS:
        for yy in range(h):
            for xx in range(w):
                x,y=dx+xx,dy+yy
                # The inn's top-left donor row belongs to the neighboring well,
                # not the roof. Do not copy isolated foreign objects.
                if name=='inn' and ((yy==0 and xx<3) or (yy==1 and xx<2)):continue
                # The shared Garoh yard at donor x=12 contains two standalone
                # timber props. Neither belongs to the circular house shell.
                # Preserve the destination terrain instead of duplicating them
                # as disembodied doors beside both homes.
                if name in ('keeper_home','western_home') and sx+xx==12 and sy+yy in (21,22):continue
                old=cells[0][y][x]
                stamp(v,sx+xx,sy+yy,x,y)
                if name!='meeting_house' and not any(cells[2][y][x]): cells[0][y][x]=old
                blocked.add((x,ground_y(y)))
    # The meeting house is cut into a massif, not a freestanding rock arch.
    # Connect its original Garoh wall to the map's north and western edges.
    # The face is a two-dimensional rock mass with a sloping eastern end;
    # all of it is solid ground collision, not an unexplained walkable roof.
    massif_rows=(range(0,11),range(0,11),range(0,5),range(0,4),range(0,3),range(0,2),range(0,1))
    massif=set()
    for y,span in enumerate(massif_rows):
        for x in span:
            # Native Garoh interior wall and corner cells; no doorway copied.
            sx=13+(x+y)%4; sy=11+(y%2)
            if x==max(span):
                sx,sy=(18,11) if y==0 else (18,12)
            stamp(v,sx,sy,x,y)
            massif.add((x,y));blocked.add((x,ground_y(y)))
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
    # Goma's actual animated waterfall: import its cliff and water crop
    # into the village's static ground/foreground, not the reflection plane.
    # The donor's darker RGB555 palette is local; Garoh's moon is untouched.
    falls=mapfab.Source.get('map_020'); fpal=[]
    for r,g,b in falls.d['palette']:
        lum=(2*(r//8)+4*(g//8)+b//8)//7
        # One authored 8-shade waterfall ramp, before palette packing.
        shade=(lum*7+15)//31
        if b>r+24 and b>g-40:
            fpal.append((shade*8,shade*24,min(248,shade*32)))
        elif g>r+20 and g>b+30:
            fpal.append(nocturnal_terrain([(r,g,b)])[0])
        else:
            fpal.append(((shade*12)&~7,(shade*12)&~7,shade*24))
    fs=SimpleNamespace(ref='moonlight_waterfall',dir='tbs/map_020',d=dict(falls.d,palette=fpal))
    sx,sy,fw,fh,dx,dy=WATERFALL
    waterfall_cells={(dx+xx,dy+yy) for yy in range(fh) for xx in range(fw)}
    for yy in range(fh):
        for xx in range(fw):
            x,y=dx+xx,dy+yy
            source_y=WATERFALL_ROWS[yy]
            source_x=sx+xx
            ground=tuple(comp.translate(fs,0,tuple(falls.d['mt'][falls.cell(0,source_x,source_y)[0]&4095])))
            upper=blank
            for li in (2,1):
                row=tuple(comp.translate(fs,li,tuple(falls.d['mt'][falls.cell(li,source_x,source_y)[0]&4095])))
                upper=tuple(a or b for a,b in zip(row,upper))
            cells[0][y][x]=ground;cells[2][y][x]=upper
    # Upper spring: use Goma's real water/lip tiles, with a stone bank
    # across the head of the basin. Match the exact waterfall channel width.
    # Cap the north half of the source with the adjacent cliff's stone,
    # not a black void or unrelated pond reflection.
    ux,uy,uw,uh=SPRING
    def fall_row(x,y,li):
        return tuple(comp.translate(fs,li,tuple(falls.d['mt'][falls.cell(li,x,y)[0]&4095])))
    for yy in range(uh):
        for xx in range(uw):
            x,y=ux+xx,uy+yy
            waterfall_cells.add((x,y));blocked.add((x,ground_y(y)))
            donor_x=5+xx
            donor_y=11
            ground=fall_row(donor_x,donor_y,0)
            upper=tuple(a or b for a,b in zip(fall_row(donor_x,donor_y,1),fall_row(donor_x,donor_y,2)))
            if yy==0 and xx not in (2,3):
                # The north bank is a complete horizontal half-metatile
                # of the waterfall's own rock texture, feeding the spring.
                rock=fall_row(5 if xx<3 else 10,3,0)
                ground=rock[:2]+ground[2:]; upper=(0,0)+upper[2:]
            cells[0][y][x]=ground;cells[2][y][x]=upper
    # Complete Garoh ridge isolates the headwater from the homes.
    for yy in range(3):
        for xx in range(8):
            stamp(v,18+xx,4+yy,14+xx,7+yy);blocked.add((14+xx,ground_y(7+yy)))
    # Water emerges from the rock face through a two-cell spring mouth.
    for x in (ux+2,ux+3):
        y=uy-1
        cells[0][y][x]=fall_row(5+x-ux,11,0)
        cells[2][y][x]=tuple(a or b for a,b in zip(fall_row(5+x-ux,11,1),fall_row(5+x-ux,11,2)))
        waterfall_cells.add((x,y));blocked.add((x,ground_y(y)))
    # Open a narrow channel in the northern rock lip of the Garoh pond.
    # The reflected moon remains on its independent BG2 layer, untouched.
    for x in range(15,19):
        source_x=x-9
        for li in (0,2):
            donor_li=0 if li==0 else 1
            row=tuple(comp.translate(fs,donor_li,tuple(falls.d['mt'][falls.cell(donor_li,source_x,16)[0]&4095])))
            cells[li][20][x]=row
    # All cascade art is off-limits; the western bank still permits viewing.
    blocked.update((x,y) for x in range(15,20) for y in range(15,20))
    # Reserve the complete physical ground below the face. The two stairs
    # are the only crossings, and the side walls remain solid.
    # Whole boulder crops instead of disconnected donor cliff fragments.
    for sx,sy,w,h,dx,dy in [(20,7,5,4,30,17)]:
        for yy in range(h):
            for xx in range(w):stamp(v,sx+xx,sy+yy,dx+xx,dy+yy);blocked.add((dx+xx,ground_y(dy+yy)))
    # Import the complete two-cell Garoh doorway from the meeting-house
    # crop into the retaining face beside the falls. The aperture has
    # lower-bank height; the upper terrace cannot enter across the drop.
    for yy in range(2):
        for xx in range(2):
            x,y=12+xx,15+yy
            for li in (0,2): cells[li][y][x]=cells[li][4+yy][5+xx]
            cells[1][y][x]=blank
    for x,y in FACILITY_DOORS:
        blocked.discard((x,y)); shapes[x,y]=(0,0,0,0)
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
                (8,28),(24,27),(3,29),(31,29),(11,5),(21,3),(30,2),(16,0),(18,2),(21,0),(25,1),(0,0),(0,13),(31,16)]
    targets=set(DOORS.values())|set(NPCS)|VIEWPOINTS|FACILITY_DOORS|{FACILITY_RETURN,ENTRY}|{(x,y) for sx in STAIRS for x in (sx+1,sx+2) for y in range(13,19)}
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
    # Bilibin's harvested flower-meadow texture, used as garden beds near
    # the houses and along the square. No donor triggers or collision imported.
    garden_sites=[(2,8),(27,1),(24,15),(2,23),(24,28),(8,29),(30,24),(16,2),(4,11),(20,21),(11,27),(25,18),(7,18),(22,7)]
    for dx,dy in garden_sites:
        for yy in range(2):
            for xx in range(4):
                x,y=dx+xx,dy+yy
                if not(0<x<W-1 and 0<=y<H-1):continue
                if (x,ground_y(y)) in blocked|targets or (x,y) in path_cells|waterfall_cells:continue
                if EDGE-HEIGHT//2+1<=y<=EDGE or (px<=x<px+pw and py<=y<py+ph):continue
                if any(cells[2][y][x]):continue
                row=tuple(tbs.d['mt'][tbs.cell(0,0,30)[0]&4095])
                cells[0][y][x]=tuple(comp.translate(ts,0,row))
    # Check every reserved approach, NPC stand and pond viewing edge.
    targets=set(DOORS.values())|set(NPCS)|VIEWPOINTS|FACILITY_DOORS|{FACILITY_RETURN}
    assert not (blocked & targets), blocked & targets
    walk={(x,y) for x in range(W) for y in range(H)}-blocked-set(NPCS)
    seen={ENTRY}; queue=deque(seen)
    while queue:
        x,y=queue.popleft()
        for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if q in walk and q not in seen:seen.add(q);queue.append(q)
    assert set(DOORS.values())|VIEWPOINTS|FACILITY_DOORS|{FACILITY_RETURN} <= seen
    assert all(any((x+dx,y+dy) in seen for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))) for x,y in NPCS)
    comp.finalize(); out.mkdir(parents=True,exist_ok=True);comp.write(out)
    mist=add_local_mist(comp,cells,out)
    data=dict(mist=mist,size=[W,H],buildings={name:[*dest,src[2],src[3]] for name,src,dest in BUILDINGS},meeting_massif=sorted(massif),spring_ridge=[14,7,8,3],spring_mouth=[[ux+2,uy-1],[ux+3,uy-1]],source_commit=PIN,source_maps=['tla/map_054','tla/map_055','tbs/map_031','tbs/map_093','tbs/map_020','tla/map_220'],waterfall=list(WATERFALL),spring=list(SPRING),layers=['BG3','BG2','BG1'],priority=[3,2,1],
        metatile_words=[[[[comp.final_word(e) for e in cell] for cell in row] for row in layer] for layer in cells],
        blocked=sorted(blocked),height=HEIGHT,terrace_edge=EDGE,stairs=STAIRS,ground_shapes=[[list(shapes[x,y]) for x in range(W)] for y in range(H)],entry=ENTRY,door_approaches=DOORS,npc_stands=NPCS,reachable_cells=len(seen),report=comp.report(),registered=True)
    data["report"]["animated_tiles"] += len(mist["destination_tiles"])
    write_native_tables(data,out)
    (out/'village.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    pal=[c for row in comp._filled() for c in row]; im=Image.new('RGBA',(W*16,H*16),(0,0,0,255))
    for li in (0,1,2):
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
        if li==2: overlay.putalpha(overlay.getchannel("A").point(lambda a:a*4//16))
        im.alpha_composite(overlay)
    # Preview the actual imported cloak, not a drawn stand-in. These are
    # registered actor positions; preview is artwork, not emulator evidence.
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
                layer.append((lookup[k] | (0x8000 if li==0 else 0), (255 if (x,y) in blocked else (1 if (x,y)==ENTRY else FACILITY_EXIT if (x,y) in FACILITY_DOORS else next((DOOR_IDS[n] for n,cell in DOORS.items() if cell==(x,y)),0))) if li==0 else 0,shape_lookup[sh]))
        layers.append(layer)
    model=SimpleNamespace(W=W,H=H,layers=layers)
    (out/'map.txt').write_text(mapfab.grid_text(model,(0,255,0)))
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',table,True))
    (out/'shapes.tsv').write_text(mapfab.table_text('shape:u8\theight0:u8\theight1:u8\theight2:u8',shape_table,False))
    (out/'blend.tsv').write_text('control\t0x3f42\nlevel\t0xc04\t65535\njump\t0\nend\n')
    spec=dict(id='moonlightvillage',label='MoonlightVillage',size=[W,H],composite=True)
    primary=SimpleNamespace(dir='Garoh art composite',d={'header':[0,0,2*W,2*H,3,2,1,1,1,1,0,0],
        'layers':[[0,0,16,16,0,0,255,255]]*3})
    (out/'map.s').write_text(mapfab.map_asm(spec,primary,{'ANIMATION':'tileset_anims.tsv','BLEND':'blend.tsv'}))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True);a=parser.parse_args();d=build(a.out);print(d['report'],d['reachable_cells'])
