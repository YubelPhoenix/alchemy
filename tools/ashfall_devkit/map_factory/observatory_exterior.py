#!/usr/bin/env python3
"""Buried Observatory exterior, native Ankohl masonry and Suhalla basin.
Map Factory/Composite map-local export. Round214 refines Round187’s tower and buried forecourt. Round187 builds a full roofline after studying Tundaria Tower
(scene Ov68fRoom1, map row 206, Field_Map199) for its monumental, angled
buttresses and recessed portal. Retain the existing desert palette and exits.
No TLA source changes.
"""
import argparse, csv, hashlib, json, re
from pathlib import Path
from types import SimpleNamespace
from collections import deque
from PIL import Image, ImageDraw
import mapfab
import tla_moonlight as t
from composite import Composite

W,H=32,36
SAND_Y=41
DOOR=(18,15)
RETURN=(18,16)
BASE_Y=8
ENTRY=(20,34)
EXIT=(20,35)
BLANK=(0,)*4


def load_facade():
    p=t.TLA/'map/map_187'
    rows=list(csv.reader((t.TLA/'field/common/map/layered.tsv').open(),delimiter='\t'))[1:]
    e=t.viewer.directory((t.TLA/'system/resource/directory.s').read_text()); f=e.index('Field_Map000')
    row=[e[f+int(x,0)] for x in rows[192]]
    assert row[:2]==['Field_Map187','Tileset_Palette34']
    labels={k:t.ROOT/re.sub(r'\.(?:gbapal\.lz|4bpp\.mtf)$','.png',v) for path in (t.TLA/'graphics/tileset').rglob('*.s') for k,v in re.findall(r'^(\w+):\s*\n\s*\.incbin\s+"([^"\n]+)"',path.read_text(),re.M)}
    s=(p/'map.s').read_text(); hd=[int(x,0) for x in re.search(r'map_header ([^\n]+)',s)[1].split(',')]
    layers=[[int(x,0) for x in v.split(',')] for v in re.findall(r'map_layer ([^\n]+)',s)]
    cells=t.plane(p/'grid_metatile.tsv'); n=0
    for k,v in enumerate(cells):
        if v&4095==4095: cells[k]=v&0xf000|n; n+=1
    art=[]
    for key in row[2:5]:
        with Image.open(labels[key]) as im: art.append((im.width,[v&15 for v in im.getdata()]))
    return dict(header=hd,layers=layers,mt=t.viewer.table((p/'metatiles.tsv').read_text(),['u16']*4),cells=cells,palette=list(Image.open(labels[row[1]]).convert('RGB').getdata()),art=art)


def flip(words):
    return tuple(words[i]^0x400 for i in (1,0,3,2))


