"""Vaelen's guard: four women, all human, all with swords, no two in the same stance (the author, 25 December 2026: "you have to use golden sun assets").
Nothing here is drawn: every figure, head, shield and sword is lifted from a real battle sprite, fitted together and moved onto other colours.      guards.py SHEET.png"""
import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from palettes import *
VV.R.update(blue=[(16,16,56),(32,56,128),(64,112,192),(168,208,248)],raven=[(8,8,24),(40,36,64),(72,68,108),(136,136,176)],skin=[(96,56,56),(176,120,104),(232,184,152),(255,232,208)],silver=[(32,32,56),(88,96,128),(152,164,192),(240,248,255)],navy=[(8,8,24),(28,32,64),(56,64,104),(112,124,168)],
 blade=[(24,32,56),(104,120,152),(200,216,232),(255,255,255)],iron=[(24,24,32),(72,72,84),(136,136,148),(216,216,224)],plum=[(24,8,40),(72,32,96),(128,72,152),(200,152,216)],moss=[(8,24,24),(24,72,64),(56,128,104),(152,208,176)],cream=[(72,56,72),(152,136,144),(216,204,200),(255,252,240)],
 chestnut=[(32,16,16),(88,48,32),(144,88,48),(216,152,96)],straw=[(64,40,24),(144,104,48),(208,168,88),(248,232,160)],gold2=[(72,40,24),(168,104,32),(240,192,64),(255,248,176)],rust=[(40,8,16),(112,32,40),(176,64,56),(240,152,120)])
def wipe(a,*polys):
    m=Image.new('L',(64,64)); d=ImageDraw.Draw(m)
    for p in polys: d.polygon(p,fill=1)
    a=a.copy(); a[np.asarray(m)>0]=0; return a
def only(a,*polys): b=wipe(a,*polys); o=a.copy(); o[b>0]=0; return o
def at(a,dx,dy,flip=False):
    a=a[:,::-1] if flip else a; o=np.zeros_like(a); y,x=np.nonzero(a); y2,x2=y+dy,x+dx; m=(y2>=0)&(y2<64)&(x2>=0)&(x2<64); o[y2[m],x2[m]]=a[y[m],x[m]]; return o
def paint(a,f,rounds=2):
    """As recol, but a dot that has been given another colour than nearly all its neighbours goes with them: the originals mix hues within one cloth. Black outlines stay."""
    k={}; L={}
    for y,x in zip(*np.nonzero(a)):
        i=a[y,x]
        if i>223: continue
        h,s,v=VV.PH[i]; c=VV.pal[i]; l=(.3*c[0]+.59*c[1]+.11*c[2])*.55+v*.45; q=f(x,y,h,s,v,l); k[y,x]=q[0] if q else '='; L[y,x]=(q[1] if q else l,l)
    for _ in range(rounds):
        n=dict(k)
        for (y,x),c in k.items():
            near_=[k[p] for p in ((y+j,x+i) for j in (-1,0,1) for i in (-1,0,1) if i or j) if p in k]; best=max(set(near_),key=near_.count) if near_ else c
            if best!=c and near_.count(c)<=1 and near_.count(best)>=4: n[y,x]=best
        k=n
    o=a.copy()
    for (y,x),c in k.items():
        if c!='=': o[y,x]=rc(c,L[y,x][0])
        elif f(x,y,*VV.PH[a[y,x]],L[y,x][1]): o[y,x]=rc('skin',L[y,x][1])
    return o
P=lambda *v:list(zip(v[::2],v[1::2]))
steel=lambda a:recol(a,lambda x,y,h,s,v,l:('blade',l*1.1+12))
def broad():                                                         # Saturos's sword, its red gone to steel, its guard kept
    return recol(only(sp('saturos',0),P(0,40,20,36,27,36,28,51,24,51,20,48,4,62,0,62)),lambda x,y,h,s,v,l:('gold2',l) if x>=20 and 20<=h<=50 and s>90 else ('blade',l*1.15+20))
