import sys; sys.path.insert(0,'/tmp/play/ce')
from mk import *
R='/home/claude/alchemy/'
o=Image.new('RGB',(1300,1010),(46,38,66)); d=ImageDraw.Draw(o); F=ImageFont.load_default
def paste(o,ix,x,y,s):
    n=int(64*s); a=np.asarray(Image.fromarray(ix).resize((n,n),0)); o.paste(Image.fromarray(PAL[a].astype('uint8')),(int(x),int(y)),Image.fromarray(np.uint8(a>0)*255))
fr=[frame(5,.5,0,1.13,1.05),frame(5,.5,60,1.36,1.24),frame(4,.5,0,1.12,1.12),frame(4,.5,4.71,1.12,1.12)]
for i,(f,t) in enumerate(zip(fr,('Tomb King','raises his sword','Moon Moth','wings down'))): paste(o,f,2+i*325,6,5); d.text((162+i*325,345),t,fill='white',font=F(22 if i%2==0 else 17),anchor='mm')
P=np.asarray(Image.open('/tmp/play/bd_M.png').convert('RGB').crop((0,16,240,136)))
P2=np.asarray(Image.open('/tmp/play/t4loss.png').convert('RGB').crop((0,320,480,640)).resize((240,160),0).crop((0,16,240,136)))
for k,(bg,party,items) in enumerate((('sol_sanctum',P2,[(fr[0],38,18,1.2)]),('nereth_ground',P,[(fr[2],20,22,1.0),(fr[3],62,38,1.0)]))):
    c=Image.open(R+f'games/tbs/src/graphics/battle_bg/{bg}.png').convert('RGB').crop((8,0,248,120)); arr=np.asarray(c).copy(); arr[45:,122:]=party[45:,122:]; c=Image.fromarray(arr); dd=ImageDraw.Draw(c)
    for f,x,y,s in items: w=int(64*s); fly=6 if k else 0; dd.ellipse((x+w*.2,y+w-6+fly,x+w*.82,y+w+3+fly),fill=(8,8,14)); paste(c,f,x,y,s)
    o.paste(c.resize((640,320),0),(5+k*650,385)); 
for j,(kk,sc,cy,yw,t) in enumerate(((1,1.16,1.0,.62,0),(2,1.3,1.05,.62,0),(3,1.24,1.05,.62,0))): paste(o,frame(kk,yw,t,sc,cy),190+j*330,722,3.6)
for j,t in enumerate(('Roofshard','Lampkeeper','Groundmaw')): d.text((305+j*330,972),t,fill='white',font=F(20),anchor='mm')
o.save('/tmp/play/New enemies.png')
