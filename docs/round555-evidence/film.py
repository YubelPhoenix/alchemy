import hashlib,json,sys,io
from pathlib import Path
from PIL import Image,ImageDraw
R=Path.cwd(); O=R.parent/'r555'; K=R.parent/'restore555/build-kit'; N=O/'verified-herb'
sys.path[:0]=[str(R/'tools/ashfall_devkit/runner'),str(R/'tools/ashfall_devkit/runner/headless')]
from headless_driver import HeadlessSession
from visual_pixels import pixel_hash,decode_png
route=json.loads((N/'route.json').read_text()); rom=R/'out/tbs-en/tbs-en.gba'; sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(rom)==route['rom_sha256']; sav=N/'diagnostic.sav'; frames=[]; verified=[]
for i,sess in enumerate(route['sessions']):
 assert sha(sav)==sess['save_sha256'],i
 check={b['frame']:b['visual_sha256'] for b in route['boundaries'] if b['session']==i and 'visual_sha256' in b}
 samples=sorted(set(range(min(b['frame'] for b in route['boundaries'] if b['session']==i),sess['frames']+1,15))|set(check)|{sess['frames']})
 work=O/'film-work'/str(i)
 with HeadlessSession(rom,work,sav,host=str(K/'mgba-headless/mgba_host')) as s:
  pos=0
  for fr in samples:
   pos=s.replay_until(sess['timeline'],fr,pos); im=s.frame()
   if fr in check:
    buf=io.BytesIO();im.save(buf,format='PNG');assert pixel_hash(decode_png(buf.getvalue(),'native_frame'))==check[fr],(i,fr);verified.append([i,fr])
   f=Image.new('RGB',(480,342),(18,21,25));f.paste(im.resize((480,320),Image.Resampling.NEAREST),(0,0));ImageDraw.Draw(f).text((9,324),f'Mogall Forest | session {i+1} | frame {fr:04}',fill='white');frames.append(f.convert('P',palette=Image.Palette.ADAPTIVE,colors=256))
  assert pos==len(sess['timeline']);s.sync_save()
 sav=work/'qa.sav'
frames[0].save(R.parent/'Ashfall-R555-native-traversal.gif',save_all=True,append_images=frames[1:],duration=250,loop=0,disposal=2,optimize=False)
(R/'docs/round555-evidence/film-receipt.json').write_text(json.dumps(dict(rom_sha256=route['rom_sha256'],verified_frames=verified,total_frames=len(frames),source='exact native controller replay'),indent=2)+'\n')
print('Film frames:',len(frames),'Verified:',verified)
