import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from nereth import *
def big(a,s): 
    n=int(a.shape[0]*s); return np.asarray(Image.fromarray(a).resize((n,n),0))
def ride(mount,ms,rider,rs,seat,hip,far,over=()):
    """rider's hip on the mount's seat; `far` = polygon of the leg behind the mount; `over` = mount parts in front of the rider"""
    W=132; o=np.zeros((W,W),'uint8'); m=big(mount,ms); mx,my=(W-m.shape[1])//2,W-m.shape[0]-2
    def put(a,x,y):
        h,w=a.shape; ys,xs=np.nonzero(a); k=(ys+y>=0)&(ys+y<W)&(xs+x>=0)&(xs+x<W); o[ys[k]+y,xs[k]+x]=a[ys[k],xs[k]]
    im=Image.new('L',(64,64)); ImageDraw.Draw(im).polygon(far,fill=1); f=np.asarray(im)>0
    back=np.where(f,rider,0); front=np.where(f,0,rider); q=(int(mx+seat[0]*ms-hip[0]*rs),int(my+seat[1]*ms-hip[1]*rs))
    put(big(back,rs),*q); put(m,mx,my); put(big(front,rs),*q)
    if over:
        im=Image.new('L',(64,64)); ImageDraw.Draw(im).polygon(over,fill=1); put(big(np.where(np.asarray(im)>0,mount,0),ms),mx,my)
    return o
K=sp('sword_maiden',6)[:,::-1].copy(); w4=sp('sea_dragon',4); w2=sp('sea_dragon',2)
FAR=[(17,51),(28,51),(28,63),(17,63)]
A=ride(w4,1.75,K,1.0,(30,25),(31,50),FAR,[(34,6),(43,20),(40,34),(63,40),(63,0)])
def pale(x,y,h,s,v,l):
    if y<24 and x<48 and (h<25 or h>235): return 'cry',l*1.05
    if x>=42 and 20<=y<=34 and 100<h<180: return 'stone',min(255,l*1.25)
    if y>38 and (h<25 or h>235) and x<48: return 'leather',l*1.1
    if h<25 or h>235: return 'membrane',l*1.0
    if 25<=h<100 and s>70 and y>26: return 'membrane',l*1.1
    return 'stone',l*1.02
Bm=recol(w4,pale); B=ride(Bm,1.75,K,1.0,(30,25),(31,50),FAR,[(34,6),(43,20),(40,34),(63,40),(63,0)])
for b in (A,B): pass
o=Image.new('RGB',(1000,1000),(46,38,66)); d=ImageDraw.Draw(o); F=ImageFont.load_default
for i,(a,t) in enumerate(((A,'Karst on a Lost Age wyvern'),(B,'The same rider on a pale Nereth wyvern'))):
    ys,xs=np.nonzero(a); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; show(o,a,30+i*490,20,4); d.text((250+i*490,425),t,fill='white',font=F(19),anchor='mm')
bg=Image.open('games/tbs/src/graphics/battle_bg/nereth_ground.png').convert('RGB'); c=bg.copy(); ImageDraw.Draw(c).ellipse((32,101,92,110),fill=(8,8,14))
def shw(o,a,x,y,s):
    n=int(a.shape[0]*s); im=Image.fromarray(a).resize((n,n),0); b=np.asarray(im); o.paste(Image.fromarray(PAL[b]),(x,y),Image.fromarray(np.uint8(b>0)*255))
shw(c,B,6,-8,.86)
arr=np.asarray(c.crop((8,0,248,120))).copy(); P=np.asarray(Image.open('/tmp/play/bd_M.png').convert('RGB').crop((0,16,240,136))); arr[45:,122:]=P[45:,122:]
o.paste(Image.fromarray(arr).resize((960,480),0),(20,460)); d.text((500,970),'Art test beside the real party (not in the game)',fill=(200,190,222),font=F(18),anchor='mm')
o.save('/tmp/play/Karst rider.png')
