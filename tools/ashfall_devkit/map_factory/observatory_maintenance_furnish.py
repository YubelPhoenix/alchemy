"""Map-local, native-palette maintenance instruments and relay-state inlays.
Uses the existing ascent art and layer semantics; no shared tiles or palettes.
All instrument feet are solid; flush conduits retain original walkability.
"""
from PIL import Image, ImageDraw
import mapfab as m

BENCH={(x,y) for x in (20,21,27,28) for y in (12,13)}
INSPECT=(21,13)
CONTROLS={INSPECT:55,(27,13):56,(28,13):57}

def furnish(out,layers,w,h):
    mt,shapes=m.read_tables(out);mt=[tuple(t) for t in mt]
    sheet=Image.open(out/'tiles_a.png').copy()
    start=1+max(v&1023 for r in mt for v in r); next_tile=start; tiles={}; changed=set()
    def place(state,q,x,y,palette=0):
        nonlocal next_tile
        assert q.width%16==q.height%16==0
        for dy in range(q.height//16):
            for dx in range(q.width//16):
                words=[]
                for k in range(4):
                    a,b=dx*16+k%2*8,dy*16+k//2*8
                    t=q.crop((a,b,a+8,b+8));key=t.tobytes()
                    if not any(key):words.append(0);continue
                    if key not in tiles:
                        assert next_tile<512
                        tiles[key]=next_tile;sheet.paste(t,(next_tile%32*8,next_tile//32*8));next_tile+=1
                    words.append((palette<<12)|tiles[key])
                if not any(words):continue
                words=tuple(words)
                if words not in mt:mt.append(words)
                px,py=x+dx,y+dy; i=py*w+px
                assert px>=19 and px<30 and py<h
                assert layers[2][i][0]==0 or (px,py) in changed
                state[2][i]=(0x8000|mt.index(words),0,0)
                changed.add((px,py))
    def draw_bench(active):
        q=Image.new('P',(32,32));d=ImageDraw.Draw(q)
        d.rectangle((1,25,30,31),fill=2);d.rectangle((2,5,29,28),fill=4,outline=2)
        d.rectangle((3,4,28,8),fill=8,outline=3);d.rectangle((4,9,27,24),fill=6,outline=3)
        d.line((5,10,26,10),fill=10);d.rectangle((5,21,26,26),fill=3,outline=2)
        d.ellipse((6,7,24,24),fill=3,outline=11,width=2);d.ellipse((10,11,20,20),fill=13 if active else 5,outline=8,width=2)
        d.line((12,13,17,13),fill=15 if active else 7);d.line((15,5,15,8),fill=10)
        for x in (5,25):d.rectangle((x,25,x+2,29),fill=9,outline=2)
        return q
    def draw_drive(active):
        q=Image.new('P',(32,32));d=ImageDraw.Draw(q)
        d.rectangle((1,26,30,31),fill=2);d.rectangle((3,5,28,29),fill=4,outline=2)
        d.rectangle((4,4,27,8),fill=9,outline=3)
        for x in (9,22):
            d.rectangle((x-5,10,x+5,24),fill=3,outline=8)
            d.ellipse((x-5,9,x+5,19),fill=6,outline=11,width=2)
            d.ellipse((x-2,12,x+2,16),fill=12 if active else 5)
            d.line((x,18,x,24),fill=9,width=2)
        d.line((9,25,22,25),fill=10);d.rectangle((12,25,19,29),fill=8,outline=2)
        return q
    def inlay(active):
        q=Image.new('P',(80,48));d=ImageDraw.Draw(q)
        # A flush conduit: follows the floor from the west instrument to the
        # east drive without placing obstacles on the central ladder approach.
        for yy in (20,26):
            d.line((0,yy,79,yy),fill=3,width=2);d.line((0,yy+1,79,yy+1),fill=10 if active else 6)
        d.ellipse((25,8,54,37),outline=3,width=3);d.ellipse((27,10,52,35),outline=12 if active else 7)
        d.ellipse((34,17,45,28),outline=10 if active else 6,width=2)
        d.polygon([(39,17),(45,23),(39,29),(33,23)],fill=14 if active else 5,outline=3)
        for xx in (8,70):d.rectangle((xx,19,xx+3,28),fill=8,outline=3)
        return q
    def chart(active):
        q=Image.new('P',(48,32));d=ImageDraw.Draw(q)
        d.rectangle((2,1,45,30),fill=3,outline=8);d.rectangle((5,4,42,27),fill=2,outline=10)
        d.ellipse((12,4,35,27),outline=10,width=2);d.ellipse((18,4,29,27),outline=7)
        d.line((13,20,34,11),fill=12 if active else 6);d.line((13,11,34,20),fill=8)
        for x,y in ((8,8),(9,22),(39,9),(38,23),(23,7),(23,24)):d.point((x,y),fill=14 if active else 8)
        d.ellipse((21,13,26,18),fill=14 if active else 5,outline=9)
        return q
    import copy
    powered=copy.deepcopy(layers)
    for state,active in [(layers,False),(powered,True)]:
        place(state,draw_bench(active),20,12);place(state,draw_drive(active),27,12)
        place(state,inlay(active),22,14);place(state,chart(active),23,2)
        for x,y in BENCH:
            i=y*w+x;p,b,z=state[0][i];assert (b,z)==(0,0)
            # Raised instrument at the examine face: elevation blocks entry,
            # other feet use native MB_WALL. No fake invisible collision.
            state[0][i]=(p,CONTROLS[x,y],1) if (x,y) in CONTROLS else (p,255,0)
    # Append a projected route over the existing bronze dial. Reuse all
    # unchanged indexed tiles and the instrument palette.
    projection=copy.deepcopy(powered)
    image=chart(True)
    pen=ImageDraw.Draw(image)
    path=[(9,22),(16,18),(24,16),(31,12),(39,9)]
    pen.line(path,fill=11,width=3)
    pen.line(path,fill=15)
    for x,y in (path[0],path[-1]):
        pen.polygon([(x,y-3),(x+3,y),(x,y+3),(x-3,y)],fill=14)
        pen.point((x,y),fill=15)
    place(projection,image,23,2)
    (out/'metatiles.tsv').write_text(m.table_text((out/'metatiles.tsv').read_text().splitlines()[0],mt,True));sheet.save(out/'tiles_a.png')
    return powered,projection,dict(art_cells=sorted(changed),solid_footprint=sorted(BENCH),examine=list(INSPECT),new_tiles=next_tile-start,metatiles=len(mt),palette_rows_added=0)
