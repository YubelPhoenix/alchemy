#!/usr/bin/env python3
"""Original Observatory architecture candidate using pinned Ankohl summit art.
No scene registration or puzzle/guardian scripts. Ground collision is authored anew.
Source pixels are extracted from map metatiles, not a screenshot. Native GBA
map tables are generated using Map Factory's writer; previews are software renders.
"""
import argparse, csv, json, re, random
from collections import deque
from pathlib import Path
from types import SimpleNamespace
from PIL import Image, ImageDraw
import mapfab
import tla_moonlight as t

BLANK=(0,0,0,0)

def donor():
    p=t.TLA/'map/map_031'
    rows=list(csv.reader((t.TLA/'field/common/map/layered.tsv').open(),delimiter='\t'))[1:]
    e=t.viewer.directory((t.TLA/'system/resource/directory.s').read_text()); f=e.index('Field_Map000')
    row=[e[f+int(x,0)] for x in rows[0xc1]]
    assert row[0]=='Field_Map031' and row[1]=='Tileset_Palette35'
    labels={k:t.ROOT/re.sub(r'\.(?:gbapal\.lz|4bpp\.mtf)$','.png',v) for path in (t.TLA/'graphics/tileset').rglob('*.s') for k,v in re.findall(r'^(\w+):\s*\n\s*\.incbin\s+"([^"\n]+)"',path.read_text(),re.M)}
    s=(p/'map.s').read_text(); hd=[int(x,0) for x in re.search(r'map_header ([^\n]+)',s)[1].split(',')]
    layers=[[int(x,0) for x in v.split(',')] for v in re.findall(r'map_layer ([^\n]+)',s)]
    cells=t.plane(p/'grid_metatile.tsv'); n=0
    for k,v in enumerate(cells):
        if v&4095==4095:cells[k]=v&0xf000|n;n+=1
    art=[]
    for key in row[2:5]:
        with Image.open(labels[key]) as im:art.append((im.width,[v&15 for v in im.getdata()]))
    return dict(header=hd,layers=layers,mt=t.viewer.table((p/'metatiles.tsv').read_text(),['u16']*4),cells=cells,palette=list(Image.open(labels[row[1]]).convert('RGB').getdata()),art=art)

