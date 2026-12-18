"""Replay the exact final victory run; render sampled native footage, not art."""
import hashlib,json,sys,io,os
from pathlib import Path
from PIL import Image,ImageDraw
R=Path.cwd(); O=R.parent/'r556'; N=O/'final-win'
sys.path[:0]=[str(R/'tools/ashfall_devkit/runner'),str(R/'tools/ashfall_devkit/runner/headless')]
from headless_driver import HeadlessSession
from visual_pixels import pixel_hash,decode_png
route=json.loads((N/'route.json').read_text()); rom=R/'out/tbs-en/tbs-en.gba'; sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(rom)==route['rom_sha256']; sav=N/'diagnostic.sav'; frames=[]; verified=[]; native={}
# Excerpts only: arrival/dialogue, initial fighting, and victory/aftermath.
segments=((964,2050,12),(2300,3350,12),(12500,13275,12))
sess=route['sessions'][0];assert sha(sav)==sess['save_sha256']
check={b['frame']:b['visual_sha256'] for b in route['boundaries'] if b['session']==0 and 'visual_sha256' in b}
samples=sorted(set(f for a,b,step in segments for f in range(a,b+1,step))|set(check)|{a for a,_,_ in segments}|{b for _,b,_ in segments})
with HeadlessSession(rom,O/'film-work',sav) as s:
 pos=0
 for fr in samples:
  pos=s.replay_until(sess['timeline'],fr,pos); im=s.frame()
  if fr in check:
   buf=io.BytesIO();im.save(buf,format='PNG');assert pixel_hash(decode_png(buf.getvalue(),'native_frame'))==check[fr],fr;verified.append(fr)
  if any(a<=fr<=b for a,b,_ in segments):
   f=Image.new('RGB',(480,342),(18,21,25));f.paste(im.resize((480,320),Image.Resampling.NEAREST),(0,0));ImageDraw.Draw(f).text((9,324),f'Mogall Forest | native replay excerpt | frame {fr:05}',fill='white');frames.append(f.convert('P',palette=Image.Palette.ADAPTIVE,colors=256))
frames[0].save(R.parent/'Ashfall-R556-native-encounter.gif',save_all=True,append_images=frames[1:],duration=200,loop=0,disposal=2,optimize=False)
(R/'docs/round556-evidence/film-receipt.json').write_text(json.dumps(dict(rom_sha256=route['rom_sha256'],verified_frames=verified,total_frames=len(frames),segments=segments,source='exact native controller replay, sampled excerpts'),indent=2)+'\n')
print('Film frames:',len(frames),'Verified:',verified)
