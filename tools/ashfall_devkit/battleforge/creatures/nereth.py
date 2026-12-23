import sys; sys.path.insert(0,__import__('os').path.dirname(__file__))
from parts import *; import variants as VV
from PIL import ImageFont
VV.R.update(oldgold=[(32,20,24),(96,64,40),(160,120,64),(232,208,136)],royal=[(20,10,36),(52,26,80),(96,56,128),(152,112,176)],bonec=[(48,36,48),(120,100,100),(200,180,152),(248,240,216)],
 fur=[(48,40,64),(120,108,132),(192,180,196),(248,244,248)],flesh=[(80,56,72),(152,104,120),(208,160,168),(248,216,216)],leather=[(24,16,24),(64,44,48),(112,80,72),(168,136,112)],steel=[(24,24,40),(72,76,96),(136,144,160),(216,224,232)],
 stone=[(40,36,56),(104,100,124),(168,164,184),(236,236,244)],cry=[(24,40,80),(64,120,168),(144,208,224),(240,255,255)],membrane=[(56,28,56),(112,64,96),(168,112,136),(224,176,184)])
def near(c): return 1+int(np.argmin(((VV.pal[1:224]-np.array(c))**2*(.3,.59,.11)).sum(1)))
def rc(r,l): return near(VV.ramp(VV.R[r],np.array([cl(l)]))[0])
cl=lambda l:max(0,min(255,l))
def recol(a,f):
    """f(x,y,h,s,v,l) -> (ramp, light) or None"""
    o=a.copy()
    for y,x in zip(*np.nonzero(a)):
        i=a[y,x]; h,s,v=VV.PH[i]; c=VV.pal[i]; l=.3*c[0]+.59*c[1]+.11*c[2]; q=f(x,y,h,s,v,l*.55+v*.45)
        if q: o[y,x]=rc(*q)
    return o
