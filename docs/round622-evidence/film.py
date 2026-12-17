"""Reproduce the ordinary-key native traversal and compare shot boundaries."""
import hashlib,json,sys
from pathlib import Path
from PIL import Image,ImageDraw
sys.path.insert(0,'tools/ashfall_devkit/runner')
from headless.headless_driver import HeadlessSession
root=Path(sys.argv[1]);out=Path(sys.argv[2]);kit=Path(sys.argv[3]);rom=Path('out/tbs-en/tbs-en.gba')
r=json.loads((root/'route.json').read_text());scenario=json.loads((root/'scenario.json').read_text());sess=r['sessions'][0];sav=root/'diagnostic.sav'
assert hashlib.sha256(sav.read_bytes()).hexdigest()==sess['save_sha256'];assert hashlib.sha256(rom.read_bytes()).hexdigest()==r['rom_sha256']
shots={b['frame']:b for b in r['boundaries'] if b['session']==0 and 'visual_sha256' in b and 22<=b['index']<=30}
frames=[];checks=[];sample=set(range(min(shots),max(shots)+1,8));s=HeadlessSession(rom,root.parent/'r622-film',sav,host=str(kit/'mgba-headless/mgba_host')).start()
try:
    pos=0
    for fr in sorted(sample|set(shots)):
        pos=s.replay_until(sess['timeline'],fr,pos);im=s.frame()
        if fr in shots:
            name=scenario['steps'][shots[fr]['index']]['shot'];ref=Image.open(root/f'{name}.png').convert('RGB');checks.append(im.convert('RGB').tobytes()==ref.tobytes())
        if fr in sample:frames.append(im.resize((480,320),Image.Resampling.NEAREST))
finally:s.stop()
assert all(checks)
frames[0].save(out/'R622-native-wing.gif',save_all=True,append_images=frames[1:],duration=133,loop=0,disposal=2)
names=['east-threshold','royal-mosaic','north-burial-niche','south-burial-niche','east-continued','first-crown'];im=Image.new('RGB',(960,1050),(22,26,32));d=ImageDraw.Draw(im)
for i,n in enumerate(names):
    x=i%2*480;y=i//2*350;d.text((x+10,y+8),n.replace('-',' ').title(),fill='white');im.paste(Image.open(root/f'{n}.png').resize((480,320),Image.Resampling.NEAREST),(x,y+30))
im.save(out/'R622-native-wing.png')
print(json.dumps({'samples':len(frames),'rgb_exact':len(checks),'stride':8,'rom_sha256':r['rom_sha256']}))
