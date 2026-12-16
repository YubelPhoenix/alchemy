#!/usr/bin/env python3
"""Ankohl-material ascent chamber for Ashfall's Buried Observatory.

Uses the actual interior stonework of TLA map_030 and the actual wooden
ladder overlay of map_031's second bounds record. TBS terrain is authored
independently, with a 32-pixel terrace and paired native MB_CLIMB cells.
Produces native map tables, not a gameplay screenshot. Register only with
reviewed reciprocal exits and tested summit arrival.
"""
import argparse
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from PIL import Image
import mapfab
import tla_moonlight as t
from observatory_desert import donor
from composite import Composite

W,H=20,20
X=10
TOP=(X,10)
BOTTOM=(X,11)
ENTRY=(X,18)
RETURN=(X,7)
EXIT_LOWER=(X,19)
EXIT_UPPER=(X,6)
SHAPES=[(0,0,0,0),(0,4,0,0)]
BLANK=(0,)*4
# The native TBS projection is screen_y = z - height. The climb pair
# is centered at z=168/184 with heights 32/0, so its projected endpoints
# are 136 and 184, a 48-pixel vertical span (not just the wall's 32px face).
LADDER_ART_TOP=TOP[1]*16+8-32
LADDER_ART_BOTTOM=BOTTOM[1]*16+8
LADDER_ART_LAYER=2  # BG priority 2, same as the actor; OBJ draws in front.