def katana(): return steel(only(sp('swordsman',0),P(42,30,43,24,49,10,54,10,54,14,47,29)))
def arming(): return steel(only(sp('red_warrior',0),P(0,46,15,34,17,41,6,51,0,51)))
def orla():
    a=wipe(sp('sword_girl',0),P(48,37,50,30,62,28,62,36,53,39,50,40),P(27,26,32,26,32,34,27,31))
    def f(x,y,h,s,v,l):
        if y<=27 and (h<=30 or h>=235) and v<190 and not(35<=x<=41 and 17<=y<=26): return 'raven',l*1.1
        if y<=27: return ('skin',l) if v>120 and h<50 else None
        if 60<=h<=130 and s>60: return 'blue',l*1.05
        if 130<=h<=185 and s>90: return 'silver',l*1.5+50
        if (h<=12 or h>=240) and s>110: return 'silver',l*1.15+50
        if y>=28 and y<=34 and s>60 and h<60 and v<120: return 'silver',l
        if 30<=h<=60 and s>120 and (y>40 or y<34): return 'silver',l
        if y>=44: return 'navy',l*1.1+18
        return ('skin',l) if v>150 and h<40 else None
    b=at(paint(a,f),-14,0); w=at(broad(),0,0,True); return stack(at(w,-2,-1),b)
def halda():
    a=wipe(sp('white_knight',0),P(5,0,40,0,40,21,30,24,24,18,5,14),P(0,24,18,24,18,32,0,34),P(37,10,63,10,63,24,37,24))
    head=only(sp('sword_maiden',0),P(22,8,40,8,41,20,38,27,24,27,22,20))
    head=paint(head,lambda x,y,h,s,v,l:('skin',l*.9+36) if 28<=x<=35 and 18<=y<=25 and v>165 else ('raven',l*.6) if 28<=x<=35 and 17<=y<=22 and v<70 else ('iron',l*1.1+22),3)
    b=paint(a,lambda x,y,h,s,v,l:('silver',l*.72+4) if np.hypot(x-31,y-37)>9.5 else ('blue',l*.62) if np.hypot(x-31,y-37)<7.2 else ('silver',l*.95))
    return stack(at(arming(),2,-6),b,at(head,-1,-2))
def seren():
    a=wipe(sp('swordsman',0),P(43,29,44,22,49,9,55,9,55,15,47,30),P(15,24,19,24,20,36,15,36))
    def f(x,y,h,s,v,l):
        face=17<=x<=28 and 19<=y<=27 and v>150
        if y<=31 and not face and (y<=20 or y<=25 and x>=26 or x>=36 and y<=30 and h<60) and not (v>170 and s<140 and y>21): return 'straw',l*1.15+30
        if 130<=h<=215 and s>70: return 'plum',l*1.0+10
        if (h<=10 or h>=240) and s>120: return 'rust',l
        if y>=36 and x<48 and h<40 and s>60 and v>90 and y<52: return 'navy',l*.7
        return None
    k=katana(); short=wipe(k,P(47,0,63,0,63,17,47,17)); return stack(at(short,1,2),paint(a,f),at(short[::-1],-26,3,False))
def nerys():
    a=wipe(sp('menardi',0),P(0,24,23,24,25,34,19,44,25,54,30,60,30,63,0,63),P(8,20,22,20,22,40,8,40),P(26,58,30,55,31,63,24,63),P(0,36,24,36,24,52,27,60,0,60))
    def f(x,y,h,s,v,l):
        if 30<=x<=35 and 15<=y<=25: return ('skin',l*.95+10) if v>150 and (h<60 or h>235) and not (h>235 and s>150) else ('raven',l*.6) if y<=21 else ('skin',l*.7+70) if x>=31 else ('chestnut',l*.7)
        if y<=30 and x<=37 and (v>120 or h<=60) and not (y>25 and x>29): return 'chestnut',l*.78
        if (h<=8 or h>=235) and s>150: return ('chestnut',l) if y<22 else ('moss',l*1.2+10)
        if 38<=x<=46 and 32<=y<=41: return ('skin',l*.9+20) if v>150 else ('moss',l)
        if y>25 and (190<=h<=250 or s<70) and v>90: return 'cream',l*1.0
        if y>30 and 20<=h<=60 and s>80: return 'moss',l*.95
        return None
    return stack(at(katana(),-3,9),paint(a,f,3))
ALL=dict(orla=orla,halda=halda,seren=seren,nerys=nerys)
if __name__=='__main__':
    z=6; o=Image.new('RGB',(4*390,400),(70,62,96)); d=ImageDraw.Draw(o)
    for i,(n,f) in enumerate(ALL.items()): show(o,f(),i*390,8,z); d.text((i*390+6,2),n,fill='yellow')
    o.save(sys.argv[1])
