"""Capture ordinary-input native replay frames, no synthetic animation."""
import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageChops
sys.path.insert(0,str(Path.cwd()/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
root=Path('/mnt/data/r474');src=root/'earned-v2';route=json.loads((src/'route.json').read_text());sess=route['sessions'][0];rom=Path.cwd()/'out/tbs-en/tbs-en.gba';save=src/'diagnostic.sav';assert hashlib.sha256(save.read_bytes()).hexdigest()==sess['save_sha256'];assert hashlib.sha256(rom.read_bytes()).hexdigest()==route['rom_sha256']
sc=json.loads((Path.cwd()/'tools/ashfall_devkit/runner/scenarios/pass459/round474/earned.json').read_text()); bounds={st['shot']:route['boundaries'][i]['frame'] for i,st in enumerate(sc['steps']) if 'shot' in st};out=root/'motion';out.mkdir(exist_ok=True)
s=HeadlessSession(rom,out/'session',save=save,host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host');s.start();s.advance(3.3);pos=0
frames=[]
try:
    for f in range(bounds['maintenance-floor'],bounds['second-ladder-top']+1,8):
        pos=s.replay_until(sess['timeline'],f,pos);p=out/f'{f}.png';s.frame(str(p));frames.append(Image.open(p).convert('RGB').resize((480,320),Image.Resampling.NEAREST))
    frames[0].save('/mnt/data/R474-native-maintenance.gif',save_all=True,append_images=frames[1:],duration=133,loop=0,disposal=2)
finally:s.stop()
items=[('dormant/dormant-floor.png','Dormant instruments (isolated diagnostic)'),('powered/powered-floor.png','Powered instruments (matched camera)'),('earned-v2/bench-contact.png','Lens footprint contact'),('earned-v2/bench-examine.png','Examine the collimator'),('earned-v2/second-ladder-top.png','Upper platform'),('earned-v2/cache-continue.png','After Save / Continue')]
canvas=Image.new('RGB',(960,3*355),(23,23,27));dr=ImageDraw.Draw(canvas)
for i,(p,title) in enumerate(items):
    x=i%2*480;y=i//2*355;dr.text((x+10,y+9),title,fill=(245,245,245));im=Image.open(root/p).convert('RGB').resize((480,320),Image.Resampling.NEAREST);canvas.paste(im,(x,y+35))
canvas.save('/mnt/data/R474-native-observatory.png')
a=Image.open(root/'dormant/dormant-floor.png').convert('RGB');b=Image.open(root/'powered/powered-floor.png').convert('RGB');d=ImageChops.difference(a,b)
record={'native_replay_frames':len(frames),'frame_range':[bounds['maintenance-floor'],bounds['second-ladder-top']],'sample_every_frames':8,'changed_native_pixels':sum(p!=(0,0,0) for p in d.getdata()),'changed_bbox':d.getbbox(),'rom_sha256':route['rom_sha256'],'elf_sha256':route['elf_sha256']};(root/'visual-receipt.json').write_text(json.dumps(record,indent=2)+'\n');print(record)
