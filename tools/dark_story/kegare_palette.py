"""Kegare-only indexed recolor: preserve the shared native sprite palette.

The approved idle mask comes from the owner's actual pixel preview. Other
poses use manually bounded clothing regions; skin, hair, blades and effect
pixels are excluded from the palette ramp. No geometry or animation changes.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[2]
# Dark cloth ramp and restrained native violet ramp, using existing indices.
CLOTH={13:1,14:217,15:219,87:1,130:217,173:13,219:1,220:1,222:1,223:218,172:218,179:219,208:218,214:219,215:219,209:219}
VIOLET={37:37,43:37,79:74,80:74,85:80,86:80,115:74,116:80,121:80,122:80,123:80,124:117,128:80,129:117,151:74,157:80,158:80,159:80,163:80,164:117,165:117,166:117,167:123,170:117,171:123,177:123,178:123,194:80,200:117,201:117,206:117,207:123,213:123}
GOLD={4:59,23:58,29:58,30:59,51:51,52:52,58:52,59:58,65:59,72:59,94:52,95:58,101:58}
# Polygon coordinates in original 64-pixel frames: no blade or facial pixels.
BODY={2:[(3,34),(24,30),(31,28),(39,34),(44,40),(39,49),(39,59),(26,63),(17,63),(15,49),(10,46),(3,42)],
4:[(15,32),(23,34),(30,33),(39,34),(43,38),(46,40),(48,44),(58,51),(58,57),(45,57),(44,63),(37,63),(33,56),(28,57),(22,59),(19,63),(17,63),(18,55),(26,49),(30,45),(27,40),(15,40)],
5:[(19,31),(33,31),(38,29),(47,26),(48,31),(41,37),(43,44),(39,48),(36,51),(37,63),(19,63),(18,57),(19,47),(17,37)],
6:[(5,35),(18,32),(25,26),(33,25),(39,26),(43,30),(39,34),(37,39),(40,43),(41,48),(43,51),(36,54),(37,63),(27,63),(24,55),(18,55),(18,49),(24,43),(23,38),(16,39),(8,39),(5,38)],
8:[(25,27),(35,25),(40,23),(42,28),(40,33),(36,36),(38,42),(43,49),(43,52),(37,53),(37,63),(29,63),(27,56),(23,58),(22,51),(14,50),(10,47),(14,41),(20,38),(23,33)]}

def poly(size, points):
    m=Image.new('1',(size,size));ImageDraw.Draw(m).polygon(points,fill=1);return np.array(m,dtype=bool)

def remap(frame,mask,ramp):
    out=frame.copy()
    for old,new in ramp.items():out[mask&(frame==old)]=new
    return out

def as_image(source, pixels):
    old=np.array(source)
    assert np.array_equal(old==0,pixels==0)
    assert pixels.max()<=223
    result=Image.fromarray(pixels,'P');result.putpalette(source.getpalette());return result

# R505: corrective local masks, reviewed against the native indexed sheet.
# Coordinates are original 64x64 frame pixels, not enlarged preview pixels.
# Preserve green/teal hair except explicit ribbon areas; sword and face excluded.
RIBBON_REGIONS={
 0:[[(22,8),(29,8),(30,12),(24,15),(21,12)],[(31,8),(35,8),(36,12),(32,13)]],
 2:[[(32,16),(38,16),(39,18),(36,19),(32,18)],[(40,16),(43,17),(43,19),(40,19)]],
 4:[[(39,23),(44,24),(48,25),(48,27),(44,28),(39,26)],[(50,22),(52,23),(54,25),(52,28),(50,27)]],
 5:[[(21,16),(24,16),(27,17),(26,19),(22,19)],[(29,16),(32,16),(33,18),(32,20),(29,19)]],
 6:[[(29,9),(35,9),(38,11),(37,14),(33,15),(29,13)],[(38,9),(41,10),(41,13),(39,14)]],
 8:[[(17,12),(21,12),(23,14),(23,17),(20,16),(18,14)]],
 10:[[(22,7),(29,7),(30,11),(25,14),(22,11)],[(31,7),(35,7),(36,11),(32,12)]]}
FABRIC_REGIONS={
 0:[[(20,24),(24,24),(24,27),(20,27)]],
 2:[[(4,33),(9,32),(9,35),(4,35)],[(25,27),(30,27),(32,29),(30,31),(25,31)]],
 4:[[(22,32),(33,32),(36,34),(33,36),(22,35)],[(48,37),(51,37),(55,40),(56,44),(53,45),(49,43)],[(35,33),(41,31),(43,34),(41,36),(36,36)]],
 5:[[(20,29),(26,30),(32,30),(34,31),(32,35),(22,35),(20,32)],[(42,43),(44,43),(46,45),(44,47),(42,46)]],
 6:[[(23,23),(28,22),(29,25),(25,28),(22,27)],[(4,34),(12,33),(14,35),(6,36)],[(40,47),(44,47),(45,51),(42,53),(39,52)]],
 8:[[(24,22),(30,23),(32,25),(29,28),(26,31),(23,33),(20,32),(21,27)],[(34,19),(39,19),(41,22),(40,25),(37,25),(34,23)],[(20,34),(23,34),(23,38),(19,40),(13,45),(9,45),(11,42),(16,38)],[(10,43),(14,43),(14,47),(10,47)]],
 10:[[(20,24),(24,23),(27,23),(28,25),(23,27),(20,27)]]}
# Neutral/near-white ribbon shades become charcoal, with subdued violet edging.
RIBBON_FIX={14:218,15:219,87:217,130:218,172:219,173:219,179:219,208:219,209:219,210:219,213:219,214:219,215:219,222:218,223:219,128:80,129:80,170:117,171:117,165:117,207:117}
FABRIC_FIX={43:37,79:74,85:80,86:80,121:80,122:80,128:80,129:80,165:117,170:117,171:117,172:123,207:123,208:123,209:123,210:123,213:123,214:123,215:123}
def finish_battle_pose(frame,pose):
    out=frame.copy()
    for regions,ramp in ((RIBBON_REGIONS,RIBBON_FIX),(FABRIC_REGIONS,FABRIC_FIX)):
        for points in regions.get(pose,[]):
            mask=poly(64,points)
            out[mask]=remap(out,mask,ramp)[mask]
    return out

# R505 author-approved black hair. Native shared palette remains immutable.
HAIR={181:217,49:218,6:218,43:218,85:13,86:13,91:219,92:219,93:219,128:219,129:220,134:220,135:220,136:87,170:220,171:220,172:87,177:87,178:87,213:87,214:87,215:87,208:87,206:220,207:87}
# Remaining blue garment shades use the restrained violet ramp; teal hair
# is mapped separately, and the original pale weapon/effect indices remain.
BLUE_FINISH={79:74,115:74,116:80,121:80,122:80,151:74,157:80,158:80,159:80,163:80,164:117,165:117,166:117,170:117,171:123,177:123,178:123,194:80,195:117,200:117,201:117,206:117,207:123,213:123,214:123,215:123}

def black_hair(frame, original, size, pose):
    yy,xx=np.indices(frame.shape)
    if size==64:
        # Protect the sword (including its cool edge pixels) and the large
        # pale damage-pose effect; hair is localized to the upper silhouette.
        head={0:(17,38,7,30),2:(23,49,12,34),4:(21,58,18,37),5:(15,35,12,36),6:(19,45,6,29),8:(8,43,9,38),10:(17,38,6,30)}[pose]
        l,r,t,b=head; hair=(xx>=l)&(xx<=r)&(yy>=t)&(yy<=b)
        fabric=poly(64,BODY[pose]) if pose in BODY else (yy>=25)&(xx>=17)&(xx<=41)
        out=remap(frame,fabric & ~hair,BLUE_FINISH)
        # Use original teal indices, including ones missed by old clothing masks.
        for i,j in HAIR.items(): out[hair & (original==i)]=j
        for i,j in HAIR.items(): out[out==i]=j
        return out
    # Field head and long back hair; preserve held effects outside body.
    hair=(yy<=21)
    if pose==75: hair=(xx<=17)
    if pose==76: hair=(yy<=23)
    out=remap(frame,np.ones(frame.shape,dtype=bool),HAIR|BLUE_FINISH)
    for i,j in HAIR.items(): out[hair & (original==i)]=j
    out=remap(out,hair,{15:219,14:218,173:219,130:218,223:219,222:218,179:219})
    return out

# R506 antique-gold accents on the existing shared palette. Preserve cool
# weapon edge colors, and restore small original eye regions independently.
ANTIQUE_GOLD={37:36,74:211,80:51,117:52,123:59}
BLADE_REGIONS={0:[(38,28),(53,10),(56,11),(42,30)],2:[(43,34),(56,28),(58,29),(44,37)],4:[(4,13),(6,13),(19,29),(17,31)],5:[(48,30),(63,12),(63,17),(50,32)],6:[(42,40),(63,53),(63,56),(42,44)],8:[],10:[(38,27),(53,9),(56,10),(42,29)]}
# Pixel coordinates of the visible iris/eye lines in the 64px donor poses.
# R507: complete visible eye clusters, including sclera and iris highlights.
# Pose 10 is the breathing frame (two pixels above pose 0). Rear slash (5)
# and damage (8) hide the eyes; do not paint imaginary eyes over their hair.
EYE_PIXELS={
 0:[(28,y) for y in range(17,21)]+[(x,y) for x in (31,32,33) for y in range(17,21)],
 2:[(x,y) for x in (41,42) for y in range(24,27)],
 4:[(x,y) for x in (44,45,46) for y in range(34,37)],
 5:[],
 6:[(x,y) for x in (37,38) for y in range(21,24)]+[(34,20),(34,21)],
 8:[],
}
EYE_PIXELS[10]=[(x,y-2) for x,y in EYE_PIXELS[0]]

def gold_battle(frame, original, pose):
    blade=poly(64,BLADE_REGIONS[pose]) if BLADE_REGIONS[pose] else np.zeros(frame.shape,dtype=bool)
    out=remap(frame,~blade,ANTIQUE_GOLD)
    for x,y in EYE_PIXELS[pose]:
        out[y,x]=original[y,x]
    return out

def gold_field(frame):
    out=remap(frame,np.ones(frame.shape,dtype=bool),ANTIQUE_GOLD)
    # Preexisting saturated red iris index: restore a readable teal accent.
    return remap(out,np.ones(out.shape,dtype=bool),{31:86,12:43})

def portrait(source):
    # The independent 4bpp mug has 15 visible colors. Allocate three hair
    # shades and three eye shades instead of recoloring the shared indices.
    original=np.array(source); a=original.copy(); yy,xx=np.indices(a.shape)
    eyes=((yy>=15)&(yy<=18)&(((xx>=8)&(xx<=11))|((xx>=17)&(xx<=21))))
    for i,j in {5:9,7:9,8:10,9:10,10:11,11:11}.items():
        a[(original==i)&~eyes]=j
    for i,j in {5:5,7:7,8:7,9:8,10:8,11:8}.items():
        a[(original==i)&eyes]=j
    a[(original==15)&((yy<9)|(yy>=27))]=11
    p=source.getpalette()
    for i,c in {5:(24,64,48),7:(0,96,96),8:(112,184,168),9:(24,24,32),10:(48,48,56),11:(88,88,96),12:(232,200,112),13:(176,136,56),14:(88,104,120)}.items():
        p[i*3:i*3+3]=c
    im=Image.fromarray(a,'P');im.putpalette(p);im.info.update(source.info);return im

def battle(source):
    a=np.array(source); assert a.shape==(768,64)
    out=a.copy(); idle=np.array(Image.open(ROOT/'assets/kegare/approved_native_idle_mask.png'))
    for n in range(12):
        f=a[n*64:(n+1)*64]; k=n if n==5 else n-n%2
        if k==0:
            r=np.where(idle!=0,idle,f)
        elif k==10:
            # Breathing pose has a one-pixel vertical bob; transfer the approved
            # per-pixel mask only when the corresponding original index matches.
            base=a[:64]; best=max(range(-2,3),key=lambda d: np.sum((f==np.roll(base,d,axis=0))&(f!=0)))
            shifted=np.roll(idle,best,axis=0); old=np.roll(base,best,axis=0)
            r=remap(f,poly(64,[(20,25),(37,25),(40,37),(41,50),(38,63),(20,63),(19,44),(18,32)]),CLOTH|VIOLET|GOLD)
            same=f==old;r[same]=f[same];r[same&(shifted!=0)]=shifted[same&(shifted!=0)]
        else:
            mask=poly(64,BODY[k])
            yy,xx=np.indices(f.shape)
            if k==2: mask |= (yy>=48)&(xx>=15)&(xx<=42)
            if k==4: mask |= (yy>=45)&(xx>=14)&(xx<=62)
            if k==5: mask |= (yy>=49)&(xx>=15)&(xx<=40)
            if k==6: mask |= (yy>=46)&(xx>=18)&(xx<=41)
            if k==8: mask |= (yy>=48)&(xx>=18)&(xx<=43)
            r=remap(f,mask,CLOTH|VIOLET|GOLD)
        # The white head ribbons in the approved idle are charcoal. Apply
        # the same neutral-only ramp to ribbons in their authored positions.
        bows={2:[(30,14),(43,14),(43,20),(30,20)],4:[(39,23),(52,23),(52,29),(39,29)],5:[(20,16),(34,16),(34,22),(20,22)],6:[(28,9),(41,9),(41,16),(28,16)],8:[(16,12),(23,12),(23,17),(16,17)],10:[(22,8),(36,8),(36,16),(22,16)]}
        if k in bows:
            bm=poly(64,bows[k]); ribbon={i:j for i,j in CLOTH.items() if i in (13,14,15,130,173,179,219,220,222,223)}
            for i,j in ribbon.items(): r[bm&(f==i)]=j
        out[n*64:(n+1)*64]=gold_battle(black_hair(finish_battle_pose(r,k),f,64,k),f,k)
    return as_image(source,out)

def field(source):
    a=np.array(source); assert a.shape==(77*32,32); out=a.copy()
    for n in range(77):
        f=a[n*32:(n+1)*32]; direction=n%5
        # South/front, side, and back silhouettes have different hair lengths.
        if n==75: mask=poly(32,[(13,21),(18,19),(28,20),(31,21),(31,28),(20,30),(14,28)])
        elif n==76: mask=poly(32,[(13,17),(21,17),(23,19),(24,30),(10,31),(10,22)])
        elif direction==4: mask=poly(32,[(10,19),(14,19),(16,21),(18,19),(22,19),(24,30),(8,31),(8,22)])
        elif direction in (1,2): mask=poly(32,[(11,17),(20,16),(22,19),(22,30),(9,31),(9,22)])
        else: mask=poly(32,[(10,17),(20,17),(22,19),(23,30),(8,31),(8,22)])
        # Do not recolor face or hands; gold/skin colors are shared in 32px art.
        # Held effects extend past the torso and are outside the mask.
        out[n*32:(n+1)*32]=gold_field(black_hair(remap(f,mask,CLOTH|VIOLET),f,32,n))
    return as_image(source,out)

if __name__ == "__main__":
    source=Image.open(ROOT/"assets/kegare/field_source.png")
    result=field(source)
    dest=ROOT/"games/tbs/src/graphics/sprite/spr_095.png"
    with Image.open(dest) as reviewed:
        assert reviewed.mode=="P" and reviewed.tobytes()==result.tobytes(), "field sprite differs from reviewed sheet"
    print("Kegare field sheet reproducible: 77 indexed frames")