rng=np.random.RandomState(4)
def cape(xl,xr,y0,y1,lean,flare,ramp='royal'):
    a=np.zeros((64,64),'uint8'); hem=rng.randint(0,7,40)
    for y in range(y0,64):
        t=(y-y0)/(y1-y0); L=xl-lean*t**1.3; R=xr+flare*t
        for x in range(int(L),int(R)+1):
            if y>y1-hem[int((x-L)//3)%40]-(abs(((x-L)%6)-3)): continue
            u=(x-L)/max(1,R-L); f=np.sin(u*13+t*2.2); l=150+75*f-50*t-(40 if u>.8 else 0)+(35 if t<.12 else 0); edge=x in(int(L),int(R))
            if 0<=x<64: a[y,x]=rc(ramp,l*.45 if edge else l)
    return a
def stack(*L):
    o=np.zeros((64,64),'uint8')
    for l in L: o=np.where(l>0,l,o)
    return o
# 1. the old kings' guard: same post, long dead
sk=sp('skeleton')
def f1(x,y,h,s,v,l):
    if 26<=x<=36 and 37<=y<=52 and s<130 and x<=35: return 'royal',l*.8          # loincloth in the court's violet
    if y<37 and 24<=x<=41 and s<110 and l>40: return 'bonec',l*.95
    if s>120 and v>120: return 'oldgold',l*.85
    if x>=46 and 38<=y: return 'steel',l*.95
    if s<60: return ('steel',l*.8)
    return 'leather' if l<120 else 'bonec',l*.9
g=recol(sk,f1); helm=np.zeros((64,64),'uint8')
for y in range(4,16):
    for x in range(26,44):
        e=((x-34.3)/6.6)**2+((y-13.5)/8)**2
        if e<1 and y<=12: helm[y,x]=rc('steel',225-150*e-(x-30)*7)
        if y in(12,13) and 27<=x<=41: helm[y,x]=rc('oldgold',220-abs(x-32)*14-(y-12)*70)
for y in range(12,20):                                             # cheek guard at the back
    for x in range(27,30): helm[y,x]=rc('steel',120-(y-12)*8-(29-x)*20)
for k in range(17):                                                # a plume, mostly gone
    x=int(33-k*.75); y=int(5-2.2*np.sin(k/16*3.1)+k*.42)
    for j in range(3 if k%4 else 1): helm[max(0,y+j),x]=rc('royal',210-j*60-k*5)
A=stack(cape(22,42,20,58,12,7),g,helm)
# 2. the court's recorder: robe faded, hem worn through, rolls still at the belt
w=sp('dark_wizard')
def f2(x,y,h,s,v,l):
    if y<20 and x<21: return 'cry',l
    if 150<h<215 and s>90: return 'royal',l*1.05+18
    if h<50 and s>60: return 'oldgold' if y>27 and x>18 and x<47 else 'bonec',l*.9
    if s<60: return 'bonec',l
b=recol(w,f2)
for x in range(20,48):
    c=int([0,2,5,3,1,4,6,2][(x//2)%8]); 
    if c: b[62-c:,x]=0
for (x0,y0) in ((25,43),(31,45)):
    for y in range(4):
        for x in range(7-1): b[y0+y,x0+x]=rc('bonec',[230,250,190,120][y]-(60 if x in(0,5) else 0))
    b[y0:y0+4,x0+3]=rc('flesh',70)
B=b
# 3. pale jackal: an animal that never saw a sun. No colour in the coat, clouded eyes, bare pink skin
j=sp('jackal')
def f3(x,y,h,s,v,l):
    if 120<h<150 and s>90: return 'stone',255
    if (h>235 or h<8) and s>90 and x>44: return 'flesh',l*1.1
    if x>47 and y>44 and l<90: return 'flesh',l*1.3
    if s<60: return 'flesh' if y>46 else 'fur',l*.9
    return 'fur',l*1.25+12-(30 if y<38 and x<40 and (y+x)%5==0 else 0)
C=recol(j,f3)
for (x,y) in ((38,29),(39,30),(48,29),(48,30)): C[y,x]=rc('flesh',170)
# 4. roof drake: roosts in the crystal roof. stone hide, thin wings, crystal horns, blind
dr=sp('gold_dragon')
def f4(x,y,h,s,v,l):
    if x>42 and 27<=y<=36 and (h>190) : return 'flesh',l*1.2
    if (x>=47 and y<=19) or (x>=39 and y<=17 and x-39>=(y-12)*1.2): return 'cry',l*1.15
    if 52<=x<=55 and 23<=y<=25: return 'cry',255
    if 34<=x<=46 and 20<=y<=27 and 120<h<190: return 'stone',l*.8
    if x>44 and h>235 or (h<14 and x>44): return 'stone',l*1.1
    if 120<h<190 and y<32: return 'membrane',l*1.05
    if 120<h<190: return 'cry',l
    if y<18 and x<44: return 'stone',l*.8
    return 'stone',l*1.02-8
E_=recol(dr,f4)
L=[('Tomb Guard',sk,A,"The first kings' soldier.","Dead, and still at his post."),('Court Recorder',w,B,'Wrote down what the crown','wanted. Buried with the rolls.'),('Pale Jackal',j,C,'Never saw a sun: white coat,','clouded eyes, bare pink skin.'),('Roof Drake',dr,E_,'Roosts in the crystal roof.','Stone hide, crystal horns, blind.')]
if __name__=='__main__':
    o=Image.new('RGB',(4*340,790),(46,38,66)); d=ImageDraw.Draw(o); F=ImageFont.load_default
    for i,(n,raw,fin,t,u) in enumerate(L):
        x=i*340; show(o,fin,x+10,6,5); d.text((x+170,342),n,fill='white',font=F(23),anchor='mm')
        for k,q in enumerate((t,u)): d.text((x+170,370+k*22),q,fill=(200,190,222),font=F(16),anchor='mm')
    bg=Image.open('games/tbs/src/graphics/battle_bg/nereth_ground.png').convert('RGB'); hall=Image.open('games/tbs/src/graphics/battle_bg/sol_sanctum.png').convert('RGB')
    for k,(b,pair) in enumerate(((hall,(A,B)),(bg,(C,E_)))):
        c=b.copy(); dd=ImageDraw.Draw(c)
        for m,a in enumerate(pair):
            x,y=(46,42) if m==0 else (118,34); ys,xs=np.nonzero(a); dd.ellipse((x+xs.min()+4,y+ys.max()-3,x+xs.max()-4,y+ys.max()+3),fill=(8,8,12)); show(c,a,x,y,1)
        o.paste(c.resize((656,308),0),(16+k*672,440))
    d.text((680,770),'Art test on the real battle backdrops (not in the game yet)',fill=(200,190,222),font=F(16),anchor='mm')
    o.save('/tmp/play/Nereth enemies redone.png')
