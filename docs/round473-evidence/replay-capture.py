import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
sys.path.insert(0,str(Path.cwd()/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
root=Path('/mnt/data/r473'); src=root/'earned-v6'; route=json.loads((src/'route.json').read_text()); sess=route['sessions'][0]; rom=Path.cwd()/'out/tbs-en/tbs-en.gba'; save=src/'diagnostic.sav';assert hashlib.sha256(save.read_bytes()).hexdigest()==sess['save_sha256'];assert hashlib.sha256(rom.read_bytes()).hexdigest()==route['rom_sha256']
out=root/'motion';out.mkdir(exist_ok=True)
s=HeadlessSession(rom,out/'session',save=save,host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host');s.start();s.advance(3.3);pos=0
frames=[]
try:
 for f in range(3219,3500,4):
  pos=s.replay_until(sess['timeline'],f,pos);p=out/f'{f}.png';s.frame(str(p));frames.append(Image.open(p).convert('RGB').resize((480,320),Image.Resampling.NEAREST))
 frames[0].save('/mnt/data/R473-native-maintenance-climb.gif',save_all=True,append_images=frames[1:],duration=67,loop=0,disposal=2)
finally:s.stop()
# native screenshot sheet only
items=[('locked-v2/service-locked.png','Relay inactive'),('earned-v6/service-open.png','Relay unlocked'),('earned-v6/maintenance-floor.png','Lower maintenance gallery'),('earned-v6/second-ladder-mid.png','Second ladder'),('earned-v6/cache-opening.png','Supply cache'),('earned-v6/cache-continue.png','After Save / Continue')]
canvas=Image.new('RGB',(960,3*355),(23,23,27));dr=ImageDraw.Draw(canvas)
for i,(p,title) in enumerate(items):
 x=i%2*480;y=i//2*355;dr.text((x+10,y+9),title,fill=(245,245,245));im=Image.open(root/p).convert('RGB').resize((480,320),Image.Resampling.NEAREST);canvas.paste(im,(x,y+35))
canvas.save('/mnt/data/R473-native-observatory.png')
print('native frames',len(frames))
