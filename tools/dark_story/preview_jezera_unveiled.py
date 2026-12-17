#!/usr/bin/env python3
"""Review-only native-asset Jezera study. No game resources or IDs are modified."""
from pathlib import Path
import argparse
import hashlib
import json
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
SPR = ROOT / 'games/tbs/src/graphics/sprite'
ICONS = ROOT / 'games/tla/src/graphics/ui/icons'
SIREN = ROOT / 'games/tla/src/graphics/monster/siren.png'
# Native shared palette indices. Preserve the native 129 face and garment geometry.
HAIR = {11:220,22:222,23:130,24:130,30:223,51:87,58:130,59:14,
        60:14,65:223,66:173,72:15,94:130,95:14,101:223,102:223,
        108:173,137:173,144:173,180:15,216:87,52:87,10:14,138:173,
        36:219,211:87,125:87,93:222,136:130,143:223,172:223,179:173}
DRESS = {6:38,43:38,49:38,56:45,57:39,63:46,64:82,86:45,93:39,
         100:82,106:88,107:88,135:82,178:88,181:218,221:38,
         74:38,80:218,81:45,110:39,116:39,117:45,122:45,123:82,
         146:39,153:45,159:82,160:88,165:82,166:14,196:88,203:130,
         209:223,210:223,215:173,172:130,129:87,208:173,
         18:218,12:38,46:45,53:45,125:219,211:219,24:219}
SKIN = {88:88,95:131,138:174,10:131,52:88}


def cell(sheet, i):
    return sheet.crop((0,i*32,32,(i+1)*32))


def rgba(im):
    a=im.convert('RGBA'); a.putalpha(im.point(lambda p:255 if p else 0,'L'));return a


def remove_isolated_dots(im, limit=3):
    """Remove only small disconnected artifacts introduced by edits."""
    points={(x,y) for y in range(im.height) for x in range(im.width) if im.getpixel((x,y))}
    while points:
        start=points.pop(); group=[start]; queue=[start]
        while queue:
            x,y=queue.pop()
            for dx in (-1,0,1):
                for dy in (-1,0,1):
                    q=(x+dx,y+dy)
                    if q in points:
                        points.remove(q);group.append(q);queue.append(q)
        if len(group)<=limit:
            for q in group:im.putpixel(q,0)


def build_walk():
    body=Image.open(SPR/'spr_129.png'); hair=Image.open(SPR/'spr_033.png')
    assert body.size==(32,1056) and body.getpalette()==hair.getpalette()
    result=body.copy()
    for i in range(33):
        orig=cell(body,i); donor=cell(hair,i); out=orig.copy(); direction=i%3
        top=orig.getbbox()[1]; delta=top-donor.getbbox()[1]; chin=top+13
        for y in range(32):
            for x in range(32):
                v=orig.getpixel((x,y))
                if not v: continue
                if y<chin:
                    # Retain native face in front; profile face occupies right edge.
                    face = (direction==0 and 13<=x<=20 and y>=top+7) or (direction==1 and x>=19 and y>=top+7)
                    out.putpixel((x,y),SKIN.get(v,HAIR.get(v,v)) if face else HAIR.get(v,v))
                else:
                    shade=DRESS.get(v,SKIN.get(v,v))
                    if y>=top+18 and v in (15,173,223,130,14,87,172,209,215):
                        shade={15:88,173:82,223:82,130:45,14:45,87:39,172:45,209:82,215:88}[v]
                    out.putpixel((x,y),shade)
        # Extend hair with genuine native Menardi strand pixels. Keep the
        # fitted 129 ceremonial dress visible rather than copying armor.
        for y in range(top+9, min(29,32)):
            sy=y-delta
            if not 0<=sy<32:continue
            for x in range(32):
                v=donor.getpixel((x,sy))
                if v not in HAIR:continue
                if direction==0: mask=(x<=11 or x>=21) and y<top+18
                elif direction==1: mask=x<=15 and y<top+21
                else: mask=(9<=x<=22 and y<top+20)
                if mask:
                    out.putpixel((x,y),HAIR[v])
        # Distinguishing small charcoal horns: follow native head bob; avoid
        # a large headpiece. Gold iris only in visible face, no rear eyes.
        if direction==0:
            for x,dy,v in [(12,-1,218),(13,0,87),(13,1,219),(20,-1,218),(19,0,87),(19,1,219)]:
                if 0<=top+dy<32:out.putpixel((x,top+dy),v)
            # Native eye whites adjacent to their dark outlines.
            for x in range(13,21):
                for y in range(top+7,min(top+11,32)):
                    if orig.getpixel((x,y))==15:out.putpixel((x,y),23)
        elif direction==1:
            for x,dy,v in [(16,-1,218),(16,0,87),(17,1,219)]:out.putpixel((x,top+dy),v)
        else:
            for x,dy,v in [(13,-1,218),(13,0,87),(20,-1,218),(20,0,87)]:out.putpixel((x,top+dy),v)
        # Remove leftover donor green flecks and unconnected hair/ornament dots.
        palette=out.getpalette()
        for y in range(32):
            for x in range(32):
                v=out.getpixel((x,y));r,g,b=palette[3*v:3*v+3]
                if v and g>r+16 and g>b+16:
                    out.putpixel((x,y),222 if y<chin else 39)
        remove_isolated_dots(out,2)
        result.paste(out,(0,i*32))
    return result


