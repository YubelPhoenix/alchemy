import json,sys,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
sys.path.insert(0,'tools/ashfall_devkit/runner/headless')
from headless_driver import HeadlessSession
root=Path('/tmp/r361/staging'); rom=Path('out/tbs-en/tbs-en.gba'); receipts=[]
for n in ('contact','contact-west','contact-north','contact-south'):
 q=root/'framing'/n; route=json.loads((q/'route.json').read_text()); sess=route['sessions'][0]; save=q/'diagnostic.sav';assert hashlib.sha256(save.read_bytes()).hexdigest()==sess['save_sha256'];assert hashlib.sha256(rom.read_bytes()).hexdigest()==route['rom_sha256']
 start=route['boundaries'][2]['frame']; first=route['boundaries'][5]['frame']; end=route['boundaries'][7]['frame']; times=sorted(set(range(start,end,5))|{first,end}); frames=[]
 with HeadlessSession(rom,root/('motion-'+n),save,host='/tmp/r349-kit/mgba-headless/mgba_host') as s:
  pos=0
  for f in times:
   pos=s.replay_until(sess['timeline'],f,pos); im=s.frame().convert('RGB');frames.append(im)
   if f==first:assert im.tobytes()==Image.open(q/'first.png').convert('RGB').tobytes(),n
 frames[0].save(root/(n+'-motion.gif'),save_all=True,append_images=frames[1:],duration=83,loop=0,optimize=False)
 receipts.append(dict(scenario=n,samples=len(frames),first_dialogue_pixel_match=True,start=start,end=end,rom=route['rom_sha256']))
(root/'motion-receipt.json').write_text(json.dumps(receipts,indent=2)+'\n')
# Native frames only; no drawn sprites or simulated movement.
cols=['contact','contact-west','contact-north','contact-south']; shots=['first.png','until-6-1.png','until-6-2.png','until-6-3.png','until-6-4.png']; im=Image.new('RGB',(960,160*len(shots)))
for i,n in enumerate(cols):
 for j,f in enumerate(shots):im.paste(Image.open(root/'framing'/n/f),(i*240,j*160))
im.save(root/'all-final-dialogue.png')
print(receipts)
