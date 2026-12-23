import sys; sys.path.insert(0,__file__.rsplit('/',1)[0]); from hw import *
def pick(h0,h1,s0,s1,v0,v1): return [(i,tuple(pal[i])) for i in range(1,224) if h0<=hsv(i)[0]<=h1 and s0<=hsv(i)[1]<=s1 and v0<=hsv(i)[2]<=v1]
if 'pal' in sys.argv: print(pick(290,350,.12,.9,.25,1)); raise SystemExit
def cols(*c): return {str(i):near(q) for i,q in enumerate(c)}
SKIN=dict(s=near((248,216,184)),d=near((216,168,136)),w=W,k=K)
HE={**cols((112,40,88),(152,72,120),(200,96,160),(232,136,192),(248,184,224)),**SKIN,'e':EY,'m':near((200,112,104)),'-':near((96,64,48))}
WH={**cols((64,64,80),(104,104,120),(144,144,160),(192,192,208),(232,232,240)),**SKIN,'e':RED,'m':near((184,96,96)),'-':near((64,48,48)),'K':K,'G':G,'W':W,'R':RED}
HF=["....000000....","..0022333200..",".002333433220.",".023334433322.","00233344333320","02233433343320","02323343334320","02sss323343320","02swess3343320","02swess3343320","02sssss2334320","02dsssms334320",".02dssss233320","02..dd..023320","020......02320","02........0220","0..........020"]
HB=["02sssss3343320","02-e-ss3343320"]
HS=["...0000000....",".00233333200..",".023344433320.","02334443333320","02334433333322","02343343333322","02343343323232","0234334332232s","0234334332s2es","0234334332ssew","0234334332ssss","02343343320sm.","02343343320dd.","0234334320....","0234334320....","0234334320....","0234334320....",".02343320.....",".0234320......","..0230........"]
HK=["....000000....","..0023333200..",".023334433320.",".023344433332.","02334444333320","02343344334320","02343344334320","02343344334320","02343344334320","02343344334320","02343344334320","02343344334320","02343344334320","02343344334320","02343344334320","02343344334320",".023433433432.",".02343343320..","..0233.33200..","...02...020..."]
WF=["...KKKKKKKK...",".KKGGGGGGGGKK.","KGGGGGWWGGGGGK","KGGGGGRRGGGGGK",".KKKKKKKKKKKK.","..KKKKKKKKKK..","02323dddd32320","023ssssssss320","023wessssew320","023wessssew320","023ssssssss320","0232ssmmss2320",".0232dssd2320.","02320....02320","0230......0320","020........020"]
WB=["023ssssssss320","023-essss-e320"]
WS=["...KKKKKKK....",".KKGGGGGGGKK..","KGGGGGGGGGGGK.","KGGGGGGGGGGWK.",".KKKKKKKKKRKKK","..0232323KKKKK","0234334332dddd","0234334332ssss","0234334332ssew","0234334332ssew","0234334332ssss","02343343320sm.","02343343320dd.","0234334320....","0234334320....","0234334320....","0234334320....",".02343320.....",".0234320......","..0230........"]
WK=["...KKKKKKKK...",".KKGGGGGGGGKK.","KGGGGGGGGGGGGK","KGGGGGGGGGGGGK",".KKKKKKKKKKKK."]+HK[5:]
def stamp(o,rows,pal_,x0,y0,behind=False):
    for y,row in enumerate(rows):
        for x,ch in enumerate(row):
            if ch!='.' and 0<=y0+y<32 and 0<=x0+x<32 and not(behind and o[y0+y,x0+x]): o[y0+y,x0+x]=pal_[ch]
HC={str(i):c for i,c in enumerate(HN)}
HORN=[["..000...",".02210..","0123310.","0230.020","032..00.","0210....",".02210..","..0000.."],
      [".00000..","0222210.","01300220","120.0120","01000120",".012210.","..0000.."],
      ["...000..","..01220.",".0133210","020.0320",".00..230","....0120","..01220.","..0000.."]]
def body_girl(f):
    o=GIRL[f].copy(); nb=neck_of(GIRL,f,17); o[:nb]=0
    for y,x in np.argwhere(o>0):
        h,s_,v=hsv(o[y,x])
        if 5<=h<=40 and v>.62 and .12<s_<.62: o[y,x]=HN[1] if v>.8 else HN[0]
        elif y<nb+6: o[y,x]=blue(min(.99,v*1.1))
        else: o[y,x]=black(min(.99,v*1.1))
    return o,nb
