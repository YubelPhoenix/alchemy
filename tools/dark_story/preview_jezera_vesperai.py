#!/usr/bin/env python3
"""R594 detached edit of R593 indexed assets; never touches runtime registration."""
from pathlib import Path
import argparse
import json
from PIL import Image, ImageDraw, ImageOps
from preview_jezera_unveiled import ROOT, SPR, ICONS, SIREN, cell, rgba

SOURCE = ROOT / 'docs/round593-evidence/jezera'
INK, EDGE, LIGHT = 217, 218, 219
MEMBRANE, MEMBRANE_LIGHT, RIB = 38, 45, 39


def wing(im, anchor, direction, width, height, lifted=False):
    """Native bat/winged-dragon inspired scalloped membrane in shared indices.

    All coordinates are relative to the shoulder root. Ribs and hooked
    wingtips are pixel edits, not a resampled character body.
    """
    ax, ay = anchor
    # Folded wing has a steep wrist; spread wing extends laterally.
    tip = (width, -height)
    wrist = (max(2,width-2),-max(1,height//3))
    elbow = (max(2, width * 2 // 3), -max(2, height // 3))
    low = (max(2, width // 3), max(3, height * 2 // 3))
    points = [(0, 0), (max(1,width//3), -height//2), tip,
              wrist, (width-1, max(2,height//2)),
              (max(2,width*3//4), 1), (max(2,width*2//3), max(4,height*3//4)),
              (max(1,width//3), max(1,height//6)), low, (0, 3)]
    def p(q):
        return ax + direction*q[0], ay+q[1]
    d=ImageDraw.Draw(im)
    d.polygon([p(q) for q in points], fill=MEMBRANE, outline=INK)
    d.polygon([p((0,0)),p((max(2,width//3),-height//2)),p(tip),p(elbow)],fill=MEMBRANE_LIGHT)
    d.line([p((0,1)),p(elbow),p(tip)],fill=EDGE,width=1)
    d.line([p(elbow),p((width-1,max(2,height//2)))],fill=INK)
    d.line([p((0,1)),p((max(2,width*2//3),max(4,height*3//4)))],fill=RIB)
    d.point(p(tip),fill=EDGE)


def horn(d, x, y, side, scale=1):
    # Broad base, swept taper, subtle charcoal ridge, no detached highlights.
    pts=[(x,y+2*scale),(x-side*scale,y),(x-side*2*scale,y-scale),
         (x-side*3*scale,y-3*scale),(x-side*scale,y-2*scale),
         (x+side*scale,y),(x+side*scale,y+2*scale)]
    d.polygon(pts, fill=INK)
    d.line([(x-side*2*scale,y-2*scale),(x,y),(x,y+scale)],fill=EDGE,width=1)


def tail(d, x,y, side, length=7):
    # Tail begins at the hip behind the skirt, curves out and ends in a barb.
    pts=[(x,y),(x+side*2,y+2),(x+side*(length-2),y+3),
         (x+side*length,y+1),(x+side*length,y-1)]
    d.line(pts,fill=INK,width=2 if length>10 else 1)
    d.line(pts[1:4],fill=MEMBRANE_LIGHT,width=1)
    tx,ty=pts[-1]
    d.polygon([(tx,ty-3),(tx-side*2,ty),(tx+side,ty+1)],fill=INK)


def field():
    sheet=Image.open(SOURCE/'unveiled.png'); result=sheet.copy()
    for i in range(33):
        body=cell(sheet,i); direction=i%3; pose=i//3
        top=Image.open(SPR/'spr_129.png').crop((0,i*32,32,(i+1)*32)).getbbox()[1]
        # Preserve R593's head/torso/legs exactly except specific demonic pixels.
        back=Image.new('P',(32,32));back.putpalette(sheet.getpalette());d=ImageDraw.Draw(back)
        bob=1 if pose in (5,7,9) else 0
        shoulder=min(20,top+14)
        hip=min(25,top+20)
        if direction==0:
            wing(back,(11,shoulder),-1,9,7+bob);wing(back,(21,shoulder),1,9,7+bob)
            tail(d,20,hip,1,7)
        elif direction==1:
            wing(back,(15,shoulder),-1,12,8+bob)
            wing(back,(17,shoulder-1),-1,8,7+bob)
            tail(d,12,hip,-1,7)
        else:
            wing(back,(12,shoulder),-1,10,7+bob);wing(back,(20,shoulder),1,10,7+bob)
            tail(d,18,hip,1,8)
        back.paste(body,(0,0),body.point(lambda p:255 if p else 0,'L'))
        d=ImageDraw.Draw(back)
        # Replace R593 tiny stubs with swept black horns. Keep exact feet/pivot.
        if direction==0:
            horn(d,13,max(3,top),1);horn(d,19,max(3,top),-1)
            for x,s in [(10,-1),(22,1)]:
                d.polygon([(x,top+9),(x+s*3,top+7),(x+s,top+11)],fill=EDGE)
                d.point((x+s,top+9),fill=131)
            for x in (11,21):d.point((x, min(29,top+18)),fill=INK)
        elif direction==1:
            horn(d,17,max(3,top),1)
            d.polygon([(15,top+9),(11,top+7),(14,top+11)],fill=EDGE)
            d.point((14,top+9),fill=131)
            d.point((22,min(29,top+19)),fill=INK)
        else:
            horn(d,13,max(3,top),1);horn(d,20,max(3,top),-1)
            # Visible wing roots on the back of the hair, not across the face.
            for x,s in [(10,-1),(22,1)]:
                d.line([(x,shoulder),(x+s*2,shoulder-2),(x+s*3,shoulder-4)],fill=INK)
        result.paste(back,(0,i*32))
    return result


def faces():
    out={}
    for path in sorted(SOURCE.glob('portrait-*.png')):
        if path.stem=='portrait-comparison':continue
        im=Image.open(path).copy();pal=im.getpalette();colors={1:(144,112,136),2:(192,160,184),3:(224,192,208),4:(248,224,232),5:(32,24,40),6:(64,48,64),12:(24,20,28),14:(64,24,48)}
        for k,rgb in colors.items():pal[k*3:k*3+3]=rgb
        im.putpalette(pal);d=ImageDraw.Draw(im)
        # Horns and ears emerge from the original silver hair silhouette.
        d.polygon([(7,5),(5,3),(4,0),(7,1),(10,4),(10,7)],fill=12)
        d.line([(5,1),(7,3),(8,5)],fill=6)
        d.polygon([(22,6),(23,3),(27,0),(26,4),(25,7),(23,8)],fill=12)
        d.line([(26,2),(24,4),(24,6)],fill=6)
        d.polygon([(5,16),(1,12),(2,17),(5,20)],fill=1,outline=12)
        d.line([(2,14),(4,17)],fill=3)
        d.polygon([(25,16),(30,12),(28,18),(25,20)],fill=1,outline=12)
        d.line([(28,14),(26,17)],fill=3)
        # Native R593 eye placement, darker sclera; small gold iris retained.
        d.point((8,14),fill=12);d.point((11,14),fill=12)
        d.point((19,14),fill=12);d.point((23,14),fill=12)
        # Recolor background to the same neutral index used by native portrait
        # previews (no new palette entries). Source alpha/index 0 remains intact.
        out[path.stem.removeprefix('portrait-')]=im
    return out


def battle():
    sheet=Image.open(SOURCE/'battle-study.png'); result=sheet.copy()
    # Same per-pose native Siren head landmarks used in R593.
    heads=[(26,37,9),(28,39,10),(26,37,9),(28,39,10),(25,36,9),(29,40,10),
           (41,50,22),(11,21,21),(21,33,10),(31,42,10),(25,39,13),(27,41,13),
           (25,38,10),(28,41,11),(25,38,10),(28,41,11),(31,42,12),(21,33,11)]
    for i,(l,r,t) in enumerate(heads):
        body=sheet.crop((0,i*64,64,(i+1)*64));back=Image.new('P',(64,64));back.putpalette(sheet.getpalette());d=ImageDraw.Draw(back)
        cx=(l+r)//2;sy=t+18; spread=i in (6,7,8,9,12,13,14,15); h=15 if spread else 18;w=24 if spread else 16
        for s in (-1,1):
            ax=cx+s*4; maxw=ax-1 if s<0 else 62-ax
            wing(back,(ax,sy),s,min(w,maxw),min(h,sy-2),spread)
        # Tail is always present, follows torso angle rather than a fixed cell corner.
        side=-1 if cx>35 else 1
        tail(d,cx, min(53,sy+15),side,min(16,(cx-2 if side<0 else 61-cx)))
        back.paste(body,(0,0),body.point(lambda p:255 if p else 0,'L'));d=ImageDraw.Draw(back)
        horn(d,l+2,t,1,2);horn(d,r-1,t,-1,2)
        # Pointed ear tips; base Siren face and garment remain R593 pixels.
        if i%2==0:
            d.polygon([(l,t+9),(l-6,t+5),(l-2,t+12)],fill=EDGE)
            d.line([(l-4,t+7),(l-1,t+10)],fill=131)
            d.polygon([(r,t+9),(r+6,t+5),(r+2,t+12)],fill=EDGE)
            d.line([(r+4,t+7),(r+1,t+10)],fill=131)
        else:
            d.line([(cx-5,sy),(cx-9,sy-4),(cx-12,sy-8)],fill=INK,width=2)
            d.line([(cx+5,sy),(cx+9,sy-4),(cx+12,sy-8)],fill=INK,width=2)
        # Dark nail tips at the native Siren hand; use pose-local coordinates.
        # Do not place claws on unrelated effects or dangling hair.
        candidates=[(x,y) for y in range(t+16,min(53,t+27)) for x in range(max(0,cx-18),min(64,cx+20)) if body.getpixel((x,y)) in (38,39,45,82) and (x<l-2 or x>r+2)]
        if candidates:
            x,y=max(candidates,key=lambda q: q[0] if i%2==0 else -q[0])
            side=1 if i%2==0 else -1
            for offset in (0,2):
                yy=y+offset
                if yy<64 and body.getpixel((x,yy)):
                    d.line([(x,yy),(max(0,min(63,x+side*2)),yy+1)],fill=INK)
        result.paste(back,(0,i*64))
    return result


def panel(out, name, rows, frame_size, frames, labels, scale):
    cw=frame_size*scale+18;rh=frame_size*scale+20
    im=Image.new('RGB',(140+cw*len(frames),36+rh*len(rows)),'#686979');d=ImageDraw.Draw(im)
    d.text((12,8),name,fill='white')
    for row,(label,sheet) in enumerate(rows):
        y=36+rh*row;d.text((8,y+frame_size*scale//2),label,fill='white')
        for j,i in enumerate(frames):
            f=sheet.crop((0,i*frame_size,frame_size,(i+1)*frame_size)); pic=rgba(f).resize((frame_size*scale,frame_size*scale),Image.Resampling.NEAREST)
            x=140+cw*j;im.paste(pic,(x,y),pic);d.text((x+4,y+frame_size*scale),labels[j],fill='white')
    im.save(out)


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out;out.mkdir(parents=True,exist_ok=True)
    w=field();b=battle();f=faces();w.save(out/'unveiled.png');b.save(out/'battle-study.png');(out/'unveiled.tsv').write_bytes((SOURCE/'unveiled.tsv').read_bytes())
    for key,im in f.items():im.save(out/f'portrait-{key}.png')
    panel(out/'walking-comparison.png','JEZERA | R594 winged Vesperai | indexed field study',[("Native Menardi",Image.open(SPR/'spr_033.png')),("R593 foundation",Image.open(SOURCE/'unveiled.png')),("R594 candidate",w)],32,[0,1,2],['Front','Profile','Rear'],5)
    panel(out/'battle-comparison.png','JEZERA | R594 permanent wings | indexed battle study',[("Native Siren",Image.open(SIREN)),("R593 foundation",Image.open(SOURCE/'battle-study.png')),("R594 candidate",b)],64,[0,1,6,8,12,16],['Idle front','Idle rear','Approach','Strike','Cast','Reaction'],2)
    canvas=Image.new('RGB',(810,350),'#686979');d=ImageDraw.Draw(canvas);d.text((12,8),'JEZERA | native portrait proportions | R594 candidate',fill='white')
    for j,(label,im) in enumerate([('Native Mia',Image.open(ICONS/'icon_03.png')),('Native 90',Image.open(ICONS/'icon_90.png')),('R593 composed',Image.open(SOURCE/'portrait-composed.png')),('R594 composed',f['composed'])]):
        x=12+j*160;canvas.paste(im.convert('RGB').resize((128,128),Image.Resampling.NEAREST),(x,24));d.text((x,155),label,fill='white')
    for j,(label,im) in enumerate(f.items()):
        x=12+j*160;canvas.paste(im.convert('RGB').resize((128,128),Image.Resampling.NEAREST),(x,189));d.text((x,320),label,fill='white')
    canvas.save(out/'portrait-comparison.png')
    anim=[]
    for i in [30,15,18,21,24,27]:
        canvas=Image.new('RGB',(576,210),'#686979');d=ImageDraw.Draw(canvas)
        for k,label in enumerate(['Front','Profile','Rear']):
            d.text((k*192+12,10),label,fill='white');f0=rgba(cell(w,i+k)).resize((160,160),Image.Resampling.NEAREST);canvas.paste(f0,(k*192+16,28),f0)
        anim.append(canvas)
    anim[0].save(out/'walk.gif',save_all=True,append_images=anim[1:],duration=150,loop=0,disposal=2)
    assert w.size==(32,1056) and b.size==(64,1152)
    assert w.getpalette()==Image.open(SOURCE/'unveiled.png').getpalette() and b.getpalette()==Image.open(SOURCE/'battle-study.png').getpalette()
    assert all(len(set(im.get_flattened_data()))<=15 for im in f.values())
    (out/'report.json').write_text(json.dumps({'base':'8b81368f8d12e130d2b260f5e0a9c9512048262c','field_frames':33,'battle_frames':18,'portrait_count':5,'production_integrated':False,'native_replay':False,'kind':'detached indexed pixel edit, not generated concept art'},indent=2)+'\n')

if __name__=='__main__':main()
