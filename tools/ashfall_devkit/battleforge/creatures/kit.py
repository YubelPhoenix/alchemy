import sys; sys.path.insert(0,__import__('os').path.dirname(__file__))
from parts import *; import variants as VV
from PIL import ImageFont
def cut(n,poly,neg=False):
    a=sp(n) if isinstance(n,str) else n.copy(); m=Image.new('L',(64,64)); ImageDraw.Draw(m).polygon(poly,fill=1); m=np.asarray(m)>0; a[m if neg else ~m]=0; return a
def at(a,dx,dy,flip=False):
    if flip: a=a[:,::-1]
    o=np.zeros_like(a); 
    for y,x in zip(*np.nonzero(a)):
        if 0<=y+dy<64 and 0<=x+dx<64: o[y+dy,x+dx]=a[y,x]
    return o
def stack(*L):
    o=np.zeros((64,64),'uint8')
    for l in L: o=np.where(l>0,l,o)
    return o
def rec(a,rules,rest=None):
    lut=np.arange(256)
    for i in range(1,224):
        h,s,v=VV.PH[i]; c=VV.pal[i]; l=.3*c[0]+.59*c[1]+.11*c[2]; r=rest; key=s<45 or v<30
        for q in rules:
            if q[0]=='grey': r=q[1] if key else r
            elif not key and q[0]<=h<=q[1]: r=q[2]
        if r: t=VV.ramp(VV.R[r],np.array([min(255,l*.6+v*.45)]))[0]; lut[i]=1+np.argmin(((VV.pal[1:224]-t)**2*(.3,.59,.11)).sum(1))
    return lut[a].astype('uint8')
wing=cut('blue_devil',[(0,12),(16,0),(24,0),(32,17),(27,21),(12,18)])
wl=at(wing,-4,7); wr=at(wing,6,5,True)
A0=(wl,wr,sp('dark_knight')); A=stack(rec(stack(wl,wr),[],'violet'),rec(sp('dark_knight'),[('grey','ink'),(0,255,'gold')]))
tor=cut('sword_maiden',[(14,8),(60,8),(60,40),(46,40),(41,46),(24,46),(22,40),(14,47)])
sc=sp('scorpion'); sc_=at(sc,-3,0); tor_=at(tor,8,2)
fr=cut(sc,[(20,43),(63,41),(63,63),(20,63)]); fr=at(fr,-3,0)
B0=(sc_,tor_,fr); B=stack(rec(sc_,[],'teal'),rec(tor_,[(200,255,'violet'),(0,20,'violet'),('grey','moon')]),rec(fr,[],'teal'))
sk=cut('skull_mage',[(26,20),(43,20),(43,31),(40,36),(28,36),(26,28)])
body=cut('hydra',[(15,0),(36,0),(36,19),(28,19),(24,17),(15,12)],True); body=cut(body,[(5,8),(24,17),(25,24),(22,33),(12,31),(5,24)],True); body=cut(body,[(34,12),(63,12),(63,40),(38,38),(33,27)],True)
neck=cut('hydra',[(22,20),(27,20),(28,34),(22,34)])
bb=np.zeros((64,64),'uint8')
def seg(a,x0,y0,x1,y1,w,cols):
    for t in np.linspace(0,1,60):
        cx=x0+(x1-x0)*t; cy=y0+(y1-y0)*t
        for k in range(-w,w+1):
            X=int(round(cx+k)); Y=int(round(cy)); 
            if 0<=X<64 and 0<=Y<64: a[Y,X]=cols[min(len(cols)-1,(k+w)*len(cols)//(2*w+1))]
yel=[int(body[38,x]) for x in (22,24,27,30,32)]
yel=[c if c else int(body[42,26]) for c in yel]
seg(bb,14,32,13,25,2,yel); seg(bb,26,24,26,14,3,yel); seg(bb,33,30,43,24,2,yel)
s1=at(sk,-20,0); s2=at(sk,-7,-16); s3=at(sk,10,1)
C0=(bb,body,s1,s2,s3); C=stack(rec(stack(bb,body),[],'violet'),rec(stack(s1,s2,s3),[('grey','bone'),(5,40,'bone')]))
bl=cut('beast_lord',[(0,8),(23,8),(20,27),(0,28)],True); tl=cut('scorpion',[(9,12),(40,12),(40,30),(24,30),(24,44),(9,44)]); tl=at(tl,-6,-4)
D0=(tl,bl); D_=stack(rec(tl,[(180,220,'teal')],'ember'),rec(bl,[(230,255,'ink'),(0,25,'ink'),(60,130,'violet')],'ember'))
L=[('Winged Sentinel',A0,A,'dark knight + dragon wings'),('Stinger Queen',B0,B,'scythe maiden + scorpion'),('Bonehead Hydra',C0,C,'hydra + skull mage'),('Stingback',D0,D_,'horned beast + scorpion tail')]
if __name__=='__main__':
    o=Image.new('RGB',(4*340,510),(46,38,66)); d=ImageDraw.Draw(o)
    for i,(n,raw,fin,t) in enumerate(L):
        x=i*340; show(o,fin,x+10,4,5); show(o,stack(*raw),x+106,370,2); d.text((x+170,338),n,fill='white',font=ImageFont.load_default(22),anchor='mm'); d.text((x+170,360),t,fill=(190,180,215),font=ImageFont.load_default(15),anchor='mm')
    o.save('/tmp/play/Combined enemies.png')
