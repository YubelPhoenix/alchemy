"""Nereth variants: each creature's own shading kept, its colours moved onto ramps of the shared battle palette."""
import numpy as np
from PIL import Image,ImageDraw
M='games/tla/src/graphics/monster/'
pal=np.array(Image.open('games/tbs/src/system/memory/basic.png').getpalette()[:672]).reshape(-1,3).astype(float)
def hsv(rgb):
    im=Image.fromarray(np.uint8(rgb.reshape(1,-1,3))).convert('HSV'); return np.asarray(im).reshape(-1,3).astype(float)
PH=hsv(pal)
def ramp(stops,l):
    xs=np.linspace(0,255,len(stops)); s=np.array(stops,float); return np.stack([np.interp(l,xs,s[:,k]) for k in range(3)],-1)
R={'violet':[(16,8,32),(64,32,104),(136,88,184),(232,208,248)],'moon':[(24,16,48),(88,72,128),(176,160,208),(248,240,255)],
'teal':[(0,24,40),(0,80,104),(56,176,184),(208,255,248)],'ember':[(40,0,24),(136,16,56),(224,72,96),(255,208,184)],
'bone':[(40,32,48),(112,96,104),(192,176,168),(248,240,224)],'gold':[(48,24,16),(136,88,24),(224,176,64),(255,248,184)],'ink':[(8,8,16),(32,32,56),(72,72,112),(152,152,200)]}
def variant(name,rules,rest=None):
    """rules: (hue from, hue to, ramp) on 0..255 hue; greys use 'grey'"""
    im=Image.open(M+name+'.png'); a=np.asarray(im); lut=np.arange(256)
    for i in range(1,224):
        h,s,v=PH[i]; c=pal[i]; l=.3*c[0]+.59*c[1]+.11*c[2]; r=rest
        key='grey' if s<45 or v<30 else h
        for q in rules:
            if q[0]=='grey':
                if key=='grey': r=q[1]
            elif key!='grey' and (q[0]<=h<=q[1]): r=q[2]
        if r is None: continue
        t=ramp(R[r],np.array([min(255,l*.6+v*.45)]))[0]; lut[i]=1+np.argmin(((pal[1:224]-t)**2*(.3,.59,.11)).sum(1))
    out=Image.fromarray(lut[a].astype('uint8'),'P'); out.putpalette(im.getpalette()); return out
V=[('Dusk Jackal','jackal',[('grey','moon')],'ink'),('Moonwing','sea_dragon',[(100,200,'moon'),('grey','violet')],'violet'),('Crownless Guard','dark_knight',[('grey','violet'),(0,255,'gold')],None),
('Grave Scribe','dark_wizard',[(140,230,'ink'),('grey','bone')],'gold'),('Crystal Stinger','scorpion',[(0,45,'violet'),(200,255,'violet'),('grey','moon')],'teal'),
('Hollow Hydra','hydra',[(20,60,'bone')],'violet'),('Thornback','beast_lord',[(230,255,'ink'),(0,25,'ink'),(60,130,'violet')],'ember'),('Moonfall Dragon','gold_dragon',[(120,180,'violet'),(0,60,'moon')],'moon')]
if __name__=='__main__':
    o=Image.new('RGB',(4*300,2*300),(46,38,66)); d=ImageDraw.Draw(o)
    from PIL import ImageFont; f=ImageFont.load_default(20)
    for i,(n,src,rules,rest) in enumerate(V):
        x,y=i%4*300,i//4*300
        for k,(im,z,ox,oy) in enumerate(((Image.open(M+src+'.png'),1,4,4),(variant(src,rules,rest),4,24,10))):
            fr=im.crop((0,0,64,64)); m=Image.fromarray(np.uint8(np.asarray(fr)!=0)*255); o.paste(fr.convert('RGB').resize((64*z,64*z),0),(x+ox,y+oy),m.resize((64*z,64*z),0))
        d.text((x+150,y+282),n,fill='white',font=f,anchor='mm')
    o.save('/tmp/play/Nereth monsters.png')