def portraits():
    base=Image.open(ICONS/'icon_90.png').copy()
    # Keep every native hair strand; unlike R580, no hair is repainted as a hood.
    pal=[(0,0,0),(152,112,112),(192,152,152),(224,192,184),(248,224,208),
         (48,40,56),(80,72,88),(112,104,120),(144,144,160),(184,184,200),
         (232,232,240),(232,176,56),(40,32,48),(176,176,192),(72,32,56),(248,248,248)]
    base.putpalette([x for c in pal for x in c])
    # Existing iris/shadow pixels are used rather than drawing oversized eyes.
    for x,y,v in [(9,14,11),(10,14,12),(9,15,12),(10,15,11),
                  (20,13,12),(21,13,11),(21,14,12),(22,14,11)]:base.putpixel((x,y),v)
    # Horns tucked into the upper hair, muted metal gray, not large wings/spikes.
    for x,y,v in [(7,0,12),(8,1,8),(9,2,7),(9,3,6),(24,0,12),(23,1,8),(23,2,7),(22,3,6)]:base.putpixel((x,y),v)
    # Silver high collar and tiny pendant at the lower edge.
    for x,y,v in [(13,28,5),(14,29,5),(15,30,13),(16,31,13),(24,28,5),(23,29,5),(22,30,13),(21,31,13),(19,31,13)]:base.putpixel((x,y),v)
    expressions={
      'composed':[],
      'amused':[(17,23,3),(18,23,2),(19,23,2),(20,23,2),(21,22,1),(21,23,3)],
      'contempt':[(8,12,12),(9,12,12),(10,12,2),(19,12,12),(20,12,12),(21,12,2),(17,23,2),(18,23,2),(19,23,3),(20,23,3)],
      'anger':[(8,12,2),(9,12,12),(10,13,12),(11,13,12),(19,12,12),(20,11,12),(21,11,12),(16,23,1),(17,23,1),(18,23,1),(19,23,1),(20,23,2)],
      'surprise':[(8,11,12),(9,11,12),(10,11,2),(19,10,12),(20,10,12),(21,10,2),(9,13,11),(20,12,11),(17,23,12),(18,23,12),(19,23,1),(17,24,1),(18,24,1)]}
    out={}
    for key, edits in expressions.items():
        im=base.copy()
        for x,y,v in edits:im.putpixel((x,y),v)
        assert len(set(im.get_flattened_data()))<=15
        out[key]=im
    return out