def build(out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    interior=t.load(30); tower=t.load(31); tower['palette']=donor()['palette']
    a=SimpleNamespace(ref='ankohl_030_interior',dir='tla/map_030',d=interior)
    b=SimpleNamespace(ref='ankohl_031_ladder',dir='tla/map_031',d=tower)
    comp=Composite()
    pictures=[[[BLANK for _ in range(W)] for _ in range(H)] for _ in range(3)]
    collision=[[(255,0) for _ in range(W)] for _ in range(H)]
    def words(src,li,xy):
        raw=t.metatile(src.d,li,*xy)
        # Tile zero is a transparent authored cell in the original maps.
        if raw==(0x2000,)*4: return BLANK
        return comp.translate(src,li,raw)
    def art(x,y,xy):
        for li in range(3): pictures[li][y][x]=words(a,li,xy)
    floors=[(16,5),(17,5),(18,5),(16,6),(17,6),(18,6),(12,5)]
    def floor(x,y): art(x,y,floors[(x*13+y*7+(x*y)%5)%len(floors)])
    # Upper room projected two cells upward (height=4*8 pixels).
    for x in range(5,16):
        for y in range(6,11):
            collision[y][x]=(0,1);floor(x,y-2)
    # Complete native sandstone pilaster-and-recess pairs. Copy full donor
    # rectangles, rather than assembling unrelated decorative halves.
    def module(dst, rect):
        dx,dy=dst; sx,sy,w,h=rect
        for yy in range(h):
            for xx in range(w):
                art(dx+xx,dy+yy,(sx+xx,sy+yy))
    # Back wall and a single centered stone-framed shaft aperture.
    for x in range(5,16):
        art(x,2,(12,2));art(x,3,(12,3))
    for x,sx in [(X-1,16),(X,17),(X+1,18)]:
        art(x,2,(sx,2));art(x,3,(sx,3));art(x,4,(sx,4))
    # Use two complete sections of Ankohl's original lit recesses, framing
    # the central shaft without changing its entrance or projected height.
    module((5,2),(2,2,4,4))
    module((12,2),(7,2,4,4))
    # The upper lip drops 32 pixels to a lower floor. The native ladder
    # artwork is fitted below; do not import TLA trigger or terrain flags.
    for x in range(5,16):
        art(x,9,(12,3));art(x,10,(12,4))
        if x!=X: collision[10][x]=(255,1)
    # Real lower chamber with side-wall masonry, a centered approach and
    # a narrow reciprocal door back to the existing lens hall.
    for y in range(11,17):
        for x in range(5,16):
            collision[y][x]=(0,0);floor(x,y)
    for y in range(4,17):
        art(4,y,(1,6 if y%2==0 else 7));art(16,y,(19,5))
    # Extend the donor's 32px ladder to the full 48px screen-space climb.
    # Retain both native end caps and repeat only the inner 16px rung module.
    # Eight-pixel placement aligns the caps with the projected landings.
    # The former foreground plane (priority 1) hid Isaac behind the rungs.
    # Put the rungs on the middle plane (priority 2) behind the priority-2 OBJ.
    upper=words(b,1,(46,9));lower=words(b,1,(46,10))
    strips=(upper[:2],upper[2:],lower[:2],upper[2:],lower[:2],lower[2:])
    assert LADDER_ART_BOTTOM-LADDER_ART_TOP==len(strips)*8
    for i,strip in enumerate(strips):
        sy=LADDER_ART_TOP+i*8; row,half=divmod(sy,16)
        assert pictures[1][row][X]==BLANK
        cell=list(pictures[LADDER_ART_LAYER][row][X]); offset=half//8*2
        assert cell[offset:offset+2]==[0,0]
        cell[offset:offset+2]=strip
        pictures[LADDER_ART_LAYER][row][X]=tuple(cell)
    # Keep the lower approach uncluttered; the old disconnected sand-puzzle
    # fragments looked like broken floor tiles. Preserve plain native masonry.
    # Frame the ladder with whole adjacent pillar art from the donor wall.
    # Both pillar strips are drawn on the existing blocked lip only.
    module((5,9),(16,2,1,2))
    module((15,9),(18,2,1,2))
    # Lower wall cap and one-cell entrance throat, no loose prop or new puzzle.
    for x in range(5,16):
        if x!=X: art(x,17,(16,7))
    art(X-1,17,(18,22));art(X+1,17,(20,22))
    for y in range(17,20):
        floor(X,y);collision[y][X]=(0,0)
        if y>17:
            art(X-1,y,(1,6));art(X+1,y,(19,5))
    collision[TOP[1]][TOP[0]]=(253,1)
    collision[BOTTOM[1]][BOTTOM[0]]=(253,0)
    collision[EXIT_UPPER[1]][EXIT_UPPER[0]]=(2,1)
    collision[EXIT_LOWER[1]][EXIT_LOWER[0]]=(1,0)
    comp.finalize()
    assert comp.report()['unresolved_tile_words']==0,comp.report()
    comp.write(out)
    mt=[BLANK]; mids={BLANK:0}; layers=[[],[],[]]
    for li in range(3):
        for y in range(H):
            for x in range(W):
                cell=tuple(comp.final_word(v) for v in pictures[li][y][x])
                if cell not in mids:mids[cell]=len(mt);mt.append(cell)
                beh,shape=collision[y][x] if li==0 else (0,0)
                layers[li].append((0x8000|mids[cell] if cell!=BLANK else 0,beh,shape))
    model=SimpleNamespace(W=W,H=H,layers=layers)
    spec=dict(id='observatory_ascent',label='ObservatoryAscent',size=[W,H],composite=True,chests=[])
    primary=SimpleNamespace(dir='TLA Ankohl map030 interior / map031 wooden ladder',d={'header':[0,0,2*W,2*H,3,1,2,1,1,1,0,0],'layers':[[0,0,16,16,0,0,255,255]]*3})
    (out/'map.txt').write_text(mapfab.grid_text(model,(0,255,0)))
    (out/'metatiles.tsv').write_text(mapfab.table_text('top_left:u16\ttop_right:u16\tbottom_left:u16\tbottom_right:u16',mt,True))
    (out/'shapes.tsv').write_text(mapfab.table_text('shape:u8\theight0:u8\theight1:u8\theight2:u8',SHAPES,False))
    (out/'map.s').write_text(mapfab.map_asm(spec,primary,{}))
    report=dict(status='static candidate',registered=False,source_commit=t.PIN,interior='games/tla/src/map/map_030',ladder='games/tla/src/map/map_031, x46 y9-10 (second bounds record)',source_hashes={str(p.relative_to(t.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for m in (30,31) for p in (t.TLA/f'map/map_{m:03d}').glob('*.tsv')},dimensions=[W,H],height_pixels=32,ladder_top=list(TOP),ladder_bottom=list(BOTTOM),ladder_art_projected_span=[LADDER_ART_TOP,LADDER_ART_BOTTOM],ladder_art_layer=LADDER_ART_LAYER,entrance_from_hall=list(ENTRY),entrance_from_summit=list(RETURN),exit_to_hall=list(EXIT_LOWER),exit_to_summit=list(EXIT_UPPER),requires='FLAG_OBSERVATORY_ALIGNED',metatiles=len(mt),tiles=comp.report(),native_verified=False)
    # Decode the exported map words with the actual map-local palette and sheets.
    pal=list(Image.open(out/'palette.png').convert('RGB').getdata())
    sheets=[Image.open(out/f'tiles_{c}.png') for c in 'ab']
    im=Image.new('RGBA',(W*16,H*16),(0,0,0,255))
    for li in (0,2,1):
        plane=Image.new('RGBA',im.size)
        for y in range(H):
            for x in range(W):
                for i,w in enumerate(mt[layers[li][y*W+x][0]&4095]):
                    ti=w&1023; n=ti%512; tx=n%32*8;ty=n//32*8
                    tile=sheets[ti//512].crop((tx,ty,tx+8,ty+8))
                    if w&1024:tile=tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                    if w&2048:tile=tile.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                    pix=Image.new('RGBA',(8,8));pix.putdata([(*pal[(w>>12)*16+(v&15)],255) if v&15 else (0,0,0,0) for v in tile.getdata()]);plane.paste(pix,(x*16+i%2*8,y*16+i//2*8))
        im.alpha_composite(plane)
    im.convert('RGB').save(out/'preview.png')
    (out/'route.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',type=Path,required=True);a=p.parse_args();print(json.dumps(build(a.out),indent=2))