def build(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    desert=mapfab.project().load(0x98); facade=load_facade()
    sand=SimpleNamespace(ref='suhalla_148',dir='tbs/map_148',d=desert)
    ruin=SimpleNamespace(ref='ankohl_187',dir='tla/map_187',d=facade)
    comp=Composite(); art=[[[BLANK for x in range(W)] for y in range(H)] for li in range(3)]
    def dcell(li,x,y):
        ox,oy=[v//2 for v in desert['layers'][li][:2]]
        return desert['cells'][(oy+y)*128+ox+x]
    for y in range(H):
        for x in range(W):
            # Native lower terrain and rock/plant plane. Exclude storm's moving overlay.
            for li in (0,1):
                words=tuple(desert['mt'][dcell(li,x,y+SAND_Y)[0]&4095])
                art[li][y][x]=comp.translate(sand,li,words)
    def ruin_cell(x,y,sx,sy,mirror=False):
        for li in range(3):
            words=t.metatile(facade,li,sx,sy)
            if words==(0x2000,)*4:continue
            if mirror:words=flip(words)
            art[li][y][x]=comp.translate(ruin,li,words)
    def sand_cell(x,y):
        sx,sy=20+(x+y)%3,57+(x*3+y)%3
        for li in (0,1):
            art[li][y][x]=comp.translate(sand,li,tuple(desert['mt'][dcell(li,sx,sy)[0]&4095]))
        art[2][y][x]=BLANK
    # Extend the donor basin north rather than cutting the existing canyon
    # across its cliffs. The original 28-row approach is retained at y+8.
    court=set()
    # Remove the recognizable Suhalla head prop, without retaining its old
    # collision footprint or event. Replace it with a coherent ruined court.
    cleared={(x,y) for x in range(7,13) for y in range(BASE_Y+4,BASE_Y+9)}
    for x,y in sorted(cleared):sand_cell(x,y)
    # Tundaria's tall, angled masonry is the architectural reference; use
    # Ankohl's native sandstone to keep this tower in Suhalla's climate.
    # The portal moves to (18,15), with the original entire frame. Widen
    # the main tower and taper the side buttresses toward their foundations.
    footprint=set()
    for local_y in range(8):
        y=BASE_Y+local_y
        half=8 if local_y<3 else 7 if local_y<5 else 6 if local_y<7 else 5
        for x in range(18-half,19+half):
            dist=abs(x-18)
            sx=14-min(dist,5);sy=local_y+2
            if dist>=5 and local_y<5:
                # Native angled wall strips, no foliage from the outer donor.
                sx=8 if dist==half else 9
                sy=2+(local_y%3)
            elif dist>=5 and local_y>=5:
                sx,sy=5+(dist%2),24
            elif local_y==7 and dist>=2:
                sx,sy=5+(dist%2),24
            footprint.add((x,y))
            for li in range(3):art[li][y][x]=BLANK
            ruin_cell(x,y,sx,sy,x>18)
    # Upper storey, full roof and terrace. Map-local 4bpp art uses the
    # Ankohl sandstone palette, with a small bronze/blue optical aperture.
    # Keep the new art over sand, never an opaque rectangular background.
    crown=Image.new('P',(288,112),0)
    cd=ImageDraw.Draw(crown)
    stone=[(0,0,0),(0,0,0),(56,40,24),(104,72,32),(128,96,40),
           (152,128,56),(176,160,72),(208,192,88),(216,208,104),
           (232,224,128),(248,248,152),(48,64,64),(80,104,104),
           (120,152,152),(160,192,184),(72,88,80)]
    # Harvest the actual native sandstone wall pixels for the front face.
    # Use the same quantized colors in the new roof and architectural trim.
    texture=Image.new('P',(16,16)); pix=[]
    # A central Ankohl face metatile, drawn using its source character base.
    raw=t.metatile(facade,0,14,2)
    for i,w in enumerate(raw):
        a=facade['header'][7]*512+(w&1023)
        values=t.viewer.tile_pixels(facade['art'],a,w)
        tile=Image.new('P',(8,8)); tile.putdata([min(range(2,11),key=lambda j:sum((stone[j][k]-facade['palette'][(w>>12)*16+v][k])**2 for k in range(3))) if v else 4 for v in values]);texture.paste(tile,(i%2*8,i//2*8))
    # Each face has staggered blocks; side faces have their own shading.
    def bricks(box, side=False):
        x0,y0,x1,y1=box
        cd.rectangle(box,fill=3 if side else 4)
        if not side:
            for yy in range(y0,y1+1,16):
                for xx in range(x0,x1+1,16):
                    crown.paste(texture.crop((0,0,min(16,x1-xx+1),min(16,y1-yy+1))),(xx,yy))
            return
        for yy in range(y0,y1+1,8):
            for xx in range(x0-8*((yy-y0)//8%2),x1+1,16):
                l=max(x0,xx);r=min(x1,xx+14);b=min(y1,yy+6)
                if r<l:continue
                cd.rectangle((l,yy,r,b),fill=5 if side else 6)
                cd.line((l,yy,r,yy),fill=6 if side else 8)
                if b>yy:cd.line((l,b,r,b),fill=3 if side else 4)
                if l==xx and r>l:cd.line((l,yy,l,b),fill=4 if side else 5)
    # A two-stage terrace, viewed from the south. The roof and cornice are
    # closed silhouettes, not a cropped wall band.
    cd.polygon([(8,90),(30,70),(258,70),(280,90),(280,107),(8,107)],fill=4)
    cd.polygon([(8,90),(30,70),(258,70),(280,90)],fill=8)
    cd.line((8,90,280,90),fill=10,width=2)
    bricks((8,93,280,103));cd.rectangle((8,104,280,107),fill=3)
    # Upper tower main face and recessed side panels.
    bricks((56,28,232,85));bricks((40,34,55,80),True);bricks((233,34,248,80),True)
    cd.polygon([(40,34),(56,28),(56,85),(40,80)],fill=5)
    cd.polygon([(232,28),(248,34),(248,80),(232,85)],fill=4)
    for yy in range(40,81,8):
        cd.line((41,yy,55,yy+4),fill=3);cd.line((233,yy+4,247,yy),fill=2)
    cd.rectangle((53,82,235,88),fill=3);cd.line((53,82,235,82),fill=8,width=2)
    # Three recessed viewing windows, with the center a circular lens.
    for xx in (83,205):
        cd.rectangle((xx-9,43,xx+9,70),fill=3)
        cd.rectangle((xx-6,45,xx+6,67),fill=2)
        cd.rectangle((xx-4,47,xx+4,64),fill=11)
        cd.line((xx,47,xx,64),fill=13)
        cd.line((xx-7,71,xx+7,71),fill=8)
    cd.ellipse((122,37,166,81),fill=3);cd.ellipse((124,38,164,79),fill=9)
    cd.ellipse((129,43,159,74),fill=4);cd.ellipse((132,46,156,71),fill=11)
    cd.arc((134,48,154,69),190,285,fill=14,width=2)
    cd.line((144,50,144,67),fill=12);cd.line((136,59,152,59),fill=12)
    cd.point((144,59),fill=14)
    # Broad roof platform, then a smaller raised observation cap. Top plane
    # is lit and its lip carries the same sandstone hues as the portal.
    cd.polygon([(32,27),(57,10),(231,10),(256,27),(256,34),(32,34)],fill=4)
    cd.polygon([(32,27),(57,10),(231,10),(256,27)],fill=8)
    cd.line((33,27,255,27),fill=10,width=2);cd.line((33,33,255,33),fill=3,width=2)
    for xx in range(48,248,16):cd.line((xx,29,xx,32),fill=5)
    # Low parapet, deliberately broken into alternating raised blocks.
    cd.rectangle((72,5,216,17),fill=4)
    for xx in range(72,217,24):
        cd.rectangle((xx,2,min(xx+15,216),13),fill=7)
        cd.line((xx,2,min(xx+15,216),2),fill=10,width=2)
    cd.rectangle((72,14,216,18),fill=6);cd.line((72,18,216,18),fill=3)
    # Round214: give the roof a readable stone observation cap instead of
    # the flat crenellated silhouette. Keep its silhouette inside the existing
    # crown's metatile footprint. Roof panels have asymmetric weathering and
    # a receding top plane; a low bronze meridian cap echoes the front lens.
    cd.polygon([(34,26),(58,11),(230,11),(254,26)],fill=7)
    cd.polygon([(58,12),(230,12),(245,22),(43,22)],fill=8)
    for xx in range(66,230,24):
        cd.line((xx,13,xx-5,21),fill=5)
        cd.line((xx+1,13,xx-4,21),fill=9)
    cd.line((36,26,252,26),fill=9,width=2)
    # Recessed octagonal optical cupola. The outline retains the earlier
    # roof footprint, but has a shaded curved roof, ribs and a dark slit.
    cd.rectangle((72,5,216,18),fill=0)
    cd.polygon([(72,13),(85,5),(203,5),(216,13),(216,17),(72,17)],fill=5)
    cd.polygon([(72,13),(85,5),(203,5),(216,13)],fill=8)
    cd.line((74,13,214,13),fill=10)
    cd.polygon([(88,13),(96,7),(114,3),(130,2),(158,2),(174,3),
                (192,7),(200,13),(200,20),(88,20)],fill=5)
    cd.polygon([(88,13),(96,7),(114,3),(130,2),(158,2),(174,3),
                (192,7),(200,13),(188,15),(100,15)],fill=8)
    cd.polygon([(100,13),(116,5),(130,2),(144,2),(132,6),(123,13)],fill=9)
    cd.polygon([(146,2),(158,2),(174,3),(192,7),(200,13),(184,13)],fill=6)
    cd.line((94,15,194,15),fill=10)
    cd.line((88,20,200,20),fill=3,width=2)
    for xx in (104,120,168,184):
        cd.line((xx,16,xx,19),fill=4)
    cd.polygon([(141,3),(148,3),(155,13),(152,19),(136,19),(133,13)],fill=3)
    cd.polygon([(142,5),(146,5),(151,13),(149,17),(139,17),(137,13)],fill=11)
    cd.line((140,13,147,13),fill=13)
    # Restore a coherent shadowed cornice and stonework on both side panels.
    for xx,edge in ((42,55),(233,246)):
        for yy in range(40,78,8):
            cd.line((xx,yy,edge,yy+3 if xx<100 else yy-3),fill=3)
            cd.line((xx,yy-1,edge,yy+2 if xx<100 else yy-4),fill=6)
    for xx in (57,229):
        cd.rectangle((xx,35,xx+2,79),fill=6)
        cd.line((xx,35,xx,79),fill=8)
    # Fine joints on the terrace lip and sparse erosion near the parapet.
    for xx in range(24,266,16):
        cd.line((xx,94,xx,102),fill=3)
    for xx,yy in ((76,31),(216,30),(55,79),(224,80),(109,87),(181,87)):
        cd.line((xx,yy,xx+4,yy),fill=5)
    # Deduplicate the authored art into a normal 4bpp sheet before Composite
    # remaps its tile/palette indices with the native assets.
    sheet=Image.new('P',(256,128)); unique={}; coords={}
    for yy in range(7):
        for xx in range(18):
            words=[]
            for i in range(4):
                px=xx*16+i%2*8;py=yy*16+i//2*8
                tile=crown.crop((px,py,px+8,py+8)); key=bytes(tile.getdata())
                if key not in unique:
                    n=len(unique);assert n<512
                    unique[key]=n;sheet.paste(tile,(n%32*8,n//32*8))
                words.append(unique[key])
            if any(any(crown.crop((xx*16+i%2*8,yy*16+i//2*8,xx*16+i%2*8+8,yy*16+i//2*8+8)).getdata()) for i in range(4)):
                coords[xx,yy]=tuple(words)
    upper=SimpleNamespace(ref='observatory_crown',dir='map-local sandstone crown',
        d={'header':[0]*7+[1,1,1], 'palette':stone,'art':[(256,list(sheet.getdata()))]})
    for (xx,yy),words in coords.items():
        x,y=9+xx,2+yy
        # Place the crown over the original lower facade at y=8, leaving
        # the upper portion of the map as open desert around the tower.
        if y<BASE_Y:sand_cell(x,y)
        art[2][y][x]=comp.translate(upper,2,words)
        footprint.add((x,y))
    # No detached wall islands. Use the existing native approach below the
    # tower and keep both sides of the forecourt connected.
    walls=set()
    # Preserve the source's flat sand floor only. Behavior 81 is the source
    # sandstorm trigger; we deliberately author ordinary ground here instead.
    walk={(x,y) for y in range(1,H-1) for x in range(1,W-1) if dcell(0,x,y+SAND_Y)[1] in (0,81) and dcell(0,x,y+SAND_Y)[2]==0}
    walk.update((x,y) for x,y in cleared|court if 0<x<W-1 and 0<y<H-1)
    walk-=footprint|walls
    walk.update([DOOR,RETURN,ENTRY,EXIT]);
    seen={ENTRY}; q=deque(seen)
    while q:
        x,y=q.popleft()
        for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if p in walk and p not in seen:seen.add(p);q.append(p)
    assert DOOR in seen and EXIT in seen, (DOOR,ENTRY,len(seen))
    walk=seen
    # A sand-buried entry apron, drawn in the same sandstone palette. Only
    # decorate already walkable cells; no new gates, elevation or collision.
    # Keep it on the middle ground plane and preserve the original sand beneath.
    apron=Image.new('P',(80,64),0); ad=ImageDraw.Draw(apron)
    for row in range(4):
        for col in range(5):
            if (row,col) in {(2,0),(2,4),(3,0),(3,1),(3,3),(3,4)}:continue
            x,y=col*16,row*16
            left=x+(1 if (row+col)%3==0 else 0); right=x+14
            top=y+1; bottom=y+14
            ad.polygon([(left+2,top),(right-1,top),(right,top+2),(right,bottom-1),
                        (right-2,bottom),(left,bottom),(left,top+2)],fill=5)
            ad.rectangle((left+2,top+2,right-1,bottom-2),fill=7)
            # Native sandstone grain, shifted to the light-facing surface.
            for py in range(top+2,bottom-1):
                for px in range(left+2,right):
                    grain=texture.getpixel(((px+col*3)%16,(py+row*5)%16))
                    if grain<=4:ad.point((px,py),fill=6)
                    elif grain>=8:ad.point((px,py),fill=8)
            ad.line((left+2,top,right-1,top),fill=8)
            ad.line((left,top+3,left,bottom-1),fill=6)
            ad.line((left+1,bottom,right-2,bottom),fill=3)
            if (row*5+col)%3==0:ad.line((x+5,y+5,x+8,y+7,x+7,y+11),fill=6)
            if (row+col)%2==0:
                ad.polygon([(x+10,y+11),(x+15,y+9),(x+15,y+15),(x+8,y+15)],fill=0)
    apron_sheet=Image.new('P',(256,128)); apron_keys={}; apron_words={}
    for y in range(4):
        for x in range(5):
            words=[]
            for i in range(4):
                px=x*16+i%2*8;py=y*16+i//2*8
                tile=apron.crop((px,py,px+8,py+8));key=bytes(tile.getdata())
                if key not in apron_keys:
                    n=len(apron_keys);apron_keys[key]=n;apron_sheet.paste(tile,(n%32*8,n//32*8))
                words.append(apron_keys[key])
            apron_words[x,y]=tuple(words)
    apron_src=SimpleNamespace(ref='observatory_apron',dir='map-local buried sandstone apron',
        d={'header':[0]*7+[1,1,1],'palette':stone,'art':[(256,list(apron_sheet.getdata()))]})
    for (x,y),words in apron_words.items():
        target=(16+x,16+y)
        if target in walk and any(apron.crop((x*16,y*16,x*16+16,y*16+16)).getdata()):
            art[1][target[1]][target[0]]=comp.translate(apron_src,1,words)
    comp.finalize(); assert comp.report()['unresolved_tile_words']==0,comp.report();comp.write(out)
    mt=[BLANK]; mids={BLANK:0}; layers=[[],[],[]]
    for li in range(3):
        for y in range(H):
            for x in range(W):
                cell=tuple(comp.final_word(v) for v in art[li][y][x]);
                if cell not in mids:mids[cell]=len(mt);mt.append(cell)
                behavior=({DOOR:2,EXIT:1}.get((x,y),0 if (x,y) in walk else 255)) if li==0 else 0
                layers[li].append((0x8000|mids[cell] if cell!=BLANK else 0,behavior,0))
    spec=dict(id='observatory_exterior',label='ObservatoryExterior',size=[W,H],composite=True,chests=[])
    primary=SimpleNamespace(dir='TBS Suhalla map148 / TLA Ankohl exterior map187',d={'header':[0,0,2*W,2*H,3,2,1,1,1,1,0,0],'layers':[[0,0,16,16,0,0,255,255]]*3})
    (out/'map.txt').write_text(mapfab.grid_text(SimpleNamespace(W=W,H=H,layers=layers),(0,255,0)))
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',mt,True))
    (out/'shapes.tsv').write_text(mapfab.table_text('shape:u8\theight0:u8\theight1:u8\theight2:u8',[(0,0,0,0)],False))
    (out/'map.s').write_text(mapfab.map_asm(spec,primary,{}))
    pal=list(Image.open(out/'palette.png').convert('RGB').getdata());sheets=[Image.open(out/f'tiles_{c}.png') for c in 'ab']
    im=Image.new('RGBA',(W*16,H*16),(0,0,0,255))
    for li in (0,1,2):
        plane=Image.new('RGBA',im.size)
        for y in range(H):
            for x in range(W):
                for i,w in enumerate(mt[layers[li][y*W+x][0]&4095]):
                    ti=w&1023; n=ti%512;tx=n%32*8;ty=n//32*8;tile=sheets[ti//512].crop((tx,ty,tx+8,ty+8))
                    if w&1024:tile=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                    if w&2048:tile=tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                    pix=Image.new('RGBA',(8,8));pix.putdata([(*pal[(w>>12)*16+(v&15)],255) if v&15 else (0,0,0,0) for v in tile.getdata()]);plane.paste(pix,(x*16+i%2*8,y*16+i//2*8))
        im.alpha_composite(plane)
    im.convert('RGB').save(out/'preview.png')
    data=dict(status='registered source candidate; native verification pending',source_commit=t.PIN,donors=['TBS Field_Map148 row 0x98 cells y41–76','TLA Field_Map187 row 192 native sandstone; Tundaria Tower Field_Map199 row 206 architectural reference'],dimensions=[W,H],entry=ENTRY,world_exit=EXIT,hall_exit=DOOR,hall_return=RETURN,reachable_cells=len(walk),tiles=comp.report(),metatiles=len(mt),native_verified=False,source_hashes={str(p.relative_to(t.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (t.TLA/'map/map_187'/'grid_metatile.tsv',t.ROOT/'games/tbs/src/map/map_148/map.txt')})
    (out/'layout.json').write_text(json.dumps(data,indent=2)+'\n');return data

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();print(json.dumps(build(a.out),indent=2))