def cell(d,x,y):
    im=Image.new('RGBA',(16,16));
    for l in sorted(range(3),key=lambda j:(d['header'][4+j],-j),reverse=True):
        lay=Image.new('RGBA',(16,16))
        for k,w in enumerate(t.metatile(d,l,x,y)):
            a=d['header'][7+l]*512+(w&1023); p=w>>12
            if not 512<=a<2048 or p>=14:continue
            px=t.viewer.tile_pixels(d['art'],a,w);q=Image.new('RGBA',(8,8));q.putdata([(*d['palette'][p*16+c],255) if c else BLANK for c in px]);lay.paste(q,(k%2*8,k//2*8))
        im.alpha_composite(lay)
    return im.convert('RGB')

def stone(im, shade=1.):
    # Ankohl's saturated gold and vegetation become weathered desert sandstone.
    out=im.copy(); colors=[]
    for r,g,b in im.getdata():
        v=(r*3+g*5+b*2)/10*shade
        colors.append(tuple(max(8,min(248,round((v*n+bias)/8)*8)) for n,bias in ((.97,16),(.78,8),(.55,8))))
    out.putdata(colors);return out

def export(name,label,images,walk,anchors,exits,out,events=None,chests=None):
    W,H=len(images[0]),len(images); events=events or {}; chests=chests or []; out.mkdir(parents=True,exist_ok=True)
    # Quantize related terrain into separate native 15-color palette rows.
    groups={}; cache={}
    for row in images:
        for im,kind in row:groups.setdefault(kind,{})[im.tobytes()]=im
    palettes=[]; indices={}
    for kind,unique in groups.items():
        strip=Image.new('RGB',(16*len(unique),16));
        for i,im in enumerate(unique.values()):strip.paste(im,(i*16,0))
        q=strip.quantize(colors=15,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
        cols=[(0,0,0)]+[tuple(min(248,round(v/8)*8) for v in q.getpalette()[i:i+3]) for i in range(0,min(45,len(q.getpalette())),3)]
        pi=len(palettes);palettes.append(cols+[(0,0,0)]*(16-len(cols))); pidx={c:1+min(range(len(cols)-1),key=lambda j:sum((c[k]-cols[j+1][k])**2 for k in range(3))) for im in unique.values() for c in im.getdata()}
        for key,im in unique.items():indices[kind,key]=(pi,tuple(pidx[c] for c in im.getdata()))
    assert len(palettes)<=14
    tiles=[(0,)*64]; tid={tiles[0]:0}; mt=[(0,0,0,0)]; mids={mt[0]:0}; layers=[[],[],[]]; preview=Image.new('RGB',(W*16,H*16))
    for y,row in enumerate(images):
        for x,(im,kind) in enumerate(row):
            pi,px=indices[kind,im.tobytes()];words=[]
            for k in range(4):
                tx,ty=k%2*8,k//2*8; vals=tuple(px[(ty+j)*16+tx+i] for j in range(8) for i in range(8));
                if vals not in tid:tid[vals]=len(tiles);tiles.append(vals)
                words.append(pi<<12|tid[vals])
            key=tuple(words)
            if key not in mids:mids[key]=len(mt);mt.append(key)
            layers[0].append((0x8000|mids[key],exits.get((x,y),events.get((x,y),0 if (x,y) in walk else 255)),0));layers[1].append((0,0,0));layers[2].append((0,0,0))
            q=Image.new('RGB',(16,16));q.putdata([palettes[pi][v] for v in px]);preview.paste(q,(x*16,y*16))
    assert len(tiles)<=1024 and len(mt)<4096,(len(tiles),len(mt))
    # Connectivity of ground cells only; not native acceptance.
    start=anchors['entry']; seen={start}; queue=deque(seen)
    while queue:
        x,y=queue.popleft()
        for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if p in walk and p not in seen:seen.add(p);queue.append(p)
    assert seen==walk and all(tuple(p) in seen for p in anchors.values()) and set(exits)<=seen
    pal=Image.new('P',(16,14)); flat=[v for row in palettes for c in row for v in c];pal.putpalette(flat+[0]*(768-len(flat)));pal.putdata(list(range(224)));pal.save(out/'palette.png')
    for j,c in enumerate('abcd'):
        im=Image.new('P',(256,128));im.putpalette(list(pal.getpalette()));
        for i,tile in enumerate(tiles[j*512:(j+1)*512]):
            q=Image.new('P',(8,8));q.putdata(tile);im.paste(q,((i%32)*8,(i//32)*8))
        im.save(out/f'tiles_{c}.png')
    model=SimpleNamespace(W=W,H=H,layers=layers)
    (out/'map.txt').write_text(mapfab.grid_text(model,(0,255,0)))
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',mt,True))
    (out/'shapes.tsv').write_text(mapfab.table_text('shape:u8\theight0:u8\theight1:u8\theight2:u8',[(0,0,0,0)],False))
    spec=dict(id=name,label=label,size=[W,H],composite=True,chests=chests)
    primary=SimpleNamespace(dir='Ankohl map031, row c1',d={'header':[0,0,2*W,2*H,3,2,1,1,1,1,0,0],'layers':[[0,0,16,16,0,0,255,255]]*3})
    (out/'map.s').write_text(mapfab.map_asm(spec,primary,{}))
    preview.save(out/'preview.png')
    report=dict(source_commit=t.PIN,source_map='Field_Map031',source_row='0xc1',sand_donor='TBS Field_Map148 (summit only)',size=[W,H],tiles=len(tiles),metatiles=len(mt),palette_rows=len(palettes),reachable=len(seen),anchors=anchors,exits=[[*p,v] for p,v in exits.items()],registered=False,native_tested=False)
    (out/'layout.json').write_text(json.dumps(report,indent=2)+'\n');return report

# The four cells across the north threshold are solid masonry until every
# lens is aligned. Preserve the exact open cells (including both exits) in
# the unused fourth quadrant of the layered grid for the native scene to copy.
# Neither the donor nor any of the other three visible layers is changed.
HALL_GATE = (16, 3, 4, 1)
HALL_GATE_SOURCE = (36, 32)


def install_hall_gate(out):
    p = out / 'map.txt'
    lines = p.read_text().splitlines()
    rows = [row.split() for row in lines[1:]]
    x, y, width, height = HALL_GATE
    sx, sy = HALL_GATE_SOURCE
    assert height == 1 and len(rows) == 64 and len(rows[0]) == 72
    open_cells = rows[y][x:x+width]
    assert [int(cell.split(':')[1], 16) for cell in open_cells] == [0, 2, 2, 0]
    assert all(c == '0:ff:0' for c in rows[sy][sx:sx+width])
    # The stone cap, dark recess and bright stair edges all use existing
    # Ankohl-derived sandstone palette rows. Append metatiles; do not reorder
    # any original map tiles or change the RGB of an existing palette.
    report = json.loads((out / 'layout.json').read_text())
    with Image.open(out / 'palette.png') as im:
        raw_palette = im.getpalette()
    with Image.open(out / 'tiles_a.png') as im:
        sheet = im.copy()
    mt, _ = mapfab.read_tables(out)
    tile_count = report['tiles']
    tiles = {tuple(sheet.crop((i%32*8,i//32*8,i%32*8+8,i//32*8+8)).getdata()):i for i in range(tile_count)}
    def encode(im, palette, behavior):
        nonlocal tile_count
        colors = [tuple(raw_palette[palette*48+i*3:palette*48+i*3+3]) for i in range(16)]
        vals = [min(range(1,16),key=lambda j:sum((c[k]-colors[j][k])**2 for k in range(3))) for c in im.getdata()]
        words = []
        for ty in (0,8):
            for tx in (0,8):
                tile = tuple(vals[(ty+j)*16+tx+i] for j in range(8) for i in range(8))
                if tile not in tiles:
                    assert tile_count < 512
                    q=Image.new('P',(8,8)); q.putdata(tile)
                    sheet.paste(q,(tile_count%32*8,tile_count//32*8))
                    tiles[tile]=tile_count;tile_count+=1
                words.append(palette<<12 | tiles[tile])
        key=tuple(words)
        if key not in mt:mt.append(key)
        return mapfab.hexcell((0x8000|mt.index(key),behavior,0))
    with Image.open(out / 'preview.png') as im:
        opened = im.copy()
    cap=opened.crop((x*16,(y-1)*16,(x+width)*16,y*16))
    closed=cap.copy(); draw=ImageDraw.Draw(closed)
    # Pair of recessed carved slabs in the central doorway. The flanking
    # sandstone retains its native donor texture; the interior is a distinct
    # physical shutter, not another copy of the floor.
    draw.rectangle((15,0,48,15),fill=(56,40,32))
    draw.rectangle((16,1,47,14),fill=(112,88,64),outline=(192,152,104))
    draw.rectangle((19,3,44,12),fill=(72,56,40),outline=(136,104,72))
    draw.line((31,2,31,13),fill=(40,32,24),width=2)
    for cx in (25,38):
        draw.polygon(((cx,4),(cx+3,7),(cx,10),(cx-3,7)),outline=(216,168,120))
    stairs=opened.crop((x*16,y*16,(x+width)*16,(y+1)*16)); draw=ImageDraw.Draw(stairs)
    draw.rectangle((16,0,47,15),fill=(112,88,64))
    for j in (0,5,10):
        draw.rectangle((17,j,46,min(15,j+3)),fill=(176,136,96))
        draw.line((17,j,46,j),fill=(216,168,120))
        draw.line((17,min(15,j+4),46,min(15,j+4)),fill=(80,64,48))
    for i in range(width):
        if i in (1,2):
            open_cells[i]=encode(stairs.crop((i*16,0,(i+1)*16,16)),1,2)
        rows[y][x+i]=encode(closed.crop((i*16,0,(i+1)*16,16)),1,255)
    rows[sy][sx:sx+width]=open_cells
    sheet.save(out/'tiles_a.png')
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',mt,True))
    p.write_text(lines[0]+'\n'+'\n'.join(' '.join(row) for row in rows)+'\n')
    # Source-art previews only. Native screenshots use the linked ROM.
    opened.paste(stairs,(x*16,y*16)); opened.save(out/'preview-aligned.png')
    opened.paste(closed,(x*16,y*16)); opened.save(out/'preview.png')
    report['tiles']=tile_count;report['metatiles']=len(mt)
    report['reachable_closed']=report['reachable']-width
    report['gate'] = dict(closed=list(HALL_GATE), open_source=list(HALL_GATE_SOURCE),
                          condition='all three lens flags', open_exits=[17,18])
    (out / 'layout.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

def build(out):
    d=donor();rng=random.Random(459)
    floor=[stone(cell(d,*p),.78) for p in ((7,18),(7,19),(11,19),(12,19),(13,19),(14,19),(16,20))]
    deck=[stone(cell(d,*p),.98) for p in ((11,19),(12,19),(13,19),(14,19),(16,20))]
    from gaol_native_masonry import paint
    sd=mapfab.project().load(0x98); assert sd['header'][:4]==[0,0,64,192]
    ox,oy=[v//2 for v in sd['layers'][0][:2]]
    sand=[paint(sd,0,sd['mt'][sd['cells'][(oy+y)*128+ox+x][0]&4095]).convert('RGB') for x,y in ((1,1),(2,1),(3,1),(19,1),(20,1),(21,1))]
    sand=[stone(i,1.08) for i in sand]
    wall_bands=[[stone(cell(d,x,y),.86) for x in (11,12,13,16,17)] for y in (16,17,18)]
    wall=[stone(cell(d,x,y),.72) for y in (16,17,18) for x in (11,12,13,14,15,16,17)]
    cap=[stone(cell(d,x,15),.98) for x in (11,12,13,14,15,17)]
    edge=stone(cell(d,11,16),.68); dark=Image.new('RGB',(16,16),(16,12,8));
    def surface(images,kind):return rng.choice(images),kind
    def blank(w,h):return [[(dark,'void') for x in range(w)] for y in range(h)]
    def rect(s,x0,y0,x1,y1):s.update((x,y) for y in range(y0,y1+1) for x in range(x0,x1+1))
    def ring(images,cx,cy,r,kind):
        # Original celestial instrument motif, engraved on the native stone.
        base=Image.new('RGB',(r*32+16,r*32+16));
        for y in range(2*r+1):
            for x in range(2*r+1):base.paste(images[cy-r+y][cx-r+x][0],(x*16,y*16))
        dr=ImageDraw.Draw(base); m=base.width//2; rr=m-6
        for rad in (rr,rr-5,rr//2):dr.ellipse((m-rad,m-rad,m+rad,m+rad),outline=(72,48,32),width=2);dr.ellipse((m-rad+1,m-rad+1,m+rad+1,m+rad+1),outline=(208,176,112),width=1)
        dr.line((m-rr,m,m+rr,m),fill=(88,56,32),width=2);dr.line((m,m-rr,m,m+rr),fill=(88,56,32),width=2);dr.ellipse((m-6,m-6,m+6,m+6),fill=(80,96,112),outline=(232,216,160),width=2)
        for y in range(2*r+1):
            for x in range(2*r+1):images[cy-r+y][cx-r+x]=(base.crop((x*16,y*16,x*16+16,y*16+16)),kind)
    W,H=36,32; im=blank(W,H); walk=set()
    # Distinct irregular rooms with a common central stair landing and a bent approach.
    for r in [(14,23,21,30),(10,19,25,24),(4,10,12,19),(23,11,31,20),(11,15,24,18),(14,5,21,15),(16,3,19,5),(6,8,10,10),(25,9,29,11),(12,26,14,28),(21,26,23,28)]:rect(walk,*r)
    # 2-cell masonry depth on every north-facing edge; no random wall fragments.
    for x,y in sorted(walk):im[y][x]=surface(floor,'floor')
    for x,y in sorted(walk):
        for dx,dy in ((-1,0),(1,0),(0,1),(0,-1),(0,-2)):
            a,b=x+dx,y+dy
            if 0<=a<W and 0<=b<H and (a,b) not in walk:im[b][a]=surface(cap if dy==-2 else wall_bands[1 if dy==-1 else 2],'wall')
    for cx,cy in [(8,14),(27,15),(17,26)]:ring(im,cx,cy,1,'lens')
    # Raised instrument plinths flank the landing; their footprints are blocked.
    for x,y in [(15,7),(20,7),(5,11),(11,11),(24,12),(30,12),(15,21),(20,21)]:
        if (x,y) in walk:
            im[y][x]=(stone(cell(d,14,17),.82),'wall');walk.remove((x,y))
            if (x,y-1) in walk:
                im[y-1][x]=(stone(cell(d,14,16),.95),'wall');walk.remove((x,y-1))
    a={'entry':(17,29),'move_array':(8,15),'force_array':(27,16),'reveal_array':(17,27),'summit_stair':(17,3)}
    lower=export('observatory_desert_hall','ObservatoryDesertHall',im,walk,a,{(17,30):1,(18,30):1,(17,3):2,(18,3):2},out/'fab_observatory_desert_hall')
    lower=install_hall_gate(out/'fab_observatory_desert_hall')
    W,H=32,24; im=blank(W,H); walk=set()
    # Use Ankohl's mountain pixels, but omit the original jungle. Lower horizon
    # is a separate arid sandstone panorama, not the roof's native forest.
    for y in range(H):
        for x in range(W):
            if y<3:im[y][x]=(cell(d,x%7,y),'sky')
            elif y<6:im[y][x]=(stone(cell(d,x%7,y),.82),'horizon')
            else:im[y][x]=surface(sand,'sand')
    # New broad, asymmetrical summit platform: wide deck, stepped shoulder,
    # central viewing area, two side niches, south access.
    for y in range(7,20):
        inset=3 if y in (7,19) else 2 if y in (8,18) else 0
        for x in range(5+inset,27-inset):walk.add((x,y))
    rect(walk,13,19,18,21)
    for x,y in sorted(walk):im[y][x]=surface(deck,'deck')
    # Wall face extending below the deck, and perimeter caps on inaccessible cells.
    for x,y in sorted(walk):
        for dx,dy in ((-1,0),(1,0),(0,-1),(0,1),(0,2),(0,3)):
            a,b=x+dx,y+dy
            if 0<=a<W and 0<=b<H and (a,b) not in walk:im[b][a]=surface(wall_bands[dy-1] if dy>0 else cap,'wall')
    ring(im,15,12,2,'instrument')
    # An authored north viewing alcove built from a complete three-band native
    # masonry crop; it is non-walkable until an elevation pass is implemented.
    for dy in range(3):
        for dx in range(5):
            x,y=13+dx,6+dy
            im[y][x]=(stone(cell(d,12+dx,15+dy),.92),'wall')
            walk.discard((x,y))
    # Dark recessed stair opening on the access landing, not a walkable prop.
    for x in range(13,19):
        if (x,22) not in walk:im[22][x]=(stone(cell(d,14,17),.7),'wall')
    for x in (14,15,16,17):
        if (x,23) not in walk:im[23][x]=(stone(cell(d,14,18),.7),'wall')
    # Native sandstone pilasters make the viewing deck feel built, not empty.
    for x,y in [(8,10),(23,10),(8,16),(23,16),(12,8),(19,8)]:
        im[y][x]=(stone(cell(d,14,17),.82),'wall');walk.remove((x,y))
        if (x,y-1) in walk:
            im[y-1][x]=(stone(cell(d,14,16),.95),'wall');walk.remove((x,y-1))
    a={'entry':(15,20),'guardian_approach':(15,16),'record':(15,12),'reward_approach':(20,12),'west_view':(6,13),'east_view':(25,13)}
    summit=export('observatory_desert_summit','ObservatoryDesertSummit',im,walk,a,{(15,21):1,(16,21):1},out/'fab_observatory_desert_summit',events={(15,12):51,(20,12):101},chests=[{'at':[20,12],'id':101}])
    print(json.dumps({'hall':lower,'summit':summit},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);build(p.parse_args().out)
