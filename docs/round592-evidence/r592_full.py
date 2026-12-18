import sys,json,math,struct
from pathlib import Path
from PIL import Image
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
import save_patch as sp
from lighting_clock_trace import TAG
ROOT=Path('/mnt/data/r592-full-'+sys.argv[1]);ROOT.mkdir(exist_ok=True)
BASE=Path('/mnt/data/Ashfall-Lower-World-Demo/Ashfall-Lower-World.sav');HOST='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host'
sav=sp.Sav(BASE.read_bytes());buf=sav.buffer(0);struct.pack_into('<I',buf,sp.SAVEBLOCK_OFF+8,TAG|72000);sav.store(0,buf);seed=ROOT/'seed.sav';seed.write_bytes(sav.d)
class FilmRun(Run):
 def step(self,i,st):
  if i==5:
   orig=self.s.run
   def recorded(n):
    for _ in range(n):
     orig(1)
     fw=int.from_bytes(self.g.read(self.sym['gFieldWork'],4),'little');ptr=int.from_bytes(self.g.read(fw+0x14+4*10,4),'little')
     pos=[v/65536 for v in struct.unpack('<iii',self.g.read(ptr+8,12))] if ptr else None
     self.samples.append(dict(frame=self.s.frames,pos=pos))
     if len(self.samples)%4==1:self.images.append(self.s.frame())
    return self.s.frames
   self.original_run=orig;self.s.run=recorded
  if i==7 and hasattr(self,'original_run'):self.s.run=self.original_run
  return super().step(i,st)
data=json.load(open('docs/round498-evidence/dusk-report.json'));start=data['start'];start['flags']+=['0xea0','0xea1','0xea4'];sc=dict(name='R592 Dunrath departure '+sys.argv[1],start=start,steps=[s['step'] for s in data['steps']]);(ROOT/'scenario.json').write_text(json.dumps(sc,indent=2))
r=FilmRun(sc,'out/tbs-en/tbs-en.gba','out/tbs-en/tbs-en.elf','/tmp',ROOT,seed,'headless',host=HOST);r.samples=[];r.images=[];ok=r.go();(ROOT/'motion.json').write_text(json.dumps(r.samples,separators=(',',':')))
if r.images:
 frames=[im.resize((480,320),Image.Resampling.NEAREST) for im in r.images];frames[0].save(ROOT/'motion.gif',save_all=True,append_images=frames[1:],duration=67,loop=0)
p=[s['pos'] for s in r.samples];d=[math.hypot(x[0]-y[0],x[2]-y[2]) for x,y in zip(p,p[1:]) if x is not None and y is not None];result=dict(ok=ok,error=r.rep.get('error'),frames=len(p),max_actor_step=max(d,default=None),distinct_actor_positions=len(set(tuple(v) for v in p if v is not None)));(ROOT/'summary.json').write_text(json.dumps(result,indent=2));print(result,flush=True)
