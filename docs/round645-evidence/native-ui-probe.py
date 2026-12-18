import sys,json,struct,hashlib,collections
from pathlib import Path
R=Path('/mnt/data/r639-work/source');out=Path('/tmp/r645/ui');out.mkdir(exist_ok=True)
sys.path[:0]=[str(R/'tools/ashfall_devkit'),str(R/'tools/ashfall_devkit/runner'),str(R/'tools/ashfall_devkit/scene')]
from headless.headless_driver import HeadlessSession
from visualforge import measure
from native_obj_pixels import opaque_pixels
from PIL import Image
report=json.load(open('/tmp/r645/replay/report.json'));base=Path('/tmp/r644/release');rows=[];page_starts=[x[1] for x in report['pages'] if x[0]=='sky'];sampleframes={f for st in page_starts for f in range(st+100,st+148)};hudframes=list(range(6600,6751,3));pos=0
with HeadlessSession(R/'out/tbs-en/tbs-en.gba',out/'run',host='/mnt/data/r639-work/kit/build-kit/mgba-headless/mgba_host') as s:
 g=s.gdb()
 for f in sorted(sampleframes|set(hudframes)|{6450,6600,13200}):
  pos=s.replay_until(report['timeline'],f,pos)
  if f in sampleframes:
   display=struct.unpack('<H',g.read(0x04000000,2))[0]; h,v,winin,winout=struct.unpack('<HHHH',g.read(0x04000040,2)+g.read(0x04000044,2)+g.read(0x04000048,2)+g.read(0x0400004a,2)); rect=(h>>8,v>>8,h&255,v&255)
   oam=list(struct.iter_unpack('<4H',g.read(0x07000000,1024))); fs=[]; intersections=0
   for a,b,c,_ in oam:
    if a&0x300==0 and b&0xc000==0x4000 and 128<=c&1023<=147 and 3<=c>>12<=5:
     x=b&511;y=a&255;x=x-512 if x>=256 else x;y=y-256 if y>=160 else y
     fs.append([x,y,c&1023,c>>12]);intersections+=int(x<rect[2] and x+16>rect[0] and y<rect[3] and y+16>rect[1])
   ok=bool(display&0x2000 and display&0x200 and not winin&0x10 and winin&2 and winout&0x10 and rect[0]<rect[2] and rect[1]<rect[3]);rows.append({'frame':f,'rect':rect,'display':display,'winin':winin,'winout':winout,'flames':fs,'intersecting_flames':intersections,'mask_ok':ok})
   if f in [st+140 for st in page_starts]:s.frame(out/f'watch-{f}.png')
  elif f in hudframes: s.frame(out/f'hud-{f}.png')
  elif f==6450: s.frame(out/'watch-closed.png'); assert not (int.from_bytes(g.read(0x04000000,2),'little')&0x2000)
  elif f==13200:s.frame(out/'bedroom.png')
assert len(rows)==240 and all(x['mask_ok'] for x in rows)
assert all(len(x['flames'])==7 for x in rows)
assert any(x['intersecting_flames'] for x in rows)
for i in range(5):
 chunk=rows[i*48:(i+1)*48]; assert len({tuple(x['rect']) for x in chunk})==1
 assert all(len({r['flames'][j][2] for r in chunk})==5 for j in range(7))
# Compare protected non-UI scene frames with the prior native replay using Visualforge's pixel measure.
protected={}
for f in (1500,2100,3900,8700,9000,12300,12600,13200):
 a=Image.open(base/f'sample-{f:05d}.png').convert('RGB');b=Image.open(Path('/tmp/r645/replay')/f'sample-{f:05d}.png').convert('RGB');protected[f]=measure(a,b)[0]
res={'samples':len(rows),'all_masks_valid':True,'flame_count':7,'poses_per_flame_per_page':5,'frames_with_overlapping_geometry':sum(bool(x['intersecting_flames']) for x in rows),'page_rects':[rows[i*48]['rect'] for i in range(5)],'protected_frames':protected,'rows':rows};(out/'audit.json').write_text(json.dumps(res,indent=2)); print({k:v for k,v in res.items() if k!='rows'})
