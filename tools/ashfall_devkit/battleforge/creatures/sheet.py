import subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
PAL=np.array(Image.open('/home/claude/alchemy/games/tbs/src/system/memory/basic.png').getpalette()[:672]).reshape(-1,3).astype(float)
def frame(k,yaw,t,sc=1.12,cy=1.02):
    a=np.frombuffer(subprocess.run(['./ce',str(k),str(yaw),str(t),str(sc),str(cy)],capture_output=True).stdout,np.uint8).reshape(64,64,4); m=a[...,3]>0
    d=((a[...,None,:3].astype(float)-PAL[1:224])**2*(.3,.59,.11)).sum(-1); idx=1+d.argmin(-1)
    p=np.pad(m,1); edge=m&~(p[:-2,1:-1]&p[2:,1:-1]&p[1:-1,:-2]&p[1:-1,2:])
    rgb=PAL[idx]; dk=rgb*.45; di=1+((dk[...,None,:]-PAL[1:224])**2).sum(-1).argmin(-1); bright=a[...,:3].max(-1)>235
    idx=np.where(edge&~bright,di,idx); idx[~m]=0; return idx.astype(np.uint8)
A=[('Roofshard',1,1.16,1.0),('Lampkeeper',2,1.2,1.05),('Groundmaw',3,1.16,.95)]
if __name__=='__main__':
    o=Image.new('RGB',(3*400,560),(46,38,66)); d=ImageDraw.Draw(o); f=ImageFont.load_default(24)
    def put(ix,x,y,z):
        im=Image.fromarray(PAL[ix].astype('uint8')).resize((64*z,64*z),0); o.paste(im,(x,y),Image.fromarray(np.uint8(ix>0)*255).resize((64*z,64*z),0))
    for i,(n,k,sc,cy) in enumerate(A):
        x=i*400; put(frame(k,.62,0,sc,cy),x+8,0,6); d.text((x+200,405),n,fill='white',font=f,anchor='mm')
        for j,(yw,t) in enumerate(((.62,1.57),(.62,4.71),(-2.5,0))): put(frame(k,yw,t,sc,cy),x+8+j*130,425,2)
    o.save('../Custom Nereth enemies.png')
