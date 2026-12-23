import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from palettes import *
VV.R.update(gold2=[(72,40,24),(168,104,32),(240,192,64),(255,248,176)],black=[(8,8,16),(32,32,48),(72,72,96),(152,152,184)],blade=[(40,48,72),(120,136,160),(208,224,232),(255,255,255)],hide=[(8,8,24),(32,32,64),(72,72,120),(144,144,192)],horn=[(64,48,56),(144,120,112),(216,200,176),(255,248,232)],crown=[(28,10,44),(72,32,104),(128,72,160),(184,136,208)])
def line(a,p,q,w,f):
    p=np.array(p,float); q=np.array(q,float); L=np.hypot(*(q-p)); u=(q-p)/L; n=np.array((-u[1],u[0])); n=n if n[1]>0 else -n
    for y in range(64):
        for x in range(64):
            v=np.array((x,y))-p; s=v@u; k=v@n
            if 0<=s<=L and abs(k)<=w(s/L): a[y,x]=f(s/L,k)
def axe(h,t):
    a=np.zeros((64,64),'uint8'); h=np.array(h,float); t=np.array(t,float); u=(t-h)/np.hypot(*(t-h)); side=np.array((-u[1],u[0])); side=side if side[0]*(1 if t[0]>=h[0] else -1)>0 else -side
    line(a,h-u*7,t+u*2,lambda s:1.2,lambda s,k:rc('leather',235 if k<-.3 else 150))
    c=t-u*1.5
    for y in range(64):
        for x in range(64):
            v=np.array((x,y))-c; f=v@side; g=v@u
            if .6<=f<=6.6 and abs(g)<=2+f*.62 and f<=6.6-.09*g*g: a[y,x]=rc('blade',250 if f>5.2-.09*g*g else 150-abs(g)*8+(20 if g>0 else 0))
            if -3.4<=f<-.6 and abs(g)<=1.6+f*.35: a[y,x]=rc('blade',110)
    return a
AX={0:((46,37),(53,15)),2:((50,34),(54,12)),4:((49,37),(54,15)),6:((56,5),(53,27)),8:((53,42),(52,60)),10:((50,46),(54,60)),12:((49,42),(53,20)),14:((48,43),(53,21)),16:((46,45),(52,23)),
 1:((16,38),(10,16)),3:((12,35),(9,13)),5:((12,38),(9,16)),7:((8,5),(10,27)),9:((8,42),(11,60)),11:((13,45),(10,59)),13:((15,43),(10,21)),15:((15,44),(10,22)),17:((17,46),(11,24))}
def fw(x,y,h,s,v,l):
    if (h>235 or h<8) and s>120 and v>150: return ('horn',l*1.5) if y>26 or x<20 or x>46 else None     # claws; the eye stays red
    if 125<h<200: return 'black',min(255,l*1.2+14)
    if 50<=h<=125 and s>50: return 'crown',l*1.0
    if 25<=h<50 and s<140 and v>110: return 'leather',l*.95
    if h<25 and s>90: return 'oldgold',l*.95
def headsman(k):
    b=recol(sp('werewolf',k),fw); w=axe(*AX[k]); return stack(w,b) if k%2 else stack(b,np.where(False,b,w),cutout(b,AX[k][0]))
def cutout(b,h):
    o=np.zeros_like(b)
    for y in range(64):
        for x in range(64):
            if np.hypot(x-h[0],y-h[1])<=2.6: o[y,x]=b[y,x]
    return o
HN={0:((42,24),-1),2:((41,26),-1),4:((41,28),-1),6:((37,4),-2),8:((43,28),-1),10:((17,17),1),1:((23,25),1),3:((23,27),1),5:((25,28),1),7:((27,7),2),9:((25,28),1),11:((47,17),-1)}
def raptor(k):
    a=sp('raptor',k); cx=np.nonzero(a)[1].mean()
    def f(x,y,h,s,v,l):
        if 25<h<100 and s>60: st=(int(x*1.0+y*.55+2*np.sin(y*.5))%7)<2; return ('ember',l*.9) if st else ('hide',l*.9)
        if h<=25 and s>110 and v<250 : return 'crown',l*.9
        return None
    b=recol(a,f); w=np.zeros((64,64),'uint8'); (bx,by),d=HN[k]; dx,dy=(d*7,-9) if abs(d)==1 else (d*6,-2)
    for off,sh in ((2.5,.62),(0,1)):
        p=(bx+off*np.sign(d)*-1,by-off*.1); m=(p[0]+dx*.55,p[1]+dy*.35); q=(p[0]+dx*.95,p[1]+dy)
        line(w,p,m,lambda s:1.5-.3*s,lambda s,k_:rc('horn',(215-70*(k_>0))*sh)); line(w,m,q,lambda s:1.2-1.0*s,lambda s,k_:rc('horn',(240-60*(k_>0))*sh))
    return stack(b,w)
if __name__=='__main__':
    z=4; o=Image.new('RGB',(8*260,4*262),(70,62,96))
    for i,(f,k) in enumerate([(headsman,k) for k in range(18)]+[(raptor,k) for k in range(12)]): show(o,f(k),i%8*260,i//8*262,z)
    for n,f,c in (('werewolf',headsman,18),('raptor',raptor,12)):
        src=Image.open(f'games/tla/src/graphics/monster/{n}.png'); im=Image.fromarray(np.vstack([f(k) for k in range(c)]),'P'); im.putpalette(src.getpalette()); im.save(f"games/tbs/src/graphics/monster/{'headsman' if c==18 else 'horn_raptor'}.png")
