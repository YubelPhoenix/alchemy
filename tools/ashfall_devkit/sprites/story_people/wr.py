import sys; sys.path.insert(0,__file__.rsplit('/',1)[0]); from hm import *

HOOD=frames(a(131)); B1=[near(c) for c in ((8,8,12),(24,24,30),(42,42,50),(66,66,76))]
GO=near((224,176,48)); GD=near((168,112,24)); RJ=near((216,32,72)); RH=near((248,176,224)); VO=near((0,0,0)) ; WB=near((232,232,248)); SO=near((176,56,112)); SL=near((168,176,248))
WN=near((112,16,48)); PV=near((0,0,0))
def wraith():
    out=np.zeros_like(HOOD)
    for f in range(FRAMES):
        d=f%3; H=HOOD[f]; o=out[f]; t=top(H); lo=np.nonzero(H.any(1))[0][-1]; under=np.zeros((32,32),bool)
        for y,x in np.argwhere(H>0):
            h,s_,v=hsv(H[y,x]); o[y,x]=B1[min(3,int(v*v*4.2))]
            under[y,x]=200<=h<=270 and s_>.15 and y>t+12
        c=int(round(np.mean(np.nonzero(H[t+3])[0])))
        if d==0:
            # nobody inside the hood
            for y,w in ((5,2),(6,3),(7,3),(8,3),(9,3),(10,3),(11,2)):
                for x in range(c-w,c+w+1):
                    if o[t+y,x]: o[t+y,x]=PV
                for x in (c-w-1,c+w+1):
                    if o[t+y,x]: o[t+y,x]=B1[3] if y<9 else GD
            for y,x,k in ((2,0,RJ),(3,-1,RJ),(3,0,RH),(3,1,RJ),(4,0,RJ)): o[t+y,c+x]=k
            o[t+4,c-2]=o[t+4,c+2]=RJ if f%2==0 else RJ
        elif d==1:
            for y in range(5,12):
                xs=np.nonzero(o[t+y])[0]; e=xs[-1]
                for x in range(e-2,e+1): o[t+y,x]=PV
                o[t+y,e-3]=B1[3] if y<9 else GD
            xs=np.nonzero(o[t+3])[0]; o[t+3,xs[-1]]=RJ; o[t+4,xs[-1]]=RH; o[t+4,xs[-1]-1]=RJ
        # her purple eyes, and their shine on the inside of the hood
        E1,E2,E3=near((232,152,248)),near((168,56,232)),near((72,24,104))
        shut=f in (3,6) or f in (4,7)
        if d==0:
            tx={9:-1,12:1}.get(f,0)
            for sx in (-2,2):
                x=c+sx+tx
                if shut: o[t+9,x]=E3
                else:
                    o[t+8,x]=E1; o[t+9,x]=E2
                    for yy,xx in ((t+7,x),(t+10,x),(t+8,x-1),(t+8,x+1),(t+9,x-1),(t+9,x+1)):
                        if o[yy,xx]==PV: o[yy,xx]=E3
        elif d==1:
            x=np.nonzero(o[t+8])[0][-1]-1
            if shut: o[t+9,x]=E3
            else:
                o[t+8,x]=E1; o[t+9,x]=E2; o[t+7,x]=o[t+10,x]=o[t+8,x-1]=o[t+9,x-1]=E3
        # the cloak falls open over her white dress, gold along both edges
        W0,W1,W2=near((248,248,248)),near((216,216,240)),near((168,176,224))
        if d==0:
            sw={15:1,18:0,21:-1,24:-1,27:0,30:1}.get(f,0); end=lo-7
            for y in range(t+13,end+1):
                q=y-(t+13); w=1 if q<4 else 2; cc=c+(sw if q>4 else 0)
                for x in range(cc-w,cc+w+1): o[y,x]=W2 if x==cc+w else W1 if (x==cc and q>4) else W0
                o[y,cc-w-1]=GO; o[y,cc+w+1]=GD
                if q==3: o[y,cc-w:cc+w+1]=SO; o[y,cc]=GO          # her belt
            for x in range(c+sw-2,c+sw+3): o[end,x]=SO if (x-c)%2 else W1
            LG=near((104,40,48)); LH=near((144,72,72)); up={15:0,18:0,21:0,24:1,27:1,30:1}.get(f)
            for y in range(end+1,lo+1): o[y,c-3:c+4]=B1[0]
            for k,x in enumerate((c-2,c+1)):                   # legs, and boots with wine soles
                lift=1 if up is not None and k==up else 0
                for y in range(end+1,end+4): o[y,x]=LG; o[y,x+1]=LH if y<end+3 else LG      # dark stockings
                for y in range(end+4,lo-lift): o[y,x:x+2]=WB
                o[lo-lift,x:x+2]=SO
            for x in (c-4,c+4):
                o[t+16,x]=W1; o[t+17,x]=W0
        elif d==1:
            for y in range(t+13,lo-1):
                xs=np.nonzero(o[y])[0]
                if len(xs)<5: continue
                e=xs[-1]; q=y-(t+13); w=1 if q<4 else 2
                if q==3: o[y,e]=SO; continue
                for k in range(w): o[y,e-k]=W2 if k==0 else W0 if k==1 else W1
                o[y,e-w]=GO if q%4 else GD
            for y in range(lo-6,lo-3):
                xs=np.nonzero(o[y])[0]; e=xs[-1]
                if len(xs)>4: o[y,e-1]=near((104,40,48)); o[y,e]=near((144,72,72)); o[y,e-2]=B1[0]
            xs=np.nonzero(o[lo-7])[0]
            if len(xs)>4: o[lo-7,xs[-1]-1]=SO
        # white boots with wine soles
        for y in range(lo-3,lo+1):
            for x in range(32):
                if H[y,x] and d:
                    h,s_,v=hsv(H[y,x])
                    if (15<=h<=60 and v>.92 and s_<.62): o[y,x]=SO if (y==31 or not H[y+1,x]) else WB
        # the torn hem
        g=f//3
        for x in range(32):
            ys=np.nonzero(o[:,x])[0]
            if len(ys)==0: continue
            y=ys[-1]
            if o[y,x] in B1:
                k=(x*7+g*3)%5
                if k in(0,3): o[y,x]=0
                elif k==1 and y<31: o[y+1,x]=B1[0]
        if d!=0:
            for y in range(lo-6,lo):
                xs=np.nonzero(o[y])[0]
                if len(xs) and (y+g)%2 and xs[0]>1: o[y,xs[0]-1]=B1[0]; 
                if len(xs) and (y+g)%3==0 and xs[0]>2: o[y,xs[0]-2]=B1[1]
    return out
