import sys,json,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
root=Path('/mnt/data/alchemy');work=Path('/mnt/data/r545');sys.path.insert(0,str(root/'tools/ashfall_devkit/runner'))
from headless.headless_driver import HeadlessSession
from visual_pixels import pixel_hash
rom=root/'out/tbs-en/tbs-en.gba';elf=rom.with_suffix('.elf');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
checks=[];gif=[]
for n in ('puzzle4','reverse','legacy'):
 route=json.loads((work/n/'route.json').read_text());assert route['rom_sha256']==sha(rom) and route['elf_sha256']==sha(elf)
 for i,sess in enumerate(route['sessions']):
  save=next(p for p in (work/n).glob('*.sav') if sha(p)==sess['save_sha256']);bounds={b['frame']:b for b in route['boundaries'] if b['session']==i and 'visual_sha256' in b}
  samples=set(range(min(bounds),max(bounds)+1,12)) if n=='puzzle4' else set()
  with HeadlessSession(rom,work/'film'/n/str(i),save) as s:
   pos=0
   for f in sorted(set(bounds)|samples):
    pos=s.replay_until(sess['timeline'],f,pos);im=s.frame()
    if f in bounds:
     assert pixel_hash(im)==bounds[f]['visual_sha256'],(n,i,f);checks.append([n,i,f])
    if f in samples:
     canvas=Image.new('RGB',(480,344),(17,22,29));canvas.paste(im.resize((480,320),Image.Resampling.NEAREST),(0,24));ImageDraw.Draw(canvas).text((8,5),f'Native mGBA | Session {i+1} | F{f:05d}',fill='white');gif.append(canvas)
  if n=='puzzle4':
   gif[0].save('/mnt/data/Ashfall-R545-native-traversal.gif',save_all=True,append_images=gif[1:],duration=200,loop=0,optimize=False)
  print(n,i,len(checks),len(gif),flush=True)
(work/'film-receipt.json').write_text(json.dumps({'rom_sha256':sha(rom),'elf_sha256':sha(elf),'checks':checks,'gif_samples':len(gif),'interval':'12 frames, two exact puzzle sessions, no interpolation; reload between sessions'},indent=2)+'\n')
