import sys,json,math,struct
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from PIL import Image
sys.path[:0]=['tools/ashfall_devkit/runner','tools/qa/collision']
from ashfall_runner import Run
ROOT=Path('/mnt/data/r588-native');ROOT.mkdir(exist_ok=True)
BASE=Path('/mnt/data/Ashfall-Lower-World-Demo/Ashfall-Lower-World.sav');HOST='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host'
class FilmRun(Run):
 def step(self,i,st):
  # Record every game frame from the first choice advance until the resolution ends.
  if i==6:
   orig=self.s.run
   def recorded(n):
    for _ in range(n):
     orig(1)
     fw=int.from_bytes(self.g.read(self.sym['gFieldWork'],4),'little')
     def pos(ptr):return [v/65536 for v in struct.unpack('<iii',self.g.read(ptr+8,12))]
     actors={str(a):pos(int.from_bytes(self.g.read(fw+0x14+4*a,4),'little')) for a in (0,10,11,12,13)}
     camera=pos(int.from_bytes(self.g.read(fw+0x1e0,4),'little'))
     self.samples.append(dict(frame=self.s.frames,actors=actors,camera=camera))
     if len(self.samples)%4==1:self.images.append(self.s.frame())
    return self.s.frames
   self.original_run=orig;self.s.run=recorded
  if i==9 and hasattr(self,'original_run'):self.s.run=self.original_run
  return super().step(i,st)
def run(pair):
 build,branch=pair;out=ROOT/(build+'-'+branch);out.mkdir(exist_ok=True)
 sc=json.load(open(f'docs/round341-evidence/{branch}-framed.json'));sc['start']['flags']+=['0xea0','0xea1','0xea4','0xbe9'];sc['name']=f'R588 {build} {branch}: native petition movement and persistence'
 if build=='baseline':rom='/tmp/r587-eldermere.gba';elf='/tmp/r587-eldermere.elf'
 else:rom='out/tbs-en/tbs-en.gba';elf='out/tbs-en/tbs-en.elf'
 r=FilmRun(sc,rom,elf,'/tmp',out,BASE,'headless',host=HOST);r.samples=[];r.images=[];ok=r.go()
 (out/'motion.json').write_text(json.dumps(r.samples,separators=(',',':')))
 if r.images:
  frames=[im.resize((480,320),Image.Resampling.NEAREST) for im in r.images];frames[0].save(out/'motion.gif',save_all=True,append_images=frames[1:],duration=67,loop=0)
 a=str(10 if branch=='Named' else 13);p=[s['actors'][a] for s in r.samples];d=[math.hypot(x[0]-y[0],x[2]-y[2]) for x,y in zip(p,p[1:])]; result=dict(build=build,branch=branch,ok=ok,error=r.rep.get('error'),frames=len(p),max_actor_step=max(d,default=None),distinct_actor_positions=len(set(tuple(v) for v in p)))
 (out/'summary.json').write_text(json.dumps(result,indent=2));return result
if __name__=='__main__':
 with ProcessPoolExecutor(max_workers=4) as pool:
  for f in as_completed([pool.submit(run,(b,n)) for b in ('baseline','candidate') for n in ('Named','Sealed')]):
   try:print(f.result(),flush=True)
   except Exception as e:print(repr(e),flush=True)
