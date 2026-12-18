#!/usr/bin/env python3
"""Nythera exterior of December 9, 2026. SUPERSEDED as the map's generator by nythera_blockout.py (December 15); kept for its night
palettes and as the record of that layout. Do not run it into games/."""
import argparse,json,os,random
from pathlib import Path
from types import SimpleNamespace
from collections import deque
from PIL import Image, ImageFilter
from tla_moonlight import load,night_palette,metatile,first_frames,Composite, PIN
import mapfab
import viewer

W,H=36,32
# Nythera exterior, approved layout (December 9, 2026; Claude). An enclosed moonlit hollow: two irregular
# terraces of authentic Garoh 054 cliff (2-metatile faces, so the terraces stand 32 pixels high), a waterfall
# that drops into its own basin and vanishes under boulders, and the Moon Pool in Garoh 055's full rock rim.
# Screen cells are what the render shows; raised ground lies HEIGHT//2 rows further south in ground cells.
HEIGHT=4
SH=HEIGHT//2
# Lip picture row (screen) of each terrace column; the face shows on the two rows below it. Segments step,
# so the cliff is never one straight band. Columns absent here are lower ground (or the waterfall gap).
LIP={**{x:11 for x in range(0,5)},**{x:12 for x in range(5,10)},**{x:10 for x in range(10,15)},
     **{x:9 for x in range(21,25)},**{x:11 for x in range(25,31)},**{x:13 for x in range(31,36)}}
NORTH_FACE=0          # the hollow's north wall: face rows 0-1 above both terraces
STAIRS=(7,28)         # first tread column of each two-column stair (west and east, different depths)
# (name, Garoh 054 source rect, screen destination). Door approach = (dest x + DOOR_DX, dest y + h) in screen.
BUILDINGS=[('keeper_home',(12,18,6,6),(9,2)),('inn',(19,19,8,6),(25,2)),
           ('western_home',(8,19,5,6),(3,19)),('eastern_home',(7,8,5,5),(28,19)),
           ('meeting_house',(11,10,8,6),(1,2))]
DOOR_DX={'keeper_home':2,'inn':2,'western_home':2,'eastern_home':1,'meeting_house':3}
POND=(14,11,7,6)      # Garoh 055 pond with its whole rock rim (screen = ground: lower level)
POND_SRC=(8,7)
WATERFALL=(5,2,6,7,15,1)   # Goma map_020 crop: source x, y, w, h -> destination x, y (screen)
WATERFALL_ROWS=(12,13,14,15,16,16,16)
FACILITY_CAVE=13      # Garoh cave mouth in the NW face beside the pool
ENTRY=(18,31)
FACILITY_EXIT=7


def screen_to_ground(x, y):
    """Ground row of the cell pictured at screen (x, y)."""
    return y + SH if x in LIP and y <= LIP[x] else y


def ground_of_door(name):
    _, (sx, sy, w, h), (dx, dy) = next(b for b in BUILDINGS if b[0] == name)
    x, y = dx + DOOR_DX[name], dy + h
    return (x, screen_to_ground(x, y))


DOORS = {name: ground_of_door(name) for name, _, _ in BUILDINGS}
DOOR_IDS = {name: i for i, name in enumerate(('keeper_home', 'inn', 'western_home', 'eastern_home', 'meeting_house'), 2)}
FACILITY_DOORS = {(FACILITY_CAVE, LIP[FACILITY_CAVE] + SH)}
FACILITY_RETURN = (FACILITY_CAVE, LIP[FACILITY_CAVE] + SH + 1)
# Residents, in ground cells, each where her own line belongs (ids 8-15 in order).
NPCS = [(9, 16),    # 8  "Mind the steps": foot of the west stair
        (22, 6),    # 9  "the water beneath us": NE terrace above the falls
        (14, 11),   # 10 "the moon below": NW terrace lookout over the pool
        (13, 16),   # 11 "the stones are slick": west bank
        (6, 10),    # 12 "the meeting house is open": at its door
        (21, 28),   # 13 "you brought the daylight": first to meet a visitor
        (21, 14),   # 14 "the water is colder": east bank
        (13, 28)]   # 15 "do not touch the flowers": by the flower bed
