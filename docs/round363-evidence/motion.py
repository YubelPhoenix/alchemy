import json,sys,hashlib
from pathlib import Path
from PIL import Image
sys.path.insert(0,'tools/ashfall_devkit/runner/headless')
from headless_driver import HeadlessSession
root=Path('/tmp/r363');rom=Path('out/tbs-en/tbs-en.gba');q=root/'final/east';route=json.loads((q/'route.json').read_text());sess=route['sessions'][0];save=q/'diagnostic.sav';assert hashlib.sha256(save.read_bytes()).hexdigest()==sess['save_sha256'];assert hashlib.sha256(rom.read_bytes()).hexdigest()==route['rom_sha256']
start=route['boundaries'][3]['frame'];first=route['boundaries'][7]['frame'];end=route['boundaries'][9]['frame'];times=sorted(set(range(start,end,5))|{first,end});frames=[]
with HeadlessSession(rom,root/'motion-east',save,host='/tmp/r363/kit/mgba-headless/mgba_host') as s:
 pos=0
 for f in times:
  pos=s.replay_until(sess['timeline'],f,pos);im=s.frame().convert('RGB');frames.append(im)
  if f==first:assert im.tobytes()==Image.open(q/'first.png').convert('RGB').tobytes()
frames[0].save('/mnt/data/R363-Jezera-Empyror-Motion.gif',save_all=True,append_images=frames[1:],duration=83,loop=0,optimize=False)
(root/'motion-receipt.json').write_text(json.dumps(dict(samples=len(frames),first_dialogue_pixel_match=True,start=start,end=end,rom=route['rom_sha256']),indent=2)+'\n')
