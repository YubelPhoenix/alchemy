import sys; sys.path.insert(0,__import__('os').path.dirname(__file__)); from beasts import *
VV.R.update(bronze=[(8,32,40),(24,88,96),(104,168,160),(224,248,232)],ash=[(40,36,64),(112,104,144),(184,176,208),(248,248,255)],fur=[(20,16,40),(60,52,96),(112,104,160),(200,192,232)])
CR={0:(28,11),1:(30,10),2:(28,11),3:(30,11),4:(28,12),5:(31,11),6:(27,14),7:(25,14),8:(38,14),9:(33,17),10:(37,7),11:(40,8)}
def armor(k):
    a=sp('dark_knight',k); cx,cy=CR[k]
    if k not in(6,7): a[max(0,cy-7):cy-1,cx-10:cx+11]=0
    def f(x,y,h,s,v,l):
        if (h>235 or h<14) and s>60: return 'crown',l*1.15
        if 14<=h<110 and s>80: return 'gold2',l
        if 130<h<200 and s>25: return 'ash',l*.95
    b=recol(a,f); w=np.zeros((64,64),'uint8')
    for x in range(-6,7):
        top=-1-(3 if x in(-6,0,6) else 2 if x in(-5,-1,1,5) else 0 if abs(x) in(3,) else 1)
        bow=1 if abs(x)>4 else 2
        for y in range(top,bow):
            X,Y=cx+x,cy+y
            if 0<=X<64 and 0<=Y<64: w[Y,X]=rc('gold2',245-abs(x+2)*16-(60 if y==bow-1 else 0)) if not(y==0 and x in(-3,1,4)) else rc('cry',200)
    return stack(b,w)
SP={0:[(25,35,-3,-8),(30,34,-2,-9),(35,32,-1,-9)],1:[(22,29,2,-8),(28,30,3,-9),(34,33,4,-7)],6:[(30,25,-5,-6),(36,21,-2,-8),(42,21,1,-7)],7:[(23,21,-1,-8),(30,21,3,-8),(36,29,6,-5)],8:[(29,22,-7,-4),(27,29,-8,-1),(24,34,-7,-4)],9:[(36,18,7,-4),(37,26,8,-2),(40,33,6,-5)],10:[(27,29,-2,-8),(33,28,1,-9),(39,30,4,-8)],11:[(20,30,-3,-8),(26,28,0,-9),(32,29,3,-8)]}
SP[2]=[(x,y+1,a,b) for x,y,a,b in SP[0]]; SP[4]=[(x,y+2,a,b) for x,y,a,b in SP[0]]; SP[3]=[(x,y+1,a,b) for x,y,a,b in SP[1]]; SP[5]=[(x,y+2,a,b) for x,y,a,b in SP[1]]
def wolf(k):
    def f(x,y,h,s,v,l):
        if 110<h<145 and s>90: return 'cry',255
        if (h>240 or h<6) and s>170 and v>180: return None
        if h<50 and s>50: return 'fur',l*1.0
        if s<50 and v>110: return 'ash',l
    b=recol(sp('jackal',k),f); w=np.zeros((64,64),'uint8')
    for x,y,dx,dy in SP[k]:
        line(w,(x-dx*.25,y-dy*.25),(x+dx*1.05,y+dy*1.05),lambda s:1.9*(1-s)**.8+.25,lambda s,q:rc('cry',(235 if q<0 else 130)))
    return stack(b,w)
def wyvern(k):
    def f(x,y,h,s,v,l):
        if 20<=h<=55 and s>70: return 'cry',min(255,l*1.15)
        if (h>215 or h<12) and s>70: return 'crown',l*1.1
        if 55<h<130 and s>60: return 'cry',l
        if s<70: return 'ash',l*.97
    return recol(sp('r21f',k),f)
def army(k):
    def f(x,y,h,s,v,l):
        if s>70 and h<50 : return 'crown',l*1.05
        if 110<h<190 and s>60: return 'steel',l*1.1
        if s<=70: return 'bronze',l*.88
    return recol(sp('white_knight',k),f)
def death(k):
    def f(x,y,h,s,v,l):
        if h>195 or h<14: return ('ember',l*1.25)
        if 14<=h<60 and s>40: return 'bone',l
        if 110<h<=195 and s>40: return 'black',min(255,l*1.15+12)
    return recol(sp('blue_wyvern',k),f)
ALL=(('dark_knight',armor,'crown_armor'),('jackal',wolf,'dusk_wolf'),('r21f',wyvern,'nereth_wyvern'),('white_knight',army,'soul_army'),('blue_wyvern',death,'little_death'))
if __name__=='__main__':
    o=Image.new('RGB',(12*170,5*170),(70,62,96))
    for r,(n,f,out) in enumerate(ALL):
        src=Image.open(M+n+'.png'); c=src.height//64; F=[f(k) for k in range(c)]
        for k in range(min(12,c)): show(o,F[k],k*170,r*170,2) if 0 else show(o,F[k],k*170+10,r*170+10,2)
        im=Image.fromarray(np.vstack(F),'P'); im.putpalette(src.getpalette()); im.save(f'games/tbs/src/graphics/monster/{out}.png')
