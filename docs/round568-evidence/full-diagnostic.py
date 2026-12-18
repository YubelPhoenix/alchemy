import sys,struct,json
from pathlib import Path
sys.path.insert(0,'/mnt/data/ashfall-r563/tools/ashfall_devkit/runner')
from headless.headless_driver import HeadlessSession
root=Path('/mnt/data/ashfall-r563');out=Path('/mnt/data/r568-full');out.mkdir(exist_ok=True)
rom=root/'out/tbs-en/tbs-en.gba';host='/mnt/data/ashfall-recovery/build-kit/mgba-headless/mgba_host';sb=0x02000240
with HeadlessSession(rom,out/'session',host=host) as s:
 def scene():return struct.unpack('<Hh',s.gdb().read(sb+448,4))
 def shot(n):s.shot(out/(n+'.png'));print(n,s.frames,scene(),flush=True)
 s.run(198)
 for i,k in enumerate(['START','START']+['A']*30):
  s.press(k,.65,.18)
  if scene()[0]==0x139:break
 for i in range(12):
  s.press('A',1.0,.12)
  if i in (3,7,11):shot('opening-'+str(i))
 s.run(450);shot('burning-vale')
 s.run(4300);shot('wise-one-arrival')
 for i in range(10):
  s.press('A',1.0,.12)
  if i in (2,5,9):shot('approach-'+str(i))
 for i in range(100):
  s.press('A',.6,.12)
  if i%10==0:shot('fight-'+str(i))
  if scene()[0]==8:break
 s.run(180);shot('finish')
 (out/'report.json').write_text(json.dumps({'scene':scene(),'frames':s.frames,'timeline':s.timeline,'ordinary_inputs':True,'ok':scene()[0]==8},indent=2))