VIEWPOINTS = {(13, 14), (21, 13), (17, 17)}
# Jezera's first visit, staged mid-screen (northroad.c): Isaac walks up the path to (296,408); she waits at (296,344),
# lunges to (296,398), retreats to (232,344) and (232,312). Her return stand is (168,440).
JEZERA_CELLS = {(18, y) for y in range(21, 31)} | {(x, 21) for x in range(14, 19)} | {(14, y) for y in range(19, 22)} | {(10, 27)}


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
    vpal=night_palette(village['palette'])
    grass_rgb={tuple(village['palette'][i]) for i in (8,9,10,11,79)}
    earth_rgb={tuple(village['palette'][i]) for i in (65,66,67,68,69,76)}
    for i,rgb in enumerate(village['palette']):
        if tuple(rgb) in grass_rgb:
            vpal[i]=nocturnal_terrain([rgb])[0]
        elif tuple(rgb) in earth_rgb:
            r,g,b=rgb; lum=(2*(r//8)+4*(g//8)+b//8)*1024//96
            vpal[i]=tuple(min(31,lum*t//1024)*8 for t in (6,6,9))
    for bank in (2,9):
        for k,rgb in enumerate(((112,104,104),(96,88,96),(80,72,88),(72,56,72),(56,48,64),(48,40,56),(32,32,48)),1):
            vpal[bank*16+k]=rgb
    vpal[30]=(216,200,160)
    for i in range(97,106):
        r,g,b=village['palette'][i]; lum=(2*(r//8)+4*(g//8)+b//8)*1024//96
        vpal[i]=tuple(min(31,lum*t//1024)*8 for t in (5,6,12))
    srcs=[]; comp=Composite()
    for tag,d,pal in [('village',village,vpal),('pond',pond,night_palette(pond['palette']))]:
        src=SimpleNamespace(ref='moonlight_'+tag,dir='tla/map_'+('054' if tag=='village' else '055'),d=dict(d,palette=pal)); srcs.append(src)
    comp._frames={s.ref:first_frames(s.d) for s in srcs}
    blank=(0,0,0,0); cells=[[[blank for x in range(W)] for y in range(H)] for l in range(3)]
    v,p=srcs

    def upper(x,g):          # ground cell on a terrace
        return x in LIP and g<=LIP[x]+SH
    shapes={(x,g):(0,HEIGHT if upper(x,g) else 0,0,0) for g in range(H) for x in range(W)}
    blocked={(x,g) for g in range(H) for x in range(W) if x in (0,W-1) or (g==H-1 and x!=ENTRY[0])}
    for x in LIP:
        blocked.update((x,g) for g in range(NORTH_FACE+2+SH))       # behind the hollow's north wall
        blocked.add((x,LIP[x]+SH))                                    # retaining edge
        for nx in (x-1,x+1):                                          # side drop where the neighbour's edge is shallower
            if nx in LIP and LIP[nx]<LIP[x]:
                blocked.update((x,g) for g in range(LIP[nx]+SH+1,LIP[x]+SH+1))

    def stamp(src,sx,sy,x,y,is_pond=False):
        layers=[tuple(comp.translate(src,l,metatile(src.d,l,sx,sy))) for l in range(3)]
        if is_pond:
            # Garoh draws the reflection (its layer 1) BEHIND the water (layer 0). This map's planes are BG3 (priority 3,
            # back), BG2 (2), BG1 (1): so the reflection goes on BG3 and the water on BG2, or the opaque night sky of the
            # reflection covers the water as a black box (the defect in the author's December 9 screenshot).
            cells[0][y][x]=layers[1]; cells[1][y][x]=layers[0]; cells[2][y][x]=layers[2]
        else:
            # Garoh's third plane carries overhangs (cave arches, eaves); merge it in front, keeping BG2 for the moon.
            cells[0][y][x]=layers[0]; cells[1][y][x]=blank; cells[2][y][x]=tuple(a or b for a,b in zip(layers[2],layers[1]))

    # Worn paths (screen cells), autotiled from Garoh's own grass/earth ground so edges are organic.
    path_cells=set()
    def lane(x0,y0,x1,y1,w=2):
        for y in range(min(y0,y1),max(y0,y1)+1):
            for x in range(min(x0,x1),max(x0,x1)+1):
                for dy in range(w if y0==y1 else 1):
                    for dx in range(w if x0==x1 else 1):path_cells.add((x+dx,y+dy))
    for seg in [(18,28,18,31),(17,25,17,28),(16,19,16,25),(13,17,22,17),(12,13,12,17),
                (7,16,7,17),(7,16,11,16),(28,15,28,19),(22,17,22,19),(22,19,28,19),
                (7,8,7,12),(4,8,11,8),(27,8,27,11)]:lane(*seg)
    for seg in [(10,18,10,25),(5,25,10,25),(24,20,24,24),(24,24,29,24)]:lane(*seg)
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
    # Soft earth patches like Garoh's own mottled ground, so open lawn is never one flat colour.
    mottle=set(); mr=random.Random(55)
    for _ in range(40):
        cx,cy=mr.randrange(2,W-2),mr.randrange(3,H-2)
        for dy in range(-1,2):
            for dx in range(-2,3):
                if abs(dx)+abs(dy)<=2 and mr.random()<.7: mottle.add((cx+dx,cy+dy))
    earthy=path_cells|mottle
    for y in range(H):
        for x in range(W):
            center=(x,y) in earthy
            coverage=[]
            for dx,dy in ((-1,-1),(1,-1),(-1,1),(1,1)):
                h=(x+dx,y) in earthy; v_=(x,y+dy) in earthy
                diagonal=(x+dx,y+dy) in earthy
                if center and (x,y) not in path_cells: coverage.append(.12)          # mottle: a light speckle of earth
                elif center: coverage.append(1.0 if h and v_ else .73 if h or v_ else .35)
                else: coverage.append(.30 if h and v_ else .09 if h or v_ or diagonal else 0.0)
            scores=[sum((a-b)**2 for a,b in zip(coverage,cov)) for cov,_ in ground_candidates]
            best=min(scores); choices=[row for (_,row),score in zip(ground_candidates,scores) if score<=best+.015]
            cells[0][y][x]=tuple(comp.translate(v,0,rng.choice(choices)))

    # Garoh cliff: lip (row 10), face top (row 11) and foot (row 12) of the x 13-17 run; end caps at x 12 and 18.
    lip=lambda x:(13+x%5,10); top=lambda x:(13+x%5,11); foot=lambda x:(13+x%5,12)
    stair_cols={c for sx in STAIRS for c in (sx,sx+1)}
    def face(x,y,left,right):
        stamp(v,*((12,11) if left else (18,11) if right else top(x)),x,y)
        stamp(v,*((12,12) if left else (18,12) if right else foot(x)),x,y+1)
    for x in LIP:                                                       # the hollow's north wall
        face(x,NORTH_FACE,False,False)
    for x in range(WATERFALL[4],WATERFALL[4]+WATERFALL[2]):
        face(x,NORTH_FACE,False,False)
    for x in sorted(LIP):
        y=LIP[x]
        stamp(v,*lip(x),x,y)
        if x in stair_cols: continue
        left=(x-1 not in LIP) or LIP[x-1]!=y or (x-1 in stair_cols)
        right=(x+1 not in LIP) or LIP[x+1]!=y or (x+1 in stair_cols)
        face(x,y+1,left and not right,right and not left)
    # Stairs: Kalay's two tread columns, all three rows, the foot jutting onto the lower ground; ramp 4 -> 0 over 3 rows.
    kalay=mapfab.Source.get('map_093')
    kpal=[]
    for r,g,b in kalay.d['palette']:
        lum=(2*(r//8)+4*(g//8)+b//8)*1024//96
        kpal.append(tuple(min(31,lum*t//1024)*8 for t in (5,6,12)))
    ks=SimpleNamespace(ref='moonlight_terrace',dir='tbs/map_093',d=dict(kalay.d,palette=kpal))
    harbor=mapfab.Library('harbor',mixed=True)
    ssx,ssy,_,_=harbor.prefabs['stairs']['rect']
    for sx in STAIRS:
        ey=LIP[sx]+SH
        for c in (0,1):
            x=sx+c
            for k,row in enumerate((0,1,2)):   # the whole flight; its foot juts one row onto the lower ground
                for li in (0,1,2):
                    srcrow=tuple(kalay.d['mt'][kalay.cell(li,ssx+1+c,ssy+row)[0]&4095])
                    t_=tuple(comp.translate(ks,li,srcrow))
                    if li==0: cells[0][LIP[sx]+1+k][x]=t_
                    else: cells[2][LIP[sx]+1+k][x]=tuple(a or b for a,b in zip(t_,cells[2][LIP[sx]+1+k][x]))
            for k,(hi,lo) in enumerate(((4,3),(3,1),(1,0))):
                blocked.discard((x,ey-1+k)); shapes[x,ey-1+k]=(2,hi,lo,0)
    # Facility: a Garoh cave mouth cut into the NW face beside the pool (lower-bank height).
    fx=FACILITY_CAVE; fy=LIP[fx]+1
    stamp(v,10,14,fx,fy); stamp(v,10,15,fx,fy+1)
    for c in FACILITY_DOORS:
        blocked.discard(c); shapes[c]=(0,0,0,0)
    # Buildings: complete Garoh crops with their own foundations (no ground restored over them).
    for name,(sx,sy,w,h),(dx,dy) in BUILDINGS:
        for yy in range(h):
            for xx in range(w):
                x,y=dx+xx,dy+yy
                if name=='inn' and ((yy==0 and xx<3) or (yy==1 and xx<2)):continue
                if name in ('keeper_home','western_home') and sx+xx==12 and sy+yy in (21,22):continue
                stamp(v,sx+xx,sy+yy,x,y)
                if (sx+xx,sy+yy)==(10,21):        # Garoh's shop sign on this hut: keep the wall, drop the sign
                    cells[2][y][x]=tuple(comp.translate(v,1,metatile(v.d,1,sx+xx,sy+yy)))
                blocked.add((x,screen_to_ground(x,y)))
    # Moon Pool: Garoh 055's whole pond and rock rim; BG2 holds only the pond water, in front of its reflection.
    px,py,pw,ph=POND
    for yy in range(ph):
        for xx in range(pw):
            x,y=px+xx,py+yy
            stamp(p,POND_SRC[0]+xx,POND_SRC[1]+yy,x,y,True)
            if not upper(x,y): blocked.add((x,y))     # pond art over a cliff face has no ground of its own
    # Waterfall: Goma's animated falls from the north wall into its own basin; boulders swallow the outflow,
    # so the falling water never meets the still pool ("the water beneath us").
    falls=mapfab.Source.get('map_020'); fpal=[]
    for r,g,b in falls.d['palette']:
        lum=(2*(r//8)+4*(g//8)+b//8)//7
        shade=(lum*7+15)//31
        if b>r+24 and b>g-40: fpal.append((shade*8,shade*24,min(248,shade*32)))
        elif g>r+20 and g>b+30: fpal.append(nocturnal_terrain([(r,g,b)])[0])
        else: fpal.append(((shade*12)&~7,(shade*12)&~7,shade*24))
    fs=SimpleNamespace(ref='moonlight_waterfall',dir='tbs/map_020',d=dict(falls.d,palette=fpal))
    sx,sy,fw,fh,dx,dy=WATERFALL
    waterfall_cells=set()
    for yy in range(fh):
        for xx in range(fw):
            x,y=dx+xx,dy+yy
            sy_=WATERFALL_ROWS[yy]
            ground=tuple(comp.translate(fs,0,tuple(falls.d['mt'][falls.cell(0,sx+xx,sy_)[0]&4095])))
            up=blank
            for li in (2,1):
                row=tuple(comp.translate(fs,li,tuple(falls.d['mt'][falls.cell(li,sx+xx,sy_)[0]&4095])))
                up=tuple(a or b for a,b in zip(row,up))
            cells[0][y][x]=ground;cells[2][y][x]=up;waterfall_cells.add((x,y))
    blocked.update((x,y) for x in range(dx,dx+fw) for y in range(0,py))
    # Boulders between basin and pool: Garoh 054's 2x2 rock group, whole cells (its own Garoh ground).
    for bx,by in [(15,dy+fh),(17,dy+fh),(19,dy+fh)]:
        for yy in range(2):
            for xx in range(2):
                x,y=bx+xx,by+yy
                if x<dx+fw and y<py: stamp(v,3+xx,12+yy,x,y)
    # Weathered stones (Kalay's gravestone prefab, stones only): the memorial by the meeting house and the shrine
    # where the burgundy visitor waits on later visits.
    gx,gy,gw,gh=harbor.prefabs.get('gravestones',{'rect':(2,23,3,3)})['rect'] if 'gravestones' in harbor.prefabs else (2,23,3,3)
    for ox,oy in [(0,8),(7,27)]:
        for yy in range(gh):
            for xx in range(gw):
                x,y=ox+xx,oy+yy
                over=blank
                for li in (1,2):
                    row=tuple(comp.translate(ks,li,tuple(kalay.d['mt'][kalay.cell(li,gx+xx,gy+yy)[0]&4095])))
                    over=tuple(a or b for a,b in zip(row,over))
                if any(over) and not any(cells[2][y][x]):
                    cells[2][y][x]=over; blocked.add((x,screen_to_ground(x,y)))
    # Rocky knoll south of the plaza: a small unwalkable Garoh outcrop (top, lip, two-row face, end caps).
    KX0,KX1,KY=19,24,24
    for x in range(KX0,KX1):
        stamp(v,*lip(x),x,KY+1)
        face(x,KY+2,x==KX0,x==KX1-1)
        blocked.update((x,y) for y in range(KY,KY+4))
    # Garoh boulder piles (whole 2x2 groups on their own Garoh ground) and single stones in the open ground.
    for (bx,by),(sx_,sy_) in [((11,21),(3,12)),((26,15),(10,4)),((15,29),(3,12)),((31,15),(10,4)),
                              ((21,7),(10,4)),((5,30),(10,4))]:
        for yy in range(2):
            for xx in range(2):
                stamp(v,sx_+xx,sy_+yy,bx+xx,by+yy); blocked.add((bx+xx,screen_to_ground(bx+xx,by+yy)))
    for x,y,(sx_,sy_) in [(2,12,(21,6)),(23,9,(23,6)),(27,22,(25,8)),(6,13,(19,8)),(16,23,(21,6)),(9,30,(23,6))]:
        stamp(v,sx_,sy_,x,y)
    # Trees: native trunk/canopy only (no donor ground), clustered into a closed boundary.
    tbs=mapfab.Source.get('map_031'); tpal=[]
    for r,g,b in tbs.d['palette']:
        lum=(2*(r//8)+4*(g//8)+b//8)*1024//96
        tpal.append(tuple(min(31,lum*t//1024)*8 for t in (5,6,12)))
    ts=SimpleNamespace(ref='moonlight_trees',dir='tbs/map_031',d=dict(tbs.d,palette=tpal))
    tree_variants=[(2,7,3),(4,7,12),(3,23,7)]
    # Non-overlapping 3x4 crowns: a closed belt on the west, south and east, and accents on the terraces.
    tree_sites=[(0,14),(0,18),(0,22),(0,25),(3,15),(1,28),(4,28),(11,26),(13,28),(20,28),(23,28),(26,28),
                (29,28),(32,28),(32,9),(33,17),(33,21),(33,25),(30,22),(32,2),(32,6),(29,14),(19,20),
                (25,26),(30,17),(22,2),(5,10)]
    targets=set(DOORS.values())|set(NPCS)|VIEWPOINTS|FACILITY_DOORS|{FACILITY_RETURN,ENTRY}|JEZERA_CELLS
    targets|={(x,LIP[sx]+SH+k) for sx in STAIRS for x in (sx,sx+1) for k in (-2,-1,0,1,2)}
    canopy=set()
    # Important sprites stay unobscured: no canopy over a resident's, Jezera's or an arrival's body (cell and cell above).
    def body(x,g_):
        y=g_-SH if upper(x,g_) else g_
        return {(x,y),(x,y-1)}
    sprite_body=set().union(*[body(*c) for c in set(NPCS)|JEZERA_CELLS|set(DOORS.values())|{ENTRY,FACILITY_RETURN}])
    def connected(bl):
        walk_={(x,y) for x in range(W) for y in range(H)}-bl-set(NPCS)
        seen_={ENTRY}; q_=deque(seen_)
        while q_:
            x,y=q_.popleft()
            for c in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                if c in walk_ and c not in seen_ and (shapes[c][1]==shapes[(x,y)][1] or 2 in (shapes[c][0],shapes[(x,y)][0])):
                    seen_.add(c);q_.append(c)
        need_=set(DOORS.values())|VIEWPOINTS|FACILITY_DOORS|{FACILITY_RETURN}|JEZERA_CELLS
        return need_<=seen_ and all(any((x+dx,y+dy) in seen_ for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))) for x,y in NPCS)
    def try_tree(n,tx,ty):
        sx,sy,bank=tree_variants[n%len(tree_variants)]
        if tx+3>W or ty+4>H:return False
        grouped={}
        for yy in range(4):
            for xx in range(3):
                combined=blank
                for li in (1,2):
                    row=tbs.d['mt'][tbs.cell(li,sx+xx,sy+yy)[0]&4095]
                    translated=tuple(t if e>>12==bank else 0 for e,t in zip(row,comp.translate(ts,li,tuple(row))))
                    combined=tuple(a or b for a,b in zip(translated,combined))
                if any(combined):grouped[(tx+xx,ty+yy)]=combined
        faces={(x,y) for x in LIP for y in (LIP[x]+1,LIP[x]+2)}|{(x,y) for x in range(W) for y in (0,1)}
        if not grouped or set(grouped)&(faces|waterfall_cells|canopy|sprite_body): return False
        # Only the trunk rows are solid; the upper crown is overhead and the party walks behind it.
        solid={(x,y) for x,y in grouped if y>=ty+2}
        if solid&path_cells: return False
        footprint={(x,screen_to_ground(x,y)) for x,y in solid}
        near={(x+dx,y+dy) for x,y in footprint for dx in (-1,0,1) for dy in (-1,0,1)}
        if footprint&targets or near&set(NPCS) or any(c in blocked and 0<c[0]<W-1 and 0<c[1]<H-1 for c in footprint):return False
        if any(any(cells[2][y][x]) for x,y in grouped): return False          # never paint over roofs, stones or rocks
        if not connected(blocked|footprint): return False                     # a tree may never cut a route
        for (x,y),row in grouped.items():cells[2][y][x]=row;canopy.add((x,y))
        blocked.update(footprint)
        return True
    for n,(tx,ty) in enumerate(tree_sites): try_tree(n,tx,ty)
    # Groves: fill each open zone with every crown that fits (paths, doors, residents and Jezera's route stay clear).
    zones=[(1,25,13,31),(19,19,25,24),(25,25,34,31),(1,13,10,19),(26,14,34,23),(0,8,9,13),(21,2,35,12),(11,20,16,27)]
    n=len(tree_sites)
    for x0,y0,x1,y1 in zones:
        for ty in range(y0,y1-2):
            for tx in range(x0,x1-1):
                if try_tree(n,tx,ty): n+=1
    # Checks: every reserved cell open, and reachable from the arrival over ground (stairs are the only joins).
    assert not (blocked & targets), sorted(blocked & targets)
    walk={(x,y) for x in range(W) for y in range(H)}-blocked-set(NPCS)
    seen={ENTRY}; queue=deque(seen)
    while queue:
        x,y=queue.popleft()
        for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if q in walk and q not in seen and (shapes[q][1]==shapes[(x,y)][1] or 2 in (shapes[q][0],shapes[(x,y)][0])):
                seen.add(q);queue.append(q)
    need=set(DOORS.values())|VIEWPOINTS|FACILITY_DOORS|{FACILITY_RETURN}|JEZERA_CELLS
    assert need <= seen, sorted(need-seen)
    assert all(any((x+dx,y+dy) in seen for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))) for x,y in NPCS)
    comp.finalize(); out.mkdir(parents=True,exist_ok=True);comp.write(out)
    data=dict(size=[W,H],buildings={name:[*dest,src[2],src[3]] for name,src,dest in BUILDINGS},source_commit=PIN,
        source_maps=['tla/map_054','tla/map_055','tbs/map_031','tbs/map_093','tbs/map_020'],waterfall=list(WATERFALL),
        layers=['BG3','BG2','BG1'],priority=[3,2,1],lip=LIP,
        metatile_words=[[[[comp.final_word(e) for e in cell] for cell in row] for row in layer] for layer in cells],
        blocked=sorted(blocked),height=HEIGHT,stairs=STAIRS,ground_shapes=[[list(shapes[x,y]) for x in range(W)] for y in range(H)],
        entry=ENTRY,door_approaches=DOORS,npc_stands=NPCS,reachable_cells=len(seen),report=comp.report(),registered=True)
    write_native_tables(data,out)
    if out.resolve()==(mapfab.ROOT/'games/tbs/src/map/fab_moonlightvillage').resolve():
        write_ground_bitmap(blocked)
    (out/'village.json').write_text(json.dumps(data,separators=(',',':'))+'\n')
    pal=[c for row in comp._filled() for c in row]; im=Image.new('RGBA',(W*16,H*16),(0,0,0,255))
    for li in (0,1,2):          # native order: BG3 (priority 3) at the back, then BG2, then BG1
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
        if os.environ.get('NYTHERA_LAYERS'): overlay.save(out/f'layer{li}.png')   # design previews only
    sprite=Image.open(mapfab.ROOT/'games/tbs/src/graphics/sprite/spr_449.png').crop((0,0,32,32))
    rgb=sprite.convert('RGBA'); rgb.putalpha(Image.frombytes('L',sprite.size,bytes(255 if i else 0 for i in sprite.getdata())))
    for x,y in NPCS: im.alpha_composite(rgb,(x*16-8,(y-(SH if upper(x,y) else 0))*16-16))
    im.convert('RGB').resize((W*32,H*32),Image.Resampling.NEAREST).save(out/'village-preview.png')
    return data

def write_ground_bitmap(blocked):
    """Walkable ground cells of this layout, one bit per cell, for Northroad_NytheraSettleKeptPosition: a save made
    under an earlier layout may hold a position that is now rock or water."""
    rows=[]
    for y in range(H):
        bits=[0]*((W+7)//8)
        for x in range(W):
            if (x,y) not in blocked: bits[x>>3]|=1<<(x&7)
        rows.append('  { '+', '.join(f'0x{b:02x}' for b in bits)+' },')
    text=('/* Generated by tools/ashfall_devkit/map_factory/moonlight_village.py; do not edit.\n'
          ' * Nythera exterior (map row 265): walkable ground cells, bit x&7 of byte x>>3, one row per 16 px. */\n'
          f'#define NYTHERA_EXTERIOR_W {W}\n#define NYTHERA_EXTERIOR_H {H}\n'
          f'static const u8 sNytheraExteriorWalkable[{H}][{(W+7)//8}] = {{\n'+'\n'.join(rows)+'\n};\n')
    (mapfab.ROOT/'games/tbs/src/scene/nythera_exterior_walkable.inc').write_text(text)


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
    # No blending until the drifting fog lands on BG1 (coordinated with Ayre); the tile-grid cloud field is retired.
    (out/'blend.tsv').write_text('control\t0x3000\nlevel\t0x0\t65535\njump\t0\nend\n')
    spec=dict(id='moonlightvillage',label='MoonlightVillage',size=[W,H],composite=True)
    primary=SimpleNamespace(dir='Garoh art composite',d={'header':[0,0,2*W,2*H,3,2,1,1,1,1,0,0],
        'layers':[[0,0,16,16,0,0,255,255]]*3})
    (out/'map.s').write_text(mapfab.map_asm(spec,primary,{'ANIMATION':'tileset_anims.tsv','BLEND':'blend.tsv'}))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--out',type=Path,required=True);a=parser.parse_args();d=build(a.out);print(d['report'],d['reachable_cells'])
