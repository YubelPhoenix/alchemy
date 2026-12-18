import hashlib,json,os,sys
from pathlib import Path
from PIL import Image,ImageDraw
R=Path.cwd();O=R.parent/'r552';K=R.parent/'recovery/build-kit';N=O/'native'
sys.path[:0]=[str(R/'tools/ashfall_devkit/runner'),str(R/'tools/ashfall_devkit/runner/headless')]
from headless_driver import HeadlessSession
from visual_pixels import pixel_hash,decode_png

def contact(items,path,cols):
 w,h=480,320; strip=24; rows=(len(items)+cols-1)//cols
 dst=Image.new('RGB',(cols*w,rows*(h+strip)),(19,23,29));d=ImageDraw.Draw(dst)
 for i,(label,src) in enumerate(items):
  x=i%cols*w;y=i//cols*(h+strip);im=Image.open(src).convert('RGB');assert im.size==(240,160);dst.paste(im.resize((w,h),Image.Resampling.NEAREST),(x,y+strip));d.text((x+8,y+5),label,fill='white')
 dst.save(path)
contact([(f'Viewport {i+1}.{j+1}',N/f'sweep-{i}-{j}'/'viewport.png') for i in range(5) for j in range(4)],R.parent/'Ashfall-R552-native-contact-sheet.png',4)
contact([(label,N/run/f'{shot}.png') for label,run,shot in [('West farmhouse','door-1','outside'),('East farmhouse','door-3','outside'),('Farm path','connected-west-farm','west-field'),('Field approach','connected-west-farm','field-north'),('Lower petition area','Named-framed','before'),('Persistent named outcome','Named-framed','persisted'),('Old save: west','legacy-west-old','old-position'),('Recovered old save: west','legacy-west-candidate','recovered')]],R.parent/'Ashfall-R552-native-overview.png',2)
run=N/'connected-west-farm';route=json.loads((run/'route.json').read_text());sess=route['sessions'][0];sav=run/'diagnostic.sav';assert hashlib.sha256(sav.read_bytes()).hexdigest()==sess['save_sha256'];rom=R/'out/tbs-en/tbs-en.gba';assert hashlib.sha256(rom.read_bytes()).hexdigest()==route['rom_sha256']
check={b['frame']:b['visual_sha256'] for b in route['boundaries'] if 'visual_sha256' in b};samples=sorted(set(range(min(check),sess['frames']+1,6))|set(check));frames=[];verified=[]
with HeadlessSession(rom,O/'film-work',sav,host=str(K/'mgba-headless/mgba_host')) as s:
 pos=0
 for fr in samples:
  pos=s.replay_until(sess['timeline'],fr,pos)
  im=s.frame()
  if fr in check:
   # Use the same decoded PNG fingerprint as the scenario runner.
   import io
   buf=io.BytesIO();im.save(buf,format='PNG');h=pixel_hash(decode_png(buf.getvalue(),'native_frame'));assert h==check[fr],(fr,h,check[fr]);verified.append(fr)
  im=im.resize((480,320),Image.Resampling.NEAREST);f=Image.new('RGB',(480,342),(18,21,25));f.paste(im,(0,0));ImageDraw.Draw(f).text((9,324),f'Eldermere - native replay - frame {fr:04}',fill='white');frames.append(f.convert('P',palette=Image.Palette.ADAPTIVE,colors=256))
 assert pos==len(sess['timeline'])
frames[0].save(R.parent/'Ashfall-R552-native-traversal.gif',save_all=True,append_images=frames[1:],duration=100,loop=0,disposal=2,optimize=False)
(O/'film-receipt.json').write_text(json.dumps(dict(rom_sha256=route['rom_sha256'],elf_sha256=route['elf_sha256'],verified_frames=verified,total_frames=len(frames),source='frame-exact mGBA controller timeline, no memory writes'),indent=2))
print('verified',verified,'frames',len(frames))