def build_battle():
    donor=Image.open(SIREN)
    palette=donor.getpalette()
    result=donor.copy()
    hair={18:218,12:87,211:222,125:130,96:173,17:223,3:173,
          24:15,11:130,60:15,16:130,53:130,52:87,59:223,23:223}
    cloth={181:218,221:38,20:39,21:45,27:46,6:38,56:45,57:45,
           63:82,69:82,93:82,106:88,136:88,142:88,49:38,50:38,
           55:39,64:82,70:82,100:88,105:88,99:82,98:82,141:88,
           37:217,73:218,74:38,80:219,81:45,116:219,117:45,118:45,
           123:87,152:220,153:45,154:45,159:87,160:82,161:82,165:87,
           166:131,167:131,195:87,196:82,197:82,202:130,203:131,204:174,209:174,210:174}
    # Bounding boxes of each pose's native head/antennae, not a crop of the
    # sprite itself. Shorten the antennae beyond the head to small dark horns.
    heads=[(26,37,9),(28,39,10),(26,37,9),(28,39,10),(25,36,9),(29,40,10),
           (41,50,22),(11,21,21),(21,33,10),(31,42,10),(25,39,13),(27,41,13),
           (25,38,10),(28,41,11),(25,38,10),(28,41,11),(31,42,12),(21,33,11)]
    antenna={51,58,65,66,94,101,137,22,36,216}
    for i,(left,right,top) in enumerate(heads):
        frame=donor.crop((0,i*64,64,(i+1)*64)); out=frame.copy()
        for y in range(64):
            for x in range(64):
                v=frame.getpixel((x,y))
                if not v:continue
                if y<top+8 and (x<left-3 or x>right+3) and v in antenna|{13,217,218,219,24,45}:
                    # Do not touch the distant flowing hair in attack poses.
                    if (left-12<=x<=right+12) or y<top:
                        out.putpixel((x,y),0);continue
                shade=hair.get(v,cloth.get(v,v))
                if v in antenna and y<top+10:
                    shade=219 if v in (36,51,216) else 87
                elif v in antenna:
                    shade=223 if v in (65,66,101,137) else 130
                # The native green eyes sit on the face. Keep the gold small.
                if i%2==0 and left<=x<=right and top+6<=y<=top+14 and v in (6,181,20,221):
                    shade=23 if v in (6,20) else 218
                out.putpixel((x,y),shade)
        # Cover the light upper-leg fabric in upright poses with dark tights.
        if i not in (6,7,8,9,16,17):
            for y in range(43,58):
                for x in range(23,43):
                    v=frame.getpixel((x,y))
                    if v in (166,167,209,210,203,204,174,173,15,131,14,223):
                        out.putpixel((x,y),{15:130,209:87,210:87,173:87,223:87}.get(v,219))
        # The donor's fine antenna highlights can separate after shortening.
        # Remove the resulting disconnected dots without flattening its hair.
        remove_isolated_dots(out,4)
        result.paste(out,(0,i*64))
    assert result.getpalette()==palette and result.size==(64,1152)
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();out=a.out;out.mkdir(parents=True,exist_ok=True)
    walk=build_walk();walk.save(out/'unveiled.png');(out/'unveiled.tsv').write_bytes((SPR/'spr_129.tsv').read_bytes())
    faces=portraits()
    battle=build_battle();battle.save(out/'battle-study.png')
    donor=Image.open(SIREN)
    panel=Image.new('RGB',(960,520),'#373b47');draw=ImageDraw.Draw(panel)
    draw.text((12,8),'Native Siren donor vs Jezera battle study | no integration',fill='white')
    for row,(label,sheet) in enumerate([('Native Siren',donor),('Jezera',battle)]):
        draw.text((12,35+row*230),label,fill='white')
        for j,(i,pose) in enumerate([(0,'Idle front'),(1,'Idle rear'),(6,'Approach'),(8,'Strike'),(12,'Cast'),(16,'Reaction')]):
            f=sheet.crop((0,i*64,64,(i+1)*64));pic=rgba(f).resize((144,144),Image.Resampling.NEAREST)
            panel.paste(pic,(j*160+8,55+row*230),pic);draw.text((j*160+12,205+row*230),pose,fill='white')
    panel.save(out/'battle-comparison.png')
    for name,im in faces.items():im.save(out/f'portrait-{name}.png')
    canvas=Image.new('RGB',(800,710),'#373b47');d=ImageDraw.Draw(canvas)
    d.text((16,12),'JEZERA - unveiled native asset study | review only',fill='white')
    rows=[('Native Mia',Image.open(SPR/'spr_003.png')),('Native 129 (body)',Image.open(SPR/'spr_129.png')),('Native Menardi (hair)',Image.open(SPR/'spr_033.png')),('Jezera',walk)]
    for j,(name,sheet) in enumerate(rows):
        y=36+j*164;d.text((15,y+55),name,fill='white')
        for k in range(3):
            f=rgba(cell(sheet,k)).resize((160,160),Image.Resampling.NEAREST);canvas.paste(f,(190+k*185,y),f)
    canvas.save(out/'walking-comparison.png')
    canvas=Image.new('RGB',(800,350),'#373b47');d=ImageDraw.Draw(canvas);d.text((12,8),'Native portraits | original face proportions',fill='white')
    for j,(name,im) in enumerate([('Mia',Image.open(ICONS/'icon_03.png')),('Native 90',Image.open(ICONS/'icon_90.png')),('Jezera',faces['composed'])]):
        x=12+j*156;canvas.paste(im.convert('RGB').resize((128,128),Image.Resampling.NEAREST),(x,24));d.text((x,153),name,fill='white')
    for j,(name,im) in enumerate(faces.items()):
        x=12+j*156;canvas.paste(im.convert('RGB').resize((128,128),Image.Resampling.NEAREST),(x,189));d.text((x,320),name.capitalize(),fill='white')
    canvas.save(out/'portrait-comparison.png')
    anim=[]
    for i in [30,15,18,21,24,27]:
        panel=Image.new('RGB',(576,210),'#373b47');d=ImageDraw.Draw(panel)
        for k,name in enumerate(['Front','Profile','Rear']):
            d.text((k*192+12,10),name,fill='white');f=rgba(cell(walk,i+k)).resize((160,160),Image.Resampling.NEAREST);panel.paste(f,(k*192+16,28),f)
        anim.append(panel)
    anim[0].save(out/'walk.gif',save_all=True,append_images=anim[1:],duration=150,loop=0,disposal=2)
    report={'source_files':{str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [SPR/'spr_129.png',SPR/'spr_033.png',ICONS/'icon_90.png',SIREN]},'battle_frames':18,'frames':33,'native_palette':walk.getpalette()==Image.open(SPR/'spr_129.png').getpalette(),'portraits':{k:len(set(v.get_flattened_data())) for k,v in faces.items()},'production_integrated':False,'native_replay':False}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
