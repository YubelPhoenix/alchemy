import json,hashlib,sys
from pathlib import Path
from PIL import Image,ImageDraw
from headless.headless_driver import HeadlessSession
root=Path(sys.argv[1]); r=json.loads((root/'approaches/route.json').read_text()); sess=r['sessions'][0]; save=root/'approaches/diagnostic.sav';assert hashlib.sha256(save.read_bytes()).hexdigest()==sess['save_sha256']; rom=Path(sys.argv[2]); assert hashlib.sha256(rom.read_bytes()).hexdigest()==r['rom_sha256']
scenario=json.loads(Path(sys.argv[3]).read_text());shots={b['frame']:b for b in r['boundaries'] if 'visual_sha256' in b}; frames=[]; checks=[]; s=HeadlessSession(rom,root/'animation',save).start()
try:
 pos=0; sample=set(range(711,sess['frames']+1,12))
 for fr in sorted(sample|set(shots)):
  pos=s.replay_until(sess['timeline'],fr,pos); im=s.frame()
  if fr in shots:
   name=scenario['steps'][shots[fr]['index']]['shot']; ref=Image.open(root/'approaches'/f'{name}.png').convert('RGB'); checks.append(im.tobytes()==ref.tobytes())
  if fr in sample:frames.append(im.resize((480,320),Image.Resampling.NEAREST))
finally:s.stop()
assert all(checks);frames[0].save('/mnt/data/R477-native-sanctum-walk.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=2)
(root/'animation-receipt.json').write_text(json.dumps(dict(samples=len(frames),rgb_exact=len(checks),stride=12,rom_sha256=r['rom_sha256']),indent=2)); print('animation',len(frames),len(checks))
names=['west-inlay','west-threshold','east-inlay','east-threshold','west-rite','east-rite']; im=Image.new('RGB',(960,3*350),(15,19,24));d=ImageDraw.Draw(im)
for i,n in enumerate(names):
 x=i%2*480;y=i//2*350; d.text((x+10,y+8),n.replace('-',' ').title(),fill='white');im.paste(Image.open(root/'approaches'/f'{n}.png').resize((480,320),Image.Resampling.NEAREST),(x,y+30))
im.save('/mnt/data/R477-native-sanctum.png')