def line(p,q):
    n=max(abs(q[0]-p[0]),abs(q[1]-p[1])); return [(round(p[0]+(q[0]-p[0])*i/n),round(p[1]+(q[1]-p[1])*i/n)) for i in range(n+1)]
def heart():
    out=np.zeros_like(GIRL)
    for f in range(FRAMES):
        o,nb=body_girl(f); d=f%3; rows=[HF,HS,HK][d]
        if f==6: rows=rows[:8]+HB+rows[10:]
        stamp(o,rows,HE,9,nb-13)
        stamp(o,HORN[d],HC,{0:5,1:12,2:19}[d],nb-13+{0:3,1:4,2:3}[d]); out[f]=o
    return out
AXE=["...W...","..WW...",".WWWL..","WWWLLK.","WWWLKKW","WWLLKK.",".WWLK..","..WLK.."]
def who():
    out=np.zeros_like(MAN); base=OLDWHO
    for f in range(FRAMES):
        d=f%3; B=MAN[f]; nb=neck_of(MAN,f,18); sp=spear(B); o=np.zeros((32,32),'uint8'); lo=np.nonzero(B.any(1))[0][-1]
        body=(B>0)&~sp; body[:nb]=False
        if d==0: body[:,23:]=False
        for y,x in np.argwhere(body): o[y,x]=black(min(.99,hsv(B[y,x])[2]*.9))
        for y in range(nb+5,lo-1):
            xs=[x for x in range(9,22) if body[y,x]]
            if len(xs)>1:
                w=1 if y>nb+7 else 0
                for x in range(xs[0]-w,xs[-1]+1+w):
                    if not o[y,x]: o[y,x]=black(.3)
                if y>=lo-3: o[y,xs[0]-w]=o[y,xs[-1]+w]=RED
        if d==0: 
            o[nb:nb+2,15:17]=RED; o[nb+3,16]=o[nb+5,16]=L
        fx=[x for x in range(6,13) if o[nb+6:nb+9,x].any()] 
        rows=[WF,WS,WK][d]
        if f==6: rows=rows[:8]+WB+rows[10:]
        ys,xs=np.nonzero(sp)
        def weapon(behind,p,q,hand):
            for i,(y,x) in enumerate(line(p,q)):
                if 0<=y<32 and 0<=x<32 and not(behind and o[y,x]): o[y,x]=L if y>nb-1 else G
            stamp(o,[r[::-1] for r in AXE] if d!=2 else AXE,dict(W=W,L=L,K=K),p[1]-3,p[0]-1,behind)
            if hand:
                y,x=hand; o[y:y+2,x:x+2]=W; o[y+1,x+1]=L
        if d==0:
            weapon(False,(max(1,nb-13),27),(min(31,nb+11),22),None)
            y=nb+4; 
            for x in range(20,24): o[y,x]=o[y+1,x]=black(.35)
            o[y-1,20]=black(.5); o[y:y+2,23:26]=W; o[y+1,25]=L; o[y+2,23:25]=L
            for x in fx[:2]: 
                if o[nb+7,x]: o[nb+7,x]=W; o[nb+8,x]=L
            stamp(o,rows,WH,9,nb-13)
        elif d==1:
            stamp(o,rows,WH,9,nb-13)
            weapon(False,(max(1,nb-13),25),(min(31,nb+11),23),None)
            y=nb+4
            for x in range(17,24): o[y,x]=o[y+1,x]=black(.45 if x<20 else .7)
            o[y:y+2,23:26]=W; o[y+1,25]=L
        else:
            stamp(o,rows,WH,9,nb-13); weapon(True,(max(1,nb-13),5),(min(31,nb+11),8),None)
            y=nb+4
            o[y,8:10]=o[y+1,8:10]=black(.5); o[y:y+2,6:8]=W; o[y+1,6]=L
        out[f]=o
    return out
OLDWHO=None
if __name__=='__main__':
    h,w=heart(),who(); np.save('/tmp/play/heart.npy',h); np.save('/tmp/play/who.npy',w)
    fs=(0,1,2,15,16,17,6,9)
    o=Image.new('RGB',(8*196,2*196),(80,80,110))
    for j,q in enumerate((h,w)):
        for k,f in enumerate(fs):
            im=pal[q[f]%224].astype('uint8'); im[q[f]==0]=(80,80,110); o.paste(Image.fromarray(im).resize((192,192),0),(k*196,j*196))
    o.save('/tmp/play/z.png')
